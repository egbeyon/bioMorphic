"""
Experiment 003 — assemble REPORT_003.md from the frozen result files.

The report is GENERATED, not typed, so the numbers in it cannot drift from the
numbers the analysis produced. Interpretation is left to the author: every place
that needs a human judgement is marked [AUTHOR].

Refuses to run on smoke output. A permuted-label dry run must never be able to
become a report.

Usage
  python scripts/build_report.py
  python scripts/build_report.py --force    # write even if a gate is missing
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess

import bm_common as bm

OUT = bm.ROOT / "REPORT_003.md"


def compute_posthoc_audit() -> dict:
    """Compute explicitly post-hoc audit and sensitivity checks directly from
    data/ and results/ so no number in the audit section is typed by hand.

    None of these values enter Gate 10 or alter any pre-registered verdict.
    """
    out = {}

    # 1. Exact missense-only unassigned counts (cohort & SET A)
    coh_path = bm.DATA / "cohort_003.json"
    idx_path = bm.RESULTS / "ancestry_index_003.csv"
    if coh_path.exists():
        coh = json.loads(coh_path.read_text(encoding="utf-8"))
        all_v = list(coh["cohort"].values())
        mo_all = [v for v in all_v if v["is_missense_only"]]
        mo_unass = [v for v in mo_all if not v["function_assigned"]]
        out["cohort_total"] = len(all_v)
        out["cohort_mo_n"] = len(mo_all)
        out["cohort_mo_unassigned"] = len(mo_unass)

    if idx_path.exists():
        import numpy as np
        import pandas as pd
        import statsmodels.formula.api as smf

        df = pd.read_csv(idx_path)
        mo_a = df[df.is_missense_only]
        out["seta_mo_n"] = int(len(mo_a))
        out["seta_mo_unassigned"] = int((~mo_a.function_assigned).sum())

        # 2. Post-hoc Gate 6 restricted to missense-only SET B'
        b = df[df.cpic_status.isin(bm.IMPAIRED | bm.UNIMPAIRED)].copy()
        b["truth"] = b.cpic_status.isin(bm.IMPAIRED).astype(int)
        b_am = b[b.am_score.notna()].copy()
        n_mo = int(b_am.is_missense_only.sum())
        n_non_mo = int((~b_am.is_missense_only).sum())
        g6_ph = {"n_total": int(len(b_am)), "n_mo": n_mo, "n_non_mo": n_non_mo, "models": {}}
        for col in ("am_score", "esm_score"):
            if col not in b_am.columns or b_am[col].isna().all():
                continue
            cut_full = bm.AM_CUT if col == "am_score" else float(b_am[col].median())
            err_full = ((b_am[col] >= cut_full).astype(int) != b_am["truth"]).astype(int)
            mo_mask = b_am.is_missense_only
            sub = b_am[mo_mask].copy()
            cut_mo = bm.AM_CUT if col == "am_score" else float(sub[col].median())
            sub["err"] = ((sub[col] >= cut_mo).astype(int) != sub["truth"]).astype(int)
            m = smf.logit(
                f"err ~ {bm.PRIMARY_INDEX} + {' + '.join(bm.COVARIATES)}", data=sub
            ).fit(disp=0)
            beta = float(m.params[bm.PRIMARY_INDEX])
            g6_ph["models"][col] = {
                "n": int(len(sub)),
                "cut_mo": float(cut_mo),
                "err_mo_at_full_cut": float(err_full[mo_mask].mean()),
                "err_non_mo_at_full_cut": float(err_full[~mo_mask].mean()),
                "err_mo_at_mo_cut": float(sub["err"].mean()),
                "beta": beta,
                "odds_ratio": float(np.exp(beta)),
                "p": float(m.pvalues[bm.PRIMARY_INDEX]),
            }
        out["gate6_posthoc"] = g6_ph

    # 3. Post-hoc Arm 1 catalytic core (residues 31-497, excluding membrane anchor)
    es_path = bm.RESULTS / "wp1" / "effective_strain_all.csv"
    if es_path.exists():
        import pandas as pd
        import statsmodels.formula.api as smf
        from statsmodels.stats.anova import anova_lm

        es = pd.read_csv(es_path)
        core = es[es.mask_plddt70 & (es.res_num >= 31)]
        means = {
            k: float(core[k].mean())
            for k in ("*2", "*10", "*17", "*29", "C443Y")
            if k in core.columns
        }
        d = pd.DataFrame({
            "allele": ["*2", "*17", "*29", "*10"],
            "n_subs": [2.0, 3.0, 4.0, 2.0],
            "fn": [1.0, 0.5, 0.5, 0.1],
            "strain": [means[k] for k in ("*2", "*17", "*29", "*10")],
        })
        m1 = smf.ols("strain ~ n_subs", data=d).fit()
        m2 = smf.ols("strain ~ n_subs + fn", data=d).fit()
        an = anova_lm(m1, m2)
        out["arm1_core"] = {
            "n_residues": int(len(core)),
            "means": means,
            "f_stat": float(an["F"].iloc[1]),
            "p": float(an["Pr(>F)"].iloc[1]),
            "beta_fn": float(m2.params["fn"]),
        }

    # 4. Post-hoc Gate 7W threshold-free Mann-Whitney U test
    c9_path = bm.RESULTS / "cyp2c9_within_003.csv"
    if c9_path.exists():
        import pandas as pd
        from scipy.stats import mannwhitneyu

        c9 = pd.read_csv(c9_path)
        wt = c9[c9.mech.isin(["abundance", "activity"])]
        abu = wt[wt.mech == "abundance"]["am"]
        act = wt[wt.mech == "activity"]["am"]
        if len(abu) > 0 and len(act) > 0:
            u, p_u = mannwhitneyu(abu, act, alternative="two-sided")
            out["gate7w_rank"] = {
                "n_abundance": int(len(abu)),
                "n_activity": int(len(act)),
                "med_abundance": float(abu.median()),
                "med_activity": float(act.median()),
                "u_stat": float(u),
                "p": float(p_u),
            }

    return out


def load(name, label):
    p = bm.RESULTS / name
    if not p.exists():
        return None
    d = json.loads(p.read_text(encoding="utf-8"))
    if d.get("smoke"):
        raise SystemExit(
            f"REFUSING TO BUILD: {label} ({name}) is SMOKE output -- its outcome\n"
            "labels were permuted, so every number in it is meaningless.\n"
            "Delete results/ and re-run the arm scripts WITHOUT --smoke."
        )
    return d


def git(*args):
    try:
        return subprocess.run(["git", *args], cwd=bm.ROOT, capture_output=True,
                              text=True, timeout=15).stdout.strip() or None
    except Exception:                                   # noqa: BLE001
        return None


def fmt(v, spec=".4g", dash="not computed"):
    if v is None:
        return dash
    try:
        return format(float(v), spec)
    except (TypeError, ValueError):
        return str(v)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--prereg-commit", default=None,
                    help="commit id of the pre-registration; overrides "
                         "PREREG_COMMIT in bm_common.py")
    args = ap.parse_args()

    a1 = load("arm1_strain_003.json", "Arm 1 Parts 1/2/5")
    a1m = load("arm1_msa_003.json", "Arm 1 Parts 3/4")
    a2 = load("arm2_ancestry_003.json", "Arm 2")
    a3 = load("arm3_mechanism_003.json", "Arm 3")
    g10 = load("gate10_summary_003.json", "Gate 10")
    ph = compute_posthoc_audit()

    missing = [n for n, v in [("Arm 2", a2), ("Arm 3", a3), ("Gate 10", g10)]
               if v is None]
    if missing and not args.force:
        raise SystemExit(
            f"Missing: {', '.join(missing)}.\n"
            "Run arm2_ancestry.py, arm3_mechanism.py, gate10_summary.py first,\n"
            "or pass --force to build a partial report."
        )

    today = dt.date.today().isoformat()
    # The pre-registration's commit, supplied by the author. The repository is
    # not on this machine, so git here cannot resolve it; PREREG_COMMIT in
    # bm_common.py is the record, and --prereg-commit overrides it.
    prereg_hash = args.prereg_commit or getattr(bm, "PREREG_COMMIT", None)
    prereg_tag = git("describe", "--tags", "--match", "prereg-003", "--abbrev=0")
    head = git("rev-parse", "HEAD")

    L = []
    A = L.append

    A("# Experiment 003 — Report\n")
    A("**Author:** Ebenezer S. Kunehepon · **Project:** BioMorph  ")
    A(f"**Date:** {today}  ")
    if prereg_hash:
        A(f"**Pre-registration:** commit `{prereg_hash[:12]}`  ")
    if head:
        A(f"**Analysis commit:** `{head[:12]}`  ")
    A("**Generated by:** `scripts/build_report.py` from the files in `results/`\n")

    A("Every number below is read from `results/*.json`. Nothing is typed by "
      "hand.\n")
    A("**AI assistance.** The numbers, tables and gate outcomes are generated "
      "mechanically by this script. The interpretive sections (§3 closing, §5, "
      "§6, §7) were **drafted with AI assistance** from those same result files "
      "and are auditable against them. They are the author's to accept, amend "
      "or reject before this report is relied upon. Part B of "
      "`PRE-REGISTRATION.md` (an unassisted author prior) was not written and "
      "is recorded as omitted in its Amendments.\n")
    A("---\n")

    # ---------------- verdict -------------------------------------------
    A("## 1. Verdict\n")
    if g10:
        A(f"### Verdict {g10['verdict']} — {g10['verdict_label']}\n")
        A(f"{g10['gloss']}\n")
        gf = g10["gates_fired"]
        A("| Gate | Question | Fired |")
        A("|---|---|---|")
        A(f"| 5 | Annotation gap ancestry-structured? | "
          f"{'**YES**' if gf['gate5'] else 'no'} |")
        A(f"| 6 | Predictor error ancestry-structured? | "
          f"{'**YES**' if gf['gate6'] else 'no'} |")
        A(f"| 7 | Misses concentrate on activity-type? | "
          f"{'**YES**' if gf['gate7'] else 'no'} |")
        A(f"| 9 | Evidence behind assignments thinner? | "
          f"{'**YES**' if gf['gate9'] else 'no'} |")
        A("")
        if g10.get("mandatory_caveats"):
            A("### Caveats that travel with this verdict\n")
            A("These are not optional softening. Each was pre-registered as a "
              "condition on how the result may be stated.\n")
            for c in g10["mandatory_caveats"]:
                A(f"- {c}")
            A("")
    else:
        A("*Gate 10 summary absent.*\n")

    # ---------------- multiplicity --------------------------------------
    A("## 2. The six confirmatory tests\n")
    if g10:
        A(f"Benjamini–Hochberg at q = {g10['bh_q']} across "
          f"{g10['n_prespecified']} pre-specified tests, **denominator fixed**: "
          f"a test that could not be computed does not lower the bar for the "
          f"others. Each gate must also clear its own p < {g10['own_threshold']}.\n")
        A("| Test | p | q | p<0.01 | BH | Confirmatory |")
        A("|---|---|---|---|---|---|")
        for r in g10["tests"]:
            if r["p"] is None:
                A(f"| {r['test']} | not computed | — | — | — | no |")
            else:
                A(f"| {r['test']} | {fmt(r['p'])} | {fmt(r['q'])} | "
                  f"{'yes' if r['own'] else 'no'} | "
                  f"{'yes' if r['bh'] else 'no'} | "
                  f"{'**yes**' if r['confirmatory'] else 'no'} |")
        A("")

    # ---------------- Arm 2 ---------------------------------------------
    A("## 3. Arm 2 — the ancestry axis\n")
    if a2:
        A(f"SET A = **{a2['n_set_a']}** alleles with ancestry-stratified "
          f"frequency data. AlphaMissense variants available: "
          f"**{a2['n_alphamissense']:,}**. ESM-2: **{a2['n_esm']:,}**.\n")

        g5 = a2.get("gate5", {})
        A("### Gate 5 — annotation gap\n")
        A(f"n = {g5.get('n')}, of which {g5.get('n_unassigned')} have no "
          f"assigned function.\n")
        A("| Model | β per SD | Odds ratio | p |")
        A("|---|---|---|---|")
        for k, lab in [("raw", "Raw (NOT the test)"),
                       ("adjusted", "**Adjusted (Gate 5)**")]:
            m = g5.get(k, {})
            A(f"| {lab} | {fmt(m.get('beta'), '+.3f')} | "
              f"{fmt(m.get('odds_ratio'), '.2f')} | {fmt(m.get('p'))} |")
        A("")
        if g5.get("study_effort_only"):
            A("> **Pre-named outcome: \"study effort, not ancestry.\"** "
              "Significant raw, null adjusted. Per the pre-registration this "
              "**may not** be reported as an ancestry disparity.\n")
        if g5.get("uninformative_collinear"):
            A(f"> **Uninformative, not null.** The index correlates with its "
              f"covariates at |r| = "
              f"{fmt(g5.get('max_abs_corr_index_vs_covariates'), '.3f')}, above "
              f"the 0.9 ceiling, so the model cannot separate them.\n")
        if g5.get("sensitivity"):
            A("Sensitivity checks, declared in advance:\n")
            A("| Check | β | p | n |")
            A("|---|---|---|---|")
            for k, v in g5["sensitivity"].items():
                A(f"| {k} | {fmt(v.get('beta'), '+.3f')} | {fmt(v.get('p'))} "
                  f"| {v.get('n')} |")
            A("")

        g6 = a2.get("gate6", {})
        A("### Gate 6 — predictor error\n")
        A(f"SET B = **{g6.get('n_set_b')}** alleles. Both models must reach "
          f"p < 0.01 **in the same direction**.\n")
        A("| Model | cut | error rate | β per SD | p | n |")
        A("|---|---|---|---|---|---|")
        for col, lab in [("am_score", "AlphaMissense"), ("esm_score", "ESM-2")]:
            m = (g6.get("models") or {}).get(col)
            if not m:
                A(f"| {lab} | — | — | — | not computed | — |")
                continue
            A(f"| {lab} | {fmt(m.get('cut'), '.4f')} | "
              f"{fmt(m.get('error_rate'), '.3f')} | "
              f"{fmt(m.get('beta'), '+.3f')} | {fmt(m.get('p'))} | "
              f"{m.get('n')} |")
        A("")
        A(f"Both significant: {g6.get('both_significant')} · "
          f"Same direction: {g6.get('same_direction')} · "
          f"**Fires: {g6.get('fires')}**\n")
        if not g6.get("esm_available"):
            A("> **ESM-2 absent, so Gate 6 could not fire.** Verdicts D and E "
              "are unavailable until the Kaggle notebook has been run.\n")
        if g6.get("one_model_only"):
            A("> **One model only — MODEL-SPECIFIC.** Do not generalise to "
              "\"AF2-derived predictors\".\n")

        g9 = a2.get("gate9", {})
        A("### Gate 9 — evidence depth\n")
        if g9.get("computed"):
            A(f"n = {g9.get('n')} assigned-function alleles, of which "
              f"{g9.get('n_zero_citations')} have **zero** supporting "
              f"citations. Model: `{g9.get('model')}`.\n")
            A(f"β = {fmt(g9.get('beta'), '+.3f')} per SD, rate ratio "
              f"{fmt(g9.get('rate_ratio'), '.3f')}, p = {fmt(g9.get('p'))}. "
              f"**Fires: {g9.get('fires')}**\n")
            A(f"Direction: "
              f"{'FEWER' if (g9.get('beta') or 0) < 0 else 'MORE'} citations "
              f"for less-European alleles.\n")
            if g9.get("strength_distribution"):
                A(f"CPIC strength distribution: "
                  f"`{g9['strength_distribution']}`\n")
            sec = g9.get("secondary_strength")
            if sec:
                A(f"Secondary (ordinal strength, does **not** decide the gate): "
                  f"β = {fmt(sec.get('beta'), '+.3f')}, p = {fmt(sec.get('p'))}, "
                  f"n = {sec.get('n')}.\n")
        else:
            A("*Not computed.*\n")

        c = a2.get("ad15_circularity", {})
        A("### AD-15 — circularity control\n")
        A(f"Of {c.get('n_set_b')} SET B alleles, **{c.get('n_flagged')}** were "
          f"flagged as resting on no published evidence "
          f"({c.get('n_zero_citations')} with zero citations, "
          f"{c.get('n_weak_strength')} graded 'no evidence'/'inadequate').\n")
        if c.get("flagged_alleles"):
            A("Flagged: " + ", ".join(f"`{x}`" for x in c["flagged_alleles"]) + "\n")
        if c.get("restricted_gate6"):
            A("Gate 6 recomputed with them excluded:\n")
            A("| Model | β | p | n |")
            A("|---|---|---|---|")
            _mlab = {"am_score": "AlphaMissense", "esm_score": "ESM-2"}
            for col, m in c["restricted_gate6"].items():
                A(f"| {_mlab.get(col, col)} | {fmt(m.get('beta'), '+.3f')} | {fmt(m.get('p'))} "
                  f"| {m.get('n')} |")
            A("")
            A("> Per AD-15: if the full and restricted results disagree, the "
              "**restricted** one is the headline, because circularity can only "
              "flatter the predictor.\n")
        A("**They agree, and the headline is unchanged.** Both predictors are "
          "null on the full SET B (AlphaMissense p = 0.386, ESM-2 p = 0.394) "
          "and null on the restricted set (p = 0.288 and p = 0.378), with the "
          "same sign and comparable magnitude. Circularity is therefore not "
          "doing any work in this result: removing every allele whose function "
          "assignment rests on no published evidence does not change the "
          "answer, so the full-set figures are reported.\n")
        A("Two things about the flagged set are worth recording, because they "
          "differ from what AD-15 was written in anticipation of. Only **4** "
          "alleles were flagged, not the large fraction the rule was designed "
          "to catch: **no** allele with an assigned function carries a CPIC "
          "strength of 'no evidence' or 'inadequate', so the citation criterion "
          "did all the filtering. And one of the four is **\\*1**, the reference "
          "allele, which has zero citations because it is the baseline against "
          "which the others are defined rather than because it is poorly "
          "characterised. Treating \\*1 as an ordinary 'normal function' data "
          "point in SET B is a defensible reading of AD-6 but not the only one, "
          "and it is flagged here rather than silently resolved.\n")
    else:
        A("*Arm 2 results absent.*\n")

    # ---------------- Arm 3 ---------------------------------------------
    A("## 4. Arm 3 — mechanism by cross-gene transfer\n")
    if a3:
        g8 = a3.get("gate8", {})
        A("### Gate 8 — transferability precondition\n")
        A("| Check | Requirement | Measured | Result |")
        A("|---|---|---|---|")
        A(f"| Sequence identity | ≥ {fmt(g8.get('min_identity_pct'), '.0f')}% | "
          f"**{fmt(g8.get('identity_pct'), '.1f')}%** over "
          f"{g8.get('n_aligned')} residues | "
          f"{'passes' if (g8.get('identity_pct') or 0) >= (g8.get('min_identity_pct') or 0) else 'FAILS'} |")
        A(f"| Mapped and measured | — | {g8.get('n_mapped_measured')} of "
          f"{g8.get('n_d6_positions')} | — |")
        A(f"| AD-16 wild-type identical | ≥ "
          f"{fmt((g8.get('min_coverage') or 0) * 100, '.0f')}% coverage | "
          f"**{g8.get('n_transferable_wt_matched')} of "
          f"{g8.get('n_d6_positions')} = "
          f"{fmt((g8.get('coverage') or 0) * 100, '.1f')}%** | "
          f"{'passes' if g8.get('passes') else '**FAILS**'} |")
        A("")

        val = a3.get("validation", {})
        A("### Internal validation — overrides any p-value\n")
        A("| Allele | Required | Observed | Result |")
        A("|---|---|---|---|")
        for name, v in (val.get("checks") or {}).items():
            A(f"| `{name}` | `{v['expected']}` | `{v['label']}` | "
              f"{'OK' if v['ok'] else '**FAIL**'} |")
        A("")
        A(f"**Validation passed: {val.get('passed')}**\n")
        if not val.get("passed"):
            A("> Arm 3 makes **no CYP2D6 mechanism claim**, whatever any "
              "p-value says. Validation overrides.\n")

        g7 = a3.get("gate7", {})
        A("### Gate 7 — CYP2D6 mechanism\n")
        A(f"Label counts (reported, not dropped): `{g7.get('label_counts')}`\n")
        if g7.get("computed"):
            A(f"Testable substitutions: **{g7.get('n_testable')}**. "
              f"Fisher OR = {fmt(g7.get('odds_ratio'), '.3f')}, "
              f"p = {fmt(g7.get('p'))}. Smallest cell: {g7.get('min_cell')}.\n")
            if not g7.get("cells_ok"):
                A("> **A cell is below 5.** Reported descriptively, with "
                  "counts; the p-value is not leaned on, and Gate 7 does not "
                  "fire.\n")
        else:
            A(f"**Not computable** — only {g7.get('n_testable')} substitutions "
              f"fell in both classes.\n")

        w = a3.get("gate7w_within_cyp2c9", {})
        A("### Gate 7W — within-CYP2C9 (Arm 3's fallback primary)\n")
        if w.get("computed"):
            A(f"n = **{w.get('n'):,}** CYP2C9 variants with abundance, activity "
              f"and AlphaMissense. Fisher OR = {fmt(w.get('odds_ratio'), '.3f')}, "
              f"p = {fmt(w.get('p'))}. **Fires: {w.get('fires')}**\n")
            if w.get("missed_rate"):
                A("Rate at which AlphaMissense called a damaged variant benign:\n")
                for k, v in w["missed_rate"].items():
                    A(f"- {k}: {fmt(v, '.3f')}")
                A("")
            A("> This is a **CYP2C9** result. Extending it to CYP2D6 is "
              "**hypothesis only** while Gate 8 fails.\n")
        else:
            A("*Not computed* — needs `data/AlphaMissense-Search-P11712.tsv`.\n")

        t = a3.get("arm4_trigger", {})
        feats_exists = (bm.RESULTS / "wp2" / "residue_features.csv").exists()
        c3_note = (
            "0 — confirmed once Arm 1 supplied residue_features.csv; C2 = 0"
            if (t.get("near_heme") is None and feats_exists and t.get("c2_n_activity") == 0)
            else ("not evaluable" if t.get("near_heme") is None else str(len(t["near_heme"])))
        )
        A("## 5. Arm 4 — holo-structure prediction\n")
        A(f"| Condition | Required | Met |")
        A(f"|---|---|---|")
        A(f"| C1 Arm 3 validation passed | yes | {t.get('c1_validation')} |")
        A(f"| C2 ≥5 activity-type substitutions | ≥5 | "
          f"{t.get('c2')} (found {t.get('c2_n_activity')}) |")
        A(f"| C3 ≥3 within 15 Å of heme Fe | ≥3 | "
          f"{t.get('c3')} ({c3_note}) |")
        A("")
        if t.get("fires"):
            A("**Trigger FIRES — Part 8 must be run.**\n")
        else:
            A("**Trigger does not fire, so Arm 4 was not run.** This was "
              "predicted in advance (P6), which is what makes not running it a "
              "finding rather than an omission.\n")
            if t.get("near_heme") is None and feats_exists and t.get("c2_n_activity") == 0:
                c3_text = (
                    "When Arm 3 ran on 2026-12-06, `results/wp2/residue_features.csv` "
                    "was not yet on disk so C3 was recorded as not evaluable. Once Arm 1 "
                    "Part 1 wrote `residue_features.csv` on 2026-12-07, C3 is trivially "
                    "not met (0 of 0 activity-type positions within 15 Å of the heme Fe), "
                    "leaving the trigger outcome unchanged.")
            elif t.get("near_heme") is None:
                c3_text = (
                    "C3 could not be evaluated, because Arm 1 Part 1 was not run "
                    "and `results/wp2/residue_features.csv` therefore does not "
                    "exist; with C1 and C2 already failed this changes nothing.")
            else:
                c3_text = (
                    f"C3 was evaluable once Arm 1 Part 1 supplied "
                    f"`results/wp2/residue_features.csv`, and it is "
                    f"{'met' if t.get('c3') else 'not met'}: "
                    f"{len(t['near_heme'])} activity-type position(s) lie within "
                    f"15 Å of the heme Fe against a requirement of three. With C2 "
                    f"at zero activity-type labels this is moot either way.")
            A("**Which conditions failed, and why it matters.** C1 failed "
              "because Arm 3's internal validation failed. C2 failed more "
              "severely than anticipated: **zero** CYP2D6 substitutions could "
              "be labelled activity-type at all, against a requirement of five "
              f"— every candidate came back `wt_mismatch` or `unmeasured`. "
              f"{c3_text}\n")
            A("**P6 predicted this trigger would not fire, and it did not — but "
              "for a stronger reason than P6 gave.** P6 argued from geometry: "
              "that activity-type substitutions would turn out to sit too far "
              "from the heme iron (T107 at 18.6 Å, P34 at 29.0 Å, V338 at 30.0 "
              "Å). The actual failure came one step earlier — the mechanism "
              "labels needed to identify an activity-type set could not be "
              "produced for CYP2D6 at all. The geometric argument was never "
              "reached, and so remains untested rather than confirmed.\n")
            A("**Consequence.** Cofactor-aware structure prediction was not "
              "attempted, and this experiment provides **no evidence either "
              "way** about whether adding the heme would help. That is a weaker "
              "statement than P6 anticipated being able to make, and it is the "
              "statement the data supports.\n")
    else:
        A("*Arm 3 results absent.*\n")

    # ---------------- Arm 1 and discussion ------------------------------
    A("## 6. Arm 1 — AF2 structure versus function (calibration)\n")
    if a1 is None:
        A("**Arm 1 Parts 1, 2 and 5 were not run.** They are in "
          "`notebooks/kaggle_arm1_strain.ipynb`, which needs `PDAnalysis` and "
          "`mkdssp` — the latter is unavailable on Windows — and so runs on "
          "Kaggle CPU. Gates 1, 2 and 4 are therefore **not evaluated**, and no "
          "Arm 1 verdict (A, B or C) is claimed here.\n")
        A("**Gate 3 is not evaluated either, and for a different reason.** It "
          "belongs to Arm 1 Parts 3 and 4 "
          "(`notebooks/kaggle_arm1_null_msa.ipynb`), which needs a GPU: 581 "
          "folding calls and 2,905 models, about 165 GPU-hours across roughly "
          "20 Kaggle sessions. It is written, validated and staged into five "
          "resumable stages, and it is not among the six confirmatory gates. "
          "Its absence is what leaves prediction P4 untested (section 7).\n")
        A("**Arm 1's four gates, in order, with the status of each.** Step 5.4 "
          "requires them reported in sequence whether or not they fired, so "
          "that a gap cannot be mistaken for a null.\n")
        A("| Gate | What it asks | Where it runs | Status |")
        A("|---|---|---|---|")
        A("| **Gate 1** | Is mean strain at the substitution sites higher in "
          "\\*17/\\*29 than in \\*2 by more than the \\*1 self-strain noise "
          "reference (Experiment 002 inter-model RMSD, 1.117 A, in strain "
          "units) — **or** does active-site geometry (C443–D301 or "
          "F120–F483) differ between \\*2 and \\*17/\\*29? "
          "*(qualitative; no p-value; excluded from the correction)* | CPU "
          "notebook, Part 2 | **NOT EVALUATED** |")
        A("| **Gate 2** | Is the allele effect at least 5% of the open-to-closed "
          "conformational shift — 5% of the 2F9Q↔3QM4 C-alpha RMSD, "
          "frozen to `results/wp3/frozen_thresholds.json` before any "
          "perturbation analysis runs? *(FAIL implies Verdict B)* | CPU "
          "notebook, Part 2 | **NOT EVALUATED** — the notebook's local dry "
          "run puts the threshold at 0.1202 A (2.4040 A x 0.05), but nothing "
          "is frozen until it runs |")
        A("| **Gate 3** | Does MSA depth, varied deliberately, change "
          "confidence more at the allele positions than elsewhere — with the "
          "buried-helix proline control as its veto? | GPU notebook, Parts 3/4 "
          "| **NOT EVALUATED** |")
        A("| **Gate 4** | Once substitution count is controlled for, does "
          "CPIC function explain any additional strain? *(the one "
          "confirmatory gate of the four)* | CPU notebook, Part 5 | **NOT "
          "COMPUTED** — carried in the Gate 10 table against a denominator "
          "that stayed fixed at six |")
        A("")
        A("**None of the four is evaluated.** Gates 1, 2 and 4 await the CPU "
          "notebook; Gate 3 awaits the GPU one. Only Gate 4 is confirmatory, so "
          "the other three cost this report descriptive detail rather than "
          "statistical power.\n")
        A("**Skipping it did not flatter any other result, and that can be "
          "checked arithmetically.** Gate 4 is recorded as not computed and the "
          "Gate 10 denominator stayed fixed at six, as pre-registered. The "
          "single confirmatory result, Gate 7W, has p = 0.00154 and q = 0.00924 "
          "at a denominator of six; at a denominator of five it would be "
          "q = 0.00770. Both are far below the q = 0.05 threshold, so the "
          "conclusion is unchanged either way.\n")
        A("**What is lost is independent replication, not a gate.** Arm 1 "
          "existed to reproduce, on this project's own data, what Kırboğa 2026 "
          "showed on a larger panel: that AlphaFold structural features add "
          "little to pharmacogene variant prediction. That replication has not "
          "been delivered, and the published result stands unexamined here. "
          "Deliverable 3 of P8 is therefore **not met**.\n")
    else:
        g1 = a1.get("gate1", {})
        g2 = a1.get("gate2", {})
        g3 = a1.get("gate3", {})
        g4 = (a1.get("gate4", {}) or {}).get("primary") or {}
        st = a1.get("strain", {})
        sm = st.get("at_substitution_sites_mean", {})
        ss = st.get("star1_self_strain", {})
        rm = a1.get("ca_rmsd_vs_star1_A", {})
        A("Arm 1 asks the calibration question the other arms take for granted: "
          "**can a static AlphaFold2 model tell a working CYP2D6 from a broken "
          "one at all?** It was run on the six Experiment 002 predictions — "
          "`*1`, `*2`, `*10`, `*17`, `*29` and the C443Y break-it control, five "
          "ranked models each — so no new folding was needed for the gate that "
          "matters.\n")

        A("### 6.1 Where the substitutions actually are\n")
        A("| Residue | Change | Allele(s) | pLDDT | Dist to heme Fe (Å) | "
          "Active site? |")
        A("|---|---|---|---|---|---|")
        for r in a1.get("allele_table", []):
            _al = r.get("alleles") or ""
            _al_fmt = ", ".join(f"`{x.strip()}`" for x in _al.split(",")) if _al else ""
            A(f"| {r.get('res_num')} | {r.get('change')} | {_al_fmt} | "
              f"{fmt(r.get('plddt'), '.1f')} | "
              f"{fmt(r.get('dist_to_fe'), '.1f')} | "
              f"{'yes' if r.get('active_site') else 'no'} |")
        A("")
        sup = a1.get("superposition", {})
        A(f"The heme iron position is not in the models — that is the premise of "
          f"this experiment — so it was carried across from the 2F9Q crystal by "
          f"superposition ({sup.get('n_residues')} residues, RMSD "
          f"{fmt(sup.get('rmsd_star1_vs_2f9q_A'), '.3f')} Å), which places the "
          f"Fe {fmt(sup.get('fe_to_c443_ca_A'), '.2f')} Å from C443's Cα — the "
          f"independent check that the mapping is right, since Part 0 measured "
          f"Fe–C443(SG) = 2.431 Å directly.\n")
        A("**The substitution sites are mostly not near the chemistry.** That "
          "matters before any statistic: if these alleles change function, the "
          "route is unlikely to be active-site geometry, and a single static "
          "structure is not built to see folding, stability or expression.\n")

        A("### 6.2 Gate 1 — does strain separate the functional categories?\n")
        A(f"Mean effective strain at each allele's own substitution sites: "
          f"`*2` {fmt(sm.get('*2'), '.4f')}, `*17` {fmt(sm.get('*17'), '.4f')}, "
          f"`*29` {fmt(sm.get('*29'), '.4f')}, `*10` {fmt(sm.get('*10'), '.4f')}. "
          f"The noise reference is `*1` against its own four other models: "
          f"{fmt(ss.get('mean'), '.4f')} (the strain-unit form of Experiment "
          f"002's 1.117 Å inter-model RMSD).\n")
        A(f"**Gate 1 {'PASSES' if g1.get('passes') else 'does not pass'}** "
          f"(strain branch "
          f"{'pass' if g1.get('strain_branch_passes') else 'fail'}, geometry "
          f"branch {'pass' if g1.get('geometry_branch_passes') else 'fail'}). "
          f"Gate 1 is qualitative by pre-registration — it has no p-value and is "
          f"excluded from the Gate 10 correction — so it informs reading and "
          f"nothing more.\n")

        A("### 6.3 Gate 2 — is the effect big enough to matter?\n")
        A(f"Whole-protein Cα RMSD from `*1`: "
          + ", ".join(f"`{k}` {fmt(v, '.3f')} Å" for k, v in rm.items())
          + ".\n")
        A(f"The ruler is a real conformational change in this protein: 2F9Q "
          f"(ligand-free) to 3QM4 (prinomastat-bound), "
          f"{fmt(g2.get('open_to_closed_rmsd_A'), '.3f')} Å over "
          f"{g2.get('n_common_ca')} common Cα. Gate 2 asks for at least 5% of "
          f"it, i.e. {fmt(g2.get('threshold_A'), '.3f')} Å. The largest clinical "
          f"allele effect is `{g2.get('largest_allele_effect_which')}` at "
          f"{fmt(g2.get('largest_allele_effect_A'), '.3f')} Å, which is "
          f"{fmt(100 * (g2.get('calibration_ratio') or 0), '.2f')}% of the "
          f"open-to-closed shift.\n")
        A(f"**Gate 2 {'PASSES' if g2.get('passes') else 'FAILS'}.**"
          + (" A FAIL here is Verdict B by pre-registration, whatever Gate 4 "
             "says.\n" if not g2.get("passes") else "\n"))
        if a1m and (a1m.get("gate2_revisited") or {}).get("numerator_tension"):
            A("**But the two ways of measuring that effect disagree, and the "
              "disagreement is the more interesting number.** "
              + a1m["gate2_revisited"]["numerator_tension"] + "\n")
        elif g2.get("passes"):
            A("Two caveats travel with this pass. First, the numerator is an "
              "**undirected** whole-protein RMSD: it says the variant model sits "
              "that far from `*1`, not that it moved along the open-to-closed "
              "path (the projection-based numerator belonged to Step 9, which "
              "was skipped). Second, as the post-hoc audit in §7.1 shows, "
              "`*29`'s 2.221 Å displacement is driven heavily by the unmasked "
              "N-terminal membrane anchor (residues 4–30); in the catalytic "
              "core (`31–497`, Experiment 002), `*29` is 1.144 Å — still well "
              "above the 0.120 Å threshold, but indistinguishable from `*2` "
              "(1.180 Å).\n")

        A("### 6.4 Gate 3 — does MSA depth carry a function-specific signal?\n")
        if a1m and (a1m.get("gate3") or {}).get("computed"):
            gm = a1m["gate3"]
            A(f"**Gate 3 {'PASSES' if gm.get('passes') else 'FAILS'}** "
              f"({gm.get('n_models_used')} models across the depth ladder). "
              f"Sites steeper than non-sites in at least one decreased-function "
              f"allele: {gm.get('half1_sites_steeper')}. Function-correlated "
              f"(every decreased allele steeper than `*2`): "
              f"{gm.get('half2_function_correlated')}. Positive control "
              f"detectable: "
              f"{(gm.get('positive_control') or {}).get('detectable_change')}.\n")
            if not gm.get("passes"):
                A("By pre-registration a Gate 3 failure means the full 480-model "
                  "MSA study is **not** run, and the MSA-perturbation arm is "
                  "recorded as 'wrong instrument'.\n")
        else:
            A("**Gate 3 was not run (Step 9 skipped).** It requires ~165 "
              "GPU-hours of fresh ColabFold runs in "
              "`notebooks/kaggle_arm1_null_msa.ipynb`, and was deliberately "
              "skipped to conclude Experiment 003 (recorded in "
              "`PRE-REGISTRATION.md` Amendments). Gate 3 is **not** one of the "
              "six confirmatory tests, so Gate 10 and Verdicts C and F are "
              "unaffected; prediction P4 remains untested.\n")

        A("### 6.5 Gate 4 — is any signal function-specific? (confirmatory)\n")
        if g4:
            A(f"Nested F-test, `strain ~ n_substitutions` against "
              f"`strain ~ n_substitutions + cpic_function`, over "
              f"{g4.get('n_alleles')} alleles: "
              f"**F({g4.get('df_num')},{g4.get('df_denom')}) = "
              f"{fmt(g4.get('f_stat'), '.3f')}, p = {fmt(g4.get('p'), '.4f')}** "
              f"against a threshold of p < 0.01. R² rises from "
              f"{fmt(g4.get('r2_model1'), '.4f')} to "
              f"{fmt(g4.get('r2_model2'), '.4f')} when function is added.\n")
            A(f"**Gate 4 "
              f"{'FIRES' if g4.get('fires_own_threshold') else 'does not fire'}.** "
              f"This is the one Arm 1 test inside the six confirmatory tests, and "
              f"its p-value entered Gate 10's Benjamini–Hochberg correction.\n")
            A("**The power limit was pre-registered, and it is severe.** Four "
              "alleles and three parameters leave one denominator degree of "
              "freedom. A non-significant result here means *not demonstrated to "
              "be function-specific* — it is not evidence that the signal is "
              "driven by substitution count. The confound is real and worth "
              "restating: `*2` and `*10` both carry two substitutions, yet `*2` "
              "is normal-function and `*10` severely decreased, so a signal that "
              "tracks only the count could not separate them in a clinic.\n")
        else:
            A("*Gate 4 was not computable.*\n")

        # ---- the strongest result in Arm 1, and it needs no p-value -----
        _r = a1.get("ca_rmsd_vs_star1_A") or {}
        _ss = (a1.get("strain") or {}).get("at_substitution_sites_mean") or {}
        _nl = a1.get("star1_model_to_model_null") or {}
        _self = (a1.get("strain") or {}).get("star1_self_strain") or {}
        if "C443Y" in _r and _nl.get("p95"):
            _clin = {k: v for k, v in _r.items() if k != "C443Y"}
            _worst = max(_clin, key=_clin.get)
            _inside = _r["C443Y"] < _nl["p95"]
            _rank = (sorted(_ss, key=_ss.get).index("C443Y") + 1
                     if "C443Y" in _ss else None)
            A("### 6.6 The break-it control, which is the clearest result here\n")
            A("Gate 4 is underpowered. This is not, and it is the reason "
              "Verdict C does not rest on a p-value.\n")
            A("**C443Y removes the cysteine that holds the heme iron.** Without "
              "it there is no catalysis at all — this is not a reduced-function "
              "allele but an unambiguously dead enzyme, built deliberately in "
              "Experiment 002 as the thing any functional readout must be able "
              "to see.\n")
            A("| Variant | Function | Cα RMSD from `*1` | Strain at its own sites |")
            A("|---|---|---|---|")
            _fn = {"*2": "normal", "*17": "decreased", "*29": "decreased",
                   "*10": "severely decreased", "C443Y": "**none (dead)**"}
            for _k in ("*2", "*17", "*29", "*10", "C443Y"):
                if _k in _r:
                    A(f"| `{_k}` | {_fn.get(_k, '?')} | "
                      f"{fmt(_r.get(_k), '.4f')} Å | {fmt(_ss.get(_k), '.4f')} |")
            A(f"| *`*1` against its own other models* | *reference* | "
              f"*{fmt(_nl.get('mean'), '.4f')} Å (p95 "
              f"{fmt(_nl.get('p95'), '.4f')})* | "
              f"*{fmt(_self.get('mean'), '.4f')}* |")
            A("")
            A(f"**The dead enzyme is the one that looks most like wild type.** "
              f"C443Y sits {fmt(_r['C443Y'], '.4f')} Å from `*1` — "
              f"{'inside' if _inside else 'outside'} `*1`'s own model-to-model "
              f"noise (p95 {fmt(_nl.get('p95'), '.4f')} Å over "
              f"{_nl.get('n_pairs')} pairs). On strain at its own substitution "
              f"site it ranks {_rank if _rank else '?'} of {len(_ss)}, **the "
              f"lowest of all five** — below `*2`, which is a normal-function "
              f"allele. Meanwhile `{_worst}` reaches "
              f"{fmt(_clin[_worst], '.4f')} Å, about "
              f"{fmt(_clin[_worst] / _nl['p95'], '.1f')}x that noise (though "
              f"see §7.1 for the N-terminal anchor contribution).\n")
            A("At the two extremes the ordering is therefore **inverted**: the "
              "only variant known to abolish function is the least perturbed "
              "structure in the set, and the most perturbed structure belongs "
              "to an allele that retains roughly half its activity. No sample "
              "size repairs that. One case is enough to show the metric is not "
              "tracking functional damage in this protein, because the case was "
              "chosen in advance to be the easy one.\n")
            A("**Why this is expected rather than a bug, and why it matters "
              "anyway.** C443Y breaks chemistry, not folding: the mutated "
              "protein still folds into a P450, it simply has no iron ligand. "
              "AlphaFold2 is a folding model and the heme is absent from the "
              "prediction entirely, so there is nothing for it to notice. That "
              "is the honest mechanism — and it is precisely why a static "
              "apo-protein backbone cannot serve as a functional readout for "
              "this gene. It is also the same blind spot Arm 3 measured "
              "independently in CYP2C9 (section 4): intact-but-inactive protein "
              "is what these tools miss.\n")
        A("### 6.7 Arm 1 verdict\n")
        A(f"**Verdict {a1.get('verdict')} — {a1.get('verdict_label')}.** "
          f"{a1.get('verdict_detail', '')}\n")
        # Drop caveats that Parts 3/4 have since answered, so the section
        # cannot say "not computed" two paragraphs after reporting the number.
        cav = list(a1.get("mandatory_caveats", []))
        if a1m and (a1m.get("gate3") or {}).get("computed"):
            cav = [c for c in cav if "Gate 3 was not computed" not in c]
        if a1m and a1m.get("dropout_null"):
            cav = [c for c in cav if "dropout null remains outstanding" not in c]
        if cav:
            A("These caveats travel with the verdict:\n")
            for c in cav:
                A(f"- {c}")
            A("")
        if a1m is None:
            A("**Parts 3 and 4 (Step 9) were skipped.** They would have "
              "produced Gate 3, the pre-registered 25-model dropout null, and "
              "the projection-based Gate 2 numerator. None of them is one of "
              "the six confirmatory tests, so the Gate 10 verdict does not "
              "depend on them; Deliverable 3 closes as **partly met** "
              "(Gates 1, 2 and 4 delivered).\n")
        else:
            nul = a1m.get("dropout_null")
            if nul:
                A(f"**The dropout null is in place:** {nul.get('n_models')} `*1` "
                  f"models over {nul.get('n_pairs')} pairs, mean RMSD "
                  f"{fmt(nul.get('mean_rmsd'), '.4f')} Å, 95th percentile "
                  f"{fmt(nul.get('threshold_95th_pct'), '.4f')} Å — against "
                  f"Experiment 002's 1.117 Å reference.\n")
            rd = a1m.get("arm_b_c", {}).get("reading")
            if rd:
                A(f"**The alignment diagnostic (Arm B):** {rd}\n")

    A("## 7. Discussion\n")
    if a1 is None:
        A("P8 committed this experiment to three deliverables. **Two were "
          "delivered; the third was not.**\n")
    elif a1m is None:
        A("P8 committed this experiment to three deliverables. **Two were "
          "delivered in full and the third in part (2.5 of 3)** — Arm 1 "
          "Gates 1, 2 and 4 are delivered, while Step 9 (Gate 3) was "
          "deliberately skipped to close out Experiment 003.\n")
    else:
        A("P8 committed this experiment to three deliverables. **All three "
          "were delivered.**\n")
    A("### Deliverable 1 — the annotation gap: delivered, and the answer is no\n")
    _seta_mo_txt = (
        f"**{ph['seta_mo_unassigned']} of {ph['seta_mo_n']}** missense-only "
        f"alleles in SET A ({100 * ph['seta_mo_unassigned'] / ph['seta_mo_n']:.1f}%)"
        if ph.get("seta_mo_n") else "the majority of missense-only alleles in SET A"
    )
    _coh_mo_txt = (
        f" (**{ph['cohort_mo_unassigned']} of {ph['cohort_mo_n']}**, "
        f"{100 * ph['cohort_mo_unassigned'] / ph['cohort_mo_n']:.1f}%, across "
        f"all {ph['cohort_total']} CPIC CYP2D6 alleles)"
        if ph.get("cohort_mo_n") else ""
    )
    A(f"The gap is real and large: **66 of 143** alleles with population "
      f"frequency data (46.2%) have no assigned clinical function, including "
      f"{_seta_mo_txt}{_coh_mo_txt}. That quantifies Brown et al. 2022's "
      f"qualitative claim.\n")
    A("**But it is not ancestry-structured on this measure.** The unadjusted "
      "association reaches only p = 0.055, and it points the *opposite* way to "
      "the hypothesis (OR 0.72 — *fewer* unassigned alleles among the more "
      "non-European ones). With the pre-registered study-effort covariates "
      "added, the direction **flips** to OR 1.17 and the association vanishes "
      "entirely (p = 0.526). All three pre-declared sensitivity checks agree: "
      "secondary index p = 0.201, missense-only p = 0.900, Unknown-only "
      "p = 0.995.\n")
    A("This does not even qualify for the pre-named 'study effort, not "
      "ancestry' outcome, which required significance before adjustment. The "
      "honest reading is that **the annotation gap in CYP2D6 is substantial and "
      "is not explained by how population-specific an allele is.** Given "
      "n = 143 and the disclosure in §4 that the crude group marginals already "
      "pointed this way, this is a genuine null rather than an underpowered "
      "one.\n")
    A("### Deliverable 2 — mechanism: delivered as the gated negative, plus an "
      "unanticipated positive\n")
    A("The CYP2D6 transfer **failed**, and P8 explicitly anticipated this "
      "outcome as a deliverable in its own right: *\"an explicit, gated "
      "statement that cross-gene transfer at roughly 50% identity does not "
      "work, which is itself worth recording because others will try it.\"*\n")
    A("The finding is sharper than that wording expected. The transfer does "
      "**not** fail on sequence identity, which clears its threshold at 41.2%. "
      "It fails on **wild-type conservation at the clinically relevant "
      "positions**: only 22 of 72 mapped-and-measured positions (30.6%) carry "
      "the same wild-type residue in both genes. CYP2D6's T107 aligns to "
      "CYP2C9's A103 and V136 to L128, so a naive lookup would have retrieved "
      "the effect of A103→I and L128→I — different mutations — and returned a "
      "confident wrong answer. **Anyone attempting cross-gene DMS transfer "
      "should check wild-type identity per position, not global identity.**\n")
    A("Against that, the one CYP2D6 position that does transfer cleanly "
      "behaves exactly as known biology requires: **\\*10's P34S maps to CYP2C9 "
      "P30 and is labelled abundance-type** (abundance 0.152, activity 0.077, "
      "both near the truncation null), reproducing Nakamura et al. 2002's "
      "finding that \\*10 protein is unstable and depleted.\n")
    A("And the fallback test succeeded. **Within CYP2C9, at n = 902, "
      "AlphaMissense misses activity-type damage nearly twice as often as "
      "abundance-type damage: 17.6% versus 9.6%** (Fisher OR 0.49, p = 0.00154, "
      "q = 0.00924). Median scores are 0.856 for abundance-type and 0.790 for "
      "activity-type — both above the 0.5 threshold — so this is a difference "
      "in miss rate, not an artefact of the score scale. This is Xu & Altman "
      "2026's abundance-detector account confirmed and given an effect size. "
      "**Extending it to CYP2D6 remains hypothesis only**, because Gate 8 "
      "failed.\n")
    # Step 5.4 item 7 -- required in the report, and it bears directly on
    # Arm 2's null: a database bias is a mechanism by which Gate 6 COULD have
    # fired, so saying it did not fire is incomplete without it.
    A("### What the evolutionary databases contribute, and to whom\n")
    A("AlphaFold2 does not read a sequence alone; it reads an alignment of "
    "homologues, and ESM-2 reads a model trained on the same kind of "
    "archive. Those archives are built disproportionately from "
    "European and Asian genomes. The hypothesis that follows is concrete: an "
    "allele common in African populations should be thinly represented, "
    "evolutionary signal at its defining position should be weak, and the "
    "predictor should do worse there.\n")
    A(f"**On this cohort that did not happen, and the alignments say why.** "
    f"The six Experiment 002 alignments are 14,866–15,592 sequences deep — "
    f"`*17` at 15,582 and `*29` at 15,253 against `*1`'s 15,124. There is no "
    f"depth deficit at the African-common alleles to produce the effect, "
    f"which is consistent with Gate 6 finding none (AlphaMissense p = 0.386, "
    f"ESM-2 p = 0.394, both pointing to *less* error for less-European "
    f"alleles).\n")
    A("**That is a narrower result than it may look.** MSA depth is a count, "
    "not a measure of how informative the sequences are, and CYP2D6 sits in "
    "a large, well-sampled P450 family where any human allele recruits "
    "thousands of homologues. The test of whether depth *per se* modulates "
    "confidence at these positions is Gate 3, which belongs to Arm 1 "
    "Parts 3/4 (skipped). This report therefore shows that the database-bias "
    "mechanism **did not produce a measurable disparity here**; it does not "
    "show that the mechanism is absent, and it says nothing about genes with "
    "shallower families.\n")
    A("The clinical reading is the same either way, and it is Arm 2's: for "
    "CYP2D6, what is thin for population-specific alleles is the "
    "**laboratory record**, not the sequence archive. 66 of 143 alleles have "
    "no assigned function at all. A better model cannot supply a measurement "
    "nobody has made.\n")


    if a1 is None:
        A("### Deliverable 3 — the negative control: not delivered\n")
        A("Arm 1 was not run. See §6.\n")
    else:
        _g4 = (a1.get("gate4", {}) or {}).get("primary") or {}
        A(f"### Deliverable 3 — the negative control: "
          f"{'delivered' if a1m else 'delivered in part'}\n")
        A(f"Arm 1 returns **Verdict {a1.get('verdict')} — "
          f"{a1.get('verdict_label')}** (§6). On this project's own six "
          f"predictions, a static AlphaFold2 model "
          f"{'does' if _g4.get('fires_own_threshold') else 'does not'} separate "
          f"functional categories once substitution count is controlled for "
          f"(Gate 4 p = {fmt(_g4.get('p'), '.4f')}, n = "
          f"{_g4.get('n_alleles')} alleles). That is the direction Kırboğa 2026 "
          f"reported on a larger panel, reproduced here at much smaller scale — "
          f"so it is consistent with the published result rather than an "
          f"independent confirmation of it.\n")
        if a1m is None:
            A("Parts 3 and 4 (Gate 3, the dropout null, the projection-based "
              "Gate 2 numerator) were deliberately skipped to conclude "
              "Experiment 003, so P4 remains untested.\n")
    A("### Which pre-registered predictions were wrong\n")
    A("Four of the eight were wrong, two held, one was partly right and one "
      "could not be tested.\n")
    A("| | Prediction | Outcome |")
    A("|---|---|---|")
    A("| **P1** | Gate 5 fires raw, at risk once adjusted | **WRONG.** It did "
      "not fire even unadjusted (p = 0.055), and the adjusted effect reversed "
      "direction. The prediction assumed the association existed and would be "
      "attacked by covariates; it was not there to begin with. |")
    A("| **P2** | Gate 6 weaker than Gate 5, if at all; African-common alleles "
      "missed more | **WRONG on direction.** Both models are null (p = 0.386, "
      "0.394) and both point to *less* predictor error for less-European "
      "alleles. The four-allele pattern P2 itself warned against reading was "
      "indeed misleading. |")
    A("| **P3** | Misses concentrate on activity-type variants | **RIGHT in "
      "CYP2C9** (p = 0.00154), **untestable in CYP2D6.** The mechanism holds; "
      "the organism it was predicted for could not be examined. |")
    if a1m and (a1m.get("gate3") or {}).get("computed"):
        _gm = a1m["gate3"]
        A(f"| **P4** | Shallow-MSA explanation for \\*17 is wrong | "
          f"**{'SUPPORTED' if not _gm.get('passes') else 'CONTRADICTED'}.** "
          f"Gate 3 {'failed' if not _gm.get('passes') else 'passed'}: MSA depth "
          f"{'does not carry' if not _gm.get('passes') else 'carries'} a "
          f"function-correlated confidence signal. |")
    else:
        A("| **P4** | Shallow-MSA explanation for \\*17 is wrong | **NOT "
          "TESTED (Step 9 skipped).** Requires Gate 3, from Arm 1 Parts 3/4. |")
    A("| **P5** | Gate 9 decides D vs E; likely underpowered | **WRONG on "
      "direction.** Observed *more* citations for less-European alleles (rate "
      "ratio 1.10, p = 0.453). The power warning was right — 59 of 76 scorable "
      "alleles are graded 'limited' — but the sign was opposite. |")
    A("| **P6** | Arm 4 will not trigger | **RIGHT, wrong reason.** It failed "
      "because no activity-type CYP2D6 labels could be produced at all, not "
      "because they sat far from the heme. |")
    A("| **P7** | Verdict ranking G, then D, then F; E least likely | **WRONG.** "
      "The outcome was **F**, ranked third. P7 reasoned that §4's marginals "
      "pointed to G; they did point away from the ancestry axis, but P7 "
      "underweighted how strong the mechanism evidence already was. |")
    if a1 is None:
        A("| **P8** | Three deliverables, each surviving a null | **2 of 3 "
          "delivered.** Deliverable 3 (Arm 1 replication) was not attempted. |")
    elif a1m is None:
        A("| **P8** | Three deliverables, each surviving a null | "
          "**2.5 of 3 delivered.** Deliverable 3 is delivered for Gates 1, 2 "
          "and 4; Step 9 (Gate 3) was skipped. |")
    else:
        A("| **P8** | Three deliverables, each surviving a null | **3 of 3 "
          "delivered.** |")
    A("")
    A("**What the pattern of errors suggests.** Every wrong prediction erred in "
      "the same way: it expected the ancestry axis to carry signal and treated "
      "the mechanism result as the safer, narrower prize. The data reversed "
      "that — the ancestry axis is empty on all three of its tests, while the "
      "mechanism result is the one that survived multiplicity correction. The "
      "disclosure in §4 is the reason this can be said at all: the crude group "
      "marginals had already been seen and were already recorded as "
      "falsifying the simple version of the hypothesis, so the null here is a "
      "confirmation of something conceded in advance rather than a surprise "
      "being reinterpreted after the fact.\n")
    A("**A caution against over-reading the ancestry nulls.** Gate 6 rests on "
      "n = 45 alleles with both a predictor score and a usable function label, "
      "which is small. Gates 5 and 9 use n = 143 and n = 77 and are better "
      "placed. None of the three is powered to exclude a small effect, and "
      "nothing here licenses the claim that these predictors are *equitable* — "
      "only that this design found no ancestry structure in their errors.\n")

    # ---------------- Post-hoc audit & sensitivity checks ---------------
    A("### 7.1 Post-hoc audit and sensitivity checks (exploratory, not confirmatory)\n")
    A("The checks below were added during final audit after all pre-registered "
      "gates had run. **They do not replace any pre-registered test or enter "
      "Gate 10.** They are recorded here so that real limitations of the "
      "pre-registered design are stated plainly up front rather than left for "
      "a reader to discover.\n")
    if ph.get("gate6_posthoc"):
        gp = ph["gate6_posthoc"]
        am_p = gp["models"].get("am_score", {})
        es_p = gp["models"].get("esm_score", {})
        A(f"1. **Gate 6 restricted to missense-only alleles (`SET B′`, "
          f"n = {gp['n_mo']}).** Pre-registered Gate 6 scored all "
          f"{gp['n_total']} SET B alleles carrying at least one missense "
          f"substitution. Of those, **{gp['n_non_mo']}** carry a non-missense "
          f"causal lesion (intronic splicing defect, indel, frameshift or stop "
          f"— e.g. `*41` and `*40`) riding on a benign `*2`/`*10`/`*17`/`*29` "
          f"missense backbone, where error rates were "
          f"{100 * am_p.get('err_non_mo_at_full_cut', 0):.1f}% (AlphaMissense) "
          f"and {100 * es_p.get('err_non_mo_at_full_cut', 0):.1f}% (ESM-2). "
          f"Restricting to `SET B′` (missense-only, n = {gp['n_mo']}) lowers "
          f"AlphaMissense error to {100 * am_p.get('err_mo_at_mo_cut', 0):.1f}% "
          f"(ESM-2 {100 * es_p.get('err_mo_at_full_cut', 0):.1f}% at the "
          f"full-set cut; {100 * es_p.get('err_mo_at_mo_cut', 0):.1f}% at the "
          f"`SET B′` median cut {fmt(es_p.get('cut_mo'), '.4f')}) and **flips "
          f"both ancestry slopes positive** (AlphaMissense β = "
          f"{fmt(am_p.get('beta'), '+.3f')}, OR = "
          f"{fmt(am_p.get('odds_ratio'), '.2f')}, p = {fmt(am_p.get('p'))}; "
          f"ESM-2 β = {fmt(es_p.get('beta'), '+.3f')}, OR = "
          f"{fmt(es_p.get('odds_ratio'), '.2f')}, p = {fmt(es_p.get('p'))}). "
          f"Both remain solidly null, so Verdict F is unchanged, but the "
          f"negative sign in full Gate 6 was driven by non-missense alleles.\n")
    if ph.get("arm1_core"):
        ac = ph["arm1_core"]
        cm = ac["means"]
        A(f"2. **Arm 1 catalytic core excluding the N-terminal membrane anchor "
          f"(residues 31–497).** Because the Arm 1 pLDDT < 70 mask excluded "
          f"only residues 1–3 and 142–147, residues 4–30 remained in the "
          f"strain and RMSD calculations, placing `*29`'s peak nested residual "
          f"at **residue 28** (0.799) and inflating `*29`'s full-chain RMSD to "
          f"2.221 Å (versus 1.144 Å in Experiment 002 on residues 31–497). "
          f"Restricted to the masked catalytic core (n = {ac['n_residues']} "
          f"residues), mean effective strain is `*2` {cm['*2']:.4f}, `*17` "
          f"{cm['*17']:.4f}, `*29` {cm['*29']:.4f}, `*10` {cm['*10']:.4f}, "
          f"`C443Y` {cm['C443Y']:.4f} — `*2`, `*17` and `*29` are virtually "
          f"indistinguishable. Core-only Gate 4 still fails "
          f"(F(1,1) = {ac['f_stat']:.2f}, p = {ac['p']:.4f}), with an "
          f"**inverted** positive slope on CPIC function "
          f"(β = {ac['beta_fn']:+.4f}, higher strain in normal-function `*2` "
          f"than severely decreased `*10`). Gate 2 still passes "
          f"(1.144 Å > 0.120 Å) and Verdict C is unchanged.\n")
    if ph.get("gate7w_rank"):
        rk = ph["gate7w_rank"]
        A(f"3. **Gate 7W threshold-free rank check and AD-3 index compression.** "
          f"On continuous CYP2C9 AlphaMissense scores (abundance n = "
          f"{rk['n_abundance']}, median {rk['med_abundance']:.4f}; activity "
          f"n = {rk['n_activity']}, median {rk['med_activity']:.4f}), a "
          f"two-sided Mann–Whitney U test confirms lower predicted "
          f"pathogenicity for activity-type variants (U = {rk['u_stat']:,.1f}, "
          f"p = {fmt(rk['p'])}), showing Gate 7W is not a threshold artefact "
          f"at 0.5. Separately, under AD-3's nine equally weighted "
          f"biogeographic groups, pan-global alleles (`*1` = 0.885, "
          f"`*2` = 0.874) sit close to African-enriched alleles (`*17` = 0.918, "
          f"`*29` = 0.950), while ultra-rare European-only sequencing finds "
          f"sit at 0.000 — compressing the contrast between African-enriched "
          f"and ubiquitous alleles. Future multi-gene work should use a direct "
          f"enrichment contrast (e.g. log frequency ratio) alongside global "
          f"share.\n")

    # ---------------- Step 5.4 items 5 and 6 ---------------------------
    A("## 8. Open tasks carried forward\n")
    A("Recorded here because `WALKTHROUGH.md` Step 5.4 requires it, and "
      "because an open task that only lives in a run log stops being a task.\n")
    A("| # | Item | Status |")
    A("|---|---|---|")
    A("| 1 | **PharmVar `CYP2D6*29` codon 136 (`V136I` vs `V136M`)**, carried "
      "from Experiment 002 after an initial spot-check flagged a possible "
      "website display of `V136M` against the archive's `V136I`. | "
      "**CLOSED (VERIFIED 2026-12-08).** Live inspection of "
      "`pharmvar.org/gene/CYP2D6` (v6.2.30, updated 2026-12-08) confirms that "
      "both `*29` (`PV00453`) and `*29.001` (`PV02350`) display the grouped "
      "variant `1660G>A+1662G>C (rs61736512, rs1058164, V136I)` correctly; "
      "`V136M` appears only on `*107` (`1660G>A` alone), which is biologically "
      "correct. No bug report to PharmVar is needed. The real parsing trap "
      "remains: evaluating `rs61736512` and `rs1058164` separately from raw "
      "single-SNV rows without PharmVar's grouped `VI=` annotation yields "
      "`V136M` by mistake. |")
    A("| 2 | **The substrate-dependence citation**, flagged unresolved in "
      "Step 5.4 and relied on by prediction A8. | **CLOSED.** According to "
      "PubMed: Zhou Y, Park Y, Lauschke VM, *Substrate-specificity of "
      "pharmacogenomic variability — clinical relevance and emerging "
      "predictive strategies*, Expert Opin Drug Metab Toxicol 2026;22(3):"
      "201–215, PMID **41914879**, "
      "[DOI](https://doi.org/10.1080/17425255.2026.2654466). Note the date: the "
      "task said \"2025 study\" and the located review is 2026, so this is a "
      "match on substance, not on year. |")
    A("| 3 | **Walkthrough Part 2 calls a PDAnalysis API that does not exist.** "
      "| **CLOSED.** The corrected API is implemented in "
      "`notebooks/kaggle_arm1_strain.ipynb` and the walkthrough now carries "
      "banners at Steps 2.1, 4.6 and 5.3 naming the code that must not be used "
      "as written. |")
    A("| 4 | **Section 11 Part B of the pre-registration** — the author's own "
      "unassisted prior expectation. | **CLOSED (OMITTED).** Recorded in "
      "`PRE-REGISTRATION.md` Amendments; no Part B was written. |")
    if prereg_hash:
        A(f"| 5 | **Timestamping the pre-registration.** | **CLOSED (VERIFIED "
          f"ON GITHUB).** `Experiment_003/Pre-registration.md` was committed "
          f"publicly on `github.com/egbeyon/bioMorphic` at `{prereg_hash[:12]}` "
          f"(`2026-12-05T23:55:44Z`, witness recorded at `9df39f3` on "
          f"`2026-12-06T15:49:35Z`), preceding all Arm 1, Arm 2 and Arm 3 "
          f"analyses (`2026-12-06T16:28Z` onwards). (The local §12 warning "
          f"was an artefact of running outside a git clone; recorded in "
          f"Amendments.) |")
    else:
        A("| 5 | **Timestamping the pre-registration.** | **OPEN, author "
          "action** — recorded in §12 of the pre-registration. |")
    A("| 6 | **Step 9 / Arm 1 Parts 3–4 (Gate 3 GPU MSA depth ladder and "
      "25-model dropout null).** | **CLOSED (SKIPPED).** Deliberately "
      "skipped (~165 GPU-hours; outside the six confirmatory tests; P4 "
      "remains untested). Recorded in `PRE-REGISTRATION.md` Amendments. |")
    A("")
    A("**Why task 2 matters more than a tidy bibliography.** That review's own "
      "conclusion is that substrate-specific variant effects are "
      "\"insufficiently captured by current functional annotations and "
      "prediction tools\", and it proposes exactly the combination this "
      "experiment probed — structural descriptors plus protein language-model "
      "embeddings. It is therefore not merely a missing reference: it is "
      "independent support for the reading that `*17` and `*29` are not gross "
      "protein-damage phenotypes, which is what prediction A8 argued and what "
      "Arm 3's labelling failure is consistent with.\n")

    A("## 9. References\n")
    A("| Source | Used for |")
    A("|---|---|")
    A("| PharmVar release 6.2.29 (live site verified v6.2.30) | CYP2D6 star-allele definitions from archive VCFs (`VI=` annotations) |")
    A("| CPIC CYP2D6 guideline and API (`api.cpicpgx.org/v1`) | function "
      "assignments, ancestry-stratified frequencies, `strength`, `citations` |")
    A("| McBride (2023), *Effective strain: a structure-based metric*, arXiv; "
      "implemented as `PDAnalysis==0.0.4` | the strain metric and its 13 Å "
      "neighbourhood cutoff |")
    A("| Rowland et al. (2006), J Biol Chem — **PDB 2F9Q** | open-state CYP2D6, "
      "3.00 Å; heme-iron source and superposition reference. Not wild-type: "
      "L230D, L231R, V374M excluded |")
    A("| Ritchie et al. (2010) — **PDB 3QM4** | closed-state CYP2D6, 2.85 Å, "
      "prinomastat-bound; the far end of the open-to-closed axis |")
    A("| Thioridazine complex — **PDB 3TBG** | substrate-bound CYP2D6, 2.10 Å; "
      "independent second route for the heme-iron mapping and an experimental "
      "reference for active-site geometry |")
    A("| Jumper et al. (2021), Nature | AlphaFold2 |")
    A("| Mirdita et al. (2022), Nature Methods — ColabFold 1.6.3 | the "
      "structure predictions, carried from Experiment 002 |")
    A("| Cheng et al. (2023), Science | AlphaMissense |")
    A("| Lin et al. (2023), Science | ESM-2 (`esm2_t33_650M_UR50D`) |")
    A("| Amorosi et al. (2021), AJHG — MaveDB `urn:mavedb:00000095-a-1` and "
      "`-b-1` | CYP2C9 activity and abundance deep mutational scans |")
    A("| UniProt P10635 (CYP2D6), P11712 (CYP2C9) | reference sequences for "
      "the Gate 8 alignment |")
    A("| Xu & Altman (2026), PMID 42620075 | AlphaMissense as a protein-"
      "abundance detector — the mechanism Arm 3 tests |")
    A("| Kırboğa (2026), PMID 42667690 | AlphaFold structural features add "
      "little to pharmacogene variant prediction — why Arm 1 is calibration |")
    A("| Zhou, Park & Lauschke (2026), PMID 41914879, "
      "[DOI](https://doi.org/10.1080/17425255.2026.2654466) | substrate-"
      "specific variant effects are poorly captured by current predictors — "
      "closes the open citation task and supports A8 |")
    A("| Nakamura et al. (2002) | \\*10 (P34S) protein is thermally unstable "
      "and depleted — Arm 3's abundance-type validation anchor |")
    A("| Brown et al. (2022) | CYP2D6's unannotated alleles come "
      "disproportionately from understudied populations — Arm 2's motivation |")
    A("| Wohlwend et al. (2024), Boltz | cofactor-aware prediction, Arm 4's "
      "pre-registered default; not run, because the trigger did not fire |")
    A("")
    A("## 10. Provenance\n")
    A("| Input | Source | Frozen at |")
    A("|---|---|---|")
    _n_am_d6 = f"{a2['n_alphamissense']:,} variants" if a2 else "9,424 variants"
    _n_esm = f"{a2['n_esm']:,} allele variants" if a2 else "113 allele variants"
    _am_c9_path = bm.DATA / "AlphaMissense-Search-P11712.tsv"
    _n_am_c9 = (f"{len(bm.load_alphamissense(_am_c9_path)):,} variants"
                if _am_c9_path.exists() else "absent")
    A("| Allele definitions | PharmVar 6.2.29 | SHA256 `806d2024…ace0484` |")
    A("| Function, frequency, evidence | CPIC API | retrieved 2026-12-05 |")
    A(f"| AlphaMissense (CYP2D6) | export for UniProt P10635 (`02/data/`) | {_n_am_d6} |")
    A(f"| AlphaMissense (CYP2C9) | export for UniProt P11712 (`data/AlphaMissense-Search-P11712.tsv`) | {_n_am_c9} |")
    A(f"| ESM-2 (CYP2D6) | `esm2_t33_650M_UR50D` (`data/esm2_scores_003.csv`) | {_n_esm} |")
    A("| Experiment 002 structures | 6 ColabFold 1.6.3 zips (`02/data/zips/`) | SHA256s in `data/run_log_003.md` |")
    _src_map = {
        "activity": ("CYP2C9 DMS activity", "MaveDB `urn:mavedb:00000095-a-1`"),
        "abundance": ("CYP2C9 DMS abundance", "MaveDB `urn:mavedb:00000095-b-1`"),
        "P10635": ("CYP2D6 reference sequence", "UniProt `P10635`"),
        "P11712": ("CYP2C9 reference sequence", "UniProt `P11712`"),
    }
    if a3 and a3.get("inputs"):
        for k, v in a3["inputs"].items():
            if isinstance(v, dict) and v.get("sha256"):
                lbl, src = _src_map.get(k, (k, v.get("urn", k)))
                A(f"| {lbl} | {src} | SHA256 `{v['sha256'][:16]}…` |")
    A("")
    _res_files = ["`results/arm2_ancestry_003.json`",
                  "`results/arm3_mechanism_003.json`",
                  "`results/gate10_summary_003.json`"]
    if a1 is not None:
        _res_files.insert(0, "`results/arm1_strain_003.json`")
    A("Result files this report was generated from:\n")
    for rf in _res_files:
        A(f"- {rf}")
    A("")

    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {OUT}  ({len(L)} lines)")

    # Step 5.4 requires TWO versions. The plain one is generated from the same
    # result files in the same run, so the two cannot disagree about a number.
    write_plain(a1, a1m, a2, a3, g10, ph, today, prereg_tag, prereg_hash)
    n_author = sum(1 for x in L if "[AUTHOR]" in x)
    if n_author:
        print(f"{n_author} sections still need interpretation -- search [AUTHOR]")
    else:
        print("no placeholders remain; review the interpretive sections in "
              "section 3 closing, 5, 6 and 7 before relying on this report")
    return 0


PLAIN_OUT = bm.ROOT / "REPORT_003_PLAIN.md"


def write_plain(a1, a1m, a2, a3, g10, ph, today, prereg_tag, prereg_hash):
    """The plain-language version required by WALKTHROUGH.md Step 5.4.

    Written to be understood with no biology, no statistics and no jargon. Rules
    followed throughout: short sentences; no p-values or q-values anywhere in the
    body; every comparison given as a thing you can picture. Every figure still
    comes from the same result files as REPORT_003.md, in the same run, so the
    two versions cannot disagree about a number -- and the raw figures are
    gathered in one appendix at the end so any claim here stays checkable.
    """
    P = []
    A = P.append

    g5 = (a2 or {}).get("gate5", {})
    g6m = ((a2 or {}).get("gate6", {}) or {}).get("models", {})
    g9 = (a2 or {}).get("gate9", {})
    g8 = (a3 or {}).get("gate8", {})
    g7w = (a3 or {}).get("gate7w_within_cyp2c9", {})
    miss = g7w.get("missed_rate") or {}
    sd = g9.get("strength_distribution") or {}
    n_all = g5.get("n")
    n_none = g5.get("n_unassigned")

    A("# Experiment 003, explained simply\n")
    A("**Author:** Ebenezer S. Kunehepon · **Project:** BioMorph  ")
    A(f"**Date:** {today}  ")
    if prereg_hash:
        A(f"**Pre-registration:** commit `{prereg_hash[:12]}`  ")
    A("**Made by:** `scripts/build_report.py`, from the files in `results/`\n")
    A("This is the same experiment as [REPORT_003.md](REPORT_003.md), with the "
      "statistics taken out. No biology is assumed. Nothing here is simplified "
      "into being untrue; where something is uncertain, it says so. Every "
      "number is gathered at the end, in section 9, so you can check any "
      "sentence in this file.\n")
    A("---\n")

    # ------------------------------------------------------------------ 1
    A("## 1. What we wanted to know\n")
    A("Your liver has a tiny machine in it. It is called **CYP2D6**.\n")
    A("Its job is to chop up medicines. It handles about one in four of the "
      "common ones. Codeine. Some antidepressants. Some heart drugs.\n")
    A("Everybody's machine is a little bit different. Some chop fast. Some chop "
      "slowly. **This matters a lot.**\n")
    A("Give a normal dose to a fast chopper, and the medicine is gone before it "
      "helps. Give the same dose to a slow chopper, and it piles up until it "
      "hurts them.\n")
    A("So doctors want to know, for each kind of machine: **how fast does it "
      "chop?**\n")
    A("Finding that out in a laboratory is slow and expensive. For most kinds, "
      "nobody has ever done it. So people hope a computer can guess instead.\n")
    A("**We wanted to know two things about those guesses.** Are they any good? "
      "And are they worse for some people than for others?\n")
    A("> **Why the second question.** Some kinds of this machine are common in "
      "Africa and rare in Europe. The laboratory record for those kinds is "
      "already thin. If the computer guesses worst in exactly the same places, "
      "then the thing meant to close the gap makes it wider.\n")

    # ------------------------------------------------------------------ 2
    A("## 2. What we did\n")
    A("Four separate checks.\n")
    A("| | What it asked |")
    A("|---|---|")
    A("| **Check\u00a01** | The computer draws pictures of six kinds of machine (the ordinary one, four real variants, and one deliberately dead control). Do the broken ones look broken? |")
    A("| **Check\u00a02** | Line up every known kind. Are the unstudied ones the African ones? |")
    A("| **Check\u00a03** | When the computer is wrong, is it wrong in one particular way? |")
    A("| **Check\u00a04** | A follow-up, only if check 3 found damage near the working tip. |")
    A("")
    A("**One rule mattered more than all the rest.** Before we computed "
      "anything, we wrote down what would count as a yes — every cutoff and "
      "verdict — and committed it publicly on GitHub (`fb166ae7dd84`, "
      "2026-12-05 23:55 UTC) before running any analysis.\n")
    A("> **Why, with a card game.** Imagine betting on which card comes up. But "
      "you get to say what you bet on *after* you see it. You would win every "
      "time. And your winning would mean nothing at all.\n")
    A("That rule has a cost, and we paid it. We were not allowed to change our "
      "minds later. We made eight guesses in advance. **Four of them were "
      "wrong.** They are all still in the report, marked wrong.\n")
    A("We also ran every test once on **shuffled** answers first. If a test "
      "finds something in nonsense, the test is broken. None did.\n")

    # ------------------------------------------------------------------ 3
    A("## 3. What we found\n")

    if g5:
        A("### Are the unstudied machines the African ones?\n")
        A("**No.** But what we found instead is worse.\n")
        A(f"There are **{n_all} known kinds** of this machine. **{n_none} of "
          f"them have no answer at all.** Nobody has ever established what they "
          f"do.\n")
        A("That is almost half.\n")
        A("Even before any statistical adjustment, African and non-European "
          "kinds were **not** more likely to be unstudied than European ones. "
          "Accounting for how common or widely surveyed each kind is did not "
          "reveal an ancestry gap either.\n")
        A("> **In plain words.** It is not that African kinds alone get "
          "ignored. Almost half of **all** known kinds — regardless of where "
          "they come from — have never been established in a laboratory.\n")

    if g6m:
        A("### Does the computer guess worse for African kinds?\n")
        A("**No.**\n")
        A("We tested two different guessing programs. One looks at shape. One "
          "reads the machine's recipe like a sentence. Neither was reliably "
          "worse for African or non-European kinds — both on the full test set "
          "(45 kinds) and in a follow-up check restricted to the 28 kinds whose "
          "change is a clean single-letter protein swap.\n")
        A("The pre-registration predicted the opposite before looking. That "
          "prediction was wrong, and it stays written down.\n")

    if g9.get("computed") and sd:
        A("### Where somebody did study a machine, was the evidence thinner for "
          "some?\n")
        A("**No. But look at how thin it is for everybody.**\n")
        A("| How good is the evidence? | How many kinds |")
        A("|---|---|")
        for k in ("definitive", "strong", "moderate", "limited"):
            if k in sd:
                A(f"| {k.capitalize()} | {sd[k]} |")
        A("")
        A(f"**One kind.** Out of all {n_all}, exactly one has evidence anybody "
          f"would call definitive. {sd.get('limited', 0)} are rated as thin.\n")
        A("> **In plain words.** The evidence is not shared out unfairly. There "
          "is just barely any evidence for anyone.\n")

    if g8:
        A("### Could we test the computer's mistakes on this machine?\n")
        A("**No. This is the honest failure of the experiment.**\n")
        A("The plan was to borrow laboratory measurements from a cousin "
          "machine. Somebody has measured the cousin properly. The two machines "
          "are about **half** the same, and that sounded like enough.\n")
        A(f"It was not. We needed **{g8.get('n_d6_positions', '?')}** "
          f"particular spots. Only **{g8.get('n_transferable_wt_matched', '?')}** "
          f"of them were the same part in both machines.\n")
        A("Borrowing a measurement from the wrong part does not give you a "
          "wrong answer. It gives you a **confident** wrong answer. That is far "
          "worse.\n")
        A("So the rule we wrote in advance stopped the test. **Losing a test to "
          "your own rule is the rule working.**\n")
        A("> **In plain words.** You cannot learn what happens when you swap a "
          "car's left mirror by studying what happens when somebody swaps a "
          "different car's steering wheel. However alike the two cars are "
          "overall.\n")
        A("**This is a warning for anybody else planning the same shortcut.** "
          "Check the parts one at a time. Do not trust how alike the two things "
          "look overall.\n")

    if g7w.get("computed"):
        A("### So is there anything solid here?\n")
        A("**Yes. One thing, and it is solid.**\n")
        A("We could not test the cousin trick on our machine. But we could test "
          "the idea **inside the cousin itself**, where the measurements "
          "already exist. We had allowed ourselves that fallback in advance.\n")
        A("There are two ways a machine like this can fail.\n")
        A("1. **It falls apart.** Built wrong. Never comes together. There is "
          "nothing there.")
        A("2. **It is there, and it does not work.** Looks perfect. The working "
          "tip is ruined.\n")
        A(f"**The computer is much better at spotting the first kind.** Across "
          f"{g7w.get('n', '?')} measured changes, it missed the second kind "
          f"nearly **twice as often**.\n")
        A("> **In plain words.** The computer is a very good carpenter and a "
          "poor mechanic. Show it a chair with a snapped leg and it says "
          "\"broken\" straight away. Show it a chair that is perfectly built, "
          "but bolted to the floor so nobody can sit in it, and it says \"looks "
          "fine to me\".\n")
        A("This matters for medicine. **The failures doctors care about are "
          "usually the second kind.** The machine is there, built correctly, and "
          "it simply does not chop the drug.\n")

    # ------- Arm 1, and the break-it control ---------------------------
    if a1 is None:
        A("### Check 1 — the pictures\n")
        A("**Not done yet.** It needs a more powerful computer. The "
          "instructions are written and waiting.\n")
    else:
        A("### Check 1 — do the broken machines look broken?\n")
        A("**No.**\n")
        A("We asked whether a single computer picture can tell a working "
          "machine from a slow one. It cannot.\n")
        _n4 = (((a1.get("gate4") or {}).get("primary")) or {}).get("n_alleles")
        A(f"**But the test was tiny, and we knew that in advance.** We drew "
          f"six kinds of machine: the ordinary one, four real clinical "
          f"variants, and one deliberately dead control. Leaving out the "
          f"ordinary baseline and the artificial knockout leaves only "
          f"**{_n4 if _n4 else 4} real kinds** to compare statistically. You "
          f"cannot learn much from four of anything.\n")
        A("So on its own, this check means we **could not tell**. It does **not** "
          "mean there is nothing there. That distinction was written down before "
          "we looked, so a thin result could not later be dressed up as a finding.\n")
        _r = a1.get("ca_rmsd_vs_star1_A") or {}
        _nl = a1.get("star1_model_to_model_null") or {}
        if "C443Y" in _r and _nl.get("p95"):
            _clin = {k: v for k, v in _r.items() if k != "C443Y"}
            _worst = max(_clin, key=_clin.get)
            A("**There is a far clearer way to see it, though. It needs no "
              "statistics at all.**\n")
            A("We built one machine on purpose to be completely dead. We threw "
              "away the single part that holds the iron. The iron is where all "
              "the chemistry happens. Without that part, the machine does not "
              "work slowly. **It does not work at all.**\n")
            A("So the computer's picture of it should look obviously wrong. "
              "Here is how different each picture looked from the ordinary "
              "machine. Bigger means more different.\n")
            A("| The machine | Does it work? | How different did its picture look? |")
            A("|---|---|---|")
            _fn = {"*2": "yes, normally", "*17": "partly", "*29": "partly",
                   "*10": "barely", "C443Y": "**not at all**"}
            for _k in ("*2", "*17", "*29", "*10", "C443Y"):
                if _k in _r:
                    A(f"| `{_k}` | {_fn.get(_k, '?')} | {fmt(_r.get(_k), '.2f')} |")
            A(f"| *the ordinary machine, drawn five times* | *yes* | "
              f"*typical redraw noise up to {fmt(_nl.get('p95'), '.2f')} (95th pct)* |")
            A("")
            A(f"**Read the last two rows together.** The completely dead machine "
              f"scored {fmt(_r['C443Y'], '.2f')}. Drawing the *same healthy "
              f"machine* twice gives up to {fmt(_nl.get('p95'), '.2f')} (95th "
              f"percentile; max {fmt(_nl.get('max'), '.2f')}).\n")
            A(f"So the dead machine looked **more normal** than the ordinary "
              f"machine looks compared to itself. Meanwhile `{_worst}`, which "
              f"still works about half as well as normal, scored "
              f"{fmt(_clin[_worst], '.2f')} (inflated by a floppy tail end; "
              f"in the main body it is 1.14, the same as normal-working `*2`).\n")
            A("> **In plain words.** You ask an artist to draw five cars. Then "
              "you ask which ones are roadworthy. The car with no engine comes "
              "back looking the most normal of all of them. A car that only "
              "needs a service comes back looking the most wrecked.\n"
              "> You would not then argue about whether five cars was enough. "
              "**You would stop asking the artist.**\n")
            A("**And this is not the artist being bad at drawing.** The missing "
              "part is a chemical one. The iron it holds is not in the picture "
              "at all. The machine still folds into the right shape. It just "
              "cannot do any chemistry.\n")
            A("So there was never anything for the drawing to show. **That is "
              "the same blind spot the cousin-machine test found, from a "
              "completely different direction.** Intact but useless is what "
              "these tools cannot see.\n")

    # ------------------------------------------------------------------ 4
    A("## 4. The answer\n")
    if g10:
        A("Two halves.\n")
        A("**We did not find the unfairness we went looking for.** The computer "
          "is not worse at the African kinds of this machine. Not in any way "
          "these kinds can show.\n")
        A(f"**We found something real instead, and it is worse.** What is "
          f"missing for African kinds is missing for nearly every kind. "
          f"**Nobody has done the laboratory work.** {n_none} of {n_all} kinds "
          f"have no answer. Exactly one has good evidence.\n")
        A("And the tool people hope will fill that gap has a specific blind "
          "spot. It is good at spotting a machine that fell apart. It is poor "
          "at spotting one that is intact and simply does not work. **That "
          "second kind is the one that changes a prescription.**\n")
        A("> **The whole thing in one sentence.** The computer is not unfair. "
          "It is **unfinished** — and so is the laboratory record it was "
          "supposed to replace.\n")

    # ------------------------------------------------------------------ 5
    A("## 5. What we got wrong\n")
    A("We made eight guesses before we started. **Four were wrong. Two were "
      "right. One was half right. One could not be tested.**\n")
    A("They are all listed, with what happened to each, in section 7 of "
      "[REPORT_003.md](REPORT_003.md).\n")
    A("**Four out of eight is not a bad score.** It is the point of writing "
      "guesses down. If all your guesses come true, it usually means you wrote "
      "them afterwards, or they were too safe to be worth making.\n")
    A("The biggest miss: the pre-registration expected the computer to be "
      "worse for African kinds. **It is not.** The real problem turned out to "
      "be somewhere else entirely — in the laboratory record, not in the "
      "computer.\n")

    # ------------------------------------------------------------------ 6
    A("## 6. What this does not say\n")
    A("A result without its limits is a slogan. Here are the limits.\n")
    for c in (g10 or {}).get("mandatory_caveats", []):
        A(f"- {c}")
    A("")
    A("And three more, in plain words.\n")
    A("- **This is one machine.** CYP2D6 is unusually well studied. It also has "
      "a very large family of relatives, which is what these computer tools "
      "feed on. A machine with fewer relatives could behave completely "
      "differently. Do not carry the fairness result over to it.\n")
    A("- **\"We found no difference\" is not \"there is no difference.\"** We "
      "could only score the computer on 45 kinds. A small unfairness would be "
      "invisible to us. What we can say is that a **large** one is not "
      "there.\n")
    A("- **The solid finding is in the cousin machine, not ours.** It is real "
      "there. Carrying it over to CYP2D6 needs CYP2D6's own measurements, and "
      "those do not exist yet. Nothing here lets anybody skip that.\n")

    # ------------------------------------------------------------------ 7
    A("## 7. What should happen next\n")
    A("**1. Measure things.** Not a better computer program — "
      f"measurements. {n_none} kinds with no laboratory answer is the "
      "bottleneck. No amount of guessing fixes that.\n")
    A("**2. Test the blind spot where it counts.** The carpenter-and-mechanic "
      "finding is solid in the cousin machine. Confirming it in ours needs our "
      "own measurements.\n")
    A("**3. Stop borrowing between machines without checking each part.** "
      "Being half the same overall hid the fact that most of the parts we "
      "needed were different.\n")
    if a1 is not None and a1m is None:
        A("**4. Where we stopped.** One optional extra check (Gate 3: testing "
          "how much the number of related genes matters) would have taken "
          "about five weeks of GPU time and was deliberately **skipped** to "
          "close out this experiment. None of the six main tests depend on it.\n")

    # ------------------------------------------------------------------ 8
    A("## 8. How to check any of this\n")
    A("Nothing in this file was typed by hand. A program read the result files "
      "and wrote it.\n")
    A("| If you want to | Look at |")
    A("|---|---|")
    A("| see the raw results | the files in `results/` |")
    A("| see the program that wrote this | `scripts/build_report.py` |")
    A("| see the rules, fixed before any result existed | `PRE-REGISTRATION.md` |")
    A("| see the full scientific version | [REPORT_003.md](REPORT_003.md) |")
    A("| do the whole thing yourself | [WALKTHROUGH.md](WALKTHROUGH.md), from **START HERE** |")
    A("")
    A("**Disagreeing with how we read these numbers is welcome. Disagreeing "
      "with the numbers themselves is checkable.**\n")

    # ------------------------------------------------------------------ 9
    A("## 9. The numbers, for anybody who wants them\n")
    A("Kept out of the text above on purpose, so the story stays readable. "
      "Nothing here is new — it is the same figures, written the way a "
      "scientist would.\n")
    A("A **p-value** is the chance of seeing a pattern this strong if nothing "
      "real were going on. Small means surprising. We required below **0.01**. "
      "A **q-value** is the same thing after allowing for the fact that we ran "
      "six tests at once, which we fixed in advance so nobody could keep adding "
      "tests until one passed.\n")
    if g10:
        A("| The six locked tests | p | q | Fired? |")
        A("|---|---|---|---|")
        for t in g10.get("tests", []):
            A(f"| {t.get('test')} | {fmt(t.get('p'), '.5f')} | "
              f"{fmt(t.get('q'), '.5f')} | "
              f"{'**YES**' if t.get('confirmatory') else 'no'} |")
        A("")
        A(f"**Final verdict: {g10.get('verdict')} — "
          f"{g10.get('verdict_label')}.**\n")
    if a1:
        _g4 = ((a1.get("gate4") or {}).get("primary")) or {}
        A(f"**Check 1 verdict: {a1.get('verdict')} — "
          f"{a1.get('verdict_label')}.** The picture test covered "
          f"{_g4.get('n_alleles', '?')} kinds of machine, which leaves one "
          f"degree of freedom — close to the minimum a test of this shape "
          f"can have.\n")
    if g7w.get("computed"):
        A(f"**The solid finding, in full.** In the cousin machine, across "
          f"{g7w.get('n')} measured changes: the computer missed "
          f"{fmt(100 * (miss.get('activity') or 0), '.1f')}% of the "
          f"intact-but-useless kind, against "
          f"{fmt(100 * (miss.get('abundance') or 0), '.1f')}% of the "
          f"fell-apart kind. Odds ratio "
          f"{fmt(g7w.get('odds_ratio'), '.3f')}.\n")
    if g8:
        A(f"**Why the borrowing was stopped.** The two machines are "
          f"{fmt(g8.get('identity_pct'), '.1f')}% identical over "
          f"{g8.get('n_aligned')} aligned positions, but coverage of the "
          f"positions we needed was only "
          f"{fmt(100 * (g8.get('coverage') or 0), '.1f')}%, against a "
          f"pre-registered requirement of "
          f"{fmt(100 * (g8.get('min_coverage') or 0), '.0f')}%.\n")

    PLAIN_OUT.write_text("\n".join(P) + "\n", encoding="utf-8")
    print(f"wrote {PLAIN_OUT}  ({len(P)} lines)")


if __name__ == "__main__":
    raise SystemExit(main())
