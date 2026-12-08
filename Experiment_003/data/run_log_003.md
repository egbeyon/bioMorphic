# Run log — Experiment 003

One row per ColabFold run, plus the gate decisions as they are made. The purpose
of this file is that settings can be *shown* to have been identical across runs
rather than asserted.

---

## Part 0 — Day Zero: completion record

| Step | What | Date | Result | Evidence |
|---|---|---|---|---|
| 0.1 | Experiment 002 artefacts verified | 2026-12-04 | ✓ **6/6 PASS** | [exp002_artefact_check_003.json](exp002_artefact_check_003.json) |
| 0.2 | PharmVar re-check vs current release | 2026-12-04 | ✓ **PASS — no re-fold** | [pharmvar_check_003.md](pharmvar_check_003.md) |
| 0.3 | Canonical residue numbering table | 2026-12-04 | ✓ **PASS — offset 0** | [residue_numbering_003.md](residue_numbering_003.md) |
| 0.4 | Software pinning | 2026-12-04 | ⚠ **PARTIAL — PDAnalysis blocked** | [software_pinning_003.md](software_pinning_003.md) |
| 0.5 | Crystal structures downloaded | 2026-12-04 | ✓ **PASS — C443=CYS** | [crystal_structures_003.md](crystal_structures_003.md) |
| 0.6 | Pre-registration written | 2026-12-04 | ⚠ **PARTIAL — priors section outstanding** | [Pre-Experiment_Expectation_3.md](../Pre-Experiment_Expectation_3.md) |

### Step 0.1 — Experiment 002 result zip checksums

Recorded here for the first time; Experiment 002's run log left its checksum
section empty. These are the Experiment 003 baseline.

```
3f38d7626c60404d1b21db86047516b7971bf3daa68b6607ed93f9d2e31e4a54  cyp2d6_star1.result.zip
53d458078242a73149bbcd3bec37a076e0fba254f0a64fb3a40460201b58a9d4  cyp2d6_star2.result.zip
6ce6d9d54d774ffa3f45d0d0a59d097514c2396c8f19b099b0d6ea520ede5692  cyp2d6_star17.result.zip
0e8f9401640af8942acdabb8f43d4b072650679b2ac1fa95dda8bb0addc588f4  cyp2d6_star29.result.zip
91ce1980bd14b4e443fcc2803a123bba65324dd943d8a470f6829f06fed31694  cyp2d6_star10.result.zip
bcd9ba3420c4a993081ad69054ec7a4e65d4d18fa1a666ba31d534cc5dfc4ec1  cyp2d6_breakit.result.zip
```

Source: `02/data/zips/` (local), not Google Drive. Verified contents per zip:
5 unrelaxed PDB files `rank_001`–`rank_005`, a3m present, `config.json` present.

### Step 0.1 — Experiment 002 settings, re-verified from `config.json`

Read out of all six result zips, identical in all six. This is a stronger record
than the walkthrough's checklist, because it is what ColabFold wrote, not what
was intended.

| Setting | Value | Matches Exp 002 run log |
|---|---|---|
| `version` | `1.6.3` | ☑ |
| `commit` | `eb061aa6706959fdffe15e86d27ca08083d6ed8d` | ☑ |
| `use_templates` | **`false`** | ☑ **critical** |
| `model_type` | `alphafold2_ptm` | ☑ |
| `msa_mode` | `mmseqs2_uniref_env` | ☑ |
| `pair_mode` | `unpaired_paired` | ☑ |
| `num_recycles` | `3` | ☑ |
| `recycle_early_stop_tolerance` | `0.0` | ☑ |
| `max_seq` : `max_extra_seq` | `512` : `1024` | ☑ |
| `num_seeds` | `1` | ☑ |
| `use_dropout` | `false` | ☑ |
| `num_relax` | `0` | ☑ |
| `random_seed` | `0` | ☑ |
| `num_models` | `5` | ☑ |

| # | Sequence | Jobname | MSA depth (a3m) | Run log said | Folded seq sha256[:12] | Run log said | 5 models |
|---|---|---|---|---|---|---|---|
| 1 | CYP2D6\*1 | `cyp2d6_star1` | 15,124 | 15,124 ☑ | `14269a668e47` | `14269a668e47` ☑ | ☑ |
| 2 | CYP2D6\*2 | `cyp2d6_star2` | 15,592 | 15,592 ☑ | `3ed6c828c947` | `3ed6c828c947` ☑ | ☑ |
| 3 | CYP2D6\*17 | `cyp2d6_star17` | 15,582 | 15,582 ☑ | `f6a0ec572c64` | `f6a0ec572c64` ☑ | ☑ |
| 4 | CYP2D6\*29 | `cyp2d6_star29` | 15,253 | 15,253 ☑ | `81ce7a4ec1ff` | `81ce7a4ec1ff` ☑ | ☑ |
| 5 | CYP2D6\*10 | `cyp2d6_star10` | 15,273 | 15,273 ☑ | `c6c2e81991ca` | `c6c2e81991ca` ☑ | ☑ |
| 6 | CYP2D6_breakit | `cyp2d6_breakit` | 14,866 | 14,866 ☑ | `3ad3cf01c7aa` | `3ad3cf01c7aa` ☑ | ☑ |

All twelve cross-checks pass. The folded-sequence hash is read back out of each
run's own `.a3m`, so it records what AlphaFold actually folded.

---

## Part 3 — WP3 null model runs (25 × CYP2D6\*1)

**SKIPPED (2026-12-08 — experiment closed).** See `PRE-REGISTRATION.md` Amendments. Requires a GPU session (~1.4 GPU-h for null; ~165 GPU-h combined with Part 4). Outside the six confirmatory tests.

**Settings — fix before run 1, do not vary afterwards.** Changes from
Experiment 002 are marked.

| Setting | Value | Change from Exp 002 |
|---|---|---|
| Sequence | CYP2D6\*1 (sha256[:12] `14269a668e47`) | same |
| `use_dropout` | **`True`** | **CHANGED** — makes each seed stochastic |
| `num_seeds` | **`5`** | **CHANGED** — 5 seeds × 5 models = 25 |
| `num_recycles` | `3` | same |
| `model_type` | `alphafold2_ptm` | same |
| `use_templates` | `False` | same — critical |
| `msa_mode` | `mmseqs2_uniref_env` | same |
| `max_msa` | `512:1024` | same |
| `num_relax` | `0` | same |
| ColabFold version | 1.6.3 commit `eb061aa6` | must match |

| # | Seed | Date | Jobname | MSA depth | Mean pLDDT (rank 1) | 5 models? | Zip saved? | GPU | Notes |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 0 | | `cyp2d6_star1_null_seed0` | | | ☐ | ☐ | | |
| 2 | 1 | | `cyp2d6_star1_null_seed1` | | | ☐ | ☐ | | |
| 3 | 2 | | `cyp2d6_star1_null_seed2` | | | ☐ | ☐ | | |
| 4 | 3 | | `cyp2d6_star1_null_seed3` | | | ☐ | ☐ | | |
| 5 | 4 | | `cyp2d6_star1_null_seed4` | | | ☐ | ☐ | | |

Verify `use_dropout: true` and `num_seeds: 5` from each run's `config.json`, not
from the form.

**Threshold commit:** `[git hash of results/wp3/frozen_thresholds.json]`

---

## Part 4 — WP4 MSA perturbation runs

**SKIPPED (2026-12-08 — experiment closed).** See `PRE-REGISTRATION.md` Amendments. Outside the six confirmatory tests.

Seed count chosen by timing pilot: `[record before full runs]`

| Arm | Jobname pattern | Runs | Status |
|---|---|---|---|
| Pilot | `cyp2d6_msa_pilot_d{512,64,8}` | 3 | ☐ |
| A — depth ladder | `cyp2d6_{allele}_armA_{depth}_seed{n}` | 6 alleles × 4 depths | ☐ |
| B — random MSA | `cyp2d6_{allele}_armB` | 6 | ☐ |
| C — single sequence | `cyp2d6_{allele}_armC` | 6 | ☐ |

---

## Gate decisions

Recorded as each gate is evaluated. Criteria are pre-registered in
[Pre-Experiment_Expectation_3.md](../Pre-Experiment_Expectation_3.md) and must
not be edited here.

### ◆ Gate 1 (Part 2) — Does effective strain separate functional categories?

```
Date:      2026-12-07
Result:    FAIL (strain branch fail, geometry branch fail; qualitative, non-confirmatory)
Evidence:  Mean effective strain at own substitution sites: *2 0.0505, *17 0.0556,
           *29 0.0377, *10 0.0247, C443Y 0.0172 (*1 self-strain reference 0.0278).
           Excess over *2 does not clear noise in *17 (+0.0051) or *29 (-0.0128).
           Active-site geometry differences (*17/*29 vs *2) all within *1 model spread.
```

### ◆ Gate 2 (Part 2) — Is the allele effect ≥ 5% of the open-to-closed shift?

```
Date:                      2026-12-07
Result:                    PASS (caveated: undirected full-chain RMSD; N-terminal anchor contribution noted in post-hoc audit)
Open-to-closed RMSD:       2.404 A  (2F9Q vs 3QM4, 454 common CA, 230/231/374 excluded)
5% threshold:              0.1202 A
Largest allele effect:     2.2209 A (*29, 92.38% of shift; core 31-497 in Exp 002 = 1.144 A, still > 0.1202 A)
```

### ◆ Gate 3 (Part 4) — Does MSA depth modulate confidence in a function-correlated way?

```
Date:                 2026-12-08 (CLOSED — SKIPPED)
Result:               NOT EVALUATED (Step 9 skipped; ~165 GPU-h; non-confirmatory; P4 remains untested)
```

### ◆ Gate 4 (Part 5) — Is the signal function-specific?

```
Date:                      2026-12-07
Result:                    FAIL (does not fire; confirmatory slot in Gate 10)
Nested F-test:             F(1,1) = 9.362, p = 0.2011, BH q = 0.5257 (n = 4 alleles, 1 denom df)
Arm 1 verdict:             Verdict C — Wrong instrument (reinforced by C443Y break-it control: 0.3521 A, lowest strain 0.0172)
```

---

## Blockers and open items

| # | Item | Blocks | Status | Raised |
|---|---|---|---|---|
| 1 | **PDAnalysis not installed locally** — install refused by this machine's command-approval policy | Part 2 (WP1); Part 4 Arm D | **Resolved by decision 2026-12-04: Parts 2–5 run as Kaggle notebooks**, where PDAnalysis installs via `pip` and the compute/time budget is available. No local install needed. Pin `PDAnalysis==0.0.4`. | 2026-12-04 |
| 2 | **DSSP / `mkdssp` unavailable on Windows** — needed for secondary structure | Part 1 Steps 1.2, 1.4 | **Resolved by the same decision:** Kaggle/Colab provide `mkdssp` via `apt-get`, so Step 1.2 runs as written there. | 2026-12-04 |
| 3 | **Priors section of pre-registration not written** — author's own words required | Part 1 onwards | **CLOSED (OMITTED) 2026-12-08.** No Part B was written; formally recorded in `PRE-REGISTRATION.md` Amendments. | 2026-12-04 |
| 4 | **Proof-of-time for the pre-registration** — `03/` is not a git repository on the analysis machine | Step 0.6 proof-of-time | **RESOLVED 2026-12-07.** `PRE-REGISTRATION.md` is committed at `fb166ae7dd8486cb232f369f2121dd46ffe2a155` (supplied by the author; the repository lives outside this machine, so `git` here cannot resolve it). Recorded in `scripts/bm_common.py` as `PREREG_COMMIT` and printed in both reports. | 2026-12-07 |
| 5 | **Walkthrough Part 2 code calls a PDAnalysis API that does not exist** — corrections in [software_pinning_003.md](software_pinning_003.md) | Part 2 | **RESOLVED 2026-12-07** — the corrected API is implemented in [kaggle_arm1_strain.ipynb](../notebooks/kaggle_arm1_strain.ipynb), which is now authoritative over the walkthrough text; `WALKTHROUGH.md` carries ⚠ banners at Steps 2.1, 4.6 and 5.3 naming the blocks that must not be run as written. | 2026-12-07 |
| 6 | **PharmVar website `V136M` vs `V136I` check for \*29** — carried from Exp 002 after an initial spot-check suggested the site showed `V136M` | write-up only | **CLOSED (VERIFIED 2026-12-08).** Live inspection of `pharmvar.org/gene/CYP2D6` (v6.2.30, updated 2026-12-08) confirmed that both `CYP2D6*29` (`PV00453`) and `CYP2D6*29.001` (`PV02350`) display the grouped variant `1660G>A+1662G>C (rs61736512, rs1058164, V136I)` correctly; `V136M` appears only on `CYP2D6*107` (`1660G>A` alone). No bug report to PharmVar is needed. | carried from Exp 002 |
| 7 | **2F9Q is not wild-type** (L230D, L231R, V374M) | Gate 2 calibration | **Resolved** — exclusions pre-registered in `Pre-Experiment_Expectation_3.md`. | 2026-12-04 |
| 8 | **2025 substrate-dependence study citation outstanding** — required by `WALKTHROUGH.md` Step 5.4 item 6 and relied on by prediction A8 | write-up only | **RESOLVED 2026-12-07.** According to PubMed: Zhou Y, Park Y, Lauschke VM, *Substrate-specificity of pharmacogenomic variability — clinical relevance and emerging predictive strategies*, Expert Opin Drug Metab Toxicol 2026;22(3):201–215, PMID 41914879, [DOI](https://doi.org/10.1080/17425255.2026.2654466). **Date discrepancy noted:** the task said "2025"; the located review is 2026, so this is a match on substance, not on year. | 2026-12-07 |
| 9 | **Arm 1 Parts 1/2/5 executed on Kaggle CPU 2026-12-07 11:13 UTC** — `arm1_outputs.zip` unzipped into `03/`. All 7 Part 0 calibration checks PASS (451 residues superposed, RMSD 2.1835 A vs expected 2.184; Fe–C443 CA 4.7311 vs 4.73; 3TBG cross-route agrees to 0.76 A). **Arm 1 Verdict C — Wrong instrument.** Gate 1 does not pass, Gate 2 PASSES (92.38% vs 5% threshold), Gate 3 skipped, **Gate 4 p = 0.2011** at n=4 and 1 denominator df. | Gates 1, 2, 4 | **RESOLVED for Parts 1/2/5.** Parts 3/4 (`kaggle_arm1_null_msa.ipynb`, Gate 3, ~165 GPU-h) **CLOSED (SKIPPED) 2026-12-08.** | 2026-12-07 |
| 10 | **DSSP failed inside the Kaggle run** — the binary was found but Biopython's wrapper raised (`failed: Exception`), so `ss` and `rsa` were empty for all 497 residues in `results/wp2/residue_features.csv` and the buried-helix proline control could not be selected (`n_candidates: 0`). Note `buried` defaulted to `False` everywhere, which looks like data but is an artefact of the NaN RSA. | Part 1 Step 1.4; Gate 3's positive control | **FIXED IN THE NOTEBOOK 2026-12-07, AWAITING RE-RUN.** `kaggle_arm1_strain.ipynb` now tries four routes in order: (1) Biopython DSSP as before, (2) the `mkdssp` binary directly with `--output-format=dssp`, (3) the same via mmCIF, (4) **no external binary** — Shrake–Rupley SASA over the Tien et al. 2013 maximum (the denominator Biopython uses for `acc_array="Wilke"`) plus the Kabsch & Sander 1983 backbone hydrogen-bond energy criterion computed directly. Route 4 was verified locally on the real \*1 model: 48.7% helix / 10.3% strand (P450-typical), and it recovers the 32-residue I-helix 292–323 containing catalytic D301. The notebook now **asserts** both of those before selecting a control, records which route ran in `environment.ss_rsa_method`, and flags a mandatory caveat when the route was not DSSP itself. Re-running Step 5 selects **V359P** (pLDDT 98.88, RSA 0.000, 20.07 A from the Fe, position 6/14 of helix 354–367) from 34 valid candidates. | 2026-12-07 |
| 11 | **RUNBOOK and GPU notebook overstated the proline control's role** — both said Gate 3 "cannot PASS" without it. `PRE-REGISTRATION.md`'s Gate 3 criterion is the per-allele pLDDT-vs-depth slope and does not name the control. | Gate 3 interpretation | **CORRECTED 2026-12-07.** The control is Part 3's *positive* control: without it a **null** Gate 3 is uninterpretable (a flat slope cannot be told from a blind instrument), but the gate is still computed and can still pass. Corrected in `RUNBOOK.md` STEP 9 and in two places in `kaggle_arm1_null_msa.ipynb`. | 2026-12-07 |
| 12 | **Final audit fixes (2026-12-08)** — (a) `R296C` display label in `kaggle_arm1_strain.ipynb` (`ALLELE_OF[296]`), `arm1_strain_003.json`, and `wp1/allele_table_003.csv` corrected from `*2,*17,*29,*10` to `*2,*17,*29` (no numeric outputs affected; `SUBSTITUTION_SITES["*10"]` was already `[34, 486]`). (b) Fixed contradictions in `build_report.py`: `REPORT_003_PLAIN.md` previously claimed Gate 5 triggered "study effort, not ancestry" (contradicting `REPORT_003.md` and `study_effort_only=False`); fixed wrong missense-only unassigned count (`71/130` → computed dynamically as `58/86` in SET A, `92/120` in full cohort); fixed wrong section reference `(section 5)` → `(section 4)`; reconciled Arm 4 C3 text with existing `residue_features.csv`; verified on `github.com/egbeyon/bioMorphic` that `fb166ae7dd84` (`2026-12-05T23:55:44Z`, witness `9df39f3` `2026-12-06T15:49:35Z`) preceded all Arms 1–3; closed PharmVar `*29` check against live v6.2.30 (`V136I` confirmed); fixed `part_0` script paths (`parents[2]`); fixed PDF list numbering and table pagination; added explicitly post-hoc §7.1 sensitivity checks (missense-only `SET B′` Gate 6, catalytic-core `31–497` Arm 1 strain, and Gate 7W Mann–Whitney U rank test). | Final reports & git archive | **RESOLVED 2026-12-08.** Experiment 003 concluded. | 2026-12-08 |
### Execution environment decision (2026-12-04)

Part 0 ran **locally** on Windows in a pinned Python 3.11.18 venv (`03/.venv`) —
it is verification work, cheap and better done where the artefacts live.

**Parts 1–5 run in Kaggle notebooks**, for compute and time. Consequences to
carry forward:

- PDAnalysis and `mkdssp` install cleanly there; blockers 1 and 2 do not apply.
- Every notebook must **re-verify rather than assume** the Part 0 results, since
  it runs in a different environment: re-check the six `config.json` settings,
  the residue numbering offset, and the crystal structure checksums recorded in
  this log. The Part 0 scripts in `scripts/` are written to be runnable
  unchanged for exactly this purpose.
- Record the Kaggle environment's own versions in each notebook's output, and
  note any divergence from `data/requirements_003.txt`. Kaggle images pin their
  own numpy/pandas; a mismatch is acceptable but must be recorded, not silent.

---

## Disconnections, reruns and anything that differed

Free Colab will disconnect. Record it when it happens, and record any run that
was repeated and why. A rerun with identical settings is fine; an undocumented
one is not.

```
(date)  (sequence)  (what happened)
```
