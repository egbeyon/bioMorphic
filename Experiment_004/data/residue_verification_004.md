# Experiment 004 — wild-type residue verification (AD-18)

**Generated:** 2026-12-09T20:39:37Z  
**Source:** UniProt REST, canonical sequence  
**Script:** `scripts/stage0b_verify_residues.py`

Every predictor join is keyed on (wild-type residue, position, mutant residue). CPIC supplies the positions; the predictors are indexed on the UniProt canonical sequence. A gene whose numbering disagrees would still return confident numbers — for the wrong substitutions. A gene below **95%** agreement is disqualified from the predictor gates.

| Gene | UniProt | Length | Config | Substitutions | WT agreement | Mismatches | Out of range | AD-18 |
|---|---|---|---|---|---|---|---|---|
| `CYP2D6` | `P10635` | 497 | 497 | 107 | 100.0% | 0 | 0 | PASS |
| `CYP2C9` | `P11712` | 490 | 490 | 85 | 100.0% | 0 | 0 | PASS |
| `CYP2B6` | `P20813` | 491 | 491 | 30 | 100.0% | 0 | 0 | PASS |
| `SLCO1B1` | `Q9Y6L6` | 691 | 691 | 29 | 100.0% | 0 | 0 | PASS |
| `NUDT15` | `Q9NV35` | 164 | 164 | 12 | 100.0% | 0 | 0 | PASS |
| `DPYD` | `Q12882` | 1025 | 1025 | 73 | 100.0% | 0 | 0 | PASS |
| `TPMT` | `P51580` | 245 | 245 | 39 | 100.0% | 0 | 0 | PASS |
| `G6PD` | `P11413` | 515 | 515 | 168 | 99.4% | 1 | 0 | PASS |

**Exceeds the 1,022-residue ESM token limit:** `DPYD`. The scoring notebook uses a centred 1,022-residue window for these, and records the window offset with every score.

**All genes pass AD-18.** Predictor joins are safe for the whole panel.
