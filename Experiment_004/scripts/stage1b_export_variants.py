"""
Experiment 004 — Stage 1b: export the exact variant list the GPU notebook scores.

The Kaggle notebook should not have to understand CPIC, the resolver, or the
cohort structure. It gets two small files and does one job: score substitutions.

Only substitutions whose wild-type residue AGREES with UniProt are exported
(Stage 0b, AD-18). A substitution whose WT disagrees would be scored at the
wrong residue, and a score for the wrong residue is worse than no score.

Outputs
  data/variants_to_score_004.csv   gene,uniprot,wt,pos,mut
  data/sequences_004.json          {uniprot: {gene, sequence, length}}

Usage
  python scripts/stage1b_export_variants.py
"""

from __future__ import annotations

import collections
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bm004_common as bm

FASTA_DIR = bm.DATA / "uniprot"


def main() -> int:
    cfg = bm.load_config()
    coh = json.loads((bm.DATA / "cohort_004.json").read_text(encoding="utf-8"))

    ver_path = bm.DATA / "residue_verification_004.json"
    if not ver_path.exists():
        print("Run stage0b_verify_residues.py first (AD-18).")
        return 2
    ver = json.loads(ver_path.read_text(encoding="utf-8"))

    rows, seqs = [], {}
    dropped = collections.Counter()

    for gene in cfg["genes"]:
        sym, acc = gene["symbol"], gene["uniprot"].upper()
        vinfo = ver["per_gene"].get(sym, {})
        if not vinfo.get("passes_AD18"):
            dropped[f"{sym}: gene failed AD-18"] += 1
            continue

        fasta = FASTA_DIR / f"{acc}.fasta"
        if not fasta.exists():
            print(f"missing {fasta}; run stage0b_verify_residues.py")
            return 2
        seq = "".join(ln.strip() for ln in
                      fasta.read_text(encoding="utf-8").splitlines()
                      if ln and not ln.startswith(">"))
        seqs[acc] = {"gene": sym, "sequence": seq, "length": len(seq)}

        subs = set()
        for v in coh["genes"][sym]["cohort"].values():
            if not v.get("is_missense_only"):
                continue
            for s in (v.get("missense") or []):
                cls, wt, pos, mut = bm.classify_protein_change(f"p.{s}")
                if cls != "missense":
                    continue
                if pos < 1 or pos > len(seq):
                    dropped[f"{sym}: position out of range"] += 1
                    continue
                if seq[pos - 1] != wt:
                    # AD-18: never score a substitution at a residue UniProt
                    # disagrees with. G6PD P66I is the one such case.
                    dropped[f"{sym}: WT mismatch vs UniProt"] += 1
                    continue
                subs.add((wt, pos, mut))

        for wt, pos, mut in sorted(subs, key=lambda t: (t[1], t[2])):
            rows.append({"gene": sym, "uniprot": acc,
                         "wt": wt, "pos": pos, "mut": mut})

    out_csv = bm.DATA / "variants_to_score_004.csv"
    with out_csv.open("w", encoding="utf-8", newline="") as fh:
        fh.write("gene,uniprot,wt,pos,mut\n")
        for r in rows:
            fh.write(f"{r['gene']},{r['uniprot']},{r['wt']},{r['pos']},{r['mut']}\n")
    print(f"wrote {out_csv}")

    bm.write_json(bm.DATA / "sequences_004.json", {
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "esm_token_limit": cfg["esm_token_limit"],
        "sequences": seqs,
    })

    per_gene = collections.Counter(r["gene"] for r in rows)
    pos_per_gene = collections.defaultdict(set)
    for r in rows:
        pos_per_gene[r["gene"]].add(r["pos"])

    print(f"\n  {'gene':<9} {'variants':>9} {'positions':>10} {'len':>6} window")
    total_pos = 0
    for gene in cfg["genes"]:
        sym = gene["symbol"]
        if sym not in per_gene:
            continue
        L = seqs[gene["uniprot"].upper()]["length"]
        total_pos += len(pos_per_gene[sym])
        win = "centred 1022" if L > cfg["esm_token_limit"] else "full"
        print(f"  {sym:<9} {per_gene[sym]:>9} {len(pos_per_gene[sym]):>10} "
              f"{L:>6} {win}")
    print(f"  {'TOTAL':<9} {len(rows):>9} {total_pos:>10}")
    print(f"\n  masked-marginal forward passes needed: "
          f"{total_pos} per model, {2 * total_pos} for ESM-2 + ESM-1v")

    if dropped:
        print("\n  dropped:")
        for k, v in dropped.most_common():
            print(f"    {k}: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
