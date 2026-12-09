# BioMorph — Experiment 004 Master Blueprint & Future Roadmap

**Author:** Ebenezer S. Kunehepon · **Project:** BioMorph  
**Date:** 2026-12-09 (Fact-Checked & Updated)  
**Builds directly on:** [Experiment 003 (`REPORT_003.md`)](../03/REPORT_003.md)

> **How to read this document.** Every big science idea below is written so a curious **six-year-old** can picture it, while keeping the **real technical terms** right beside the plain words. It is also designed as a **1-day parallel research engine** — showing how to execute a publication-grade study in **4 to 6 hours** instead of weeks, without cutting a single corner on rigor.

---

## Where Experiment 003 Left Us (The 30-Second Recap)

Your body has tiny robot chefs called **enzymes** and delivery trucks called **transporters** (collectively called **pharmacogenes**) that handle medicines. Different people inherit slightly different versions (**alleles**) of them.

In **Experiment 003**, we proved four solid facts:
1. **The lab library is half empty.** Almost half of all known `CYP2D6` alleles (`66/143`) have never been measured in a lab.
2. **AI is a great carpenter and a bad mechanic.** In `CYP2C9` (`n = 902`), **AlphaMissense** catches broken proteins that **fall apart** (**abundance-type**, `9.6%` missed) nearly twice as well as proteins that **stay whole yet fail to chop** (**activity-type**, `17.6%` missed, `p = 0.00154`).
3. **Naive cousin-copying fails.** `CYP2D6` and `CYP2C9` are `41.2%` alike overall, yet only `22/76` (`28.9%`) clinical spots start with the same building block (**wild-type residue**).
4. **Empty still photos miss broken chemistry.** Breaking `CYP2D6`'s iron-holding hook (`C443Y`) kills the enzyme dead, yet **apo-AlphaFold2** drew it looking *more normal* than a working allele (`*2`).

### Why We Split the Roadmap Cleanly (Audit Correction)
Gluing a clinical population-genetics study onto a 4-tier molecular dynamics simulation in a single experiment is a scope-creep trap: it dilutes statistical power and mixes two different scientific communities. Instead, BioMorph now moves in **three razor-sharp, sequential studies**:

- **Experiment 004 (TODAY — 4 to 6 hours, Low Compute, Maximum Clinical Impact):** *Playground vs. Catalog* — Multi-Pharmacogene Carrier-Weighted Clinical Equity Audit (upgraded with 3 predictor families, Hardy–Weinberg patient simulation, and leave-one-out fragility audits).
- **Experiment 005 (Flagship Structural AI / Biophysics):** *The 4-Tier Showdown* (Options 2 + 3 combined cleanly) — PLM → AF2 → Boltz-2/Chai-1 Holo Co-Folding → Explicit-Solvent Holo Molecular Dynamics on **verified soluble paired DMS enzymes** (`CYP2C9` [heme] vs. `NUDT15` & `GCK`/`PTEN` [non-heme controls]).
- **Experiment 006 (Precision Pharmacology):** *Paper vs. Cardboard* — Predicting Substrate-Specific `allele × drug` Interactions in `CYP2D6` & `CYP2C9`.

---

# EXPERIMENT 004 (EXECUTE TODAY): *Playground vs. Catalog*

**Technical Title:** *Allele-Level Fairness Can Hide Patient-Level Disparity: A Carrier-Frequency-Weighted, Multi-Pharmacogene Audit of Three Variant-Effect Predictor Families Across Global Populations*  
**Target Wall-Clock Time:** **4–6 hours** (using the parallel pipeline below)  
**Target Impact:** High-impact clinical pharmacogenomics & AI fairness paper (*Genome Medicine*, *Clinical Pharmacology & Therapeutics*, *npj Genomic Medicine*, or bioRxiv/OSF + Zenodo DOI)

---

## 1. What It Is (Six-Year-Old + Real Science)

Imagine a giant toy catalog with 300 robot toys across 8 toy lines. Three AI inspectors look at the catalog and miss ~20% of broken robots everywhere — so looking at the **catalog** (**unweighted allele-level analysis**), the AI looks totally fair!

Now walk onto nine real playgrounds around the world (**the 9 CPIC biogeographic populations**). On Playground A (Sub-Saharan Africa), **1 out of every 5 kids** happens to carry the *exact* broken robot the AI missed (`CYP2D6*17`, `CYP2D6*29`, `CYP2C9*8`, `CYP2B6*18`). On Playground B (Europe), the broken robots the AI missed are ultra-rare museum pieces almost nobody carries.

**The big question:** Even when an AI looks "fair" on an unweighted catalog of alleles, **do real patients in some parts of the world get misdiagnosed by AI far more often than patients in other parts of the world?**

---

## 2. Why Do It (And Why This Upgraded Version Is Bulletproof)

Experiment 003 tested **one gene** (`CYP2D6`), only **28 clean missense-only alleles**, **two predictors**, and **unweighted catalog rows** using a compressed 9-group `non_european_share` metric. Experiment 004 fixes **every single one** of those limitations and adds **five major upgrades**:

1. **8 Verified Missense-Driven CPIC Pharmacogenes (Not Just 1!):**
   - **Core Autosomal Panel (7 genes — pooled in primary analysis):**
     | Gene | UniProt | Protein Length | Source | Major Clinical Drugs |
     |---|---|---|---|---|
     | **`CYP2D6`** | `P10635` | 497 aa | PharmVar ZIP + CPIC API | Codeine, antidepressants, tamoxifen |
     | **`CYP2C9`** | `P11712` | 490 aa | PharmVar ZIP + CPIC API | Warfarin, phenytoin, NSAIDs |
     | **`CYP2B6`** | `P20813` | 491 aa | PharmVar ZIP + CPIC API | Efavirenz (HIV), methadone |
     | **`SLCO1B1`** | `Q9Y6L6` | 691 aa | PharmVar ZIP + CPIC API | Statins (simvastatin, atorvastatin) |
     | **`NUDT15`** | `Q9NV35` | 164 aa | PharmVar ZIP + CPIC API | Thiopurines (leukemia/autoimmune) |
     | **`DPYD`** | `Q12882` | 1,025 aa* | PharmVar rsID VCF + CPIC API | 5-FU / capecitabine chemotherapy |
     | **`TPMT`** | `P51580` | 245 aa | CPIC allele def + CPIC API | Thiopurines |
   - **Separate X-Linked Sensitivity Track (1 gene — never pooled with autosomal!):**
     | Gene | UniProt | Protein Length | Source | Major Clinical Drugs |
     |---|---|---|---|---|
     | **`G6PD`** | `P11413` | 515 aa | CPIC allele def + CPIC API | Rasburicase, primaquine (malaria) |
     - *Why separate?* `G6PD` sits on the **X chromosome** — XY males carry **1 copy** (**hemizygous**) while XX females carry **2 copies**, so the patient carrier math is different! Keeping it as its own clean track shows top-tier genetics discipline.
   - **Explicitly Excluded by Pre-Registered Rule (Non-Missense-Dominated Genes):** `CYP3A5` (`*3` splice defect), `CYP2C19` (`*2` splice / `*3` stop / `*17` promoter), `VKORC1` (`-1639G>A` promoter), and `UGT1A1` (`*28` TATA-box promoter) are excluded up front because their main clinical burden is *not* missense — preventing another Exp 003 non-missense contamination trap!
   - *Engineering guard for `DPYD` (`1,025 aa`):* `ESM-2` (`650M`) has a **1,022-residue** token limit (`1,024` with BOS/EOS). Our scoring notebook automatically uses a centered 1,022-aa window for any protein `> 1,022 aa` so `DPYD` never crashes or silently truncates!

2. **Three Distinct AI Inspector Families (100% Coverage Across All Alleles!):**
   - **Inspector 1 — AlphaMissense:** AlphaFold2 3D-structure-derived deep learning (100% amino-acid coverage via `fetch_alphamissense.py`).
   - **Inspector 2 — ESM-2 (`esm2_t33_650M_UR50D`):** Unsupervised **Protein Language Model (PLM)** trained on UniRef50 sequence evolution (100% coverage, scored on 1 Kaggle T4 GPU run).
   - **Inspector 3 — ESM-1v (`esm1v_t33_650M_UR90S_1`) or SaProt:** A distinct, variant-specialized / structure-aware PLM trained on UniRef90 (100% amino-acid coverage — including multi-nucleotide codon changes like `CYP2D6*29`'s `V136I`, running in the exact same Kaggle T4 notebook for +5 minutes).
   - *(Optional clinical comparator — **REVEL** via `MyVariant.info`/dbNSFP as an SNV-only sensitivity check: verified audit caught that the Hegelab AlphaMissense TSV leaves REVEL blank for `CYP2D6` [0/9,424] and 96.6% blank for `CYP2C9` [317/9,291], and REVEL by design only scores single-nucleotide changes — missing dual-SNV alleles like `*29 V136I`. Keeping REVEL as a secondary SNV-only check avoids silent dropouts!)*
   - *Why 3 full-coverage models matter:* If AlphaMissense, ESM-2, and ESM-1v/SaProt all miss the same populations' patients, the blind spot is systemic across *all* modern zero-shot variant predictors — not a single-model quirk!

3. **Dual-Level Analysis: Catalog vs. Playground (+ 100,000-Patient Simulation!):**
   - **Level A — Unweighted Allele-Level (Fixed & High-Power):** Strict `is_missense_only == True` across all 7 autosomal genes (with gene fixed effects), replacing `non_european_share` with **direct ancestry enrichment** ($\log_{10}((f_g + \epsilon)/(f_{\text{EUR}} + \epsilon))$) and **global $F_{ST}$**.
   - **Level B — Carrier-Frequency-Weighted Patient-Level (The Headline!):** For every one of the 9 CPIC biogeographic groups $g$, compute:
     1. **Carrier-Weighted Miss Rate (False Negative Rate on Impaired Carriers):**
        $$\text{FNR}_{\text{patient}}(g) = \frac{\sum_{a \in \text{impaired}} f_{a,g} \cdot \mathbb{I}(\text{AI calls } a \text{ benign})}{\sum_{a \in \text{impaired}} f_{a,g}}$$
        *(Six-year-old version: If you pick a kid on Playground $g$ who has a broken robot, what's the chance the AI says "looks fine to me"?)*
     2. **Hardy–Weinberg 100,000-Patient Diplotype Simulation:** Every human carries **two copies** (a **diplotype**, one from mom and one from dad). Using real CPIC allele frequencies ($p^2 + 2pq + q^2$), simulate **100,000 virtual patients per ancestry group** across all 7 autosomal genes (+ hemizygous males for `G6PD`) and measure: **What % of patients who truly need a CPIC dose change (Intermediate or Poor Metabolizers) would get the WRONG prescription if a clinic trusted AlphaMissense / ESM-2 / ESM-1v?**
     3. **Unannotated Carrier Burden:** What fraction of non-reference missense alleles carried by real patients in each population have `Unknown`/`Uncertain` clinical function?

4. **Connecting Directly Back to Experiment 003's Mechanism ("No Function" vs. "Decreased Function"):**
   - Split every predictor's error rate across all 8 genes into **No Function** (often *abundance-type* — protein falls apart) vs. **Decreased Function** (often *activity-type* — intact but sloppy). Does the "carpenter vs. mechanic" blind spot show up right inside clinical CPIC labels across 8 genes?

5. **Pre-Registered Fragility & Priority Hit-List (Leave-One-Gene-Out & Leave-One-Allele-Out):**
   - Directly preempts the #1 peer-reviewer attack (*"Isn't this whole disparity just `CYP2D6*17`?"*).
   - Recompute patient-level disparity dropping each gene one by one AND dropping the top 3 single highest-impact alleles.
   - **Win-win:** Either the disparity holds across multiple genes (systemic problem!), OR it concentrates in 3–5 specific high-frequency alleles — giving clinicians and AI labs an **exact ranked priority hit-list** of which alleles cause 80% of real-world patient errors!

---

## 3. Pre-Registered Gates & Win-Win Verdicts (Zero Moving Goalposts)

All confirmatory gates corrected via **Benjamini–Hochberg (`q = 0.05`, fixed denominator)** plus each gate's own `p < 0.01`, with **strictly `is_missense_only == True`** alleles:

| Gate | Level | Question | Metric / Test |
|---|---|---|---|
| **Gate 1** | Allele-level (Catalog) | Is the clinical annotation gap (`Unknown`/`Uncertain`) structured by direct non-European enrichment across the 7 autosomal genes? | Gene-fixed-effect logistic regression (adjusted for `log_total_freq`, `n_groups`) |
| **Gate 2** | Allele-level (Catalog) | Is unweighted predictor error structured by ancestry enrichment across all 3 predictors (`AlphaMissense`, `ESM-2`, `ESM-1v`/`SaProt`)? | Gene-fixed-effect logistic regression (requires ≥2 of 3 predictors agreeing in direction at `p < 0.01`) |
| **Gate 3 (Headline)** | **Patient-level (Playground)** | Does **carrier-frequency-weighted clinical miss rate** (`FNR_patient`) differ significantly between Sub-Saharan African / East Asian / Latino / South Asian vs. European carriers? | Pairwise permutation + bootstrap 95% CIs across genes/alleles (requires ≥2 of 3 predictors agreeing, plus leave-one-gene-out reported) |
| **Gate 4 (Mechanism Link)** | Severity split | Across all 8 genes, do predictors miss **Decreased Function** alleles significantly more often than **No Function** alleles (echoing Exp 003's activity-vs-abundance blind spot)? | Stratified Cochran–Mantel–Haenszel / Fisher test + threshold-free Mann–Whitney U & AUROC |
| **Gate 5 (Clinical Simulation)** | Diplotype / Patient | In 100,000 simulated patients per group, does the rate of **missed actionable phenotypes** (patients needing a drug/dose change wrongly called Normal) differ significantly across populations? | Hardy–Weinberg simulation per group + gene-level decomposition + separate `G6PD` X-linked check |

**Why every outcome is a publishable finding:**
- **Catalog null + Playground disparity (Simpson's Paradox!):** Blockbuster finding — proves standard unweighted ML benchmarks *hide* real clinical disparities affecting millions of patients.
- **Both Catalog and Playground disparities:** Multi-gene power uncovers systemic bias that single-gene `CYP2D6` couldn't see.
- **Both Null (even weighted by carrier frequency across 8 genes!):** Powerful, reassuring multi-gene evidence showing that for missense pharmacogene alleles, modern AI error is globally uniform — while Gate 4 + unannotated carrier burden still quantify *where* the real clinical bottlenecks sit.

---

## 4. How to Build a 1-Day Parallel Research Engine (Finish Today in 4–6 Hours!)

You asked how to build a pipeline that runs **parallel, impactful research in hours instead of weeks**. The secret is **never write gene-specific scripts again** — separate **declarative config** (YAML/JSON) from **parallel engine code** (`ThreadPoolExecutor` + batched GPU inference + mechanical reporting).

### Folder Architecture (`04/`)
```text
04/
├── config/
│   └── genes_004.yaml          ← ALL 8 genes in 1 file (UniProt, source, ploidy, length)
├── scripts/
│   ├── bm004_common.py         ← Frozen rules (AD-1..AD-12), strict missense parser, SHA256
│   ├── stage0_ingest.py        ← PARALLEL fetcher (8 threads: CPIC + PharmVar + AM/REVEL + UniProt)
│   ├── stage2_analyze.py       ← Runs Gates 1–5, HW 100k patient sim, leave-one-out, AUROC
│   ├── stage3_figures.py       ← Generates 4 publication-grade PNG figures automatically
│   ├── stage4_report.py        ← Mechanically writes REPORT_004.md + REPORT_004_PLAIN.md
│   └── make_report_pdf.py      ← Reuses your Exp 003 headless-Chrome PDF renderer!
├── notebooks/
│   └── stage1_esm2_batch.ipynb ← 1 Kaggle GPU notebook scoring ALL 8 proteins in ~5 minutes!
├── PRE-REGISTRATION.md         ← Auto-sized by Stage 0, COMMITTED & TAGGED BEFORE Stage 2!
├── data/                       ← Frozen checksummed inputs (cohort_004.json, TSVs, ESM-2 CSV)
└── results/                    ← All JSON/CSV outputs + 4 figures
```

### Hour-by-Hour Execution Schedule (Start to GitHub Push Today!)

| Time Block | Duration | Step | What Runs (and Why It's Fast) |
|---|---|---|---|
| **Hour 1** | 45 min | **Stage 0: Parallel Ingest & Sizing** | Write `genes_004.yaml` + `stage0_ingest.py`. Uses Python's `concurrent.futures.ThreadPoolExecutor(max_workers=8)` to fetch **all 8 genes simultaneously** from CPIC API, PharmVar ZIPs, UniProt FASTAs, and Hegelab AlphaMissense TSVs, verifying every WT residue against UniProt (`AD-12`) and outputting `cohort_004.json` + exact sizing table (**runtime: ~60 seconds!**). |
| **Hour 1.5** | 30 min | **Lock Pre-Registration & Push Tag** | Freeze exact cohort numbers from Stage 0 into `Experiment_004/PRE-REGISTRATION.md`. Commit to `github.com/egbeyon/bioMorphic`, tag `prereg-004`, and push **BEFORE** running any analysis! |
| **Hour 2** | 25 min | **Stage 1: Batched PLM Scoring on Kaggle** | Upload `cohort_004.json` + `stage1_plm_batch.ipynb` to Kaggle T4 GPU. Loops through all 8 proteins in one shot to score **ESM-2 + ESM-1v** (with automatic 1,022-aa centering for `DPYD`) → downloads one `plm_scores_004.csv` (**runtime: ~8–12 minutes!**). |
| **Hour 2.5** | 60 min | **Stage 2: Smoke Test → Real Analysis** | Run `stage2_analyze.py --smoke` (permuted outcomes — confirms zero false positives and bug-free execution). Delete smoke output, run `stage2_analyze.py` for real (**runtime: ~15 seconds** for all 5 gates + 100k Hardy–Weinberg simulations + leave-one-out + AUROC!). |
| **Hour 3.5** | 60 min | **Stage 3 & 4: Figures, Reports & PDFs** | Generate 4 crisp figures (Fig 1: Catalog vs. Playground FNR by ancestry; Fig 2: Per-gene heatmap across 3 predictors; Fig 3: No-function vs. Decreased-function miss rates; Fig 4: Leave-one-allele-out clinical priority hit-list). Run `stage4_report.py` + `make_report_pdf.py` (**runtime: ~15 seconds**). |
| **Hour 4.5** | 45 min | **Audit & Push to GitHub + Zenodo** | Run automated consistency checks (zero contradictions between technical & plain reports, verify PDFs visually), push `Experiment_004/` to GitHub, cut release `v1.0-exp004`, mint Zenodo DOI! |

### How This Engine Scales to Parallel Future Research
Once this pattern (`config.yaml` → `stage0_parallel_ingest` → `prereg commit` → `stage1_batch_gpu` → `stage2_analyze` → `stage3_figures` → `stage4_report` → `pdf`) is built once in `04/`:
- **Running a new gene set** = editing 10 lines of YAML (zero new ingestion code).
- **Adding a new predictor** (e.g., `ESM-1v`, `SaProt`, `Boltz-2`) = adding 1 column to `stage1` (Gates 1–5, figures, and PDFs update automatically!).
- **Starting Experiment 005** = swapping the cohort config from CPIC genes to MaveDB paired DMS datasets while reusing the exact same verification, reporting, and PDF engine!

---

# FUTURE ROADMAP (EXPERIMENTS 005 & 006 — VERIFIED & FACT-CHECKED)

Once Experiment 004 wraps up today, here are the two verified, heavy-compute follow-ups with every factual trap already removed:

## Experiment 005 — *The 4-Tier Mechanistic Showdown* (Options 2 + 3 Combined Cleanly)
- **Core question:** Across **4 generations of AI & physics**, *what actually breaks the abundance-detector ceiling* for activity-type enzyme mutations — especially **proximal (<10 Å)** vs. **distal allosteric (>15 Å)** mutations?
- **Verified Soluble Paired Abundance + Activity DMS Enzymes on MaveDB (Fact-Checked!):**
  1. **`CYP2C9`** (`urn:mavedb:00000095-a-1` & `-b-1`) — **heme** P450 pharmacogene (already on disk; 244 activity-type, 658 abundance-type, 43 AlphaMissense misses; `C435Y` heme knockout control).
  2. **`NUDT15`** (`urn:mavedb:00000055-a-1` stability + cytotoxicity/activity) — **soluble, non-heme** thiopurine pharmacogene!
  3. **`GCK`** (glucokinase) or **`PTEN`** — **soluble, non-heme** catalytic enzyme with gold-standard paired abundance + activity DMS!
  - *(Audit corrections applied: **`TPMT`** removed because MaveDB `00000013` has VAMP-seq abundance ONLY, no paired activity DMS; **`VKORC1`** `00000078` restricted to Tiers 1–3 only because it is a 4-pass integral ER membrane protein requiring lipid-bilayer MD.)*
- **Why pairing `CYP2C9` (heme) with `NUDT15` & `GCK` (non-heme) is genius:** Boltz-2 and Chai-1 lack electronic/spin-state models for heme iron and struggle with single-point $\Delta\Delta G$. Testing a heme enzyme *alongside* non-heme soluble enzymes cleanly separates *"fails because of metal/heme chemistry"* from *"fails on single-point catalytic mutations in general."*
- **Two-Phase Staged Execution:**
  - *Phase 1 (Fast Pilot — ~1–2 days):* **Tier 1** (`ESM-2`, `ESM-1v`) + **Tier 2** (`AlphaMissense`, `SaProt`, `ThermoMPNN`) + **Tier 3** (`Boltz-2` + `Chai-1` holo co-folding with cofactor + substrate) across all 3 enzymes.
  - *Phase 2 (Heavy GPU — ~1–2 weeks):* **Tier 4** (`BioEmu` ensembles + `OpenMM` explicit-solvent holo MD with properly parameterized heme/cofactors, 3 × 200 ns replicates per variant). **Mandatory Day-0 gate:** wild-type holo MD must hold `< 2.0 Å` catalytic-core RMSD and intact cofactor binding over 200 ns before any mutant is simulated.

## Experiment 006 — *Paper vs. Cardboard*: Substrate-Specific `allele × drug` Metabolism
- **Core question:** Using the winning holo AI / MD instrument validated in Experiment 005, predict **within-allele drug-by-drug rank shifts** (`allele × drug` interactions) across a curated quantitative *in vitro* $V_{\max}/K_m$ matrix for `CYP2D6` (`*1, *2, *10, *17, *29`) and `CYP2C9` (`*1, *2, *3, *5, *8, *11`) × 8–12 clinical drugs (normalized to `*1` within the same lab/assay).
- **Headline metric:** **Productive catalytic-pose occupancy** (% of holo MD trajectory where the drug's exact metabolic site sits within `≤ 4.5 Å` of the heme Fe=O oxygen) + **Boltz-2 affinity** + **OpenFE alchemical FEP** — directly attacking the substrate-dependence gap highlighted by Zhou, Park & Lauschke (2026).

---

## Mini-Glossary (Hard Science Words in Six-Year-Old English)

| Technical Term | What It Means (Plain English) |
|---|---|
| **Allele** | One specific version of a gene (`CYP2D6*17`, `CYP2C9*8`) a person inherits. |
| **Diplotype** | The **pair** of alleles a person inherits — one from mom and one from dad (like `*1/*17` or `*17/*29`). |
| **Hardy–Weinberg Equilibrium (HWE)** | The simple math rule ($p^2 + 2pq + q^2$) that turns single-allele frequencies into how many real people carry each pair of alleles. |
| **Carrier-frequency weighting** | Counting each allele by how many *real people* carry it on the playground, rather than giving an ultra-rare allele and a 20%-common allele equal weight. |
| **X-linked / Hemizygous** | A gene living on the X chromosome (like `G6PD`). Males (`XY`) only get **1 copy** (so 1 broken copy = broken enzyme); females (`XX`) get **2 copies**. |
| **Missense variant** | A single-letter swap in a gene's recipe that changes one amino acid building block into another (not a cut-short stop codon or broken splice switch). |
| **ESM-1v / SaProt** | Specialized protein language models that score every single amino-acid change (including multi-nucleotide swaps like `*29 V136I`, which SNV-only tools like REVEL cannot score). |
| **PLM (Protein Language Model)** | An AI like **ESM-2** trained on millions of protein recipes like ChatGPT is trained on text. |
| **Leave-one-out check** | Re-running the math after removing 1 gene (or 1 famous allele) to prove your result isn't secretly carried by a single special case. |
| **Abundance vs. Activity damage** | **Abundance** = the robot falls apart and disappears. **Activity** = the robot stays whole, looks fine, but fails to chop medicine. |
| **Apo vs. Holo structure** | **Apo** = empty protein without its tools. **Holo** = complete working robot holding its iron tool (**heme**) and medicine (**substrate**). |
| **DMS (Deep Mutational Scanning)** | A giant lab test measuring thousands of single-letter mutations in one protein all at once. |
| **Molecular Dynamics (MD)** | A slow-motion physics movie (`OpenMM`) moving every atom in water step-by-step to watch how a protein wiggles and grabs medicine. |
| **AUROC** | A 0.5-to-1.0 grade (`0.5` = coin flip, `1.0` = perfect) measuring how well an AI separates broken alleles from working ones without relying on a single cutoff. |
| **`ThreadPoolExecutor`** | A Python tool that opens 8 lanes at once so your computer fetches data for all 8 genes simultaneously instead of waiting in a single-file line. |
