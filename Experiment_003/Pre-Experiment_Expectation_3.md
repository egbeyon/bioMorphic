# Pre-Experiment Expectation Document — Experiment 003

**Date written:** 2026-12-04  
**Revision 2:** 2026-12-05 — scope expanded before first commit; see "Revision 2" below  
**Status:** NOT YET COMMITTED. Nothing in Parts 1–5 has been run.

> ## ⚠ This is the DESIGN RECORD, not the contract.
>
> The binding pre-registration is **`PRE-REGISTRATION.md`** — that is the file
> that gets committed and timestamped, and where the two disagree, **it wins**.
> This file is kept as the long-form reasoning behind it: the full Arm A design,
> the author's unassisted Part B (§"Part B"), and the detailed grounds for each
> prediction. Read it for *why*; cite `PRE-REGISTRATION.md` for *what was
> promised*.
**Author:** Ebenezer S. Kunehepon
**Project:** BioMorph
**Witness/timestamp:** `[GIT COMMIT HASH — fill in immediately after the first commit of this file]`

**Authorship and AI assistance.** Part 0's verification work, the analysis
decisions in "Analysis decisions fixed in advance", and **Part A** of "What I
expect to find" were drafted with AI assistance (Claude) from the measurements
recorded in `data/`, and are auditable against those files. **Part B** of "What I
expect to find" is the author's own, unassisted. The verdict definitions and gate
criteria are carried over verbatim from the Experiment 003 design document. This
disclosure is here so that no reader has to guess which claims are derived from
data and which are the author's private belief.

> **Status: written before any Part 1–5 analysis has been run.**
> Everything in Part 0 (verification and setup) is complete and recorded in
> `data/`. No effective strain, null distribution, MSA perturbation, projection
> or regression has been computed. The one number below that comes from data —
> the pLDDT of specific residues — comes from Step 0.3's numbering verification,
> which exists to confirm residue identity and is reported here because it
> constrains what the later analyses can mean.
>
> This document is the scientific contract. The verdicts and gate criteria below
> cannot be changed after any Part 2–5 analysis has been run.
>
> **Revision 2 was written before the first commit, not after any result.** The
> only data looked at while revising are the cohort counts in
> `data/cohort_003.md`, which are sample sizes, plus one marginal table that is
> disclosed in full under "Disclosure: what has already been seen" and is
> explicitly barred from the pre-registered predictions. Everything the gates
> below test is uncomputed.

---

## Revision 2 — why this document changed before it was committed

This document was first drafted on 2026-12-04 around a single question: does
AlphaFold2's structural output track CYP2D6 allele function across five alleles?
Before committing it, two things came to light that made that version not worth
committing as the headline experiment.

**First, the original design was underpowered, and said so itself.** It rested on
**five alleles** carrying **six substitutions**, of which only **eight** CYP2D6
single-missense alleles in the whole PharmVar/CPIC catalogue have an assigned
clinical function once premature-stop variants are correctly excluded. A
regression on five points cannot distinguish "no signal" from "not enough data to
see a signal", and a null result would therefore have been uninterpretable.

> **Correction on the record.** An earlier working note in this project claimed
> "n=49 single-missense alleles". That was wrong, twice over. The pattern used to
> find missense variants, `^([A-Z])(\d+)([A-Z])$`, also matches **nonsense**
> variants such as `L22X`, `S183X` and `Q424X`, because `X` is a capital letter —
> premature stops are a different mutation class and must not be pooled with
> missense. And of the 49, only **11** had any CPIC function assignment at all,
> about three of which were those mis-matched stops. The real figure is **~8**.
> This correction is recorded here rather than quietly fixed, because the
> inflated number is what made the original design look adequate.

**Second, two 2026 papers already answered most of the original question.**

| Paper | What it already shows |
|---|---|
| Kırboğa, 2026 (PMID **42667690**) | AlphaFold-derived structural features add essentially **nothing** to pharmacogene variant-effect prediction, over sequence features alone. |
| Xu & Altman, 2026 (PMID **42620075**) | AlphaMissense is, in effect, a **protein-abundance detector** — it finds variants that destabilise and deplete the protein, and misses variants that leave a normal amount of a less competent enzyme. |

Running the original Arm A as the headline would therefore have spent the
experiment re-deriving a published negative result at one-tenth the sample size.

**What those two papers do *not* address is the gap this experiment now targets.**
Neither one looks at **ancestry**. And the Xu & Altman mechanism — abundance
detected, activity missed — predicts *which* alleles get missed, which is a
testable claim nobody has tested in CYP2D6, and which happens to line up with
this project's own Experiment 002 data.

> **In plain words.** We were going to ask "can this computer program see what a
> broken enzyme looks like?" Two other teams just published the answer: not
> really. So asking it again, with less data, would be a waste. But they left a
> better question on the table. The program is good at spotting enzymes that
> *fall apart* and bad at spotting enzymes that *stay in one piece but do their
> job badly*. If the broken-but-intact kind happen to be the versions carried
> mostly by people with African or Asian ancestry, then the program works less
> well for those people — and nobody has checked. That is now the experiment.

---

## Central question (revision 2)

> **Does the known failure mode of AF2-derived variant-effect prediction —
> detecting loss of protein abundance while missing loss of catalytic activity —
> fall unevenly across ancestry groups in CYP2D6, and is the same unevenness
> present in the clinical annotation record itself?**

Three sub-questions, each separately falsifiable:

1. **Prediction.** Among CYP2D6 alleles with an assigned clinical function, is
   predictor accuracy associated with the allele's ancestry-frequency profile?
2. **Annotation.** Among CYP2D6 alleles with population frequency data, is the
   probability of having **no** assigned function ("Uncertain"/"Unknown")
   associated with that same profile?
3. **Mechanism.** Do the misses concentrate on **activity-type** alleles rather
   than **abundance-type** alleles, as Xu & Altman's result predicts?

Sub-question 3 is what turns 1 and 2 from a disparity observation into a causal
account. A disparity alone is dismissible as a dataset artefact. A disparity
*plus* the mechanism that generates it is a finding.

> **In plain words.** Question 1: does the program guess worse about the enzyme
> versions common in some parts of the world? Question 2: have scientists simply
> *not studied* those versions as carefully? Question 3: if either is true, is it
> because those versions break the enzyme in the quiet way the program is bad at
> seeing?

---

## The cohort, measured before anything was frozen

Built by `scripts/part_0/step0_7_build_cohort.py` from the PharmVar 6.2.29 release
archive (SHA256 `806d2024…ace0484`, byte-identical to the archive verified in
Part 0) and the **live CPIC API** (`api.cpicpgx.org/v1`), on 2026-12-05.
Full output: `data/cohort_003.md`, `data/cohort_003.json`.

| Set | Definition | n |
|---|---|---|
| — | CPIC CYP2D6 alleles | 208 |
| — | PharmVar 6.2.29 distinct core alleles | 172 |
| — | CPIC ancestry frequency rows retrieved | 56,688 |
| **SET A** | alleles with ancestry-stratified frequency data | **143** |
| **SET B** | SET A **and** an assigned function (normal/decreased/no/increased) | **77** |
| SET B′ | SET B restricted to missense-only alleles | 28 |
| **SET C** | SET A but function **Uncertain / Unknown / None** | **66** |
| — | missense-only alleles (any function status) | 120 |
| — | single-missense alleles | 46 |
| — | single-missense alleles **with** assigned function | **~8** |

Ancestry groups with data, by number of alleles covered: European 86,
Sub-Saharan African 63, African American/Afro-Caribbean 60, East Asian 56,
Central/South Asian 50, Other 46, American 34, Latino 31, Near Eastern 26,
Oceanian 15.

**This is the whole reason the experiment was rewritten.** The primary analysis
moves from n=5 to **n=77** (prediction) and **n=143** (annotation). The original
Arm A survives at n=5, but demoted to a calibration arm whose expected result is
the already-published null.

> **In plain words.** Before, we had five enzyme versions to learn from — like
> trying to work out if a coin is fair by flipping it five times. Now we have
> 143, and for 77 of them we already know the right answer, so we can mark the
> program's homework properly.

---

## Disclosure: what has already been seen, and what has not

Pre-registration is worthless if the author has already looked at the answer.
So, precisely:

**Already seen (and therefore NOT eligible to be a pre-registered prediction):**
the *marginal* per-group percentage of covered alleles lacking an assigned
function. Those numbers are:

| Group | Alleles with frequency data | Function not assigned | % |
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

**These marginals do not support a crude ancestry-disparity claim, and that is
recorded here before any gate is set.** European (38.4%) and Sub-Saharan African
(39.7%) are indistinguishable; East Asian (19.6%) is *lower* than European. Any
version of this experiment that predicted "African-common alleles are more often
unannotated" as a simple group comparison would already be falsified. It is not
being pre-registered, because it is already known to be false.

**Why the question is nevertheless still open.** This table is
**presence/absence**: an allele counts for a group if anyone has ever reported a
non-zero frequency for it there. It is therefore dominated by *study effort* —
European has the most alleles with any data (86) because European cohorts have
been sequenced most. It says nothing about whether an allele that is
**concentrated** in one population is more likely to be unannotated. That is a
different statistic, on a different axis, and it has **not been computed**.

**Not seen, and therefore eligible:** every frequency-weighted statistic; every
per-allele ancestry-concentration index; every predictor score joined to function
(AlphaMissense scores exist in `02/data/`, but have never been joined to the
cohort or stratified); every DMS value; all of Arms C and D.

> **In plain words.** I peeked at one thing by accident while counting how much
> data there was, so I am writing down exactly what I saw and promising not to
> pretend I predicted it. What I saw was: the simple version of our idea is
> wrong. The sharper version — about enzyme versions that belong *mostly* to one
> population rather than being found everywhere — I have not looked at, and that
> is the one we are betting on.

---

## The four arms

### Arm A — the original AF2 structural question (calibration, n=5)

Unchanged from revision 1, and all of its pre-committed verdicts, gates 1–4 and
analysis decisions 1–4 below stand **verbatim**. Its role has changed: it is no
longer the headline, it is a **calibration arm** with a published expected
result. It is run because it is already set up, it is cheap, and if it
unexpectedly *succeeds* that contradicts Kırboğa 2026 and becomes the story.

### Arm B — the ancestry axis (n=143 / n=77)

**B-primary (annotation).** For each allele in SET A, compute an
**ancestry-concentration index**: the share of that allele's total reported
frequency mass that falls outside the European group, and, separately, a
normalised entropy over groups (low entropy = population-specific allele; high
entropy = globally distributed allele). Test whether concentration predicts
`function_assigned` (logistic regression, allele as unit, n=143), with **total
reported frequency and number of groups with data as covariates** — because
without them this test would merely re-detect study effort.

**B-secondary (prediction).** For the 77 alleles in SET B, score every
constituent missense substitution with **AlphaMissense** (already downloaded:
`02/data/AlphaMissense-Search-P10635.tsv`, 9,424 CYP2D6 variants) and with
**ESM-2**, aggregate to allele level, and test whether prediction error against
CPIC function is associated with the same concentration index, same covariates.

**Why both.** If only B-secondary fires, the models are biased. If only B-primary
fires, the *evidence base* is biased and the models are merely inheriting it.
If both fire, the second is probably caused by the first, and the experiment must
say so rather than claiming model bias.

> **In plain words.** For each enzyme version we ask "is this one found all over
> the world, or mostly in one place?" Then we ask two things. One: are the
> one-place versions the ones nobody has bothered to study? Two: are they the
> ones the computer gets wrong? And we are careful to subtract the boring
> explanation — that some versions just have more data about them than others.

### Arm C — mechanism by cross-gene DMS transfer

There is **no deep mutational scan of CYP2D6**. There are high-quality scans of
its close relatives, which measured **abundance and activity separately** —
exactly the decomposition Xu & Altman's result turns on:

**Datasets confirmed present and openly retrievable in MaveDB on 2026-12-05**
(`api.mavedb.org`, no authentication required):

| MaveDB URN | Dataset | Measures |
|---|---|---|
| `urn:mavedb:00000095-a` | CYP2C9 activity scores | **activity** |
| `urn:mavedb:00000095-b` | CYP2C9 abundance scores | abundance |
| `urn:mavedb:00000062-a` | Abundance of CYP2C9 variants | abundance |
| `urn:mavedb:00000062-b` | Abundance of CYP2C19 variants | abundance |
| `urn:mavedb:00001199-a` | CYP2C19 VAMP-seq | abundance |

**Limit recorded before committing:** MaveDB holds **no CYP2C19 activity scan**.
The abundance-versus-activity decomposition that Arm C depends on is therefore
available for **CYP2C9 only**; CYP2C19 contributes abundance measurements alone
and can serve only as a replication check on the abundance half. Arm C's
mechanism labels will consequently be derived from CYP2C9, and the write-up will
say so rather than implying a two-gene decomposition. If `00000095-a` turns out
on download to cover too few of the transferable positions, Gate 8 fails and Arm
C makes no CYP2D6 claim.

**Procedure.** Align CYP2D6 (P10635) to CYP2C9 (P11712) and CYP2C19 (P33261),
transfer each DMS-measured position to its CYP2D6 equivalent, and label CYP2D6
substitutions at transferable positions as **abundance-type** (low abundance),
**activity-type** (normal abundance, low activity) or **neutral**. Then test:
does predictor error concentrate on activity-type substitutions?

**Internal validation, pre-specified.** The transfer is only trustworthy if it
reproduces facts already known about CYP2D6 independently:

- **\*10 (P34S) must come out abundance-type.** Nakamura et al. 2002 showed \*10
  protein is unstable and depleted. AlphaMissense scores it 0.757 (pathogenic).
- **\*17 (T107I) and \*29 (V136I, among others) must NOT come out
  abundance-type.** AlphaMissense scores them 0.253 and 0.106 — benign, i.e.
  missed — and they are known decreased-function alleles.

If the transfer fails this validation, Arm C is reported as **failed**, and no
CYP2D6 mechanism claim is made from it.

**Honest limit, declared now.** CYP2D6 and CYP2C9 share roughly half their
sequence. Cross-gene transfer at that identity is a real assumption, not a
formality. **Gate 8** below sets the identity and mapping-coverage threshold in
advance; if it is not met, Arm C collapses to a *within*-CYP2C9/2C19 test of
"do AF2-derived predictors detect abundance better than activity", which is
still a result, and the CYP2D6 extension is reported as hypothesis only.

> **In plain words.** Nobody has tested every possible version of our enzyme in a
> lab. But someone has done exactly that for two of its cousins, and they
> measured two separate things: how *much* enzyme there is, and how *well* it
> works. We borrow those lab answers for the matching parts of our enzyme, then
> check the borrowing worked by seeing if it gets two versions right that we
> already know the answers to. If it fails that check, we say so and stop.

### Arm D — holo-structure prediction (CONDITIONAL, do not run unless triggered)

Every structure in Experiments 002 and 003 is **apo** — no heme, no substrate.
CYP2D6 without its heme is a lamp without a bulb. Cofactor-aware predictors now
exist (**AlphaFold3**, **Boltz-2**, **Chai-1**).

**Trigger (all three required):** Arm C passes its internal validation **and**
identifies ≥5 activity-type CYP2D6 substitutions **and** ≥3 of those sit within
15 Å of the heme iron or in the substrate access channel, by the `dist_to_fe`
computation already written into Step 1.3.

**If triggered:** re-predict those alleles with heme present, and ask whether a
holo model recovers the activity-type signal that apo AF2 missed. **If not
triggered, Arm D is not run**, and that is recorded as the reason — not quietly
dropped.

> **In plain words.** We have been looking at pictures of the enzyme with its
> most important piece missing. There are new programs that can put the piece
> back. But we only bother if Arm C tells us the quiet-breakage versions are
> sitting right next to where that piece goes. Otherwise it would not help, and
> we say why we skipped it.

---

## Additional gates (5–8), frozen now

Gates 1–4 belong to Arm A and are stated further down, unchanged.

**Gate 5 — Arm B primary (annotation).** FIRES if the ancestry-concentration
index predicts non-assignment at **p < 0.01** with |β| corresponding to an odds
ratio ≥ 1.5 per standard deviation of the index, **with** total-frequency and
groups-with-data covariates in the model. Does NOT fire if significance survives
only without the covariates — that outcome is reported as **study effort, not
ancestry**.

**Gate 6 — Arm B secondary (prediction).** FIRES if predictor error is
associated with the index at **p < 0.01** after the same covariates, in **both**
AlphaMissense and ESM-2. One of two is reported as model-specific and not
generalised.

**Gate 7 — Arm C mechanism.** FIRES if activity-type substitutions have a
significantly higher predictor error rate than abundance-type substitutions,
**p < 0.01**, *and* the internal validation (\*10 abundance-type; \*17/\*29 not)
passes. Validation failure overrides any p-value.

**Gate 8 — Arm C transferability precondition.** Arm C may make CYP2D6 claims
only if CYP2D6↔CYP2C9/2C19 pairwise identity is **≥ 40%** over the aligned
region **and** ≥ 60% of CYP2D6's allele-defining missense positions map to a
DMS-measured position with no gap within ±2 residues. Checked and reported
**before** any Arm C statistic is computed.

**Multiple-comparison policy, fixed now.** Five hypothesis tests are
pre-specified (Gates 5, 6 ×2 models, 7, plus Arm A's Gate 1). Benjamini–Hochberg
at q = 0.05 across those five; the per-gate p < 0.01 thresholds above are
additionally required. No other test will be reported as confirmatory.

---

## Pre-committed verdicts for the expanded experiment

These sit alongside Arm A's verdicts A/B/C, which are unchanged.

**Verdict D — "Inherited bias."** Gate 5 fires, Gate 6 fires, Gate 5's effect
explains Gate 6's. Conclusion: predictors are less reliable for
population-specific CYP2D6 alleles **because the clinical evidence base they are
benchmarked against is itself thinner there**. The remedy is characterisation
work, not better models.

**Verdict E — "Model bias, independent of the record."** Gate 6 fires, Gate 5
does not. Conclusion: the models are worse on population-specific alleles even
where the clinical record is equally good. Stronger and more uncomfortable claim;
requires the mechanism in Gate 7 to be credible.

**Verdict F — "Mechanism without disparity."** Gate 7 fires, Gates 5 and 6 do
not. Conclusion: Xu & Altman's abundance-detector account is confirmed and
extended to CYP2D6 by cross-gene transfer, but it does not fall unevenly across
ancestry. A real, publishable, narrower result.

**Verdict G — "No structure in any axis."** None of Gates 5–7 fires. Conclusion:
with n=143/77 this is a **genuine** null, not an underpowered one, and that is
precisely what revision 2 bought. Reported as such, including the fact that the
marginals disclosed above already pointed this way.

> **In plain words.** We have written down the four possible endings before
> watching the film, so we cannot claim afterwards that we always expected the
> one that happened. Ending G is "we were wrong about all of it" — and because we
> now have enough data, even that ending is worth publishing.

---

## Arm A central question (revision 1, retained verbatim)

Does AlphaFold2 produce a structural signal that tracks CYP2D6 allele function,
and if not, where does it fail?

---

## Arm A alleles and functional categories (revision 1, retained verbatim)

| Allele | CPIC function | Key substitutions | n substitutions |
|---|---|---|---|
| CYP2D6\*1 | Normal (reference) | None | 0 |
| CYP2D6\*2 | Normal | R296C, S486T | 2 |
| CYP2D6\*17 | Decreased | T107I, R296C, S486T | 3 |
| CYP2D6\*29 | Decreased | V136I, R296C, V338M, S486T | 4 |
| CYP2D6\*10 | Severely decreased | P34S, S486T | 2 |
| C443Y | n/a — break-it control | C443Y | 1 |

Verified on 2026-12-04 against PharmVar release **6.2.29** (archive sha256
`806d20245ec19a99048ee0023bed90a7521ef5c611f5b404c7fa36284ace0484`) *and*
against the amino acid sequences read back out of the folded AlphaFold
coordinates. Each model differs from UniProt P10635 at exactly its defining
substitutions and no other position. See `data/pharmvar_check_003.md` and
`data/residue_numbering_003.md`.

\*29 carries V136**I**, not V136M. PharmVar's website still displays V136M; its
release archive annotates the multi-nucleotide change `GTG→ATC` at position 6679
as V136I. The archive is authoritative and is what was folded.

### Nested structure (critical for interpretation)

```
*17 = *2 + T107I                  (R296C, S486T shared with *2 — cancel)
*29 = *2 + V136I + V338M          (R296C, S486T shared with *2 — cancel)
```

T107I, V136I and V338M are what distinguish \*17 and \*29 from \*2. They are the
residues that must carry any function-specific signal. Confirmed to hold exactly
in the folded models.

\*10 is **not** nested in \*2: it shares only S486T. \*10 and \*2 have the same
number of substitutions (2) but opposite functional classifications (severely
decreased vs normal). **This pair is the sharpest available test of function
specificity versus substitution count**, and it is the comparison Gate 4 turns
on.

---

## Arm A pre-committed verdicts (revision 1, retained verbatim)

Three possible verdicts. The gate criteria determine which applies. No verdict
can be changed after any Part 2–5 analysis has been run.

**VERDICT A — "Useful"**
Applies when: a function-specific structural signal is found that meets all gate
criteria in Parts 2–4, and the signal has statistical power above the calibrated
threshold.

**VERDICT B — "Not useful at this scale"**
Applies when: a signal is detected but its effect size is smaller than 5% of the
open-to-closed conformational difference (2F9Q vs 3QM4). The instrument works in
principle but cannot resolve clinically relevant differences.

**VERDICT C — "Wrong instrument"**
Applies when: no consistent signal is found across the analyses in Parts 2–4,
OR when the signal is present but driven by substitution count rather than
functional category.

---

## Arm A decision gates 1-4 (revision 1, retained verbatim)

All four gates must be evaluated in order. No later gate may be evaluated before
the earlier gate's data is in hand. Exact criteria are in WALKTHROUGH.md Parts
2–4; recorded here for pre-registration.

| Gate | Part | Question | Stops the experiment? |
|---|---|---|---|
| 1 | 2 | Does effective strain separate functional categories? | No — informs interpretation only |
| 2 | 3/4 | Is the allele effect size ≥ 5% of the open-to-closed shift? | No — but FAIL ⇒ Verdict B |
| 3 | 4 | Does MSA depth modulate structural confidence in a function-correlated way? | FAIL ⇒ do not run WP5 |
| 4 | 5 | Is any surviving signal function-specific after controlling for substitution count? | Determines A vs C |

Gate 2's threshold (5% of the 2F9Q↔3QM4 RMSD) is frozen in
`results/wp3/frozen_thresholds.json` in Step 3.4, **before** any Part 4 analysis
runs.

---

## Arm A analysis decisions fixed in advance (revision 1, retained verbatim)

These are recorded now because Part 0 surfaced facts that force a choice.
Fixing them here is what stops the choice from being made after seeing a result.

### 1. Residues excluded from crystal-structure comparisons

2F9Q is not wild-type CYP2D6. It carries **L230D and L231R** (declared
`ENGINEERED MUTATION` solubilising substitutions) and **V374M** (undeclared;
P10635 appears to have been revised since the 2006 deposition). 3QM4 and 3TBG
are wild-type at all three positions.

- Residues **230, 231 and 374 are excluded** from every superposition and RMSD
  involving 2F9Q, including the Gate 2 open-to-closed calibration. The exclusion
  is applied symmetrically to 3QM4, so the axis is measured on wild-type
  residues at both endpoints.
- Residues **below 34** are excluded from all crystal-vs-model comparisons. The
  N-terminal membrane anchor is replaced by an expression tag in all three
  structures; residues 23–33 are not CYP2D6 sequence.
- Residues **42–51** are absent from 2F9Q and therefore from any 2F9Q
  comparison. The open-to-closed axis is defined on **451** residues.
- Both the excluded-residue and all-residue versions of the open-to-closed RMSD
  will be reported in Step 3.4, so the effect of this decision is visible.

### 2. 3TBG replaces 2F9Q as the structural alignment reference

2F9Q is retained as the open-state endpoint — it is the only open-state CYP2D6
structure, so there is no alternative. But wherever a general alignment
reference is needed, **3TBG** is used: 2.10 Å vs 3.00 Å, wild-type at all three
positions above, and no unresolved residues. This also changes the misfold
filter in Step 4.5, whose third criterion ("core RMSD from 2F9Q crystal > 3 Å")
will be evaluated against **3TBG**, with the 2F9Q value reported alongside.

### 3. Primary and secondary strain analyses, both declared now

- **Primary:** effective strain between `rank_001` models, as the walkthrough
  specifies, with the walkthrough's post-hoc pLDDT ≥ 70 mask.
- **Secondary, pre-declared:** effective strain between **5-model ensembles**
  (`AverageProtein`), using PDAnalysis's built-in `min_plddt=70` mask, which
  excludes low-confidence residues *before* neighbourhoods are built and so also
  stops them contributing to their neighbours' strain.

Both are reported. The primary is the one the verdict rests on. The secondary is
declared here, before any result, because Experiment 002's diagnosis was that a
single prediction per allele is too noisy — all five ranked models already exist
for all six alleles, and ignoring four fifths of the data would repeat the
weakness this experiment was designed to address. Declaring both in advance is
what prevents choosing whichever gives the nicer answer.

### 4. The *2 vs *10 contrast is the primary function-specificity test

Both carry two substitutions; their CPIC functions are opposite (normal vs
severely decreased). Any signal that tracks function rather than substitution
count must separate them. Declared as Gate 4's primary comparison, ahead of the
n = 4–5 regression in Step 5.2, which is underpowered by construction.

---

## Null hypotheses, per work package

| WP | Part | H₀ |
|---|---|---|
| WP2 | 1 | Allele substitution sites are not distinguishable from the rest of the protein in burial, secondary structure, confidence, or distance from the heme site. |
| WP1 | 2 | Per-residue effective strain at allele-defining substitution sites does not differ between functional categories by more than the inter-model noise floor. |
| WP3 | 3 | Pairwise RMSD among 25 independent \*1 models is drawn from the same distribution as variant-vs-\*1 RMSD; i.e. allele identity adds nothing beyond stochastic model variation. |
| WP4 | 4 | Reducing MSA depth changes pLDDT at allele substitution sites no more than at non-substitution sites, and the change is uncorrelated with functional category. |
| WP6 | 5 | After accounting for substitution count, no residual component of any measured structural signal correlates with CPIC functional category. |

---

## What Part 0 already establishes, before any analysis

Recorded because it constrains what the later parts can show, and because it was
determined by verification rather than by choosing an analysis.

1. **The sequences are right.** All six folded models are 497 residues,
   contiguous, offset zero, and differ from P10635 at exactly their defining
   substitutions. Re-verified against the current PharmVar release. Nothing
   needs re-folding.
2. **Experiment 002's runs are valid and settings-identical.** `config.json`
   from all six result zips confirms ColabFold 1.6.3 commit `eb061aa6`,
   `use_templates: false`, `num_recycles: 3`, `num_seeds: 1`,
   `use_dropout: false`, `max_seq: 512`, `max_extra_seq: 1024`, `num_relax: 0`,
   `random_seed: 0`, `alphafold2_ptm`, `mmseqs2_uniref_env`. MSA depths and
   folded-sequence hashes match the Experiment 002 run log exactly. Templates
   were off — the single setting that decides whether the experiment means
   anything.
3. **Numbering needs no offset correction.** Verified, not assumed, across all
   six models and all three crystal structures.
4. **The heme is real in the crystals and absent from the models.** C443 is the
   axial ligand of the heme iron at 2.34–2.43 Å in all three crystal structures.
   The AlphaFold models contain no heme at all. This is the mechanism behind
   Experiment 002's most striking result — the C443Y break-it control's pLDDT was
   unchanged (95.19 vs 96.0) because the model never had the ligand whose
   binding site the mutation destroys. Any Part 2 claim about C443Y must be read
   in that light.

### The confidence structure is unfavourable in a specific, pre-recorded way

From Step 0.3, pLDDT in the \*1 model at the residues this experiment depends on:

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

**T107 is the weak point of the design.** It is the single substitution
distinguishing \*17 (decreased) from \*2 (normal), so the whole \*17 nested
contrast rests on it — and it is the second-least confident residue in the
table. V338, which does not differentiate function by itself, is the most
confident. If the \*17 contrast comes out near zero, low confidence at T107 is a
live alternative explanation to "no biological effect", and it is recorded here
in advance so it cannot be invoked selectively afterwards.

E216 clears the pLDDT ≥ 70 mask by 5.3 points and must be reported explicitly
rather than silently retained.

---

## What I expect to find

This section is deliberately split by **provenance**. Part A is derived from the
Part 0 evidence and is auditable by anyone — it was drafted with AI assistance
(Claude) from the measurements recorded in `data/`, and it commits to falsifiable
predictions. Part B is the author's own belief state and is the author's words
only. Conflating the two would make the document impossible to audit, so they
are kept apart.

### Part A — Predictions entailed by the Part 0 evidence

**Provenance:** derived from the Part 0 measurements, not from the author's
intuition. Drafted with AI assistance and verified against `data/`. Every claim
below is traceable to a recorded number, and every one is falsifiable. These are
predictions of the *evidence*, which is why they can be written by someone other
than the author without compromising the pre-registration.

**A1 — Gate 1: effective strain will show local elevation at substitution sites
but will NOT separate functional categories.**

The grounds: of the six allele-defining substitutions, only **V136 (12.0 Å)**
and marginally **S486 (14.8 Å)** fall within 15 Å of the heme iron. **T107 is
18.6 Å** away, and **V338 (30.0 Å)** and **P34 (29.0 Å)** are on the far side of
the protein. No model contains a heme at all. Effective strain is a better-
localised measure, but of the same quantity global RMSD measured — and the
substitutions are mostly not near the chemistry.

*Specific falsifiable form:* the nested contrasts \*17 − \*2 (isolating T107I)
and \*29 − \*2 (isolating V136I + V338M) will fall **within** the Part 3 null
distribution. Elevation of strain *at* the substituted position itself is close
to tautological — the side chain changed — and will not be counted as a signal.

**A2 — Gate 1 alternative that must be distinguished:** strain magnitude will
correlate better with **substitution count and burial** than with CPIC function.
\*29 (4 substitutions, decreased) will show the largest mean strain and \*10
(2 substitutions, severely decreased) among the smallest — the reverse of the
functional ordering. The \*2 vs \*10 comparison is the decisive test.

**A3 — Gate 3: MSA depth reduction will produce a broadly uniform confidence
decline, not a function-correlated one.**

The grounds: Experiment 002's MSAs contained **~15,000 sequences** (14,866 to
15,592 across the six runs). CYP2D6 is a deeply sampled cytochrome P450, so the
evolutionary signal is unlikely to be thin enough at any one position for a
depth ladder from 512 to 64 to bite differentially.

*Specific falsifiable form:* the pLDDT-vs-depth slope at allele substitution
sites will not differ significantly from the slope at matched non-substitution
sites; **single-sequence mode (Arm C) will differ sharply from every MSA depth**,
while the 512→64 ladder (Arm A) will be comparatively flat. If that pattern
holds, the database-bias hypothesis is not *wrong* about the databases — it is
untestable by this instrument, which is a different and weaker claim.

**A4 — Gate 3 is the prediction most likely to be wrong, and T107 is where.**
T107 already sits at **pLDDT 82.8**, well below its neighbours and second-lowest
of the eleven key residues. If that reflects genuinely sparse evolutionary
evidence rather than local disorder, A3 fails at exactly that position. This is
flagged because it is the one place the experiment could return a positive, and
it must not be reachable only in hindsight.

**A5 — The buried-helix proline positive control WILL be detected.**

The grounds: a proline in a buried mid-helix cannot adopt helical backbone
angles, so the perturbation is **sequence-intrinsic** — exactly the class of
damage AlphaFold2 models well. This is categorically unlike C443Y, which was
invisible (pLDDT 95.19 vs 96.0) because it destroys a bond to a **ligand absent
from the model**: Part 0 measured Fe–C443(SG) at 2.34–2.43 Å in all three
crystals, and no heme exists in any prediction.

*Why this prediction carries the most weight:* it is what separates Verdict B
from Verdict C. If the control **is** detected while the alleles are not, the
instrument demonstrably sees local perturbation and the allele effects are
genuinely absent or sub-threshold. If the control is **not** detected, the method
cannot see local perturbation at all, and Experiment 003's null is a property of
AlphaFold2 rather than of these alleles. These are different papers.

**A6 — Verdict: the Part 0 evidence points to C ("Wrong instrument"),** via A1
and A2 — no consistent function-specific signal, with any apparent signal driven
by substitution count. It points to **B** only if a signal survives Gate 2 but
lands under 5% of the open-to-closed shift.

**A7 — The published literature already predicts the null. This is the strongest
ground for any prediction here, and it is independent of our own measurements.**

According to PubMed:

**Pak MA, Markhieva KA, Novikova MS, et al. "Using AlphaFold to predict the
impact of single mutations on protein stability and function." *PLoS One* 2023;
18(3):e0282689. PMID 36928239.**
[DOI](https://doi.org/10.1371/journal.pone.0282689)

This is Experiment 003's question, asked and answered in 2023. The authors
extracted pLDDT and ⟨pLDDT⟩ before and after single mutations and correlated
them against experimentally measured ΔΔG, and separately against a large-scale
GFP single-mutation fluorescence dataset. They found **"a very weak or no
correlation between AlphaFold output metrics and change of protein stability or
fluorescence"**, concluding that "AlphaFold may not be immediately applied to
other problems or applications in protein folding."

Experiment 002's C443Y result — pLDDT 95.19 at the mutated site versus 96.0 in
wild type — is **exactly what Pak et al. predict**. It was not a surprise; it
was a reproduction.

**Nakamura K, Ariyoshi N, Yokoi T, et al. "CYP2D6.10 present in human liver
microsomes shows low catalytic activity and thermal stability." *Biochem Biophys
Res Commun* 2002; 293(3):969–73. PMID 12051754.**
[DOI](https://doi.org/10.1016/S0006-291X(02)00328-5)

This identifies the mechanism of \*10's decreased function, and it is **not a
static conformational change**. Bufuralol 1′-hydroxylase activity in microsomes
from \*10 homozygotes decayed faster on pre-incubation than \*1, and the authors
attribute the reduced thermal stability specifically to "amino acid replacement
from Pro (CYP2D6.1) to Ser (CYP2D6.10)" — i.e. **P34S**, the \*10-defining
substitution in this experiment. Their conclusion is that "thermal instability
together with the reduced intrinsic clearance" explains \*10's reduced
metabolism.

**Thermal stability is a free energy of unfolding. It is not a coordinate.** A
single predicted structure has no representation of it, so no RMSD, strain or
pLDDT measurement taken from one can recover it, however well localised the
measure. For \*10 — the most functionally impaired allele in the panel — the
instrument and the mechanism are mismatched at the level of physical quantity,
not precision.

**A8 — AlphaMissense, which is AF2-derived and does work, still fails on
\*17/\*29. This narrows the diagnosis sharply.**

From the AlphaMissense scores for P10635 already collected in Experiment 002
(`02/data/AlphaMissense-Search-P10635.tsv`, 9,424 CYP2D6 missense variants):

| Substitution | Allele | AlphaMissense | Class |
|---|---|---|---|
| **C443Y** | break-it control | **0.8978** | **likely_pathogenic** |
| **P34S** | \*10 (severely decreased) | **0.7572** | **likely_pathogenic** |
| T107I | \*17 (decreased) | 0.2533 | likely_benign |
| V338M | \*29 (decreased) | 0.2159 | likely_benign |
| R296C | \*2/\*17/\*29/\*10 | 0.1383 | likely_benign |
| V136I | \*29 (decreased) | 0.1062 | likely_benign |
| S486T | all variants | 0.0910 | likely_benign |

(Median across all 9,424 CYP2D6 missense variants: 0.4655. So \*10 and C443Y sit
well above the gene-wide median, and the other five well below it.)

Two things follow, and they point in opposite directions.

First, **the information is in the AF2 ecosystem but not in the coordinates.**
AlphaMissense ranks C443Y and P34S as the two most damaging substitutions in the
panel — correctly, and in the right order — while Experiment 002's structural
readout placed both *within the noise floor*. Same underlying model family,
opposite answers. That is a clean demonstration that the failure is **the
readout, not the model**: the signal lives in the evolutionary/MSA channel, and
predicted coordinates discard it.

Second, **even the working instrument calls \*17 and \*29 benign.** T107I at
0.2533 and V136I at 0.1062 are not borderline. If a purpose-built,
state-of-the-art variant-effect predictor sees nothing in the substitutions that
define the two decreased-function alleles, then the \*17/\*29 functional
phenotype is probably not a gross protein-damage phenomenon at all — it is more
likely altered substrate affinity or turnover, which is **substrate-dependent**
and therefore not a property of the protein alone. This is consistent with the
substrate-dependence literature flagged as an open citation task in
WALKTHROUGH.md Step 5.4.

*Falsifiable consequence:* Gate 1 and Gate 3 should **fail for \*17 and \*29
specifically**, and any apparent \*17/\*29 signal that does appear should be
treated as suspect until it survives the \*2-vs-\*10 control.

**A9 — The constructive pointer: ensembles are mandatory, and someone has
already shown what the right instrument looks like.**

According to PubMed: **Peccati F, Alunno-Rufini S, Jiménez-Osés G. "Accurate
Prediction of Enzyme Thermostabilization with Rosetta Using AlphaFold
Ensembles." *J Chem Inf Model* 2023; 63(3):898–909. PMID 36647575.**
[DOI](https://doi.org/10.1021/acs.jcim.2c01083)

They obtain quantitative thermostability predictions by combining AlphaFold with
Rosetta energetics, and report that **"using an ensemble of protein
conformations rather than a single three-dimensional model is mandatory for
accurate thermostability predictions."** They also find that ensembles built
from crystal structures introduce a "strong distortion (scaffold bias)" relative
to AlphaFold-based ensembles.

This independently supports two decisions already recorded above, before this
paper was consulted: the **5-model ensemble secondary analysis** (decision 3),
and the demotion of crystal structures as the alignment reference (decision 2).
It also names the instrument that would address \*10's actual mechanism —
AlphaFold ensemble + Rosetta ΔΔG — which measures a free energy rather than a
displacement.

**A10 — Therefore: what this experiment is expected to deliver.**

Gate-by-gate: **Gate 1 FAIL**, **Gate 2 FAIL** (effect under 5% of the
open-to-closed shift), **Gate 3 FAIL** for function-correlation, **Gate 4**
moot. **Verdict C — "Wrong instrument."**

But the expected *contribution* is not the verdict, which is largely
confirmatory of Pak et al. (2023). It is the **diagnosis**, which is specific
and, as far as these searches found, unpublished for a pharmacogene:

1. **A mechanistic account of why**, not merely that it fails: the heme is
   absent from every prediction (Fe–C443 SG = 2.34–2.43 Å measured in all three
   crystals, no heme in any model), and \*10's phenotype is thermal instability
   (Nakamura 2002), which is a free energy and not a coordinate.
2. **A properly calibrated noise floor** — 25 models with dropout, 300 pairwise
   comparisons — against Experiment 002's 5-model floor of 1.117 Å, which was
   too thin to support any inference.
3. **A same-family instrument comparison**: AlphaMissense succeeds on exactly
   the two substitutions where the structural readout fails, which localises the
   loss to the coordinate representation.
4. **The database-equity question** (Gate 3), which is novel and worth reporting
   even as a null, because "this approach cannot help in the populations where
   it is most needed" is a result with consequences.

**The honest framing for the write-up is therefore "quantifying and diagnosing a
known limitation in a clinically important pharmacogene", not "testing whether
AlphaFold2 works for variant effects."** The latter question was settled in
2023. Stating this up front is what keeps the paper from overclaiming — and it
is recorded here, before the analysis, rather than discovered during review.

**A11 — An unresolved number that could change the reading.** Appendix C records
the \*1-vs-2F9Q crystal RMSD as 1.21–1.26 Å; a full-chain superposition on all
451 wild-type common Cα gives **2.184 Å**. Until the atom selections are
reconciled, it is not settled whether the model-to-crystal distance is comparable
to Experiment 002's 1.117 Å noise floor or roughly double it. That affects how
the Experiment 002 null should be described, and it is recorded as open rather
than resolved in whichever direction suits the narrative.

**A12 — Gate 5 (annotation) is the single most likely gate to fire, but the
direction is genuinely uncertain and the covariates may kill it.**

The grounds: Brown et al. 2022 argued that CYP2D6's unannotated alleles are
disproportionately those found in understudied populations. The cohort shows
**66 of 143** covered alleles (46%) have no assigned function, and **71 of 130**
missense-only alleles (55%) are Uncertain/Unknown — so the gap is large enough to
be structured. Against it: the disclosed marginals show no crude group disparity,
and the ancestry-concentration index is correlated with rarity, which is
correlated with having less data, which is the covariate. **I expect Gate 5 to
fire without covariates and to be at serious risk of not surviving them.** That
outcome — significant raw, null adjusted — is pre-named as **"study effort, not
ancestry"** so it cannot be reported as a disparity finding.

**A13 — Gate 6 (prediction) will fire more weakly than Gate 5, if at all.**

The grounds: AlphaMissense's errors on the Experiment 002 alleles are not
obviously ancestry-patterned. \*10 (P34S), common in East Asian populations, is
scored **correctly** (0.757). \*17 (T107I), common in African populations, is
scored **incorrectly** (0.253). \*29 (V136I), also African-common, incorrectly
(0.106). \*2 (R296C/S486T), globally common, scored benign (0.138 / 0.091) and
\*2 *is* normal function — so that one is correct. The pattern across four
alleles is suggestive of African-common alleles being missed, but **four alleles
is not evidence**, and this is exactly the trap revision 2 exists to avoid.
Gate 6 needs the full n=77 and both models.

**A14 — Gate 7 (mechanism) is the prediction I hold most confidently, and it
rests on evidence that is already in hand.**

The grounds, laid out because this is the load-bearing claim:

| Allele | Substitution | AlphaMissense | CPIC function | Known mechanism | Predictor |
|---|---|---|---|---|---|
| \*10 | P34S | **0.757** path. | Decreased | **Unstable protein** (Nakamura 2002) | correct |
| \*17 | T107I | 0.253 benign | Decreased | not instability | **missed** |
| \*29 | V136I | 0.106 benign | Decreased | not instability | **missed** |
| \*4 | — | — | No function | splice defect | n/a |
| \*2 | R296C, S486T | 0.138 / 0.091 | Normal | — | correct |

The one allele whose mechanism is documented instability is the one the
AF2-derived predictor gets right; the two whose mechanism is not instability are
the two it misses. That is Xu & Altman's result reproduced on this project's own
data, before the experiment is run. Arm C's job is to test it at scale rather
than on three rows.

**A15 — The MSA-depth explanation for the \*17 failure is probably wrong, and
the Part 0 data already says so.**

Experiment 002's own MSA for \*1 contains **15,124 sequences**. At position 107,
**isoleucine (3.90%) is more common than threonine (3.62%)** across that
alignment. So T107I is not a variant AF2 lacked evidence about — it is a variant
AF2 had *contrary* evidence about, because I is a perfectly ordinary residue
there in homologues. Conversely, C443 is **81.8% conserved cysteine** with
tyrosine at **0.07%**, AF2 had overwhelming evidence, and still returned pLDDT
**95.19** for C443Y. **The failure is not evidential depth; it is that
evolutionary conservation is the wrong proxy for drug-metabolism phenotype.** A
residue can be freely variable across species and still matter for how a human
metabolises codeine. This prediction is falsifiable: if Gate 3 shows MSA
perturbation *does* track function, A15 is wrong.

**A16 — Arm D will probably not be triggered, and I am stating that in advance
so that not running it does not look like avoidance.**

The grounds: of the six Experiment 002 substitutions, only **V136 (12.0 Å)** and
marginally **S486 (14.8 Å)** are within 15 Å of the heme iron; **T107 is 18.6 Å**,
**P34 29.0 Å**, **V338 30.0 Å**. If the activity-type set resembles that
distribution, the ≥3-within-15 Å condition fails. **If Arm D is not triggered, the
honest conclusion is that holo-structure prediction is not the fix either** — and
that is a more useful statement than an untriggered arm quietly disappearing.

**A17 — Verdict prediction: D or G, with F as the live third option.**

Ranked, with reasons: **G ("no structure in any axis")** is the most likely
single outcome once covariates are applied, because the disclosed marginals
already point there. **D ("inherited bias")** is next, because the 55%
annotation gap is real and large. **F ("mechanism without disparity")** is the
outcome I would bet on if forced to pick the one that is both likely *and*
publishable, because A14's evidence is strong and ancestry is the weaker link.
**E ("model bias independent of the record")** is least likely and would be the
most significant if it happened.

**A18 — What this experiment is expected to deliver, stated so it can be held
against the result.**

Not "AlphaFold2 is bad". Three concrete deliverables, each of which survives a
null:

1. **A quantified annotation gap in CYP2D6** — 66/143 alleles with population
   data lack an assigned function, 55% of missense-only alleles — with an
   explicit, covariate-adjusted answer to whether that gap is ancestry-structured
   or merely a function of study effort. Either answer is informative, and the
   second answer is the one that tells pharmacogenomics where to spend lab time.
2. **A mechanism label for CYP2D6 alleles that do not have one**, transferred
   from CYP2C9/2C19 DMS and validated against \*10 / \*17 / \*29 — or an explicit,
   gated statement that cross-gene transfer at ~50% identity does not work, which
   is itself worth recording because others will try it.
3. **A pre-registered negative control (Arm A)** showing on this project's own
   data what Kırboğa 2026 showed on a larger panel: AF2's structural output does
   not track pharmacogene function. Independent replication of a negative result
   at n=5 is modest, but it is honest, and it is already paid for.

> **In plain words.** By the end we want to be able to say three things. One: how
> many versions of this enzyme nobody has properly studied, and whether that is
> unfair to particular groups of people, or just because of where the money went.
> Two: for the versions nobody has studied, a good guess at *how* they are broken
> — borrowed from lab work on the enzyme's cousins, and only if the borrowing
> passes a test we set first. Three: a clean, careful "no, this does not work"
> about using enzyme shape to guess enzyme function, so nobody else wastes a year
> on it.


### Part B — The author's own expectation, unassisted

**Provenance:** the author's words only. Written before revision 2's arms were
drafted; retained unchanged, because a belief state recorded earlier is worth
more than one tidied up afterwards. It speaks to Arm A, which was the whole
experiment when it was written.






I expect this experiment to return a null for structure-based discrimination of
CYP2D6 allele function, and I am recording that I expect it **before** running
it rather than discovering it afterwards. I am not neutral on this: Pak et al.
(2023) already showed that AlphaFold2's pLDDT metrics correlate weakly or not at
all with experimental ΔΔG and function for single mutations, and Experiment 002's
C443Y result reproduced that precisely. It would be dishonest for me to claim an
open mind about whether 1 + 1 is 2.

My specific expectation is Verdict C, "Wrong instrument", and I expect the reason
to be a mismatch of physical quantity rather than of precision. Nakamura et al.
(2002) attribute CYP2D6\*10's reduced metabolism to the thermal instability
caused by P34S; thermal stability is a free energy of unfolding, and a single
predicted set of coordinates does not encode one. I therefore expect effective
strain to fail for the same reason global RMSD failed in Experiment 002 — not
because the measure was too blunt, but because it measures displacement when the
mechanism is stability, abundance and substrate-specific kinetics.

Where I am genuinely uncertain is Gate 3. I think the population-genetics
argument is sound — the evolutionary databases do under-represent African
genomes, and \*17 and \*29 are common in African populations — but A3 convinces
me that a ~15,000-sequence MSA for a well-sampled cytochrome P450 is unlikely to
be thin enough for a 512→64 depth ladder to expose it. I expect Gate 3 to fail
for measurement reasons rather than because the underlying bias is absent, and I
want that distinction stated explicitly in the write-up, because "no effect" and
"not measurable by this method" are different claims and only one of them is
ours to make.

My one real hope for a positive result is T107 (A4). It sits at pLDDT 82.8,
conspicuously below its neighbours, and if that reflects sparse evolutionary
evidence rather than local disorder then the depth ladder should hit it hardest.
I am recording this in advance specifically so that if it does not happen I
cannot later claim I never expected it, and if it does happen I cannot claim more
credit for the prediction than this paragraph supports.

Finally, I accept that the verdict itself will be largely confirmatory, and that
the value of this experiment has to lie in the diagnosis, the calibrated noise
floor, the AlphaMissense contrast and the database-equity question (A10). If
those do not hold up, this experiment will have been a well-documented
reproduction of a 2023 result, and I would rather know that now than argue it
later.

**Why the split matters.** Part A can be written by anyone with access to
`data/`, and its value is that it is checkable. Part B cannot be written by
anyone but the author, and its value is that it is not checkable — it is the
record of what you believed before the results existed, which is the only thing
that makes "we did not move the goalposts" a verifiable claim rather than an
assertion. An AI-drafted Part B would have none of that value while appearing to
have all of it.

---

## Commitment

The verdict criteria and gates above were written before any Part 1–5 analysis
was run. The git commit recorded at the top of this file is the timestamp proving
it. Part 0's verification outputs (`data/*.md`, `data/*.json`) are committed in
the same commit.

Revision 2 expanded the scope **before** the first commit. No version of this
document was committed, timestamped or acted on prior to revision 2, so there is
no earlier contract that revision 2 could be accused of having rewritten in the
light of a result. The commit of this file is the first and only timestamp, and
`data/cohort_003.json` is committed alongside it so the sample sizes quoted
above are auditable.

**Signed:** Ebenezer S. Kunehepon, 2026-12-05
