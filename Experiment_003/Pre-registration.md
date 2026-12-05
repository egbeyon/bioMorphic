# Pre-Registration — Experiment 003

**Author:** Ebenezer S. Kunehepon · **Project:** BioMorph
**Date:** 2026-12-06
**Witness:** `[]`

**Status: nothing has been analysed yet.** Setup and verification ("Part 0") is
complete and recorded in `data/`. No strain value, no regression, no predictor
score and no mutational-scan value has been computed.



---

## 1. The question

> Variant-effect predictors built on AlphaFold2 are known to detect proteins that
> **fall apart** and to miss proteins that **stay intact but work badly**. Does
> that blind spot fall unevenly across ancestry groups in CYP2D6 — and is the
> same unevenness already present in the clinical evidence base itself?

Three sub-questions, each separately falsifiable:

1. **Annotation.** Among CYP2D6 alleles with population frequency data, is the
   probability of having **no** assigned clinical function related to how
   population-specific that allele is?
2. **Prediction.** Among alleles that *do* have an assigned function, is
   predictor accuracy related to the same measure?
3. **Mechanism.** Do the predictors' misses concentrate on **activity-type**
   variants rather than **abundance-type** variants?

Sub-question 3 is what turns 1 and 2 from an observation into an explanation. A
disparity on its own is dismissible as a dataset artefact. A disparity plus the
mechanism that generates it is a finding.

> **In plain words.** CYP2D6 is a tiny machine in your liver that chops up
> medicines. Different people carry different versions of it. We have computer
> programs that try to guess "is this version broken?" The programs are good at
> spotting versions that crumble, and bad at spotting versions that stay whole
> but do a sloppy job. We want to know three things. Are the sloppy-but-whole
> versions the ones carried mostly by people from particular parts of the world?
> Has anyone even bothered to study those versions? And is "sloppy but whole" the
> reason the programs get them wrong?

---

## 2. Why the experiment changed before it was committed

The first design asked whether AlphaFold2's *shapes* track CYP2D6 function, using
**5 alleles**. It was abandoned as the headline for two reasons.

**It was underpowered, and said so itself.** Five data points cannot distinguish
"no signal" from "not enough data to see a signal", so a null result would have
been uninterpretable.

**It had already been answered.** Two 2026 papers:

| Paper | Finding |
|---|---|
| Kırboğa, 2026 (PMID **42667690**) | AlphaFold-derived structural features add essentially **nothing** to pharmacogene variant-effect prediction over sequence features alone. |
| Xu & Altman, 2026 (PMID **42620075**) | AlphaMissense functions in effect as a **protein-abundance detector**: it finds variants that destabilise and deplete the protein, and misses variants that leave a normal quantity of a less competent enzyme. |

Neither paper examines **ancestry**. That is the gap this experiment takes.

### Correction placed on the record

An earlier working note in this project claimed "n=49 single-missense alleles".
That was wrong twice over, and the inflated figure is what made the small design
look adequate:

- The pattern used to identify missense variants, `^([A-Z])(\d+)([A-Z])$`, also
  matches **nonsense** variants such as `L22X`, `S183X` and `Q424X`, because `X`
  is a capital letter. Premature stops are a different mutation class and must
  not be pooled with missense substitutions.
- Of those 49, only **11** had any CPIC function assignment, roughly three of
  which were the mis-matched stops.

The correct figure is **~8** single-missense CYP2D6 alleles with an assigned
clinical function. **Analysis decision AD-1 below** excludes nonsense variants
explicitly so this cannot recur.

---

## 3. The cohort, and everything measured before freezing

Built by `scripts/step0_7_build_cohort.py` from the PharmVar 6.2.29 release
archive (SHA256 `806d20245ec19a99048ee0023bed90a7521ef5c611f5b404c7fa36284ace0484`,
byte-identical to the archive verified during setup) and the live CPIC API
(`api.cpicpgx.org/v1`), retrieved **2026-12-05**. 56,688 frequency rows.

| Set | Definition | n |
|---|---|---|
| — | CPIC CYP2D6 alleles | 208 |
| — | PharmVar 6.2.29 distinct core alleles | 172 |
| **SET A** | alleles with ancestry-stratified frequency data | **143** |
| **SET B** | SET A **and** an assigned function | **77** |
| SET B′ | SET B restricted to missense-only alleles | 28 |
| **SET C** | SET A, function Uncertain / Unknown / None | **66** |
| — | missense-only alleles, any function status | 120 |
| — | single-missense alleles | 46 |
| — | single-missense alleles with assigned function | ~8 |

Alleles covered per biogeographic group: European 86, Sub-Saharan African 63,
African American/Afro-Caribbean 60, East Asian 56, Central/South Asian 50, Other
46, American 34, Latino 31, Near Eastern 26, Oceanian 15.

**CPIC evidence fields, sized for Gate 9** (same category of look as the counts
above — how much data exists, not what it says). Across all 208 CPIC alleles,
`strength` takes the values: Limited 68, Inadequate 53, null 36, No Evidence 33,
Moderate 12, Strong 4, Definitve 1, limited 1. Among the **97** alleles with an
assigned function: Limited 68, Moderate 12, null 11, Strong 4, Definitve 1,
limited 1. Citation counts for assigned alleassigned function, **as CPIC returns them**: Limited 68, Moderate 12, null 11,
Strong 4, Definitve 1, limited 1. **After AD-7 normalisation** (97 assigned, 11
null, so 86 scorable): limited 69, moderate 12, strong 4, definitive 1. Citation
counts for assigned alleles: minimum 0, median 2, maximum 18,
with 15 alleles carrying zero citations.

Two data-quality facts follow directly and are handled by **AD-7**: CPIC's
`strength` field contains a **spelling error** ("Definitve") and a **case
inconsistency** ("limited" vs "Limited"). Evidence strength among assigned
alleles also has **low variance** — 69 of 86 scorable values are "limited" after AD-7 —
which is why **citation count is the primary evidence measure and strength the
secondary**.

**The sample size is the entire reason the experiment was rewritten.** The primary
analyses move from n=5 to **n=143** (annotation) and **n=77** (prediction).

> **In plain words.** Before, we had five versions of the enzyme to learn from —
> like deciding whether a coin is fair by flipping it five times. Now we have 143,
> and for 77 of them somebody has already established the right answer, so we can
> mark the computer's homework properly.

---

## 4. Disclosure: what has already been seen

A pre-registration is worthless if the author has already looked at the answer.
Precisely:

### Already seen, and therefore barred from being a prediction

The **marginal** per-group share of covered alleles lacking an assigned function:

| Group | Alleles with frequency data | Function not assigned | % |
|---|---|---|---|
| European | 86 | 33 | 38.4 |
| Sub-Saharan African | 63 | 25 | 39.7 |
| African American/Afro-Caribbean | 60 | 18 | 30.0 |
| East Asian | 56 | 11 | 19.6 |
| Central/South Asian | 50 | 19 | 38.0 |
| Other | 46 | 25 | 54.3 |
| American | 34 | 4 | 11.8 |
| Latino | 31 | 1 | 3.2 |
| Near Eastern | 26 | 5 | 19.2 |
| Oceanian | 15 | 2 | 13.3 |

**These numbers kill the crude version of the hypothesis, and that is recorded
here before any threshold is set.** European (38.4%) and Sub-Saharan African
(39.7%) are indistinguishable, and East Asian (19.6%) is *lower* than European.
A prediction of the form "African-common alleles are more often unannotated",
tested as a simple group comparison, **is not pre-registered, because it is
already known to be false.** It may not be reported as a finding of this
experiment in either direction.

Also already seen: the cohort counts in §3, including the evidence-strength and
citation-count distributions, which are sizing figures and are not joined to
ancestry anywhere above.

### Why the question remains open

The table above is **presence/absence**: an allele counts for a group if anyone
has ever reported a non-zero frequency for it there. It therefore largely
measures **study effort** — European leads at 86 alleles because European cohorts
have been sequenced most. It says nothing about whether an allele whose frequency
is **concentrated** in one population is more likely to be unannotated. That is a
different statistic, on a different axis, and it has **not been computed**.

### Not seen, and therefore eligible

Every frequency-weighted statistic; every per-allele ancestry-concentration
index; any join of predictor scores to function or to ancestry; any join of
evidence strength or citation count to ancestry; every deep-mutational-scan
value; the whole of Arms 3 and 4.

> **In plain words.** While counting how much data we had, I accidentally saw one
> thing. So I am writing down exactly what I saw and promising not to pretend I
> predicted it. What I saw is that the simple version of our idea is wrong. The
> sharper version — about versions of the enzyme that belong *mostly* to one group
> rather than being found everywhere — I have not looked at. That is the one we
> are betting on.

---

## 5. Analysis decisions, fixed now

These bind every arm. They are written here so that no choice below can be made
after seeing a result.

**AD-1 — Nonsense variants are not missense.** A substitution counts as missense
only if both the wild-type and the variant residue are among the 20 standard
amino acids. `X` (premature stop) is excluded. Synonymous changes are excluded.

**AD-2 — Biogeographic groups.** Exactly these nine CPIC groups are used:
European, Sub-Saharan African, African American/Afro-Caribbean, East Asian,
Central/South Asian, American, Latino, Near Eastern, Oceanian. CPIC's **"Other"
is excluded** from all index calculations, because it is a catch-all with no
geographic meaning. An allele enters SET A only if its summed frequency across
those nine groups is greater than zero.

**AD-3 — The ancestry index is `non_european_share`.** Defined as one minus the
European share of an allele's total reported frequency mass across the nine
groups. This is the single pre-registered primary index. A secondary index,
`concentration` (one minus the normalised Shannon entropy of the frequency mass
across the nine groups), is reported as a sensitivity check only and **cannot
substitute for the primary index**, whichever gives the more congenial answer.
Both are standardised to zero mean and unit variance before fitting, so effect
sizes are "per standard deviation".

*(Rationale, since this was a live choice: `concentration` is mechanically tied
to the number of groups an allele has data in — an allele reported in exactly one
group must score maximally concentrated — which makes it partly a restatement of
the covariate. `non_european_share` is not. Pinning it now removes the degree of
freedom.)*

**AD-4 — Covariates, mandatory in every ancestry model.** `log10(total reported
frequency)` and `number of groups with non-zero data`, both standardised. Any
ancestry result reported without them is not a result of this experiment.

**AD-5 — Allele-level predictor score: the MAXIMUM** across the allele's
constituent missense substitutions. An allele is impaired if *any* of its
substitutions breaks the enzyme, so the strongest signal is the relevant one;
a mean would dilute a genuine hit with neutral passengers.

**AD-6 — Binary ground truth.** `impaired` = CPIC "No function" or "Decreased
function". `unimpaired` = "Normal function" or "Increased function". Alleles with
Uncertain, Unknown or null status are excluded from prediction-accuracy tests
(they form SET C and are the *outcome* of the annotation test instead).

**AD-7 — CPIC evidence fields are normalised before use.** `strength` is
lower-cased and the CPIC spelling error "definitve" is mapped to "definitive",
then scored ordinally: no evidence = 0, inadequate = 1, limited = 2, moderate =
3, strong = 4, definitive = 5. Null strength is treated as missing, not as zero.
**Citation count is the primary evidence measure** (range 0–18) and ordinal
strength the secondary, because strength has too little variance among assigned
alleles to carry a test on its own.

**AD-8 — Predictor cut-offs, fixed and untuned.** AlphaMissense: **0.5**, the
authors' own pathogenicity threshold. ESM-2: the **median** of this cohort's
scores, because the log-likelihood-ratio scale has no natural cut point. Model:
`esm2_t33_650M_UR50D`, wild-type-marginal scoring, sign-flipped so that higher
means more damaging in both models. No threshold may be moved after any accuracy
figure is computed.

**AD-9 — Deep-mutational-scan cut-offs.** A variant is "low" on a given
measurement if its score falls more than **2 robust standard deviations** below
that dataset's median, where robust SD = interquartile range / 1.349. Applied
independently to the abundance and activity datasets.

**AD-10 — Mechanism labels.** `abundance` = low abundance. `activity` = normal
abundance **and** low activity. `neutral` = neither. `unmeasured` / `unmapped` =
no transferable measurement; these are excluded from tests and **counted and
reported**, never silently dropped.

**AD-11 — All tests are two-sided**, and the **direction of every effect is
reported**, including when it runs opposite to the prediction. An effect in the
unexpected direction that clears a threshold is a result, not a null.

**AD-12 — Residue numbering is verified, not assumed.** Every variant score is
computed only after asserting that the wild-type residue named by PharmVar
matches the residue at that position in the CYP2D6 sequence. A single mismatch
halts the analysis; it is not skipped.

**AD-13 — Data freeze.** The cohort is frozen at the 2026-12-05 CPIC retrieval.
If re-running yields different counts, CPIC has been updated: the new counts and
date are **recorded alongside** the pre-registered ones, and the pre-registered
figures are not overwritten.

**AD-14 — Analysis order.** Arm 2 (annotation, then prediction, then evidence)
precedes Arm 3, which precedes the Arm 4 trigger evaluation. Arm 1 is independent
and may run at any time. Gate 8 is evaluated and reported **before** any Arm 3
statistic is computed. Gate 10's multiplicity correction is applied **last**, once
all six confirmatory p-values exist.

---

## 6. The four arms

### Arm 1 — AF2 shape versus function (n=5). Calibration only.

The original experiment, retained because it is already built and cheap, and
because an unexpected *success* would contradict Kırboğa 2026 and become the
story. Compute effective strain (McBride 2023) between AlphaFold2 models of
CYP2D6\*1 and of \*2, \*4, \*10, \*17 and \*29, with pLDDT masking, against a null
distribution from 25 repeat \*1 predictions, and ask whether strain tracks CPIC
function. Gates 1–4, verdicts A–C.

*Plain words: we still take pictures of the enzyme and check whether the broken
versions look different. We no longer expect them to.*

### Arm 2 — the ancestry axis (n=143 / n=77 / n=86)

Three tests, on the index and covariates fixed in AD-3 and AD-4:

- **2a — Annotation (Gate 5, n=143).** Logistic regression: does
  `non_european_share` predict having no assigned function?
- **2b — Prediction (Gate 6, n=77).** For SET B, score each allele with
  AlphaMissense and ESM-2 per AD-5 and AD-8, classify against the AD-6 ground
  truth, and test whether misclassification tracks the index.
- **2c — Evidence depth (Gate 9, n≈86).** Among alleles that *do* have an
  assigned function, does the index predict **fewer supporting citations** (and
  secondarily lower ordinal strength)?

Test 2c exists because 2a and 2b are computed on **disjoint sets** — 2a's outcome
is *being unannotated*, while 2b runs only on *annotated* alleles — so 2b cannot
be mediated by 2a within the same rows. 2c supplies the missing link: if the
evidence base is thinner for population-specific alleles, that thinness should
also be visible *among* the annotated ones, as weaker evidence behind their
assignments. **Without 2c, verdicts D and E below are not distinguishable, and
this experiment could not tell model bias from inherited bias.**

*Plain words: for every version we work out how much of it is found outside
Europe. Then three questions. Has anyone worked out what it does? When the
computer guesses, does it guess worse? And even where someone did work it out,
did they have less proof to go on? We also write down two boring numbers — how
common the version is, and how many places anyone looked — because those are what
we must subtract, or we will just rediscover where the research money went.*

### Arm 3 — mechanism, borrowed from a cousin gene

There is **no deep mutational scan of CYP2D6**. There are scans of CYP2C9 which
measured abundance and activity **separately** — exactly the decomposition Xu &
Altman's result turns on. Confirmed openly retrievable from MaveDB
(`api.mavedb.org`, no authentication) on 2026-12-05:

| URN | Dataset | Measures | Variants |
|---|---|---|---|
| `urn:mavedb:00000095-a-1` | CYP2C9 activity (Click-seq) | **activity** | 6,524 |
| `urn:mavedb:00000095-b-1` | CYP2C9 abundance (VAMP-seq) | abundance | 6,821 |
| `urn:mavedb:00000062-a` | CYP2C9 abundance | abundance | — |
| `urn:mavedb:00000062-b` | CYP2C19 abundance | abundance | — |
| `urn:mavedb:00001199-a` | CYP2C19 VAMP-seq | abundance | — |

**Limit recorded before committing: MaveDB holds no CYP2C19 activity scan.** The
abundance-versus-activity decomposition therefore rests on **CYP2C9 alone**;
CYP2C19 can only replicate the abundance half. The write-up must state this and
must not imply a two-gene decomposition.

Align CYP2D6 (UniProt P10635, 497 aa) to CYP2C9 (P11712, 490 aa), transfer
measured positions, label CYP2D6 substitutions per AD-9 and AD-10, then test
whether predictor error concentrates on activity-type variants.

**Internal validation — this decides whether Arm 3 lives.** The transfer must
reproduce three things already known about CYP2D6 independently:

| Allele | Variant | Required label | Why |
|---|---|---|---|
| \*10 | P34S | **abundance** | Nakamura et al. 2002: \*10 protein is thermally unstable and depleted. AlphaMissense scores it 0.757 — correctly pathogenic. |
| \*17 | T107I | **not abundance** | Decreased function, but AlphaMissense scores it 0.253 — missed. |
| \*29 | V136I | **not abundance** | Decreased function, but AlphaMissense scores it 0.106 — missed. |

A label of `unmeasured` or `unmapped` at any of these three positions counts as a
**FAILURE**, not a pass: the transfer must be *testable* where the answer is known
before it can be trusted where it is not. **Validation failure means Arm 3 is
reported as failed and makes no CYP2D6 mechanism claim, whatever any p-value
says.**

*Plain words: the critic is good at spotting a cake that collapsed and bad at
spotting a cake that looks perfect but tastes of salt. Nobody has baked every
version of our cake, but someone baked every version of a very similar cake and
wrote down both "did it collapse?" and "did it taste right?". We borrow their
notes for the matching ingredients — then check the borrowing on three versions
of our cake whose taste we already know. If it gets those wrong, we stop.*

### Arm 4 — heme-bound structures. CONDITIONAL.

Every structure in this project and its predecessor is **apo** — no heme, no
substrate. CYP2D6 without its heme is a lamp without a bulb: the iron atom is
where the chemistry happens, and nothing in the model knows it should be there.
Cofactor-aware predictors exist (AlphaFold3, Boltz-2, Chai-1). **Boltz-2 is the
pre-registered default**, because its MIT licence imposes no access delay.

**Trigger — all three conditions required:**

1. Arm 3's internal validation passes, **and**
2. Arm 3 identifies **≥ 5** activity-type CYP2D6 substitutions, **and**
3. **≥ 3** of those lie within **15 Å** of the heme iron, or in the substrate
   access channel.

**If the trigger does not fire, Arm 4 is not run, and the reason is written into
the report with the numbers** — it is not quietly dropped. Prediction P6 below
states in advance that the trigger probably will not fire, which is what makes
not running it a finding rather than an evasion.

If triggered: predict \*1 and each allele carrying an activity-type substitution
both apo and holo, then repeat Arm 1's strain analysis on the holo set **against
the holo \*1 reference** — a holo-versus-apo comparison would measure the heme,
not the allele.

*Plain words: we have been looking at pictures with the most important piece
missing. New programs can put it back. We only bother if Arm 3 says the
quiet-breakage versions sit right next to where that piece goes. If they still
look identical with the piece in place, then no picture of this enzyme will ever
tell you whether it works — and that is worth knowing.*

---

## 7. Gates

Every threshold below is frozen by the commit of this file.

### Arm 1

| Gate | Question | Criterion | Consequence |
|---|---|---|---|
| **1** | Does effective strain separate functional categories? | Qualitative. Passes if mean strain at substitution sites is higher in \*17/\*29 than in \*2 by more than the \*1 self-strain noise reference (Experiment 002 inter-model RMSD, 1.117 Å, in strain units), **or** active-site geometry (C443–D301 or F120–F483) differs between \*2 and \*17/\*29. | Informs interpretation only; does not stop the experiment. **Not a confirmatory test** — it has no p-value and is excluded from §8's correction. |
| **2** | Is the allele effect ≥ 5% of the open-to-closed conformational shift? | 5% of the 2F9Q↔3QM4 Cα RMSD, frozen to `results/wp3/frozen_thresholds.json` before any perturbation analysis runs. | FAIL ⇒ Verdict B. |
| **3** | Does MSA depth modulate confidence in a function-correlated way? | Per-allele slope of pLDDT at substitution sites against MSA depth, across the depth ladder. | FAIL ⇒ do not run the full 480-model MSA study. |
| **4** | Is any signal function-specific after controlling for substitution count? | **F-test between nested models**: `strain ~ n_substitutions` versus `strain ~ n_substitutions + cpic_function`. **p < 0.01.** | Determines Verdict A versus C. **This is Arm 1's confirmatory test.** |

### Arms 2–4

**Gate 5 — annotation (Arm 2a).** FIRES if `non_european_share` predicts
non-assignment at **p < 0.01** with an odds ratio **≥ 1.5 or ≤ 1/1.5** per
standard deviation, **in the model including the AD-4 covariates**.
**Does not fire** if significance survives only without the covariates. That
outcome is pre-named **"study effort, not ancestry"**, must be reported under
that name, and may not be presented as a disparity finding.

**Gate 6 — prediction (Arm 2b).** FIRES if predictor error tracks the index at
**p < 0.01** after the AD-4 covariates in **both** AlphaMissense and ESM-2,
**with effects in the same direction**. One model only, or two models in opposite
directions, is reported as **model-specific** and may not be generalised to
"AF2-derived predictors".

**Gate 7 — mechanism (Arm 3).** FIRES if activity-type substitutions have a
higher predictor error rate than abundance-type substitutions at **p < 0.01**
(Fisher's exact test) **and** Arm 3's internal validation passes. Validation
failure overrides any p-value. **Small-cell rule:** if any cell of the 2×2 table
is **< 5**, the result is reported **descriptively, with the counts shown, and
without reliance on the p-value**, and Gate 7 does not fire.

**Gate 8 — transferability precondition (Arm 3).** Arm 3 may make CYP2D6 claims
only if CYP2D6↔CYP2C9 pairwise identity is **≥ 40%** over the aligned region
**and** **≥ 60%** of CYP2D6's allele-defining missense positions map to a
measured CYP2C9 position with no alignment gap within ±2 residues. Both numbers
are reported whatever they are. **If Gate 8 fails**, Arm 3 collapses to a
*within*-CYP2C9 test of whether these predictors detect abundance better than
activity — still a result — and the CYP2D6 extension is reported as **hypothesis
only**. Gate 8 is a precondition, not a confirmatory test, and is excluded from
§8's correction.

**Gate 9 — evidence depth (Arm 2c).** FIRES if, among alleles with an assigned
function, `non_european_share` predicts **citation count** at **p < 0.01** after
the AD-4 covariates (negative-binomial regression, chosen in advance because
citation counts are overdispersed). Ordinal strength is tested secondarily and
reported, but Gate 9 is decided on citation count alone, per AD-7.

**Gate 10 — multiplicity.** Exactly **six** confirmatory tests are
pre-specified, named here before any was run:

1. Gate 4 — Arm 1 nested F-test
2. Gate 5 — annotation
3. Gate 6 — AlphaMissense
4. Gate 6 — ESM-2
5. Gate 7 — mechanism
6. Gate 9 — evidence depth

**Benjamini–Hochberg at q = 0.05 across all six**, in addition to each gate's own
p < 0.01. A gate must clear both to be reported as confirmatory. **The set of six
is fixed**: if a test cannot be computed, its p-value is recorded as not
available and the correction is applied over the remaining tests **with the
original denominator of six**, so that failing to run a test cannot make the
others easier to pass. No test outside this list will be reported as
confirmatory.

> **In plain words.** We write down the exact scores needed to win before playing.
> And because we are taking six shots at the goal, we raise the bar, so that one
> lucky shot does not count as skill.

---

## 8. The possible endings, written before we look

### Arm 1

- **Verdict A — "Useful."** A function-specific structural signal meeting Gates
  1–4, with power above the calibrated threshold.
- **Verdict B — "Not useful at this scale."** A signal is detected but is
  smaller than 5% of the open-to-closed conformational difference. The instrument
  works in principle but cannot resolve clinically relevant differences.
- **Verdict C — "Wrong instrument."** No consistent signal, **or** a signal
  driven by substitution count rather than functional category.

### Arms 2–4

| | Fires | Conclusion |
|---|---|---|
| **D — Inherited bias** | Gate 6, **and** Gate 5 and/or Gate 9 | Predictors are less reliable for population-specific alleles **because the clinical evidence base they are judged against is thinner there**. The remedy is laboratory characterisation, not better models. |
| **E — Model bias** | Gate 6, but **neither** Gate 5 **nor** Gate 9 | Models are worse on population-specific alleles **even where the evidence base is equally good**. The strongest and most uncomfortable claim; requires Gate 7 to be credible. |
| **F — Mechanism without disparity** | Gate 7, but not 5, 6 or 9 | Xu & Altman's abundance-detector account is confirmed and extended to CYP2D6 by cross-gene transfer, but does not fall unevenly across ancestry. Narrower, real, publishable. |
| **G — No structure in any axis** | none of 5, 6, 7, 9 | At n=143/77 this is a **genuine** null, not an underpowered one — which is precisely what the redesign bought. Reported as such, noting that §4's marginals already pointed this way. |

Verdicts are not mutually exclusive with Arm 1's A–C, which concern a different
question. Combinations outside this table (for example Gate 5 firing while Gate 6
does not) are reported as **evidence-base bias without demonstrated downstream
model harm** — a finding about the record, not about the models.

> **In plain words.** We wrote down the endings before watching the film, so we
> cannot claim afterwards that we always expected whichever one happened. Ending G
> is "we were wrong about all of it" — and because we finally have enough data,
> even that one is worth publishing.

---

## 9. What we expect (Part A — derived from the data, checkable)

Each prediction below is traceable to a recorded number and is falsifiable.

**P1. Gate 5 is the likeliest to fire, and the covariates may well kill it.**
66 of 143 covered alleles (46%), and 71 of 130 missense-only alleles (55%), have
no assigned function — a gap large enough to be structured, consistent with Brown
et al. 2022. Against it: §4's marginals show no crude group disparity, and
population-specificity correlates with rarity, which correlates with having less
data, which is the covariate. **Expect significance raw, at serious risk of
vanishing adjusted.** The pre-named outcome in Gate 5 then applies.

**P2. Gate 6 fires more weakly than Gate 5, if at all.** AlphaMissense on the
five previously-modelled alleles: \*10 (P34S, East-Asian-common) is scored
**correctly**; \*17 (T107I) and \*29 (V136I), both African-common, **incorrectly**.
Suggestive — but **four alleles is not evidence**, and that is exactly the trap
this redesign exists to avoid.

**P3. Gate 7 is the prediction held most confidently, on evidence already in
hand.**

| Allele | Variant | AlphaMissense | CPIC function | Known mechanism | Predictor |
|---|---|---|---|---|---|
| \*10 | P34S | **0.757** pathogenic | Decreased | **unstable protein** | correct |
| \*17 | T107I | 0.253 benign | Decreased | not instability | **missed** |
| \*29 | V136I | 0.106 benign | Decreased | not instability | **missed** |
| \*2 | R296C, S486T | 0.138 / 0.091 benign | Normal | — | correct |

The one allele whose mechanism is documented instability is the one the
AF2-derived predictor gets right; the two whose mechanism is not instability are
the two it misses. This is Xu & Altman's result reproduced on this project's own
data before the experiment runs. Arm 3's job is to test it at scale rather than
on three rows.

**P4. The "shallow alignment" explanation for the \*17 failure is probably wrong,
and the setup data already says so.** The \*1 multiple sequence alignment holds
**15,124** sequences. At position 107, **isoleucine (3.90%) is more common than
threonine (3.62%)** — so T107I is not a variant AlphaFold2 lacked evidence about,
it is one it had *contrary* evidence about. Meanwhile C443 is **81.8% conserved
cysteine** with tyrosine at **0.07%**, and the model still returned pLDDT
**95.19** for C443Y. **The failure is not evidential depth: evolutionary
conservation is simply the wrong proxy for drug-metabolism phenotype.** A residue
can vary freely across species and still govern how a human metabolises codeine.
Falsifiable: if Gate 3 shows alignment perturbation *does* track function, P4 is
wrong.

**P5. Gate 9 is the test most likely to decide between verdicts D and E, and the
least likely to be well-powered.** Among 86 assigned alleles with non-null
strength, **69 are "limited"** after AD-7 normalisation — too little variance to carry the test, which is why
 **S486 (14.8 Å)** lie within 15 Å of the
heme iron; **T107 is 18.6 Å**, **P34 29.0 Å**, **V338 30.0 Å**. If the
activity-type set resembles that distribution, the ≥3-within-15 Å condition
fails — and the honest conclusion is then that holo-structure prediction is not
the fix either.

**P7. Verdict ranking: G, then D, then F; E least likely.** G because §4's
marginals point there once the covariates are applied. D because the 55%
annotation gap is real and large. F is the one to bet on if forced to pick the
outcome that is both likely *and* publishable, because P3's evidence is strong
while the ancestry link is the weaker claim. E would be the most significant
result and is the least likely.

**P8. Three deliverables, each of which survives a null.**

1. **A quantified CYP2D6 annotation gap** — 66 of 143 alleles with population
   data lack an assigned function, 55% of missense-only alleles — with an
   explicit, covariate-adjusted answer on whether that gap is ancestry-structured
   or merely a function of study effort. Either answer is informative, and the
   second is the one that tells pharmacogenomics where to spend laboratory time.
2. **Mechanism labels for CYP2D6 alleles that have none**, transferred from
   CYP2C9 and validated against \*10, \*17 and \*29 — **or** an explicit, gated
   statement that cross-gene transfer at roughly 50% identity does not work,
   which is itself worth recording because others will try it.
3. **A pre-registered negative control (Arm 1)** showing on this project's own
   data what Kırboğa 2026 showed on a larger panel. Modest at n=5, but honest,
   and already paid for.

> **In plain words.** By the end we want to say three things. How many versions of
> this enzyme nobody has properly studied, and whether that is unfair to
> particular groups of people or just a matter of where the money went. For the
> unstudied ones, a good guess at *how* they are broken, borrowed from laboratory
> work on a cousin — and only if the borrowing passes a test we set first. And a
> clean, careful "no, this does not work" about guessing function from shape, so
> that nobody else wastes a year on it.

---

## 10. What would make this experiment wrong

Recorded so that the failure modes are the author's, not a reviewer's:

- **Residue numbering is off by a constant.** Every predictor score would be
  computed at the wrong position, and the result would be confident and wrong.
  AD-12 makes this halt the analysis rather than pass silently.
- **The ancestry index measures sequencing budgets.** Handled by AD-4 and by
  Gate 5's pre-named outcome, but if the covariates and the index are nearly
  collinear, the test has no power and must be reported as uninformative rather
  than null.
- **The CYP2C9 transfer is invalid at ~50% identity.** Handled by Gate 8 and by
  Arm 3's internal validation, either of which can stop the arm.
- **CPIC function assignments are themselves partly predictor-derived.** If any
  "assigned" function traces back to in-silico evidence rather than laboratory or
  clinical data, Gate 6 is partly circular. The `strength` and `citations` fields
  are reported per allele so a reader can judge this, and any allele whose
  assignment rests on computational evidence alone is **flagged in the results
  table**.
- **Gate 7 is underpowered.** Likely, given how few CYP2D6 substitutions will
  survive mapping, measurement and SET B membership. The small-cell rule in Gate
  7 forces descriptive reporting instead of a misleading p-value.

---


Committed alongside it, so that every number quoted here is auditable:
`data/cohort_003.json`, `data/cohort_003.md`, `scripts/step0_7_build_cohort.py`,
and the setup verification outputs in `data/`.

Nothing in this file may be changed after that commit. Corrections, if any are
needed, are made by adding a dated amendment below this line — never by editing
what is above it.

**Signed:** Ebenezer S. Kunehepon, 2026-12-06

### Amendments

*(none)*
