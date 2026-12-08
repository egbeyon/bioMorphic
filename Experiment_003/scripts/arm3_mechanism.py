"""
Experiment 003 — Arm 3: mechanism by cross-gene DMS transfer.
(WALKTHROUGH.md Part 7)

  Gate 8  precondition  Is the CYP2D6 <-> CYP2C9 transfer legitimate?
  validation            Does the transfer reproduce *10 / *17 / *29?
  Gate 7  confirmatory  Do predictor misses concentrate on activity-type?
  Arm 4 trigger         Evaluated and reported; Part 8 runs only if it fires.

Order is fixed by AD-14: Gate 8 is evaluated and reported BEFORE any Arm 3
statistic. Validation failure overrides any p-value.

Usage
  python scripts/arm3_mechanism.py --smoke     # permuted labels
  python scripts/arm3_mechanism.py             # the real thing

Downloads (cached after the first run, with checksums recorded):
  MaveDB urn:mavedb:00000095-a-1  CYP2C9 activity   (6,524 variants)
  MaveDB urn:mavedb:00000095-b-1  CYP2C9 abundance  (6,821 variants)
  UniProt P10635 (CYP2D6), P11712 (CYP2C9)

MaveDB holds NO CYP2C19 activity scan, so the abundance-versus-activity
decomposition rests on CYP2C9 alone. Recorded in PRE-REGISTRATION.md §6.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
from Bio import Align
from Bio.Align import substitution_matrices
from Bio.SeqUtils import seq1
from scipy.stats import fisher_exact

import bm_common as bm

# Downloaded data lives in its own directory and is never executed from.
MAVEDB_DIR = bm.DATA / "mavedb"
SEQ_DIR = bm.DATA / "sequences"
OUT_JSON = bm.RESULTS / "arm3_mechanism_003.json"

HEADERS = {"User-Agent": "research-client/1.0"}

SCORE_SETS = {
    "activity": "urn:mavedb:00000095-a-1",
    "abundance": "urn:mavedb:00000095-b-1",
}

# Gate 8 thresholds, frozen.
MIN_IDENTITY_PCT = 40.0
MIN_COVERAGE = 0.60

# AD-16. A position only counts as transferable if the WILD-TYPE residue is
# identical in both genes. Without this, the lookup asks a different question:
# CYP2D6 T107 aligns to CYP2C9 A103, so scoring "T107I" against the CYP2C9 scan
# retrieves the effect of A103->I, which is not the same mutation. Measured on
# this pair, only 22 of 72 mapped-and-measured positions survive.
REQUIRE_WT_MATCH = True

# Arm 3 internal validation. 'abundance' means the label must be exactly that;
# 'not_abundance' means it must be activity or neutral -- 'unmapped' and
# 'unmeasured' are FAILURES, because the transfer must be testable where the
# answer is known before it can be trusted where it is not.
VALIDATION = {
    "*10 P34S": (("P", 34, "S"), "abundance"),
    "*17 T107I": (("T", 107, "I"), "not_abundance"),
    "*29 V136I": (("V", 136, "I"), "not_abundance"),
}

HGVS_PRO = re.compile(r"^p\.([A-Z][a-z]{2})(\d+)([A-Z][a-z]{2}|Ter|\*)$")


def banner(text):
    print()
    print("=" * 78)
    print(text)
    print("=" * 78)


def fetch(url: str, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        print(f"  cached  {dest.name}")
    else:
        print(f"  GET     {url}")
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=180) as r:
            dest.write_bytes(r.read())
    sha = hashlib.sha256(dest.read_bytes()).hexdigest()
    print(f"          {dest.stat().st_size:>9,} bytes  sha256 {sha[:16]}")
    return dest


def download_inputs() -> dict:
    banner("Step 7.1 -- download inputs")
    meta = {}
    for label, urn in SCORE_SETS.items():
        q = urn.replace(":", "%3A")
        p = fetch(f"https://api.mavedb.org/api/v1/score-sets/{q}/scores",
                  MAVEDB_DIR / f"{urn.split(':')[-1]}.csv")
        meta[label] = {"urn": urn, "path": str(p),
                       "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
    for acc in ("P10635", "P11712"):
        p = fetch(f"https://rest.uniprot.org/uniprotkb/{acc}.fasta",
                  SEQ_DIR / f"{acc}.fasta")
        meta[acc] = {"path": str(p),
                     "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
    return meta


def read_fasta(path: Path) -> str:
    lines = path.read_text(encoding="utf-8").splitlines()
    return "".join(l.strip() for l in lines if l and not l.startswith(">"))


def load_null_scores(path: Path) -> list:
    """Scores of the NONSENSE variants: the empirical 'dead protein' anchor.

    These scans are normalised so that ~0 is a null allele and ~1 is wild type
    (nonsense median is +0.014 for activity, +0.010 for abundance). The
    nonsense distribution is therefore the right reference for "as broken as a
    truncation", and AD-9 uses it instead of a spread around the missense
    median, which lands on top of the null mode and labels almost nothing.
    """
    d = pd.read_csv(path)
    out = []
    for h, s in zip(d.hgvs_pro.astype(str), d.score):
        if pd.isna(s):
            continue
        if re.search(r"(Ter|\*)\s*$", h.strip()):
            out.append(float(s))
    return out


def load_dms(path: Path, label: str) -> dict:
    """{(wt, pos, mut) -> score} for missense variants only."""
    d = pd.read_csv(path)
    if "hgvs_pro" not in d.columns or "score" not in d.columns:
        raise SystemExit(f"{path} lacks hgvs_pro/score; got {list(d.columns)}")
    out, skipped = {}, 0
    for h, s in zip(d.hgvs_pro.astype(str), d.score):
        if pd.isna(s):
            continue
        m = HGVS_PRO.match(h.strip())
        if not m:
            skipped += 1
            continue
        three_wt, pos, three_mut = m.group(1), int(m.group(2)), m.group(3)
        if three_mut in ("Ter", "*"):
            continue                                  # nonsense, not missense
        t = bm.parse_sub(f"{seq1(three_wt)}{pos}{seq1(three_mut)}")
        if t:
            out[t] = float(s)
    print(f"  {label:<10} {len(out):>6} missense variants, "
          f"{len({p for _, p, _ in out}):>4} positions"
          f"   (unparsed rows: {skipped})")
    return out


def align_genes(d6: str, c9: str, anchors: list) -> tuple[dict, float, int]:
    banner("Step 7.2 -- GATE 8 precondition (reported BEFORE any statistic)")
    print(f"  CYP2D6 (P10635): {len(d6)} aa     CYP2C9 (P11712): {len(c9)} aa")
    if len(d6) != 497:
        raise SystemExit(f"CYP2D6 length is {len(d6)}, expected 497 -- STOP")

    # AD-12: independent cross-check of the sequence against the residue
    # identities verified during setup. UniProt and the structure are different
    # sources, so agreement is informative.
    bad = [(n, aa, d6[n - 1]) for n, aa in anchors if d6[n - 1] != aa]
    if bad:
        raise SystemExit(f"UniProt disagrees with verified residues: {bad} -- STOP")
    print(f"  cross-checked {len(anchors)} verified residue identities: all match")

    aligner = Align.PairwiseAligner(
        mode="global",
        substitution_matrix=substitution_matrices.load("BLOSUM62"),
        open_gap_score=-11, extend_gap_score=-1)
    aln = aligner.align(d6, c9)[0]

    d6_to_c9, ident, aligned = {}, 0, 0
    for (s1, e1), (s2, e2) in zip(*aln.aligned):
        for k in range(e1 - s1):
            i, j = s1 + k, s2 + k
            d6_to_c9[i + 1] = j + 1
            aligned += 1
            ident += (d6[i] == c9[j])

    pct = 100.0 * ident / aligned if aligned else 0.0
    print(f"  identity: {pct:.1f}% over {aligned} aligned residues")
    return d6_to_c9, pct, aligned


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()
    if args.smoke:
        print(bm.SMOKE_BANNER)

    res = {"smoke": bool(args.smoke)}
    res["inputs"] = download_inputs()

    banner("Load CYP2C9 deep mutational scans")
    ACT = load_dms(MAVEDB_DIR / "00000095-a-1.csv", "activity")
    ABU = load_dms(MAVEDB_DIR / "00000095-b-1.csv", "abundance")
    res["n_activity_variants"] = len(ACT)
    res["n_abundance_variants"] = len(ABU)

    CYP2D6 = read_fasta(SEQ_DIR / "P10635.fasta")
    CYP2C9 = read_fasta(SEQ_DIR / "P11712.fasta")

    nm = json.loads((bm.DATA / "residue_numbering_003.json").read_text(encoding="utf-8"))
    anchors = [(k["res_num"], k["p10635"]) for k in nm["key_residues"]
               if k.get("p10635")]

    d6_to_c9, pct_id, n_aligned = align_genes(CYP2D6, CYP2C9, anchors)

    # ---- cohort and the CYP2D6 positions the transfer must cover ----------
    cohort = bm.load_cohort()
    df = bm.build_index_table(cohort)
    if args.smoke:
        df = bm.permute_outcomes(df, seed=args.seed)
    am = bm.load_alphamissense()
    esm = bm.load_esm()
    df = bm.add_predictor_scores(df, am, esm)
    b = bm.set_b(df)

    d6_positions = sorted({t[1] for f in df.missense for t in bm.split_missense(f)})
    measured = {p for _, p, _ in ACT} & {p for _, p, _ in ABU}

    mapped_measured, transferable = [], []
    for p in d6_positions:
        j = d6_to_c9.get(p)
        if j is None or j not in measured:
            continue
        if not all((p + o) in d6_to_c9 for o in (-2, -1, 1, 2)):
            continue
        mapped_measured.append(p)
        # AD-16: the wild-type residue must be the same in both genes, or the
        # transferred measurement describes a different substitution.
        if (not REQUIRE_WT_MATCH) or CYP2D6[p - 1] == CYP2C9[j - 1]:
            transferable.append(p)

    coverage = len(transferable) / len(d6_positions) if d6_positions else 0.0
    wt_match_rate = (len(transferable) / len(mapped_measured)
                     if mapped_measured else 0.0)

    print(f"  allele-defining missense positions          : {len(d6_positions)}")
    print(f"  mapped, measured, no gap +/-2               : {len(mapped_measured)}")
    print(f"  AD-16 also wild-type-identical              : {len(transferable)}"
          f"  ({wt_match_rate:.1%} of mapped)")
    print(f"  coverage used by Gate 8                     : {coverage:.1%}")

    gate8 = bool(pct_id >= MIN_IDENTITY_PCT and coverage >= MIN_COVERAGE)
    print(f"\n  GATE 8: {'PASSES' if gate8 else 'FAILS'}"
          f"   (need >={MIN_IDENTITY_PCT}% identity AND >={MIN_COVERAGE:.0%} coverage)")
    if not gate8:
        print("    Arm 3 makes NO CYP2D6 claim. It collapses to a WITHIN-CYP2C9")
        print("    test of whether these predictors detect abundance better than")
        print("    activity. The CYP2D6 extension is HYPOTHESIS ONLY.")
    res["gate8"] = {"identity_pct": pct_id, "n_aligned": n_aligned,
                    "coverage": coverage, "passes": gate8,
                    "n_d6_positions": len(d6_positions),
                    "n_mapped_measured": len(mapped_measured),
                    "n_transferable_wt_matched": len(transferable),
                    "wt_match_rate": wt_match_rate,
                    "require_wt_match": REQUIRE_WT_MATCH,
                    "min_identity_pct": MIN_IDENTITY_PCT,
                    "min_coverage": MIN_COVERAGE}

    # ---- AD-9 cut-offs and AD-10 labels ----------------------------------
    # AD-9 (revised before commit): the cut-off is anchored on the NONSENSE
    # distribution -- the 95th percentile of scores for truncating variants.
    # "Low" therefore means "indistinguishable from a dead protein", which is
    # what these 0-to-1 normalised scales actually encode.
    null_act = load_null_scores(MAVEDB_DIR / "00000095-a-1.csv")
    null_abu = load_null_scores(MAVEDB_DIR / "00000095-b-1.csv")

    def null_cut(vals, label):
        v = np.asarray(vals, dtype=float)
        cut = float(np.percentile(v, 95))
        print(f"  {label:<10} nonsense n={len(v)}  median={np.median(v):+.4f}  "
              f"95th pct = cut = {cut:+.4f}")
        return cut

    ACT_CUT = null_cut(null_act, "activity")
    ABU_CUT = null_cut(null_abu, "abundance")

    def mechanism(wt, pos, mut):
        j = d6_to_c9.get(pos)
        if j is None:
            return "unmapped"
        c9_wt = CYP2C9[j - 1]
        # AD-16: refuse to transfer across a different wild-type residue.
        if REQUIRE_WT_MATCH and c9_wt != wt:
            return "wt_mismatch"
        a = ABU.get((c9_wt, j, mut))
        c = ACT.get((c9_wt, j, mut))
        if a is None or c is None:
            return "unmeasured"
        if a < ABU_CUT:
            return "abundance"
        if c < ACT_CUT:
            return "activity"
        return "neutral"

    banner("Step 7.3 -- transfer labels, then VALIDATE the transfer")
    print(f"  AD-9 cut-offs: abundance < {ABU_CUT:.4f}   activity < {ACT_CUT:.4f}")
    validation, passed = {}, True
    for name, (sub, expect) in VALIDATION.items():
        got = mechanism(*sub)
        # 'unmapped', 'unmeasured' and 'wt_mismatch' are all FAILURES: the
        # transfer must be testable where the answer is already known.
        ok = (got == "abundance") if expect == "abundance" \
            else (got in ("activity", "neutral"))
        passed &= ok
        validation[name] = {"label": got, "expected": expect, "ok": bool(ok)}
        print(f"    {name:<12} -> {got:<12} expected {expect:<15} "
              f"{'OK' if ok else 'FAIL'}")
    print(f"\n  Arm 3 internal validation: {'PASSED' if passed else 'FAILED'}")
    if not passed:
        print("    Arm 3 is reported as FAILED and makes no CYP2D6 mechanism")
        print("    claim, whatever the p-value says. Validation OVERRIDES.")
    res["validation"] = {"checks": validation, "passed": bool(passed)}
    res["cutoffs"] = {"abundance": ABU_CUT, "activity": ACT_CUT}

    # ---- Gate 7 ----------------------------------------------------------
    banner("Step 7.4 -- GATE 7: do misses concentrate on activity-type?")
    recs = []
    for _, r in b.iterrows():
        for t in bm.split_missense(r.missense):
            recs.append({"allele": r.allele,
                         "sub": f"{t[0]}{t[1]}{t[2]}",
                         "pos": t[1],
                         "mech": mechanism(*t),
                         "am": am.get(t, np.nan),
                         "truth": int(r.truth)})
    mech = pd.DataFrame(recs)
    counts = mech.mech.value_counts().to_dict()
    print(f"  label counts (AD-10, reported not dropped): {counts}")

    m2 = mech[mech.mech.isin(["abundance", "activity"]) & mech.am.notna()].copy()
    gate7 = {"label_counts": counts, "n_testable": len(m2)}

    if m2.empty or m2.mech.nunique() < 2:
        print(f"  n={len(m2)} testable substitutions in both classes -- "
              "Gate 7 CANNOT be computed.")
        print("  Recorded as not available. The Gate 10 denominator stays at six.")
        gate7.update({"computed": False, "fires": False, "p": None})
        P_GATE7 = None
    else:
        m2["am_err"] = ((m2.am >= bm.AM_CUT).astype(int) != m2.truth).astype(int)
        tab = (pd.crosstab(m2.mech, m2.am_err)
               .reindex(index=["activity", "abundance"], columns=[0, 1],
                        fill_value=0))
        print(f"\n{tab}\n")
        odds, P_GATE7 = fisher_exact(tab.to_numpy())
        err = m2.groupby("mech").am_err.mean()
        min_cell = int(tab.to_numpy().min())
        cells_ok = min_cell >= 5
        fires = bool(passed and cells_ok and P_GATE7 < 0.01
                     and err.get("activity", 0) > err.get("abundance", 1))
        print(f"  error rate: activity={err.get('activity', float('nan')):.3f}  "
              f"abundance={err.get('abundance', float('nan')):.3f}")
        print(f"  Fisher OR={odds:.3f}  p={P_GATE7:.4g}  n={len(m2)}")
        print(f"\n  GATE 7: {'FIRES' if fires else 'does NOT fire'}")
        print(f"    validation passed : {passed}")
        print(f"    all cells >= 5    : {cells_ok}  (min cell = {min_cell})")
        if not cells_ok:
            print("    --> Too few observations. Report DESCRIPTIVELY with the")
            print("        counts above; do NOT lean on the p-value. The")
            print("        p-value still enters Gate 10 so the denominator")
            print("        stays at six.")
        gate7.update({"computed": True, "fires": fires,
                      "p": float(P_GATE7), "odds_ratio": float(odds),
                      "min_cell": min_cell, "cells_ok": bool(cells_ok),
                      "error_rate": {k: float(v) for k, v in err.items()},
                      "table": tab.to_dict()})
    res["gate7"] = gate7

    # ---- Arm 4 trigger ---------------------------------------------------
    banner("Step 8.1 -- Arm 4 trigger (Part 8 runs ONLY if this fires)")
    act_pos = sorted(set(mech.loc[mech.mech == "activity", "pos"]))
    dist_path = bm.RESULTS / "wp2" / "residue_features.csv"
    near = None
    if dist_path.exists():
        feats = pd.read_csv(dist_path)
        col = next((c for c in feats.columns if "fe" in c.lower()
                    and "dist" in c.lower()), None)
        if col:
            dmap = dict(zip(feats.iloc[:, 0], feats[col]))
            near = [p for p in act_pos if float(dmap.get(p, 999)) <= 15.0]
    c1, c2 = bool(passed), bool(len(act_pos) >= 5)
    c3 = bool(near is not None and len(near) >= 3)
    print(f"  C1 validation passed            : {c1}")
    print(f"  C2 >=5 activity-type positions  : {c2}  (found {len(act_pos)})")
    if near is None:
        print(f"  C3 >=3 within 15 A of heme Fe   : NOT EVALUABLE "
              f"({dist_path} absent -- run Part 1 Step 1.3)")
    else:
        print(f"  C3 >=3 within 15 A of heme Fe   : {c3}  "
              f"(found {len(near)}: {near})")
    trigger = bool(c1 and c2 and c3)
    print(f"\n  Arm 4 trigger: "
          f"{'FIRES -- run Part 8' if trigger else 'does NOT fire -- do NOT run Part 8'}")
    if not trigger:
        print("    Record in the report WHICH condition failed, with numbers.")
    res["arm4_trigger"] = {"c1_validation": c1, "c2_n_activity": len(act_pos),
                           "c2": c2, "c3": c3,
                           "activity_positions": act_pos,
                           "near_heme": near, "fires": trigger}

    # ---- Gate 7W: the within-CYP2C9 test ---------------------------------
    # PRE-REGISTRATION.md Gate 8: if the transfer precondition fails, Arm 3
    # "collapses to a within-CYP2C9 test of whether these predictors detect
    # abundance better than activity -- still a result". This is that test.
    # Ground truth is the DMS itself, so no clinical annotation is involved and
    # the circularity worry in AD-15 does not apply. n is in the thousands.
    banner("Gate 7W -- WITHIN-CYP2C9: is abundance detected better than activity?")
    am_c9_path = bm.DATA / "AlphaMissense-Search-P11712.tsv"
    gate7w = {"available": am_c9_path.exists(), "path": str(am_c9_path)}

    if not am_c9_path.exists():
        print(f"  {am_c9_path.name} not found.")
        print("  This test needs AlphaMissense scores for CYP2C9 (UniProt")
        print("  P11712), fetched the same way as the P10635 export already in")
        print("  02/data/. Without it Gate 7W is recorded as not computed and")
        print("  the Gate 10 denominator still stays at six.")
        gate7w.update({"computed": False, "p": None, "fires": False})
        P_GATE7W = None
    else:
        am9 = bm.load_alphamissense(am_c9_path)
        print(f"  AlphaMissense CYP2C9 variants: {len(am9)}")

        rows = []
        for t, a in ABU.items():
            c = ACT.get(t)
            s = am9.get(t)
            if c is None or s is None:
                continue
            if a < ABU_CUT:
                lab = "abundance"
            elif c < ACT_CUT:
                lab = "activity"
            else:
                lab = "neutral"
            rows.append({"sub": f"{t[0]}{t[1]}{t[2]}", "mech": lab,
                         "am": s, "abundance": a, "activity": c})
        w = pd.DataFrame(rows)
        print(f"  variants with abundance + activity + AlphaMissense: {len(w)}")
        print(f"  label counts: {w.mech.value_counts().to_dict()}")

        wt = w[w.mech.isin(["abundance", "activity"])].copy()
        if wt.empty or wt.mech.nunique() < 2:
            print("  cannot be computed: one class is empty")
            gate7w.update({"computed": False, "p": None, "fires": False})
            P_GATE7W = None
        else:
            # Ground truth is "this variant is functionally damaged", which is
            # TRUE for both classes. The question is whether the predictor
            # CATCHES it, so error == called benign.
            wt["missed"] = (wt.am < bm.AM_CUT).astype(int)
            tab = (pd.crosstab(wt.mech, wt.missed)
                   .reindex(index=["activity", "abundance"], columns=[0, 1],
                            fill_value=0))
            print(f"\n{tab}\n")
            odds, P_GATE7W = fisher_exact(tab.to_numpy())
            miss = wt.groupby("mech").missed.mean()
            fires = bool(P_GATE7W < 0.01
                         and miss.get("activity", 0) > miss.get("abundance", 1))
            print(f"  missed (called benign): "
                  f"activity={miss.get('activity', float('nan')):.3f}  "
                  f"abundance={miss.get('abundance', float('nan')):.3f}")
            print(f"  Fisher OR={odds:.3f}  p={P_GATE7W:.4g}  n={len(wt)}")
            print(f"\n  GATE 7W: {'FIRES' if fires else 'does NOT fire'}")
            print("  NOTE: this is a CYP2C9 result. Extending it to CYP2D6 is")
            print("  HYPOTHESIS ONLY while Gate 8 fails.")
            gate7w.update({"computed": True, "fires": fires,
                           "p": float(P_GATE7W), "odds_ratio": float(odds),
                           "n": len(wt),
                           "missed_rate": {k: float(v) for k, v in miss.items()},
                           "label_counts": w.mech.value_counts().to_dict(),
                           "table": tab.to_dict()})
            w.to_csv(bm.RESULTS / "cyp2c9_within_003.csv", index=False)
            print(f"  wrote {bm.RESULTS / 'cyp2c9_within_003.csv'}")
    res["gate7w_within_cyp2c9"] = gate7w

    res["pvalues_for_gate10"] = {"gate7_mechanism": P_GATE7,
                                 "gate7w_within_cyp2c9": P_GATE7W}
    bm.write_json(OUT_JSON, res)
    mech.to_csv(bm.RESULTS / "mechanism_labels_003.csv", index=False)
    print(f"wrote {bm.RESULTS / 'mechanism_labels_003.csv'}")

    if args.smoke:
        print(bm.SMOKE_BANNER)
    else:
        print("\nNext: scripts/gate10_summary.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
