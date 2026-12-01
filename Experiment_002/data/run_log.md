# Fold run log — Experiment 002, Session 3

Filled in as each sequence is folded. The point of this file is that settings
can be shown to have been identical across all six runs, rather than asserted.

## Settings — fixed before run 1, not varied afterwards

Copy the exact values from the ColabFold form. `auto` is not a value: resolve it
to the number ColabFold actually used, which it prints in its output.

| Setting | Value used | Notes |
|---|---|---|
| ColabFold version string | `1.6.3 (commit eb061aa6706959fdffe15e86d27ca08083d6ed8d)` | copy verbatim from the notebook output |
| `query_sequence` source | `data/cyp2d6_six_sequences.fasta` | never typed by hand |
| `template_mode` / `use_templates` | **none / False** | **critical — see below** |
| `msa_mode` | `mmseqs2_uniref_env` | |
| `pair_mode` | `unpaired_paired` | |
| `model_type` | `alphafold2_ptm` | resolve `auto` to the actual model used |
| `num_recycles` | `3` | set explicitly, do not leave on `auto` |
| `recycle_early_stop_tolerance` | `0.0` | set explicitly if the form offers it |
| `max_msa` | `512:1024` | set explicitly; `auto` resolves to this for alphafold2_ptm, but "auto" is not a record |
| `num_seeds` | `1` | |
| `use_dropout` | `False` | |
| `num_relax` | `0` | relaxation is not needed and adds variance |
| random seed | `0` | |
| GPU type | (not recorded — fill from Colab session `!nvidia-smi`) | printed by `!nvidia-smi`; record it, it may vary |

**Why templates must be off:** every solved CYP2D6 structure is wild-type. With
templates on, AlphaFold can copy the wild-type fold onto the variants, and the
predicted null result becomes an artifact of the method rather than a finding.
This single setting decides whether the experiment means anything.

**Why 5 ranked models matter:** they are the noise floor. Without them, no RMSD
can be interpreted. Each result zip must contain `rank_001` through `rank_005`.

## Runs

Fold in this order. `CYP2D6*1` first, because everything is measured against it.

| # | Sequence | Date | Jobname | MSA depth | Mean pLDDT (rank 1) | 5 models? | Zip in Drive? | Notes |
|---|---|---|---|---|---|---|---|---|
| 1 | CYP2D6\*1 | | `cyp2d6_star1` | 15,124 | 92.5 | ☑ | ☑ | |
| 2 | CYP2D6\*2 | | `cyp2d6_star2` | 15,592 | 92.8 | ☑ | ☑ | |
| 3 | CYP2D6\*17 | | `cyp2d6_star17` | 15,582 | 92.3 | ☑ | ☑ | |
| 4 | CYP2D6\*29 | | `cyp2d6_star29` | 15,253 | 92.4 | ☑ | ☑ | |
| 5 | CYP2D6\*10 | | `cyp2d6_star10` | 15,273 | 92.8 | ☑ | ☑ | |
| 6 | CYP2D6_breakit | | `cyp2d6_breakit` | 14,866 | 92.9 | ☑ | ☑ | |

**MSA depth** is prediction 4's measurement. Record it per run; it is not
recoverable later without redoing the MSA. Count it the same way every time and
say which way — the number of `>` lines in the run's `.a3m` is fine, and is what
the verification cell prints.

## Per-run verification

Run the verification cell from
[WALKTHROUGH.md](../WALKTHROUGH.md) §3.3 after every fold, and record the result
here. It checks three things that are each fatal and none of which produce an
error on their own:

| # | Sequence | 5 unrelaxed models | `use_templates` is False | Folded sha256 matches |
|---|---|---|---|---|
| 1 | CYP2D6\*1 | ☑ | ☑ | ☑ `14269a668e47` |
| 2 | CYP2D6\*2 | ☑ | ☑ | ☑ `3ed6c828c947` |
| 3 | CYP2D6\*17 | ☑ | ☑ | ☑ `f6a0ec572c64` |
| 4 | CYP2D6\*29 | ☑ | ☑ | ☑ `81ce7a4ec1ff` |
| 5 | CYP2D6\*10 | ☑ | ☑ | ☑ `c6c2e81991ca` |
| 6 | CYP2D6_breakit | ☑ | ☑ | ☑ `3ad3cf01c7aa` |

The sha256 column is read back out of the run's own `.a3m`, so it records what
AlphaFold actually folded rather than what was intended. A mismatch means the
sequence was pasted wrong or truncated: **redo that run.**

## Disconnections, reruns and anything that differed

Free Colab will disconnect. Record it when it happens, and record any run that
was repeated and why. A rerun with identical settings is fine; an undocumented
one is not.

```
(date)  (sequence)  (what happened)
```

## Checksums of the result zips

Fill in after copying each zip to Drive. These let the result files be verified
later, and can be published in place of the zips themselves if they are too
large for the repository.

```
sha256  filename
```

Compute them in Colab with:

```python
!cd "/content/drive/MyDrive/Experiment_002/results" && sha256sum *.result.zip
```
