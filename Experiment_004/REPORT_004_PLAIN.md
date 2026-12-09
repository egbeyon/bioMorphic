# Experiment 004 — Plain-Language Summary (*Playground vs. Catalog*)

**Author:** Ebenezer S. Kunehepon · **Project:** BioMorph · **Date:** 2026-12-09  
**Full technical report:** [`REPORT_004.md`](REPORT_004.md) · **Pre-registration:** [`PRE-REGISTRATION.md`](PRE-REGISTRATION.md) (`prereg-004`, commit `68dbeea`)

---

## The Question in One Sentence

When AI tools predict whether a genetic variant breaks a drug-processing enzyme, **does testing them on a flat catalog of rare and common variants hide how badly they fail on real patients across global populations?**

---

## What We Tested

We audited **741 pharmacogene alleles across 8 clinically important drug-response genes** (`CYP2D6`, `CYP2C9`, `CYP2B6`, `SLCO1B1`, `NUDT15`, `DPYD`, `TPMT`, plus `G6PD` analyzed separately because it sits on the X chromosome) across **9 global ancestry groups** and **3 independent AI predictors**:

- **AlphaMissense** (structure-informed deep learning)
- **ESM-2 (650M)** (general protein language model trained on UniRef50)
- **ESM-1v (650M)** (variant-effect protein language model trained on UniRef90)

Every rule, cutoff, and statistical test was frozen in a public git tag (`prereg-004`) *before* scoring a single variant with ESM-2 or ESM-1v or running the final analysis.

---

## What We Found (4 Clear Takeaways)

### 1. All Three AI Models Share a Universal Blind Spot for "Partial-Damage" Variants (Confirmed!)

This is the headline discovery of Experiment 004 — and it cleanly replicates and generalizes Experiment 003's single-gene finding across **8 genes, 276 impaired clinical alleles, and 3 distinct AI families**:

- AI predictors are reasonably good at spotting **completely broken** ("No function" / severe) enzymes, **but systematically miss "half-broken" ("Decreased function" / partial) enzymes 3 to 8 times more often**.
- **Core 7-gene panel (`Gate 4`, BH `q = 0.0055` — FIRES):** AlphaMissense misses **74%** of partial-function alleles vs **36%** of severe alleles (consistent across **all 5 usable genes**); ESM-2 misses **56%** vs **24%**; ESM-1v shows the same pattern (`AUROC = 0.703, p = 0.00041` cutoff-free).
- **Independent replication in `G6PD` (`Gate G4`, BH `q = 0.0046` — FIRES):** **All three AI models fire independently** (`p = 5.1 × 10⁻⁷` for AlphaMissense, `p = 0.0023` for ESM-2, `p = 0.0030` for ESM-1v), separating severe from partial alleles with **AUROC = 0.72–0.79**.

![Universal Partial-Function Blind Spot Across 8 Pharmacogenes](figures/fig1_severity_blindspot.png)

### 2. Catalog Benchmarks Hide Catastrophic Patient-Level Failure

Here is where the **"Playground vs. Catalog"** distinction hits hardest:

- On the **`G6PD` allele catalog**, AlphaMissense catches **74%** of impaired alleles (only `26%` missed) — a score that looks reassuring on paper.
- Yet when we weight alleles by how often **real patients** actually carry them, **AlphaMissense misses 95% of African American and 97–98% of European G6PD-deficient patients** (and ESM-1v misses **95–99%**).
- **Why?** Most real patients don't carry ultra-rare completely broken variants; they carry common **partial-function** variants — such as **`G6PD Asahi` (`V68M`, carried by 11.6% of African American chromosomes)**, which **all three AI models call benign**.

![Playground vs. Catalog — Unweighted Benchmarks Conceal Patient-Level Failure](figures/fig2_catalog_vs_patient_paradox.png)

### 3. Huge Population Gaps Exist — But Different AI Models Fail on *Different* Populations

Our formal ancestry-disparity test for predictors (`Gate 3`, `p = 0.557`; `Gate G3`, `p = 0.773`) did **not** fire — and the reason is a major methodological lesson:

- **AlphaMissense** misses **82% of Sub-Saharan African** actionable patients vs **49% of European** and **19% of East Asian** patients (missing 7 major African-enriched impaired alleles: `CYP2D6*17`, `CYP2D6*29`, `CYP2C9*8`, `CYP2B6*18`, `TPMT*3C`, `DPYD c.557A>G`, `CYP2C9*11`).
- **ESM-2 flips the exact opposite direction:** it misses **85% of European** actionable patients vs **52% of Sub-Saharan African** and **37% of East Asian** patients (missing `SLCO1B1*15`, `CYP2C9*2`, and `CYP2C9*3`).

Because our pre-registration required **at least two predictor families to agree on the same group and direction (AD-20)**, we avoided falsely labeling a single model's quirk as a universal ancestry bias. Instead, the real danger is **deploying any single AI predictor clinically without checking which high-frequency local alleles it misses**.

![Opposing Model Quirks Across Global Populations](figures/fig3_ancestry_model_flip.png)

### 4. Clinical Annotation Gaps Are Real on the Ground, But Not Statistically Distinct Under Permutation

- In the unweighted CPIC catalog (`Gate 2`), non-European alleles are annotated at the same rate as European alleles (`OR = 0.994, p = 0.969` — dead null).
- Weighted by carriers, Sub-Saharan African populations carry **5.49× more unannotated allele mass** than Europeans (`0.2356` vs `0.0429`, 95% CI `2.19–11.77×`), led by just five alleles (`CYP2B6*11`, `SLCO1B1*27`, `TPMT*24`, `SLCO1B1*30`, `CYP2D6*106`).
- However, our primary permutation test (`Gate 1`, `p = 0.779`) did **not** fire: because allele frequencies are sharply concentrated in a few common variants, randomly shuffling which alleles lack clinical labels produces spreads this wide 78% of the time. Meanwhile, genotyping depth varies by **518×–1,688×** across groups (`1.69M` median subjects in Europe vs `3,895` in Sub-Saharan Africa and `0` in CPIC for Sub-Saharan African `G6PD`).

![Clinical Annotation Gap & Sampling Depth](figures/fig4_annotation_gap_gate1_gate2.png)

---

## Keeping Ourselves Honest: What We Predicted vs. What Happened

Before running the analysis, we wrote down 7 blind predictions in `PRE-REGISTRATION.md`:
- **5 were right:** Gate 2 null, Gate 3 null, **Gate 4 fires**, **Gate G4 fires** (independent G6PD), and large Gate 5 descriptive spreads.
- **2 were wrong:** We expected Gate 1 to fire (it didn't, `p = 0.779`) and expected Ending A (Catalog null + Gate 1 firing). Keeping those wrong predictions visible is the whole point of pre-registration.

---

## Bottom Line for Clinicians, AI Builders & Experiment 005

1. **Never validate pharmacogenomic AI on flat allele catalogs alone.** Always report **carrier-weighted patient sensitivity** alongside catalog sensitivity — a `74%` catalog score can correspond to **`95%` patient failure**.
2. **The core unsolved problem in pharmacogenomic AI is *partial loss of function*, not complete loss of function.** Across 8 genes and 3 architectures, predictors fail to detect subtle kinetic/activity reductions that still cause real drug toxicity or treatment failure.
3. **Priority targets for lab curation:** Experimentally characterizing just **5 unannotated missense alleles** (`CYP2B6*11`, `SLCO1B1*27`, `TPMT*24`, `SLCO1B1*30`, `CYP2D6*106`) would close **67%** of Sub-Saharan Africa's unannotated missense pharmacogene burden in CPIC — and **Experiment 005** can tackle why partial-function mutations evade both evolutionary PLMs and structural predictors (e.g., active-site / substrate-binding vs fold-stability features).
