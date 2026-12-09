# Experiment 004 — Stage 0 cohort sizing

**Generated:** 2026-12-09T20:39:36Z  
**Source:** CPIC API (live), no PharmVar archive required  
**Script:** `scripts/stage0_ingest.py`  
**Machine-readable:** `data/cohort_004.json`

> `SET A` = strict missense-only **and** has biogeographic frequency.  
> `SET B` = `SET A` **and** CPIC has assigned a function (the benchmark set).  
> `SET C` = `SET A` but function unassigned (the annotation gap, Gate 1's outcome).

## Pooled core autosomal panel (7 genes; G6PD excluded by design)

| Set | n |
|---|---|
| All alleles | 554 |
| Strict missense-only | 396 |
| **SET A** | 337 |
| **SET B** (benchmark) | 185 |
| SET B, impaired | 113 |
| **SET C** (annotation gap) | 152 |

## Per gene

| Gene | Track | Alleles | Missense-only | SET A | SET B | impaired | SET C | unresolved rows |
|---|---|---|---|---|---|---|---|---|
| `CYP2D6` | core | 208 | 120 | 99 | 28 | 18 | 71 | 5 |
| `CYP2C9` | core | 94 | 87 | 69 | 32 | 31 | 37 | 0 |
| `CYP2B6` | core | 49 | 26 | 16 | 9 | 3 | 7 | 0 |
| `SLCO1B1` | core | 47 | 38 | 32 | 9 | 6 | 23 | 0 |
| `NUDT15` | core | 23 | 12 | 9 | 4 | 4 | 5 | 3 |
| `DPYD` | core | 84 | 73 | 73 | 73 | 21 | 0 | 0 |
| `TPMT` | core | 49 | 40 | 39 | 30 | 30 | 9 | 0 |
| `G6PD` | sensitivity_x_linked | 187 | 175 | 174 | 168 | 164 | 6 | 0 |

## Per biogeographic group (core autosomal, strict missense-only)

Power is **not** the allele count. It is how many impaired strict-missense alleles are actually present in each group. Groups with fewer than **15** are reported descriptively and excluded from every confirmatory comparison, by a rule fixed before any gate ran.

| Group | Impaired alleles | Impaired mass | Unannotated alleles | Unannotated mass | Unannotated share | Median subjects | Confirmatory |
|---|---|---|---|---|---|---|---|
| European | 56 | 0.452254 | 54 | **0.042935** | 8.7% | 1686362 | yes |
| Sub-Saharan African | 22 | 0.708453 | 34 | **0.235558** | 25.0% | 3895 | yes |
| African American/Afro-Caribbean | 26 | 0.543915 | 27 | **0.128412** | 19.1% | 6017 | yes |
| East Asian | 48 | 0.689144 | 17 | **0.054419** | 7.3% | 28118 | yes |
| Central/South Asian | 31 | 0.415791 | 32 | **0.111028** | 21.1% | 80757 | yes |
| American | 12 | 0.365386 | 3 | **0.011351** | 3.0% | 5036 | no |
| Latino | 26 | 0.299994 | 13 | **0.030014** | 9.1% | 349333 | yes |
| Near Eastern | 19 | 0.561843 | 5 | **0.0189** | 3.3% | 3254 | yes |
| Oceanian | 4 | 0.103061 | 2 | **0.044667** | 30.2% | 999 | no |

> **Median subjects** is how many people were genotyped to produce that group's frequency estimates. It varies by more than two orders of magnitude across groups, so Gate 3's intervals must carry the binomial sampling error in each frequency, not treat the frequencies as known constants.

## CPIC function status (core autosomal)

| Status | All alleles | Strict missense-only |
|---|---|---|
| Decreased function | 71 | 39 |
| Increased function | 11 | 3 |
| No function | 150 | 75 |
| None | 54 | 45 |
| Normal function | 84 | 69 |
| Uncertain function | 142 | 126 |
| Unknown function | 42 | 39 |

## Parser audit

Multi-allelic rows that could not be disambiguated: **8**. Every allele touching one is excluded from the strict missense-only set rather than guessed; see `data/parser_audit_004.json`.
