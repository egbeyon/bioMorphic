"""
Fetch AlphaMissense scores for a UniProt accession, in the same TSV layout as
the hand-exported `AlphaMissense-Search-P10635.tsv` already in `02/data/`.

Source: https://alphamissense.hegelab.org (Hegedus lab's AlphaMissense browser,
which is where the existing P10635 export came from -- its column set matches
exactly). The site has no JSON API; its /results endpoint returns the whole
table inline as HTML, which this script parses.

Why a script and not a manual download: Gate 7W needs CYP2C9 (P11712), and an
undocumented click-path is not reproducible by an auditor. Checksums are printed
so the file can be verified later.

Usage
  python scripts/fetch_alphamissense.py P11712
  python scripts/fetch_alphamissense.py P11712 --out data/AlphaMissense-Search-P11712.tsv

Note: the saved HTML in data/alphamissense_dl/ is untrusted downloaded content.
It is parsed, never executed, and lives in its own directory.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DL_DIR = ROOT / "data" / "alphamissense_dl"

URL = "https://alphamissense.hegelab.org/results"
HEADERS = {"User-Agent": "research-client/1.0"}

THREE_TO_ONE = {
    "Ala": "A", "Arg": "R", "Asn": "N", "Asp": "D", "Cys": "C",
    "Gln": "Q", "Glu": "E", "Gly": "G", "His": "H", "Ile": "I",
    "Leu": "L", "Lys": "K", "Met": "M", "Phe": "F", "Pro": "P",
    "Ser": "S", "Thr": "T", "Trp": "W", "Tyr": "Y", "Val": "V",
}

VARIANT = re.compile(r"^p\.([A-Z][a-z]{2})(\d+)([A-Z][a-z]{2})$")


def post_multipart(url: str, fields: list[tuple[str, str]]) -> bytes:
    """Minimal multipart/form-data POST. The form requires this encoding."""
    boundary = "----bm003boundary"
    parts = []
    for name, value in fields:
        parts.append(f"--{boundary}\r\n"
                     f'Content-Disposition: form-data; name="{name}"\r\n\r\n'
                     f"{value}\r\n")
    parts.append(f"--{boundary}--\r\n")
    body = "".join(parts).encode("utf-8")
    req = urllib.request.Request(
        url, data=body,
        headers={**HEADERS,
                 "Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read()


def parse_table(html: str, acc: str) -> list[dict]:
    ensembl = ""
    m = re.search(rf"{re.escape(acc)},\s*(ENST[0-9.]+)", html)
    if m:
        ensembl = m.group(1)

    rows, skipped = [], 0
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S):
        cells = [re.sub(r"<[^>]+>", "", c).strip()
                 for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)]
        if len(cells) < 4:
            continue
        v = VARIANT.match(cells[0])
        if not v:
            skipped += 1
            continue
        wt, pos, mut = THREE_TO_ONE.get(v.group(1)), int(v.group(2)), \
            THREE_TO_ONE.get(v.group(3))
        if not wt or not mut:
            skipped += 1
            continue
        try:
            score = float(cells[2])
        except ValueError:
            skipped += 1
            continue
        rows.append({
            "# Uniprot ACC": acc,
            "Entry name": "",
            "Gene name": "",
            "Ensemble id": ensembl,
            "protein variant": cells[0],
            "is_snv": cells[1],
            "a.a.1": wt,
            "position": pos,
            "a.a.2": mut,
            "pathogenicity score": score,
            "pathogenicity class": cells[3],
            "REVEL pathogenicity score": cells[4] if len(cells) > 4 else "",
            "REVEL pathogenicity class": "",
        })
    print(f"  parsed {len(rows)} variants  (non-variant rows skipped: {skipped})")
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("accession", help="UniProt accession, e.g. P11712")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    acc = args.accession.strip().upper()

    out = Path(args.out) if args.out else (
        ROOT / "data" / f"AlphaMissense-Search-{acc}.tsv")
    DL_DIR.mkdir(parents=True, exist_ok=True)
    raw_path = DL_DIR / f"results_{acc}.html"

    if raw_path.exists() and raw_path.stat().st_size > 0:
        print(f"  cached  {raw_path.name}")
        raw = raw_path.read_bytes()
    else:
        print(f"  POST    {URL}  uniprot_id={acc}")
        # pathocheckb 0/1/2 = keep benign, ambiguous and pathogenic classes.
        raw = post_multipart(URL, [("uniprot_id", acc),
                                   ("pathocheckb", "0"),
                                   ("pathocheckb", "1"),
                                   ("pathocheckb", "2")])
        raw_path.write_bytes(raw)

    print(f"  {len(raw):,} bytes  sha256 "
          f"{hashlib.sha256(raw).hexdigest()[:16]}")

    rows = parse_table(raw.decode("utf-8", "replace"), acc)
    if not rows:
        print("  NO VARIANTS PARSED. The site's HTML may have changed; inspect")
        print(f"  {raw_path} by hand rather than trusting an empty file.")
        return 1

    cols = list(rows[0].keys())
    with out.open("w", encoding="utf-8", newline="") as fh:
        fh.write("\t".join(cols) + "\n")
        for r in rows:
            fh.write("\t".join(str(r[c]) for c in cols) + "\n")

    print(f"  wrote {out}")
    print(f"  sha256 {hashlib.sha256(out.read_bytes()).hexdigest()}")
    print(f"  positions {min(r['position'] for r in rows)}"
          f"..{max(r['position'] for r in rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
