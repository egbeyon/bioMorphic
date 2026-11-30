# Pre-registration — Experiment 002

**Can AlphaFold2 see African CYP2D6 variants?**

Registered before any fold was run. Nothing in this file may be edited after
the first prediction exists; the commit that adds it is the timestamp, and the
write-up links to that commit.

- Folds run at time of registration: **zero**

**Revision note.** Six changes were made to this file after it was first
written. **No fold had been run at the time of any of them**, which is the only
thing that matters for pre-registration; they are recorded here rather than made
silently.

Three were made before the first commit, to close gaps that would have left
predictions unfalsifiable or contradictory:

1. Prediction 1 was split into an absolute threshold (**1a**) and a noise-floor
   threshold (**1b**), because the two can conflict and the original wording hid
   that.
2. Numeric limits were put on predictions **2 and 3**, which previously said only
   "no systematic drop" and "within a few points" — neither of which can fail.
3. Prediction **5** was given an explicit aggregation rule for turning
   per-substitution AlphaMissense scores into an allele-level score, which could
   otherwise have been chosen after seeing the scores.

Two were made after the first commit. Neither changes a prediction or a
threshold:

4. **A terminology correction.** The noise floor was called the "**between-seed**
   spread" throughout. That is the wrong name. With ColabFold's defaults the five
   ranked models of one sequence come from five different AlphaFold2 **model
   parameter sets at a single fixed seed**, so the quantity measured is
   model-to-model variation, not seed-to-seed variation. It is now called the
   **between-model spread**. The measurement, the thresholds and every prediction
   are unchanged — only the label was wrong.

5. **Two limitations were added** to the limitations section below, both found
   while testing the analysis code against synthetic structures rather than after
   seeing any real result: that global RMSD can conceal a genuine local change,
   and that \*10's substitution sits immediately next to the excluded membrane
   anchor. Both make the predictions **harder** to claim support for, not easier.

6. **A misstatement about Experiment 001 was corrected.** This file previously
   said Experiment 001's ~0.2 Å ubiquitin figure was "measured the same way" as
   the between-model spread. It was not. That 0.2 Å is the range of the five
   models' RMSDs *against the 1UBQ crystal structure* (0.705–0.902 Å), which is
   the spread of their distances from an external reference, not their distance
   from each other. The between-model spread was never measured in Experiment
   001, so this experiment has **no prior estimate** of its own detection
   threshold. Corrected in the detection-threshold section below.

All six tightened or corrected the pre-registration. None loosened it.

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

**1a. Every variant fold will be nearly identical to the wild-type fold, in
absolute terms.** Global Cα RMSD (residues 31–497, rank-1 vs rank-1) **under
0.5 Å for all five**, including the break-it control.

**1b. And every one will fall within the noise floor.** Each variant-vs-wild-type
RMSD is **no greater than the between-model spread** of the wild-type's own five
ranked models.

> 1a and 1b are judged separately and can fail independently. If the
> between-model spread turns out larger than 0.5 Å, 1a may fail while 1b holds —
> that is not a contradiction but a finding in itself, namely that CYP2D6
> prediction is noisier than ubiquitin was in Experiment 001, and it would be
> reported as such. Registering both stops a large noise floor from
> being used after the fact to excuse a failed prediction, and stops a small one
> from being ignored.

**2. pLDDT will barely move at the mutated position.**
   - |ΔpLDDT| **under 5 points** at each substituted residue, and
   - the **mean signed ΔpLDDT within ±2 points** across all substituted
     positions, i.e. no systematic direction of change, and
   - both judged against the **between-model pLDDT variation at those same
     positions**, computed from the wild-type's five ranked models. A 4-point
     shift is only meaningful if the model-to-model spread at that residue is
     smaller.

**3. The break-it control will still come back confident.** Specifically:
   - mean pLDDT **within 3 points** of the wild-type mean, and
   - pLDDT at residue 443 itself **above 80**, and
   - no disordered active site.

   C443Y cannot function — the cysteine that coordinates the heme iron is gone.
   This is the sharpest test: a clean, confident fold for a protein that could
   not possibly work demonstrates the limitation beyond argument.

**4. The MSAs will be near-identical across all six sequences.** This is the
proposed *mechanism*, not merely another outcome: the prediction is driven by
thousands of homologous sequences, so one changed residue is drowned out. Expect
**MSA depth within a few percent** and effectively identical composition across
all six runs. If the MSAs differ substantially, the proposed explanation for
predictions 1–3 is wrong even if those predictions hold.

**5. AlphaMissense will separate what folding does not.**

   **Aggregation rule, fixed before any score is looked up:** an allele's score
   is the **maximum** across its substitutions — the way a clinician reading a
   variant report would take it. Every per-variant score is also reported in a
   table, so the aggregation can be checked and so nothing is hidden by it.

   The prediction: **\*17, \*29 and \*10 score higher than \*2** on that rule.

   **Sub-prediction, and the specificity rule applied to AlphaMissense:** \*2's
   substitutions, **R296C and S486T, will score benign.** They occur in a
   normal-function allele, so they ought to. If AlphaMissense calls either of
   them damaging, then it too is partly detecting "not the reference" rather than
   function, and prediction 5 is only partly supported — because \*17 and \*29
   both carry R296C, and \*10 carries S486T. This is the same trap the \*2 control
   exists to catch in the folding arm, and it is registered here so it applies
   equally to both arms.

   C443Y is also looked up, as the ceiling: a variant-effect method should call
   it damaging. If it does not, that is a failure of the method on an unarguable
   case.

### The detection threshold, fixed in advance

**Operational definition.** The **noise floor**, or **between-model spread**, is
the RMSD among the five ranked models of the *same* sequence. With ColabFold's
defaults those five come from five different AlphaFold2 model parameter sets at
a single fixed random seed, so what it measures is model-to-model variation
rather than seed-to-seed variation. Either way it is the pipeline's own
disagreement with itself on identical input, which is exactly the quantity a
genuine variant effect has to exceed.

**This quantity has not been measured before in this project.** Experiment 001
reported that its five ubiquitin models spanned 0.705–0.902 Å *against the 1UBQ
crystal structure* — a range of about 0.2 Å. That is a **different measurement**:
it is the spread of each model's distance from an external reference, not the
models' distance from one another. Two models could each sit 0.8 Å from the
crystal and still be considerably further apart from each other. So the ~0.2 Å
figure is a loose intuition about ensemble variability, not a between-model
spread, and it is **not** a prior estimate of the threshold this experiment
will use. Experiment 002 measures the between-model spread directly, and
whatever it comes to is the threshold.

It is computed **first**, before any variant comparison.

**A wild-type-to-variant difference smaller than the between-model spread is
reported as no detectable effect.** This rule is registered now so it cannot be
relaxed later. It is prediction 1b.

The noise floor is computed for **pLDDT as well as RMSD**: the per-residue pLDDT
spread across the wild-type's five ranked models, at each substituted position.
A ΔpLDDT smaller than that spread is likewise no detectable effect. See
prediction 2.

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
| Everything shifts, including \*2 | Almost certainly noise or a pipeline bug | Compare to the between-model spread; suspect the pipeline before the model |
| AlphaMissense separates them | Purpose-built method succeeds where folding fails | Evidence that variant-effect predictors, not folding, are the right tool here |
| AlphaMissense does not either | Nobody can currently predict these effects computationally | Stronger finding; sharper argument for African functional data |

## Settings to be held identical across all six runs

Recorded at session 3 in [data/run_log.md](data/run_log.md) and not varied
thereafter: ColabFold version string, MSA mode, pair mode, template use, model
type, number of recycles, number of models, number of seeds, dropout, and the
random seed. If any setting drifts between runs, differences cannot be
attributed to the mutation and the affected run is redone.

**Templates must be off.** Every solved CYP2D6 structure is wild-type, so with
templates on AlphaFold can copy the wild-type fold onto the variants and the
predicted null result becomes an artifact of the method rather than evidence
about it. This is registered as a condition of the experiment, not a preference:
a run with templates on does not count.

## Limitations acknowledged in advance

- **No heme.** ColabFold predicts the apo-protein. A P450 without its heme is
  not a functioning enzyme and the active-site cavity is empty. Every
  active-site claim carries this caveat.
- **The N-terminal membrane anchor** (~residues 1–30) is absent from every
  crystal structure, will be predicted at low pLDDT in an arbitrary position,
  and is excluded from all superpositions.
- **\*10's substitution sits next to that excluded region.** P34S is residue 34,
  four residues past the anchor boundary, in the part of the model where pLDDT is
  lowest and model-to-model variation highest. So the allele with the largest
  assigned functional drop is the one whose mutated site can be measured least
  reliably. Its ΔpLDDT and local RMSD are reported with this caveat attached,
  and the pLDDT noise floor at residue 34 specifically is checked before any
  conclusion is drawn about \*10.
- **Global RMSD can conceal a real local change.** In a synthetic test on a
  497-residue chain, displacing 8 consecutive residues by 1.5 Å produced a global
  Cα RMSD of only 0.19 Å — below a plausible noise floor and well below
  prediction 1a's 0.5 Å threshold. Predictions 1a and 1b therefore cannot support
  a null claim on their own, and local RMSD within 8 Å of each mutated position
  is reported alongside them in every case.
- **Reference structures are imperfect comparators.** 2F9Q is a Met-374 variant,
  ligand-free, open conformation, 3.0 Å, covering residues 23–497 with cloning
  artifacts at 24–29. Residues are mapped by pairwise alignment, never by
  residue number. A ligand-bound structure is compared as well, and which was
  used for what is stated.
- **The ground truth is contested.** A 2025 study reported \*17 showing higher
  activity than its assigned value for risperidone while \*29 showed very little,
  arguing activity should be substrate-dependent. Stated, not hidden.
- **Sample of six**, one reference sequence, one prediction method.

## Status

- ☑ Session 1 — six sequences built, every wild-type assertion passed, committed
- ☑ PharmVar verification — all five allele definitions match release 6.2.29
  ([data/pharmvar_check.md](data/pharmvar_check.md))
- ☑ Session 2 — this file committed and pushed, with zero folds run
- ☐ Session 3 — fold all six, identical settings, templates off
- ☐ Session 4 — analyse, noise floor first
- ☐ Session 5 — AlphaMissense cross-check
