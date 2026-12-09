# Pre-Registration — Experiment 004

**Title:** *Allele-level fairness can hide patient-level disparity: a carrier-frequency-weighted, multi-pharmacogene audit of the clinical annotation gap and of variant-effect predictor error across global populations*

**Author:** Ebenezer S. Kunehepon · **Project:** BioMorph
**Status:** DRAFT — **not yet committed.** This file must be committed and tagged `prereg-004` **before** `stage2_analyze.py` is run on real labels.
**Builds on:** Experiment 003 (`REPORT_003.md`, pre-registration `fb166ae7dd84`)
**Cohort measured by:** `scripts/stage0_ingest.py` → `data/cohort_004.json`, `data/cohort_004.md`

> **The contract.** Every cutoff, test, denominator and verdict in this file is fixed before any confirmatory statistic is computed. Experiment 003 paid the cost of this rule — four of its eight advance predictions were wrong and all four stayed in the report. Experiment 004 pays it again.

---

## 1. The question

Pharmacogene variant-effect prediction is benchmarked on **catalogs of alleles**, where every allele counts once. Patients are not distributed like catalogs. An allele carried by one person in five in one population and by nobody in another contributes one row either way.

So a predictor — or a clinical annotation database — can be *exactly* fair across a catalog and *badly* unfair across patients. This experiment asks whether that gap is real, and how large it is, across eight CPIC pharmacogenes and nine biogeographic groups.

Two questions, in order of priority:

1. **The annotation gap (primary).** Among alleles that real patients actually carry, does the fraction with **no assigned clinical function** differ by ancestry?
2. **Predictor error (secondary).** Among impaired alleles that real patients actually carry, does the rate at which modern variant-effect predictors call them benign differ by ancestry?

## 2. What this inherits from Experiment 003, and what it changes

Experiment 003 tested **one gene**, **28 clean missense-only alleles**, **two predictors**, and **unweighted catalog rows**. It found:

- Null on every ancestry axis (Gates 5, 6, 9; `p = 0.526`, `0.386`/`0.394`, `0.453`).
- A large *overall* annotation gap: 66 of 143 alleles (46.2%) with no assigned function.
- One solid mechanism finding (Gate 7W, `p = 0.00154`): AlphaMissense misses **activity-type** damage nearly twice as often as **abundance-type** damage.

Experiment 004 changes four things, each for a stated reason:

| Change | Reason |
|---|---|
| 7 autosomal genes + 1 X-linked, not 1 | Exp 003's null was underpowered and single-gene; a one-gene fairness result does not generalise |
| Carrier-frequency weighting | The catalog/patient distinction is the entire hypothesis |
| Programmatic ingest from the CPIC API | Exp 003 needed a hand-downloaded PharmVar ZIP, which an auditor cannot reproduce |
| Severity axis via CPIC + WHO labels | Tests Exp 003's abundance-vs-activity blind spot inside clinical labels, across 8 genes |

## 3. The cohort, measured before freezing

All counts below are **measured facts** from `stage0_ingest.py`, not targets. Set definitions:

- **SET A** — strict missense-only **and** has biogeographic frequency data.
- **SET B** — SET A **and** CPIC has assigned a function. The benchmark set.
- **SET C** — SET A but function unassigned. The annotation gap; Gate 1's and Gate 2's outcome.

### 3.1 Panel

741 alleles across 8 genes. Core autosomal track = 7 genes, 554 alleles. G6PD is a separate track and is **never pooled** with it (§6.2).

| Gene | All | Missense-only | SET A | SET B | impaired | SET C | unresolved rows |
|---|---|---|---|---|---|---|---|
| `CYP2D6` | 208 | 120 | 99 | 28 | 18 | 71 | 5 |
| `CYP2C9` | 94 | 87 | 69 | 32 | 31 | 37 | 0 |
| `CYP2B6` | 49 | 26 | 16 | 9 | 3 | 7 | 0 |
| `SLCO1B1` | 47 | 38 | 32 | 9 | 6 | 23 | 0 |
| `NUDT15` | 23 | 12 | 9 | 4 | 4 | 5 | 3 |
| `DPYD` | 84 | 73 | 73 | 73 | 21 | 0 | 0 |
| `TPMT` | 49 | 40 | 39 | 30 | 30 | 9 | 0 |
| **Core pooled** | **554** | **396** | **337** | **185** | **113** | **152** | **8** |
| `G6PD` *(separate track)* | 187 | 175 | 174 | 168 | 164 | 6 | 0 |

**SET B = 185** is 6.6× Experiment 003's missense-only benchmark (`n = 28`), and `CYP2D6` alone matches Experiment 003's exact clean missense-only size (`120` missense-only, `28` SET B).

### 3.2 Per biogeographic group — core autosomal, strict missense-only

| Group | Impaired alleles | Unannotated alleles | Median subjects genotyped | Confirmatory? |
|---|---|---|---|---|
| European | 56 | 54 | 1,686,362 | yes |
| East Asian | 48 | 17 | 28,118 | yes |
| Central/South Asian | 31 | 32 | 80,757 | yes |
| African American/Afro-Caribbean | 26 | 27 | 6,017 | yes |
| Latino | 26 | 13 | 349,333 | yes |
| Sub-Saharan African | 22 | 34 | 3,895 | yes |
| Near Eastern | 19 | 5 | 3,254 | yes |
| American | **12** | 3 | 5,036 | **no** |
| Oceanian | **4** | 2 | 999 | **no** |

**The sampling base differs by up to 518× across confirmatory groups** (European 1,686,362 vs Near Eastern 3,254; 433× vs Sub-Saharan African 3,895) and **1,688× across all 9 groups** (vs Oceanian 999). This is not a nuisance detail: it is why AD-9 requires every confidence interval and permutation null to carry the binomial sampling error of each frequency rather than treating frequencies as known constants.

### 3.3 Gate 4 strata, measured

Impaired alleles split by severity (`severe` = CPIC *No function* / WHO class I–II; `partial` = CPIC *Decreased function* / WHO class III):

| Gene | severe | partial | Usable stratum |
|---|---|---|---|
| `CYP2C9` | 10 | 21 | yes |
| `CYP2D6` | 8 | 10 | yes |
| `DPYD` | 16 | 5 | yes |
| `NUDT15` | 2 | 2 | yes |
| `TPMT` | 29 | 1 | yes |
| `CYP2B6` | 3 | 0 | **no — empty cell** |
| `SLCO1B1` | 6 | 0 | **no — empty cell** |
| **Core pooled** | **74** | **39** | 5 usable strata |
| `G6PD` *(separate)* | 127 | 37 | yes |

Experiment 003's Gate 4 had `n = 4` and 1 denominator degree of freedom. This one has 113 pooled in the core track and 164 in the G6PD track.

### 3.4 Data defects found at Stage 0, and the rules adopted

Each was found by inspecting the live API **before** this contract was written. Each rule is frozen here.

1. **Multi-allelic rows (8 unresolved non-reference rows).** CPIC ships two protein changes on one row for a position with two alternate bases, e.g. `proteinlocation = 'p.T107N; p.T107I'`. At CYP2D6 residue 169, `*8` carries **G169X (a stop)** and `*14` carries **G169R (missense)** — on the same row. Resolution is by matching the allele's `variantallele` to the i-th alternate base of `chromosomelocation`, then taking the i-th protein change (AD-1). Verified against `*17`→T107I, G6PD Canton→R459L, G6PD Cosenza→R459P. **8 rows that cannot be resolved deterministically exclude their allele from the strict set rather than being guessed** (`CYP2D6 *30, *40, *58, *145, *147`; `NUDT15 *3, *6, *9`). In particular, `NUDT15*3` (`p.R139C`, 6.7% East Asian) carries `GAGTCG(3) or GAGTCG(4)` in CPIC following PharmVar's consolidation of `*2` (in-frame insertion `p.V18_V19insGV`) into `*3`, so it is conservatively excluded from strict missense-only and disclosed in §10.
2. **Synonymous polymorphisms, optional `p.` prefix, and codon-136 MNV.** Synonymous coding variants (`wt == mut`, e.g. `G6PD p.Y437Y` on Mediterranean Haplotype and `p.L128L` on Crispim, plus `CYP2D6 1662G>C` = `rs1058164` / `p.Val136Val`, which CPIC leaves with `proteinlocation = None` across 95 alleles including `*2, *10, *14, *17, *29, *35`) are classified as `synonymous` rather than `other` so they do not falsely disqualify clean missense alleles. Alleles with *only* synonymous variants still have `n_missense = 0` and never enter SET A. On 9 `CYP2D6` alleles carrying both `1660G>A` (`p.V136M`) and `1662G>C` in codon 136 (including `*29`), the dinucleotide MNV (`GTG→ATC`) is resolved to **`p.V136I`**, matching PharmVar v6.2.30 (verified in Exp 003). `G6PD Loma Linda` (`p.N363K;N363K`) omits the second `p.` prefix and is parsed cleanly.
3. **Start-loss variants (`pos == 1`, `Met1`).** Six initiation-codon mutations (`CYP2C9 M1V`, `SLCO1B1 M1L`, `NUDT15 M1I/M1T`, `TPMT M1T/M1V`) are translation start-loss variants, not missense substitutions (AlphaMissense begins at residue 2). Classified as `start_loss` and excluded from strict missense-only (AD-2), yielding **100.0% AlphaMissense coverage** (`542/542` exported substitutions).
4. **Three-letter notation & mixed classes.** G6PD ships `p.Arg439Pro` in an otherwise one-letter field (parsed, AD-1). CYP2B6 ships `p.Q172H, splice defect` (classified as `splice`, excluded from strict missense-only, AD-2).
5. **G6PD uses WHO classes, not CPIC function terms**, and its `activityvalue` is null for all 187 alleles. Scored against the CPIC vocabulary it yields **zero** analysable alleles. Mapped per AD-6 (`168` SET B, `164` impaired).
6. **Frequency sums.** 32 gene×group cells sum slightly above 1 (worst: `SLCO1B1` Sub-Saharan African `1.1879`, African American `1.1931`) and 24 sum below (worst: `DPYD` East Asian `0.4949`, which ships no reference-allele row). Rule in AD-8.
7. **DPYD has zero annotation gap** (`73/73` assigned) and is 39.5% of SET B. It is therefore perfectly separated in any model of `function_assigned` and is **excluded from Gate 2** (AD-12).
8. **TPMT (`30/30`) and NUDT15 (`4/4`) are 100% impaired** in SET B. Specificity is unestimable in those genes, so the predictor outcome is the **false-negative rate**, not overall error (AD-10).
9. **CPIC holds no Sub-Saharan African frequency data for G6PD at all**, despite G6PD deficiency being most prevalent there. G6PD frequencies exist for only 5 of 9 groups. Reported as a finding; it bounds the G6PD track (AD-15).

---

## 4. Disclosure: what has already been seen

This section exists because Experiment 003's did, and because the alternative is fraud.

### 4.1 Already seen, and therefore BARRED from being a prediction

Stage 0 is descriptive and was run before this contract existed. The following were computed and inspected, and **may not be presented as confirmed predictions**:

- Every count in §3.
- **The carrier-weighted annotation gap, per group.** Unannotated carrier mass: Sub-Saharan African `0.2356` (25.0% of actionable mass), African American `0.1284` (19.1%), Central/South Asian `0.1110` (21.1%), East Asian `0.0544` (7.3%), European `0.0429` (8.7%), Latino `0.0300` (9.1%), Near Eastern `0.0189` (3.3%). **Sub-Saharan African / European ratio = 5.49×.**
- **Its leave-one-gene-out behaviour.** The SSA/European mass ratio stays within `4.33×–8.41×` dropping any one gene; dropping the three largest contributing alleles leaves `2.73×`.
- **The top contributors** to Sub-Saharan African unannotated mass: `CYP2B6*11` (M46V, 30.1%), `SLCO1B1*27` (F400L+N130D, 15.6%), `TPMT*24` (Q179H, 8.1%).

**Consequence, stated plainly.** The existence and direction of the carrier-weighted annotation gap disparity is a **Stage 0 descriptive observation**, not a confirmed hypothesis. It is a descriptive statistic over a complete catalog, so it is not a *p*-value waiting to happen — but it was seen, and the report must label it as seen. Gate 1 therefore does **not** test whether the disparity exists. It tests the three things that remain genuinely unknown:

- **(a)** whether it survives formal inference once the **binomial sampling error** in each frequency is carried through — and the groups driving it are sampled 280–518× more thinly than Europeans, so this is a real possibility of collapse;
- **(b)** whether it survives a **joint within-gene permutation null** that holds each gene's assigned and impaired counts fixed;
- **(c)** whether the **unweighted catalog** analysis is null while the weighted one is not (the Simpson's-paradox claim), which requires Gate 2, whose result is unknown.

### 4.2 Not seen, and therefore eligible

- **No predictor score has been joined to any real clinical label.** AlphaMissense has been fetched (`78,090` scores) and verified for coverage (`542/542`), but not joined to real labels; ESM-2 and ESM-1v have not been run. **Gates 3, 4, G3, and G4 are fully blind.**
- No regression, permutation, bootstrap, or Hardy–Weinberg simulation has been run on **real labels**. `stage2_analyze.py` has been written and verified only with `--smoke` (jointly permuted outcome labels, where every gate failed to fire). No real *p*-value or confidence interval exists anywhere in this experiment.

---

## 5. Analysis decisions, fixed now

**AD-1 — Protein change resolution.** As §3.4(1–2). Implemented in `bm004_common.resolve_change` and `stage0_ingest.py`. Unresolvable → class `unresolved` → allele excluded from the strict missense-only set.

**AD-2 — Strict missense-only.** An allele is missense-only iff it carries ≥1 missense change and **zero** changes of class `nonsense`, `frameshift`, `indel`, `splice`, `start_loss`, `other`, or `unresolved`, and is not flagged `structuralvariation`. Coding `synonymous` variants do not disqualify a missense allele (an allele with only synonymous variants has 0 missense changes and is excluded). All confirmatory tests use strict missense-only alleles only.

**AD-3 — Biogeographic groups.** The nine CPIC groups in `config/genes_004.json`. CPIC's catch-all buckets are excluded.

**AD-4 — Group eligibility for confirmatory tests.** A group enters confirmatory testing iff it has ≥ **15** impaired strict-missense alleles present in the core autosomal track. Measured: 7 of 9 qualify; **American (12) and Oceanian (4) are excluded** and reported descriptively only. Reference group for all pairwise contrasts: **European**.

**AD-5 — Frequency source.** CPIC `population_frequency_view.freq_weighted_avg` (subject-count weighted), falling back to `freq_avg` when null. Experiment 003 used `max()` over raw per-study rows, which biases every frequency toward the most extreme single study; that is a defect being corrected, not a preference.

**AD-6 — Ground truth, both vocabularies.**
- *impaired, severe* ← CPIC `No function`; G6PD WHO `I/Deficient with CNSHA`, `II/Deficient`
- *impaired, partial* ← CPIC `Decreased function`; G6PD WHO `III/Deficient`
- *unimpaired* ← CPIC `Normal function`, `Increased function`; G6PD WHO `IV/Normal`
- *unassigned* ← `Uncertain function`, `Unknown function`, null. **This is an outcome, never a dropped row.**

**AD-7 — Evidence strength.** CPIC `strength`, lower-cased, with CPIC's own misspelling `Definitve` repaired, mapped to 0–5.

**AD-8 — Frequency normalisation (asymmetric, and deliberately so).** Per gene×group cell with raw sum `s`:
- `s > 1` → divide all frequencies by `s`.
- `s < 1` → insert an implicit reference allele of mass `1 − s`, leaving every real allele's frequency **unchanged**.

Both directions are conservative with respect to the headline. Renormalising DPYD *upward* instead (dividing by 0.4949 in East Asian) would inflate the largest gene's carrier mass by up to 2×. Raw sums are recorded per cell in `cohort_004.json`.

**AD-9 — Uncertainty in frequencies.** Every confidence interval **and permutation null** carries the binomial sampling error of each allele frequency, drawing `Binomial(ploidy × subjectcount, f) / (ploidy × subjectcount)` (`ploidy = 2` for core autosomal, `ploidy = 1` conservative lower bound for X-linked G6PD; cells with `subjectcount = 0` are left unperturbed rather than fabricating `n = 1`). Fixed-frequency permutation p-values are logged alongside the primary AD-9 p-values for transparency. Frequencies are **not** treated as known constants.

**AD-10 — Predictor outcome is the false-negative rate.** Because several genes are 100% impaired in SET B (§3.4(8)), specificity is unestimable per gene. The predictor outcome in Gates 3 and 4 is: *among impaired alleles, the predictor calls the allele benign.*

**AD-11 — Predictor cutoffs, fixed and untuned.** AlphaMissense pathogenic ≥ **0.5**. ESM-2 and ESM-1v: the sign-flipped log-likelihood ratio, thresholded at each model's **median over the union of all scored alleles in this cohort**, fixed once and applied to every group, gene, and track identically. No per-gene or per-group tuning, ever. Gate 4 additionally reports a **threshold-free** Mann–Whitney U and AUROC.

**AD-12 — Gene fixed effects, and exclusions for separation.** Every allele-level regression carries gene fixed effects and the covariates `log10(total_freq)` and `n_groups_with_data`, standardised strictly within the core modelling frame (no G6PD leakage). **DPYD is excluded from Gate 2** (zero annotation-gap variance → perfect separation). Any other gene found to be perfectly separated at analysis time is excluded by this same rule, and the exclusion is reported.

**AD-13 — Allele-level predictor score.** The **maximum** over the allele's constituent missense substitutions, matching Experiment 003 AD-5.

**AD-14 — Multiple comparisons.** Benjamini–Hochberg at `q = 0.05` with a **fixed confirmatory denominator**, applied **separately within each track**:
- Core autosomal track: **4** confirmatory gates (Gates 1–4).
- G6PD track: **2** confirmatory gates (Gates G3–G4).
- Gate 5 and Gate G5 are **descriptive clinical-translation summaries** (with AD-9 uncertainty intervals) outside the confirmatory BH family so Monte Carlo sample size cannot fabricate p-values or dilute the confirmatory family.

Each confirmatory gate must additionally meet its own `p < 0.01`. Inside Gate 3 / G3, the pairwise contrasts vs European (6 in core, 4 in G6PD) are BH-corrected within each predictor (`q_within_gate`); the gate-level p-value passed to track BH is the minimum across `(group, direction)` pairs of the **2nd-smallest `q_within_gate`** among predictors agreeing on that same group and direction. Inside Gate 4 / G4, the gate-level p-value passed to track BH is the **2nd-smallest directional CMH p-value** among predictors showing `pooled OR > 1` (partial missed more often than severe).

**AD-15 — G6PD track bounds.** G6PD has frequency data for only 5 of 9 groups and **none for Sub-Saharan African**. Its gates run on the groups that have data; it makes no claim about groups that do not. It is never pooled with the autosomal panel.

**AD-16 — Phenotype rule for the Hardy–Weinberg simulation (descriptive).** A diploid diplotype's phenotype is assigned by impaired-allele count: 0 → Normal, 1 → Intermediate, 2 → Poor (actionable = ≥1 impaired; homozygous Poor = 2 impaired also reported). Hemizygous XY G6PD: 1 impaired allele → Deficient; diploid XX G6PD is simulated separately alongside XY. Unscored alleles are excluded from the actionable/predicted counts rather than silently treated as benign. This is a simplification of CPIC activity scores, adopted because `activityvalue` is null for G6PD and incomplete elsewhere; an activity-score-based variant is a pre-specified sensitivity analysis, not the primary.

**AD-17 — Smoke test.** Every gate runs once with outcome labels jointly permuted (`--smoke`) before any real run. Smoke output is deleted before tagging `prereg-004` and before the real run. A gate that fires on permuted labels is a bug, and the run stops.

**AD-18 — Wild-type residue verification.** Every substitution's wild-type residue must match the canonical UniProt sequence at that position. A gene with < **95%** agreement, or any out-of-range position, is **disqualified from the predictor gates** (1 and 2 do not depend on residue numbering and are unaffected). A substitution whose wild-type residue disagrees is **never scored**, because a score at the wrong residue is worse than no score.

*Measured before freezing:* all 8 genes pass. Seven are at 100%; G6PD is at 99.4% — its `P66I` is a CPIC data error (UniProt P11413 has F at 66) and that one substitution is dropped. Every UniProt length matches `config/genes_004.json` exactly. `DPYD` (1,025 aa) exceeds ESM's 1,022-token budget and is scored in a centred window whose bounds are recorded with every score.

**AD-19 — Allele-level ancestry enrichment (Gate 2's predictor).** For an allele with frequency `f_g` in group `g`:

- **Primary:** `enrich = log10((mean of f_g over the 6 eligible non-European groups + ε) / (f_European + ε))`, `ε = 1e-6`, standardised within the core Gate 2 modelling frame.
- **Sensitivity:** the same with `max` in place of `mean`, reported alongside.

The mean is primary because it is the more stable of the two under the thin sampling documented in §3.2; both are reported so the choice cannot be made after the fact.

**AD-20 — Gate 3, Gate 4, Gate G3 and Gate G4 require two predictor families.** All four fire only when **≥ 2** predictor families agree in direction at `< 0.01` (AD-14). AlphaMissense alone therefore **cannot** fire any predictor gate, by design: a single model's blind spot is a model quirk, not a systemic finding. If the ESM-2 / ESM-1v run does not happen, Gates 3, 4, G3 and G4 are recorded as **NOT RUN for want of a second predictor** — not as null results. The distinction is the whole point of Experiment 003's Gate 8 refusal.

---

## 6. The two tracks

### 6.1 Core autosomal track — 7 genes, SET A = 337, SET B = 185

Pooled with gene fixed effects. Primary analysis level is the **patient** (carrier-weighted); the **catalog** (unweighted) level is computed for the explicit purpose of contrast.

### 6.2 G6PD track — X-linked, SET B = 168, 164 impaired

Separate because the carrier arithmetic genuinely differs: XY individuals are **hemizygous** (one impaired copy ⇒ deficient), XX individuals diploid. Pooling 164 impaired G6PD alleles into a 113-allele autosomal panel would also let one gene dominate every pooled estimate. Reported in parallel, never merged.

---

## 7. Gates

### Core autosomal track — 4 confirmatory gates (`BH m = 4`) + 1 descriptive translation

| Gate | Level | Question | Test | Fires if |
|---|---|---|---|---|
| **Gate 1** *(primary)* | Patient | Does the **carrier-weighted unannotated share** of actionable allele mass differ across the 7 eligible groups? | Omnibus max–min permutation test (`10,000` draws): `(function_assigned, impaired)` jointly permuted **within gene**, carrying AD-9 binomial sampling error. Bootstrap 95% CI (`2,000` draws) per group. | `p < 0.01` and BH `q < 0.05` |
| **Gate 2** | Catalog | Is the **unweighted** allele-level annotation gap structured by ancestry enrichment? | Logistic regression of `function_assigned` on AD-19 enrichment (eligible non-European groups), gene fixed effects + AD-12 covariates. DPYD excluded. | `p < 0.01` and BH `q < 0.05` |
| **Gate 3** | Patient | Does the **carrier-weighted false-negative rate** on impaired alleles differ between eligible non-European groups and European? | Pairwise within-gene permutation (`10,000` draws) + bootstrap 95% CIs (`2,000` draws), both carrying AD-9 binomial error, with within-gate BH (`q_within_gate`) over 6 contrasts per predictor. | **≥ 2 of 3** predictors agree on the **same group and direction** at `q_within_gate < 0.01`, and track BH `q < 0.05` |
| **Gate 4** | Severity | Do predictors miss **partial** (decreased-function) alleles more often than **severe** (no-function) alleles? | Cochran–Mantel–Haenszel stratified over the **5 usable gene strata** (§3.3), plus threshold-free Mann–Whitney U and AUROC. | **≥ 2 of 3** predictors have `pooled OR > 1` at `p < 0.01`, and track BH `q < 0.05` |
| **Gate 5** *(descriptive)* | Diplotype | In simulated diploid patients per group, how does the rate of **missed actionable phenotype** vary across groups? | Hardy–Weinberg simulation (`100,000` patients/group, AD-16) + `2,000`-draw AD-9 analytical 95% CIs; per-gene decomposition. | Descriptive only (no p-value; outside BH) |

### G6PD track — 2 confirmatory gates (`BH m = 2`) + 1 descriptive translation

| Gate | Question | Test |
|---|---|---|
| **Gate G3** | Carrier-weighted FNR across the 5 groups with data | As Gate 3, ≥2 of 3 predictors agreeing on same group and direction |
| **Gate G4** | Severe (WHO I–II, `n = 127`) vs partial (WHO III, `n = 37`) miss rate | As Gate 4 (single stratum CMH + Fisher exact + Mann–Whitney U/AUROC), ≥2 of 3 predictors with `OR > 1` |
| **Gate G5** *(descriptive)* | Missed deficiency rate, **hemizygous XY males** (`k = 1`) and **diploid XX females** (`k = 2`) | HW simulation (`100,000` each) + AD-9 analytical 95% CIs (outside BH) |

### Fragility audits (mandatory, reported whatever the result)

Implemented and reported for **Gates 1, 3, and 5**. Not gates themselves; they qualify every result.

- **Leave-one-gene-out** — recompute dropping each gene in turn (Gates 1, 3, and 5).
- **Leave-one-allele-out** — recompute dropping the top 5 contributing alleles sequentially (Gates 1 and 3).
- **Priority hit-list** — the ranked alleles accounting for 80% of each non-European group's carrier-weighted burden (unannotated mass in Gate 1; missed impaired mass per predictor in Gate 3).

---

## 8. The possible endings, written before we look

| Ending | What it means |
|---|---|
| **A — Catalog null, playground disparity** (Gate 2 null, Gate 1 fires) | The headline claim: standard unweighted benchmarks **hide** a real clinical disparity. A Simpson's paradox in pharmacogenomic fairness auditing. |
| **B — Both fire** | The disparity is visible even unweighted; multi-gene power found what single-gene CYP2D6 could not. Weaker than A as a methodological claim, stronger as an evidence claim. |
| **C — Gate 1 collapses under sampling error** | The apparent 5.49× unannotated carrier mass ratio is an artefact of estimating African frequencies from ~3,900–6,000 subjects against Europe's ~1.7M. **This would itself be the finding**, and a serious one: carrier-weighted fairness auditing is not yet possible for the populations that most need it, because the frequency data underneath it is too thin. |
| **D — Annotation disparity without predictor disparity** | Predictors are even-handed; the bottleneck is the clinical evidence base, not the AI. This extends Exp 003's "unfinished, not unfair" conclusion from 1 gene to 8. |
| **E — Gate 4 fires** | Exp 003's abundance-vs-activity blind spot reproduces inside clinical labels across 8 genes, at `n = 113` and `n = 164` instead of `n = 4`. |
| **F — All null** | With 185 + 168 alleles and carrier weighting, reassuring multi-gene evidence that missense predictor error is globally uniform. Gate 1's descriptive table still stands as a map of where the evidence gaps are. |

Every ending is publishable. None requires the disparity to exist.

---

## 9. What we expect (Part A — checkable, and expected to be partly wrong)

Written before any inference. Experiment 003 got four of eight wrong; that is the point.

1. **Gate 1 fires.** The descriptive gap is large (5.49× mass ratio; 25.0% vs 8.7% share) and leave-one-gene-out robust (4.33×–8.41×). *Confidence: moderate* — AD-9's sampling error is the live threat.
2. **Gate 2 is null or weakly positive.** Exp 003 found null unweighted on one gene; 7 genes add power, so a weak signal is plausible. *Confidence: low.*
3. **Ending A obtains** (Gate 1 fires, Gate 2 null). *Confidence: low-moderate.* This is the most interesting outcome and therefore the one to distrust.
4. **Gate 3 is null.** Exp 003 found predictor error unstructured by ancestry, twice. *Confidence: moderate.*
5. **Gate 4 fires** in the core track. Exp 003's Gate 7W fired at `p = 0.00154` in CYP2C9 DMS; CYP2C9 contributes 21 of 39 partial alleles here (54%) alongside 10 from CYP2D6, so this partly re-tests CYP2C9 with clinical labels and partly extends it. *Confidence: moderate, and partly circular — stated as such.*
6. **Gate G4 fires** in the G6PD track at `n = 164`. *Confidence: moderate.* This is the cleanest independent test of the blind spot, because G6PD is not a P450 and shares no evidence base with CYP2C9.
7. **Gate 5 (descriptive)** shows modest cross-group spread in missed actionable phenotypes, driven primarily by whichever genes dominate carrier mass (`CYP2D6`, `CYP2C9`, `SLCO1B1`), with wide AD-9 intervals in thinly sampled groups. *Confidence: low* — inherits AD-16's simplification.
8. **`CYP2B6*11` is the single largest contributor** to the Sub-Saharan African unannotated burden in the final hit-list. *Already seen at Stage 0 — not a prediction, recorded for traceability.*

---

## 10. What would make this experiment wrong

- **Carrier mass is not carrier count.** Summed allele frequency is not the fraction of people carrying an impaired allele; the diplotype simulation (Gate 5) is what speaks to people. Gate 1's quantity is allele mass, and will be named that way throughout.
- **CPIC frequency data is not a random sample of humanity.** It is an aggregate of convenience-sampled studies, unevenly deep (up to 518× across confirmatory groups, 1,688× across all 9). Every Gate 1 and Gate 3 claim is a claim about *CPIC's record*, which is the record clinics actually consult — and is bounded by AD-9, not cured by it.
- **"Unassigned" conflates two different things**: nobody looked, and somebody looked and could not tell. CPIC's `Uncertain` vs `Unknown` distinction is recorded, and the gap is decomposed by it.
- **Gate 4 partly re-tests CYP2C9**, where Exp 003 already found the effect. The G6PD track (Gate G4) is the independent test; if Gate 4 fires and Gate G4 does not, the finding is P450-specific and must be reported that way.
- **AlphaMissense is trained on human population data.** Alleles common in well-sampled populations may be easier for it in a way that is not about protein biology. This cannot be separated with these data and is a stated limitation, not a controlled covariate.
- **One allele could carry everything.** `CYP2B6*11` is 30.1% of the Sub-Saharan African unannotated mass. The leave-one-allele-out audit is mandatory and is reported whether or not it is flattering.
- **Strict missense-only exclusions omit important non-missense clinical burden.** Structural variants, gene conversions, hybrids, copy-number variants, splice defects (`CYP2D6*4`, `*5`, `*41`, `CYP2B6*6`, `DPYD*2A`), and `Met1` start-loss mutations are outside the scope of missense predictors and are excluded by design (AD-2). Additionally, **`NUDT15*3` (`p.R139C`, 6.7% East Asian)** is excluded as `unresolved` because CPIC annotates it with an ambiguous repeat state (`GAGTCG(3) or GAGTCG(4)`) after PharmVar merged `*2` into `*3`; nothing in the `NUDT15` stratum speaks to `*3`.

---

## Amendments

*(Dated entries only. No silent edits after the `prereg-004` tag.)*

| Date (UTC) | Change | Reason |
|---|---|---|
| — | — | — |
