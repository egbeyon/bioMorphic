"""
Experiment 004 — Stage 0b: verify every wild-type residue against UniProt.

WHY THIS EXISTS, AND WHY IT RUNS BEFORE THE PRE-REGISTRATION IS TAGGED.

Every predictor join in this experiment is keyed on (wild-type residue,
position, mutant residue). CPIC supplies those positions; AlphaMissense, ESM-2
and ESM-1v are indexed on the UniProt canonical sequence. If the two numbering
systems disagree for a gene -- by a signal peptide, an isoform choice, or a
transcript mismatch -- then every score joined for that gene is the score of a
DIFFERENT substitution, and the gate still returns a confident number.

Experiment 003 learned this the hard way from the other direction: it tried to
borrow DMS measurements across genes, discovered only 22 of 76 positions shared
a wild-type residue, and its pre-registered gate correctly refused the transfer.
The lesson generalises: never join on a position without checking the residue.

This script downloads each canonical UniProt sequence, checks every
strict-missense wild-type residue against it, and reports agreement per gene.
A gene below the AD-18 threshold is disqualified from the predictor gates.

Outputs
  data/residue_verification_004.json
  data/residue_verification_004.md
  data/uniprot/<ACC>.fasta           (cached)

Usage
  python scripts/stage0b_verify_residues.py
"""

from __future__ import annotations

import argparse
import collections
import concurrent.futures
import json
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bm004_common as bm

FASTA_DIR = bm.DATA / "uniprot"
UNIPROT = "https://rest.uniprot.org/uniprotkb/{acc}.fasta"

# AD-18: a gene must have at least this fraction of its strict-missense
# wild-type residues agree with UniProt to enter the predictor gates.
# Set before any result was seen.
MIN_WT_AGREEMENT = 0.95


def fetch_fasta(acc: str) -> str:
    FASTA_DIR.mkdir(parents=True, exist_ok=True)
    path = FASTA_DIR / f"{acc}.fasta"
    if path.exists() and path.stat().st_size > 0:
        raw = path.read_text(encoding="utf-8")
    else:
        req = urllib.request.Request(UNIPROT.format(acc=acc),
                                     headers=bm.HEADERS)
        with urllib.request.urlopen(req, timeout=120) as r:
            raw = r.read().decode("utf-8")
        path.write_text(raw, encoding="utf-8")
    return "".join(ln.strip() for ln in raw.splitlines()
                   if ln and not ln.startswith(">"))


def verify_gene(gene: dict, cohort: dict) -> dict:
    acc = gene["uniprot"].upper()
    seq = fetch_fasta(acc)

    # Every distinct substitution carried by a strict-missense allele.
    subs = {}
    for v in cohort.values():
        if not v.get("is_missense_only"):
            continue
        for s in (v.get("missense") or []):
            t = bm.classify_protein_change(f"p.{s}")
            if t[0] == "missense":
                subs[s] = (t[1], t[2], t[3])

    ok, bad, oob = [], [], []
    for s, (wt, pos, mut) in sorted(subs.items()):
        if pos < 1 or pos > len(seq):
            oob.append({"sub": s, "pos": pos, "seq_len": len(seq)})
        elif seq[pos - 1] == wt:
            ok.append(s)
        else:
            bad.append({"sub": s, "expected_wt": wt, "uniprot_has": seq[pos - 1],
                        "pos": pos})

    n = len(subs)
    agree = (len(ok) / n) if n else None
    return {
        "gene": gene["symbol"],
        "uniprot": acc,
        "uniprot_length": len(seq),
        "config_length_aa": gene["length_aa"],
        "length_matches_config": len(seq) == gene["length_aa"],
        "n_distinct_substitutions": n,
        "n_wt_agree": len(ok),
        "n_wt_mismatch": len(bad),
        "n_out_of_range": len(oob),
        "wt_agreement": None if agree is None else round(agree, 4),
        "passes_AD18": bool(agree is not None and agree >= MIN_WT_AGREEMENT
                            and not oob),
        "mismatches": bad[:50],
        "out_of_range": oob[:50],
        "exceeds_esm_token_limit": len(seq) > 1022,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gene", action="append")
    args = ap.parse_args()

    cfg = bm.load_config()
    cohort_path = bm.DATA / "cohort_004.json"
    if not cohort_path.exists():
        print("data/cohort_004.json not found. Run stage0_ingest.py first.")
        return 2
    coh = json.loads(cohort_path.read_text(encoding="utf-8"))

    wanted = [g for g in cfg["genes"]
              if not args.gene or g["symbol"] in set(args.gene)]

    print(f"Stage 0b: verifying wild-type residues for {len(wanted)} gene(s) "
          f"against UniProt (AD-18 threshold {MIN_WT_AGREEMENT:.0%})")
    out = {}
    with concurrent.futures.ThreadPoolExecutor(
            max_workers=min(8, len(wanted))) as ex:
        futs = {ex.submit(verify_gene, g,
                          coh["genes"][g["symbol"]]["cohort"]): g["symbol"]
                for g in wanted if g["symbol"] in coh["genes"]}
        for fut in concurrent.futures.as_completed(futs):
            sym = futs[fut]
            try:
                out[sym] = fut.result()
            except Exception as e:
                out[sym] = {"gene": sym, "error": f"{type(e).__name__}: {e}",
                            "passes_AD18": False}

    out = {g["symbol"]: out[g["symbol"]] for g in wanted if g["symbol"] in out}

    print(f"\n  {'gene':<9} {'acc':<8} {'len':>5} {'cfg':>5} {'subs':>5} "
          f"{'agree':>6} {'mism':>5} {'oob':>4}  AD-18")
    for sym, r in out.items():
        if "error" in r:
            print(f"  {sym:<9} ERROR {r['error']}")
            continue
        flag = "PASS" if r["passes_AD18"] else "**FAIL**"
        lw = "" if r["length_matches_config"] else "  <-- length != config"
        print(f"  {sym:<9} {r['uniprot']:<8} {r['uniprot_length']:>5} "
              f"{r['config_length_aa']:>5} {r['n_distinct_substitutions']:>5} "
              f"{(('%.1f%%' % (100*r['wt_agreement'])) if r['wt_agreement'] is not None else 'n/a'):>6} "
              f"{r['n_wt_mismatch']:>5} {r['n_out_of_range']:>4}  {flag}{lw}")

    failed = [k for k, v in out.items() if not v.get("passes_AD18")]
    long_prot = [k for k, v in out.items() if v.get("exceeds_esm_token_limit")]

    bm.write_json(bm.DATA / "residue_verification_004.json", {
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "source": "https://rest.uniprot.org/uniprotkb/<ACC>.fasta",
        "AD18_min_wt_agreement": MIN_WT_AGREEMENT,
        "per_gene": out,
        "genes_failing_AD18": failed,
        "genes_exceeding_esm_token_limit": long_prot,
    })

    L = ["# Experiment 004 — wild-type residue verification (AD-18)\n",
         f"**Generated:** {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}  ",
         "**Source:** UniProt REST, canonical sequence  ",
         "**Script:** `scripts/stage0b_verify_residues.py`\n",
         "Every predictor join is keyed on (wild-type residue, position, mutant "
         "residue). CPIC supplies the positions; the predictors are indexed on "
         "the UniProt canonical sequence. A gene whose numbering disagrees would "
         "still return confident numbers — for the wrong substitutions. A gene "
         f"below **{MIN_WT_AGREEMENT:.0%}** agreement is disqualified from the "
         "predictor gates.\n",
         "| Gene | UniProt | Length | Config | Substitutions | WT agreement | Mismatches | Out of range | AD-18 |",
         "|---|---|---|---|---|---|---|---|---|"]
    for sym, r in out.items():
        if "error" in r:
            L.append(f"| `{sym}` | — | — | — | — | — | — | — | **ERROR** |")
            continue
        ag = r["wt_agreement"]
        L.append(f"| `{sym}` | `{r['uniprot']}` | {r['uniprot_length']} "
                 f"| {r['config_length_aa']} | {r['n_distinct_substitutions']} "
                 f"| {('%.1f%%' % (100*ag)) if ag is not None else 'n/a'} "
                 f"| {r['n_wt_mismatch']} | {r['n_out_of_range']} "
                 f"| {'PASS' if r['passes_AD18'] else '**FAIL**'} |")
    L.append("")
    if long_prot:
        L.append(f"**Exceeds the 1,022-residue ESM token limit:** "
                 f"{', '.join('`%s`' % g for g in long_prot)}. The scoring "
                 "notebook uses a centred 1,022-residue window for these, and "
                 "records the window offset with every score.\n")
    if failed:
        L.append(f"**Failing AD-18:** {', '.join('`%s`' % g for g in failed)}. "
                 "These genes are excluded from the predictor gates. The "
                 "annotation-gap gates (1 and 2) do not depend on residue "
                 "numbering and are unaffected.\n")
    else:
        L.append("**All genes pass AD-18.** Predictor joins are safe for the "
                 "whole panel.\n")
    (bm.DATA / "residue_verification_004.md").write_text("\n".join(L),
                                                         encoding="utf-8")
    print(f"wrote {bm.DATA / 'residue_verification_004.md'}")

    if failed:
        print(f"\n{len(failed)} gene(s) FAIL AD-18: {failed}")
        print("They are excluded from the predictor gates. This is a recorded "
              "result, not an error to work around.")
    if long_prot:
        print(f"Exceeds ESM token limit (1022): {long_prot} -> centred window.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
