"""
Experiment 003 — Arm 2: the ancestry axis.   (WALKTHROUGH.md Part 6)

Runs Gates 5, 6 and 9, plus the AD-15 circularity control. No GPU, no
PDAnalysis, no DSSP. This is the headline arm.

  Gate 5  (n=143) Is the ANNOTATION gap ancestry-structured?
  Gate 6  (n=77)  Is PREDICTOR ERROR ancestry-structured?
  Gate 9  (n=86)  Is the EVIDENCE behind assignments thinner?
  AD-15           Circularity control on Gate 6.

Every threshold is frozen by PRE-REGISTRATION.md. This script does not choose
anything; it executes choices already recorded there.

Usage
  python scripts/arm2_ancestry.py --smoke     # permuted labels, proves it runs
  python scripts/arm2_ancestry.py             # the real thing

Run --smoke until PRE-REGISTRATION.md is committed. ESM-2 scores are optional
here; without data/esm2_scores_003.csv, Gate 6 reports AlphaMissense only and
is explicitly marked as unable to fire.
"""

from __future__ import annotations

import argparse

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

import bm_common as bm

OUT_JSON = bm.RESULTS / "arm2_ancestry_003.json"
OUT_CSV = bm.RESULTS / "ancestry_index_003.csv"


def fit_logit(data, outcome, index, covariates):
    rhs = " + ".join([index] + list(covariates))
    m = smf.logit(f"{outcome} ~ {rhs}", data=data).fit(disp=0)
    return {
        "beta": float(m.params[index]),
        "odds_ratio": float(np.exp(m.params[index])),
        "p": float(m.pvalues[index]),
        "n": int(m.nobs),
        "formula": f"{outcome} ~ {rhs}",
    }


def banner(text):
    print()
    print("=" * 78)
    print(text)
    print("=" * 78)


# --------------------------------------------------------------- Gate 5
def gate5(df, res):
    banner("GATE 5 -- annotation gap (Arm 2a).  AD-3 index, AD-4 covariates.")
    d = df.copy()
    d["unassigned"] = (~d.function_assigned).astype(int)
    print(f"n = {len(d)}   unassigned = {int(d.unassigned.sum())}")

    raw = fit_logit(d, "unassigned", bm.PRIMARY_INDEX, [])
    adj = fit_logit(d, "unassigned", bm.PRIMARY_INDEX, bm.COVARIATES)

    print(f"  RAW      (not the test) beta={raw['beta']:+.3f} "
          f"OR={raw['odds_ratio']:.2f} p={raw['p']:.4g}")
    print(f"  ADJUSTED (Gate 5)       beta={adj['beta']:+.3f} "
          f"OR={adj['odds_ratio']:.2f} p={adj['p']:.4g}")

    orr = adj["odds_ratio"]
    fires = bool(adj["p"] < 0.01 and (orr >= 1.5 or orr <= 1 / 1.5))
    study_effort_only = bool(raw["p"] < 0.01 and not fires)

    print(f"\n  Gate 5: {'FIRES' if fires else 'does NOT fire'}")
    if fires:
        print("    direction: "
              f"{'MORE' if adj['beta'] > 0 else 'FEWER'} unassigned among "
              "less-European alleles")
    if study_effort_only:
        print("    --> PRE-NAMED OUTCOME: 'study effort, not ancestry'.")
        print("        Significant raw, null adjusted. This may NOT be")
        print("        reported as an ancestry disparity.")

    # Collinearity diagnostic. If the index cannot be separated from the
    # covariates, Gate 5 is UNINFORMATIVE, which is not the same as null.
    corr = d[[bm.PRIMARY_INDEX] + bm.COVARIATES].corr().abs()
    worst = float(max(corr.loc[bm.PRIMARY_INDEX, c] for c in bm.COVARIATES))
    uninformative = bool(worst > 0.9)
    print(f"    max |r| index vs covariates = {worst:.3f}"
          f"{'  <-- UNINFORMATIVE, not null' if uninformative else ''}")

    # Sensitivity checks, declared in advance, reported whatever they show.
    sens = {}
    sens["secondary_index"] = fit_logit(d, "unassigned",
                                        bm.SECONDARY_INDEX, bm.COVARIATES)
    sub = d[d.is_missense_only]
    if len(sub) > 20 and sub.unassigned.nunique() > 1:
        sens["missense_only"] = fit_logit(sub, "unassigned",
                                          bm.PRIMARY_INDEX, bm.COVARIATES)
    # 'Uncertain' means studied and inconclusive; 'Unknown' means nobody looked.
    d["unknown_only"] = (d.cpic_status == "Unknown function").astype(int)
    if d.unknown_only.nunique() > 1:
        sens["unknown_only"] = fit_logit(d, "unknown_only",
                                         bm.PRIMARY_INDEX, bm.COVARIATES)
    for k, v in sens.items():
        print(f"    [sens] {k:<16} beta={v['beta']:+.3f} p={v['p']:.4g} n={v['n']}")

    res["gate5"] = {
        "raw": raw, "adjusted": adj, "fires": fires,
        "study_effort_only": study_effort_only,
        "uninformative_collinear": uninformative,
        "max_abs_corr_index_vs_covariates": worst,
        "sensitivity": sens,
        "n": len(d), "n_unassigned": int(d.unassigned.sum()),
    }
    return adj["p"]


# --------------------------------------------------------------- Gate 6
def gate6(b, res, have_esm):
    banner("GATE 6 -- predictor error (Arm 2b).  AD-5 max, AD-6 truth, AD-8 cuts.")
    print(f"SET B: n={len(b)}  impaired={int(b.truth.sum())}  "
          f"unimpaired={int((1 - b.truth).sum())}")

    models, pvals = {}, {}
    for col in ["am_score", "esm_score"]:
        sub = b[b[col].notna()].copy()
        if len(sub) < 20 or sub.truth.nunique() < 2:
            print(f"  {col:<10} unavailable (n={len(sub)})")
            models[col] = None
            pvals[col] = None
            continue
        cut = bm.AM_CUT if col == "am_score" else float(sub[col].median())
        sub["err"] = ((sub[col] >= cut).astype(int) != sub.truth).astype(int)
        print(f"  {col:<10} cut={cut:.4f}  error rate={sub.err.mean():.3f}  "
              f"n={len(sub)}")
        if sub.err.nunique() < 2:
            print(f"    {col} has no error variance; cannot fit")
            models[col] = None
            pvals[col] = None
            continue
        r = fit_logit(sub, "err", bm.PRIMARY_INDEX, bm.COVARIATES)
        r["cut"] = cut
        r["error_rate"] = float(sub.err.mean())
        models[col] = r
        pvals[col] = r["p"]
        print(f"    beta={r['beta']:+.3f} OR={r['odds_ratio']:.2f} "
              f"p={r['p']:.4g}  direction="
              f"{'MORE error for less-European' if r['beta'] > 0 else 'LESS error for less-European'}")

    live = [v for v in models.values() if v]
    both_sig = len(live) == 2 and all(v["p"] < 0.01 for v in live)
    same_sign = len({np.sign(v["beta"]) for v in live}) == 1 if len(live) == 2 else False
    fires = bool(both_sig and same_sign)
    any_sig = any(v["p"] < 0.01 for v in live)

    print(f"\n  Gate 6: {'FIRES' if fires else 'does NOT fire'}"
          f"   (both p<0.01: {both_sig}, same direction: {same_sign})")
    if not have_esm:
        print("    ESM-2 scores absent -> Gate 6 CANNOT fire. Run")
        print("    notebooks/kaggle_esm2_scoring.ipynb and place its output at")
        print("    data/esm2_scores_003.csv.")
    if any_sig and not fires:
        print("    --> Report as MODEL-SPECIFIC. Do NOT generalise to")
        print("        'AF2-derived predictors'.")
    if both_sig and not same_sign:
        print("    --> Both significant but OPPOSITE directions. Report both,")
        print("        and do NOT claim a shared predictor bias.")

    res["gate6"] = {
        "models": models, "fires": fires, "both_significant": both_sig,
        "same_direction": same_sign, "one_model_only": bool(any_sig and not fires),
        "esm_available": have_esm, "n_set_b": len(b),
    }
    return pvals


# --------------------------------------------------------------- Gate 9
def gate9(df, res):
    banner("GATE 9 -- evidence depth (Arm 2c).  AD-7: citations primary.")
    e = df[df.function_assigned].copy()
    print(f"n={len(e)}  zero-citation={int((e.n_citations == 0).sum())}  "
          f"scorable strength={int(e.cpic_strength_ordinal.notna().sum())}")

    if len(e) < 20:
        print("  too few alleles; Gate 9 not computed")
        res["gate9"] = {"computed": False, "n": len(e)}
        return None

    rhs = " + ".join([bm.PRIMARY_INDEX] + bm.COVARIATES)
    # AD-7 / Gate 9: negative binomial, fixed in advance. Citation counts are
    # overdispersed (median 2, max 18); Poisson would understate the standard
    # errors and manufacture significance.
    try:
        nb = smf.negativebinomial(f"n_citations ~ {rhs}", data=e).fit(disp=0)
        beta = float(nb.params[bm.PRIMARY_INDEX])
        p = float(nb.pvalues[bm.PRIMARY_INDEX])
        n = int(nb.nobs)
        model = "negativebinomial"
    except Exception as exc:                        # noqa: BLE001
        print(f"  negative binomial failed ({exc}); falling back to OLS on "
              f"log1p(citations), recorded as a deviation")
        e["log1p_cit"] = np.log1p(e.n_citations)
        ols = smf.ols(f"log1p_cit ~ {rhs}", data=e).fit()
        beta = float(ols.params[bm.PRIMARY_INDEX])
        p = float(ols.pvalues[bm.PRIMARY_INDEX])
        n = int(ols.nobs)
        model = "ols_log1p_fallback"

    fires = bool(p < 0.01)
    print(f"  citations  model={model}  beta={beta:+.3f}  "
          f"rate ratio={np.exp(beta):.3f}  p={p:.4g}  n={n}")
    print(f"  Gate 9: {'FIRES' if fires else 'does NOT fire'}  "
          f"(direction: {'FEWER' if beta < 0 else 'MORE'} citations for "
          "less-European alleles)")

    secondary = None
    es = e[e.cpic_strength_ordinal.notna()]
    if len(es) > 20 and es.cpic_strength_ordinal.nunique() > 1:
        ols = smf.ols(f"cpic_strength_ordinal ~ {rhs}", data=es).fit()
        secondary = {"beta": float(ols.params[bm.PRIMARY_INDEX]),
                     "p": float(ols.pvalues[bm.PRIMARY_INDEX]),
                     "n": int(ols.nobs)}
        print(f"  strength   beta={secondary['beta']:+.3f} "
              f"p={secondary['p']:.4g} n={secondary['n']}  "
              "[SECONDARY -- does not decide Gate 9]")
    else:
        print("  strength   too little variance to fit [expected; see AD-7]")

    counts = es.cpic_strength.value_counts().to_dict() if len(es) else {}
    print(f"  strength distribution: {counts}")
    if counts and max(counts.values()) / max(len(es), 1) > 0.75:
        print("    --> Dominated by one grade, as pre-registered. If Gate 9 is")
        print("        directionally consistent but non-significant, verdicts D")
        print("        and E are reported as NOT DISTINGUISHED.")

    res["gate9"] = {
        "computed": True, "model": model, "beta": beta, "p": p, "n": n,
        "fires": fires, "rate_ratio": float(np.exp(beta)),
        "secondary_strength": secondary,
        "strength_distribution": counts,
        "n_zero_citations": int((e.n_citations == 0).sum()),
    }
    return p


# --------------------------------------------------------------- AD-15
def circularity(b, res):
    banner("AD-15 -- circularity control on Gate 6.")
    e = b.copy()
    zero_cit = e.n_citations == 0
    weak = e.cpic_strength_ordinal.fillna(99) <= 1
    suspect = e[zero_cit | weak]

    print(f"assigned-function alleles in SET B      : {len(e)}")
    print(f"  with zero citations                   : {int(zero_cit.sum())}")
    print(f"  graded 'no evidence' or 'inadequate'  : {int(weak.sum())}")
    print(f"  union, FLAGGED in the results table   : {len(suspect)}")
    if len(suspect):
        print(suspect[["allele", "cpic_status", "n_citations",
                       "cpic_strength"]].to_string(index=False))

    keep = e[~e.allele.isin(suspect.allele)]
    restricted = {}
    for col in ["am_score", "esm_score"]:
        sub = keep[keep[col].notna()].copy()
        if len(sub) < 20 or sub.truth.nunique() < 2:
            continue
        cut = bm.AM_CUT if col == "am_score" else float(sub[col].median())
        sub["err"] = ((sub[col] >= cut).astype(int) != sub.truth).astype(int)
        if sub.err.nunique() < 2:
            continue
        r = fit_logit(sub, "err", bm.PRIMARY_INDEX, bm.COVARIATES)
        restricted[col] = r
        print(f"  [non-circular] {col:<10} beta={r['beta']:+.3f} "
              f"p={r['p']:.4g} n={r['n']}")

    print("\n  AD-15: report BOTH the full and the restricted Gate 6.")
    print("  If they disagree, the RESTRICTED result is the headline, because")
    print("  circularity can only flatter the predictor, never penalise it.")

    res["ad15_circularity"] = {
        "n_set_b": len(e),
        "n_zero_citations": int(zero_cit.sum()),
        "n_weak_strength": int(weak.sum()),
        "n_flagged": len(suspect),
        "flagged_alleles": suspect.allele.tolist(),
        "restricted_gate6": restricted,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true",
                    help="permute outcome labels; proves the pipeline runs "
                         "without revealing a result")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    if args.smoke:
        print(bm.SMOKE_BANNER)

    cohort = bm.load_cohort()
    df = bm.build_index_table(cohort)
    print(f"SET A: {len(df)} alleles   "
          f"assigned={int(df.function_assigned.sum())}   "
          f"unassigned={int((~df.function_assigned).sum())}")

    if args.smoke:
        df = bm.permute_outcomes(df, seed=args.seed)

    am = bm.load_alphamissense()
    esm = bm.load_esm()
    print(f"AlphaMissense variants: {len(am)}   ESM-2 variants: {len(esm)}")

    df = bm.add_predictor_scores(df, am, esm)
    print(f"allele-level coverage: AlphaMissense "
          f"{int(df.am_score.notna().sum())}/{len(df)}   "
          f"ESM-2 {int(df.esm_score.notna().sum()) if esm else 0}/{len(df)}")

    bm.RESULTS.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_CSV, index=False)
    print(f"wrote {OUT_CSV}")

    res = {"smoke": bool(args.smoke), "n_set_a": len(df),
           "n_alphamissense": len(am), "n_esm": len(esm)}

    p5 = gate5(df, res)
    b = bm.set_b(df)
    p6 = gate6(b, res, have_esm=bool(esm))
    p9 = gate9(df, res)
    circularity(b, res)

    res["pvalues_for_gate10"] = {
        "gate5_annotation": p5,
        "gate6_alphamissense": p6.get("am_score"),
        "gate6_esm2": p6.get("esm_score"),
        "gate9_evidence": p9,
    }
    bm.write_json(OUT_JSON, res)

    if args.smoke:
        print(bm.SMOKE_BANNER)
    else:
        print("\nNext: scripts/arm3_mechanism.py, then scripts/gate10_summary.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
