# Experiment 004 — *Playground vs. Catalog*

**Allele-level fairness can hide patient-level disparity:** a carrier-frequency-weighted, multi-pharmacogene audit of the clinical annotation gap and of variant-effect predictor error across global populations.

**Author:** Ebenezer S. Kunehepon · **Project:** BioMorph
**Status:** **COMPLETE** — pre-registration frozen at tag `prereg-004` (`68dbeea`), PLM scoring + Stage 2 confirmatory gates + Stage 3 figures + Stage 4 reports & PDFs complete.
**Builds on:** [Experiment 003](../Experiment_003/README.md) (pre-registration `fb166ae7dd84`)
**Reports:** [`REPORT_004.md`](REPORT_004.md) ([PDF](REPORT_004.pdf)) · [`REPORT_004_PLAIN.md`](REPORT_004_PLAIN.md) ([PDF](REPORT_004_PLAIN.pdf))

---

## The question

Variant-effect predictors and clinical annotation databases are benchmarked on **catalogs of alleles**, where every allele counts once. Patients are not distributed like catalogs. So a tool can be exactly fair across a catalog and badly unfair across patients.

Two questions, in priority order:

1. **Annotation gap (primary).** Among alleles patients actually carry, does the fraction with **no assigned clinical function** differ by ancestry?
2. **Predictor error (secondary).** Among impaired alleles patients actually carry, does the rate at which predictors call them benign differ by ancestry?

## Panel

8 CPIC pharmacogenes, 741 alleles, 9 biogeographic groups. Two tracks, never pooled:

| Track | Genes | SET B (benchmark) |
|---|---|---|
| Core autosomal | `CYP2D6` `CYP2C9` `CYP2B6` `SLCO1B1` `NUDT15` `DPYD` `TPMT` | 185 alleles, 113 impaired |
| X-linked (separate) | `G6PD` | 168 alleles, 164 impaired |

`CYP3A5`, `CYP2C19`, `VKORC1` and `UGT1A1` are excluded by pre-registered rule: their clinical burden is not predominantly missense, so a missense-predictor audit cannot speak to them.

Three predictor families: **AlphaMissense** (structure-derived), **ESM-2** (UniRef50 PLM), **ESM-1v** (UniRef90, variant-specialised). REVEL was evaluated and **dropped** — it is 96–100% blank in the available source and is SNV-only.

## Status

| Stage | What | State |
|---|---|---|
| 0 | Parallel CPIC ingest, cohort build, sizing | **done** — 8 genes in ~11 s |
| 0b | Wild-type residue verification vs UniProt (AD-18) | **done** — all 8 genes pass |
| 1a | AlphaMissense for all 8 accessions | **done** — 78,090 scores, 100% coverage of exported variants |
| 1b | Export the variant list for GPU scoring | **done** — 542 substitutions, 465 positions |
| — | Commit + tag `prereg-004` | **done** — git tag `prereg-004` (`68dbeea`) |
| 1 | ESM-2 + ESM-1v on Kaggle T4 | **done** — 1,084 scores, 0 missing, ρ = 0.885 |
| 2 | Confirmatory gates + descriptive HW + fragility audits | **done** — **Gate 4 (`q=0.0055`) & Gate G4 (`q=0.0046`) FIRE**; Gates 1, 2, 3, G3 null |
| 3–4 | Publication figures, reports, PDFs | **done** — 6 figures (`figures/`), `REPORT_004.{md,pdf}`, `REPORT_004_PLAIN.{md,pdf}` |

## Reproducing

```bash
# Analysis environment. The system Python here is 3.15.0rc3, which has no
# scientific wheels; this pins 3.12.
uv venv --python 3.12 .venv
uv pip install --python .venv/Scripts/python.exe pandas scipy statsmodels matplotlib

# Stage 0 -- needs no GPU, no API key, and no manual downloads.
python Experiment_004/scripts/stage0_ingest.py
python Experiment_004/scripts/stage0b_verify_residues.py
python Experiment_004/scripts/stage1a_alphamissense.py
python Experiment_004/scripts/stage1b_export_variants.py

# Stage 1 -- upload data/variants_to_score_004.csv + data/sequences_004.json
# to Kaggle as a dataset, run notebooks/stage1_plm_batch.ipynb on a T4,
# download plm_scores_004.csv into Experiment_004/data/.

# Stage 2 -- smoke first, ALWAYS.
.venv/Scripts/python.exe Experiment_004/scripts/stage2_analyze.py --smoke
#   ... then delete results/*_smoke.*, commit and tag prereg-004, and only then:
.venv/Scripts/python.exe Experiment_004/scripts/stage2_analyze.py
```

Unlike Experiment 003, **no step requires a hand-downloaded archive**. CPIC's API carries protein-level consequences directly, so the cohort is reproducible from a clean checkout.

## What Stage 0 already established

These are **descriptive** results, computed before the pre-registration existed and disclosed as such in [`PRE-REGISTRATION.md`](PRE-REGISTRATION.md) §4. They are not confirmed hypotheses.

**The annotation gap is carrier-weighted-unequal.** Summed frequency of strict-missense alleles with no assigned clinical function, per confirmatory group:

| Group | Unannotated carrier mass | Share of actionable mass | Median subjects genotyped |
|---|---|---|---|
| Sub-Saharan African | 0.2356 | 25.0% | 3,895 |
| African American/Afro-Caribbean | 0.1284 | 19.1% | 6,017 |
| Central/South Asian | 0.1110 | 21.1% | 80,757 |
| East Asian | 0.0544 | 7.3% | 28,118 |
| European | 0.0429 | 8.7% | 1,686,362 |
| Latino | 0.0300 | 9.1% | 349,333 |
| Near Eastern | 0.0189 | 3.3% | 3,254 |

A **5.49×** Sub-Saharan African / European unannotated mass ratio (`25.0%` vs `8.7%` actionable share), holding within `4.33×–8.41×` under leave-one-gene-out, and `2.73×` after dropping the three largest contributing alleles (`CYP2B6*11`, `SLCO1B1*27`, `TPMT*24`). Experiment 003 asked the same question **unweighted**, on one gene, and found null.

**The sampling base differs by up to 518× across confirmatory groups (1,688× across all 9).** Whether the disparity survives formal inference once that binomial sampling error is carried through (AD-9) is genuinely unknown, and is what Gate 1 tests. If it collapses, *that* is the finding: carrier-weighted fairness auditing is not yet possible for the populations that most need it.

## Data defects found and handled

Each was found in the live CPIC API and is documented with its rule in [`PRE-REGISTRATION.md`](PRE-REGISTRATION.md) §3.4.

1. **Multi-allelic rows.** CPIC ships two protein changes on one row for a position with two alternate bases. At CYP2D6 residue 169, `*8` carries **G169X (a stop)** and `*14` carries **G169R (missense)** — same row. Resolved by matching `variantallele` to the i-th alternate base; 8 unresolvable non-reference rows (including `NUDT15*3`, due to CPIC's ambiguous repeat state) exclude their allele rather than being guessed.
2. **Synonymous polymorphisms & codon-136 MNV.** `CYP2D6 1662G>C` (`rs1058164`, `p.Val136Val`) has null `proteinlocation` in CPIC across 95 alleles (`*2, *10, *14, *17, *29, *35`, etc.); classifying it as synonymous preserves 70 clean missense `CYP2D6` alleles and resolves the codon-136 dinucleotide MNV (`1660G>A + 1662G>C → p.V136I`) on 9 alleles including `*29`. Coding synonymous variants (`G6PD p.Y437Y`, `p.L128L`) and omitted `p.` prefixes (`G6PD Loma Linda`) are handled cleanly.
3. **Start-loss mutations (`Met1`).** Six initiation-codon variants (`pos = 1`) are classified as `start_loss` and excluded from strict missense-only, yielding `542/542` (100%) AlphaMissense coverage.
4. **`G6PD` does not use CPIC function vocabulary** — it uses WHO severity classes, and `activityvalue` is null for all 187 alleles. Scored against the CPIC terms it yields **zero** analysable alleles; mapped, it yields **168** (`164` impaired).
5. **Three-letter notation** (`p.Arg439Pro`) and **mixed classes in one string** (`p.Q172H, splice defect`).
6. **Frequency sums** off by up to +19% (`SLCO1B1`) and down to 0.49 (`DPYD`, which ships no reference-allele row). Asymmetric normalisation rule, conservative in both directions.
7. **`DPYD` has zero annotation gap** (`73/73`) and is 39.5% of SET B — perfectly separated, so excluded from Gate 2. **`TPMT` (`30/30`) and `NUDT15` (`4/4`) are 100% impaired**, so specificity is unestimable and the predictor outcome is the false-negative rate.
8. **CPIC holds no Sub-Saharan African frequency data for `G6PD` at all**, despite G6PD deficiency being most prevalent there.

## Repository map

| Path | Role |
|---|---|
| [`PRE-REGISTRATION.md`](PRE-REGISTRATION.md) | The contract: 20 frozen analysis decisions, 6 confirmatory gates + 2 descriptive simulations, 6 endings written in advance |
| [`config/genes_004.json`](config/genes_004.json) | The whole panel, declaratively. Adding a gene is an edit here and nothing else |
| [`scripts/bm004_common.py`](scripts/bm004_common.py) | The parser (read its header before changing it), status vocabularies, frozen thresholds |
| [`scripts/stage0_ingest.py`](scripts/stage0_ingest.py) | Parallel CPIC ingest + sizing |
| [`scripts/stage0b_verify_residues.py`](scripts/stage0b_verify_residues.py) | AD-18 wild-type verification against UniProt |
| [`scripts/stage1a_alphamissense.py`](scripts/stage1a_alphamissense.py) | AlphaMissense for all 8 accessions |
| [`scripts/stage1b_export_variants.py`](scripts/stage1b_export_variants.py) | The variant list the GPU notebook scores |
| [`notebooks/stage1_plm_batch.ipynb`](notebooks/stage1_plm_batch.ipynb) | ESM-2 + ESM-1v masked-marginal scoring |
| [`scripts/stage2_analyze.py`](scripts/stage2_analyze.py) | Gates 1–5, G6PD gates, fragility audits (Gates 1, 3, 5), BH correction |
| [`data/`](data/) | Frozen cohort, sizing report, parser audit, residue verification, AlphaMissense TSVs |
| [`results/`](results/) | Frozen Stage 2 outputs (`gates_004.json`, `allele_table_004.csv`, `summary_004.md`) |
| [`figures/`](figures/) | 6 publication-grade 300 DPI figures generated by `scripts/stage3_figures.py` |
| [`REPORT_004.md`](REPORT_004.md) / [`REPORT_004.pdf`](REPORT_004.pdf) | Full technical research report |
| [`REPORT_004_PLAIN.md`](REPORT_004_PLAIN.md) / [`REPORT_004_PLAIN.pdf`](REPORT_004_PLAIN.pdf) | Plain-language executive summary |

## Design note: why this is a one-day pipeline

Config is separated from engine. Stage 0 is stdlib-only, so the numbers the pre-registration depends on need no environment. Everything else keys off `config/genes_004.json`:

- **New gene set** → edit the JSON. No new ingestion code.
- **New predictor** → one column in Stage 1. Gates, fragility audits and multiplicity update automatically.
- **Experiment 005** → swap the cohort source, reuse verification, gating and reporting unchanged.
