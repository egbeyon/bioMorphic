# Gate 10 summary — Experiment 003

BH q = 0.05 across 6 pre-specified tests, denominator fixed.

| Test | p | q | p<0.01 | BH | Confirmatory |
|---|---|---|---|---|---|
| Gate 4  Arm 1 nested F-test | 0.2011 | 0.5257 | no | no | no |
| Gate 5  annotation ~ ancestry | 0.5257 | 0.5257 | no | no | no |
| Gate 6  AlphaMissense error | 0.3857 | 0.5257 | no | no | no |
| Gate 6  ESM-2 error | 0.3938 | 0.5257 | no | no | no |
| Gate 7W mechanism (within CYP2C9) | 0.00154 | 0.009237 | yes | yes | **yes** |
| Gate 9  evidence depth | 0.4531 | 0.5257 | no | no | no |

## Arm 1 verdict C — Wrong instrument

An effect of 92.38% of the open-to-closed shift is present, but it is not shown to be function-specific once substitution count is controlled for (Gate 4 p=0.2011, threshold p<0.01). With n=4 alleles this is an underpowered test, so Verdict C here means 'not demonstrated to be function-specific', NOT 'demonstrated to be driven by substitution count'.


## Arms 2–4 verdict F — Mechanism without disparity

The abundance-detector account is CONFIRMED IN CYP2C9: AF2-derived prediction misses activity-type variants significantly more often than abundance-type ones. It is NOT extended to CYP2D6 -- Gate 8 failed, so that step is HYPOTHESIS ONLY. It does not fall unevenly across ancestry.

## Mandatory caveats

- Gate 4 has n=4 alleles and 1 denominator degree of freedom. The test was pre-registered at this size; a non-significant p-value is an underpowered result, not evidence for the null.
- Gate 3 was not computed here: the MSA depth ladder needs fresh ColabFold runs (kaggle_arm1_null_msa.ipynb). Gate 3 is NOT one of the six confirmatory tests, so Gate 10 is unaffected.
- The null distribution used here comes from the five ranked models already on disk (10 pairs), not the pre-registered 25-model dropout null. It is reported as such and the dropout null remains outstanding.
- DSSP was unavailable (failed: Exception): secondary structure, solvent accessibility and the buried-helix proline control are missing. Gates 1, 2 and 4 do not depend on them.
- Gate 8 FAILED (coverage 28.9%): Arm 3 makes no CYP2D6 claim; the CYP2D6 extension is HYPOTHESIS ONLY.
- Arm 3's internal validation FAILED: no CYP2D6 mechanism claim, whatever the p-value. Validation OVERRIDES.
- Arm 4 trigger did not fire: Part 8 is NOT run, and the report must state which condition failed, with numbers.
