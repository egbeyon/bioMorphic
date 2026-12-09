"""
Experiment 004 — Stage 2: the gates.

Runs ONLY after PRE-REGISTRATION.md is committed and tagged `prereg-004`.
Every threshold, denominator and inclusion rule here is a transcription of that
file; none is chosen at run time.

Run order
  python scripts/stage2_analyze.py --smoke     # permuted labels; must fire nothing
  python scripts/stage2_analyze.py             # real run, after the tag

Graceful degradation is deliberate (AD-20). Gates 1 and 2 depend only on CPIC.
Gates 3, 4, G3 and G4 require >= 2 predictor families on disk (AlphaMissense +
at least one PLM); if fewer than 2 are present on a real run, they are recorded
as NOT RUN for want of a second predictor rather than treated as null.

Outputs
  results/gates_004.json        every statistic, every fragility audit
  results/allele_table_004.csv  the analysis frame, one row per allele
  results/summary_004.md        human-readable gate table
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bm004_common as bm

EPS = 1e-6
N_PERM = 10000
N_BOOT = 2000
SEED = 20261209

# AD-14: fixed BH denominators for confirmatory gates, per track.
# Gate 5 and Gate G5 are descriptive clinical-translation simulations (AD-16)
# and are reported with AD-9 uncertainty intervals outside the BH family.
CORE_GATES = ["gate1", "gate2", "gate3", "gate4"]
G6PD_GATES = ["gateG3", "gateG4"]
ALPHA_GATE = 0.01
Q_LEVEL = 0.05


# ====================================================================== load
def load_cohort():
    p = bm.DATA / "cohort_004.json"
    if not p.exists():
        raise SystemExit("data/cohort_004.json missing. Run stage0_ingest.py.")
    return json.loads(p.read_text(encoding="utf-8"))


def load_alphamissense():
    """{(gene, wt, pos, mut) -> score}. Higher = more damaging."""
    d = bm.DATA / "alphamissense"
    out, files = {}, sorted(d.glob("alphamissense_*.tsv")) if d.exists() else []
    for f in files:
        df = pd.read_csv(f, sep="\t")
        gene = f.stem.split("_")[1]
        for r in df.itertuples():
            if pd.isna(r.am_score):
                continue
            out[(gene, r.wt, int(r.pos), r.mut)] = float(r.am_score)
    return out, [f.name for f in files]


def load_plm():
    """{model: {(gene, wt, pos, mut) -> damage}}. Sign flipped so higher = worse."""
    p = bm.DATA / "plm_scores_004.csv"
    if not p.exists():
        return {}, None
    df = pd.read_csv(p)
    out = {}
    for model, sub in df.groupby("model"):
        out[str(model)] = {
            (r.gene, r.wt, int(r.pos), r.mut): -float(r.llr)
            for r in sub.itertuples() if not pd.isna(r.llr)
        }
    return out, p.name


def _amax(table, subs):
    vals = [table[s] for s in subs if s in table]
    return max(vals) if vals else np.nan


def sample_binomial_freqs(rng, f: np.ndarray, n_subj: np.ndarray,
                          ploidy: int = 2) -> np.ndarray:
    """AD-9: draw empirical frequencies carrying binomial sampling error.

    Cells with subjectcount > 0 draw Binomial(ploidy * n_subj, f) / (ploidy * n_subj).
    Cells with subjectcount == 0 leave f unchanged rather than fabricating n = 1.
    """
    n_all = (ploidy * n_subj).astype(np.int64)
    mask = (n_all > 0) & (f > 0)
    out = f.copy()
    if np.any(mask):
        na = n_all[mask]
        p = np.clip(f[mask], 0.0, 1.0)
        out[mask] = rng.binomial(na, p) / na
    return out


def bh_adjust(pvals: dict) -> dict:
    """Benjamini-Hochberg adjusted q-values for {key: p_or_None}."""
    m = len(pvals)
    valid = sorted([(k, p) for k, p in pvals.items() if p is not None],
                   key=lambda t: t[1])
    out = {k: None for k in pvals}
    for rank, (k, p) in enumerate(valid, start=1):
        out[k] = min(1.0, float(p) * m / rank)
    prev = 1.0
    for k, _ in reversed(valid):
        out[k] = min(out[k], prev)
        prev = out[k]
    return out


# ================================================================== frame
def eligible_groups(df, groups):
    """AD-4: groups with >= 15 impaired strict-missense alleles, core track."""
    core = df[df.track == "core"]
    out = []
    for g in groups:
        n = int(((core[f"f::{g}"] > 0) & (core.impaired == True)).sum())
        if n >= bm.MIN_IMPAIRED_ALLELES_FOR_CONFIRMATORY:
            out.append(g)
    return out


def build_frame(coh, am, plm, groups):
    """One row per allele, strict missense-only, with ancestry frequencies."""
    rows = []
    for gene, gi in coh["genes"].items():
        for v in gi["cohort"].values():
            if not v.get("is_missense_only") or not v["has_ancestry_freq"]:
                continue
            subs = []
            for s in (v.get("missense") or []):
                cls, wt, pos, mut = bm.classify_protein_change(f"p.{s}")
                if cls == "missense":
                    subs.append((gene, wt, pos, mut))
            freq = {g: float((v["ancestry_freq"] or {}).get(g, 0.0)) for g in groups}
            subj = {g: int((v.get("ancestry_subjects") or {}).get(g, 0) or 0)
                    for g in groups}
            row = {
                "gene": gene, "track": gi["track"], "allele": v["allele"],
                "n_missense": len(subs),
                "function_assigned": bool(v["function_assigned"]),
                "impaired": v["impaired"],
                "severity": v.get("severity"),
                "cpic_status": v["cpic_status"],
                "total_freq": float(v["total_freq"] or 0.0),
                "n_groups_with_data": int(v["n_groups_with_data"] or 0),
            }
            for g in groups:
                row[f"f::{g}"] = freq[g]
                row[f"n::{g}"] = subj[g]
            # AD-13: allele score is the MAXIMUM over constituent substitutions.
            row["am"] = _amax(am, subs)
            for model, table in plm.items():
                row[f"plm::{model}"] = _amax(table, subs)
            rows.append(row)
    df = pd.DataFrame(rows)

    # AD-19: allele-level non-European enrichment uses ELIGIBLE non-European
    # groups only (measured on the core track), never American/Oceanian.
    elig_core = eligible_groups(df, groups)
    noneur_elig = [g for g in elig_core if g != bm.REFERENCE_GROUP]
    if not noneur_elig:
        noneur_elig = [g for g in groups if g != bm.REFERENCE_GROUP]

    df["log_total_freq"] = np.log10(df.total_freq + EPS)
    mean_ne = df[[f"f::{g}" for g in noneur_elig]].mean(axis=1)
    max_ne = df[[f"f::{g}" for g in noneur_elig]].max(axis=1)
    eur = df[f"f::{bm.REFERENCE_GROUP}"]
    df["enrich_mean"] = np.log10((mean_ne + EPS) / (eur + EPS))
    df["enrich_max"] = np.log10((max_ne + EPS) / (eur + EPS))
    return df, elig_core


def predictor_columns(df):
    cols = {}
    if "am" in df.columns and df.am.notna().any():
        cols["AlphaMissense"] = "am"
    for c in df.columns:
        if c.startswith("plm::") and df[c].notna().any():
            cols[c.split("::", 1)[1]] = c
    return cols


def cohort_cutoffs(df) -> dict:
    """AD-11: AlphaMissense fixed at 0.5; each PLM at its median over the union
    of all scored alleles in the cohort, computed once and applied identically
    to every gene, group, and track.
    """
    cuts = {}
    for pname, col in predictor_columns(df).items():
        if col == "am":
            cuts[col] = 0.5
        else:
            cuts[col] = float(np.nanmedian(df[col].to_numpy(dtype=float)))
    return cuts


# ================================================= Gate 1: carrier-weighted gap
def unannot_share(df, groups):
    """Per group: unannotated carrier mass / (unannotated + impaired) mass."""
    out = {}
    asg = df.function_assigned.to_numpy(dtype=bool)
    imp_mask = (df.impaired.to_numpy() == True)
    for g in groups:
        f = df[f"f::{g}"].to_numpy(dtype=float)
        gap = float(f[(~asg) & (f > 0)].sum())
        imp = float(f[imp_mask & (f > 0)].sum())
        out[g] = {
            "unannotated_mass": gap, "impaired_mass": imp,
            "share": (gap / (gap + imp)) if (gap + imp) > 0 else np.nan,
        }
    return out


def gate1(df, groups, elig, rng, label=""):
    core = df[df.track == "core"].reset_index(drop=True)
    obs = unannot_share(core, groups)
    shares = np.array([obs[g]["share"] for g in elig], dtype=float)
    T_obs = float(np.nanmax(shares) - np.nanmin(shares))

    assigned = core.function_assigned.to_numpy(dtype=bool).copy()
    impaired = (core.impaired.to_numpy() == True).copy()
    genes = core.gene.to_numpy()
    F = {g: core[f"f::{g}"].to_numpy(dtype=float) for g in elig}
    N = {g: core[f"n::{g}"].to_numpy(dtype=np.int64) for g in elig}
    idx_by_gene = [np.where(genes == g)[0] for g in np.unique(genes)]

    def spread(asg_vec, imp_vec, freq_map):
        vals = []
        for g in elig:
            f = freq_map[g]
            gap = f[(~asg_vec) & (f > 0)].sum()
            imp = f[imp_vec & (f > 0)].sum()
            vals.append(gap / (gap + imp) if (gap + imp) > 0 else np.nan)
        v = np.array(vals, dtype=float)
        return float(np.nanmax(v) - np.nanmin(v))

    # Joint within-gene permutation of (function_assigned, impaired) so every
    # gene preserves both its assigned count and its impaired count.
    # Primary p carries AD-9 binomial sampling error; fixed-frequency p is
    # recorded alongside for transparency.
    ge_ad9 = 0
    ge_fixed = 0
    n_rows = len(core)
    for _ in range(N_PERM):
        perm = np.arange(n_rows)
        for gi in idx_by_gene:
            perm[gi] = rng.permutation(gi)
        a_p = assigned[perm]
        i_p = impaired[perm]
        if spread(a_p, i_p, F) >= T_obs - 1e-12:
            ge_fixed += 1
        F_ad9 = {g: sample_binomial_freqs(rng, F[g], N[g], ploidy=2)
                 for g in elig}
        if spread(a_p, i_p, F_ad9) >= T_obs - 1e-12:
            ge_ad9 += 1

    p_ad9 = (ge_ad9 + 1) / (N_PERM + 1)
    p_fixed = (ge_fixed + 1) / (N_PERM + 1)

    # AD-9 bootstrap: resample alleles within gene AND perturb every frequency
    # by its binomial sampling error (2 * subjectcount alleles).
    ref = bm.REFERENCE_GROUP
    boot_share = {g: [] for g in elig}
    boot_ratio = {g: [] for g in elig if g != ref}
    boot_T = []
    for _ in range(N_BOOT):
        pick = np.concatenate([rng.choice(gi, size=len(gi), replace=True)
                               for gi in idx_by_gene])
        a_b = assigned[pick]
        i_b = impaired[pick]
        b_shares, b_gaps = {}, {}
        for g in elig:
            fs = sample_binomial_freqs(rng, F[g][pick], N[g][pick], ploidy=2)
            gap = float(fs[(~a_b) & (fs > 0)].sum())
            ii = float(fs[i_b & (fs > 0)].sum())
            sh = (gap / (gap + ii)) if (gap + ii) > 0 else np.nan
            boot_share[g].append(sh)
            b_shares[g] = sh
            b_gaps[g] = gap
        arr = np.array(list(b_shares.values()), dtype=float)
        boot_T.append(float(np.nanmax(arr) - np.nanmin(arr)))
        r_gap = b_gaps.get(ref, 0.0)
        for g in boot_ratio:
            boot_ratio[g].append(b_gaps[g] / r_gap if r_gap > 0 else np.nan)

    ci = {g: {"lo": float(np.nanpercentile(boot_share[g], 2.5)),
              "hi": float(np.nanpercentile(boot_share[g], 97.5))} for g in elig}
    ratio_ci = {g: {"lo": float(np.nanpercentile(boot_ratio[g], 2.5)),
                    "hi": float(np.nanpercentile(boot_ratio[g], 97.5))}
                for g in boot_ratio}

    ratios = {}
    ref_mass = obs[ref]["unannotated_mass"]
    for g in elig:
        if g == ref:
            continue
        ratios[g] = (obs[g]["unannotated_mass"] / ref_mass) if ref_mass > 0 else None

    return {
        "name": "Gate 1 - carrier-weighted annotation gap (PRIMARY)",
        "label": label,
        "level": "patient (carrier-weighted)",
        "eligible_groups": elig,
        "per_group": {g: {**obs[g], "ci95": ci.get(g)} for g in groups},
        "statistic": "max-min spread of unannotated share across eligible groups",
        "T_obs": T_obs,
        "T_obs_ci95": {"lo": float(np.nanpercentile(boot_T, 2.5)),
                       "hi": float(np.nanpercentile(boot_T, 97.5))},
        "p": p_ad9,
        "p_fixed_freq": p_fixed,
        "n_permutations": N_PERM,
        "n_bootstrap": N_BOOT,
        "unannotated_mass_ratio_vs_european": ratios,
        "unannotated_mass_ratio_ci95": ratio_ci,
        "fires_own_alpha": bool(p_ad9 < ALPHA_GATE),
    }


# =============================================== Gate 2: unweighted catalog gap
def _zscore(arr: np.ndarray) -> np.ndarray:
    sd = float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0
    if not sd or np.isnan(sd):
        return np.zeros_like(arr, dtype=float)
    return (arr - float(np.mean(arr))) / sd


def gate2(df, label=""):
    import statsmodels.api as sm

    core = df[df.track == "core"].copy()
    # AD-12: drop genes with no outcome variance (perfect separation).
    keep, dropped = [], {}
    for g, sub in core.groupby("gene"):
        n1 = int(sub.function_assigned.sum())
        if n1 == 0 or n1 == len(sub):
            dropped[g] = f"no variance ({n1}/{len(sub)} assigned)"
        else:
            keep.append(g)
    d = core[core.gene.isin(keep)].reset_index(drop=True)
    if d.gene.nunique() < 2 or d.function_assigned.nunique() < 2:
        return {"name": "Gate 2 - unweighted catalog annotation gap",
                "label": label, "run": False,
                "reason": "insufficient variance after AD-12 exclusions",
                "genes_dropped": dropped}

    # Standardise covariates strictly on the core modelling frame (no G6PD leakage).
    X = pd.get_dummies(d.gene, prefix="gene", drop_first=True).astype(float)
    X["enrich_mean_z"] = _zscore(d.enrich_mean.to_numpy(dtype=float))
    X["log_total_freq_z"] = _zscore(d.log_total_freq.to_numpy(dtype=float))
    X["n_groups_with_data_z"] = _zscore(d.n_groups_with_data.to_numpy(dtype=float))
    X = sm.add_constant(X)
    y = d.function_assigned.astype(int).to_numpy()

    res_out = {"name": "Gate 2 - unweighted catalog annotation gap",
               "label": label, "run": True, "n": int(len(d)),
               "genes_used": sorted(keep), "genes_dropped": dropped}
    try:
        fit = sm.Logit(y, X).fit(disp=0, maxiter=200)
        coef = float(fit.params["enrich_mean_z"])
        res_out.update({
            "coef_enrichment": coef,
            "or_enrichment": float(np.exp(coef)),
            "direction": ("non-European enriched alleles LESS likely assigned"
                          if coef < 0 else
                          "non-European enriched alleles MORE likely assigned"),
            "p": float(fit.pvalues["enrich_mean_z"]),
            "converged": bool(fit.mle_retvals.get("converged", False)),
            "pseudo_r2": float(fit.prsquared),
        })
        # Sensitivity: the MAX-based enrichment definition (AD-19).
        X2 = X.copy()
        X2["enrich_mean_z"] = _zscore(d.enrich_max.to_numpy(dtype=float))
        f2 = sm.Logit(y, X2).fit(disp=0, maxiter=200)
        res_out["sensitivity_enrich_max_coef"] = float(f2.params["enrich_mean_z"])
        res_out["sensitivity_enrich_max_p"] = float(f2.pvalues["enrich_mean_z"])
    except Exception as e:
        res_out.update({"run": False, "reason": f"{type(e).__name__}: {e}"})
        return res_out
    res_out["fires_own_alpha"] = bool(res_out.get("p", 1.0) < ALPHA_GATE)
    return res_out


# ================================================ Gate 3: carrier-weighted FNR
def gate3(df, groups, elig_core, cutoffs, rng, track="core", label=""):
    sub = df[df.track == track].reset_index(drop=True)
    elig = (elig_core if track == "core"
            else [g for g in groups if (sub[f"f::{g}"] > 0).sum() > 0])
    ploidy = 2 if track == "core" else 1
    preds = predictor_columns(sub)
    gname = "Gate 3" if track == "core" else "Gate G3"

    # AD-20: requires >= 2 predictor families on disk.
    if len(preds) < 2:
        return {"name": f"{gname} - carrier-weighted FNR",
                "label": label, "run": False, "track": track,
                "n_predictors_present": len(preds),
                "predictors_present": sorted(preds.keys()),
                "reason": ("AD-20: fewer than 2 predictor families on disk "
                           "(need AlphaMissense + ESM-2/ESM-1v; NOT RUN, not null)")}

    imp = sub[sub.impaired == True].reset_index(drop=True)
    out = {"name": f"{gname} - carrier-weighted FNR",
           "label": label, "run": True, "track": track, "ploidy_ad9": ploidy,
           "eligible_groups": elig, "n_impaired": int(len(imp)),
           "predictors": {}}

    ref = bm.REFERENCE_GROUP
    nonref = [g for g in elig if g != ref]

    for pname, col in preds.items():
        scored = imp[imp[col].notna()].reset_index(drop=True)
        if len(scored) < 10:
            out["predictors"][pname] = {
                "run": False, "reason": f"only {len(scored)} scored impaired alleles"}
            continue
        cut = cutoffs[col]
        benign = scored[col].to_numpy(dtype=float) < cut

        F = {g: scored[f"f::{g}"].to_numpy(dtype=float) for g in elig}
        N = {g: scored[f"n::{g}"].to_numpy(dtype=np.int64) for g in elig}
        genes = scored.gene.to_numpy()
        idx_by_gene = [np.where(genes == x)[0] for x in np.unique(genes)]

        per_group, fnr = {}, {}
        for g in elig:
            f = F[g]
            tot = float(f.sum())
            miss = float(f[benign].sum())
            fnr[g] = (miss / tot) if tot > 0 else np.nan
            per_group[g] = {"fnr_weighted": fnr[g],
                            "impaired_mass": tot,
                            "missed_mass": miss,
                            "n_alleles_present": int((f > 0).sum())}

        # AD-9 bootstrap CIs for per-group FNR and delta vs European.
        boot_fnr = {g: [] for g in elig}
        boot_delta = {g: [] for g in nonref}
        for _ in range(N_BOOT):
            pick = np.concatenate([rng.choice(gi, size=len(gi), replace=True)
                                   for gi in idx_by_gene])
            b_b = benign[pick]
            bf = {}
            for g in elig:
                fs = sample_binomial_freqs(rng, F[g][pick], N[g][pick], ploidy=ploidy)
                t = float(fs.sum())
                val = (float(fs[b_b].sum()) / t) if t > 0 else np.nan
                bf[g] = val
                boot_fnr[g].append(val)
            if ref in bf and not np.isnan(bf[ref]):
                for g in nonref:
                    boot_delta[g].append(
                        bf[g] - bf[ref] if not np.isnan(bf[g]) else np.nan)

        for g in elig:
            per_group[g]["ci95"] = {
                "lo": float(np.nanpercentile(boot_fnr[g], 2.5)),
                "hi": float(np.nanpercentile(boot_fnr[g], 97.5)),
            }

        # Pairwise permutation vs European (N_PERM = 10,000), shuffling benign
        # calls within gene and carrying AD-9 binomial sampling error.
        pair = {}
        if ref in fnr and not np.isnan(fnr[ref]):
            d_obs = {g: abs(fnr[g] - fnr[ref])
                     for g in nonref if not np.isnan(fnr[g])}
            ge_ad9 = {g: 0 for g in d_obs}
            ge_fixed = {g: 0 for g in d_obs}
            for _ in range(N_PERM):
                b = benign.copy()
                for gi in idx_by_gene:
                    b[gi] = rng.permutation(b[gi])
                # Fixed-frequency check
                f_ref_tot = F[ref].sum()
                r_fix = F[ref][b].sum() / f_ref_tot if f_ref_tot > 0 else np.nan
                # AD-9 binomial draw
                f_ref_s = sample_binomial_freqs(rng, F[ref], N[ref], ploidy=ploidy)
                r_s_tot = f_ref_s.sum()
                r_ad9 = f_ref_s[b].sum() / r_s_tot if r_s_tot > 0 else np.nan

                for g, do in d_obs.items():
                    gt = F[g].sum()
                    if gt > 0 and not np.isnan(r_fix):
                        if abs(F[g][b].sum() / gt - r_fix) >= do - 1e-12:
                            ge_fixed[g] += 1
                    fs = sample_binomial_freqs(rng, F[g], N[g], ploidy=ploidy)
                    gst = fs.sum()
                    if gst > 0 and not np.isnan(r_ad9):
                        if abs(fs[b].sum() / gst - r_ad9) >= do - 1e-12:
                            ge_ad9[g] += 1

            raw_p = {g: (ge_ad9[g] + 1) / (N_PERM + 1) for g in d_obs}
            q_within = bh_adjust(raw_p)
            for g in d_obs:
                pair[g] = {
                    "delta_vs_european": float(fnr[g] - fnr[ref]),
                    "delta_ci95": {
                        "lo": float(np.nanpercentile(boot_delta[g], 2.5)),
                        "hi": float(np.nanpercentile(boot_delta[g], 97.5)),
                    },
                    "p": raw_p[g],
                    "q_within_gate": q_within[g],
                    "p_fixed_freq": (ge_fixed[g] + 1) / (N_PERM + 1),
                }

        out["predictors"][pname] = {
            "run": True, "cutoff": cut, "n_scored_impaired": int(len(scored)),
            "coverage": float(len(scored) / len(imp)) if len(imp) else None,
            "per_group": per_group, "pairwise_vs_european": pair,
            "min_within_gate_q": (
                min(v["q_within_gate"] for v in pair.values()) if pair else None),
        }

    # AD-14 + AD-20: Gate 3 fires ONLY if >= 2 predictors agree on the SAME
    # ancestry group AND SAME direction at q_within_gate < ALPHA_GATE.
    # The gate-level p passed to track BH is the minimum over (group, direction)
    # of the 2nd-smallest q_within_gate among predictors agreeing in direction.
    active = {k: v for k, v in out["predictors"].items() if v.get("run")}
    if len(active) < 2:
        out["run"] = False
        out["reason"] = "AD-20: fewer than 2 predictors had sufficient scored alleles"
        out["p"] = None
        out["fires_own_alpha"] = False
        return out

    agreement_summary = {}
    best_second_q = 1.0
    agreeing_hits = []
    for g in nonref:
        pos_q, neg_q = [], []
        for pname, r in active.items():
            pv = r["pairwise_vs_european"].get(g)
            if not pv:
                continue
            d = pv["delta_vs_european"]
            qv = pv["q_within_gate"]
            if d > 0:
                pos_q.append((qv, pname))
            elif d < 0:
                neg_q.append((qv, pname))
        pos_q.sort()
        neg_q.sort()
        g_info = {}
        if len(pos_q) >= 2:
            q2 = pos_q[1][0]
            g_info["higher_fnr_than_european_q2"] = q2
            g_info["higher_fnr_predictors"] = [p for _, p in pos_q]
            if q2 < best_second_q:
                best_second_q = q2
            if q2 < ALPHA_GATE:
                agreeing_hits.append({"group": g, "direction": "higher_fnr",
                                      "q2": q2, "predictors": [p for qv, p in pos_q if qv < ALPHA_GATE]})
        if len(neg_q) >= 2:
            q2 = neg_q[1][0]
            g_info["lower_fnr_than_european_q2"] = q2
            g_info["lower_fnr_predictors"] = [p for _, p in neg_q]
            if q2 < best_second_q:
                best_second_q = q2
            if q2 < ALPHA_GATE:
                agreeing_hits.append({"group": g, "direction": "lower_fnr",
                                      "q2": q2, "predictors": [p for qv, p in neg_q if qv < ALPHA_GATE]})
        if g_info:
            agreement_summary[g] = g_info

    out["cross_predictor_agreement"] = agreement_summary
    out["agreeing_hits_at_alpha"] = agreeing_hits
    out["p"] = float(best_second_q)
    out["fires_own_alpha"] = bool(best_second_q < ALPHA_GATE)
    out["note"] = ("AD-14 & AD-20: fires only when >= 2 predictors agree on the "
                   "same ancestry group and same direction at within-gate BH "
                   "q < 0.01; gate p is the 2nd-smallest directional within-gate q.")
    return out


# ================================================ Gate 4: severity / mechanism
def gate4(df, cutoffs, track="core", label=""):
    from scipy import stats

    sub = df[df.track == track]
    preds = predictor_columns(sub)
    gname = "Gate 4" if track == "core" else "Gate G4"

    # AD-20: requires >= 2 predictor families on disk.
    if len(preds) < 2:
        return {"name": f"{gname} - severe vs partial miss rate", "label": label,
                "run": False, "track": track,
                "n_predictors_present": len(preds),
                "predictors_present": sorted(preds.keys()),
                "reason": ("AD-20: fewer than 2 predictor families on disk "
                           "(need AlphaMissense + ESM-2/ESM-1v; NOT RUN, not null)")}

    imp = sub[(sub.impaired == True) & sub.severity.notna()]
    out = {"name": f"{gname} - severe vs partial miss rate", "label": label,
           "run": True, "track": track, "predictors": {}}

    for pname, col in preds.items():
        d = imp[imp[col].notna()]
        if len(d) < 10:
            out["predictors"][pname] = {
                "run": False, "reason": f"only {len(d)} scored"}
            continue
        cut = cutoffs[col]
        d = d.assign(benign=d[col].to_numpy(dtype=float) < cut)

        # CMH over gene strata that have BOTH severities present.
        # Table orientation: row 0 = partial [missed, caught], row 1 = severe [missed, caught].
        # OR > 1 means partial alleles are missed MORE often than severe alleles.
        tables, strata = [], {}
        for g, s in d.groupby("gene"):
            sev = s[s.severity == "severe"]
            par = s[s.severity == "partial"]
            if len(sev) == 0 or len(par) == 0:
                strata[g] = "excluded: one severity absent"
                continue
            t = np.array([[int(par.benign.sum()), int((~par.benign).sum())],
                          [int(sev.benign.sum()), int((~sev.benign).sum())]])
            tables.append(t)
            strata[g] = {"partial_missed": int(t[0, 0]), "partial_caught": int(t[0, 1]),
                         "severe_missed": int(t[1, 0]), "severe_caught": int(t[1, 1])}
        cmh = {"run": False, "reason": "no stratum with both severities"}
        if tables:
            try:
                from statsmodels.stats.contingency_tables import StratifiedTable
                st = StratifiedTable(np.dstack(tables))
                r = st.test_null_odds()
                cmh = {"run": True, "n_strata": len(tables),
                       "pooled_or": float(st.oddsratio_pooled),
                       "direction_partial_more_missed": bool(st.oddsratio_pooled > 1.0),
                       "statistic": float(r.statistic), "p": float(r.pvalue)}
                if len(tables) == 1:
                    fe_or, fe_p = stats.fisher_exact(tables[0])
                    cmh["fisher_exact_or"] = float(fe_or)
                    cmh["fisher_exact_p"] = float(fe_p)
            except Exception as e:
                cmh = {"run": False, "reason": f"{type(e).__name__}: {e}"}

        sev_s = d[d.severity == "severe"][col].to_numpy(dtype=float)
        par_s = d[d.severity == "partial"][col].to_numpy(dtype=float)
        mw = {"run": False, "reason": "a severity group is empty"}
        if len(sev_s) and len(par_s):
            u = stats.mannwhitneyu(sev_s, par_s, alternative="two-sided")
            auroc = float(u.statistic / (len(sev_s) * len(par_s)))
            mw = {"run": True, "p": float(u.pvalue), "auroc_severe_vs_partial": auroc,
                  "n_severe": len(sev_s), "n_partial": len(par_s),
                  "median_severe": float(np.median(sev_s)),
                  "median_partial": float(np.median(par_s))}

        out["predictors"][pname] = {
            "run": True, "cutoff": cut,
            "miss_rate_severe": float(d[d.severity == "severe"].benign.mean())
                if (d.severity == "severe").any() else None,
            "miss_rate_partial": float(d[d.severity == "partial"].benign.mean())
                if (d.severity == "partial").any() else None,
            "cmh": cmh, "mannwhitney": mw, "strata": strata,
        }

    # AD-20 + directional consistency: require >= 2 predictors with pooled_or > 1
    # (partial missed MORE often than severe) at CMH p < ALPHA_GATE.
    pos_ps = sorted(
        r["cmh"]["p"] for r in out["predictors"].values()
        if r.get("run") and r.get("cmh", {}).get("run")
        and r["cmh"].get("direction_partial_more_missed")
    )
    neg_ps = sorted(
        r["cmh"]["p"] for r in out["predictors"].values()
        if r.get("run") and r.get("cmh", {}).get("run")
        and not r["cmh"].get("direction_partial_more_missed")
    )
    out["p"] = float(pos_ps[1]) if len(pos_ps) >= 2 else 1.0
    out["n_predictors_passing_alpha_in_expected_direction"] = sum(
        1 for p in pos_ps if p < ALPHA_GATE)
    out["opposite_direction_alert"] = bool(
        sum(1 for p in neg_ps if p < ALPHA_GATE) >= 2)
    out["fires_own_alpha"] = bool(out["p"] < ALPHA_GATE)
    out["note"] = ("AD-20: fires only when >= 2 predictors show partial alleles "
                   "missed MORE often than severe (pooled OR > 1) at CMH p < 0.01; "
                   "gate p is the 2nd-smallest directional CMH p-value.")
    return out


# ============================================ Gate 5: Hardy-Weinberg simulation
def _hw_analytical_rates(f: np.ndarray, truth_imp: np.ndarray,
                         pred_imp: np.ndarray, k: int):
    """Exact Hardy-Weinberg actionable & missed-actionable probabilities.

    For k = 1 (hemizygous XY):
      actionable = P(imp), missed = P(imp & ~pred)
    For k = 2 (diploid):
      actionable (>=1 imp) = 1 - (1 - P(imp))^2
      missed (>=1 imp & 0 pred) = (1 - P(pred))^2 - (1 - P(imp | pred))^2
      hom_actionable (2 imp) = P(imp)^2
      hom_missed (2 imp & 0 pred) = P(imp & ~pred)^2
    """
    p_imp = float(np.clip(f[truth_imp].sum(), 0.0, 1.0))
    p_pred = float(np.clip(f[pred_imp].sum(), 0.0, 1.0))
    p_imp_only = float(np.clip(f[truth_imp & (~pred_imp)].sum(), 0.0, 1.0))
    p_union = float(np.clip(f[truth_imp | pred_imp].sum(), 0.0, 1.0))
    if k == 1:
        return p_imp, p_imp_only, None, None
    act = 1.0 - (1.0 - p_imp) ** 2
    missed = max(0.0, (1.0 - p_pred) ** 2 - (1.0 - p_union) ** 2)
    hom_act = p_imp ** 2
    hom_missed = p_imp_only ** 2
    return act, missed, hom_act, hom_missed


def _run_hw_mode(sub, elig, col, cut, rng, k: int, n_patients: int,
                 ploidy_ad9: int) -> dict:
    """Run 100k-patient Monte Carlo HW simulation + AD-9 analytical bootstrap CIs."""
    per_group = {}
    for g in elig:
        tot_missed = tot_actionable = 0
        tot_hom_missed = tot_hom_act = 0
        per_gene = {}
        gene_arrays = []
        for gene, s in sub.groupby("gene"):
            f_raw = s[f"f::{g}"].to_numpy(dtype=float)
            n_raw = s[f"n::{g}"].to_numpy(dtype=np.int64)
            if f_raw.sum() <= 0:
                continue
            sc = s[col].to_numpy(dtype=float)
            scored_mask = ~np.isnan(sc)
            imp_mask = (s.impaired.to_numpy() == True)
            n_unscored_imp = int((imp_mask & (~scored_mask)).sum())

            # Unscored alleles are excluded from the actionable/predicted flags
            # (never silently treated as predictor-benign) and counted explicitly.
            truth_arr = imp_mask & scored_mask
            pred_arr = (sc >= cut) & scored_mask

            ref_mass = max(0.0, 1.0 - float(f_raw.sum()))
            probs = np.concatenate([f_raw, [ref_mass]])
            probs = probs / probs.sum()
            truth_imp = np.concatenate([truth_arr, [False]])
            pred_imp = np.concatenate([pred_arr, [False]])

            draws = rng.choice(len(probs), size=(n_patients, k), p=probs)
            t = truth_imp[draws].sum(axis=1)
            p_ = pred_imp[draws].sum(axis=1)
            actionable = t >= 1
            missed = actionable & (p_ == 0)
            g_entry = {
                "actionable": int(actionable.sum()),
                "missed": int(missed.sum()),
                "rate": float(missed.sum() / actionable.sum())
                        if actionable.sum() else None,
                "n_unscored_impaired_excluded": n_unscored_imp,
            }
            if k == 2:
                hom_act = t == 2
                hom_miss = hom_act & (p_ == 0)
                g_entry["homozygous_actionable"] = int(hom_act.sum())
                g_entry["homozygous_missed"] = int(hom_miss.sum())
                g_entry["homozygous_rate"] = (
                    float(hom_miss.sum() / hom_act.sum())
                    if hom_act.sum() else None)
                tot_hom_act += int(hom_act.sum())
                tot_hom_missed += int(hom_miss.sum())

            per_gene[gene] = g_entry
            tot_actionable += int(actionable.sum())
            tot_missed += int(missed.sum())
            gene_arrays.append((f_raw, n_raw, truth_arr, pred_arr))

        # AD-9 analytical bootstrap CI on pooled missed rate (2,000 draws).
        boot_rates = []
        for _ in range(N_BOOT):
            b_act = b_miss = 0.0
            for f_raw, n_raw, t_arr, p_arr in gene_arrays:
                fs = sample_binomial_freqs(rng, f_raw, n_raw, ploidy=ploidy_ad9)
                s_sum = float(fs.sum())
                if s_sum > 1.0:
                    fs = fs / s_sum
                a, m, _, _ = _hw_analytical_rates(fs, t_arr, p_arr, k)
                b_act += a
                b_miss += m
            boot_rates.append(b_miss / b_act if b_act > 0 else np.nan)

        g_out = {
            "actionable_patients": tot_actionable,
            "missed_patients": tot_missed,
            "missed_rate": (tot_missed / tot_actionable) if tot_actionable else None,
            "missed_rate_ci95_ad9": {
                "lo": float(np.nanpercentile(boot_rates, 2.5)),
                "hi": float(np.nanpercentile(boot_rates, 97.5)),
            } if boot_rates else None,
            "per_gene": per_gene,
        }
        if k == 2:
            g_out["homozygous_actionable_patients"] = tot_hom_act
            g_out["homozygous_missed_patients"] = tot_hom_missed
            g_out["homozygous_missed_rate"] = (
                (tot_hom_missed / tot_hom_act) if tot_hom_act else None)
        per_group[g] = g_out

    rates = {g: v["missed_rate"] for g, v in per_group.items()
             if v["missed_rate"] is not None}
    return {
        "per_group": per_group,
        "spread": (max(rates.values()) - min(rates.values())) if rates else None,
    }


def gate5(df, groups, elig_core, cutoffs, rng, track="core", label="",
          n_patients=100000):
    sub = df[df.track == track]
    preds = predictor_columns(sub)
    gname = "Gate 5" if track == "core" else "Gate G5"
    if not preds:
        return {"name": f"{gname} - missed actionable phenotype (descriptive)",
                "label": label, "run": False, "confirmatory": False,
                "reason": "no predictor scores on disk"}

    elig = (elig_core if track == "core"
            else [g for g in groups if (sub[f"f::{g}"] > 0).sum() > 0])
    is_g6pd = (track != "core")
    ploidy_ad9 = 1 if is_g6pd else 2

    out = {"name": f"{gname} - missed actionable phenotype (descriptive)",
           "label": label, "run": True, "confirmatory": False,
           "track": track, "n_patients_per_group": n_patients,
           "ploidy": "hemizygous_XY + diploid_XX" if is_g6pd else "diploid",
           "predictors": {}}

    for pname, col in preds.items():
        cut = cutoffs[col]
        if is_g6pd:
            xy = _run_hw_mode(sub, elig, col, cut, rng, k=1,
                              n_patients=n_patients, ploidy_ad9=ploidy_ad9)
            xx = _run_hw_mode(sub, elig, col, cut, rng, k=2,
                              n_patients=n_patients, ploidy_ad9=ploidy_ad9)
            out["predictors"][pname] = {
                "run": True, "cutoff": cut,
                "hemizygous_XY": xy,
                "diploid_XX": xx,
                "per_group": xy["per_group"],
                "spread": xy["spread"],
            }
        else:
            dip = _run_hw_mode(sub, elig, col, cut, rng, k=2,
                               n_patients=n_patients, ploidy_ad9=ploidy_ad9)
            out["predictors"][pname] = {"run": True, "cutoff": cut, **dip}

    out["note"] = ("Descriptive clinical-translation summary (AD-16) with AD-9 "
                   "analytical bootstrap 95% CIs; outside the confirmatory BH "
                   "denominator so Monte Carlo sample size cannot fabricate p-values.")
    out["p"] = None
    out["fires_own_alpha"] = False
    return out


# ================================================================= fragility
def fragility(df, groups, elig, cutoffs, gates):
    """Mandatory fragility audits (PRE-REGISTRATION.md §7):
    Leave-one-gene-out, leave-one-allele-out, and 80% priority hit-list for
    Gates 1, 3, and 5 (core autosomal track).
    """
    core = df[df.track == "core"]
    ref = bm.REFERENCE_GROUP
    nonref = [g for g in elig if g != ref]

    # ---- Gate 1 fragility
    def ratio_and_share(d):
        o = unannot_share(d, groups)
        r = o[ref]["unannotated_mass"]
        return {
            g: {
                "ratio_vs_european": (o[g]["unannotated_mass"] / r) if r > 0 else None,
                "share": o[g]["share"],
                "unannotated_mass": o[g]["unannotated_mass"],
            } for g in nonref
        }

    g1_base = ratio_and_share(core)
    g1_logo = {gene: ratio_and_share(core[core.gene != gene])
               for gene in sorted(core.gene.unique())}

    g1_hitlist = {}
    for g in nonref:
        d = core[(~core.function_assigned) & (core[f"f::{g}"] > 0)]
        d = d.sort_values(f"f::{g}", ascending=False)
        tot = float(d[f"f::{g}"].sum())
        cum, rows = 0.0, []
        for i in range(len(d)):
            f = float(d[f"f::{g}"].iloc[i])
            cum += f
            rows.append({"gene": str(d["gene"].iloc[i]),
                         "allele": str(d["allele"].iloc[i]), "freq": f,
                         "cumulative_share": cum / tot if tot else None,
                         "cpic_status": str(d["cpic_status"].iloc[i])})
            if tot and cum / tot >= 0.80:
                break
        g1_hitlist[g] = {"total_unannotated_mass": tot,
                         "alleles_to_80pct": len(rows), "alleles": rows}

    worst_g1 = max(nonref, key=lambda g: unannot_share(core, groups)[g]["unannotated_mass"])
    top_g1 = [(a["gene"], a["allele"]) for a in g1_hitlist[worst_g1]["alleles"][:5]]
    g1_loao = {}
    for i in range(1, len(top_g1) + 1):
        drop = set(top_g1[:i])
        d = core[~core.apply(lambda r: (r.gene, r.allele) in drop, axis=1)]
        g1_loao[f"drop_top_{i}"] = {
            "dropped": [f"{gn}{al}" for gn, al in top_g1[:i]],
            **ratio_and_share(d).get(worst_g1, {}),
        }

    # ---- Gate 3 fragility (per available predictor)
    preds = predictor_columns(core)
    imp_core = core[core.impaired == True].reset_index(drop=True)
    g3_frag = {}
    for pname, col in preds.items():
        sc = imp_core[imp_core[col].notna()].copy()
        if len(sc) == 0:
            continue
        cut = cutoffs[col]
        sc["benign"] = sc[col].to_numpy(dtype=float) < cut

        def fnr_map(d):
            out = {}
            for g in elig:
                f = d[f"f::{g}"].to_numpy(dtype=float)
                tot = float(f.sum())
                out[g] = float(f[d["benign"].to_numpy()].sum() / tot) if tot > 0 else None
            return out

        logo3 = {gene: fnr_map(sc[sc.gene != gene])
                 for gene in sorted(sc.gene.unique())}
        hit3 = {}
        for g in nonref:
            dm = sc[sc["benign"] & (sc[f"f::{g}"] > 0)].sort_values(
                f"f::{g}", ascending=False)
            tot = float(dm[f"f::{g}"].sum())
            cum, rows = 0.0, []
            for i in range(len(dm)):
                f = float(dm[f"f::{g}"].iloc[i])
                cum += f
                rows.append({"gene": str(dm["gene"].iloc[i]),
                             "allele": str(dm["allele"].iloc[i]),
                             "freq": f, "score": float(dm[col].iloc[i]),
                             "cumulative_share": cum / tot if tot else None})
                if tot and cum / tot >= 0.80:
                    break
            hit3[g] = {"total_missed_impaired_mass": tot,
                       "alleles_to_80pct": len(rows), "alleles": rows}

        worst_g3 = max(nonref, key=lambda g: hit3[g]["total_missed_impaired_mass"])
        top_g3 = [(a["gene"], a["allele"]) for a in hit3[worst_g3]["alleles"][:5]]
        loao3 = {}
        for i in range(1, len(top_g3) + 1):
            drop = set(top_g3[:i])
            d = sc[~sc.apply(lambda r: (r.gene, r.allele) in drop, axis=1)]
            fm = fnr_map(d)
            loao3[f"drop_top_{i}"] = {
                "dropped": [f"{gn}{al}" for gn, al in top_g3[:i]],
                "fnr_weighted": fm.get(worst_g3),
                "delta_vs_european": (
                    fm[worst_g3] - fm[ref]
                    if (fm.get(worst_g3) is not None and fm.get(ref) is not None)
                    else None),
            }
        g3_frag[pname] = {
            "cutoff": cut, "baseline_fnr": fnr_map(sc),
            "leave_one_gene_out": logo3,
            "priority_hitlist": hit3,
            "leave_one_allele_out": {"group": worst_g3, "steps": loao3},
        }

    # ---- Gate 5 fragility (analytical LOGO from per-gene HW counts)
    g5_frag = {}
    g5_res = gates.get("gate5", {})
    if g5_res.get("run"):
        for pname, pr in g5_res.get("predictors", {}).items():
            if not pr.get("run"):
                continue
            pg = pr["per_group"]
            all_genes = sorted({gn for g in elig for gn in pg[g]["per_gene"]})
            logo5 = {}
            for drop_g in all_genes:
                row = {}
                for g in elig:
                    act = sum(v["actionable"] for gn, v in pg[g]["per_gene"].items()
                              if gn != drop_g)
                    mis = sum(v["missed"] for gn, v in pg[g]["per_gene"].items()
                              if gn != drop_g)
                    row[g] = float(mis / act) if act > 0 else None
                logo5[drop_g] = row
            g5_frag[pname] = {"leave_one_gene_out_missed_rate": logo5}

    return {
        "gate1": {
            "baseline": g1_base,
            "leave_one_gene_out": g1_logo,
            "priority_hitlist": g1_hitlist,
            "leave_one_allele_out": {"group": worst_g1, "steps": g1_loao},
        },
        "gate3": g3_frag,
        "gate5": g5_frag,
    }


# ================================================================= multiplicity
def bh(gates, names, q=Q_LEVEL):
    """Benjamini-Hochberg with a FIXED denominator (AD-14)."""
    m = len(names)
    ps = [(n, gates.get(n, {}).get("p")) for n in names]
    valid = sorted([(n, p) for n, p in ps if p is not None], key=lambda t: t[1])
    out = {}
    for rank, (n, p) in enumerate(valid, start=1):
        out[n] = {"p": p, "q": min(1.0, p * m / rank), "rank": rank,
                  "denominator": m}
    for n, p in ps:
        if n not in out:
            out[n] = {"p": p, "q": None, "rank": None, "denominator": m,
                      "note": "no p-value computed"}
    prev = 1.0
    for n, _ in reversed(valid):
        if out[n]["q"] is not None:
            out[n]["q"] = min(out[n]["q"], prev)
            prev = out[n]["q"]
    for n in names:
        g = gates.get(n, {})
        qv = out[n]["q"]
        out[n]["fires"] = bool(g.get("fires_own_alpha") and qv is not None
                               and qv < q)
    return out


def write_summary_md(path: Path, payload: dict) -> None:
    L = [
        f"# Experiment 004 — Stage 2 Gate Summary ({payload['mode']})\n",
        f"**Generated:** {payload['generated_utc']}  ",
        f"**Seed:** `{payload['seed']}` · **Permutations:** `{payload['n_permutations']}` · **Bootstraps:** `{payload['n_bootstrap']}`  ",
        f"**Predictors:** AlphaMissense ({payload['inputs']['n_alphamissense_scores']} scores), "
        f"PLMs: {', '.join(payload['inputs']['plm_models']) or 'none'}\n",
    ]
    for track, names in (("core_track", CORE_GATES), ("g6pd_track", G6PD_GATES)):
        L.append(f"## Confirmatory gates — `{track}` (BH denominator = {len(names)})\n")
        L.append("| Gate | Status | p | BH q | Fires? |")
        L.append("|---|---|---|---|---|")
        for n in names:
            g = payload["gates"][n]
            m = payload["multiplicity"][track][n]
            if not g.get("run", True):
                L.append(f"| `{n}` | NOT RUN ({g.get('reason')}) | — | — | no |")
            else:
                p = f"{m['p']:.5f}" if m["p"] is not None else "n/a"
                q = f"{m['q']:.5f}" if m["q"] is not None else "n/a"
                L.append(f"| `{n}` | run | `{p}` | `{q}` | {'**YES**' if m['fires'] else 'no'} |")
        L.append("")

    L.append("## Descriptive clinical-translation simulations (outside BH)\n")
    for n in ("gate5", "gateG5"):
        g = payload["gates"][n]
        if not g.get("run"):
            L.append(f"- `{n}`: NOT RUN ({g.get('reason')})")
        else:
            spreads = ", ".join(
                f"{p}: spread={r['spread']:.4f}" if r.get("spread") is not None else f"{p}: n/a"
                for p, r in g["predictors"].items() if r.get("run"))
            L.append(f"- `{n}` ({g['ploidy']}): {spreads}")
    L.append("")
    path.write_text("\n".join(L), encoding="utf-8")
    print(f"wrote {path}")


# ======================================================================= main
def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true",
                    help="permute outcome labels; every gate must fail")
    ap.add_argument("--patients", type=int, default=100000)
    args = ap.parse_args()

    if args.smoke:
        print("\n" + "=" * 78 +
              "\n  SMOKE TEST -- OUTCOME LABELS ARE PERMUTED. EVERY NUMBER IS MEANINGLESS." +
              "\n" + "=" * 78 + "\n")

    rng = np.random.default_rng(SEED)
    coh = load_cohort()
    groups = coh["biogeographic_groups"]
    am, am_files = load_alphamissense()
    plm, plm_file = load_plm()

    print(f"AlphaMissense: {len(am)} scores from {len(am_files)} file(s)")
    print(f"PLM: {len(plm)} model(s)"
          + (f" from {plm_file}" if plm_file else " -- none on disk"))

    df, elig_core = build_frame(coh, am, plm, groups)
    print(f"analysis frame: {len(df)} alleles "
          f"({int((df.track=='core').sum())} core, "
          f"{int((df.track!='core').sum())} G6PD); "
          f"eligible core groups = {len(elig_core)}")

    # In --smoke mode ONLY, if PLM scores are not yet on disk, inject two
    # random synthetic PLM columns so the full 3-predictor AD-20 agreement and
    # fragility code paths are exercised before tagging prereg-004.
    smoke_synth_plms = False
    if args.smoke and not plm:
        smoke_synth_plms = True
        df["plm::smoke_null_esm2"] = rng.normal(0.0, 1.0, size=len(df))
        df["plm::smoke_null_esm1v"] = rng.normal(0.0, 1.0, size=len(df))
        print("smoke: injected 2 synthetic null PLM columns to test full 3-predictor path")

    if args.smoke:
        # Permute all four outcome columns JOINTLY within each track so every
        # row remains internally consistent (no impossible assigned=False & impaired=True).
        outcome_cols = ["function_assigned", "impaired", "severity", "cpic_status"]
        for trk in df.track.unique():
            idx = df.index[df.track == trk].to_numpy()
            perm = rng.permutation(idx)
            df.loc[idx, outcome_cols] = df.loc[perm, outcome_cols].to_numpy()
        # Re-evaluate eligible groups? Keep real elig_core so the smoke test
        # exercises the exact same 7-group family structure as the real run.

    cutoffs = cohort_cutoffs(df)
    label = "SMOKE (permuted labels)" if args.smoke else "real"
    t0 = time.time()
    gates = {}
    print("\nrunning gates ...")
    gates["gate1"] = gate1(df, groups, elig_core, rng, label); print("  gate1 ok")
    gates["gate2"] = gate2(df, label); print("  gate2 ok")
    gates["gate3"] = gate3(df, groups, elig_core, cutoffs, rng, "core", label); print("  gate3 ok")
    gates["gate4"] = gate4(df, cutoffs, "core", label); print("  gate4 ok")
    gates["gate5"] = gate5(df, groups, elig_core, cutoffs, rng, "core", label,
                           args.patients); print("  gate5 ok")
    gates["gateG3"] = gate3(df, groups, elig_core, cutoffs, rng,
                            "sensitivity_x_linked", label)
    gates["gateG4"] = gate4(df, cutoffs, "sensitivity_x_linked", label)
    gates["gateG5"] = gate5(df, groups, elig_core, cutoffs, rng,
                            "sensitivity_x_linked", label, args.patients)
    print("  G6PD gates ok")
    frag = fragility(df, groups, elig_core, cutoffs, gates); print("  fragility ok")

    mult = {"core_track": bh(gates, CORE_GATES),
            "g6pd_track": bh(gates, G6PD_GATES)}

    suffix = "_smoke" if args.smoke else ""
    bm.RESULTS.mkdir(parents=True, exist_ok=True)
    payload = {
        "experiment": "004", "mode": label,
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "seed": SEED, "n_permutations": N_PERM, "n_bootstrap": N_BOOT,
        "alpha_per_gate": ALPHA_GATE, "q_level": Q_LEVEL,
        "cutoffs": cutoffs,
        "inputs": {"alphamissense_files": am_files, "plm_file": plm_file,
                   "n_alphamissense_scores": len(am),
                   "plm_models": sorted(plm.keys()),
                   "smoke_synthetic_plms": smoke_synth_plms},
        "gates": gates, "multiplicity": mult, "fragility": frag,
        "seconds": round(time.time() - t0, 1),
    }
    bm.write_json(bm.RESULTS / f"gates_004{suffix}.json", payload)
    df.to_csv(bm.RESULTS / f"allele_table_004{suffix}.csv", index=False)
    print(f"wrote {bm.RESULTS / ('allele_table_004%s.csv' % suffix)}")
    write_summary_md(bm.RESULTS / f"summary_004{suffix}.md", payload)

    # ---- console verdicts
    print(f"\n=== GATE VERDICTS ({label}) ===")
    for track, names in (("core_track", CORE_GATES), ("g6pd_track", G6PD_GATES)):
        print(f"\n  [{track}]  BH denominator = {len(names)}")
        for n in names:
            g = gates[n]
            m = mult[track][n]
            if not g.get("run", True):
                print(f"    {n:<8} NOT RUN  -- {g.get('reason')}")
                continue
            p = m["p"]
            q = m["q"]
            print(f"    {n:<8} p={('%.5f' % p) if p is not None else '   n/a':>9}  "
                  f"q={('%.5f' % q) if q is not None else '   n/a':>9}  "
                  f"{'**FIRES**' if m['fires'] else 'no'}")

    if args.smoke:
        fired = [n for t in mult.values() for n, m in t.items() if m["fires"]]
        print("\n" + "=" * 78)
        if fired:
            print(f"  SMOKE TEST FAILED: {fired} fired on permuted labels.")
            print("  This is a bug. Do not run the real analysis.")
            print("=" * 78)
            return 1
        print("  SMOKE TEST PASSED: nothing fired on permuted labels.")
        print("  Delete results/*_smoke.* , commit and tag prereg-004, then")
        print("  re-run without --smoke.")
        print("=" * 78)

    print(f"\nStage 2 finished in {time.time() - t0:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
