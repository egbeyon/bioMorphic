"""
Experiment 003 -- render REPORT_003.md and REPORT_003_PLAIN.md as PDFs.

No third-party dependencies. The Markdown subset these two reports actually use
is converted here (headings, tables, callout blockquotes, lists, code spans and
fences, links, rules, escaped asterisks), styled with a print stylesheet, and
rendered by headless Chrome or Edge -- both of which ship on this machine.

Why hand-rolled rather than pandoc or weasyprint: neither is installed, the
venv has no pip, and weasyprint needs native GTK libraries on Windows. The
subset below is small and the documents are generated, so it is stable.

Usage
  .venv/Scripts/python.exe scripts/make_report_pdf.py
  .venv/Scripts/python.exe scripts/make_report_pdf.py --keep-html
"""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"

BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]


# ---------------------------------------------------------------- inline pass
def inline(text: str) -> str:
    """Markdown spans -> HTML. Code spans are extracted first so that nothing
    inside them is reinterpreted: `*17` must stay `*17`, not become italics."""
    stash: list[str] = []

    def keep(m):
        stash.append(f'<code>{html.escape(m.group(1))}</code>')
        return f"\x00{len(stash) - 1}\x00"

    text = re.sub(r"`([^`]+)`", keep, text)

    # An escaped asterisk is a literal one -- the reports use \*17 for alleles.
    text = text.replace("\\*", "\x01")
    text = html.escape(text, quote=False)

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)",
                  lambda m: f'<a href="{html.escape(m.group(2), quote=True)}">'
                            f'{m.group(1)}</a>', text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<em>\1</em>", text)

    text = text.replace("\x01", "*")
    for i, s in enumerate(stash):
        text = text.replace(f"\x00{i}\x00", s)
    return text


# ----------------------------------------------------------------- block pass
def md_to_html(md: str, theme: str = "technical") -> str:
    lines = md.replace("\r\n", "\n").split("\n")
    out: list[str] = []
    i, n = 0, len(lines)

    def close_list(stack):
        while stack:
            out.append(f"</{stack.pop()}>")

    stack: list[str] = []

    while i < n:
        ln = lines[i]
        s = ln.strip()

        # fenced code
        if s.startswith("```"):
            close_list(stack)
            lang = s[3:].strip()
            buf = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(lines[i]); i += 1
            i += 1
            cls = f' class="lang-{html.escape(lang)}"' if lang else ""
            out.append(f'<pre{cls}><code>'
                       f'{html.escape(chr(10).join(buf))}</code></pre>')
            continue

        # blank
        if not s:
            close_list(stack)
            i += 1
            continue

        # horizontal rule
        if re.fullmatch(r"-{3,}|\*{3,}|_{3,}", s):
            close_list(stack)
            out.append('<hr>')
            i += 1
            continue

        # heading
        m = re.match(r"(#{1,6})\s+(.*)", s)
        if m:
            close_list(stack)
            lvl = len(m.group(1))
            txt = m.group(2).rstrip("#").strip()
            anchor = re.sub(r"[^a-z0-9]+", "-", txt.lower()).strip("-")[:60]
            out.append(f'<h{lvl} id="{anchor}">{inline(txt)}</h{lvl}>')
            i += 1
            continue

        # table: a header row followed by a |---|---| separator
        if s.startswith("|") and i + 1 < n and re.fullmatch(
                r"\|[\s:|-]+\|", lines[i + 1].strip()):
            close_list(stack)

            def cells(row):
                r = row.strip()
                if r.startswith("|"): r = r[1:]
                if r.endswith("|"): r = r[:-1]
                return [c.strip() for c in r.split("|")]

            head = cells(lines[i])
            align = []
            for spec in cells(lines[i + 1]):
                if spec.startswith(":") and spec.endswith(":"):
                    align.append("center")
                elif spec.endswith(":"):
                    align.append("right")
                else:
                    align.append("")
            i += 2
            body = []
            while i < n and lines[i].strip().startswith("|"):
                body.append(cells(lines[i])); i += 1

            # Decide alignment per COLUMN, not per cell, and give the header
            # the same alignment as its body -- a right-aligned column under a
            # left-aligned heading looks like a layout bug.
            #
            # Only measurements are right-aligned: something with a decimal
            # point, a percentage or a unit. Bare integers are usually
            # identifiers here ("Gate 5", "n = 4") and read better left.
            meas = re.compile(
                r"[\s*_]*[-+(]?\d[\d,]*(\.\d+)?\s*(%|[A-Za-z\u00c5]{1,3})?[\s*_)]*\Z")
            ncol = max([len(head)] + [len(r) for r in body])
            for k in range(ncol):
                if k < len(align) and align[k]:
                    continue
                vals = [r[k].strip() for r in body
                        if k < len(r) and r[k].strip() and r[k].strip() != "-"]
                hit = [v for v in vals
                       if meas.fullmatch(v) and re.search(r"[.%]|\d\s*[A-Za-z\u00c5]", v)]
                right = len(vals) >= 2 and len(hit) >= 0.6 * len(vals)
                while len(align) <= k:
                    align.append("")
                align[k] = "right" if right else ""

            def cls_attr(a):
                return f' class="a-{a}"' if a else ""

            th = "".join(f"<th{cls_attr(align[k] if k < len(align) else '')}>"
                         f"{inline(c)}</th>" for k, c in enumerate(head))
            trs = []
            for row in body:
                tds = "".join(
                    f"<td{cls_attr(align[k] if k < len(align) else '')}>"
                    f"{inline(c)}</td>" for k, c in enumerate(row))
                trs.append(f"<tr>{tds}</tr>")
            wrap_cls = "tablewrap keep" if len(body) <= 10 else "tablewrap"
            out.append(f'<div class="{wrap_cls}"><table><thead><tr>' + th
                       + "</tr></thead><tbody>" + "".join(trs)
                       + "</tbody></table></div>")
            continue

        # blockquote -> callout
        if s.startswith(">"):
            close_list(stack)
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(re.sub(r"^\s*>\s?", "", lines[i])); i += 1
            inner = md_to_html("\n".join(buf), theme)
            # The plain-language report is wall-to-wall explanation, so all of
            # its callouts take the friendly style. In the technical report,
            # only the explanatory asides do; the rest stay neutral.
            lead = "\n".join(buf)[:170]
            explanatory = bool(re.match(
                r"\s*\**\s*(in plain words|why\b|like you're six|read\b|"
                r"the whole thing|the one[- ]sentence)", lead, re.I))
            kind = "plain" if (theme == "plain" or explanatory) else "note"
            if re.search(r"^\s*#{1,6}\s*\u26a0|\u26a0", "\n".join(buf)[:160]):
                kind = "warn"
            out.append(f'<aside class="callout {kind}">{inner}</aside>')
            continue

        # lists
        m = re.match(r"(\d+)[.)]\s+(.*)", s)
        if m:
            num = int(m.group(1))
            if "ol" not in stack:
                close_list(stack)
                start = f' start="{num}"' if num != 1 else ""
                out.append(f"<ol{start}>")
                stack.append("ol")
            out.append(f"<li>{inline(m.group(2))}</li>")
            i += 1
            continue
        m = re.match(r"[-*+]\s+(.*)", s)
        if m:
            if "ul" not in stack:
                close_list(stack); out.append("<ul>"); stack.append("ul")
            out.append(f"<li>{inline(m.group(1))}</li>")
            i += 1
            continue

        # paragraph: join until a blank line or a new block
        close_list(stack)
        buf = [ln]
        i += 1
        while i < n:
            t = lines[i].strip()
            if (not t or t.startswith(("#", ">", "|", "```"))
                    or re.fullmatch(r"-{3,}", t)
                    or re.match(r"(\d+[.)]|[-*+])\s+", t)):
                break
            buf.append(lines[i]); i += 1
        # a markdown hard break is two trailing spaces
        para = "\n".join(buf)
        para = inline(para)
        para = re.sub(r"  \n", "<br>\n", para)
        out.append(f"<p>{para}</p>")

    close_list(stack)
    return "\n".join(out)


# -------------------------------------------------------------------- styling
def css(theme: str) -> str:
    if theme == "plain":
        accent, accent_soft, tint = "#1d5c4a", "#e7f1ed", "#f4f9f7"
        body_font = ('"Charter","Georgia","Cambria",'
                     '"Palatino Linotype",serif')
        base, lead = "11.6pt", "1.62"
    else:
        accent, accent_soft, tint = "#1b3a5c", "#e8eef4", "#f5f7fa"
        body_font = ('"Charter","Georgia","Cambria",'
                     '"Palatino Linotype",serif')
        base, lead = "10.4pt", "1.52"
    head_font = '"Segoe UI","Inter","Helvetica Neue",Arial,sans-serif'
    mono = '"Cascadia Mono","Consolas","SF Mono",Menlo,monospace'

    return f"""
@page {{ size: A4; margin: 19mm 17mm 20mm 17mm; }}
@page :first {{ margin: 0; }}

* {{ box-sizing: border-box; }}
html {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{
  font-family: {body_font};
  font-size: {base};
  line-height: {lead};
  color: #16181d;
  margin: 0;
  hyphens: auto;
  -webkit-hyphens: auto;
  font-variant-numeric: lining-nums;
  font-feature-settings: "lnum" 1;
  text-align: justify;
  text-justify: inter-word;
}}

/* ---------------------------------------------------------------- cover */
.cover {{
  page-break-after: always;
  break-after: page;
  height: 297mm;
  padding: 34mm 24mm 22mm 24mm;
  display: flex;
  flex-direction: column;
  text-align: left;
  border-top: 11mm solid {accent};
}}
.cover .eyebrow {{
  font-family: {head_font};
  font-size: 8.6pt;
  letter-spacing: .20em;
  text-transform: uppercase;
  color: {accent};
  font-weight: 700;
  margin-bottom: 7mm;
}}
.cover h1 {{
  font-family: {head_font};
  font-size: 30pt;
  line-height: 1.14;
  font-weight: 700;
  letter-spacing: -.012em;
  color: #0e1013;
  margin: 0 0 5mm 0;
  border: 0;
  padding: 0;
}}
.cover .sub {{
  font-size: 13pt;
  line-height: 1.45;
  color: #3d434c;
  font-style: italic;
  margin: 0 0 11mm 0;
  max-width: 145mm;
}}
.cover .rule {{ height: 2px; background: {accent}; width: 38mm; margin-bottom: 10mm; }}
.verdictbox {{
  border: 1px solid {accent};
  border-left: 5px solid {accent};
  background: {tint};
  padding: 6mm 7mm;
  margin: 0 0 11mm 0;
}}
.verdictbox .vlabel {{
  font-family: {head_font};
  font-size: 8.2pt;
  letter-spacing: .16em;
  text-transform: uppercase;
  color: {accent};
  font-weight: 700;
}}
.verdictbox .vmain {{
  font-family: {head_font};
  font-size: 16pt;
  font-weight: 700;
  color: #0e1013;
  margin-top: 2mm;
  line-height: 1.25;
}}
.verdictbox .vsub {{ font-size: 10pt; color: #3d434c; margin-top: 2.5mm; line-height: 1.45; }}
.cover .meta {{
  margin-top: auto;
  font-family: {head_font};
  font-size: 9.1pt;
  line-height: 1.75;
  color: #4a505a;
  border-top: 1px solid #ccd2da;
  padding-top: 5mm;
}}
.cover .meta b {{ color: #16181d; font-weight: 600; }}

/* ------------------------------------------------------------- headings */
h1, h2, h3, h4 {{
  font-family: {head_font};
  color: #0e1013;
  text-align: left;
  hyphens: none;
  page-break-after: avoid;
  break-after: avoid;
}}
h1 {{
  font-size: 17pt;
  font-weight: 700;
  letter-spacing: -.008em;
  margin: 11mm 0 4mm 0;
  padding-bottom: 2.4mm;
  border-bottom: 2px solid {accent};
  page-break-before: always;
  break-before: page;
}}
h1:first-of-type {{ page-break-before: avoid; break-before: avoid; margin-top: 0; }}
h2 {{
  font-size: 12.6pt;
  font-weight: 700;
  color: {accent};
  margin: 7.5mm 0 2.6mm 0;
}}
h3 {{ font-size: 10.9pt; font-weight: 700; margin: 6mm 0 2mm 0; }}
h4 {{ font-size: 10pt; font-weight: 600; margin: 5mm 0 1.6mm 0; color: #3d434c; }}

p {{ margin: 0 0 2.9mm 0; orphans: 3; widows: 3; }}
strong {{ font-weight: 700; color: #0b0d10; }}
em {{ font-style: italic; }}
a {{ color: {accent}; text-decoration: none; border-bottom: .4pt solid #b9c4d0; }}
hr {{
  border: 0;
  border-top: 1px solid #dce1e7;
  margin: 7mm 0;
}}

ul, ol {{ margin: 0 0 3mm 0; padding-left: 6.5mm; }}
li {{ margin-bottom: 1.5mm; orphans: 2; widows: 2; }}
li::marker {{ color: {accent}; font-weight: 600; }}

code {{
  font-family: {mono};
  font-size: .875em;
  background: #f1f3f6;
  border: .4pt solid #e0e5eb;
  border-radius: 2px;
  padding: .3mm 1.1mm;
  hyphens: none;
}}
pre {{
  font-family: {mono};
  font-size: 8.4pt;
  line-height: 1.5;
  background: #f7f9fb;
  border: .5pt solid #dce1e7;
  border-left: 3px solid {accent};
  padding: 3.4mm 4mm;
  margin: 0 0 3.6mm 0;
  white-space: pre-wrap;
  text-align: left;
  hyphens: none;
  page-break-inside: avoid;
  break-inside: avoid;
}}
pre code {{ background: none; border: 0; padding: 0; font-size: inherit; }}

/* --------------------------------------------------------------- tables */
.tablewrap {{ margin: 0 0 4.4mm 0; }}
.tablewrap.keep {{ page-break-inside: avoid; break-inside: avoid; }}
table {{
  width: 100%;
  border-collapse: collapse;
  font-family: {head_font};
  font-size: 8.8pt;
  line-height: 1.42;
  text-align: left;
  hyphens: none;
}}
thead {{ display: table-header-group; }}
tbody tr {{ page-break-inside: avoid; break-inside: avoid; }}
thead th {{
  background: {accent};
  color: #fff;
  font-weight: 600;
  text-align: left;
  padding: 2.2mm 2.6mm;
  border: 0;
  font-size: 8.5pt;
  letter-spacing: .01em;
}}
tbody td {{
  padding: 2mm 2.6mm;
  border-bottom: .5pt solid #e2e7ed;
  vertical-align: top;
}}
tbody tr:nth-child(even) td {{ background: {tint}; }}
tbody tr:last-child td {{ border-bottom: 1.2pt solid {accent}; }}
td.a-right, th.a-right {{ text-align: right;
  font-variant-numeric: lining-nums tabular-nums;
  font-feature-settings: "lnum" 1, "tnum" 1; }}
td.a-center, th.a-center {{ text-align: center; }}
table code {{ background: none; border: 0; padding: 0; font-size: .95em; }}

/* -------------------------------------------------------------- callouts */
.callout {{
  margin: 0 0 4mm 0;
  padding: 3.4mm 4.2mm 3.4mm 4.6mm;
  page-break-inside: avoid;
  break-inside: avoid;
  font-size: .965em;
}}
.callout > :last-child {{ margin-bottom: 0; }}
.callout.plain {{
  background: {accent_soft};
  border-left: 3.4px solid {accent};
}}
.callout.note {{
  background: #f6f7f9;
  border-left: 3.4px solid #9aa4b0;
}}
.callout.warn {{
  background: #fdf4e6;
  border-left: 3.4px solid #d69327;
}}
.callout h2, .callout h3, .callout h4 {{
  margin-top: 0;
  font-size: 10pt;
  color: #8a4b00;
  page-break-before: avoid;
  break-before: avoid;
  border: 0;
}}
.callout table {{ font-size: 8.2pt; }}

/* keep a heading with what follows it */
h2 + p, h3 + p, h2 + .tablewrap, h3 + .tablewrap,
h2 + .callout, h3 + .callout {{ page-break-before: avoid; break-before: avoid; }}
"""


# ------------------------------------------------------------------- cover
def cover(meta: dict, theme: str) -> str:
    vsub = f'<div class="vsub">{inline(meta["verdict_sub"])}</div>' \
        if meta.get("verdict_sub") else ""
    rows = "".join(f"<div><b>{html.escape(k)}</b> &nbsp;{inline(v)}</div>"
                   for k, v in meta["rows"])
    return f"""<section class="cover">
  <div class="eyebrow">{html.escape(meta['eyebrow'])}</div>
  <h1>{inline(meta['title'])}</h1>
  <div class="rule"></div>
  <div class="sub">{inline(meta['subtitle'])}</div>
  <div class="verdictbox">
    <div class="vlabel">{html.escape(meta['verdict_label'])}</div>
    <div class="vmain">{inline(meta['verdict_main'])}</div>
    {vsub}
  </div>
  <div class="meta">{rows}</div>
</section>"""


META = re.compile(r"^\*\*[A-Za-z][^*:]*:\*\*")


def strip_front_matter(md: str) -> str:
    """Drop only the title line and the `**Key:** value` metadata rows that
    follow it, because the cover page carries those.

    Everything else is kept, deliberately. The paragraphs just below the
    metadata include the missing-git-tag warning and the **AI assistance**
    disclosure, which are integrity statements and must survive into the PDF.
    """
    lines = md.split("\n")
    k = 0
    if lines and lines[0].startswith("# "):
        k = 1
        while k < len(lines) and (not lines[k].strip() or META.match(lines[k])):
            k += 1
    rest = "\n".join(lines[k:]).lstrip("\n")
    # a leading rule would now sit at the very top of page 1
    return re.sub(r"\A-{3,}\s*\n", "", rest)


def build(md_path: Path, out_pdf: Path, meta: dict, theme: str,
          keep_html: bool) -> Path:
    md = md_path.read_text(encoding="utf-8")
    body = md_to_html(strip_front_matter(md), theme)
    doc = (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
           f'<title>{html.escape(meta["title"])}</title>'
           f"<style>{css(theme)}</style></head><body>"
           f"{cover(meta, theme)}{body}</body></html>")

    tmp = Path(tempfile.mkdtemp(prefix="exp003pdf_"))
    htm = tmp / (out_pdf.stem + ".html")
    htm.write_text(doc, encoding="utf-8")

    browser = next((b for b in BROWSERS if Path(b).exists()), None)
    if not browser:
        raise SystemExit("No Chrome or Edge found; cannot render a PDF.")

    cmd = [browser, "--headless=new", "--disable-gpu", "--no-sandbox",
           "--no-pdf-header-footer", "--run-all-compositor-stages-before-draw",
           "--virtual-time-budget=10000",
           f"--print-to-pdf={out_pdf}", htm.as_uri()]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if not out_pdf.exists():
        raise SystemExit(f"PDF not produced.\n{r.stdout}\n{r.stderr}")

    if keep_html:
        kept = out_pdf.with_suffix(".html")
        shutil.copy(htm, kept)
        print(f"  kept HTML: {kept}")
    else:
        shutil.rmtree(tmp, ignore_errors=True)
    return out_pdf


def pages(pdf: Path) -> int:
    b = pdf.read_bytes()
    n = len(re.findall(rb"/Type\s*/Page[^s]", b))
    return n or len(re.findall(rb"/Count\s+(\d+)", b)[:1] and [0] or [])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--keep-html", action="store_true",
                    help="also write the intermediate HTML next to each PDF")
    args = ap.parse_args()

    def load(name):
        p = RESULTS / name
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None

    g10 = load("gate10_summary_003.json") or {}
    a1 = load("arm1_strain_003.json") or {}
    a2 = load("arm2_ancestry_003.json") or {}
    a3 = load("arm3_mechanism_003.json") or {}

    sci_md = ROOT / "REPORT_003.md"
    pl_md = ROOT / "REPORT_003_PLAIN.md"
    for p in (sci_md, pl_md):
        if not p.exists():
            raise SystemExit(f"{p.name} is missing. Run build_report.py first.")

    date = re.search(r"\*\*Date:\*\*\s*([0-9-]+)",
                     sci_md.read_text(encoding="utf-8"))
    date = date.group(1) if date else ""
    m = re.search(r"\*\*Pre-registration:\*\*\s*commit\s*`([^`]+)`",
                  sci_md.read_text(encoding="utf-8"))
    prereg = m.group(1) if m else None

    n_all = (a2.get("gate5") or {}).get("n")
    n_none = (a2.get("gate5") or {}).get("n_unassigned")
    g7w = a3.get("gate7w_within_cyp2c9") or {}
    confirmed = sum(1 for t in g10.get("tests", []) if t.get("confirmatory"))

    common = [
        ("Author", "Ebenezer S. Kunehepon"),
        ("Project", "BioMorph \u00b7 Experiment 003"),
        ("Date", date),
        ("Generated by", "`scripts/build_report.py` from `results/*.json`"),
    ]
    if prereg:
        common.insert(3, ("Pre-registration", f"commit `{prereg}`"))

    jobs = [
        (sci_md, ROOT / "REPORT_003.pdf", "technical", {
            "eyebrow": "Pre-registered study \u00b7 Final report",
            "title": "Does the blind spot in AlphaFold2-derived variant "
                     "prediction fall unevenly across ancestry groups "
                     "in CYP2D6?",
            "subtitle": "Four pre-registered arms, six confirmatory tests, "
                        "and a multiplicity correction applied against a "
                        "denominator fixed in advance.",
            "verdict_label": "Final verdict",
            "verdict_main": f"{g10.get('verdict', '?')} \u2014 "
                            f"{g10.get('verdict_label', '')}",
            "verdict_sub": (
                f"{confirmed} of {g10.get('n_prespecified', 6)} confirmatory "
                f"tests fired. Arm 1 returns Verdict "
                f"{a1.get('verdict', '?')} \u2014 "
                f"{a1.get('verdict_label', 'not run')}."),
            "rows": common,
        }),
        (pl_md, ROOT / "REPORT_003_PLAIN.pdf", "plain", {
            "eyebrow": "The same experiment, explained simply",
            "title": "Can a computer tell which versions of a liver enzyme "
                     "work \u2014 and is it fair?",
            "subtitle": "No biology assumed, no statistics in the text. "
                        "Every number is gathered at the end so that any "
                        "sentence here can be checked.",
            "verdict_label": "What we found",
            "verdict_main": "The computer is not unfair. It is unfinished "
                            "\u2014 and so is the laboratory record it was "
                            "meant to replace.",
            "verdict_sub": (
                f"Of {n_all} known versions of this enzyme, {n_none} have no "
                f"laboratory answer at all. And the computer is much better at "
                f"spotting an enzyme that fell apart than one that is intact "
                f"and simply does not work."
                if n_all else ""),
            "rows": common,
        }),
    ]

    print("Rendering PDFs\n")
    for md, pdf, theme, meta in jobs:
        if pdf.exists():
            pdf.unlink()
        build(md, pdf, meta, theme, args.keep_html)
        print(f"  {pdf.name:<26} {pages(pdf):>3} pages   "
              f"{pdf.stat().st_size / 1024:>7.1f} KB")
    print(f"\nBoth written to {ROOT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
