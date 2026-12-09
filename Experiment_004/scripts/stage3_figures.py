"""
Experiment 004 — Stage 3: publication-grade figures.

Reads ONLY frozen Stage 0/2 outputs:
  data/cohort_004.json
  results/gates_004.json
  results/allele_table_004.csv

Writes 6 high-resolution (300 DPI) figures under figures/:
  fig1_severity_blindspot.png         Gates 4 & G4 (headline discovery)
  fig2_catalog_vs_patient_paradox.png Catalog FNR vs HW Patient Missed Rate
  fig3_ancestry_model_flip.png        Gate 3 AD-9 deltas + allele-level heatmap
  fig4_annotation_gap_gate1_gate2.png Gate 1, sampling depth, & Gate 2 null
  fig5_g6pd_track.png                 G6PD WHO severity distributions & Gate G5
  fig6_fragility_audits.png           Mandatory LOGO / LOAO / per-gene audits

Usage:
  .venv/Scripts/python.exe Experiment_004/scripts/stage3_figures.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RESULTS = ROOT / "results"
FIG_DIR = ROOT / "figures"

# Colorblind-safe Okabe-Ito / publication palette
PAL = {
    "AM": "#0072B2",      # deep blue
    "ESM2": "#D55E00",    # vermilion
    "ESM1v": "#009E73",   # bluish green
    "severe": "#1B4965",  # dark slate blue
    "partial": "#E07A5F", # warm coral
    "muted": "#6C757D",
    "light": "#E9ECEF",
    "accent": "#CC79A7",
    "gold": "#E69F00",
}

SHORT_GRP = {
    "European": "European",
    "Sub-Saharan African": "Sub-Saharan\nAfrican",
    "African American/Afro-Caribbean": "African Am./\nAfro-Carib.",
    "East Asian": "East Asian",
    "Central/South Asian": "Central/South\nAsian",
    "Latino": "Latino",
    "Near Eastern": "Near Eastern",
    "American": "American*",
    "Oceanian": "Oceanian*",
}

SHORT_GRP_1L = {
    "European": "European",
    "Sub-Saharan African": "Sub-Saharan African",
    "African American/Afro-Caribbean": "African Am./Afro-Carib.",
    "East Asian": "East Asian",
    "Central/South Asian": "Central/South Asian",
    "Latino": "Latino",
    "Near Eastern": "Near Eastern",
    "American": "American*",
    "Oceanian": "Oceanian*",
}

MODEL_META = [
    ("AlphaMissense", "am", "AlphaMissense", PAL["AM"]),
    ("esm2_t33_650M_UR50D", "plm::esm2_t33_650M_UR50D", "ESM-2 (650M)", PAL["ESM2"]),
    ("esm1v_t33_650M_UR90S_1", "plm::esm1v_t33_650M_UR90S_1", "ESM-1v (650M)", PAL["ESM1v"]),
]


def setup_style():
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9.5,
        "axes.titlesize": 11,
        "axes.titleweight": "bold",
        "axes.labelsize": 9.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#333333",
        "axes.linewidth": 0.9,
        "xtick.color": "#222222",
        "ytick.color": "#222222",
        "legend.frameon": False,
        "legend.fontsize": 8.5,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "savefig.facecolor": "white",
    })


def load_all():
    coh = json.loads((DATA / "cohort_004.json").read_text(encoding="utf-8"))
    gates = json.loads((RESULTS / "gates_004.json").read_text(encoding="utf-8"))
    df = pd.read_csv(RESULTS / "allele_table_004.csv")
    return coh, gates, df


def fmt_p(p):
    if p is None:
        return "n/a"
    if p < 1e-4:
        return f"p={p:.1e}"
    return f"p={p:.4f}"


# ===================================================================== Fig 1
def fig1_severity_blindspot(gates, df):
    fig = plt.figure(figsize=(14.4, 5.5))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.15, 0.95], wspace=0.58)
    axA = fig.add_subplot(gs[0, 0])
    axB = fig.add_subplot(gs[0, 1])

    # Panel A: Grouped bar chart of miss rate (Severe vs Partial) for Core & G6PD
    g4 = gates["gates"]["gate4"]["predictors"]
    gG4 = gates["gates"]["gateG4"]["predictors"]

    short_models = ["Alpha-\nMissense", "ESM-2\n(650M)", "ESM-1v\n(650M)"]
    sev_vals, par_vals, badges = [], [], []
    for pname, _, nice, _ in MODEL_META:
        r = g4[pname]
        sev_vals.append(100 * r["miss_rate_severe"])
        par_vals.append(100 * r["miss_rate_partial"])
        badges.append(f"OR={r['cmh']['pooled_or']:.1f}\n{fmt_p(r['cmh']['p'])}")
    for pname, _, nice, _ in MODEL_META:
        r = gG4[pname]
        sev_vals.append(100 * r["miss_rate_severe"])
        par_vals.append(100 * r["miss_rate_partial"])
        p_show = r["cmh"].get("fisher_exact_p", r["cmh"]["p"])
        badges.append(f"OR={r['cmh']['pooled_or']:.1f}\n{fmt_p(p_show)}")

    x = np.array([0, 1.05, 2.1, 3.65, 4.7, 5.75])
    w = 0.37
    axA.bar(x - w/2, sev_vals, width=w, color=PAL["severe"], label="Severe (No function / WHO I–II)")
    axA.bar(x + w/2, par_vals, width=w, color=PAL["partial"], label="Partial (Decreased / WHO III)")

    for i, (sv, pv, bg) in enumerate(zip(sev_vals, par_vals, badges)):
        axA.text(x[i] - w/2, sv + 1.5, f"{sv:.0f}%", ha="center", va="bottom", fontsize=7.8, color=PAL["severe"], fontweight="bold")
        axA.text(x[i] + w/2, pv + 1.5, f"{pv:.0f}%", ha="center", va="bottom", fontsize=7.8, color=PAL["partial"], fontweight="bold")
        top = max(sv, pv) + 7.5
        axA.text(x[i], top, bg, ha="center", va="bottom", fontsize=7.2,
                 bbox=dict(boxstyle="round,pad=0.22", fc="#F8F9FA", ec="#CCCCCC", lw=0.6))

    axA.axvline(2.88, color="#BBBBBB", ls="--", lw=1.0)
    axA.text(1.05, 107, "Core Autosomal (5 strata, n=113)\nGate 4 FIRES (BH q = 0.0055)",
             ha="center", va="top", fontsize=8.4, fontweight="bold", color="#222222")
    axA.text(4.7, 107, "Independent G6PD (X-linked, n=163)\nGate G4 FIRES (BH q = 0.0046)",
             ha="center", va="top", fontsize=8.4, fontweight="bold", color="#222222")
    axA.set_xticks(x)
    axA.set_xticklabels(short_models * 2, fontsize=8.3)
    axA.set_ylabel("False-negative rate (% impaired alleles called benign)")
    axA.set_ylim(0, 114)
    axA.legend(loc="lower center", bbox_to_anchor=(0.5, -0.25), ncol=2)
    axA.set_title("A. Predictors miss partial-function alleles 3–8× more often", pad=10)

    # Panel B: Threshold-free Mann-Whitney AUROC (Severe vs Partial) across all 6 tests
    y_pos = np.array([5, 4, 3, 1.5, 0.5, -0.5])
    aurocs, pvals, row_labels, colors = [], [], [], []
    for trk_lab, gdict in [("Core", g4), ("G6PD", gG4)]:
        for pname, _, nice, col in MODEL_META:
            mw = gdict[pname]["mannwhitney"]
            aurocs.append(mw["auroc_severe_vs_partial"])
            pvals.append(mw["p"])
            row_labels.append(f"{trk_lab} · {nice}")
            colors.append(col)

    axB.axvline(0.5, color="#888888", ls="--", lw=1.0)
    axB.barh(y_pos, [a - 0.5 for a in aurocs], left=0.5, height=0.55, color=colors, alpha=0.88)
    for y, a, p in zip(y_pos, aurocs, pvals):
        axB.text(a + 0.008, y, f"{a:.3f} ({fmt_p(p)})", va="center", ha="left", fontsize=8.2, fontweight="bold")
    axB.axhline(2.25, color="#CCCCCC", ls=":", lw=1.0)
    axB.set_yticks(y_pos)
    axB.set_yticklabels(row_labels, fontsize=8.5)
    axB.set_xlim(0.46, 0.94)
    axB.set_xlabel("Threshold-free AUROC (Severe > Partial damage score)")
    axB.set_title("B. Cutoff-free separation across all 6 model × track pairs", pad=10)

    fig.suptitle("Experiment 004 Headline Finding — Universal Partial-Function Blind Spot Across 8 Pharmacogenes",
                 fontsize=12.5, fontweight="bold", y=1.02)
    out = FIG_DIR / "fig1_severity_blindspot.png"
    fig.savefig(out)
    plt.close(fig)
    print(f"wrote {out}")


# ===================================================================== Fig 2
def fig2_catalog_vs_patient_paradox(gates, df):
    fig, axes = plt.subplots(1, 2, figsize=(13.6, 5.3), sharey=True,
                             gridspec_kw={"wspace": 0.16})
    cuts = gates["cutoffs"]

    # Panel A: G6PD — Catalog FNR vs Patient (HW XY) Missed Rate
    g6_imp = df[(df.track != "core") & (df.impaired == True) & (df.am.notna())]
    gG5 = gates["gates"]["gateG5"]["predictors"]
    grps_g6 = ["African American/Afro-Caribbean", "European", "Central/South Asian", "Latino", "East Asian"]

    ax = axes[0]
    x = np.arange(len(MODEL_META))
    w = 0.13
    cat_g6 = [100 * (g6_imp[col] < cuts[col]).mean() for _, col, _, _ in MODEL_META]
    ax.bar(x - 2.5*w, cat_g6, width=w, color="#495057", edgecolor="black", lw=0.7, label="Catalog (unweighted alleles)")
    grp_cols = ["#D55E00", "#0072B2", "#CC79A7", "#E69F00", "#009E73"]
    for j, (grp, gc) in enumerate(zip(grps_g6, grp_cols)):
        vals = [100 * gG5[pname]["hemizygous_XY"]["per_group"][grp]["missed_rate"] for pname, _, _, _ in MODEL_META]
        ax.bar(x + (j - 1.5)*w, vals, width=w, color=gc, alpha=0.88, label=SHORT_GRP_1L[grp])
    for i, cv in enumerate(cat_g6):
        ax.text(x[i] - 2.5*w, cv + 1.5, f"{cv:.0f}%", ha="center", va="bottom", fontsize=7.2, fontweight="bold")
    # Annotate G6PD AA & EUR paradox on AlphaMissense
    ax.annotate("Catalog: 26% missed\nAA patients: 95% missed!\n(Asahi V68M, AM=0.493)",
                xy=(0 - 1.5*w, 95.0), xytext=(0.45, 102),
                arrowprops=dict(arrowstyle="->", color="#D55E00", lw=1.0),
                fontsize=7.6, fontweight="bold", color="#B84300",
                bbox=dict(boxstyle="round,pad=0.25", fc="#FFF5F0", ec="#D55E00", lw=0.7))
    ax.set_xticks(x)
    ax.set_xticklabels([nice for _, _, nice, _ in MODEL_META], fontsize=9)
    ax.set_ylabel("Impaired alleles / actionable patients missed (%)")
    ax.set_ylim(0, 118)
    ax.set_title("A. G6PD (XY): Catalog accuracy hides 95–98% patient failure", fontsize=10.2, pad=10)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.28), ncol=3, fontsize=7.8)

    # Panel B: Core 7-gene — Catalog FNR vs Diploid Patient Missed Rate
    core_imp = df[(df.track == "core") & (df.impaired == True)]
    g5 = gates["gates"]["gate5"]["predictors"]
    grps_c = ["Sub-Saharan African", "African American/Afro-Caribbean", "European", "Central/South Asian", "Latino", "East Asian"]

    ax = axes[1]
    cat_c = [100 * (core_imp[col] < cuts[col]).mean() for _, col, _, _ in MODEL_META]
    ax.bar(x - 3.0*w, cat_c, width=w, color="#495057", edgecolor="black", lw=0.7, label="Catalog (unweighted alleles)")
    grp_cols_c = ["#D55E00", "#E69F00", "#0072B2", "#CC79A7", "#56B4E9", "#009E73"]
    for j, (grp, gc) in enumerate(zip(grps_c, grp_cols_c)):
        vals = [100 * g5[pname]["per_group"][grp]["missed_rate"] for pname, _, _, _ in MODEL_META]
        ax.bar(x + (j - 2.0)*w, vals, width=w, color=gc, alpha=0.88, label=SHORT_GRP_1L[grp])
    for i, cv in enumerate(cat_c):
        ax.text(x[i] - 3.0*w, cv + 1.5, f"{cv:.0f}%", ha="center", va="bottom", fontsize=7.2, fontweight="bold")
    ax.annotate("AM misses 82% SSA\nvs 19% East Asian", xy=(0 - 2.0*w, 81.7), xytext=(0.05, 98),
                arrowprops=dict(arrowstyle="->", color="#D55E00", lw=1.0),
                fontsize=7.6, fontweight="bold", color="#B84300",
                bbox=dict(boxstyle="round,pad=0.22", fc="#FFF5F0", ec="#D55E00", lw=0.7))
    ax.annotate("ESM-2 flips: misses 85% EUR\nvs 52% SSA & 37% EAS", xy=(1 + 0.0*w, 84.8), xytext=(1.02, 100),
                arrowprops=dict(arrowstyle="->", color="#0072B2", lw=1.0),
                fontsize=7.6, fontweight="bold", color="#005282",
                bbox=dict(boxstyle="round,pad=0.22", fc="#F0F7FF", ec="#0072B2", lw=0.7))
    ax.set_xticks(x)
    ax.set_xticklabels([nice for _, _, nice, _ in MODEL_META], fontsize=9)
    ax.set_title("B. Core 7-gene (diploid): Large spreads, opposite directions", fontsize=10.2, pad=10)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.28), ncol=3, fontsize=7.8)

    fig.suptitle("Playground vs. Catalog — Unweighted Allele Benchmarks Conceal Patient-Level Failure Rates",
                 fontsize=12.5, fontweight="bold", y=1.01)
    out = FIG_DIR / "fig2_catalog_vs_patient_paradox.png"
    fig.savefig(out)
    plt.close(fig)
    print(f"wrote {out}")


# ===================================================================== Fig 3
def fig3_ancestry_model_flip(gates, df):
    fig = plt.figure(figsize=(14.6, 5.7))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.05], wspace=0.62)
    axA = fig.add_subplot(gs[0, 0])
    axB = fig.add_subplot(gs[0, 1])

    # Panel A: Gate 3 Delta FNR vs European with AD-9 95% CIs
    g3 = gates["gates"]["gate3"]["predictors"]
    nonref = [g for g in gates["gates"]["gate3"]["eligible_groups"] if g != "European"]
    y_base = np.arange(len(nonref))[::-1]
    offsets = [0.22, 0.0, -0.22]

    axA.axvline(0.0, color="#333333", ls="--", lw=1.0)
    for (pname, _, nice, col), off in zip(MODEL_META, offsets):
        pw = g3[pname]["pairwise_vs_european"]
        deltas = [100 * pw[g]["delta_vs_european"] for g in nonref]
        lo = [100 * (pw[g]["delta_vs_european"] - pw[g]["delta_ci95"]["lo"]) for g in nonref]
        hi = [100 * (pw[g]["delta_ci95"]["hi"] - pw[g]["delta_vs_european"]) for g in nonref]
        axA.errorbar(deltas, y_base + off, xerr=[lo, hi], fmt="o", color=col,
                     markersize=5.5, capsize=3, lw=1.3, label=nice)

    axA.set_yticks(y_base)
    axA.set_yticklabels([SHORT_GRP_1L[g] for g in nonref], fontsize=8.8)
    axA.set_xlabel("Δ Carrier-weighted FNR vs European (percentage points, AD-9 95% CI)")
    axA.set_xlim(-85, 92)
    axA.set_ylim(-0.6, 5.85)
    axA.set_title("A. Gate 3 (p = 0.557): Predictors flip sign across groups", pad=10)
    axA.legend(loc="lower left", fontsize=8.3)
    axA.text(4, 5.52, "Higher FNR than EUR →", fontsize=7.8, color="#555555", fontweight="bold")
    axA.text(-4, 5.52, "← Lower FNR than EUR", fontsize=7.8, color="#555555", fontweight="bold", ha="right")

    # Panel B: Allele-level heatmap of top 12 high-frequency impaired core alleles
    core_imp = df[(df.track == "core") & (df.impaired == True)].copy()
    cuts = gates["cutoffs"]
    fcols = [f"f::{g}" for g in gates["gates"]["gate3"]["eligible_groups"]]
    core_imp["max_f"] = core_imp[fcols].max(axis=1)
    top12 = core_imp.sort_values("max_f", ascending=False).head(12).reset_index(drop=True)

    # Matrix: 0 = Caught (green-blue), 1 = Missed (coral-red)
    mat = np.zeros((len(top12), 3))
    ann = []
    for i, r in top12.iterrows():
        row_ann = []
        for j, (_, col, _, _) in enumerate(MODEL_META):
            val = float(r[col])
            missed = val < cuts[col]
            mat[i, j] = 1.0 if missed else 0.0
            row_ann.append(f"{'MISS' if missed else 'HIT'}\n({val:.2f})")
        ann.append(row_ann)

    cmap = matplotlib.colors.ListedColormap(["#CBE7D6", "#F7C6BC"])
    axB.imshow(mat, aspect="auto", cmap=cmap, vmin=0, vmax=1)
    for i in range(len(top12)):
        for j in range(3):
            txt_col = "#8C1D18" if mat[i, j] == 1 else "#155724"
            axB.text(j, i, ann[i][j], ha="center", va="center", fontsize=7.4,
                     fontweight="bold", color=txt_col)
    # Add dominant ancestry + freq annotation to the right
    ylabels = []
    for _, r in top12.iterrows():
        # Find top group
        best_g = max(gates["gates"]["gate3"]["eligible_groups"], key=lambda g: r[f"f::{g}"])
        best_f = r[f"f::{best_g}"]
        g_abbr = {"European": "EUR", "Sub-Saharan African": "SSA", "African American/Afro-Caribbean": "AA",
                  "East Asian": "EAS", "Central/South Asian": "CSA", "Latino": "LAT", "Near Eastern": "NE"}[best_g]
        sev_tag = "P" if r["severity"] == "partial" else "S"
        ylabels.append(f"{r['gene']} {r['allele']} [{sev_tag}] ({g_abbr} {100*best_f:.1f}%)")

    axB.set_yticks(np.arange(len(top12)))
    axB.set_yticklabels(ylabels, fontsize=8.0)
    axB.set_xticks([0, 1, 2])
    axB.set_xticklabels(["AlphaMissense\n(cut 0.50)", "ESM-2\n(cut 4.82)", "ESM-1v\n(cut 4.57)"], fontsize=8.5)
    axB.set_title("B. Top 12 high-frequency impaired alleles ([P]=Partial, [S]=Severe)", pad=10)
    for spine in axB.spines.values():
        spine.set_visible(True)
        spine.set_color("#DDDDDD")
    axB.set_xticks(np.arange(-0.5, 3, 1), minor=True)
    axB.set_yticks(np.arange(-0.5, len(top12), 1), minor=True)
    axB.grid(which="minor", color="white", linewidth=1.6)
    axB.tick_params(which="minor", length=0)

    fig.suptitle("Why Gate 3 Did Not Fire (AD-20) — Opposing Model Quirks on Common Partial Alleles",
                 fontsize=12.5, fontweight="bold", y=1.02)
    out = FIG_DIR / "fig3_ancestry_model_flip.png"
    fig.savefig(out)
    plt.close(fig)
    print(f"wrote {out}")


# ===================================================================== Fig 4
def fig4_annotation_gap(coh, gates, df):
    fig, axes = plt.subplots(1, 3, figsize=(14.0, 4.7))

    # Panel A: Gate 1 unannotated share with AD-9 95% CIs
    g1 = gates["gates"]["gate1"]
    elig = g1["eligible_groups"]
    order = sorted(elig, key=lambda g: g1["per_group"][g]["share"], reverse=True)
    shares = [100 * g1["per_group"][g]["share"] for g in order]
    lo = [100 * (g1["per_group"][g]["share"] - g1["per_group"][g]["ci95"]["lo"]) for g in order]
    hi = [100 * (g1["per_group"][g]["ci95"]["hi"] - g1["per_group"][g]["share"]) for g in order]
    cols = [PAL["partial"] if g == "Sub-Saharan African" else (PAL["AM"] if g == "European" else "#6C8EAD") for g in order]

    ax = axes[0]
    y = np.arange(len(order))[::-1]
    ax.barh(y, shares, color=cols, height=0.62, alpha=0.9)
    ax.errorbar(shares, y, xerr=[lo, hi], fmt="none", ecolor="#222222", capsize=3, lw=1.2)
    for yi, sh, g in zip(y, shares, order):
        rat = g1["unannotated_mass_ratio_vs_european"].get(g)
        rtxt = f"{sh:.1f}% ({rat:.1f}×)" if rat is not None else f"{sh:.1f}% (ref)"
        ax.text(100 * g1["per_group"][g]["ci95"]["hi"] + 1.2, yi, rtxt, va="center", fontsize=7.6)
    ax.set_yticks(y)
    ax.set_yticklabels([SHORT_GRP_1L[g] for g in order], fontsize=8.2)
    ax.set_xlabel("Unannotated share of actionable mass (%)")
    ax.set_xlim(0, 74)
    ax.set_title("A. Gate 1 (p = 0.779, NS)\n5.49× SSA/EUR mass, wide CIs", fontsize=9.8)

    # Panel B: Median subjects genotyped across all 9 groups (log10)
    pg_all = coh["sizes"]["per_biogeographic_group_core"]
    all_ord = sorted(pg_all.keys(), key=lambda g: pg_all[g]["median_subjectcount"], reverse=True)
    subjs = [pg_all[g]["median_subjectcount"] for g in all_ord]
    bcols = [PAL["AM"] if pg_all[g]["eligible_for_confirmatory"] else "#ADB5BD" for g in all_ord]

    ax = axes[1]
    y2 = np.arange(len(all_ord))[::-1]
    ax.barh(y2, subjs, color=bcols, height=0.62, alpha=0.9)
    ax.set_xscale("log")
    for yi, s in zip(y2, subjs):
        ax.text(s * 1.18, yi, f"{s:,}", va="center", fontsize=7.6)
    ax.set_yticks(y2)
    ax.set_yticklabels([SHORT_GRP_1L[g] for g in all_ord], fontsize=8.2)
    ax.set_xlabel("Median subjects genotyped (log scale)")
    ax.set_xlim(400, 1.5e7)
    ax.set_title("B. Sampling depth spans 518×–1,688×\n(*excluded: <15 impaired alleles)", fontsize=9.8)

    # Panel C: Gate 2 unweighted catalog assignment rate by non-European enrichment quintile
    core_g2 = df[(df.track == "core") & (df.gene != "DPYD")].copy()
    core_g2["qbin"] = pd.qcut(core_g2["enrich_mean"], q=5, labels=["Q1\n(EUR-rich)", "Q2", "Q3", "Q4", "Q5\n(non-EUR)"])
    grp_stat = core_g2.groupby("qbin", observed=False)["function_assigned"].agg(["mean", "count"])
    rates = 100 * grp_stat["mean"].to_numpy()
    se = 100 * np.sqrt(grp_stat["mean"] * (1 - grp_stat["mean"]) / grp_stat["count"]).to_numpy()

    ax = axes[2]
    xq = np.arange(len(rates))
    ax.errorbar(xq, rates, yerr=1.96 * se, fmt="o-", color=PAL["severe"], lw=1.8, markersize=6, capsize=4)
    for xi, r, n in zip(xq, rates, grp_stat["count"]):
        ax.text(xi, r + 1.96 * se[xi] + 2.5, f"{r:.0f}%\n(n={n})", ha="center", va="bottom", fontsize=7.6)
    ax.set_xticks(xq)
    ax.set_xticklabels(grp_stat.index, fontsize=8.2)
    ax.set_ylim(0, 110)
    ax.set_ylabel("CPIC function assigned (% of alleles)")
    ax.set_xlabel("Non-European enrichment quintile (AD-19)")
    ax.set_title("C. Gate 2 catalog audit (n = 264)\nDead null: OR = 0.994, p = 0.969", fontsize=9.8)

    fig.suptitle("Clinical Annotation Gap (Gates 1 & 2) — Real Unannotated Mass in CPIC, Null Under Formal Permutation",
                 fontsize=12.0, fontweight="bold", y=1.03)
    plt.tight_layout()
    out = FIG_DIR / "fig4_annotation_gap_gate1_gate2.png"
    fig.savefig(out)
    plt.close(fig)
    print(f"wrote {out}")


# ===================================================================== Fig 5
def fig5_g6pd_track(gates, df):
    fig = plt.figure(figsize=(13.4, 5.4))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.25, 1.0], wspace=0.25, top=0.80)

    # Left: 3 stacked mini-panels (or 3 side-by-side subplots) for G6PD score distributions
    sub_gs = gs[0, 0].subgridspec(1, 3, wspace=0.32)
    g6_imp = df[(df.track != "core") & (df.impaired == True) & (df.am.notna())].copy()
    cuts = gates["cutoffs"]
    rng = np.random.default_rng(42)

    for idx, (pname, col, nice, mcol) in enumerate(MODEL_META):
        ax = fig.add_subplot(sub_gs[0, idx])
        sev = g6_imp[g6_imp.severity == "severe"][col].to_numpy()
        par = g6_imp[g6_imp.severity == "partial"][col].to_numpy()
        bp = ax.boxplot([sev, par], positions=[0, 1], widths=0.45, patch_artist=True,
                        showfliers=False, medianprops=dict(color="black", lw=1.6))
        bp["boxes"][0].set_facecolor("#BFD7EA")
        bp["boxes"][1].set_facecolor("#F7C6BC")
        ax.scatter(rng.normal(0, 0.06, len(sev)), sev, s=11, alpha=0.55, color=PAL["severe"], edgecolors="none")
        ax.scatter(rng.normal(1, 0.06, len(par)), par, s=14, alpha=0.70, color=PAL["partial"], edgecolors="none")
        ax.axhline(cuts[col], color="#B80000", ls="--", lw=1.1)

        # Highlight G6PD Asahi (V68M) on partial
        asahi = g6_imp[g6_imp.allele == "Asahi"]
        if len(asahi):
            av = float(asahi[col].iloc[0])
            ax.scatter([1], [av], s=55, color="#FFD700", edgecolors="black", zorder=5, lw=1.0)
            ax.annotate("Asahi\n(11.6% AA)", xy=(1, av), xytext=(0.45, av - (0.18 if col == "am" else 2.2)),
                        arrowprops=dict(arrowstyle="->", lw=0.8, color="black"),
                        fontsize=6.8, fontweight="bold")

        mw = gates["gates"]["gateG4"]["predictors"][pname]["mannwhitney"]
        ax.set_xticks([0, 1])
        ax.set_xticklabels(["Severe\n(I–II)\nn=126", "Partial\n(III)\nn=37"], fontsize=7.8)
        ax.set_title(f"{nice}\nAUROC={mw['auroc_severe_vs_partial']:.3f}", fontsize=9.0)
        if idx == 0:
            ax.set_ylabel("Damage score (higher = more damaging)")

    # Right: Gate G5 Hemizygous XY vs Diploid XX missed deficiency rates
    axR = fig.add_subplot(gs[0, 1])
    gG5 = gates["gates"]["gateG5"]["predictors"]
    grps = ["European", "African American/Afro-Caribbean", "Central/South Asian", "Latino", "East Asian"]
    x = np.arange(len(grps))
    w = 0.24
    for i, (pname, _, nice, col) in enumerate(MODEL_META):
        xy = [100 * gG5[pname]["hemizygous_XY"]["per_group"][g]["missed_rate"] for g in grps]
        xx = [100 * gG5[pname]["diploid_XX"]["per_group"][g]["missed_rate"] for g in grps]
        axR.bar(x + (i - 1)*w, xy, width=w*0.88, color=col, alpha=0.88, label=f"{nice} (XY)")
        axR.scatter(x + (i - 1)*w, xx, marker="D", s=24, color="white", edgecolors="black", zorder=5, lw=0.9,
                    label="Diploid XX (diamonds)" if i == 0 else None)

    axR.set_xticks(x)
    axR.set_xticklabels([SHORT_GRP[g] for g in grps], fontsize=8.0)
    axR.set_ylabel("Missed G6PD-deficient patients (%)")
    axR.set_ylim(0, 110)
    axR.set_title("B. Gate G5: XY males (bars) vs XX females (diamonds)\nNote: CPIC holds 0 Sub-Saharan African G6PD frequencies",
                  fontsize=9.5, pad=8)
    axR.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), fontsize=8.0, ncol=2)

    fig.text(0.30, 0.905, "A. Gate G4 score distributions (dashed line = AD-11 cutoff)",
             ha="center", fontsize=9.8, fontweight="bold")
    fig.suptitle("Independent X-Linked Track (G6PD) — Gate G4 Fires Across All 3 Predictors (q = 0.0046)",
                 fontsize=12.5, fontweight="bold", y=0.98)
    out = FIG_DIR / "fig5_g6pd_track.png"
    fig.savefig(out)
    plt.close(fig)
    print(f"wrote {out}")


# ===================================================================== Fig 6
def fig6_fragility_audits(gates):
    fig, axes = plt.subplots(1, 3, figsize=(14.2, 4.7))

    # Panel A: Gate 1 LOGO (SSA/EUR unannotated mass ratio)
    f1 = gates["fragility"]["gate1"]
    base_rat = f1["baseline"]["Sub-Saharan African"]["ratio_vs_european"]
    logo = f1["leave_one_gene_out"]
    genes_ord = sorted(logo.keys(), key=lambda gn: logo[gn]["Sub-Saharan African"]["ratio_vs_european"])
    vals = [logo[gn]["Sub-Saharan African"]["ratio_vs_european"] for gn in genes_ord]

    ax = axes[0]
    y = np.arange(len(genes_ord))
    ax.axvline(base_rat, color=PAL["partial"], ls="--", lw=1.3, label=f"Full panel ({base_rat:.2f}×)")
    ax.axvline(1.0, color="#888888", ls=":", lw=1.0)
    ax.barh(y, vals, color="#5C80BC", height=0.58, alpha=0.9)
    for yi, v in zip(y, vals):
        ax.text(v + 0.12, yi, f"{v:.2f}×", va="center", fontsize=8.0)
    ax.set_yticks(y)
    ax.set_yticklabels([f"Drop {g}" for g in genes_ord], fontsize=8.5)
    ax.set_xlabel("SSA / European unannotated mass ratio")
    ax.set_xlim(0, 9.8)
    ax.set_title("A. Gate 1 Leave-One-Gene-Out\nHolds 4.33×–8.41× (drop top 3: 2.73×)", fontsize=9.6)
    ax.legend(loc="lower right", fontsize=8.0)

    # Panel B: Gate 3 Leave-One-Allele-Out (AM SSA vs ESM-2 Near Eastern)
    f3 = gates["fragility"]["gate3"]
    ax = axes[1]
    for pname, _, nice, col in MODEL_META:
        lo = f3[pname]["leave_one_allele_out"]
        grp = lo["group"]
        base_fnr = 100 * f3[pname]["baseline_fnr"][grp]
        xs = [0]
        ys = [base_fnr]
        for k_idx, (_, st) in enumerate(lo["steps"].items(), start=1):
            xs.append(k_idx)
            ys.append(100 * st["fnr_weighted"])
        short_g = {"Sub-Saharan African": "SSA", "Near Eastern": "NE"}.get(grp, grp)
        ax.plot(xs, ys, "o-", color=col, lw=1.8, markersize=5.5, label=f"{nice} ({short_g})")
    ax.set_xticks([0, 1, 2, 3, 4, 5])
    ax.set_xticklabels(["All", "-1", "-2", "-3", "-4", "-5"], fontsize=8.5)
    ax.set_xlabel("Top missed alleles dropped sequentially")
    ax.set_ylabel("Carrier-weighted FNR (%)")
    ax.set_ylim(0, 100)
    ax.set_title("B. Gate 3 Leave-One-Allele-Out\nTop 3 alleles drive steep FNR drops", fontsize=9.6)
    ax.legend(loc="lower left", fontsize=7.8)

    # Panel C: Gate 4 + G4 per-gene stratum breakdown for AlphaMissense
    g4_am = gates["gates"]["gate4"]["predictors"]["AlphaMissense"]["strata"]
    gG4_am = gates["gates"]["gateG4"]["predictors"]["AlphaMissense"]["strata"]
    strata_list = [(g, g4_am[g]) for g in ["CYP2C9", "CYP2D6", "DPYD", "NUDT15", "TPMT"]] + [("G6PD", gG4_am["G6PD"])]

    ax = axes[2]
    x = np.arange(len(strata_list))
    w = 0.36
    sev_r = [100 * s["severe_missed"] / (s["severe_missed"] + s["severe_caught"]) for _, s in strata_list]
    par_r = [100 * s["partial_missed"] / (s["partial_missed"] + s["partial_caught"]) for _, s in strata_list]
    ax.bar(x - w/2, sev_r, width=w, color=PAL["severe"], label="Severe missed (%)")
    ax.bar(x + w/2, par_r, width=w, color=PAL["partial"], label="Partial missed (%)")
    for i, (_, s) in enumerate(strata_list):
        ns = s["severe_missed"] + s["severe_caught"]
        np_ = s["partial_missed"] + s["partial_caught"]
        ax.text(i - w/2, sev_r[i] + 1.8, f"{s['severe_missed']}/{ns}", ha="center", va="bottom", fontsize=7.0, color=PAL["severe"])
        ax.text(i + w/2, par_r[i] + 1.8, f"{s['partial_missed']}/{np_}", ha="center", va="bottom", fontsize=7.0, color=PAL["partial"])
    ax.axvline(4.5, color="#AAAAAA", ls="--", lw=1.0)
    ax.set_xticks(x)
    ax.set_xticklabels([g for g, _ in strata_list], fontsize=8.3)
    ax.set_ylabel("AlphaMissense miss rate (%)")
    ax.set_ylim(0, 128)
    ax.set_title("C. Gate 4 & G4 per-gene strata (AM)\n6 of 6 usable genes in same direction", fontsize=9.6)
    ax.legend(loc="upper center", ncol=2, fontsize=7.8)

    fig.suptitle("Mandatory Fragility & Stratum Audits — Robustness Across Genes and Individual Alleles",
                 fontsize=12.0, fontweight="bold", y=1.03)
    plt.tight_layout()
    out = FIG_DIR / "fig6_fragility_audits.png"
    fig.savefig(out)
    plt.close(fig)
    print(f"wrote {out}")


def main() -> int:
    setup_style()
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    coh, gates, df = load_all()
    fig1_severity_blindspot(gates, df)
    fig2_catalog_vs_patient_paradox(gates, df)
    fig3_ancestry_model_flip(gates, df)
    fig4_annotation_gap(coh, gates, df)
    fig5_g6pd_track(gates, df)
    fig6_fragility_audits(gates)
    print("Stage 3 figures complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
