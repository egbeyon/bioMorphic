# Pre-registration — Experiment 002

**Can AlphaFold2 see African CYP2D6 variants?**

Registered before any fold was run. Nothing in this file may be edited after
the first prediction exists; the commit that adds it is the timestamp, and the
write-up links to that commit.

- Folds run at time of registration: **zero**

## The question

Can AlphaFold2 distinguish a normal-function from a reduced-function CYP2D6
allele? Specifically, can it distinguish the African-specific reduced-function
alleles \*17 and \*29 from the reference \*1 **and** from \*2, a normal-function
allele that shares two of their three or four substitutions?

The prediction is that it cannot, and that the negative result is the finding.

## What is being folded

Six sequences, all 497 residues, built from UniProt P10635 by script with a
wild-type-residue assertion at every position (`scripts/session1_build_sequences.py`):

| Sequence | Substitutions | CPIC function | Role |
|---|---|---|---|
| CYP2D6\*1 | none | Normal | baseline |
| CYP2D6\*2 | R296C, S486T | Normal | **key control**: sequence changes, function does not |
| CYP2D6\*17 | T107I, R296C, S486T | Decreased | African-specific; the reason for the experiment |
| CYP2D6\*29 | V136I, R296C, V338M, S486T | Decreased | African-specific; independent second test |
| CYP2D6\*10 | P34S, S486T | Severely decreased | non-African comparison; largest functional drop |
| break-it | C443Y | None, by construction | heme-ligating Cys → Tyr; must be non-functional |

C443 was identified two independent ways that agreed: the only heme binding
site annotated in P10635, and the single FxxGxxxCxG motif cysteine
(`PFSAGRRACLGEP`, F436-x-x-G439-x-x-x-**C443**-x-G445).

CYP2D6\*4 is deliberately **not** folded: it is a splice defect, not a missense
change, so the protein is never made and no sequence-based method can see it.

## Predictions

Each is stated so it can fail.

1. **Every variant fold will be nearly identical to the wild-type fold.**
   Global Cα RMSD (residues 31–497, rank-1 vs rank-1) **under 0.5 Å for all
   five**, including the break-it control.

2. **pLDDT will barely move at the mutated position.** |ΔpLDDT| **under 5
   points** at each substituted residue, with no systematic direction of change.

3. **The break-it control will still come back confident.** C443Y returns a
   clean, high-confidence fold (mean pLDDT within a few points of wild-type, no
   disordered active site) despite being non-functional by construction. This is
   the sharpest test: a confident fold for a protein that cannot work
   demonstrates the limitation beyond argument.

4. **The MSAs will be near-identical across all six sequences.** This is the
   proposed *mechanism*, not just an outcome: the prediction is driven by
   homologues, so one changed residue is drowned out. Expect MSA depth within a
   few percent and effectively identical composition across runs.

5. **AlphaMissense will separate what folding does not.** It will assign
   distinguishable scores to \*17/\*29/\*10 versus \*2, i.e. it will track function
   rather than mere difference from the reference.

### The detection threshold, fixed in advance

The between-seed spread — RMSD among the five ranked models of the *same*
sequence — is computed **first**, before any variant comparison. Any claimed
variant effect must exceed it. In Experiment 001 the five ubiquitin models
varied by ~0.2 Å from seed noise alone.

**A wild-type-to-variant difference smaller than that sequence's own
between-seed spread is reported as no detectable effect.** This rule is
registered now so it cannot be relaxed later.

### Specificity requirement, fixed in advance

A method only counts as detecting *function* if it separates \*17 and \*29 from
**\*2**, not merely from \*1. Separating any variant from the reference while
also separating \*2 is detection of "not the reference", not of function.

## What each outcome will mean

Decided now, so the result is not reasoned backwards from.

| Observation | Interpretation | Next step |
|---|---|---|
| All folds identical, break-it confident | Expected. Folding is blind to these variants — shown on African alleles for the first time | Write up; justifies building later work on dedicated variant-effect predictors instead |
| All folds identical, break-it disrupted | AF2 detects catastrophic damage but not graded functional loss | More interesting. Where is the threshold? → Experiment 003 |
| \*17 or \*29 shifts but \*2 does not | A real and surprising signal | Attack seeds and settings hard before believing it; then worth a preprint |
| Everything shifts, including \*2 | Almost certainly noise or a pipeline bug | Compare to between-seed spread; suspect the pipeline before the model |
| AlphaMissense separates them | Purpose-built method succeeds where folding fails | Evidence that variant-effect predictors, not folding, are the right tool here |
| AlphaMissense does not either | Nobody can currently predict these effects computationally | Stronger finding; sharper argument for African functional data |

## Settings to be held identical across all six runs

Recorded at session 3 and not varied thereafter: ColabFold version string, MSA
mode, template use, number of recycles, number of models, random seed, pair
mode. If any setting drifts between runs, differences cannot be attributed to
the mutation and the affected run is redone.

## Limitations acknowledged in advance

- **No heme.** ColabFold predicts the apo-protein. A P450 without its heme is
  not a functioning enzyme and the active-site cavity is empty. Every
  active-site claim carries this caveat.
- **The N-terminal membrane anchor** (~residues 1–30) is absent from every
  crystal structure, will be predicted at low pLDDT in an arbitrary position,
  and is excluded from all superpositions.
- **Reference structures are imperfect comparators.** 2F9Q is a Met-374 variant,
  ligand-free, open conformation, 3.0 Å, covering residues 23–497 with cloning
  artifacts at 24–29. Residues are mapped by pairwise alignment, never by
  residue number. A ligand-bound structure is compared as well, and which was
  used for what is stated.
- **The ground truth is contested.** A 2025 study reported \*17 showing higher
  activity than its assigned value for risperidone while \*29 showed very little,
  arguing activity should be substrate-dependent. Stated, not hidden.
- **Sample of six**, one reference proteome, one prediction method.
