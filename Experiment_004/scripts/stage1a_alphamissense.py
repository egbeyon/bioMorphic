"""
Experiment 004 — Stage 1a: fetch AlphaMissense for every gene in the panel.

Adapted from Experiment 003's `fetch_alphamissense.py`, with the accession list
driven by config/genes_004.json and the eight fetches run concurrently.

Source: https://alphamissense.hegelab.org  (Hegedus lab's AlphaMissense
browser). There is no JSON API; the /results endpoint returns the whole table
inline as HTML, which is parsed here. A checksum is printed and stored for
every file so an auditor can verify exactly what was scored.

Why a script and not eight manual downloads: an undocumented click-path is not
reproducible, and eight of them is eight chances to fetch the wrong accession.

The saved HTML under data/alphamissense_dl/ is untrusted downloaded content.
It is parsed, never executed, and kept in its own directory.

Usage
  python scripts/stage1a_alphamissense.py
  python scripts/stage1a_alphamissense.py --gene CYP2D6 --gene CYP2C9
  python scripts/stage1a_alphamissense.py --refresh      # ignore the cache
"""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import re
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bm004_common as bm

URL = "https://alphamissense.hegelab.org/results"
DL_DIR = bm.DATA / "alphamissense_dl"
OUT_DIR = bm.DATA / "alphamissense"

THREE_TO_ONE = {
    "Ala": "A", "Arg": "R", "Asn": "N", "Asp": "D", "Cys": "C",
    "Gln": "Q", "Glu": "E", "Gly": "G", "His": "H", "Ile": "I",
    "Leu": "L", "Lys": "K", "Met": "M", "Phe": "F", "Pro": "P",
    "Ser": "S", "Thr": "T", "Trp": "W", "Tyr": "Y", "Val": "V",
}
VARIANT = re.compile(r"^p\.([A-Z][a-z]{2})(\d+)([A-Z][a-z]{2})$")


def post_multipart(url: str, fields: list) -> bytes:
    boundary = "----bm004boundary"
    parts = []
    for name, value in fields:
        parts.append(f"--{boundary}\r\n"
                     f'Content-Disposition: form-data; name="{name}"\r\n\r\n'
                     f"{value}\r\n")
    parts.append(f"--{boundary}--\r\n")
    body = "".join(parts).encode("utf-8")
    req = urllib.request.Request(
        url, data=body,
        headers={"User-Agent": "research-client/1.0",
                 "Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read()


def parse_table(html: str, acc: str) -> list:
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
        wt = THREE_TO_ONE.get(v.group(1))
        mut = THREE_TO_ONE.get(v.group(3))
        if not wt or not mut:
            skipped += 1
            continue
        try:
            score = float(cells[2])
        except ValueError:
            skipped += 1
            continue
        rows.append({
            "uniprot": acc, "ensembl": ensembl, "variant": cells[0],
            "is_snv": cells[1], "wt": wt, "pos": int(v.group(2)), "mut": mut,
            "am_score": score, "am_class": cells[3],
            "revel": cells[4] if len(cells) > 4 else "",
        })
    return rows, skipped


def fetch_one(gene: dict, refresh: bool) -> dict:
    acc = gene["uniprot"].upper()
    sym = gene["symbol"]
    raw_path = DL_DIR / f"results_{acc}.html"
    out = OUT_DIR / f"alphamissense_{sym}_{acc}.tsv"
    t0 = time.time()

    if raw_path.exists() and raw_path.stat().st_size > 0 and not refresh:
        raw = raw_path.read_bytes()
        cached = True
    else:
        raw = post_multipart(URL, [("uniprot_id", acc),
                                   ("pathocheckb", "0"),
                                   ("pathocheckb", "1"),
                                   ("pathocheckb", "2")])
        raw_path.write_bytes(raw)
        cached = False

    rows, skipped = parse_table(raw.decode("utf-8", "replace"), acc)
    if not rows:
        return {"gene": sym, "uniprot": acc, "ok": False,
                "error": "no variants parsed; inspect "
                         f"{raw_path.name} by hand rather than trusting it",
                "cached": cached}

    cols = ["uniprot", "ensembl", "variant", "is_snv", "wt", "pos", "mut",
            "am_score", "am_class", "revel"]
    with out.open("w", encoding="utf-8", newline="") as fh:
        fh.write("\t".join(cols) + "\n")
        for r in rows:
            fh.write("\t".join(str(r[c]) for c in cols) + "\n")

    positions = sorted({r["pos"] for r in rows})
    n_revel = sum(1 for r in rows if str(r["revel"]).strip() not in ("", "nan"))
    # 19 non-synonymous substitutions per residue is a complete AlphaMissense grid.
    expected = 19 * gene["length_aa"]
    return {
        "gene": sym, "uniprot": acc, "ok": True, "cached": cached,
        "n_variants": len(rows), "n_skipped_rows": skipped,
        "pos_min": positions[0], "pos_max": positions[-1],
        "n_positions": len(positions),
        "declared_length_aa": gene["length_aa"],
        "expected_variants_if_complete": expected,
        "coverage_vs_expected": round(len(rows) / expected, 4) if expected else None,
        "length_matches_config": positions[-1] == gene["length_aa"],
        "revel_populated": n_revel,
        "revel_blank_fraction": round(1 - n_revel / len(rows), 4),
        "sha256": hashlib.sha256(out.read_bytes()).hexdigest(),
        "path": str(out.relative_to(bm.ROOT)),
        "seconds": round(time.time() - t0, 1),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gene", action="append")
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()

    cfg = bm.load_config()
    wanted = [g for g in cfg["genes"]
              if not args.gene or g["symbol"] in set(args.gene)]
    DL_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    print(f"Stage 1a: AlphaMissense for {len(wanted)} accession(s) from {URL}")
    out = {}
    with concurrent.futures.ThreadPoolExecutor(
            max_workers=min(args.workers, len(wanted))) as ex:
        futs = {ex.submit(fetch_one, g, args.refresh): g["symbol"] for g in wanted}
        for fut in concurrent.futures.as_completed(futs):
            sym = futs[fut]
            try:
                r = fut.result()
            except Exception as e:
                r = {"gene": sym, "ok": False, "error": f"{type(e).__name__}: {e}"}
            out[sym] = r
            if r.get("ok"):
                warn = "" if r["length_matches_config"] else \
                    f"  <-- max pos {r['pos_max']} != config {r['declared_length_aa']}"
                print(f"  {sym:<9} {r['n_variants']:>6} variants  "
                      f"pos 1..{r['pos_max']:<5} cov {r['coverage_vs_expected']:.3f}  "
                      f"REVEL blank {100*r['revel_blank_fraction']:.1f}%  "
                      f"({'cached' if r['cached'] else '%.0fs' % r['seconds']}){warn}")
            else:
                print(f"  {sym:<9} FAILED  {r.get('error')}")

    out = {g["symbol"]: out[g["symbol"]] for g in wanted if g["symbol"] in out}
    bm.write_json(bm.DATA / "alphamissense_manifest_004.json", {
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "source": URL,
        "note": "coverage_vs_expected is n_variants / (19 * length_aa). A value "
                "near 1.0 means a complete substitution grid. REVEL is recorded "
                "but is largely blank in this source and is SNV-only, so it is "
                "NOT used as a predictor in any gate.",
        "per_gene": out,
    })
    bad = [k for k, v in out.items() if not v.get("ok")]
    if bad:
        print(f"\n{len(bad)} accession(s) failed: {bad}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
