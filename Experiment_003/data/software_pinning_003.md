# Software pinning — Experiment 003

**Step:** 0.4
**Date:** 2026-12-04
**Environment:** local virtual environment at `03/.venv`, created with `uv`
**Full freeze:** [data/requirements_003_full.txt](requirements_003_full.txt) (114 packages)
**Key packages:** [data/requirements_003.txt](requirements_003.txt)

---

## Why the environment is a pinned local venv

The only interpreter on this machine is **Python 3.15.0rc3** — outside the
walkthrough's acceptable range (3.9–3.11), a release candidate, and too new for
wheels of the scientific packages this experiment needs. Running the analysis on
it would have meant either source builds or silent version drift.

A dedicated **Python 3.11.18** environment was created instead, so the version
is a recorded fact rather than whatever happens to be installed:

```bash
python -m pip install uv
python -m uv venv --python 3.11 .venv      # fetches managed CPython 3.11.18
python -m uv pip install --python .venv/Scripts/python.exe \
    "biopython>=1.81" "numpy>=1.24" "pandas>=2.0" "matplotlib>=3.7" \
    scipy statsmodels jupyter ipykernel
```

Run everything through `./.venv/Scripts/python.exe`, never the system `python`.

---

## Versions actually installed

**Recorded as installed, not as minimums** — per the walkthrough's instruction.

| Software | Required | **Installed** | Status |
|---|---|---|---|
| Python | 3.9–3.11 | **3.11.18** (`MSC v.1944`, 2026-12-01) | ☑ in range |
| BioPython | ≥ 1.81 | **1.88** | ☑ |
| numpy | ≥ 1.24 | **2.4.6** | ☑ |
| pandas | ≥ 2.0 | **3.1.2** | ☑ |
| matplotlib | ≥ 3.7 | **3.11.2** | ☑ |
| scipy | *not pinned by walkthrough* | **1.17.1** | ☑ added — see below |
| statsmodels | *not pinned by walkthrough* | **0.15.0** | ☑ added — see below |
| jupyter / notebook | — | 1.1.1 / 7.6.5 | ☑ |
| **PDAnalysis** | ≥ 0.1.0 | **NOT INSTALLED** | ⚠ **blocked — see below** |
| mdtraj | ≥ 1.9.9 | not installed | ⚠ **not needed — see below** |

ColabFold is not pinned locally: it runs in Google Colab. The version used by
Experiment 002 is **1.6.3, commit `eb061aa6706959fdffe15e86d27ca08083d6ed8d`**,
verified in Step 0.1 by reading `config.json` out of all six result zips (not
copied from notes). Part 3 and Part 4 must use the same build.

---

## ⚠ Corrections to the walkthrough's Step 0.4 table

### scipy and statsmodels are required but were not pinned

Step 5.2 runs `import statsmodels.api as sm` and `from scipy import stats`.
Neither appears in the pinning table. Both are now installed and pinned.

### mdtraj is pinned but never used

`mdtraj` appears in the walkthrough only twice: in the pinning table and in the
`pip freeze | grep` line. **No code block in the entire walkthrough imports it.**
It is not installed, and the `requirements_003.txt` grep has been changed to
drop it and add `scipy`/`statsmodels`:

```bash
# corrected version of the walkthrough's Step 0.4 snippet
pip freeze | grep -iE "pdanalysis|biopython|numpy|pandas|matplotlib|scipy|statsmodels" \
    > requirements_003.txt
```

### PDAnalysis ≥ 0.1.0 does not exist

The required version is unsatisfiable. The published releases are **0.0.0,
0.0.1, 0.0.2, 0.0.3, 0.0.4** — the latest is **0.0.4**. Checked against the PyPI
JSON API on 2026-12-04.

The package is genuine, and is the right one: PyPI name `PDAnalysis`, summary
"Software for analysing deformation between protein structures", author **John M.
McBride** — the author of the effective strain method the walkthrough cites —
repository `https://github.com/mirabdi/PDAnalysis`. Declared dependencies:
numpy ≥ 1.22.3, biopython ≥ 1.80, pandas ≥ 1.4.4, scipy ≥ 1.5.0.

**Revised pin: `PDAnalysis==0.0.4`.** The "≥ 0.1.0" requirement should be struck
from the walkthrough. Since this is a 0.0.x package with no stability guarantee,
the exact version matters more than usual and must be recorded in the write-up.

---

## ⚠ BLOCKED: PDAnalysis is not installed

Installing it was refused by this machine's command-approval policy. The
attempted command was:

```bash
python -m uv pip install --python .venv/Scripts/python.exe pdanalysis
```

Nothing else in the environment setup was refused — the same command form
installed BioPython, numpy, pandas, matplotlib, scipy and statsmodels without
incident, so the refusal is specific to this package.

**This does not block the rest of Part 0, which is complete.** It blocks
**Part 2 (WP1)** entirely, and **Part 4 Arm D**, which reuses the strain code.
Parts 1, 3 and 5 do not need it.

**Checkpoint 0.4 is therefore partially met:** all software that could be
installed is installed and pinned; PDAnalysis is outstanding and needs an
explicit go-ahead before Part 2.

Fallback if it cannot be installed: effective strain is a short, fully specified
formula (McBride 2023; the walkthrough states it in Part 2), and the reference
implementation is ~20 lines — `Deformation._calculate_strain_residue` plus
`Protein`'s neighbour construction. It can be reimplemented against numpy +
BioPython and validated against PDAnalysis's own `test_data` Lysozyme pair.
That is strictly worse for reproducibility and should be the second choice.

---

## ⚠ The walkthrough's Part 2 PDAnalysis code will not run as written

Read directly from the package source on 2026-12-04
(`PDAnalysis/__init__.py`, `protein.py`, `deformation.py` at `main`), not from
documentation. **Five problems, each fatal:**

| # | Walkthrough (Steps 0.4, 2.1, 2.2) | Actual PDAnalysis API |
|---|---|---|
| 1 | `import pdanalysis` | Module is **`PDAnalysis`** (capitalised). Exports exactly `Protein`, `AverageProtein`, `Deformation`, `pdb_parser`, `utils`. |
| 2 | `pdanalysis.__version__` | **No `__version__` is defined anywhere in the package.** `AttributeError`. This breaks Step 0.4's verification snippet *and* Step 2.1's first print. |
| 3 | `pdanalysis.effective_strain(...)` | **No such function.** Strain is computed by `Deformation(p1, p2, method=["strain"]).run()`, then read from `.strain`. `"strain"` is already the default method. |
| 4 | `ref_structure=` / `alt_structure=` given **Biopython structure objects** | `Protein` accepts a **path** (`.pdb`, `.ent`, `.cif`, `.txt`, `.dat`, `.npy`) or an `np.ndarray`. A Biopython `Structure` raises `Input object type ... is not supported.` The walkthrough loads structures with `PDBParser` and passes those objects straight in — guaranteed failure. |
| 5 | `cutoff=13.0` | The parameter is **`neigh_cut`**, and **13.0 is already the default** on both `Protein` and `Deformation`. The walkthrough's "do not change it" value is correct; only the keyword name is wrong. |

### Corrected form

```python
from PDAnalysis import Protein, Deformation

ref = Protein("path/to/cyp2d6_star1_rank_001.pdb", neigh_cut=13.0)
alt = Protein("path/to/cyp2d6_star17_rank_001.pdb", neigh_cut=13.0)

d = Deformation(ref, alt, method=["strain"])   # neigh_cut inherited from Protein
d.run()
strain = d.strain        # numpy array, length = seq_len (497), NaN where no shared neighbours
```

Both proteins must be the same length or `Deformation` raises — all six models
are 497 residues (Step 0.3), so this is satisfied.

---

## Two things PDAnalysis does natively that the walkthrough reimplements

**1. pLDDT masking is built in.** `Protein(..., min_plddt=70)` sets the
coordinates of low-confidence residues to `NaN` before neighbourhoods are built,
so they are excluded from the strain of *neighbouring* residues too. The
walkthrough's Step 2.3 instead computes strain on everything and filters
afterwards, which still lets a low-confidence neighbour contribute to a
high-confidence residue's strain. **The built-in mask is the stricter and more
correct one** and should be preferred, with the walkthrough's post-hoc mask kept
as a reported comparison.

One subtlety to record: the source applies `coord[plddt <= min_plddt] = nan`,
i.e. `min_plddt=70` keeps pLDDT **> 70**, whereas the walkthrough's mask
(`plddt >= 70`) keeps **≥ 70**. The boundary differs only for residues at
exactly 70.0. Worth stating because **E216 sits at 75.3** — comfortably inside
either, but the closest of the key residues to the cut-off (Step 0.3).

Note also that `max_bfactor` and `min_plddt` are mutually exclusive in the
source (`if max_bfactor > 0: ... elif min_plddt > 0: ...`). Leave `max_bfactor`
at its default of 0.0 or the pLDDT mask is silently ignored.

**2. `AverageProtein` handles model ensembles.** It takes a list of `Protein`
objects or paths and averages their distance matrices, with `min_plddt`
defaulting to **70.0**. `Deformation` accepts `AverageProtein` on either side.

This matters for the experiment's design. The walkthrough's Part 2 uses
**rank_001 only** — one model per allele — which is exactly the single-prediction
weakness Experiment 002 identified as the reason the signal drowned in noise.
All five ranked models exist for all six alleles (verified in Step 0.1), and
Part 3 generates 25 more for \*1. Computing strain between `AverageProtein`
ensembles rather than between single models uses the available data and
suppresses per-model noise, at no extra compute.

**Recorded as a proposal, not a change.** The pre-registration fixes rank_001
as the primary analysis; the ensemble version will be reported alongside it as a
pre-declared secondary analysis, so neither can be chosen after seeing the
result. See [Pre-Experiment_Expectation_3.md](../Pre-Experiment_Expectation_3.md).

---

## ⚠ Part 1 dependency not yet resolved: DSSP

Step 1.2 calls `Bio.PDB.DSSP`, which requires the external **`mkdssp`** binary
(`apt-get install dssp`). That is a Linux instruction; this is Windows, and no
`mkdssp` is present. Step 1.2 cannot run as written.

Options, in order of preference:

1. **`pydssp`** (pip, pure Python) — gives secondary structure without a system
   binary. Needs an install, so it is subject to the same approval as PDAnalysis.
2. **BioPython's own `Bio.PDB.SASA.ShrakeRupley`** — already installed, computes
   per-residue SASA, which gives RSA directly after dividing by reference
   maximum-accessibility values. This covers the **RSA** half of Step 1.2 with
   zero new dependencies, and RSA is what the buried-helix proline criteria in
   Step 1.4 actually filter on (`RSA < 0.20`).
3. Run DSSP in Colab, where `apt-get` works, and bring back the assignments.

Secondary structure (the helix-finding in Step 1.4) genuinely needs option 1 or
3; helices cannot be identified from SASA. Flagged now rather than at Part 1.

---

## ✓ CHECKPOINT 0.4 — partially met

- ☑ Python 3.11.18 environment created and pinned, inside the required range.
- ☑ BioPython, numpy, pandas, matplotlib installed, versions recorded as
  installed.
- ☑ scipy and statsmodels added — required by Step 5.2, missing from the
  walkthrough's table.
- ☑ `requirements_003.txt` and the full 114-package freeze written to `data/`.
- ☑ ColabFold version verified from the Experiment 002 artefacts themselves.
- ☐ **PDAnalysis — blocked.** Needed for Part 2. Pin corrected to `==0.0.4`.
- ☐ **DSSP / secondary structure — unresolved.** Needed for Part 1 Step 1.2/1.4.
- ☑ mdtraj dropped as unused.
