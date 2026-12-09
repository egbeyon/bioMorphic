"""
Experiment 004 — Stage 4: render REPORT_004.md and REPORT_004_PLAIN.md to PDF.

Stdlib-only Markdown-to-HTML converter + headless Chrome/Edge `--print-to-pdf`,
embedding local PNG figures via file:/// URIs with clean academic print CSS.

Usage:
  .venv/Scripts/python.exe Experiment_004/scripts/stage4_render_pdfs.py
"""

from __future__ import annotations

import base64
import html
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

BROWSER_CANDIDATES = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
]

CSS = """
@page {
  size: A4;
  margin: 18mm 16mm 18mm 16mm;
}
body {
  font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;
  font-size: 9.8pt;
  line-height: 1.48;
  color: #1f2328;
  margin: 0;
}
h1 {
  font-size: 17.5pt;
  color: #0f2c4c;
  border-bottom: 2px solid #0f2c4c;
  padding-bottom: 5px;
  margin-top: 0;
  margin-bottom: 10px;
}
h2 {
  font-size: 12.8pt;
  color: #153e6c;
  border-bottom: 1px solid #d0d7de;
  padding-bottom: 3px;
  margin-top: 18px;
  margin-bottom: 8px;
  page-break-after: avoid;
}
h3 {
  font-size: 10.8pt;
  color: #1f4e79;
  margin-top: 13px;
  margin-bottom: 5px;
  page-break-after: avoid;
}
p { margin: 0 0 8px 0; }
ul, ol { margin: 4px 0 9px 0; padding-left: 20px; }
li { margin-bottom: 4px; }
code {
  font-family: Consolas, "Courier New", monospace;
  font-size: 8.6pt;
  background: #f3f5f7;
  padding: 1px 4px;
  border-radius: 3px;
}
table {
  width: 100%;
  border-collapse: collapse;
  margin: 10px 0 12px 0;
  font-size: 8.2pt;
  page-break-inside: avoid;
}
th, td {
  border: 1px solid #d0d7de;
  padding: 4.5px 6px;
  text-align: left;
  vertical-align: top;
}
th {
  background: #edf2f7;
  color: #0f2c4c;
  font-weight: 700;
}
tr:nth-child(even) td { background: #fafbfc; }
hr {
  border: none;
  border-top: 1px solid #d0d7de;
  margin: 12px 0;
}
figure {
  margin: 12px 0 14px 0;
  text-align: center;
  page-break-inside: avoid;
}
figure img {
  max-width: 100%;
  max-height: 118mm;
  height: auto;
  border: 1px solid #e1e4e8;
  border-radius: 3px;
}
figcaption {
  font-size: 8.2pt;
  color: #57606a;
  margin-top: 4px;
  font-style: italic;
}
blockquote {
  border-left: 3px solid #0072B2;
  background: #f6f9fc;
  margin: 8px 0;
  padding: 6px 10px;
  color: #2c3e50;
}
a { color: #0969da; text-decoration: none; }
"""


def inline_md(text: str, base_dir: Path) -> str:
    # Escape HTML first
    s = html.escape(text)
    # Protect inline code spans so star-allele '*' (e.g., `CYP2D6*17`) is never
    # parsed as italic or bold emphasis.
    code_spans = []
    def _stash_code(m):
        idx = len(code_spans)
        code_spans.append(f"<code>{m.group(1)}</code>")
        return f"\x00CODE{idx}\x00"
    s = re.sub(r"`([^`]+)`", _stash_code, s)
    # Bold + italic
    s = re.sub(r"\*\*\*(.+?)\*\*\*", r"<strong><em>\1</em></strong>", s)
    # Bold (allows nested single *italic* inside **...**)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    # Italic
    s = re.sub(r"(?<!\*)\*([^*]+?)\*(?!\*)", r"<em>\1</em>", s)
    # Links [text](url)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
    # Restore protected inline code spans
    for idx, frag in enumerate(code_spans):
        s = s.replace(f"\x00CODE{idx}\x00", frag)
    return s


def embed_image(alt: str, rel_path: str, base_dir: Path) -> str:
    img_path = (base_dir / rel_path).resolve()
    if not img_path.exists():
        return f"<p><em>[Missing image: {html.escape(rel_path)}]</em></p>"
    b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
    return (f'<figure><img src="data:image/png;base64,{b64}" alt="{html.escape(alt)}" />'
            f'<figcaption>{html.escape(alt)}</figcaption></figure>')


def md_to_html(md_text: str, base_dir: Path, title: str) -> str:
    lines = md_text.splitlines()
    out = []
    i = 0
    in_ul = in_ol = False

    def close_lists():
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

    while i < len(lines):
        ln = lines[i]
        stripped = ln.strip()

        if not stripped:
            close_lists()
            i += 1
            continue

        if stripped == "---":
            close_lists()
            out.append("<hr />")
            i += 1
            continue

        # Image on its own line
        m_img = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", stripped)
        if m_img:
            close_lists()
            out.append(embed_image(m_img.group(1), m_img.group(2), base_dir))
            i += 1
            continue

        # Headings
        m_h = re.match(r"^(#{1,3})\s+(.*)$", stripped)
        if m_h:
            close_lists()
            lvl = len(m_h.group(1))
            out.append(f"<h{lvl}>{inline_md(m_h.group(2), base_dir)}</h{lvl}>")
            i += 1
            continue

        # Tables
        if stripped.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s\-:|]+\|$", lines[i + 1].strip()):
            close_lists()
            headers = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            thtml = ["<table><thead><tr>"]
            thtml += [f"<th>{inline_md(h, base_dir)}</th>" for h in headers]
            thtml.append("</tr></thead><tbody>")
            for r in rows:
                thtml.append("<tr>" + "".join(f"<td>{inline_md(c, base_dir)}</td>" for c in r) + "</tr>")
            thtml.append("</tbody></table>")
            out.append("".join(thtml))
            continue

        # Blockquote
        if stripped.startswith("> "):
            close_lists()
            out.append(f"<blockquote>{inline_md(stripped[2:], base_dir)}</blockquote>")
            i += 1
            continue

        # Unordered list
        if re.match(r"^[-*]\s+", stripped):
            if in_ol:
                out.append("</ol>")
                in_ol = False
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            item = re.sub(r"^[-*]\s+", "", stripped)
            out.append(f"<li>{inline_md(item, base_dir)}</li>")
            i += 1
            continue

        # Ordered list (preserve explicit start number across nested bullets)
        m_ol = re.match(r"^(\d+)\.\s+(.*)$", stripped)
        if m_ol:
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if not in_ol:
                start_num = int(m_ol.group(1))
                out.append(f'<ol start="{start_num}">' if start_num != 1 else "<ol>")
                in_ol = True
            out.append(f"<li>{inline_md(m_ol.group(2), base_dir)}</li>")
            i += 1
            continue

        # Paragraph (join consecutive non-special lines)
        close_lists()
        p_lines = []
        while i < len(lines):
            cur = lines[i]
            cs = cur.strip()
            if (not cs or cs == "---" or cs.startswith("#") or cs.startswith("|")
                    or cs.startswith("> ") or re.match(r"^!\[", cs)
                    or re.match(r"^[-*]\s+", cs) or re.match(r"^\d+\.\s+", cs)):
                break
            if cur.endswith("  "):
                p_lines.append(inline_md(cs, base_dir) + "<br />")
            else:
                p_lines.append(inline_md(cs, base_dir))
            i += 1
        out.append("<p>" + " ".join(p_lines) + "</p>")

    close_lists()
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>{html.escape(title)}</title>
<style>{CSS}</style>
</head>
<body>
{"".join(out)}
</body>
</html>"""


def find_browser() -> Path:
    for p in BROWSER_CANDIDATES:
        if p.exists():
            return p
    raise SystemExit("Neither Chrome nor Edge found for headless PDF rendering.")


def render_pdf(md_path: Path, pdf_path: Path, browser: Path) -> None:
    html_str = md_to_html(md_path.read_text(encoding="utf-8"), md_path.parent, md_path.stem)
    with tempfile.TemporaryDirectory() as td:
        html_file = Path(td) / f"{md_path.stem}.html"
        html_file.write_text(html_str, encoding="utf-8")
        cmd = [
            str(browser),
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path}",
            html_file.as_uri(),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    print(f"wrote {pdf_path} ({pdf_path.stat().st_size:,} bytes)")


def main() -> int:
    browser = find_browser()
    print(f"using browser: {browser}")
    for stem in ("REPORT_004", "REPORT_004_PLAIN"):
        render_pdf(ROOT / f"{stem}.md", ROOT / f"{stem}.pdf", browser)
    return 0


if __name__ == "__main__":
    sys.exit(main())
