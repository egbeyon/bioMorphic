# Experiment 004 — Full Research Report

**Title:** *Playground vs. Catalog: A Carrier-Frequency-Weighted, Multi-Pharmacogene Audit of the Clinical Annotation Gap and Variant-Effect Predictor Failure Across Global Populations*

**Author:** Ebenezer S. Kunehepon · **Project:** BioMorph  
**Date:** 2026-12-09 · **Pre-registration:** [`PRE-REGISTRATION.md`](PRE-REGISTRATION.md) (git tag `prereg-004`, commit `68dbeea`)  
**Builds on:** [Experiment 003](../Experiment_003/REPORT_003.md) (pre-registration `fb166ae7dd84`)  
**Primary outputs:** [`results/gates_004.json`](results/gates_004.json), [`results/allele_table_004.csv`](results/allele_table_004.csv), [`results/summary_004.md`](results/summary_004.md)

---

## Abstract & Verdict

Variant-effect predictors and clinical pharmacogenomic catalogs are routinely evaluated at the **catalog level**, where every unique allele counts once regardless of how many humans carry it. Experiment 004 audited **741 alleles across 8 CPIC pharmacogenes** (7 core autosomal genes: `CYP2D6`, `CYP2C9`, `CYP2B6`, `SLCO1B1`, `NUDT15`, `DPYD`, `TPMT`; plus 1 separate X-linked track: `G6PD`), **9 biogeographic groups**, and **3 distinct predictor families** (**AlphaMissense**, **ESM-2 650M**, and **ESM-1v 650M**) under a frozen pre-registration (`prereg-004`, 20 analysis decisions, 6 confirmatory gates with Benjamini–Hochberg control, and 2 descriptive Hardy–Weinberg patient simulations).

**Pre-registered Verdict — Ending E (Universal Partial-Function Blind Spot) + Null Confirmatory Ancestry Gates:**

1. **Universal Severity Blind Spot Replicated Across 8 Genes & 3 Predictor Families (Gates 4 & G4 FIRE):**
   - **Core autosomal panel (`Gate 4`, `n = 113` impaired alleles across 5 usable gene strata):** `p = 0.00137`, BH `q = 0.00547` — **FIRES**. Predictors systematically miss partial-function (*Decreased function*) alleles far more often than severe (*No function*) alleles: **AlphaMissense** `74.4%` vs `36.5%` missed (`CMH OR = 7.62, p = 0.00084`, consistent across **5/5 gene strata**); **ESM-2** `56.4%` vs `24.3%` (`OR = 7.06, p = 0.00137`); **ESM-1v** `41.0%` vs `29.7%` (`OR = 3.08, p = 0.076`). Threshold-free Mann–Whitney **AUROC is 0.702–0.732 (`p ≤ 0.00043`) for all three models**.
   - **Independent non-P450 X-linked replication (`Gate G4`, `G6PD`, `n = 163` impaired alleles):** `p = 0.00229`, BH `q = 0.00457` — **FIRES**, with **all three predictors firing independently**: **AlphaMissense** `59.5%` vs `15.9%` (`OR = 7.77`, Fisher `p = 5.13 × 10⁻⁷`, `AUROC = 0.793`), **ESM-2** `56.8%` vs `29.4%` (`OR = 3.16, p = 0.00229, AUROC = 0.716`), and **ESM-1v** `64.9%` vs `37.3%` (`OR = 3.10, p = 0.00304, AUROC = 0.745`).
2. **Catalog Accuracy Conceals Massive Patient-Level Failure (Descriptive Gates 5 & G5):**
   - On the **`G6PD` allele catalog**, AlphaMissense catches **74.2%** of impaired alleles (`catalog FNR = 25.8%`). Yet in simulated **hemizygous XY and diploid XX patients**, AlphaMissense **misses 95.0% of African American and 97.1–98.2% of European G6PD-deficient patients** (and ESM-1v misses **94.9–98.8%**) because the highest-frequency human deficiency alleles (`G6PD Asahi` `V68M`, `11.6%` African American, `AM = 0.493`, missed by all 3 models; `G6PD Mediterranean` `S188F`, `AM = 0.320`) sit directly inside the partial/moderate blind spot.
3. **Confirmatory Predictor Ancestry Disparity Is Null — Because Models Flip Direction (`Gate 3 p = 0.557`, `Gate G3 p = 0.773`):**
   - Patient-level false-negative rates swing dramatically across populations (**28–63 percentage points** per model), **but the models fail in opposite directions**. In core diploid simulations, **AlphaMissense** misses **81.7%** of Sub-Saharan African actionable patients vs **49.3%** European and **18.8%** East Asian, whereas **ESM-2 flips the exact opposite way**, missing **84.8%** of European actionable patients vs **51.9%** Sub-Saharan African and **36.6%** East Asian. Pre-registered rule **AD-20** (requiring ≥2 predictor families to agree on the same group and direction) prevented a single-model quirk from being misreported as a systemic ancestry bias.
4. **Confirmatory Annotation-Gap Gates Are Null Despite a 5.49× Raw Mass Ratio (`Gate 1 p = 0.779`, `Gate 2 p = 0.969`):**
   - At the unweighted catalog level (`Gate 2`, `n = 264`), assignment probability is completely unrelated to non-European enrichment (`OR = 0.994, p = 0.969`). At the carrier-weighted level (`Gate 1`), Sub-Saharan African carries **5.49×** the raw unannotated allele mass of European (`0.2356` vs `0.0429`, AD-9 95% CI `2.19–11.77×`), yet under the pre-registered within-gene permutation null of unannotated *share* (`25.0%` vs `8.7%`, omnibus spread `0.217`), heavy-tailed allele frequencies routinely produce spreads at least this large (`p = 0.779` with AD-9 binomial error; `p_fixed = 0.777`).

---

## 1. Background & Inheritance from Experiment 003

Experiment 003 audited one gene (`CYP2D6`, `n = 28` clean missense-only benchmark alleles) at the unweighted catalog level and reached three conclusions: (i) null ancestry disparity across all catalog axes (Gates 5, 6, 9; `p = 0.39–0.53`), (ii) a large overall clinical annotation gap (`46.2%` unassigned), and (iii) a mechanism-specific blind spot in `CYP2C9` DMS data (Gate 7W, `p = 0.00154`), where AlphaMissense missed catalytic/activity-type damage nearly twice as often as abundance/stability damage.

Experiment 004 was engineered to test four questions Experiment 003 could not answer:

| Limitation in Experiment 003 | Resolution in Experiment 004 |
|---|---|
| Single gene (`CYP2D6`, `n = 28` SET B) | 7 autosomal pharmacogenes (`SET B = 185`, `113` impaired) + independent X-linked `G6PD` (`SET B = 168`, `164` impaired) |
| Unweighted catalog rows only | Carrier-frequency-weighted audit using CPIC `freq_weighted_avg` + 100,000-patient Hardy–Weinberg simulations with AD-9 binomial uncertainty |
| Hand-downloaded PharmVar ZIP | Fully programmatic parallel CPIC API ingest + UniProt canonical sequence verification (AD-18) |
| Single DMS gene (`CYP2C9`) for mechanism gate | Clinical severity axis (CPIC *No function* vs *Decreased function*; G6PD WHO Class I–II vs III) tested across 8 genes and 3 distinct predictor families (`AlphaMissense`, `ESM-2`, `ESM-1v`) |

---

## 2. Cohort Construction, Data Audits & Pre-Registered Rules

### 2.1 Panel Sizing (`stage0_ingest.py`)

All counts below were frozen before `prereg-004` (`data/cohort_004.json`):

| Gene | Track | All alleles | Strict missense-only | SET A (with freq) | SET B (assigned) | SET B impaired | SET C (unassigned) | Unresolved rows |
|---|---|---|---|---|---|---|---|---|
| `CYP2D6` | core | 208 | 120 | 99 | 28 | 18 | 71 | 5 |
| `CYP2C9` | core | 94 | 87 | 69 | 32 | 31 | 37 | 0 |
| `CYP2B6` | core | 49 | 26 | 16 | 9 | 3 | 7 | 0 |
| `SLCO1B1` | core | 47 | 38 | 32 | 9 | 6 | 23 | 0 |
| `NUDT15` | core | 23 | 12 | 9 | 4 | 4 | 5 | 3 |
| `DPYD` | core | 84 | 73 | 73 | 73 | 21 | 0 | 0 |
| `TPMT` | core | 49 | 40 | 39 | 30 | 30 | 9 | 0 |
| **Core pooled** | **core** | **554** | **396** | **337** | **185** | **113** | **152** | **8** |
| `G6PD` | X-linked | 187 | 175 | 174 | 168 | 164 | 6 | 0 |

### 2.2 Live CPIC Data Defects Audited & Resolved Pre-Freeze

Before tagging `prereg-004`, programmatic auditing of the live CPIC API identified and resolved nine structural hazards (documented in `PRE-REGISTRATION.md` §3.4):

1. **Multi-allelic rows:** CPIC merges distinct alternate alleles at the same genomic site into semicolon-delimited strings (e.g. `CYP2D6` residue 169 pairs `*8` `p.G169X` stop with `*14` `p.G169R` missense). `bm004_common.resolve_change` matches each allele's `variantallele` to the corresponding alternate base. Eight non-reference repeat rows that cannot be disambiguated (`CYP2D6 *30, *40, *58, *145, *147`; `NUDT15 *3, *6, *9`) exclude their alleles rather than guessing. In particular, **`NUDT15*3` (`p.R139C`, 6.7% East Asian)** is conservatively excluded because CPIC annotates it as `GAGTCG(3) or GAGTCG(4)` following PharmVar's merger of `*2` into `*3`.
2. **Synonymous polymorphisms & codon-136 MNV:** Coding synonymous variants (`G6PD p.Y437Y` on Mediterranean Haplotype, `p.L128L` on Crispim) and `CYP2D6 1662G>C` (`rs1058164`, `p.Val136Val`, which CPIC leaves with `proteinlocation = None` across 95 alleles including `*2, *10, *14, *17, *29, *35`) are classified as `synonymous` rather than disqualifying `other`. On 9 `CYP2D6` alleles carrying both `1660G>A` (`p.V136M`) and `1662G>C` in codon 136 (including `*29`), the dinucleotide MNV (`GTG→ATC`) is resolved to **`p.V136I`** (verified against PharmVar v6.2.30 in Exp 003). `G6PD Loma Linda` (`p.N363K;N363K`, missing second `p.`) is parsed cleanly.
3. **Start-loss mutations (`Met1`):** Six `pos == 1` initiation-codon mutations (`CYP2C9 M1V`, `SLCO1B1 M1L`, `NUDT15 M1I/M1T`, `TPMT M1T/M1V`) are classified as `start_loss` and excluded from strict missense-only.
4. **AD-18 residue verification & predictor coverage:** All 8 genes passed AD-18 against canonical UniProt FASTAs (7 at `100.0%`; `G6PD` at `99.4%` with one CPIC data error, `Songklanagarind P66I`, where UniProt `P11413` has `F66`, dropped from scoring). All **`542 / 542` (100.0%)** exported substitutions were scored by **AlphaMissense**, **ESM-2 650M**, and **ESM-1v 650M** (`0` missing or non-finite values; Spearman ρ = `0.885` between ESM-2 and ESM-1v; `DPYD` 1,025 aa scored with centered 1,022-aa windows on all 73 variants).
5. **Group eligibility (AD-4) & sampling depth:** 7 of 9 CPIC biogeographic groups met the `≥ 15` impaired strict-missense allele threshold (`American` `n = 12` and `Oceanian` `n = 4` were excluded from confirmatory testing). Median genotyped subject counts varied by **518× across the 7 confirmatory groups** (European `1,686,362` vs Near Eastern `3,254`; `433×` vs Sub-Saharan African `3,895`) and **1,688× across all 9** (Oceanian `999`). **CPIC holds zero Sub-Saharan African frequency data for `G6PD`.**

---

## 3. Master Confirmatory & Descriptive Gate Table

Pre-registered fixed cutoffs (AD-11): **AlphaMissense** `≥ 0.5000`; **ESM-2** sign-flipped LLR `≥ 4.8237`; **ESM-1v** sign-flipped LLR `≥ 4.5719` (cohort-wide medians applied identically to every gene, group, and track). Confirmatory BH families (AD-14): **Core track `m = 4`** (Gates 1–4); **G6PD track `m = 2`** (Gates G3–G4); each gate must additionally satisfy own `p < 0.01` and BH `q < 0.05`.

| Gate | Track | Level | Primary Statistic | p | BH q | Fires? |
|---|---|---|---|---|---|---|
| **Gate 1** *(primary)* | Core (`m=4`) | Patient | Max–min unannotated share spread `T_obs = 0.217` (95% CI `0.131–0.524`) | `0.77922` (`p_fixed = 0.77702`) | `0.96901` | No |
| **Gate 2** | Core (`m=4`) | Catalog | Logit `function_assigned ~ enrich_mean_z` (`n = 264`, DPYD dropped): `OR = 0.994` | `0.96901` (`enrich_max p = 0.925`) | `0.96901` | No |
| **Gate 3** | Core (`m=4`) | Patient | Carrier-weighted FNR pairwise vs EUR (2nd-smallest directional `q_within_gate`) | `0.55674` | `0.96901` | No |
| **Gate 4** | Core (`m=4`) | Severity | Stratified CMH partial vs severe across 5 strata (2nd-smallest directional `p`) | **`0.00137`** | **`0.00547`** | **YES** |
| **Gate 5** *(descriptive)* | Core | Diplotype | 100k diploid HW missed-actionable spread: AM `62.9 pp`, ESM-2 `48.2 pp`, ESM-1v `28.1 pp` | — *(descriptive)* | — | — |
| **Gate G3** | G6PD (`m=2`) | Patient | Carrier-weighted FNR across 5 groups with data (2nd-smallest directional `q_within_gate`) | `0.77286` | `0.77286` | No |
| **Gate G4** | G6PD (`m=2`) | Severity | WHO III (`n=37`) vs WHO I–II (`n=126`) miss rate (2nd-smallest directional `p`) | **`0.00229`** | **`0.00457`** | **YES** |
| **Gate G5** *(descriptive)* | G6PD | XY & XX | 100k XY / XX HW missed deficiency rate: up to `95–98%` (AM & ESM-1v) | — *(descriptive)* | — | — |

---

## 4. Headline Discovery: Universal Partial-Function Blind Spot (Gates 4 & G4)

Both severity gates fired decisively after BH correction (`q = 0.00547` in Core; `q = 0.00457` in independent `G6PD`). Crucially, **all six predictor × track combinations** showed strong, cutoff-free separation in the exact predicted direction (`AUROC = 0.702–0.793`, every Mann–Whitney `p ≤ 0.00043`).

![Experiment 004 Headline Finding — Universal Partial-Function Blind Spot](figures/fig1_severity_blindspot.png)

### 4.1 Per-Predictor Breakdown (Gates 4 & G4)

| Track | Predictor | Cutoff | Severe Missed | Partial Missed | Stratified CMH OR | CMH p (Fisher p) | Threshold-free AUROC (MW p) |
|---|---|---|---|---|---|---|---|
| **Core** (`n = 113`, 5 strata) | **AlphaMissense** | `0.500` | `36.5%` (27/74) | **`74.4%`** (29/39) | **7.62** | **`0.00084`** | **0.732** (`5.3 × 10⁻⁵`) |
| **Core** (`n = 113`, 5 strata) | **ESM-2 (650M)** | `4.824` | `24.3%` (18/74) | **`56.4%`** (22/39) | **7.06** | **`0.00137`** | **0.702** (`0.00043`) |
| **Core** (`n = 113`, 5 strata) | **ESM-1v (650M)** | `4.572` | `29.7%` (22/74) | **`41.0%`** (16/39) | 3.08 | `0.07646` | **0.703** (`0.00041`) |
| **G6PD** (`n = 163`, independent) | **AlphaMissense** | `0.500` | `15.9%` (20/126) | **`59.5%`** (22/37) | **7.77** | **`< 10⁻⁶`** (`5.1 × 10⁻⁷`) | **0.793** (`6.4 × 10⁻⁸`) |
| **G6PD** (`n = 163`, independent) | **ESM-2 (650M)** | `4.824` | `29.4%` (37/126) | **`56.8%`** (21/37) | **3.16** | **`0.00229`** (`0.00323`) | **0.716** (`6.9 × 10⁻⁵`) |
| **G6PD** (`n = 163`, independent) | **ESM-1v (650M)** | `4.572` | `37.3%` (47/126) | **`64.9%`** (24/37) | **3.10** | **`0.00304`** (`0.00435`) | **0.745** (`6.3 × 10⁻⁶`) |

### 4.2 Why This Eliminates P450 Circularity

In Experiment 003, the mechanism signal rested on one CYP enzyme (`CYP2C9` DMS). Here:
- In the core track, **AlphaMissense misses partial alleles more often than severe alleles in 5 out of 5 usable genes**: `CYP2C9` (`19/21` vs `6/10`), `CYP2D6` (`4/10` vs `1/8`), `DPYD` (`3/5` vs `2/16`), `NUDT15` (`2/2` vs `1/2`), and `TPMT` (`1/1` vs `16/29`).
- In **`G6PD`** — a completely unrelated, non-P450 cytosolic oxidoreductase on the X chromosome with zero shared evidence base — **all three predictor families fire independently** (`p = 5.1 × 10⁻⁷`, `0.00229`, and `0.00304`). The partial-function blind spot is a general property of evolutionary and structure-derived missense predictors, not a quirk of P450 enzymes or one model architecture.

![Independent X-Linked Track (G6PD) — Score Distributions & Gate G5](figures/fig5_g6pd_track.png)

---

## 5. Playground vs. Catalog: Why Unweighted Sensitivity Hides Patient Failure (Gates 3, G3, 5 & G5)

### 5.1 The G6PD Clinical Paradox

Comparing unweighted **catalog FNR** against carrier-weighted **Hardy–Weinberg patient failure** exposes a striking disconnect between benchmark scores and bedside performance:

- **AlphaMissense on `G6PD`:** Catalog FNR is only **`25.8%`** (`74.2%` of impaired alleles caught). Yet in simulated patients (Gate G5), AlphaMissense misses **`95.0%` of African American** (95% AD-9 CI `95.1–95.4%` XY; `94.8–95.1%` XX) and **`97.1–98.2%` of European** G6PD-deficient patients.
- **ESM-1v on `G6PD`:** Catalog FNR is `43.6%`, yet simulated patient failure is **`95.3%` African American** and **`98.3–98.8%` European**.
- **ESM-2 on `G6PD`:** Catalog FNR is `35.6%`, yet patient failure reaches **`94.7%` African American** (while dropping to `36.3%` Central/South Asian and `60.9%` European because ESM-2 catches `G6PD Mediterranean` `S188F` at `5.77 ≥ 4.82` whereas AlphaMissense `0.320` and ESM-1v `4.57` miss it).
- **Mechanistic cause:** Real human deficiency is dominated by common partial-function alleles — above all **`G6PD Asahi` (`V68M`, WHO Class III, `11.6%` African American)**, which is called benign by **all three predictors** (`AM = 0.493`, `ESM-2 = 3.45`, `ESM-1v = 3.02`).

![Playground vs. Catalog — Unweighted Allele Benchmarks Conceal Patient-Level Failure Rates](figures/fig2_catalog_vs_patient_paradox.png)

### 5.2 Why Gate 3 Did Not Fire: Opposing Model Quirks Across Ancestries

In the core 7-gene track, **Gate 3 (`p = 0.557`)** and **Gate G3 (`p = 0.773`)** did **not** fire — not because patient-level error rates are uniform across populations, but because **predictors flip direction**:

| Core Group | AlphaMissense FNR (HW Diploid Missed) | ESM-2 FNR (HW Diploid Missed) | ESM-1v FNR (HW Diploid Missed) |
|---|---|---|---|
| **European** *(ref)* | `49.9%` (`49.3%`) | **`85.8%`** (`84.8%`) | **`65.5%`** (`64.3%`) |
| **Sub-Saharan African** | **`83.6%`** (`81.7%`; Δ `+33.7 pp`, `p = 0.079`) | `56.8%` (`51.9%`; Δ **`-29.0 pp`**) | `55.2%` (`48.7%`; Δ **`-10.3 pp`**) |
| **African American** | **`81.8%`** (`79.6%`; Δ `+31.9 pp`, `p = 0.084`) | `57.5%` (`52.4%`; Δ **`-28.3 pp`**) | `54.8%` (`49.8%`; Δ **`-10.7 pp`**) |
| **East Asian** | `16.6%` (`18.8%`; Δ `-33.3 pp`) | `32.3%` (`36.6%`; Δ `-53.5 pp`) | `32.0%` (`36.2%`; Δ `-33.5 pp`) |
| **Central/South Asian** | `61.1%` (`59.0%`; Δ `+11.3 pp`) | `75.4%` (`74.3%`; Δ `-10.4 pp`) | `46.2%` (`44.4%`; Δ `-19.3 pp`) |
| **Latino** | `72.3%` (`71.6%`; Δ `+22.4 pp`) | `62.8%` (`61.4%`; Δ `-23.0 pp`) | `49.7%` (`48.8%`; Δ `-15.8 pp`) |
| **Near Eastern** | `47.3%` (`46.4%`; Δ `-2.6 pp`) | `81.3%` (`80.3%`; Δ `-4.5 pp`) | `61.2%` (`59.4%`; Δ `-4.2 pp`) |

The allele-level heatmap (**Figure 3B**) explains the flip completely:
- **AlphaMissense** calls **7 major African-enriched impaired alleles benign**: `CYP2D6*17` (`0.253`), `CYP2D6*29` (`0.216`), `CYP2C9*8` (`0.080`), `CYP2B6*18` (`0.382`), `TPMT*3C` (`0.428`), `DPYD c.557A>G` (`0.153`), and `CYP2C9*11` (`0.241`), while catching East Asian `CYP2D6*10` (`0.757`) and `SLCO1B1*15` (`0.613`).
- **ESM-2** catches `CYP2D6*29` (`5.31`), `CYP2B6*18` (`5.28`), `DPYD c.557A>G` (`5.07`), and `CYP2C9*11` (`5.76`), **but misses European-common `SLCO1B1*15` (`3.68`), `CYP2C9*2` (`4.54`), and `CYP2C9*3` (`0.79`)** — flipping the worst-affected population from Sub-Saharan Africa to Europe!
- **All three models miss `CYP2D6*17`, `CYP2C9*3`, `CYP2C9*8`, `TPMT*3C`, and `TPMT*8`.**

![Why Gate 3 Did Not Fire (AD-20) — Opposing Model Quirks on Common Partial Alleles](figures/fig3_ancestry_model_flip.png)

This validates **AD-20**: had Experiment 004 tested AlphaMissense alone without ESM-2 and ESM-1v, the `+33.7 pp` Sub-Saharan African FNR gap might have been mistaken for a universal ancestry bias in protein AI. Instead, multi-family testing reveals **model-specific vulnerability to whichever common partial-function alleles happen to dominate a population**.

---

## 6. Clinical Annotation Gap & Sampling-Depth Imbalance (Gates 1 & 2)

Neither confirmatory annotation-gap gate fired:

- **Gate 2 (Catalog, unweighted; `n = 264`, `DPYD` excluded for 73/73 separation):** Dead null — `coef = -0.0062`, `OR = 0.994`, **`p = 0.969`** (sensitivity `enrich_max`: `coef = -0.0160, p = 0.925`). In CPIC's allele catalog, non-European-enriched alleles are assigned clinical function at essentially the same per-allele rate as European-enriched alleles once gene fixed effects, total frequency, and group coverage are controlled.
- **Gate 1 (Patient, carrier-weighted; PRIMARY):** Observed omnibus max–min spread of unannotated share across the 7 eligible groups is `T_obs = 0.217` (`25.0%` Sub-Saharan African vs `3.3%` Near Eastern; `8.7%` European). Under 10,000 joint within-gene permutations of `(function_assigned, impaired)`, **`p = 0.77922`** (with AD-9 binomial error) and **`p_fixed = 0.77702`** (without binomial error).

**Why did Gate 1 return `p = 0.779` even though Sub-Saharan African carries `5.49×` more unannotated allele mass than European (`0.2356` vs `0.0429`, AD-9 95% CI `2.19–11.77×`)?**
Two structural reasons:
1. Sub-Saharan African also carries much higher *impaired* missense allele mass (`0.7085` vs `0.4523` European), so its unannotated *share* (`25.0%`) is a 2.88× ratio vs European (`8.7%`), not 5.49×.
2. Because allele frequencies within each pharmacogene are heavily right-skewed (a few alleles carry 10–40% mass while dozens carry <0.1%), randomly permuting which alleles within a gene are unassigned routinely lands an unassigned label on a high-frequency allele in one of the 7 groups, producing a 7-group max–min spread `≥ 0.217` in **78% of random permutations**.

Thus, **the descriptive CPIC annotation burden in Sub-Saharan African patients (`0.2356` unannotated allele mass, 95% CI `2.19–11.77×` over European) is a real, actionable curation target**, even though the pre-registered omnibus permutation test cannot reject random allocation of annotation status across alleles of skewed frequency.

![Clinical Annotation Gap (Gates 1 & 2) & Sampling Depth](figures/fig4_annotation_gap_gate1_gate2.png)

---

## 7. Mandatory Fragility Audits & Experimental Priority Hit-List

All fragility audits mandated in `PRE-REGISTRATION.md` §7 ran across Gates 1, 3, and 5 (**Figure 6**):

1. **Gate 1 Leave-One-Gene-Out:** The `5.49×` Sub-Saharan African / European unannotated mass ratio holds between **`4.33×`** (dropping `SLCO1B1`) and **`8.41×`** (dropping `CYP2D6`). Dropping the top 3 contributing alleles (`CYP2B6*11`, `SLCO1B1*27`, `TPMT*24`) leaves **`2.73×`**.
2. **Gate 3 Leave-One-Allele-Out:** Patient-level FNR is highly concentrated in a small set of common alleles. Dropping just the top 3 missed alleles drops AlphaMissense's Sub-Saharan African FNR from `83.6%` → `77.4%` (`-CYP2D6*17`) → `71.4%` (`-CYP2D6*29`) → **`64.9%`** (`-CYP2C9*8`); dropping `SLCO1B1*15`, `CYP2C9*2`, and `CYP2C9*3` drops ESM-2's Near Eastern FNR from `81.3%` → **`47.5%`**.
3. **Gate 4 & G4 Per-Gene Strata:** As shown in **Figure 6C**, AlphaMissense misses partial alleles more often than severe alleles in **6 of 6 usable genes** (`CYP2C9`, `CYP2D6`, `DPYD`, `NUDT15`, `TPMT`, `G6PD`).

![Mandatory Fragility & Stratum Audits](figures/fig6_fragility_audits.png)

### Actionable Experimental Curation Priority Hit-List (Top Unannotated Carrier Mass in Sub-Saharan African)

Just **5 unannotated missense alleles account for 66.9%** of Sub-Saharan Africa's unannotated strict-missense carrier mass across all 7 autosomal pharmacogenes:

| Rank | Gene & Allele | Substitutions | CPIC Status | SSA Frequency | Share of SSA Unannotated Mass | AlphaMissense | ESM-2 (flip LLR) | ESM-1v (flip LLR) |
|---|---|---|---|---|---|---|---|---|
| 1 | `CYP2B6*11` | `M46V` | Uncertain function | `0.07093` | `30.1%` | `0.177` | `0.67` | `-0.47` |
| 2 | `SLCO1B1*27` | `F400L, N130D` | Uncertain function | `0.03681` | `15.6%` | `0.487` | `1.30` | `0.50` |
| 3 | `TPMT*24` | `Q179H` | Uncertain function | `0.01903` | `8.1%` | `0.181` | `3.16` | `1.09` |
| 4 | `SLCO1B1*30` | `I222V, N130D` | Uncertain function | `0.01568` | `6.7%` | `0.072` | `1.30` | `0.97` |
| 5 | `CYP2D6*106` | `E418K` | Uncertain function | `0.01497` | `6.4%` | `0.148` | `4.82` | `4.34` |

*(Note: all five score below AlphaMissense's 0.50 cutoff — with `SLCO1B1*27` sitting right on the threshold at `0.487` and `CYP2D6*106` crossing ESM-2's `4.824` cutoff at `4.825` — which, given Gate 4's partial-function blind spot, underscores why in-silico scores cannot clear these alleles without functional assays.)*

---

## 8. Honest Scorecard on Pre-Registered Predictions (`PRE-REGISTRATION.md` §9)

Every prediction written before `prereg-004` is graded below with zero post-hoc edits:

| # | Advance Prediction (frozen at `prereg-004`) | Pre-reg Confidence | Observed Result | Grade |
|---|---|---|---|---|
| 1 | **Gate 1 fires** (carrier-weighted annotation gap) | Moderate | `p = 0.779`, `q = 0.969` (`p_fixed = 0.777`) | **WRONG** |
| 2 | **Gate 2 is null or weakly positive** | Low | `OR = 0.994`, `p = 0.969` (dead null) | **RIGHT** |
| 3 | **Ending A obtains** (Gate 1 fires, Gate 2 null) | Low-moderate | Gate 1 did not fire → **Ending E** (+ null ancestry gates) | **WRONG** |
| 4 | **Gate 3 is null** | Moderate | `p = 0.557`, `q = 0.969` (G6PD `p = 0.773`) | **RIGHT** |
| 5 | **Gate 4 fires** in core track | Moderate | `p = 0.00137`, `q = 0.00547` (**FIRES**) | **RIGHT** |
| 6 | **Gate G4 fires** in independent G6PD track | Moderate | `p = 0.00229`, `q = 0.00457` (**FIRES**, all 3 predictors!) | **RIGHT** |
| 7 | **Gate 5 (descriptive)** shows cross-group spread driven by dominant genes | Low | Spreads `28–63 pp` core & `95–98%` missed G6PD patients | **RIGHT** |
| 8 | **`CYP2B6*11` is #1 SSA unannotated contributor** *(Stage 0 traceable, not a blind prediction)* | — | Confirmed (`30.1%` of SSA unannotated mass) | *Traceable* |

**Final Blind Scorecard: 5 Right, 2 Wrong.** Both misses (Predictions #1 and #3) proved why running the pre-registered permutation null mattered: a visually dramatic `5.49×` raw mass ratio did not survive the pre-registered omnibus share permutation test, while the mechanism blind spot (Predictions #5 and #6) replicated decisively across both tracks.

---

## 9. Limitations & What Would Make This Experiment Wrong

1. **CPIC frequencies are convenience-sampled, not population-random**, with `518×–1,688×` depth disparities and **complete absence of Sub-Saharan African `G6PD` data**. Every carrier-weighted figure describes CPIC's clinical record, not a census of humanity.
2. **Strict missense-only exclusions omit major non-missense clinical alleles** — including `CYP2D6*4/*5/*41`, `CYP2B6*6`, `DPYD*2A/HapB3`, `Met1` start-loss mutations, and **`NUDT15*3` (`p.R139C`, 6.7% East Asian)**, which was conservatively excluded as `unresolved` due to CPIC's `GAGTCG(3) or GAGTCG(4)` repeat annotation.
3. **AlphaMissense incorporates human population frequency priors during training**, which cannot be disentangled from protein-structural effects here. The convergence of AlphaMissense with purely evolutionary PLMs (**ESM-2** and **ESM-1v**, neither trained on human allele frequencies) on Gates 4 and G4 confirms the severity blind spot is not a population-prior artefact.
4. **AD-16 diplotype simulation simplifies CPIC activity scores** to impaired-allele counts (`0 / 1 / 2`) because `activityvalue` is absent for G6PD and incomplete elsewhere.
5. **Pre-registered PLM cutoffs (AD-11) used cohort-wide medians** (`4.82` for ESM-2, `4.57` for ESM-1v). Although cutoff choice affects single-model CMH p-values (e.g., ESM-1v Core CMH `p = 0.076`), **threshold-free Mann–Whitney AUROC (`0.702–0.793`, all `p ≤ 0.00043`)** proves the severity blind spot is completely independent of cutoff selection.

---

## 10. Reproducibility & Cryptographic Audit Trail

| Artifact | Path / Reference | Verification |
|---|---|---|
| Pre-registration freeze | Git tag `prereg-004` (`68dbeea`) | Committed & tagged before Kaggle PLM run and Stage 2 real run |
| PLM scores (`1,084` rows) | [`data/plm_scores_004.csv`](data/plm_scores_004.csv) | SHA-256 `69e5fab0ac5b599dc924553df19de2c37681a9570ed263821388def0cc0fe800` |
| Stage 2 results JSON | [`results/gates_004.json`](results/gates_004.json) | SHA-256 `7627cb93bc78337027026c1ff12f80fe6ba6e17c0c008ab782d3f4f4850bd6dd` |
| AlphaMissense TSVs (`78,090` scores) | [`data/alphamissense_manifest_004.json`](data/alphamissense_manifest_004.json) | Per-file SHA-256 hashes recorded for all 8 accessions |
| Stage 3 figures script | [`scripts/stage3_figures.py`](scripts/stage3_figures.py) | Deterministic 300 DPI regeneration of Figures 1–6 |
