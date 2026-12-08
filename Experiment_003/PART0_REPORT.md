# Experiment 003 — Part 0 Report
## Day Zero: verified starting state

**Author:** Ebenezer S. Kunehepon
**Project:** BioMorph
**Date:** 2026-12-04
**Status:** Part 0 complete. No Part 1–5 analysis has been run.

---

## Summary

Part 0 did what it was designed to do: it caught problems before they could
become results.

The starting state is sound. Experiment 002's six folded structures are intact,
their settings were identical and correct, their sequences are right, and the
residue numbering needs no correction — all verified from the artefacts
themselves rather than from notes. PharmVar has not changed any of the five
allele definitions, so nothing needs re-folding.

But Part 0 also found **five things that would have corrupted or halted the
later analysis**, three of them in the walkthrough itself:

1. **2F9Q is not wild-type CYP2D6.** It carries three non-reference residues.
   It is the walkthrough's structural alignment reference and Gate 2's
   calibration endpoint.
2. **The walkthrough's Part 2 code cannot run.** It calls a PDAnalysis API that
   does not exist — wrong module name, a function that isn't there, no
   `__version__`, wrong argument name, and the wrong input type.
3. **The required PDAnalysis version does not exist.** The pin is `≥ 0.1.0`;
   the latest release is `0.0.4`.
4. **The walkthrough's crystal numbering table is wrong**, and the first
   authentic residue is 34, not 23 — which matters directly for \*10 (P34S).
5. **The \*17 contrast rests on the second-least-confident residue in the
   design.** T107's pLDDT is 82.8 while V338's is 98.2.

The last of these is not a defect to fix. It is a constraint on what the
experiment can conclude, and it is now recorded in advance so it cannot be
invoked selectively once the \*17 result is known.

---

## Checkpoint status

| Checkpoint | Result | Note |
|---|---|---|
| 0.1 — Exp 002 artefacts accessible and verified | ✓ **PASS (6/6)** | Verified further than asked |
| 0.2 — Allele definitions vs current PharmVar | ✓ **PASS** | Release unchanged; no re-fold |
| 0.3 — Canonical residue numbering | ✓ **PASS** | Offset zero, verified not assumed |
| 0.4 — Software pinned | ⚠ **PARTIAL** | PDAnalysis deferred to Kaggle |
| 0.5 — Crystal structures and C443 | ✓ **PASS** | C443 = CYS confirmed |
| 0.6 — Pre-registration written | ⚠ **PARTIAL** | Priors section is yours to write |

**Two items remain before Part 1 may begin:**

- **The "What I expect to find" section of the pre-registration.** This is the
  one part of a pre-registration that cannot be reconstructed afterwards, and it
  has to be in your own words. Prompts are in the document.
- **A git commit of the pre-registration**, for proof-of-time. You elected to do
  this manually, since the work spans this machine, Kaggle and Drive. The
  `Witness/timestamp` line is left blank for that hash.

---

## What was verified

### Experiment 002 is reproducible from its own artefacts

All six result zips are present in `02/data/zips/` and intact. Every one
contains five unrelaxed models, `rank_001`–`rank_005`.

Experiment 002's run log left its checksum section empty, so the zip SHA256s are
now recorded for the first time, in `data/run_log_003.md`, as the Experiment 003
baseline.

Two cross-checks that could have failed independently, and did not:

- **MSA depth** read from each run's `.a3m` matches the run log for all six
  (15,124 / 15,592 / 15,582 / 15,253 / 15,273 / 14,866).
- **The folded-sequence SHA256** read back out of each `.a3m` matches the run
  log for all six. This records what AlphaFold *actually folded*, not what was
  intended, so it rules out a pasted or truncated sequence.

I found a better source of truth than the walkthrough suggests. The walkthrough
proposes grepping the progress log for `use_templates`; those logs contain only
per-recycle pLDDT lines and state no settings at all. Each zip instead contains
**`config.json`**, written by ColabFold itself. All six agree exactly:

```
version      1.6.3           use_templates   false   ← the critical one
commit       eb061aa6...     use_dropout     false
model_type   alphafold2_ptm  num_recycles    3
msa_mode     mmseqs2_uniref_env   num_seeds  1
pair_mode    unpaired_paired  num_relax      0
max_seq      512             random_seed     0
max_extra_seq 1024           recycle_early_stop_tolerance 0.0
```

Every value matches the settings fixed before Experiment 002's first run. **The
settings are now demonstrated rather than asserted**, which is what that run log
set out to achieve. `scripts/part_0/step0_1_verify_exp002.py` was rewritten to check
`config.json` instead of the logs; it is the stronger check and should be reused
for the Part 3 and Part 4 runs.

### The sequences are right, and the loop is closed

The current PharmVar release is still **6.2.29** (file date 2026-09-22) —
confirmed from both the download's `Content-Disposition` header and the
archive's own folder name. All five definitions are unchanged, re-derived
programmatically from the `VI=` annotations in the per-allele VCFs. Every
suballele of every allele shares one missense set (130 VCFs checked), so the
choice of suballele cannot change the folded protein.

The check then goes one step beyond Experiment 002's. Rather than compare the
release against the *intended* sequences, it compares it against the amino acids
**read back out of the folded coordinates**:

| Allele | Read out of the folded model | Current release | |
|---|---|---|---|
| \*1 | *reference* | *reference* | ☑ |
| \*2 | R296C, S486T | R296C, S486T | ☑ |
| \*17 | T107I, R296C, S486T | T107I, R296C, S486T | ☑ |
| \*29 | V136I, R296C, V338M, S486T | V136I, R296C, V338M, S486T | ☑ |
| \*10 | P34S, S486T | P34S, S486T | ☑ |
| C443Y | C443Y | n/a — not a real allele | ☑ |

Each model differs from P10635 at exactly its defining substitutions and **at no
other position**. This tests the definitions and the folding together.

**The \*29 trap is confirmed resolved correctly.** Residue 136 in the folded \*29
model is isoleucine. The release archive annotates the multi-nucleotide change
`GTG→ATC` at position 6679 as `VI=V136I` — now as a single compound VCF row,
which makes PharmVar's intent unambiguous. The website still displays V136M. Had
the website been followed, every \*29 result in both experiments would be
invalid. The open task from Experiment 002 — reporting this to PharmVar — is
**still open**; it is not fixed in 6.2.29.

The four allele-defining VCFs are retained in `data/pharmvar_vcf_6.2.29/` so
this check can be re-run without re-downloading the 13.6 MB archive.

### Numbering needs no correction, and this is now proven

Residue *N* means the same thing in the AlphaFold models, in all three crystal
structures and in UniProt P10635. Verified residue by residue, not assumed:

- All six AlphaFold models: residues **1–497**, contiguous, no gaps, offset
  **zero**.
- 3QM4 and 3TBG: **100%** agreement (464/464 authentic residues).
- 2F9Q: 451/454, with every one of the three disagreements fully accounted for
  (see below) — none is an offset.

All **11/11** key residues are present and the expected amino acid in the
AlphaFold \*1 model and in all three crystals. F483 is confirmed to be
phenylalanine at 483, so the walkthrough's "may be listed as F481" caveat does
not apply here.

### The heme is real in the crystals and absent from the models

C443 = CYS in 2F9Q: **confirmed**. Verified further than the walkthrough asks —
the heme iron is present in all three structures and C443 is its axial ligand in
each, at a distance consistent with a genuine Fe–S coordination bond:

| | 2F9Q | 3QM4 | 3TBG |
|---|---|---|---|
| Fe–C443(SG) | 2.431 Å | 2.340 Å | 2.388 Å |

This makes Experiment 002's most striking result concrete. In a real CYP2D6,
C443 holds the heme iron at ~2.3 Å. In the AlphaFold models **there is no heme
at all**. The C443Y break-it control therefore removes a bond to a ligand the
model never had — which is why its pLDDT was unchanged (95.19 vs wild-type
96.0), and why "AlphaFold is more confident about a protein that cannot fold" is
better stated as "AlphaFold was never modelling the thing that breaks."

Every Part 2 claim about C443Y has to be read in that light.

---

## The five findings

### 1. 2F9Q is not wild-type CYP2D6

Checked each structure's sequence against P10635 position by position. 2F9Q
differs at three positions, consistently across all four chains:

| Position | Wild-type | 2F9Q | 3QM4 | 3TBG | PDB `SEQADV` |
|---|---|---|---|---|---|
| 230 | Leu | **Asp** | Leu | Leu | `ENGINEERED MUTATION` |
| 231 | Leu | **Arg** | Leu | Leu | `ENGINEERED MUTATION` |
| 374 | Val | **Met** | Val | Val | *not annotated* |

L230D and L231R are deliberate solubilising mutations declared by the
depositors. V374M is **not** declared, which means the 2006 deposition was
validated against a P10635 that had Met at 374 — the reference sequence itself
has been revised since.

**Why it matters.** The walkthrough gives 2F9Q two jobs: open-state calibration
endpoint for Gate 2, and structural alignment reference. Both would import three
non-wild-type residues into every number derived from them, including the
denominator of the experiment's headline statistic.

**Decisions, pre-registered before any analysis:**

- Residues **230, 231, 374 excluded** from every 2F9Q superposition and RMSD,
  applied symmetrically to 3QM4 so the open-to-closed axis is measured on
  wild-type residues at both ends.
- **3TBG replaces 2F9Q as the alignment reference.** It is better on every axis:
  2.10 Å vs 3.00 Å, wild-type at all three positions, and no unresolved
  residues. 2F9Q is kept as the open-state endpoint only, because it is the only
  open-state CYP2D6 structure in existence.
- Step 4.5's misfold criterion ("core RMSD from 2F9Q > 3 Å") is evaluated
  against **3TBG**, with the 2F9Q value reported alongside.
- Both excluded- and all-residue versions of the open-to-closed RMSD are
  reported, so the effect of this choice is visible rather than buried.

A side effect worth noting: 2F9Q is also missing residues **42–51** entirely.
The open-to-closed axis is therefore defined on **451** residues, not 464, and
that number belongs next to the RMSD whenever it is quoted.

### 2. The walkthrough's Part 2 code will not run

Read directly from the PDAnalysis source at `main` — `__init__.py`,
`protein.py`, `deformation.py` — not from documentation. Five problems, each
fatal:

| Walkthrough | Reality |
|---|---|
| `import pdanalysis` | Module is **`PDAnalysis`**, capitalised |
| `pdanalysis.__version__` | **No `__version__` exists anywhere in the package.** Breaks Step 0.4's verification snippet and Step 2.1's first line |
| `pdanalysis.effective_strain(...)` | **No such function.** Use `Deformation(p1, p2).run()` then read `.strain` |
| passes **Biopython structure objects** | `Protein` takes a **file path** or ndarray. A Biopython `Structure` raises `Input object type ... is not supported` |
| `cutoff=13.0` | Parameter is **`neigh_cut`** — and 13.0 is already the default. The *value* was right; only the name was wrong |

Corrected form:

```python
from PDAnalysis import Protein, Deformation

ref = Protein("cyp2d6_star1_rank_001.pdb",  neigh_cut=13.0)
alt = Protein("cyp2d6_star17_rank_001.pdb", neigh_cut=13.0)

d = Deformation(ref, alt, method=["strain"])
d.run()
strain = d.strain    # numpy array, length 497, NaN where no shared neighbours
```

All six models are 497 residues, so `Deformation`'s equal-length requirement is
satisfied.

**Two capabilities the walkthrough reimplements by hand, and one design
consequence.**

`Protein(..., min_plddt=70)` masks low-confidence residues *before*
neighbourhoods are built. The walkthrough instead computes strain on everything
and filters afterwards — which still lets a low-confidence neighbour contribute
to a confident residue's strain. The built-in mask is the stricter and more
correct one. (One boundary detail: the source applies `plddt <= min_plddt`, so
`min_plddt=70` keeps pLDDT **> 70**, where the walkthrough's mask keeps **≥ 70**.
They differ only at exactly 70.0.)

More importantly, `AverageProtein` takes a **list** of models and averages their
distance matrices, and `Deformation` accepts it on either side. The walkthrough's
Part 2 uses `rank_001` only — one model per allele — which is precisely the
single-prediction weakness Experiment 002 identified as the reason the signal
drowned. All five ranked models already exist for all six alleles. Using one and
discarding four would repeat the flaw this experiment exists to address.

So the pre-registration now declares **both**, in advance: `rank_001` as the
primary analysis exactly as specified, and the 5-model ensemble as a
pre-declared secondary analysis. Both get reported. Declaring both before seeing
either is what stops the nicer one being chosen later.

### 3. `PDAnalysis ≥ 0.1.0` does not exist

The released versions are 0.0.0 through **0.0.4**. The pin is unsatisfiable and
should be struck from the walkthrough.

The package is the right one: author **John M. McBride**, the author of the
effective-strain method the walkthrough cites, at
`github.com/mirabdi/PDAnalysis`. **Revised pin: `PDAnalysis==0.0.4`.** Because
this is a 0.0.x package with no stability guarantee, the exact version matters
more than usual and must appear in the write-up.

Note also that the package has two visible source bugs to route around: the
`force_norm` code path references an undefined variable, and `average_dist_mat`
is read from the wrong keyword. Leave those flags at their defaults.

### 4. The crystal numbering table is wrong, and residue 34 is a boundary

The walkthrough's Step 0.3 Table 1 states that 2F9Q "begins at residue 23".
Two things are wrong with that, and a third thing matters more than both.

- 2F9Q's `DBREF` does claim 23–497, but the **first residue actually resolved in
  the coordinates is 34**. Those atoms are not in the file.
- 3QM4 begins at 33, not 32 as stated.
- **Residues 23–33 are not CYP2D6 in any of the three structures.** The
  N-terminal membrane anchor was replaced with a soluble tag; the PDB's own
  `SEQADV` records mark 23–33 as `CLONING ARTIFACT` or `EXPRESSION TAG`, and
  498–501 as a His tag. The first authentic CYP2D6 residue in every crystal
  structure is **34**, and residues below 34 must be excluded from every
  crystal-vs-model comparison even where they are resolved.

The walkthrough's *conclusion* — offset zero — is correct, and is now verified
instead of assumed.

**The consequence for \*10 is specific.** \*10's defining substitution is
**P34S** — residue 34, the very first authentic residue, directly abutting the
expression tag, at the chain terminus. Any \*10 structural claim sits on the
boundary of what the crystal structures can even speak to.

### 5. The confidence structure is unfavourable where it matters most

pLDDT in the \*1 model, at the eleven residues the experiment depends on:

| Residue | Role | pLDDT |
|---|---|---|
| V338 | \*29 substitution | 98.2 |
| P34 | \*10 substitution | 96.9 |
| C443 | heme ligand | 96.0 |
| R296 | shared by all variants | 94.6 |
| S486 | shared by all variants | 94.0 |
| D301 | proton relay | 93.6 |
| F120 | substrate binding | 92.8 |
| V136 | \*29 substitution | 92.1 |
| F483 | substrate binding | 87.1 |
| **T107** | **\*17 substitution** | **82.8** |
| **E216** | **active site** | **75.3** |

**T107 is the weak point of the design.** It is the single substitution that
distinguishes \*17 (decreased function) from \*2 (normal function). The entire
\*17 nested contrast — Step 2.6 and Step 5.1 — rests on this one position, and
it is the second-least confident residue in the table. V338, which does not
differentiate function on its own, is the most confident at 98.2.

If the \*17 contrast comes out near zero, **low confidence at T107 is a live
alternative explanation to "no biological effect."** That is recorded now,
before the result exists, so it cannot be reached for selectively afterwards.

**E216 clears the pLDDT ≥ 70 mask by 5.3 points.** It is an active-site residue
named in Rowland et al. 2006. It survives masking, but narrowly enough that
Step 2.3 must report it explicitly rather than retain it silently.

**P34's 96.9 is a genuine surprise.** Residue 34 is the chain terminus, where
confidence is normally worst — yet AlphaFold is more confident there than at the
active site. Step 1.5 asks whether low-pLDDT regions coincide with substitution
sites; for \*10, the answer appears to be no, which removes one candidate
explanation for \*10's Experiment 002 null result before Part 1 even runs.

---

## Also worth recording

**One pre-registered analysis decision not forced by a finding.** \*10 and \*2
both carry two substitutions, and their CPIC functions are opposite — normal vs
severely decreased. \*10 is also *not* nested in \*2 (they share only S486T).
That makes **\*2 vs \*10 the sharpest available test of function specificity
against substitution count**, sharper than the n = 4–5 regression in Step 5.2
that is underpowered by construction. It is now declared as Gate 4's primary
comparison.

**Two corrections to the software table.** Step 5.2 imports `statsmodels` and
`scipy`; neither was pinned. `mdtraj` was pinned but is **never imported
anywhere in the walkthrough** — its only two appearances are the pinning table
and the `pip freeze` grep. Both fixed in `data/software_pinning_003.md`.

**Independent confirmation of the active-site residue set.** According to
PubMed, Rowland P, Blaney FE, Smyth MG, et al., "Crystal structure of human
cytochrome P450 2D6," *J Biol Chem* 2006;281(11):7614–22, PMID 16352597
([DOI](https://doi.org/10.1074/jbc.M511232200)) names "Asp-301, Glu-216,
Phe-483, and Phe-120" as the substrate-binding residues, and states that
Phe-120's role is "to control the orientation of the aromatic ring found in most
substrates with respect to the heme." The walkthrough's F120–F483
substrate-channel measurement in Step 2.5 therefore rests on the depositors'
own structural interpretation, not on an inference of ours.

---

## Environment

Part 0 ran **locally**, on Windows, in a pinned **Python 3.11.18** virtual
environment at `03/.venv`. The only interpreter on this machine was Python
**3.15.0rc3** — a release candidate, outside the walkthrough's acceptable
3.9–3.11 range, and too new for wheels of the packages needed. Running on it
would have meant source builds or silent version drift, so a managed 3.11 was
fetched instead. Installed: BioPython 1.88, numpy 2.4.6, pandas 3.1.2,
matplotlib 3.11.2, scipy 1.17.1, statsmodels 0.15.0. Full 114-package freeze in
`data/requirements_003_full.txt`.

**Parts 1–5 will run as Kaggle notebooks**, for compute and time. This resolves
two local blockers: PDAnalysis installs cleanly there, and `apt-get` provides
`mkdssp`, which Step 1.2 needs for secondary structure and which is not
available on Windows. (For reference: BioPython's `ShrakeRupley` could have
supplied the **RSA** half of Step 1.2 locally with no new dependency — RSA is
what Step 1.4's buried-helix criteria actually filter on — but helices cannot be
identified from accessibility, so DSSP is genuinely required.)

One discipline point follows from splitting environments: **each Kaggle notebook
must re-verify rather than assume Part 0's results** — the six `config.json`
settings, the numbering offset, the crystal checksums in `data/run_log_003.md`.
The Part 0 scripts in `scripts/` are written to run unchanged for exactly that
purpose. Kaggle images pin their own numpy and pandas; a divergence from
`data/requirements_003.txt` is acceptable but must be recorded in the notebook
output, not left silent.

---

## Artefacts produced

```
03/
├── PART0_REPORT.md                    ← this file
├── Pre-Experiment_Expectation_3.md    ← pre-registration (priors section OPEN)
├── data/
│   ├── run_log_003.md                 ← Part 0 record, gate templates, blockers
│   ├── pharmvar_check_003.md / .json   ← Step 0.2
│   ├── residue_numbering_003.md/.json  ← Step 0.3
│   ├── software_pinning_003.md         ← Step 0.4 + PDAnalysis API corrections
│   ├── crystal_structures_003.md/.json ← Step 0.5
│   ├── exp002_artefact_check_003.json  ← Step 0.1
│   ├── requirements_003.txt / _full.txt
│   ├── pharmvar_vcf_6.2.29/            ← 4 allele-defining VCFs, as evidence
│   └── structures/                     ← 2F9Q, 3QM4, 3TBG
└── scripts/
    ├── step0_1_verify_exp002.py        ← reusable for Part 3/4 runs
    ├── step0_2_pharmvar_check.py
    ├── step0_3_residue_numbering.py
    └── step0_5_crystal_structures.py
```

Every script is deterministic and re-runnable; 0.3 was re-run to confirm.

---

## Before Part 1 begins

1. **Write the "What I expect to find" section** of
   `Pre-Experiment_Expectation_3.md`, in your own words. Prompts are in the
   document. This is the part that cannot be reconstructed later.
2. **Commit the pre-registration and Part 0 outputs**, and paste the hash into
   the `Witness/timestamp` line.
3. **Decide whether to accept the four pre-registered analysis decisions** in
   that document — the 2F9Q residue exclusions, 3TBG as alignment reference, the
   primary/secondary strain pair, and \*2 vs \*10 as Gate 4's primary test. They
   are written as decisions, not suggestions, but they are yours to overrule
   while no analysis has run. After Part 1 starts, they are fixed.

Part 1 (WP2, structural mapping) depends on nothing further and can begin as
soon as items 1 and 2 are done.
