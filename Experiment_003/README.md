# Experiment 003 — Does the AlphaFold2 variant-prediction blind spot fall unevenly across ancestry groups in CYP2D6?

**Author:** Ebenezer S. Kunehepon · **Project:** BioMorph  
**Status:** Concluded (2026-12-08) · **Pre-registration:** [`PRE-REGISTRATION.md`](PRE-REGISTRATION.md) (commit `fb166ae7dd84`)

> **Read the final write-ups:**
> - Technical report: **[`REPORT_003.md`](REPORT_003.md)** ([`REPORT_003.pdf`](REPORT_003.pdf))
> - Plain-language summary: **[`REPORT_003_PLAIN.md`](REPORT_003_PLAIN.md)** ([`REPORT_003_PLAIN.pdf`](REPORT_003_PLAIN.pdf))

---

## Core Question

AlphaFold2-derived variant-effect predictors (such as AlphaMissense) act largely as **protein-abundance detectors**: they catch variants that destabilize and deplete the protein, and miss variants that leave an intact but catalytically impaired enzyme (Xu & Altman, 2026). This study tests four pre-registered arms across CYP2D6 (and CYP2C9 deep mutational scanning data):

1. **Arm 1 (Calibration):** Can static apo-AlphaFold2 structures (from Experiment 002) separate functional CYP2D6 alleles (`*1`, `*2`, `*10`, `*17`, `*29`, and the heme-ligand knockout `C443Y`)?
2. **Arm 2 (Ancestry axis):** Across 143 CYP2D6 alleles with CPIC ancestry-stratified frequencies, are the clinical annotation gap (Gate 5), predictor error across AlphaMissense + ESM-2 (Gate 6), or clinical evidence depth (Gate 9) structured by ancestry?
3. **Arm 3 (Mechanism):** Does cross-gene transfer from CYP2C9 deep mutational scans (MaveDB `00000095-a-1` / `-b-1`) pass wild-type residue conservation (Gate 8) and internal validation (`*10`, `*17`, `*29`), and do AlphaMissense misses concentrate on activity-type rather than abundance-type damage (Gate 7 / fallback Gate 7W)?
4. **Arm 4 (Holo-structure prediction):** Gated strictly on Arm 3 passing validation and identifying ≥ 5 activity-type positions (≥ 3 within 15 Å of the heme Fe).

---

## Headline Verdicts

- **Arms 2–4: Verdict F — Mechanism without disparity.**
  - **1 of 6** pre-registered confirmatory tests fired after Benjamini–Hochberg correction against a fixed denominator of 6 (`q = 0.05`, plus each gate's own `p < 0.01`):
    - **Gate 7W (within-CYP2C9 mechanism, `n = 902`):** **FIRES** (`p = 0.00154`, `q = 0.00924`, Fisher OR `0.495`). AlphaMissense misses activity-type variants nearly twice as often as abundance-type variants (`17.6%` vs `9.6%`; threshold-free Mann–Whitney U `p = 0.00257`).
    - **Gate 8 & Arm 3 internal validation FAILED:** Despite `41.2%` global sequence identity between CYP2D6 and CYP2C9, only `22 of 76` (`28.9%`) allele-defining CYP2D6 sites share the same wild-type residue in CYP2C9 (`< 60%` threshold). `*10 P34S` validates (`abundance`), while `*17 T107I` and `*29 V136I` fail (`wt_mismatch`). Extending the mechanism finding to CYP2D6 remains **hypothesis only**.
    - **Ancestry axis (Gates 5, 6, 9):** Null across all three tests (`p = 0.526`, `0.386` / `0.394`, `0.453`). However, the clinical annotation gap is large overall: **66 of 143** (`46.2%`) frequency-documented alleles (and `58/86 = 67.4%` of missense-only alleles in SET A) have no assigned clinical function.
  - **Arm 4 trigger did not fire** (C1, C2, and C3 all failed), so holo-structure prediction was not run.
- **Arm 1: Verdict C — Wrong instrument.**
  - Gate 1 fails, Gate 2 passes (`*29` full-chain RMSD `2.221 Å`; `1.144 Å` on the catalytic core `31–497`), Gate 4 does not fire (`F(1,1) = 9.362`, `p = 0.2011`, `q = 0.5257`), and the catalytically dead `C443Y` heme-ligand knockout is the *least* perturbed structure (`0.352 Å` RMSD, lowest strain `0.0172`).
  - **Step 9 (Gate 3 GPU MSA depth ladder & 25-model dropout null)** was deliberately skipped (~165 GPU-hours; outside the six confirmatory tests) to close out Experiment 003.

---

## Transparency & Audit Notes

- **AI assistance:** Code scaffolding, pre-registration Part A, and report prose were drafted with AI assistance (Claude, audited with Antigravity); every reported number is generated mechanically from `results/*.json` and `results/*.csv` by [`scripts/build_report.py`](scripts/build_report.py).
- **Pre-registration timing & Part B:** `Experiment_003/Pre-registration.md` was committed publicly on GitHub (`egbeyon/bioMorphic`) at `fb166ae7dd84` (`2026-12-05T23:55:44Z`, witness `9df39f3` at `2026-12-06T15:49:35Z`), preceding all Arm 1, Arm 2, and Arm 3 analyses (`2026-12-06T16:28Z` onwards). §11 Part B was omitted (recorded in [`PRE-REGISTRATION.md`](PRE-REGISTRATION.md) Amendments).
- **Post-hoc audit (§7.1 of [`REPORT_003.md`](REPORT_003.md)):** Explicitly reports three post-hoc sensitivity checks — restricting Gate 6 to missense-only `SET B′` (`n = 28`), restricting Arm 1 to the catalytic core (`31–497`, removing N-terminal anchor flop at residue 28), and a threshold-free Mann–Whitney U test for Gate 7W — without modifying any pre-registered test or verdict.

---

## Repository Map

| Path | Role |
|---|---|
| [`PRE-REGISTRATION.md`](PRE-REGISTRATION.md) | Frozen study contract, gates, verdicts, and dated closure amendments |
| [`REPORT_003.md`](REPORT_003.md) / [`REPORT_003.pdf`](REPORT_003.pdf) | Full technical report (generated mechanically) |
| [`REPORT_003_PLAIN.md`](REPORT_003_PLAIN.md) / [`REPORT_003_PLAIN.pdf`](REPORT_003_PLAIN.pdf) | Plain-language report for non-specialists |
| [`RUNBOOK.md`](RUNBOOK.md) & [`WALKTHROUGH.md`](WALKTHROUGH.md) | Execution instructions and detailed lab manual |
| [`scripts/`](scripts/) | Local analysis pipeline (`bm_common.py`, `arm2_ancestry.py`, `arm3_mechanism.py`, `gate10_summary.py`, `build_report.py`, `make_report_pdf.py`, and `part_0/`) |
| [`notebooks/`](notebooks/) | Kaggle notebooks for ESM-2 scoring, Arm 1 strain/DSSP (CPU), and optional Step 9 MSA ladder (GPU, skipped) |
| [`data/`](data/) | Frozen cohort JSON, PharmVar VCFs, ESM-2 scores, CYP2C9 AlphaMissense TSV, requirements, and [`run_log_003.md`](data/run_log_003.md) |
| [`results/`](results/) | All frozen JSON/CSV outputs and Arm 1 PNG plots |

---

## Reproducing Locally

```bash
python -m venv .venv
.venv/Scripts/pip install -r data/requirements_003.txt

# Re-run Arms 2 & 3, multiplicity correction, reports, and PDFs:
.venv/Scripts/python.exe scripts/arm2_ancestry.py
.venv/Scripts/python.exe scripts/arm3_mechanism.py      # fetches cached MaveDB + UniProt inputs (~3 MB)
.venv/Scripts/python.exe scripts/gate10_summary.py
.venv/Scripts/python.exe scripts/build_report.py
.venv/Scripts/python.exe scripts/make_report_pdf.py
```

For Arm 1 (Parts 1/2/5) and ESM-2 scoring, see [`RUNBOOK.md`](RUNBOOK.md) Steps 3 and 5 (`notebooks/`).
