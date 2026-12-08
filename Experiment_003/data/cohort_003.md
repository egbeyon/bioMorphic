# Analysis cohort — Experiment 003 (revised)

**Generated:** 2026-12-06  
**PharmVar release:** 6.2.29  
**CPIC:** `https://api.cpicpgx.org/v1` (live API)  
**Script:** `scripts/step0_7_build_cohort.py`  
**Machine-readable:** `data/cohort_003.json`

## Cohort sizes

| Set | Definition | n |
|---|---|---|
| PharmVar core alleles | distinct core alleles in 6.2.29 | 172 |
| CPIC alleles | CYP2D6 alleles known to CPIC | 208 |
| Missense-only | defined by missense substitutions alone | 120 |
| Single-missense | exactly one missense, nothing else | 46 |
| Function assigned | CPIC normal/decreased/no/increased | 97 |
| **SET A** | **has ancestry-stratified frequency** | **143** |
| **SET B** | **ancestry frequency AND assigned function** | **77** |
| SET B (missense-only) | SET B restricted to missense-only | 28 |
| **SET C** | **ancestry frequency, function NOT assigned** | **66** |

## CPIC function status

| Status | All alleles | With ancestry frequency |
|---|---|---|
| Decreased function | 25 | 18 |
| Increased function | 8 | 6 |
| No function | 48 | 40 |
| None | 25 | 4 |
| Normal function | 16 | 13 |
| Uncertain function | 53 | 33 |
| Unknown function | 33 | 29 |

## Alleles with frequency data, per biogeographic group

| Group | Alleles | Of those, function NOT assigned | % unassigned |
|---|---|---|---|
| European | 86 | 33 | 38.4% |
| Sub-Saharan African | 63 | 25 | 39.7% |
| African American/Afro-Caribbean | 60 | 18 | 30.0% |
| East Asian | 56 | 11 | 19.6% |
| Central/South Asian | 50 | 19 | 38.0% |
| Other | 46 | 25 | 54.3% |
| American | 34 | 4 | 11.8% |
| Latino | 31 | 1 | 3.2% |
| Near Eastern | 26 | 5 | 19.2% |
| Oceanian | 15 | 2 | 13.3% |
