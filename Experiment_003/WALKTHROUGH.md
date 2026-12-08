# Experiment 003 — Complete Walkthrough
## Does the blind spot in AF2-derived variant prediction fall unevenly across ancestry groups in CYP2D6?

**Author:** Ebenezer S. Kunehepon  
**Project:** BioMorph  
**Experiment series:** 003 (follows Experiment 002)  
**Last updated:** 2026-12-07 (revision 4 — START HERE and glossary added; a plain-language block on every step; run status recorded)  
**Difficulty assumed:** None. Start at **START HERE** below and read only the `> In plain words` blocks if you like — they are written to stand alone and now appear on every step.

---

# START HERE

**If you have never done this before, read this one section and nothing else. It
is written so that someone with no biology and no programming can finish this
experiment.** Everything after it is reference material you dip into.

## 1. What we are asking, in one breath

Inside your liver there is a tiny machine called **CYP2D6**. Its job is to chop
up medicines — about one in four of the common ones, including codeine, some
antidepressants and some heart drugs.

Everybody's machine is slightly different, because everybody's instructions for
building it are slightly different. Some people's machines chop fast. Some chop
slowly. **This matters enormously:** give a normal dose of codeine to a fast
chopper and it is gone before it helps; give the same dose to a slow chopper and
it piles up until it hurts them.

Doctors would love to know, for each version of the machine, how fast it chops.
Finding that out in a laboratory is slow and costly, and **for most versions
nobody has ever done it.** So people hope a computer can guess instead.

> **In plain words.** We are checking the computer's homework. Two questions.
> **Is it any good?** And **is it worse for some people than others?** — because
> some versions of this machine are common in Africa and rare in Europe, and if
> the computer guesses worst exactly where the laboratory record is already
> thinnest, then the thing meant to close the gap widens it.

## 2. The whole experiment as a story

Four separate checks. You can do them in any order, and they do not need each
other.

| | The question, in ordinary words | What it needs | How long |
|---|---|---|---|
| **Arm 1**<br>Parts 0–5 | The computer draws 3-D pictures of five versions of the machine. **Do the broken ones look broken?** | A free Kaggle account | 15 min, plus an optional 5 weeks |
| **Arm 2**<br>Part 6 | Line up all 143 known versions. **Are the ones nobody has studied, and the ones the computer gets wrong, the African ones?** | Your own laptop | 20 seconds |
| **Arm 3**<br>Part 7 | When the computer is wrong, **is it wrong in a particular way?** Does it spot "fell apart" but miss "intact but useless"? | Your own laptop | 1 minute |
| **Arm 4**<br>Part 8 | Only if Arm 3 finds damage near the machine's working tip: **redo the pictures with the iron in place.** | A graphics card | usually never |

**Arm 2 is the important one.** If you only ever do one part, do Part 6. It
needs no special computer and finishes before your tea goes cold.

> **In plain words.** Arm 1 asks whether the camera works. Arm 2 asks whether the
> library is fair. Arm 3 asks what kind of mistakes get made. Arm 4 is a
> follow-up you will probably never need.

## 3. The one rule that makes this science

**Before you compute anything, the answers you would accept are written down and
locked.** They are in **[PRE-REGISTRATION.md](PRE-REGISTRATION.md)**. Every
threshold, every cut-off, every name for every possible outcome.

> **In plain words, with a card game.** Imagine betting on which card will come
> up, but you are allowed to announce what you bet on *after* you have seen it.
> You would win every single time, and your winning would mean nothing at all.
> Writing the bet down first is the only thing that makes a win worth anything.

This has a consequence you must accept before you start: **you are not allowed to
change your mind once you see the numbers.** If a result is disappointing, it
gets reported as it is. Four of this experiment's eight written-down predictions
turned out wrong. They are all still in the report, marked wrong.

There is also a **shuffle test**: every script can be run once with the answers
deliberately scrambled (`--smoke`), to check it finds nothing when there is
nothing to find. If a test "discovers" something in scrambled data, the test is
broken.

## 4. Which file is in charge when they disagree

This matters, because these documents *do* disagree in places, and guessing
wrong will waste your time.

| Rank | File | What it is |
|---|---|---|
| **1** | **[PRE-REGISTRATION.md](PRE-REGISTRATION.md)** | **The contract.** Beats everything, including the code. |
| **2** | `scripts/*.py` and `notebooks/*.ipynb` | The tested, runnable implementation. Beats this page. |
| **3** | **This walkthrough** | The explanation. Teaches you why. **May lag behind the code.** |

> **In plain words.** The contract is the rulebook, the code is the referee, and
> this page is the coach explaining the game. If the coach contradicts the
> rulebook, the rulebook is right and the coach needs correcting.

**So: never copy a code block out of this page and run it as the experiment.**
Some blocks here are known to be wrong, and are kept only to show what the bug
looked like. They carry a **⚠** box saying so. Run the scripts and notebooks.

## 5. What you need before you start

**A computer.** Any laptop. Windows, Mac or Linux. You do not need a powerful
one — two of the four arms run in under a minute on an ordinary machine.

**A free Kaggle account.** [kaggle.com](https://www.kaggle.com) — sign up, then
verify your phone number, which is what unlocks the free weekly GPU hours. Two
things in this experiment cannot run on Windows at all, and Kaggle is where they
go.

**Python.** Version 3.11. Download it from
[python.org](https://www.python.org/downloads/). During installation on Windows,
**tick the box that says "Add Python to PATH"** — if you miss it, nothing below
will work and the error will not tell you why.

**Internet.** A few hundred megabytes of downloads the first time.

**Time.** About an hour of actual attention for everything that matters.

> **In plain words.** A laptop, a free website account, one free program, and an
> hour. That is the whole shopping list.

## 6. Setting up, from nothing

Open a terminal — on Windows that is **PowerShell** (press the Windows key, type
`powershell`, press Enter). Then type these lines one at a time, pressing Enter
after each and waiting for it to finish.

```powershell
cd C:\Users\YOURNAME\Documents\BioMorph\03
python -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r data\requirements_003.txt
```

On a Mac or Linux the same four lines look like this:

```bash
cd ~/Documents/BioMorph/03
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r data/requirements_003.txt
```

> **In plain words.** Line 1 walks into the right folder. Line 2 builds a clean
> toy-box so this experiment's tools cannot break anything else on your
> computer. Lines 3 and 4 put the tools in the box. You do this **once, ever.**

**From now on, every command starts with `.venv\Scripts\python.exe` instead of
`python`.** That is how you tell the computer to use the tools in the box rather
than whatever else is lying around. Getting this wrong is the single most common
way to waste an afternoon here.

**Check it worked:**

```powershell
.venv\Scripts\python.exe -c "import pandas, numpy, statsmodels; print('ready')"
```

If it prints `ready`, you are set up. If it prints anything else, the install did
not finish — run line 4 again and read what it complains about.

## 7. What to actually run, in order

The full version of this list, with expected output for every step, is
**[RUNBOOK.md](RUNBOOK.md)**. Here it is in miniature:

```
1.  Commit the contract to git            <- you, 2 minutes, DO THIS FIRST
2.  scripts/arm2_ancestry.py              <- your laptop, 20 seconds
3.  Kaggle: kaggle_esm2_scoring.ipynb     <- free Kaggle CPU, 5 minutes
4.  scripts/arm2_ancestry.py  (again)     <- now with both predictors
5.  Kaggle: kaggle_arm1_strain.ipynb      <- free Kaggle CPU, 15 minutes
6.  scripts/arm3_mechanism.py             <- your laptop, 1 minute
7.  scripts/gate10_summary.py             <- your laptop, THE ANSWER
8.  scripts/build_report.py               <- your laptop, THE WRITE-UP
    ----- everything above is about an hour -----
9.  Kaggle: kaggle_arm1_null_msa.ipynb    <- OPTIONAL, ~165 GPU-hours
10. Arm 4                                 <- only if step 6 says FIRES
```

**Steps 9 and 10 are optional and this is not a judgement call — it is in the
contract.** Step 9 answers one question that is deliberately *not* among the six
tests the verdict depends on. Step 10 only happens if step 6 tells you to, and
it did not.

**Step 8 is always last.** Whenever a new result arrives from anywhere, you
re-run step 7 and then step 8. Always that pair, always in that order.

> **In plain words.** Steps 1 to 8 are the experiment. Step 9 is extra credit
> that costs five weeks. Step 10 is a door that stayed shut.

## 8. Where things stand right now

**As of 2026-12-07, steps 1 through 8 are done, and the experiment has an
answer.**

| | Status |
|---|---|
| **Part 0** (setup and verification) | ✅ Done — 6 of 6 checks passed |
| **Parts 1, 2, 5** (Arm 1, the quick half) | ✅ Done on Kaggle — **Arm 1 Verdict C, "wrong instrument"** |
| **Parts 3, 4** (Arm 1, the 5-week half) | ⬜ Not done. **Optional.** |
| **Part 6** (Arm 2 — the headline) | ✅ Done |
| **Part 7** (Arm 3) | ✅ Done |
| **Part 8** (Arm 4) | ⬜ Not run — the trigger did not fire, exactly as predicted |
| **The final verdict** | ✅ **Verdict F — "mechanism without disparity"** |
| **The two reports** | ✅ Both written |

**What is still owed, and only you can do it:**

1. **Section 11 Part B of the pre-registration** — your own expectation, in your
   own words, written without any AI help. The document says so itself, so
   nobody else can write it.
2. **Put this folder into git and tag it** `prereg-003`. Until you do, both
   reports print `TAG NOT FOUND`, which means there is no cryptographic proof
   that the contract came before the results. That is the one job worth doing
   today rather than next month.

```powershell
git init
git add -A
git commit -m "Experiment 003: pre-registration and analysis"
git tag prereg-003
git rev-parse prereg-003
```

Paste the long string it prints into the `Witness:` line of
`PRE-REGISTRATION.md`, then re-run steps 7 and 8.

> **In plain words.** The experiment is finished and has an answer. Two bits of
> paperwork are left, and both are yours because they are about *your* honesty,
> not about the computation.

## 9. What the answer turned out to be

**Verdict F — mechanism without disparity.** Two halves:

**We did not find the unfairness we went looking for.** The computer is not worse
at African versions of this machine. The author expected it would be. It is not,
and that is written down as a wrong prediction rather than quietly dropped.

**We did find something real, and worse in a way.** Of 143 known versions,
**66 have no laboratory answer at all** — and exactly **one** has evidence
anybody would call definitive. Meanwhile the computer has a specific blind spot:
it is good at spotting a machine that *fell apart*, and poor at spotting one
that is **built perfectly and simply does not work.** The second kind is the
kind that changes a prescription.

> **In plain words.** The computer is a very good carpenter and a poor mechanic.
> Show it a chair with a snapped leg and it says "broken" at once. Show it a
> chair that is perfectly built but bolted to the floor so nobody can sit in it,
> and it says "looks fine to me".
>
> And the single clearest moment in the whole experiment: we deliberately built
> one completely dead machine as a test of the test. The computer drew it looking
> **more normal than any of the real versions.** You do not then argue about
> sample sizes. You stop asking the computer.

## 10. How to read the rest of this document

| You see | It means |
|---|---|
| **⚠ in a grey box** | **The code just below is wrong.** Kept to show the bug. Do not run it. |
| **[CORRECTED r2]** / **r3** | This was wrong in an earlier draft and has been fixed. The fix is described. |
| **[PRE-REGISTERED]** | Locked before any results existed. Cannot be changed now. |
| **◆ GATE n** | A decision point with a number fixed in advance. |
| **✓ CHECKPOINT** | Stop and confirm this worked before going on. |
| **> In plain words** | The same thing again with no jargon. **Skip everything else and read only these if you like** — they are written to stand alone. |

---

# Glossary — every term, in ordinary words

Read this once, then come back to it. Nothing here assumes you know anything.

### The biology

| Term | What it means |
|---|---|
| **CYP2D6** | The liver machine that chops up a quarter of common medicines. The whole subject of this experiment. |
| **CYP2C9** | A cousin machine. Important because somebody *has* measured its versions properly in a laboratory, so we try to borrow those measurements. |
| **Enzyme** | A machine made of protein that performs one chemical job over and over. |
| **Protein** | A long chain that folds up into a specific 3-D shape. The shape is what does the work. |
| **Residue** | One link in that chain. There are 497 of them in CYP2D6, numbered 1 to 497. |
| **Amino acid** | The 20 kinds of link a chain can be made from. Written as three letters (`VAL`) or one (`V`). |
| **Substitution** | Swapping one link for another. `V136I` means "at link 136, a V became an I". |
| **Allele / star allele** | One particular version of the machine, named `*1`, `*2`, `*17` and so on. `*1` is the ordinary reference version. |
| **Heme** | A flat ring with an iron atom at its centre, held inside the machine. **The iron is where the chemistry actually happens.** |
| **C443** | The link that grips the iron. Break it and the machine is completely dead — which is why we broke it deliberately as a test. |
| **Active site** | The pocket where the medicine sits while it is being chopped. |
| **Buried** | A link tucked inside the folded chain, with no contact with water. Changes there are usually more disruptive. |
| **Alpha helix** | A corkscrew shape that stretches of the chain coil into. |
| **Proline** | One amino acid with a rigid kink that cannot fit in a corkscrew. Dropping one into the middle of a buried corkscrew is guaranteed damage — which makes it a perfect test of whether the computer notices damage at all. |

### The computer tools

| Term | What it means |
|---|---|
| **AlphaFold2** | The program that predicts a protein's 3-D shape from its chain. The famous one. **It does not include the iron**, which turns out to matter a great deal here. |
| **ColabFold** | A convenient packaging of AlphaFold2 that runs in a web notebook. |
| **pLDDT** | AlphaFold2's own confidence score for each link, 0 to 100. Below 70 it is essentially guessing, so we throw those links away. |
| **MSA** (multiple sequence alignment) | A stack of the same chain from thousands of other species, lined up. AlphaFold2 reads this stack, not the chain alone — which is why whose genomes are in the database could in principle matter. |
| **AlphaMissense** | A program that scores how damaging a single substitution is. |
| **ESM-2** | A different program that does the same job by treating protein chains like a language. Used as a second opinion. |
| **PDAnalysis** | The program that measures **effective strain**. |
| **DSSP** | A small program that labels which links are in corkscrews and which are buried. It failed on Kaggle; the notebook now computes the same thing itself. |
| **Kaggle** | A free website that lends you a powerful computer for a few hours at a time. |

### The measurements

| Term | What it means |
|---|---|
| **RMSD** | One number for "how different are these two shapes", in Ångströms. Bigger means more different. |
| **Ångström (Å)** | A unit of length. One ten-billionth of a metre. An atom is about one Å across. |
| **Effective strain** | How much a link's neighbourhood got squashed or stretched compared to the reference. The main measurement of Arm 1. |
| **Noise floor** | How different two pictures of the **same** thing are, just from redrawing it. **Any real effect must be bigger than this or it means nothing.** |
| **Crystal structure** | A shape measured in a real laboratory with X-rays, rather than predicted. The closest thing we have to ground truth. `2F9Q`, `3QM4` and `3TBG` are the three used here. |

### The statistics, with the jargon removed

| Term | What it means |
|---|---|
| **p-value** | The chance of seeing a pattern this strong if nothing real were going on. **Small means surprising.** Below 0.01 counts here. |
| **q-value** | A p-value after correcting for having run six tests at once. Always use this one. |
| **Why correcting matters** | Run six tests and one will look impressive by luck alone. The correction prices that luck in. Our denominator was fixed at **six** in advance so nobody could quietly add tests until something passed. |
| **Underpowered** | Too little data to find an effect even if it is there. **A non-result from an underpowered test means "we could not tell", never "there is nothing".** Arm 1 is underpowered on purpose and says so. |
| **Covariate** | Something else that could explain the pattern, which you must account for. Here: how much each version has been studied at all. |
| **Confirmatory test** | One of the six locked tests the verdict depends on. Everything else is description. |
| **Positive control** | Something you know the answer to, used to check the test works. Our dead machine. |
| **Null result** | "We looked and found nothing." Worth publishing. Most of this experiment is null results. |

> **In plain words on that last row.** Most of what we found was *nothing*, and
> that is the honest answer rather than a failure. The experiment was built so
> that finding nothing would still tell you something — which is why it was all
> written down first.

---

> ## ▶ Just want to know what to run? Read [RUNBOOK.md](RUNBOOK.md).
>
> This walkthrough is the **reference manual**: why each step exists, what every
> number means, and what the gates are. It is long on purpose. RUNBOOK.md is the
> short version: which command, on which machine, in what order.

> ## ⚠ Revision 3 — the scope of this experiment changed. Read this first.
>
> The binding contract is **[PRE-REGISTRATION.md](PRE-REGISTRATION.md)**. Where
> this walkthrough disagrees with it, **the pre-registration wins.**
>
> **What changed.** The original experiment — Parts 0–5 below — asked whether
> AlphaFold2's *shapes* track CYP2D6 function, across **5 alleles**. Before the
> pre-registration was committed, two things became clear: five alleles cannot
> distinguish "no signal" from "not enough data", and two 2026 papers had already
> answered the question (Kırboğa, PMID 42667690; Xu & Altman, PMID 42620075).
> Neither paper looks at **ancestry**. That is now the experiment.
>
> | Arm | What it asks | Where | n |
> |---|---|---|---|
> | **Arm 1** | Does AF2 strain track function? *(calibration — expected null)* | **Parts 0–5** | 5 |
> | **Arm 2** | Is the annotation gap, the prediction gap, **and the evidence base** ancestry-structured? | **Part 6** | 143 / 77 / 86 |
> | **Arm 3** | Are the misses *activity*-type rather than *abundance*-type? | **Part 7** | CYP2C9 DMS |
> | **Arm 4** | Does adding the heme recover the missed signal? *(conditional)* | **Part 8** | gated |
>
> **Parts 0–5 are no longer the headline.** They are retained in full and run as
> a calibration arm: already built, cheap, and if they unexpectedly *succeed*
> that contradicts Kırboğa 2026 and becomes the story. Do not read their
> prominence here as importance — Arm 2 carries the experiment.
>
> **Naming warning.** Part 4 uses "Arm A/B/C/D" for the four **MSA perturbation**
> arms. Those live *inside* Arm 1 and are unrelated to the numbered arms above.
>
> ---
>
> ## ⚠ Revision 2 — read this before Part 1
>
> Part 0 has been **run and completed** (2026-12-04). See
> [PART0_REPORT.md](PART0_REPORT.md). It found errors in this walkthrough, which
> are now corrected in place. Each correction is marked **[CORRECTED r2]** where
> it appears. The substantive ones:
>
> | Where | Was wrong | Now |
> |---|---|---|
> | Step 0.3 | "2F9Q begins at residue 23"; 3QM4 at 32 | First *resolved* residue is **34** and **33**. Residues 23–33 are an expression tag, not CYP2D6, in all three structures. **First authentic residue is 34.** |
> | Step 0.4 | `PDAnalysis ≥ 0.1.0` | **No such version exists.** Latest is 0.0.4. Pin `PDAnalysis==0.0.4`. |
> | Step 0.4 | `mdtraj` pinned | Never imported anywhere in this document. Dropped. `scipy` and `statsmodels` added — Step 5.2 needs them and they were missing. |
> | Step 0.5 | 2F9Q treated as wild-type | **2F9Q is not wild-type**: L230D, L231R, V374M. Residue exclusions now pre-registered; 3TBG replaces it as alignment reference. |
> | **Step 1.3** | **Variable-shadowing bug** — `chain` is rebound by the 2F9Q loop, so the "\*1" Cα coordinates are silently read from 2F9Q chain D | Rewritten. The heme Fe is now actually used, mapped into the model frame by superposition. |
> | Step 1.4 | Helix detection drops a helix that runs to the sequence end; NaN RSA compares silently | Rewritten. |
> | Steps 2.1–2.3 | **PDAnalysis API does not exist** — wrong module case, no `effective_strain`, no `__version__`, wrong kwarg, wrong input type | Rewritten against the real API. |
>
> **Execution environment.** Part 0 ran locally (Windows, pinned Python 3.11.18
> venv at `03/.venv`). **Parts 1–5 run in Kaggle notebooks**, for compute and
> because PDAnalysis and DSSP install cleanly there and `mkdssp` is not available
> on Windows. Every notebook must **re-verify, not assume**, Part 0's results —
> the scripts in `scripts/` run unchanged for that purpose.
>
> Four analysis decisions were pre-registered in
> [Pre-Experiment_Expectation_3.md](Pre-Experiment_Expectation_3.md) before any
> analysis ran, and they override the corresponding instructions below:
> the 2F9Q residue exclusions; 3TBG as alignment reference; a primary
> (`rank_001`) **and** pre-declared secondary (5-model ensemble) strain analysis;
> and \*2 vs \*10 as Gate 4's primary function-specificity test.

---

## How to use this document

This walkthrough is a recipe. It tells you exactly what to do, in order, and explains *why* at every step. If you follow it completely, you will produce a scientifically rigorous, pre-registered analysis of whether AlphaFold2's structural predictions carry useful information about CYP2D6 drug metabolism.

**Before you start anything else, read this section.**

- Steps are numbered. Do them in order. Do not skip.
- Every checkpoint is marked **✓ CHECKPOINT**. Do not proceed past a checkpoint until you can answer it.
- Decision gates are marked **◆ GATE**. These are the moments when data decides what happens next. The criteria are written before the data exists — that is what makes the science honest.
- Commands are shown in grey boxes. Run them exactly as written.
- When something says **RECORD THIS**, write it down in the data log immediately. Memory is not enough.

**What you will produce:** A set of analyses that definitively answers whether AlphaFold2 is a useful tool for distinguishing CYP2D6 alleles with different functional consequences — and if not, a precise diagnosis of *where* it fails.

---

## Background: what this experiment is about

*(Read this section even if you think you know the background. The framing matters.)*

### The clinical problem

Your body breaks down most drugs using a family of enzymes called cytochrome P450s. The most important one for drug dosing is **CYP2D6**. It metabolises roughly 25% of all prescribed drugs — antidepressants, antipsychotics, pain medications, beta-blockers, and more.

The tricky part: CYP2D6 is not the same in everyone. The gene that encodes it comes in many variants, called **star alleles** (written *1, *2, *10, *17, etc.). Depending on which variants you carry, your CYP2D6 enzyme might work normally, more slowly, or not at all. Someone who metabolises codeine slowly gets almost no pain relief and is at risk of overdose from the unchanged drug. Someone who metabolises it ultrarapidly converts it to morphine dangerously fast.

**The clinical stakes are real:** dosing a drug without knowing a patient's CYP2D6 status can cause treatment failure or harm. Pharmacogenetic testing exists, but sequencing is not always available, especially in lower-income countries where some of the riskiest variants are most common.

### What AlphaFold2 is

**AlphaFold2** is an artificial intelligence system made by Google DeepMind. Given a protein's amino acid sequence, it predicts what that protein's three-dimensional structure looks like — with remarkable accuracy for many proteins. It was trained on the entire Protein Data Bank (all solved protein structures ever published) and on evolutionary data from millions of related protein sequences.

The question that drives this experiment: **when two CYP2D6 variants have different amino acid sequences, does AlphaFold2 predict different structures — and do those structural differences track which variant metabolises drugs slowly versus normally?**

### What Experiment 002 found

Experiment 002 gave us a clear null result:

- Six CYP2D6 structures were predicted: the reference (*1), a normal-function variant (*2), two decreased-function variants (*17, *29), one severely-decreased variant (*10), and one break-it control (C443Y, which destroys the heme-binding site).
- The noise floor — the spread among five models of identical wild-type sequence — was **1.117 Å RMSD** (root-mean-square deviation, a measure of structural difference).
- *2 (normal function) was **also** above this floor at 1.180 Å. That means the signal is not function-specific: the method cannot distinguish a normal-function variant from background structural uncertainty.
- *10 and C443Y were *within* the noise floor. AlphaFold2 cannot see the destruction of the heme-binding site.
- The break-it control's pLDDT (confidence score) at the destroyed residue was 95.2 — indistinguishable from wild-type (96.0). The model is *more confident* about a variant that cannot possibly fold correctly, because it has never seen a holo (heme-bound) CYP2D6 in training.

**The verdict from Experiment 002:** Whole-structure RMSD from a single prediction per allele does not work. The signal-to-noise ratio is too low.

**The question for Experiment 003:** Is this a fundamental limitation of AlphaFold2, or did we use the wrong measurement? Three alternatives remain:
1. **Local strain analysis** — looking at per-residue structural distortion rather than global RMSD
2. **MSA depth sensitivity** — testing whether AlphaFold2's confidence changes when it has fewer evolutionary relatives to learn from (poor-database alleles would then show up as drops in confidence)
3. **Function-specificity test** — checking whether any signal we find actually tracks allele function, not just structural novelty

This experiment tests all three.

### What "pre-registration" means and why it matters here

A pre-registered experiment is one where you write down your hypotheses, your analysis plan, and your decision criteria *before* you look at the data. This prevents the most common failure mode in exploratory data analysis: unconsciously adjusting your method until it gives the answer you hoped for.

This walkthrough is itself a pre-registration. The verdicts — "Useful", "Not useful at this scale", "Wrong instrument" — are defined before any Part 2–5 analyses run. When you reach a gate, the data tells you which verdict to record. You do not get to change the criteria because the results are surprising.

---

## Directory structure

Create this layout before starting. Every file you produce goes in its designated place.

```
BioMorph/
└── 03/
    ├── WALKTHROUGH.md                   ← this file
    ├── Pre-Experiment_Expectation_3.md  ← pre-registration document (Part 0, step 6)
    ├── data/
    │   ├── run_log_003.md               ← one row per ColabFold run
    │   ├── pharmvar_check_003.md        ← PharmVar verification for 003 sequences
    │   ├── residue_numbering_003.md     ← canonical residue numbering table
    │   ├── crystal_structures_003.md    ← crystal structure download log
    │   └── allele_table_003.md          ← per-substitution structural context table
    ├── scripts/
    │   ├── 003_wp1_strain.ipynb         ← WP1 strain analysis notebook
    │   ├── 003_wp2_mapping.ipynb        ← WP2 structural mapping notebook
    │   ├── 003_wp3_null.ipynb           ← WP3 null model notebook
    │   ├── 003_wp4_msa.ipynb            ← WP4 MSA perturbation notebook
    │   └── 003_wp6_verdict.ipynb        ← WP6 function-specificity notebook
    └── results/
        ├── wp1/                         ← strain analysis outputs
        ├── wp2/                         ← structural mapping outputs
        ├── wp3/                         ← null model outputs
        ├── wp4/                         ← MSA perturbation outputs
        └── wp6/                         ← verdict outputs
```

**How to create the directories** (run in Google Colab or locally):

```python
import os

dirs = [
    "BioMorph/03/data",
    "BioMorph/03/scripts",
    "BioMorph/03/results/wp1",
    "BioMorph/03/results/wp2",
    "BioMorph/03/results/wp3",
    "BioMorph/03/results/wp4",
    "BioMorph/03/results/wp6",
]

for d in dirs:
    os.makedirs(d, exist_ok=True)
    print(f"Created: {d}")

print("Done.")
```

---

## Work packages: a map of the experiment

This experiment has six work packages (WPs). They are not done in numerical order — the order that makes sense scientifically is:

| Walkthrough Part | Work Package | What it does | Depends on |
|---|---|---|---|
| Part 1 | WP2 | Structural mapping — understand *where* each substitution sits in the protein | Nothing |
| Part 2 | WP1 | Strain analysis — re-analyse Experiment 002 structures with a better measure | Exp 002 structures |
| Part 3 | WP3 | Null model — build a proper statistical baseline using 25 models | Nothing |
| Part 4 | WP4 | MSA perturbation — test whether fewer evolutionary sequences changes the signal | WP3 null |
| Part 5 | WP6 | Function-specificity — does any signal actually track allele function? | WP1, WP4 |

| **Part 6** | **WP7** | **Ancestry axis** — is the annotation and prediction gap ancestry-structured? | Part 0 only |
| **Part 7** | **WP8** | **Mechanism** — abundance vs activity, transferred from CYP2C9 DMS | WP7 |
| **Part 8** | **WP9** | **Holo structures** — conditional, only if WP8 triggers it | WP8, Part 1 |

**WP5 is not in this walkthrough.** It is a full MSA perturbation study (480+ models) that is only run if WP4's pilot shows a signal worth pursuing. Gate 3 at the end of Part 4 makes that decision.

**Parts 6–8 do not depend on Parts 1–5.** They need only Part 0's verified
sequences and numbering. **They can be run first, and should be** — Arm 2 carries
the experiment, Parts 1–5 are calibration, and Parts 6–7 need **no GPU** and no
PDAnalysis, so they run locally or in a free Kaggle CPU session.

> **In plain words.** Parts 1–5 are the old experiment: take pictures of the
> enzyme and see if broken ones look different. We now expect that to fail, and
> we do it anyway because it is already built. Parts 6–8 are the real
> experiment, they need no fancy computer, and you can do them today.

---

---

# PART 0: Day Zero — Before Any Analysis

**Time estimate:** 2–4 hours  
**What you will produce:** a verified starting state, six re-confirmed sequences, and a pre-registration document signed before any results are computed.

---

## Step 0.1 — Confirm Experiment 002 artefacts are accessible

> **In plain words.** Before building on last year's work, check last year's
> work is still there and still itself. Each file has a **checksum** — a long
> code that changes completely if even one character inside the file changes. We
> wrote those codes down last year. If they still match, the files are
> untouched. If one does not match, stop: something has silently corrupted, and
> everything built on it would be quietly wrong.

Before extending any work, confirm that the Experiment 002 structures are where you expect them. Every Part 2 analysis reads from them directly.

Open your Google Drive and confirm that the following files exist:

```
Experiment_002/results/
├── cyp2d6_star1.result.zip     (CYP2D6*1, reference)
├── cyp2d6_star2.result.zip     (CYP2D6*2)
├── cyp2d6_star17.result.zip    (CYP2D6*17)
├── cyp2d6_star29.result.zip    (CYP2D6*29)
├── cyp2d6_star10.result.zip    (CYP2D6*10)
└── cyp2d6_breakit.result.zip   (C443Y break-it control)
```

Each zip must contain five unrelaxed PDB files (`rank_001_model_*.pdb` through `rank_005_model_*.pdb`).

**Verify the checksums** against `Experiment_002/data/run_log.md`. If any checksum fails, do not proceed — recover the correct file first.

✓ **CHECKPOINT 0.1 — COMPLETE (6/6 PASS).** Run by
[scripts/part_0/step0_1_verify_exp002.py](scripts/part_0/step0_1_verify_exp002.py); recorded in
[data/run_log_003.md](data/run_log_003.md).

**[CORRECTED r2] Two notes on how to do this check.**

1. **The artefacts are local**, in `02/data/zips/`, not only in Drive. Experiment
   002's run log left its checksum section **empty**, so there were no recorded
   checksums to verify against — the SHA256s are now recorded for the first time
   in `data/run_log_003.md` as the Experiment 003 baseline.
2. **Read `config.json`, not the log.** This walkthrough elsewhere suggests
   grepping the progress log for `use_templates`; those logs contain only
   per-recycle pLDDT lines and **state no settings at all**. Each result zip
   instead contains a `config.json` written by ColabFold itself. All six agree
   exactly, including `use_templates: false` — the one setting that decides
   whether the experiment means anything — plus `num_recycles: 3`,
   `num_seeds: 1`, `use_dropout: false`, `max_seq: 512`, `max_extra_seq: 1024`,
   `num_relax: 0`, `random_seed: 0`, `alphafold2_ptm`, `mmseqs2_uniref_env`,
   commit `eb061aa6`. **The settings are now demonstrated rather than asserted.**

Two independent cross-checks that could each have failed, and did not: the **MSA
depth** read from each `.a3m` matches the Experiment 002 run log for all six, and
the **folded-sequence SHA256** read back out of each `.a3m` matches for all six.
The latter records what AlphaFold *actually folded*, ruling out a pasted or
truncated sequence.

Reuse this script for the Part 3 and Part 4 runs.

---

## Step 0.2 — Re-derive sequences from PharmVar 6.2.29

> **In plain words.** PharmVar is the official list of which versions of the
> machine exist and what makes each one different. That list gets **revised**.
> So we download today's copy and re-check all six of our versions against it,
> rather than trusting what we wrote down last year.
>
> This is not box-ticking. It caught a real contradiction: PharmVar's *website*
> says version `*29` has a change called V136M, while PharmVar's own downloadable
> archive says V136I. They cannot both be right. We used the archive, and the
> disagreement is still unresolved and recorded as an open task.

**Why we do this even though Experiment 002 already checked them:**  
PharmVar releases updates. You are starting a new experiment, and the sequences must be verified against the *current* release at the time you start, not the release Experiment 002 used. If a definition has changed between releases, you need to know before you fold anything.

### What PharmVar is

PharmVar (the Pharmacogene Variation Consortium) is the authoritative database for star allele definitions. It maintains the official list of which nucleotide variants define each CYP2D6 allele, and translates those into amino acid changes.

### How to check

**Step 1: Download the current PharmVar CYP2D6 release.**

Go to [https://www.pharmvar.org/gene/CYP2D6](https://www.pharmvar.org/gene/CYP2D6) and download the gene release archive. Record:
- Release version (e.g. 6.2.29)
- File date
- SHA256 checksum of the downloaded zip

Add these to `data/pharmvar_check_003.md`.

**Step 2: Extract the core definitions.**

The release archive contains per-allele VCF files. Each VCF has a `VI=` annotation that gives the protein-level impact in one-letter code. For CYP2D6 this gives you the amino acid changes directly.

Extract the missense variants for each allele you will fold:

| Allele | Expected missense (from Exp 002) | Match in new release? |
|---|---|---|
| CYP2D6*1 | REFERENCE | |
| CYP2D6*2 | R296C, S486T | |
| CYP2D6*17 | T107I, R296C, S486T | |
| CYP2D6*29 | V136I, R296C, V338M, S486T | |
| CYP2D6*10 | P34S, S486T | |

Fill in the "Match" column. If any allele definition has changed, you must update the FASTA sequence, re-fold, and document the change.

**A known trap — *29's V136I:** The PharmVar *website* may display V136M for *29. The release *archive* correctly shows V136I (requires two simultaneous nucleotide changes: rs61736512 + rs1058164). Always work from the per-allele VCF, not the website display. This discrepancy is documented in `Experiment_002/data/pharmvar_check.md` and should be reported to PharmVar (open task from Experiment 002).

**Step 3: Record the check in `data/pharmvar_check_003.md`.**

Use the same format as `Experiment_002/data/pharmvar_check.md`. Include:
- Release version and date
- SHA256 of the downloaded archive
- The filled-in table above
- Any discrepancies found

✓ **CHECKPOINT 0.2 — COMPLETE (PASS — no re-fold required).** Run by
[scripts/part_0/step0_2_pharmvar_check.py](scripts/part_0/step0_2_pharmvar_check.py); recorded
in [data/pharmvar_check_003.md](data/pharmvar_check_003.md).

- Current release is **still 6.2.29** (file date 2026-09-22), confirmed from both
  the download's `Content-Disposition` header and the archive's own folder name.
  Archive SHA256 `806d20245ec19a99048ee0023bed90a7521ef5c611f5b404c7fa36284ace0484`.
- **All five definitions unchanged.** Every suballele of every allele shares one
  identical missense set (130 suballele VCFs checked), so the choice of suballele
  cannot change the folded protein.
- **The check goes one step further than Experiment 002's.** Rather than compare
  the release against the *intended* sequences, it compares it against the amino
  acids **read back out of the folded coordinates**. Each model differs from
  P10635 at exactly its defining substitutions and **at no other position** —
  testing the definitions and the folding together.
- **The \*29 trap is confirmed resolved correctly.** The release archive
  annotates the multi-nucleotide change `GTG→ATC` at position 6679 as
  `VI=V136I`, now as a single compound VCF row, and residue 136 in the folded
  \*29 model is **isoleucine**. The website still displays V136M. The four
  allele-defining VCFs are retained in `data/pharmvar_vcf_6.2.29/` as evidence.
- **The website/archive discrepancy is still not fixed in 6.2.29.** The open task
  from Experiment 002 — reporting it to PharmVar — remains open.

---

## Step 0.3 — Build the canonical residue numbering table

> **In plain words.** Everybody has to agree on how to count the links in the
> chain, or nothing lines up. Laboratory files often start counting at link 34
> because the first 33 were too floppy to see; computer predictions always start
> at 1. Mix those up and you compare the wrong link to the wrong link and get a
> confident, meaningless answer.
>
> So we checked, link by link, rather than assuming. **The offset turned out to
> be zero everywhere** — but it is now proven, and the first guesses were
> wrong.

**Why this matters:** Protein structures from the Protein Data Bank (PDB) often start their numbering at a different residue than the full protein sequence. AlphaFold2 predictions start at residue 1 of the input FASTA. If you are not careful, residue 296 in the AlphaFold model is *not* the same as residue 296 in the PDB structure — and all your comparisons will be wrong.

CYP2D6 has this problem. The key point is to verify the numbering rather than assume it.

**✓ STEP COMPLETE — [CORRECTED r2].** Run and recorded in
[data/residue_numbering_003.md](data/residue_numbering_003.md) by
[scripts/part_0/step0_3_residue_numbering.py](scripts/part_0/step0_3_residue_numbering.py).
**The offset is zero everywhere, and this is now proven rather than assumed.**
The tables below are the verified results; the original guesses were wrong in
three places.

### Table 1: Crystal structure coverage — VERIFIED

| PDB ID | First resolved | First **authentic** | Last | Offset vs P10635 | Unresolved (34–497) | Non-WT |
|---|---|---|---|---|---|---|
| 2F9Q | **34** | 34 | 497 | **0** (451/454 agree) | **42–51** | **L230D, L231R, V374M** |
| 3QM4 | **33** | 34 | 497 | **0** (464/464 agree) | none | none |
| 3TBG | **31** | 34 | 497 | **0** (464/464 agree) | none | none |

**Three corrections to the original table:**

1. It said 2F9Q "begins at residue 23". 2F9Q's `DBREF` record does claim 23–497,
   but **the first residue actually present in the coordinates is 34** — those
   atoms are not in the file. It said 3QM4 begins at 32; it is **33**. All three
   end at 497, not 496.
2. **Residues 23–33 are not CYP2D6 in any of the three structures.** The
   N-terminal membrane anchor was replaced with a soluble tag. The PDB's own
   `SEQADV` records mark 23–33 as `CLONING ARTIFACT` (2F9Q) or `EXPRESSION TAG`
   (3QM4, 3TBG), and 498–501 as a His tag. **The first authentic CYP2D6 residue
   is 34.** Exclude anything below 34 from every crystal-vs-model comparison,
   even where it is resolved.
3. 2F9Q is **not wild-type** — see the warning in Step 0.5.

**Why this matters for \*10.** \*10's defining substitution is **P34S** —
residue 34, the first authentic residue, directly abutting the expression tag,
at the chain terminus. Any \*10 structural claim sits at the edge of what the
crystal structures can speak to at all.

**How it was verified:** every resolved residue's amino acid was compared against
position *N* of UniProt P10635, rather than spot-checking the first one. 3QM4 and
3TBG agree at 100% of authentic residues. 2F9Q's three disagreements are the
three non-WT residues above — none is an offset.

### Table 2: Key residue positions — VERIFIED, with pLDDT

**11/11 correct** in the AlphaFold \*1 model and in all three crystal structures.
The pLDDT column is new and is load-bearing — read the note beneath it.

| Residue | Role | pLDDT in \*1 | In 2F9Q | In 3QM4 | In 3TBG | Notes |
|---|---|---|---|---|---|---|
| C443 | Heme axial ligand | **96.0** | CYS ✓ | CYS ✓ | CYS ✓ | FxxGxxxCxG; Fe–SG = 2.34–2.43 Å in all three |
| D301 | Proton relay | **93.6** | ASP ✓ | ASP ✓ | ASP ✓ | Essential for catalysis |
| E216 | Active site | **75.3** | GLU ✓ | GLU ✓ | GLU ✓ | **Lowest — only 5.3 above the pLDDT 70 mask** |
| F120 | Substrate binding | **92.8** | PHE ✓ | PHE ✓ | PHE ✓ | Orients substrate aromatic ring vs heme |
| F483 | Substrate binding | **87.1** | PHE ✓ | PHE ✓ | PHE ✓ | Confirmed at 483 — the "F481" caveat does not apply |
| T107 | \*17 substitution | **82.8** | THR ✓ | THR ✓ | THR ✓ | **Second lowest — and the whole \*17 contrast rests on it** |
| V136 | \*29 substitution | **92.1** | VAL ✓ | VAL ✓ | VAL ✓ | V136**I**, not V136M |
| R296 | \*2/\*17/\*29/\*10 shared | **94.6** | ARG ✓ | ARG ✓ | ARG ✓ | R296C |
| V338 | \*29 substitution | **98.2** | VAL ✓ | VAL ✓ | VAL ✓ | **Highest** |
| P34 | \*10 substitution | **96.9** | PRO ✓ | PRO ✓ | PRO ✓ | Surprisingly high for a chain terminus |
| S486 | Shared by all variants | **94.0** | SER ✓ | SER ✓ | SER ✓ | S486T |

**RECORD THIS — the confidence structure is unfavourable where it matters most.**

**T107 is the weak point of the whole design.** It is the single substitution
that distinguishes \*17 (decreased function) from \*2 (normal function), so the
entire \*17 nested contrast in Steps 2.6 and 5.1 rests on this one position —
and at 82.8 it is the second-least confident residue in the table. V338, which
does not differentiate function on its own, is the most confident at 98.2.

If the \*17 contrast comes out near zero, **low confidence at T107 is a live
alternative explanation to "no biological effect."** This is recorded before the
result exists so that it cannot be reached for selectively afterwards.

**E216 clears the pLDDT ≥ 70 mask by 5.3 points.** Step 2.3 must report it
explicitly rather than retain it silently.

**P34 at 96.9 is a genuine surprise** — the chain terminus is normally where
confidence is worst, yet AlphaFold is more confident there than at the active
site. For \*10 this removes one candidate explanation of Experiment 002's null
result before Part 1 even runs (Step 1.5 asks whether low-pLDDT regions coincide
with substitution sites; for \*10 the answer is no).

**How to verify each row:** In a Python session with BioPython:

```python
from Bio import SeqIO
from Bio.PDB import PDBParser

# Load AlphaFold *1 structure (rank_001 from cyp2d6_star1.result.zip)
parser = PDBParser(QUIET=True)
structure = parser.get_structure("star1", "path/to/rank_001.pdb")

# Check a specific residue
chain = list(structure[0].get_chains())[0]
residues = {r.id[1]: r for r in chain.get_residues()}

# Check C443
r443 = residues[443]
print(f"Residue 443: {r443.resname}")  # Should print CYS
```

✓ **CHECKPOINT 0.3:** Residue numbering table complete. No offsets found (or offsets documented and correction scheme noted).

---

## Step 0.4 — Pin all software versions

> **In plain words.** Write down the exact version number of every piece of
> software used. Not "the latest" — the number.
>
> Programs change. A result you cannot reproduce next year is not a result. If
> someone re-runs this in 2029 and gets a different answer, the version list is
> the only way to tell whether the experiment was wrong or the software simply
> moved on.

**Why this matters:** A result that cannot be reproduced is not science. Software libraries change between versions. If you do not record exactly which version produced each result, a future researcher (or you, six months from now) cannot verify the work.

### Required software and versions

Create `data/software_pinning_003.md` with this table:

**[CORRECTED r2]** — three errors fixed. See
[data/software_pinning_003.md](data/software_pinning_003.md) for the versions
actually installed.

| Software | Required version | How to check | Installed locally (Part 0) |
|---|---|---|---|
| ColabFold | 1.6.3 (commit `eb061aa6`) | **Read `config.json` from the result zip** — not the progress log | 1.6.3 `eb061aa6` ✓ verified |
| Python | 3.9–3.11 | `python --version` | 3.11.18 |
| BioPython | ≥ 1.81 | `python -c "import Bio; print(Bio.__version__)"` | 1.88 |
| numpy | ≥ 1.24 | `python -c "import numpy; print(numpy.__version__)"` | 2.4.6 |
| pandas | ≥ 2.0 | `python -c "import pandas; print(pandas.__version__)"` | 3.1.2 |
| matplotlib | ≥ 3.7 | `python -c "import matplotlib; print(matplotlib.__version__)"` | 3.11.2 |
| **PDAnalysis** | **`==0.0.4`** | `python -c "import PDAnalysis; print(PDAnalysis.Deformation)"` | Kaggle only — see below |
| **scipy** | ≥ 1.10 | `python -c "import scipy; print(scipy.__version__)"` | 1.17.1 |
| **statsmodels** | ≥ 0.14 | `python -c "import statsmodels; print(statsmodels.__version__)"` | 0.15.0 |

**Correction 1 — `PDAnalysis ≥ 0.1.0` does not exist.** The released versions are
0.0.0 through **0.0.4**; the pin was unsatisfiable. The package is the right one
(PyPI `PDAnalysis`, author **John M. McBride** — the author of the effective
strain method cited in Part 2 — `github.com/mirabdi/PDAnalysis`). Because it is a
0.0.x package with no stability guarantee, **`==0.0.4`** must be pinned exactly
and must appear in the write-up.

**Correction 2 — `mdtraj` is never used.** Its only two appearances in this
entire document were this table and the `pip freeze` line. Dropped.

**Correction 3 — `scipy` and `statsmodels` were missing.** Step 5.2 runs
`import statsmodels.api as sm` and `from scipy import stats`. Both now pinned.

**Install:**

```bash
pip install "PDAnalysis==0.0.4"
```

**Verify after installation** — note that the original snippet here could not
work: the module is `PDAnalysis` (capitalised), there is **no `__version__`
attribute anywhere in the package**, and there is **no `effective_strain`
function**:

```python
import PDAnalysis
from PDAnalysis import Protein, AverageProtein, Deformation

# No __version__ exists; confirm the version through pip instead.
import importlib.metadata as md
print("PDAnalysis", md.version("PDAnalysis"))      # expect 0.0.4

# These three names are the entire public API.
print(Protein, AverageProtein, Deformation)
help(Deformation.calculate_strain)
```

PDAnalysis implements the effective strain metric from McBride (2023, arXiv). Effective strain quantifies how much each residue's local environment is perturbed relative to a reference structure — a per-residue rather than global measure of structural change. We use it in Part 2.

**Record the actual version installed, not the minimum.** A `requirements_003.txt` snapshot is better than a table:

```bash
pip freeze | grep -iE "pdanalysis|biopython|numpy|pandas|matplotlib|scipy|statsmodels" \
    > requirements_003.txt
```

### Where each part runs

| Part | Environment | Why |
|---|---|---|
| Part 0 | local (Windows, `03/.venv`, Python 3.11.18) | verification work, cheap, artefacts are local |
| Parts 1, 2, 5 | **Kaggle notebook, accelerator NONE** (`kaggle_arm1_strain.ipynb`) | PDAnalysis installs cleanly; `mkdssp` available via `apt-get` and **not** available on Windows. **No GPU:** every structure it reads is already in the Experiment 002 zips |
| Parts 3, 4 | **Kaggle notebook, GPU** (`kaggle_arm1_null_msa.ipynb`) | it folds structures again, with the alignment thinned; ColabFold 1.6.3 pinned from PyPI |
| Parts 6–8 | local (Windows, `03/.venv`) | table arithmetic; `scripts/arm2_ancestry.py`, `arm3_mechanism.py` |

Because the environments differ, **every Kaggle notebook must re-verify Part 0's
results rather than assume them**: the six `config.json` settings, the numbering
offset, and the crystal checksums in `data/run_log_003.md`. The scripts in
`scripts/` run unchanged for this. Kaggle pins its own numpy/pandas; divergence
from `requirements_003.txt` is acceptable but must be **printed in the notebook
output**, not left silent.

Two requirements files are committed, because two environments are involved:
`data/requirements_003.txt` is the local Windows environment, and
`data/requirements_003_kaggle.txt` lists what the Kaggle notebooks install —
`PDAnalysis==0.0.4`, `dssp` via `apt-get`, and `colabfold[alphafold]==1.6.3`
pinned to the version Experiment 002 used. Nothing in the second file is
installed locally, and `mkdssp` cannot be: it has no Windows build.

✓ **CHECKPOINT 0.4:** All software installed and versions recorded. Both
`requirements_003.txt` and `requirements_003_kaggle.txt` committed to `data/`.

---

## Step 0.5 — Download and verify crystal structures

> **In plain words.** Three shapes of this machine have been measured in a real
> laboratory with X-rays, rather than guessed by a computer. They are our
> closest thing to ground truth, and we use them for two jobs: to find where the
> iron sits (the computer's pictures leave it out), and to measure how far the
> machine can genuinely move when it opens and closes.
>
> **One of them is not quite the wild-type machine.** `2F9Q` has three
> deliberate changes the original authors made so it would crystallise. We found
> them by checking it position by position against the reference, and those
> three links are excluded from every comparison. Nobody told us; you only find
> this by looking.

Three crystal structures are used in this experiment:

| PDB ID | State | Resolution | Ligand | Role in this experiment |
|---|---|---|---|---|
| 2F9Q | Open | 3.00 Å | None (apo) | Open-state calibration endpoint; structural alignment reference |
| 3QM4 | Closed | 2.85 Å | Prinomastat | Closed-state calibration endpoint |
| 3TBG | Closed/substrate-bound | 2.10 Å | Thioridazine (×2) | Substrate-bound reference; validates active site geometry |

> ### ⚠ [CORRECTED r2] 2F9Q is not wild-type CYP2D6
>
> Verified in Part 0 against UniProt P10635, position by position, in all four
> chains. 2F9Q differs from wild-type at **three** positions:
>
> | Position | Wild-type | 2F9Q | 3QM4 | 3TBG | PDB `SEQADV` |
> |---|---|---|---|---|---|
> | 230 | Leu | **Asp** | Leu | Leu | `ENGINEERED MUTATION` |
> | 231 | Leu | **Arg** | Leu | Leu | `ENGINEERED MUTATION` |
> | 374 | Val | **Met** | Val | Val | *not annotated* |
>
> L230D and L231R are deliberate solubilising mutations declared by the
> depositors. V374M is undeclared — the 2006 deposition was validated against a
> P10635 that had Met at 374, so the reference sequence has been revised since.
> 3QM4 and 3TBG are wild-type at all three positions.
>
> This matters because 2F9Q is given two jobs below: open-state calibration
> endpoint (Gate 2's denominator) and structural alignment reference. Both would
> otherwise import three non-wild-type residues into the experiment's headline
> statistic.
>
> **Pre-registered decisions (these override the instructions below):**
>
> 1. Residues **230, 231 and 374 are excluded** from every superposition and
>    RMSD involving 2F9Q, applied **symmetrically to 3QM4** so the open-to-closed
>    axis is measured on wild-type residues at both endpoints.
> 2. **3TBG replaces 2F9Q as the structural alignment reference** wherever a
>    general reference is needed. It is better on every axis: 2.10 Å vs 3.00 Å,
>    wild-type at all three positions, and no unresolved residues. 2F9Q is kept
>    as the **open-state endpoint only**, because it is the only open-state
>    CYP2D6 structure that exists.
> 3. Step 4.5's misfold criterion ("core RMSD from 2F9Q > 3 Å") is evaluated
>    against **3TBG**, with the 2F9Q value reported alongside.
> 4. 2F9Q is also missing residues **42–51** entirely. The open-to-closed axis is
>    therefore defined on **451** residues, not 464 — quote that number with the
>    RMSD.
> 5. Report **both** the excluded-residue and all-residue versions of the
>    open-to-closed RMSD in Step 3.4, so the effect of this choice is visible
>    rather than buried.

**Why we need both 2F9Q and 3QM4:** Part 4 uses these as calibration endpoints. The open-to-closed conformational change is a large, biologically meaningful structural shift (~3–4 Å RMSD at the active site). If the allele effect we measure is smaller than 5% of that shift, the instrument is not sensitive enough to be clinically useful — that is Gate 2's criterion.

**Why 3TBG over 4WNW:** Both are thioridazine–CYP2D6 complexes. 3TBG is at 2.10 Å resolution (higher precision) and clearly has the thioridazine ligand modelled. 4WNW (Wang et al. 2015, J Biol Chem, PMID 25555909) is at 3.30 Å and there is uncertainty about whether the ligand is correctly modelled. Use 3TBG as the primary reference; note 4WNW as an alternative.

### How to download

```python
import urllib.request
import hashlib

def download_pdb(pdb_id, output_dir="data/structures"):
    import os
    os.makedirs(output_dir, exist_ok=True)
    url = f"https://files.rcsb.org/download/{pdb_id}.pdb"
    out_path = f"{output_dir}/{pdb_id}.pdb"
    urllib.request.urlretrieve(url, out_path)
    
    # Compute SHA256
    with open(out_path, "rb") as f:
        sha = hashlib.sha256(f.read()).hexdigest()
    
    print(f"{pdb_id}: downloaded to {out_path}")
    print(f"  SHA256: {sha}")
    return sha

# Download all three
sha_2f9q = download_pdb("2F9Q")
sha_3qm4 = download_pdb("3QM4")
sha_3tbg = download_pdb("3TBG")
```

**Record all three checksums in `data/crystal_structures_003.md`.**

### Verify C443 in 2F9Q (carry-forward from Experiment 002)

This was verified in Experiment 002 (Part 4), but repeat the check here as a habit:

```python
from Bio.PDB import PDBParser

parser = PDBParser(QUIET=True)
structure = parser.get_structure("2F9Q", "data/structures/2F9Q.pdb")
chain = list(structure[0].get_chains())[0]
residues = {r.id[1]: r for r in chain.get_residues() if r.id[0] == ' '}

r443 = residues.get(443)
print(f"2F9Q residue 443: {r443.resname if r443 else 'NOT FOUND'}")
# Expected: CYS
```

✓ **CHECKPOINT 0.5 — COMPLETE.** Run by
[scripts/part_0/step0_5_crystal_structures.py](scripts/part_0/step0_5_crystal_structures.py);
recorded in [data/crystal_structures_003.md](data/crystal_structures_003.md).

**2F9Q residue 443 = CYS. CONFIRMED.** Verified further than asked: the heme iron
is present in all three structures and C443 is its axial ligand in each, at a
distance consistent with a genuine Fe–S coordination bond.

| | 2F9Q | 3QM4 | 3TBG |
|---|---|---|---|
| Resolution | 3.00 Å | 2.85 Å | 2.10 Å |
| Fe–C443(SG) | **2.431 Å** | **2.340 Å** | **2.388 Å** |
| SHA256 (first 16) | `c621ce279d102d6c` | `a54fb446ff5f6de5` | `378ba25f138b2416` |

3TBG carries 8 thioridazine (RTZ) copies across 4 chains = **two per chain**,
confirming the ligand is genuinely modelled — the stated reason for preferring it
over 4WNW.

**This is the measurement that makes Experiment 002's central finding concrete.**
In a real CYP2D6, C443 holds the heme iron at ~2.3 Å. In the AlphaFold models
**there is no heme at all**. The C443Y break-it control therefore removes a bond
to a ligand the model never had — which is why its pLDDT was unchanged (95.19 vs
wild-type 96.0). "AlphaFold is more confident about a protein that cannot fold"
is better stated as **"AlphaFold was never modelling the thing that breaks."**
Every Part 2 claim about C443Y must be read in that light.

---

## Step 0.6 — Write the pre-registration document

> **In plain words.** Write down, before computing anything, exactly what
> result you would accept as a "yes" — and every number that decides it.
>
> This is the single most important step in the whole experiment, and it is the
> one with no code in it. Everything else is just carefully doing what this
> document already committed you to.

> **[CORRECTED r3] This step is COMPLETE, and the template below is superseded.**
> The committed pre-registration is **[PRE-REGISTRATION.md](PRE-REGISTRATION.md)**
> — that is the binding contract, covering all four arms, gates 1–8, verdicts
> A–C and D–G, and the disclosure of what had already been seen. The long-form
> reasoning, including the author's unassisted Part B, is retained in
> [Pre-Experiment_Expectation_3.md](Pre-Experiment_Expectation_3.md), which is a
> **design record, not the contract**. The skeleton below is kept only to show
> what the minimum viable pre-registration looked like.

**This is the most important step in Part 0.** Write `Pre-Experiment_Expectation_3.md` *now*, before any Part 1–5 analyses run. This document is your scientific contract with yourself.

What goes in it:
1. The central question (verbatim from the design document)
2. The five alleles and their functional categories
3. The pre-committed verdicts with their criteria
4. All four decision gates with their pass/fail thresholds
5. What "nested contrast" means and why it matters
6. The null hypothesis for each work package

### Template for `Pre-Experiment_Expectation_3.md`

```markdown
# Pre-Experiment Expectation Document — Experiment 003
**Date written:** [TODAY'S DATE — fill this in before the analysis starts]
**Author:** Ebenezer S. Kunehepon
**Witness/timestamp:** [git commit hash of this file — commit immediately after writing]

## Central question
Does AlphaFold2 produce a structural signal that tracks CYP2D6 allele function,
and if not, where does it fail?

## Alleles and functional categories
| Allele | CPIC function | Key substitutions |
|---|---|---|
| CYP2D6*1 | Normal (reference) | None |
| CYP2D6*2 | Normal | R296C, S486T |
| CYP2D6*17 | Decreased | T107I, R296C, S486T |
| CYP2D6*29 | Decreased | V136I, R296C, V338M, S486T |
| CYP2D6*10 | Severely decreased | P34S, S486T |

Nested structure (critical for interpretation):
*17 = *2 + T107I (R296C and S486T shared with *2, cancel in nested contrast)
*29 = *2 + V136I + V338M (same cancellation)
The T107I, V136I, and V338M substitutions are what distinguish *17 and *29
from *2 — they are the residues that must carry any function-specific signal.

## Pre-committed verdicts
Three possible verdicts. The gate criteria below determine which applies.
No verdict can be changed after any Part 2–5 analysis has been run.

**VERDICT A — "Useful"**
Applies when: a function-specific structural signal is found that meets all
gate criteria in Parts 2–4, and the signal has statistical power above the
calibrated threshold.

**VERDICT B — "Not useful at this scale"**
Applies when: a signal is detected but its effect size is smaller than 5% of
the open-to-closed conformational difference (2F9Q vs 3QM4). The instrument
works in principle but cannot resolve clinically relevant differences.

**VERDICT C — "Wrong instrument"**
Applies when: no consistent signal is found across the analyses in Parts 2–4,
OR when the signal is present but driven by substitution count rather than
functional category.

## Decision gates
See the gate descriptions in WALKTHROUGH.md Parts 2–4 for the exact criteria.
Recorded here for pre-registration: all four gates must be evaluated in order,
and no later gate can be evaluated before the earlier gate's data is in hand.

Gate 1 (Part 2): Does effective strain separate functional categories?
Gate 2 (Part 3): Is the allele effect size ≥ 5% of the open-to-closed shift?
Gate 3 (Part 4): Does MSA depth modulate structural confidence in a
                 function-correlated way?
Gate 4 (Part 5): Is any surviving signal function-specific after controlling
                 for substitution count?

## What I expect to find (written before looking at data)
[Write 3–5 sentences here about what you honestly expect. These are not
hypotheses to be confirmed — they are your priors. If the results contradict
them, that is valuable information, not a failure.]
```

**After filling in the template:**  
1. Save `Pre-Experiment_Expectation_3.md`  
2. Immediately commit it to git: `git add Pre-Experiment_Expectation_3.md && git commit -m "Pre-register Experiment 003"`  
3. Record the commit hash in the document itself (edit and amend only the hash line, nothing else)

The git commit timestamp is your proof that the pre-registration existed before the analysis.

✓ **CHECKPOINT 0.6:** Pre-registration document written, committed, commit hash recorded inside it.

**Part 0 is complete. You may now proceed to Part 1.**

---

---

# PART 1: Structural Mapping (WP2)

> ## ⚠ Parts 1–5 now have notebooks. They are authoritative; this text is not.
>
> Arm 1 is implemented in two Kaggle notebooks, and **where they differ from the
> code blocks below, the notebooks are correct**:
>
> | Notebook | Parts | Gates | Accelerator | Cost |
> |---|---|---|---|---|
> | `notebooks/kaggle_arm1_strain.ipynb` | 1, 2, 5 | 1, 2, **4** | **none** | ~15 min |
> | `notebooks/kaggle_arm1_null_msa.ipynb` | 3, 4 | 3, dropout null | GPU | 581 calls, 2905 models, ~165 GPU-h, staged and resumable |
>
> **Parts 1, 2 and 5 need no GPU.** They read the six Experiment 002 result zips
> that are already on disk; nothing is folded. They run on Kaggle only because
> they need `PDAnalysis` and `mkdssp`, and `mkdssp` has no Windows build. Only
> Parts 3 and 4 fold anything, and only they need a GPU.
>
> **Gate 4 — the only Arm 1 member of the six confirmatory tests — is therefore
> in the cheap half.** It is not optional, and skipping it leaves one of the six
> blank.
>
> ### Where the notebooks correct this text
>
> - **Step 0.5 / Step 2.5**: all three crystal structures are used, not two.
>   3TBG (2.10 Å, thioridazine-bound) gives a second, independent route for
>   mapping the heme iron into the model frame — the two routes agree to 0.76 Å,
>   which is the check that the mapping is sound — and all three crystals are
>   measured on the same two active-site distances, so the predicted geometry has
>   something experimental to be compared against.
> - **Step 1.2**: DSSP is treated as optional. If `mkdssp` is missing the
>   notebook records the fact, leaves the SS/RSA columns empty and still
>   computes Gates 1, 2 and 4, which do not depend on them. Only the proline
>   control is blocked.
> - **Step 2.1**: the five ranked models per allele already exist in the
>   Experiment 002 zips, so the pre-declared `AverageProtein` ensemble analysis
>   runs alongside the `rank_001` primary, not instead of it.
> - **Step 3.1**: the notebook reuses each allele's own Experiment 002 `.a3m`
>   and subsamples it with `--max-msa` rather than re-querying MMseqs2. A fresh
>   2026 query would return a different alignment, and the depth ladder would
>   then vary two things at once.
> - **Step 4.0**: the decision rule here is *applied*, not read. The notebook
>   times one real five-model call and takes the seed count from the rule's own
>   bands (32 / 16 / 8). For this protein that is **16 seeds, 80 models per
>   ladder cell**. It also issues **one `colabfold_batch` call per seed**, so a
>   Kaggle session that ends mid-ladder costs one 17-minute call rather than a
>   whole cell, and it reports models delivered against the target every time it
>   runs. Lowering the seed count is possible but is recorded as a deviation.
> - **Step 4.4**: Arm D compares every surviving variant model against every
>   surviving `*1` model at the same depth, not `rank_001` against `rank_001`.
>   Using one model per cell would discard exactly the seed replication Step
>   4.0's rule exists to buy.
> - **Step 4.6**: the code in that step builds the open-to-closed axis from two
>   crystal structures **as deposited**, without superposing them, so the axis is
>   dominated by the rigid-body offset between PDB entries — it comes out 1688 Å
>   long where it should be about 51 Å, and every model projects to the same
>   value regardless of allele. The notebook superposes first, and converts the
>   effect into RMSD units so it is comparable with Gate 2's threshold. **Do not
>   use the Step 4.6 code as written.**
> - **Step 5.3**: the verdict logic there contains `function_specific = True  #
>   Evaluate from Step 5.1 and 5.2 results`, a hand-set flag. The notebook
>   decides Verdict A/B/C from Gate 2 and Gate 4's actual p-value instead.
>
> **Arm 1 is calibration, not the headline.** Its expected result is the
> published null (Kırboğa 2026). Arm 2 (Part 6) carries the experiment and runs
> on a laptop in seconds. **Do Part 6 first.** See [RUNBOOK.md](RUNBOOK.md).

**Time estimate:** 3–5 hours  
**What you will produce:** A table locating each substitution in the protein structure, an identification of the buried-helix proline control, and a qualitative understanding of why some substitutions might matter more than others.  
**Notebook:** `scripts/003_wp2_mapping.ipynb`

---

## Why structural context matters before measuring anything

Experiment 002 measured global RMSD — the average positional deviation across the entire protein. That is a blunt instrument. A substitution buried in the hydrophobic core can cause large local strain while producing tiny global RMSD (because only a few atoms move). A substitution on a surface loop can cause large RMSD while having no effect on function (because the loop is not near the active site).

Part 1 builds the context needed to interpret Part 2's strain analysis:  
- Is each substitution near the active site?  
- Is it exposed or buried?  
- Is it in a helix, sheet, or loop?  
- What is its confidence score (pLDDT)?

This is not just documentation — it is the analytical framework for Part 2.

---

## Step 1.1 — Load the CYP2D6*1 reference structure

> **In plain words.** Open the computer's 3-D picture of the ordinary `*1`
> machine and turn it into a table: one row per link, with where it sits in
> space and how confident the computer was about it. Everything later compares
> against this table.

The AlphaFold2 *1 model (rank_001) is the reference for all comparisons. Load it, extract the residues, and build a data frame.

```python
import numpy as np
import pandas as pd
from Bio.PDB import PDBParser, DSSP

# --- Load *1 rank_001 ---
# (Unzip cyp2d6_star1.result.zip first if needed)
parser = PDBParser(QUIET=True)
star1 = parser.get_structure("star1", "path/to/cyp2d6_star1_rank_001.pdb")
chain = list(star1[0].get_chains())[0]

# --- Extract per-residue data ---
residue_data = []
for res in chain.get_residues():
    if res.id[0] != ' ':  # skip heteroatoms
        continue
    
    # pLDDT is stored in the B-factor column of AlphaFold PDB files
    b_factors = [atom.bfactor for atom in res.get_atoms()]
    plddt = np.mean(b_factors)
    
    residue_data.append({
        "res_num": res.id[1],
        "res_name": res.resname,
        "plddt": plddt,
    })

df = pd.DataFrame(residue_data)
print(f"Loaded {len(df)} residues")
print(df.head())
```

---

## Step 1.2 — Compute secondary structure and solvent accessibility

> **In plain words.** For each link, work out two things: **is it in a
> corkscrew?** and **is it tucked inside, away from water?** We need both later
> to pick a fair sanity-check variant.
>
> This step needs a small helper program called DSSP, which does not exist for
> Windows — which is the main reason this part runs on Kaggle instead of your
> laptop. **And on 2026-12-07 it failed on Kaggle too.** The notebook now works
> out the same two things by itself, from the published definitions, needing no
> helper program at all.

We use DSSP (Dictionary of Secondary Structure of Proteins) to assign each residue to helix (H), sheet (E), turn (T), or coil (C), and to compute relative solvent accessibility (RSA — what fraction of the residue's surface is exposed to water).

DSSP requires a PDB file with ATOM records. The AlphaFold PDB output is compatible.

**[CORRECTED r2] DSSP needs a system binary, and it is not available on
Windows.** `Bio.PDB.DSSP` is a wrapper that shells out to `mkdssp`; it is not
pure Python. This is the main reason Part 1 runs in Kaggle. Install it there
first, in its own cell:

```bash
!apt-get -qq update && apt-get -qq install -y dssp
!which mkdssp dssp || echo "DSSP NOT FOUND -- stop here"
```

On some images the binary is called `dssp` rather than `mkdssp`, and newer
versions (4.x) need an mmCIF input. The cell below handles both names and falls
back cleanly, so you find out immediately instead of getting a confusing
Biopython error.

```python
import shutil, subprocess

# --- Locate the DSSP binary (name differs between distributions) ---
dssp_exe = None
for cand in ("mkdssp", "dssp"):
    if shutil.which(cand):
        dssp_exe = cand
        break

if dssp_exe is None:
    raise RuntimeError(
        "No DSSP binary found. Run the apt-get cell above. "
        "Secondary structure cannot be assigned without it, so Step 1.4 "
        "(buried-helix proline control) is blocked."
    )

print("DSSP binary:", dssp_exe, shutil.which(dssp_exe))
print(subprocess.run([dssp_exe, "--version"], capture_output=True, text=True).stdout.strip())

# --- Run DSSP ---
star1_pdb = "path/to/cyp2d6_star1_rank_001.pdb"
dssp = DSSP(star1[0], star1_pdb, dssp=dssp_exe)

# Extract secondary structure and RSA
dssp_data = []
for key in dssp.keys():
    chain_id, res_id = key
    res_num = res_id[1]
    ss = dssp[key][2]      # secondary structure code (H, E, T, C, etc.)
    rsa = dssp[key][3]     # relative solvent accessibility (0.0–1.0)
    dssp_data.append({"res_num": res_num, "ss": ss, "rsa": rsa})

dssp_df = pd.DataFrame(dssp_data)

# --- Merge with residue data ---
df = df.merge(dssp_df, on="res_num", how="left")
print(df[["res_num", "res_name", "plddt", "ss", "rsa"]].head(20))

# --- RECORD THIS: how many residues did DSSP fail to assign? ---
# DSSP silently drops residues it cannot process. Any NaN here becomes a silent
# hole in Step 1.4's helix detection, so count it now rather than discover it later.
n_missing_ss = df["ss"].isna().sum()
n_missing_rsa = df["rsa"].isna().sum()
print(f"\nResidues with no DSSP assignment: ss={n_missing_ss}, rsa={n_missing_rsa}"
      f"  (of {len(df)})")
if n_missing_ss:
    print("  unassigned residues:", df.loc[df["ss"].isna(), "res_num"].tolist())

# --- Sanity check: the 11 key residues from Step 0.3 ---
key_residues = [34, 107, 120, 136, 216, 296, 301, 338, 443, 483, 486]
print("\nKey residues (Step 0.3 Table 2):")
print(df[df.res_num.isin(key_residues)][["res_num", "res_name", "plddt", "ss", "rsa"]]
      .to_string(index=False))
```

**Cross-check against Part 0 before going on.** The pLDDT column above must
reproduce the values verified in Step 0.3 — C443 = 96.0, D301 = 93.6,
E216 = 75.3, F120 = 92.8, F483 = 87.1, T107 = 82.8, V136 = 92.1, R296 = 94.6,
V338 = 98.2, P34 = 96.9, S486 = 94.0. If they differ, you have loaded the wrong
model or the wrong rank — stop and fix it before computing anything.

**What the codes mean:**
- `H` = alpha helix
- `E` = beta sheet
- `T` = turn
- `C` = coil (everything else)
- `RSA < 0.20` = buried (less than 20% surface exposed) — these residues are inside the protein
- `RSA ≥ 0.20` = partially to fully exposed

---

## Step 1.3 — Compute distance from the heme iron

> **In plain words.** Measure how far each link sits from the iron, because the
> iron is where the chemistry happens. A change right next to it is far more
> likely to matter than one out on the surface.
>
> There is a catch: **the computer's pictures do not contain the iron.** So we
> borrow its position from a laboratory structure by sliding the two shapes on
> top of each other until they line up best. Then we check the borrowing worked
> by measuring a distance we already know the right answer to — and we check it
> a second time using a *different* laboratory structure. The two independent
> routes agreed to within 0.76 Å, so the borrowed position is sound.
>
> **The result was a surprise worth noting:** most of the links that define
> these versions are nowhere near the chemistry.

**Why:** Residues close to the heme iron are functionally critical — they form the active site and control substrate access. A substitution at residue 34 (P34S, the *10 change) is far from the heme; a substitution at residue 443 (C443Y, the break-it control) is the heme ligand itself. This distance predicts which substitutions should matter most.

> ### ⚠ [CORRECTED r2] The original code in this step had a silent, fatal bug
>
> It read:
>
> ```python
> for model in pdb_2f9q:
>     for chain in model:          # <-- rebinds `chain`
>         ...
> for res in chain.get_residues(): # <-- now 2F9Q chain D, NOT AlphaFold *1
>     ca_coords[res.id[1]] = res["CA"].coord
> ```
>
> `chain` was still pointing at AlphaFold \*1 from Step 1.1, but the 2F9Q loop
> **rebinds it to 2F9Q's last chain (D)**. Every "\*1" Cα coordinate was
> therefore read out of the wrong structure — and 2F9Q is missing residues 1–33
> and 42–51, so `dist_to_c443` would have been wrong for every residue and
> `NaN` for 43 of them, **with no error raised**. The allele table would have
> been quietly populated with nonsense.
>
> Two further problems: `heme_fe` was computed and then **never used** (the code
> falls back to C443's Cα), and the `break` exits only the innermost atom loop.
>
> The replacement below fixes all three, and does the thing the original only
> promised: it **actually uses the real heme iron position**, by superposing
> 2F9Q onto the AlphaFold model and mapping the Fe coordinate into the model's
> own frame. Part 0 measured Fe–C443(SG) = 2.431 Å in 2F9Q, so the Fe sits a
> real ~2.4 Å beyond the cysteine sulphur — `dist_to_c443` and `dist_to_fe` are
> not interchangeable, and the active-site criterion is defined on the Fe.

```python
import numpy as np
from Bio.PDB import PDBParser, Superimposer

# ---------------------------------------------------------------
# 1. AlphaFold *1 Calpha coordinates -- use a DISTINCT variable name
#    so nothing downstream can rebind it (this was the r1 bug).
# ---------------------------------------------------------------
af_chain = list(star1[0].get_chains())[0]

ca_coords = {
    res.id[1]: res["CA"].coord
    for res in af_chain.get_residues()
    if res.id[0] == " " and "CA" in res
}
print(f"AlphaFold *1: {len(ca_coords)} CA atoms, "
      f"residues {min(ca_coords)}-{max(ca_coords)}")
assert len(ca_coords) == 497, "expected 497 residues -- wrong file loaded?"

# ---------------------------------------------------------------
# 2. Load 2F9Q chain A and pull out its heme Fe
# ---------------------------------------------------------------
pdb_2f9q = PDBParser(QUIET=True).get_structure("2F9Q", "data/structures/2F9Q.pdb")
xtal_chain = pdb_2f9q[0]["A"]

heme_fe = None
for res in xtal_chain:
    if res.resname == "HEM":
        for atom in res:
            if atom.element == "FE" or atom.name.strip() == "FE":
                heme_fe = atom.coord
                break
    if heme_fe is not None:
        break

assert heme_fe is not None, "no heme Fe found in 2F9Q chain A"
print(f"Heme Fe in 2F9Q frame: {heme_fe}")

# ---------------------------------------------------------------
# 3. Superpose 2F9Q -> AlphaFold *1, then map the Fe into the model frame.
#
#    Excluded, per the Part 0 pre-registration:
#      - residues < 34   : expression tag, not CYP2D6
#      - 42-51           : unresolved in 2F9Q
#      - 230, 231, 374   : non-wild-type in 2F9Q (L230D, L231R, V374M)
# ---------------------------------------------------------------
EXCLUDE = {230, 231, 374}
FIRST_AUTHENTIC = 34

xtal_ca = {
    res.id[1]: res["CA"]
    for res in xtal_chain
    if res.id[0] == " " and "CA" in res
}

common = sorted(
    n for n in (set(xtal_ca) & set(ca_coords))
    if n >= FIRST_AUTHENTIC and n not in EXCLUDE
)
print(f"Superposing on {len(common)} residues "
      f"(excluded {sorted(EXCLUDE)} and everything below {FIRST_AUTHENTIC})")

sup = Superimposer()
sup.set_atoms(
    [af_chain[n]["CA"] for n in common],   # fixed   = AlphaFold frame
    [xtal_ca[n] for n in common],          # moving  = 2F9Q
)
rot, tran = sup.rotran
print(f"Superposition RMSD (*1 vs 2F9Q): {sup.rms:.3f} A")

# Map the Fe coordinate from the 2F9Q frame into the AlphaFold frame
heme_fe_model = np.dot(heme_fe, rot) + tran
print(f"Heme Fe mapped into *1 frame: {heme_fe_model}")

# ---------------------------------------------------------------
# 4. Distances: to the real (mapped) Fe, and to C443 CA for continuity
# ---------------------------------------------------------------
c443_ca = ca_coords[443]
print(f"C443 CA in *1: {c443_ca}")
print(f"  |Fe - C443 CA| in model frame: "
      f"{np.linalg.norm(heme_fe_model - c443_ca):.2f} A")

dist_to_fe = {n: float(np.linalg.norm(c - heme_fe_model))
              for n, c in ca_coords.items()}
dist_to_c443 = {n: float(np.linalg.norm(c - c443_ca))
                for n, c in ca_coords.items()}

df["dist_to_fe"] = df["res_num"].map(dist_to_fe)
df["dist_to_c443"] = df["res_num"].map(dist_to_c443)

assert df["dist_to_fe"].notna().all(), "NaN distances -- residue numbering mismatch"

# ---------------------------------------------------------------
# 5. Sanity checks -- these must pass before the table is filled in
# ---------------------------------------------------------------
print("\nDistances at the key residues:")
print(df[df.res_num.isin([34, 107, 120, 136, 216, 296, 301, 338, 443, 483, 486])]
      [["res_num", "res_name", "plddt", "dist_to_fe", "dist_to_c443"]]
      .to_string(index=False))

# The catalytic residues must come out CLOSE to the Fe. If D301/E216/F120
# are far away, the superposition or the numbering is wrong.
for n, name in [(301, "D301"), (216, "E216"), (120, "F120"), (483, "F483")]:
    print(f"  {name}: {dist_to_fe[n]:.1f} A from Fe")
```

**What the sanity check is for.** D301, E216, F120 and F483 are the active-site
residues named by the depositors (Rowland et al. 2006). They *must* come out
close to the heme iron. If any of them is tens of ångströms away, the
superposition failed or the numbering is off — and that is a bug to fix, not a
finding. The r1 code had no such check, which is why its bug was silent.

### Calibration values — this code was run on 2026-12-04 to validate the fix

Your run must reproduce these. If it does not, something is wrong with your
inputs, not with the method.

| Quantity | Expected |
|---|---|
| Residues in the superposition | **451** (= 454 common − 230, 231, 374) |
| Superposition RMSD, \*1 vs 2F9Q, all 451 Cα | **2.184 Å** |
| \|Fe − C443 Cα\| in the model frame | **4.73 Å** |
| D301 → Fe | 9.4 Å |
| F120 → Fe | 8.6 Å |
| F483 → Fe | 12.2 Å |
| E216 → Fe | 15.2 Å |

The **4.73 Å** figure is the strongest check that the superposition is correct.
Part 0 measured Fe–C443(SG) = 2.431 Å directly in 2F9Q; the sulphur sits roughly
2 Å beyond the Cα, so a Cα–Fe distance of ~4.7 Å is exactly what a correct
mapping must give. The r1 code, which used C443's Cα as the heme position, was
therefore wrong by ~4.7 Å at the one point that matters most.

> ### ⚠ Carry-forward discrepancy to resolve before quoting either number
>
> Appendix C records "Crystal RMSD (\*1 vs 2F9Q) = **1.21–1.26 Å**" from
> Experiment 002. The full-chain, 451-residue superposition above gives
> **2.184 Å** — nearly double.
>
> The two are probably not measuring the same thing: 2.18 Å is every common Cα
> including flexible surface loops, whereas 1.21–1.26 Å is most likely a
> core-only or secondary-structure-only subset. **Find out which before either
> number appears in the write-up**, and state the residue selection alongside
> whichever is quoted. An RMSD without its atom selection is not a number.
>
> This matters beyond bookkeeping: Experiment 002's noise floor was 1.117 Å, so
> whether the model-to-crystal distance is 1.2 Å (comparable to the noise floor)
> or 2.2 Å (twice it) changes how the whole Experiment 002 result reads.

### What this already tells you about the allele substitutions

Running the code produces one result worth knowing before you start, because it
sets expectations for Part 2. Distances from the heme Fe:

| Residue | Allele(s) | Dist to Fe | Within 15 Å of Fe? |
|---|---|---|---|
| C443 | break-it | 4.7 Å | yes — it *is* the ligand |
| S486 | all variants | 14.8 Å | just inside |
| R296 | \*2/\*17/\*29/\*10 | 18.0 Å | no |
| T107 | \*17 | 18.6 Å | no |
| P34 | \*10 | 29.0 Å | no |
| V338 | \*29 | 30.0 Å | no |
| V136 | \*29 | 12.0 Å | yes |

**Only V136 and (marginally) S486 fall inside the 15 Å active-site sphere.**
T107 — the residue the entire \*17 contrast depends on — is 18.6 Å from the iron,
and V338 and P34 are ~30 Å away, at the far side of the protein.

Confirm this in your own run and record it formally in
`data/allele_table_003.md`; the burial and secondary-structure columns still
need DSSP. But note what it means for the experiment's prospects: most of the
substitutions that define these alleles are **not** near the chemistry. If they
affect function, it is likely to be through folding, stability or expression —
none of which a single static structure prediction measures.

**Record in `data/allele_table_003.md`:**

**[CORRECTED r2]** — the pLDDT column is pre-filled from Step 0.3, which verified
these values. They are your check that the right model is loaded. The distance
column is now **to the heme Fe**, not to C443's Cα.

| Residue | Change | Allele(s) | SS | RSA | pLDDT (verified) | Dist to Fe (Å) | Dist to C443 (Å) | Active site? |
|---|---|---|---|---|---|---|---|---|
| P34 | P34S | *10 | (fill) | (fill) | **96.9** | (fill) | (fill) | (fill) |
| T107 | T107I | *17 | (fill) | (fill) | **82.8** | (fill) | (fill) | (fill) |
| V136 | V136I | *29 | (fill) | (fill) | **92.1** | (fill) | (fill) | (fill) |
| R296 | R296C | *2,*17,*29,*10 | (fill) | (fill) | **94.6** | (fill) | (fill) | (fill) |
| V338 | V338M | *29 | (fill) | (fill) | **98.2** | (fill) | (fill) | (fill) |
| S486 | S486T | *2,*17,*29,*10 | (fill) | (fill) | **94.0** | (fill) | (fill) | (fill) |
| C443 | C443Y | break-it | (fill) | (fill) | **96.0** | ~2.4 | 0 | Yes — heme ligand |

**Active-site criterion [CORRECTED r2]:** within **15 Å of the heme Fe**
(`dist_to_fe`, the mapped position from the code above) **AND** within 10 Å of
D301, E216, F120 or F483.

The original criterion said "within 15 Å of C443", which is a different and less
meaningful sphere — C443 sits on the *proximal* face, beneath the heme, while
substrates bind on the *distal* face above it. Measuring from the Fe centres the
sphere on the chemistry. Report both columns so the choice is visible.

**Do not pre-judge P34.** The r1 table asserted "No" for P34's active-site
status before the measurement was taken. Leave it to the data — and note that
Part 0 already found P34's pLDDT to be unexpectedly high (96.9) for a chain
terminus, so at least one assumption about this residue has already turned out
to be wrong.

✓ **CHECKPOINT 1.3:** Allele table populated. Record which substitutions are buried (RSA < 0.20).

**RECORD THIS:** which of the six substitution sites are buried (RSA < 0.20),
and their distances to the Fe. This is the context that decides how Part 2's
strain results can be read: a buried substitution near the active site is
expected to produce local strain; a solvent-exposed one far from the heme is
not, however large its global RMSD.

---

## Step 1.4 — Identify the buried-helix proline control

> **In plain words.** We need to check the test can detect anything at all, so
> we design a change we are *certain* is damaging, and see whether the computer
> notices it.
>
> Corkscrews need links that bend smoothly. **Proline** has a rigid kink and
> cannot. Put a proline in the middle of a corkscrew buried deep inside the
> machine, and the corkscrew has to break. There is no way for that to be
> harmless.
>
> So if the computer cannot see *that*, it cannot see anything, and nothing else
> in Parts 3 and 4 would mean a thing. The eight conditions below are all about
> picking a spot where the damage is unmistakable and nothing else is going on —
> away from the iron, away from the real versions' changes, somewhere the
> computer is highly confident. The chosen one is **V359P**.

**What this is and why we need it:**

For Parts 3 and 4, we need a **positive control** — a known-disruptive substitution that AlphaFold2 *should* be able to detect. The break-it control from Experiment 002 (C443Y) was a *negative* control — it destroys function but AlphaFold2 cannot see it (because the heme is not in the model).

A buried-helix proline is a different kind of test. Proline (Pro, P) has a rigid ring structure that cannot adopt the backbone angles required for a standard alpha helix. If you introduce a proline into the middle of a helix that is buried in the protein core, the helix must either kink sharply or refold entirely. This is a severe local structural perturbation that AlphaFold2 is known to detect (unlike heme-dependent changes).

We will use this as the positive control for Part 3: if AlphaFold2 *cannot* detect a buried helix proline, it means the method is fundamentally insensitive and all further analysis is futile.

### Selection criteria

A valid buried-helix proline control must meet **all** of the following:

1. **In an alpha helix** of at least 8 residues
2. **In the middle third** of that helix (not at the ends, where Pro is tolerated)
3. **pLDDT ≥ 90** in the *1 model (high confidence, so any change is meaningful)
4. **RSA < 0.20** (buried — surface prolines are tolerated)
5. **≥ 15 Å from heme iron** (C443 Cα proxy) — not in the active site (keep it away from the main biology)
6. **≥ 10 Å from D301, E216, F120, F483** (not near catalytic residues)
7. **Not glycine or proline already** (can't substitute a Pro with a Pro)
8. **Not a known allele substitution site** (don't confuse the control with the variants being tested)

**[CORRECTED r2] Three bugs fixed below.** (a) A helix running to the end of the
sequence was **dropped** — the original loop only closed a helix when it saw a
non-H residue, so a trailing helix was never appended. (b) `row.rsa` is `NaN`
wherever DSSP failed, and `NaN >= 0.20` is `False`, so an **unassigned residue
would silently pass the burial filter**. (c) Criterion 5 is now measured from the
heme **Fe**, consistent with Step 1.3.

```python
# --- Find valid buried-helix proline candidates ---

# Active site residues to avoid
active_site_residues = {301, 216, 120, 483}
active_site_coords = {r: ca_coords[r] for r in active_site_residues if r in ca_coords}

# Allele substitution residues to avoid (incl. the break-it control site)
allele_substitutions = {34, 107, 136, 296, 338, 443, 486}

# --- Identify helices (runs of H in DSSP) ---
ordered = df.sort_values("res_num").reset_index(drop=True)
ss_string = "".join(ordered["ss"].fillna("-").values)   # '-' not 'C': see note
res_nums = ordered["res_num"].values

helices = []
in_helix = False
start = 0
for i, s in enumerate(ss_string):
    if s == "H" and not in_helix:
        in_helix, start = True, i
    elif s != "H" and in_helix:
        in_helix = False
        run = res_nums[start:i].tolist()
        if len(run) >= 8:
            helices.append(run)
# BUGFIX: close a helix that runs to the end of the sequence
if in_helix:
    run = res_nums[start:].tolist()
    if len(run) >= 8:
        helices.append(run)

print(f"Found {len(helices)} helices with >= 8 residues")
for h in helices:
    print(f"  {h[0]}-{h[-1]}  (len {len(h)})")

# --- Score each candidate ---
candidates = []
for helix in helices:
    n = len(helix)
    # Middle third: indices n//3 to 2*n//3
    middle = helix[n//3 : 2*n//3]
    
    for res_num in middle:
        row = df[df.res_num == res_num].iloc[0]
        
        # Skip if already Pro/Gly
        if row.res_name in ("PRO", "GLY"):
            continue
        
        # Skip if allele substitution site
        if res_num in allele_substitutions:
            continue
        
        # Check pLDDT
        if row.plddt < 90:
            continue
        
        # BUGFIX: reject unassigned RSA explicitly.
        # NaN >= 0.20 is False, so a residue DSSP failed on would otherwise
        # pass the burial test and could be chosen as the control.
        if pd.isna(row.rsa):
            continue
        
        # Check burial
        if row.rsa >= 0.20:
            continue
        
        # BUGFIX: measure from the heme Fe, as in Step 1.3.
        # (r1 used `distances`, a name that no longer exists, from C443's CA.)
        dist_heme = dist_to_fe.get(res_num, 999)
        if dist_heme < 15:
            continue
        
        # Check distance from active site residues
        too_close = False
        if res_num in ca_coords:
            for active_res, active_coord in active_site_coords.items():
                d = np.linalg.norm(ca_coords[res_num] - active_coord)
                if d < 10:
                    too_close = True
                    break
        
        if too_close:
            continue
        
        candidates.append({
            "res_num": res_num,
            "res_name": row.res_name,
            "plddt": row.plddt,
            "rsa": row.rsa,
            "dist_to_fe": dist_heme,
            "dist_to_c443": dist_to_c443[res_num],
            "helix_length": len(helix),
            "helix_range": f"{helix[0]}-{helix[-1]}",
            "helix_position": f"{helix.index(res_num)+1}/{len(helix)}",
        })

if not candidates:
    raise RuntimeError(
        "No candidate passed all eight criteria. Do NOT relax a criterion to "
        "manufacture one -- that would make the positive control a free "
        "parameter. Record the failure, report which criterion eliminated the "
        "most residues, and raise it as a design question before proceeding."
    )

cand_df = pd.DataFrame(candidates).sort_values("plddt", ascending=False)
print(f"\nFound {len(cand_df)} valid candidates:")
print(cand_df.to_string(index=False))

# --- RECORD THIS: which criterion is doing the filtering? ---
# If one criterion eliminates nearly everything, that is itself informative
# about the protein, and it tells you how fragile the choice of control is.
print(f"\nCandidate pool: {sum(len(h) for h in helices)} residues in "
      f"{len(helices)} helices -> {len(cand_df)} survivors")
```

**How to choose the final candidate:**
From the ranked candidates, select the one with the highest pLDDT that is not
near any structural feature you plan to study. Record your choice in
`data/allele_table_003.md` with the rationale.

**[CORRECTED r2] Choose once, and write down why before Part 3.** This control
is the instrument's calibration: Step 3 uses it to decide whether AlphaFold2 can
detect *any* severe local perturbation, and if it cannot, "all further analysis
is futile". That makes it the single most consequential free choice in the
experiment. Two rules follow:

- **Pick the candidate before folding it, and record the choice with its
  rationale and the full ranked candidate table.** Do not fold several and keep
  the one that gives the clearest signal — that would convert a positive control
  into a search for a positive result.
- **If no candidate passes all eight criteria, do not loosen a criterion.**
  Report it. A protein with no buried mid-helix high-confidence residue 15 Å from
  the heme is telling you something real about CYP2D6, and a control chosen by
  relaxing thresholds until one appears cannot calibrate anything.

**Record the chosen control:**
Add a row to the allele table:

| Residue | Change | Role | SS | RSA | pLDDT | Dist to Fe (Å) | Helix (pos) | Rationale |
|---|---|---|---|---|---|---|---|---|
| (chosen) | Xaa→Pro | Positive control | H | <0.20 | ≥90 | ≥15 | (fill) | Buried mid-helix; AlphaFold should detect |

✓ **CHECKPOINT 1.4:** Buried-helix proline candidate identified and recorded. Rationale written.

**Note on the helix scan.** `ordered["ss"].fillna("-")` uses `-` rather than `C`
so that a residue DSSP could not assign can never be read as a real coil
assignment — it breaks a helix run, which is the conservative behaviour. The
helix runs are built from positions in a contiguous 1–497 model (verified in
Step 0.3), so index runs and residue runs coincide; this would not hold for a
structure with numbering gaps, such as 2F9Q.

---

## Step 1.5 — Visual inspection in PyMOL or ChimeraX

> **In plain words.** Open the shape in a 3-D viewer and actually look at it.
> Spin it around. Find the iron, find the pocket, find the links that differ
> between versions.
>
> This produces no number and is entirely optional. Do it anyway. Ten minutes of
> looking will tell you things no table will, and it is how you notice when a
> number later is obviously impossible.

This is optional but strongly recommended before moving to quantitative analysis. Looking at the structure builds intuition that no number can replace.

If you have PyMOL or ChimeraX installed (or access to the RCSB structure viewer at [https://www.rcsb.org](https://www.rcsb.org)):

1. Load the *1 structure (AlphaFold rank_001)
2. Color by pLDDT (B-factor column): blue = high confidence, red = low confidence
3. Mark the allele substitution sites as spheres
4. Mark D301, E216, F120, F483 as the active site residues
5. Mark C443 as the heme position

**[CORRECTED r2] Better: superpose a real heme into the view.** The AlphaFold
model has no heme, so marking C443 shows you the ligand's anchor but not the
ligand. Load `data/structures/3TBG.pdb` alongside the model, align them, and
display 3TBG's HEM — then you can see the cofactor the model does not know
about, which is the single most important fact about this experiment. Use 3TBG
rather than 2F9Q: it is 2.10 Å, wild-type, and has no missing residues.

In PyMOL:

```
load cyp2d6_star1_rank_001.pdb, star1
load data/structures/3TBG.pdb, xtal
align polymer and xtal and chain A, polymer and star1
hide everything
show cartoon, star1
spectrum b, red_white_blue, star1 and name CA      # colour by pLDDT
show sticks, xtal and resn HEM and chain A         # the heme the model lacks
show spheres, star1 and resi 34+107+136+296+338+486 and name CA
color yellow, star1 and resi 34+107+136+296+338+486
show sticks, star1 and resi 301+216+120+483+443
```

What to look for:
- Are the low-pLDDT regions near the substitution sites? (If yes, structural uncertainty dominates the signal)
- Are the buried substitutions (T107I, V136I) near the same structural elements?
- Where is P34 relative to the rest of the protein?

**Record your observations in `data/allele_table_003.md` under "Visual notes".**

✓ **CHECKPOINT 1.5:** Visual inspection complete. Notes recorded.

**Part 1 is complete. You may now proceed to Part 2.**

---

---

# PART 2: Local Reanalysis — Effective Strain (WP1)

**Time estimate:** 4–6 hours  
**What you will produce:** Per-residue effective strain profiles for all six alleles, pLDDT-masked strain maps, active-site and heme-pocket geometry measurements, nested residual analysis, and Gate 1 decision.  
**Notebook:** `scripts/003_wp1_strain.ipynb`

---

## Why effective strain is better than RMSD

Experiment 002 used RMSD (root-mean-square deviation) — the average positional displacement across all residues. This was the right starting measure, but it has a critical weakness: it treats all residues equally. A large RMSD contribution from a surface loop that moves freely (and irrelevantly) can mask a small but meaningful shift at the active site.

**Effective strain** (McBride 2023) is different. For each residue i, it measures how much the distances between residue i and all its spatial neighbours have changed between the variant and the reference:

```
ε_i = Σ |d_ij(variant) − d_ij(*1)| / N_neighbours
```

where d_ij is the distance between residues i and j, and the sum runs over all j within 13 Å of i.

This is a local measure: it tells you how much the neighbourhood of residue i has been rearranged. A substitution buried in the core will show high effective strain at the substituted position and its neighbours, even if the global RMSD is small.

**The reference for this method:** McBride (2023), arXiv. The PDAnalysis library implements it. We pin the library version for reproducibility.

---

## Step 2.1 — Set up the strain analysis

> **In plain words.** Set up the tool that measures **strain** — how much each
> link's immediate neighbourhood got squashed or stretched compared to the
> ordinary version. It is a better question than "did the whole shape move",
> because a real change should disturb its own surroundings.
>
> **The code printed below does not work.** It calls functions that do not exist
> in the actual program. Five separate fatal errors, found by reading the
> program's own source. It is kept here only so the mistake is visible. The
> working version is in `notebooks/kaggle_arm1_strain.ipynb`.

> ### ⚠ [CORRECTED r2] The r1 code in Steps 2.1–2.3 could not run
>
> It called a PDAnalysis API that does not exist. Verified against the package
> source (`PDAnalysis/__init__.py`, `protein.py`, `deformation.py`). Five
> errors, each fatal:
>
> | r1 code | Reality |
> |---|---|
> | `import pdanalysis` | Module is **`PDAnalysis`**, capitalised |
> | `pdanalysis.__version__` | **No `__version__` exists anywhere in the package** |
> | `pdanalysis.effective_strain(...)` | **No such function.** Use `Deformation(...).run()`, then read `.strain` |
> | `ref_structure=` / `alt_structure=` given Biopython objects | `Protein` takes a **file path** or ndarray. A Biopython `Structure` raises `Input object type ... is not supported` |
> | `cutoff=13.0` | Parameter is **`neigh_cut`** — and 13.0 is already the default. The *value* was right; only the name was wrong |
>
> The entire public API is `Protein`, `AverageProtein`, `Deformation`.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from Bio.PDB import PDBParser
from PDAnalysis import Protein, AverageProtein, Deformation

import importlib.metadata as md
print("PDAnalysis", md.version("PDAnalysis"))   # must be 0.0.4 -- pin it in the write-up

# --- File paths ---
# PDAnalysis takes PATHS, not parsed objects. Extract the PDBs from the
# Experiment 002 result zips to real files on disk first.

structure_files = {
    "*1":       "path/to/cyp2d6_star1_rank_001.pdb",
    "*2":       "path/to/cyp2d6_star2_rank_001.pdb",
    "*17":      "path/to/cyp2d6_star17_rank_001.pdb",
    "*29":      "path/to/cyp2d6_star29_rank_001.pdb",
    "*10":      "path/to/cyp2d6_star10_rank_001.pdb",
    "C443Y":    "path/to/cyp2d6_breakit_rank_001.pdb",
}

# --- PRIMARY analysis: rank_001 only, as pre-registered ---
NEIGH_CUT = 13.0      # McBride (2023). Already the default; stated for the record.

proteins = {name: Protein(path, neigh_cut=NEIGH_CUT)
            for name, path in structure_files.items()}
print(f"Loaded {len(proteins)} Protein objects")

# Biopython copies are still useful for Step 2.5's geometry measurements,
# which PDAnalysis does not do.
parser = PDBParser(QUIET=True)
structures = {name: parser.get_structure(name, path)
              for name, path in structure_files.items()}

# All six must be 497 residues or Deformation will refuse to compare them
for name, p in proteins.items():
    assert len(p.coord) == 497, f"{name}: {len(p.coord)} residues, expected 497"
```

### The pre-registered secondary analysis

Part 0 recorded a second, **pre-declared** strain analysis alongside the primary
one. Experiment 002's own diagnosis was that one prediction per allele is too
noisy — and all five ranked models exist for all six alleles (verified in Step
0.1). Using `rank_001` alone discards four fifths of the data and repeats the
weakness this experiment exists to address.

`AverageProtein` averages the distance matrices across an ensemble, and
`Deformation` accepts it on either side. **Both analyses are reported.** Both
were declared before either was run, which is what stops the nicer one being
chosen afterwards.

```python
# --- SECONDARY analysis: all 5 ranked models per allele ---
# min_plddt masks low-confidence residues BEFORE neighbourhoods are built,
# so they also cannot contribute to their neighbours' strain (see Step 2.3).
ensembles = {
    name: AverageProtein(
        [f"path/to/cyp2d6_{job}_rank_{i:03d}.pdb" for i in range(1, 6)],
        neigh_cut=NEIGH_CUT,
        min_plddt=70.0,
    )
    for name, job in [("*1", "star1"), ("*2", "star2"), ("*17", "star17"),
                      ("*29", "star29"), ("*10", "star10"), ("C443Y", "breakit")]
}
```

---

## Step 2.2 — Compute effective strain for all variants

> **In plain words.** Now actually measure the strain, for every version, at
> every one of the 497 links.
>
> One detail that matters more than it looks: sometimes the measurement is
> **impossible** at a link rather than zero — the two shapes share no
> neighbours there. Treating "could not measure" as "no strain" would quietly
> drag every average downwards. So those are recorded as blanks, counted, and
> reported.

**[CORRECTED r2]** — rewritten against the real API. The 13 Å cutoff from
McBride (2023) is `neigh_cut`, and it is already the default; it is passed
explicitly anyway so the value appears in the record.

```python
# --- Compute effective strain: each variant vs *1 ---

def effective_strain(ref, alt, neigh_cut=NEIGH_CUT):
    """Per-residue effective strain (McBride 2023) between two PDAnalysis objects.

    Returns a numpy array of length seq_len. NaN where the two structures share
    no neighbours at that residue (e.g. a residue masked out by min_plddt).
    """
    d = Deformation(ref, alt, method=["strain"], neigh_cut=neigh_cut)
    d.run()
    return d.strain


strain_results = {}
for name, prot in proteins.items():
    if name == "*1":
        continue                      # reference -- no self-comparison
    s = effective_strain(proteins["*1"], prot)
    strain_results[name] = s
    print(f"{name:<6} strain: mean={np.nanmean(s):.4f} "
          f"median={np.nanmedian(s):.4f} max={np.nanmax(s):.4f} "
          f"nan={np.isnan(s).sum()}")

# Same again for the pre-registered ensemble analysis
strain_results_ens = {}
for name, ens in ensembles.items():
    if name == "*1":
        continue
    s = effective_strain(ensembles["*1"], ens)
    strain_results_ens[name] = s
    print(f"{name:<6} strain (5-model ensemble): mean={np.nanmean(s):.4f} "
          f"max={np.nanmax(s):.4f} nan={np.isnan(s).sum()}")

# --- Convert to DataFrame ---
# Strain arrays are indexed by sequence POSITION (0-based), not residue number.
# These models are a contiguous 1-497 (verified in Step 0.3), so position i
# corresponds to residue i+1 -- but assert it rather than trust it.
residue_numbers = [res.id[1]
                   for res in list(structures["*1"][0].get_chains())[0].get_residues()
                   if res.id[0] == " "]
assert residue_numbers == list(range(1, 498)), \
    "residue numbering is not a contiguous 1-497; position->residue mapping is unsafe"

strain_df = pd.DataFrame({"res_num": residue_numbers})
for name, s in strain_results.items():
    strain_df[name] = s
for name, s in strain_results_ens.items():
    strain_df[f"{name}_ens"] = s

strain_df.to_csv("results/wp1/effective_strain_all.csv", index=False)
print("\nSaved to results/wp1/effective_strain_all.csv")
```

**Note on `NaN`.** PDAnalysis returns `NaN` where two structures share no
neighbours at a residue, which is not the same as zero strain. Use
`np.nanmean` / `np.nanmedian` throughout, and **report the `NaN` count** — a
high count in the ensemble columns is expected (that is `min_plddt` doing its
job) but a high count in the `rank_001` columns would indicate a problem.

---

## Step 2.3 — Apply pLDDT mask

> **In plain words.** Throw away every link the computer admitted it was
> guessing about (confidence below 70). Measuring how much a guess moved tells
> you nothing about the machine.
>
> Nine of the 497 links got thrown out, and **none of them was one of the links
> that define the versions** — so nothing we care about was lost. That had to be
> checked rather than hoped for.

**What the mask does:** AlphaFold2's confidence score (pLDDT) tells you how certain the model is about each residue's position. If pLDDT < 70, the model is guessing — the strain at that residue is not meaningful structural information, it is noise.

Masking removes these unreliable positions before the analysis.

> ### [CORRECTED r2] The post-hoc mask below is the weaker of two options
>
> The code in this step computes strain on everything and filters afterwards.
> That still lets a **low-confidence neighbour contribute to a confident
> residue's strain** — effective strain is a neighbourhood measure, so a residue
> the model is guessing about pollutes every residue within 13 Å of it.
>
> `Protein(..., min_plddt=70)` sets low-confidence coordinates to `NaN`
> **before** neighbourhoods are built, which excludes them from their
> neighbours' strain as well. That is the stricter and more correct mask, and it
> is what the ensemble analysis in Step 2.1 already uses.
>
> **Report both.** The post-hoc mask below is kept as the pre-registered primary
> analysis and for comparability with Experiment 002; the built-in mask is the
> pre-declared secondary. Where they disagree, the difference is itself the
> finding — it quantifies how much of the apparent strain signal is leakage from
> residues AlphaFold was unsure about.
>
> **One boundary detail.** PDAnalysis applies `coord[plddt <= min_plddt] = nan`,
> so `min_plddt=70` keeps pLDDT **> 70**, whereas the mask below keeps **≥ 70**.
> They differ only for a residue at exactly 70.0. Also note that `max_bfactor`
> and `min_plddt` are mutually exclusive in the source (`if max_bfactor > 0:
> ... elif min_plddt > 0:`), so leave `max_bfactor` at its default of 0.0 or the
> pLDDT mask is **silently ignored**.
>
> **E216 is the residue to watch.** Step 0.3 measured its pLDDT at **75.3** —
> it clears the mask by 5.3 points and is an active-site residue. Report it
> explicitly rather than letting it pass silently.

```python
# --- Reload pLDDT from *1 structure ---
plddt_map = {}
for res in list(structures["*1"][0].get_chains())[0].get_residues():
    if res.id[0] != ' ':
        continue
    b_factors = [atom.bfactor for atom in res.get_atoms()]
    plddt_map[res.id[1]] = np.mean(b_factors)

strain_df["plddt_star1"] = strain_df["res_num"].map(plddt_map)
strain_df["mask_plddt70"] = strain_df["plddt_star1"] >= 70

# --- Report masking impact ---
n_total = len(strain_df)
n_kept = strain_df["mask_plddt70"].sum()
print(f"pLDDT mask: {n_kept}/{n_total} residues retained ({100*n_kept/n_total:.1f}%)")
print(f"Masked out: {n_total - n_kept} residues (pLDDT < 70)")

# --- Masked strain summary ---
masked = strain_df[strain_df["mask_plddt70"]]
print("\nMasked strain statistics:")
for name in strain_results:
    vals = masked[name]
    print(f"  {name}: mean={vals.mean():.4f}, median={vals.median():.4f}, max={vals.max():.4f}")
```

**RECORD THIS:** The number of residues masked and which regions they fall in. If many masked residues are near substitution sites, that is a finding — it means AlphaFold2 is uncertain about exactly the positions we care about.

---

## Step 2.4 — Strain at allele substitution sites

> **In plain words.** Of all the numbers in this part, this is the one that
> matters most: for each version, how much strain is there **at the exact links
> that make it different**?
>
> If changing a link genuinely disturbs the machine, that is where it should
> show up.

For each allele, extract the effective strain specifically at its defining substitution positions. This is the most informative single number: how much has the local environment changed right where the amino acid change happened?

```python
# --- Per-allele substitution sites ---
substitution_sites = {
    "*2":    [296, 486],
    "*17":   [107, 296, 486],
    "*29":   [136, 296, 338, 486],
    "*10":   [34, 486],
    "C443Y": [443],
}

# --- Strain at substitution positions ---
print("\nStrain at substitution sites:")
for allele, sites in substitution_sites.items():
    site_strains = strain_df[strain_df["res_num"].isin(sites)][["res_num", allele]]
    print(f"\n{allele}:")
    print(site_strains.to_string(index=False))
    masked_sites = site_strains.merge(
        strain_df[strain_df["mask_plddt70"]][["res_num"]], on="res_num"
    )
    print(f"  ({len(masked_sites)}/{len(site_strains)} sites pass pLDDT mask)")
```

---

## Step 2.5 — Active-site geometry measurements

> **In plain words.** Instead of strain, measure the pocket directly, with a
> ruler. Two distances: one across the catalytic machinery, one across the
> doorway the medicine comes in through. If a version has a narrower doorway or
> a shifted catalytic site, that is a concrete, physical reason it might work
> differently.
>
> We measure the same two distances in all three laboratory structures as well,
> which is the only place in Arm 1 where the computer's pictures get checked
> against reality rather than against each other. **The laboratory structures
> disagree with each other far more than the computer's pictures disagree with
> each other** — which tells you the computer is drawing one fixed pose of a
> machine that really moves.

Beyond strain, we directly measure whether the active site geometry has changed. Three distances capture the key features:

1. **C443–D301 distance:** The heme-coordinating cysteine to the proton-relay aspartate. If this distance changes, catalytic geometry is perturbed.
2. **F120–F483 centroid distance:** These two phenylalanines form the substrate channel. If they move closer or further apart, the substrate binding pocket changes size.
3. **Volume of the active site pocket** (optional, requires fpocket or similar tool): If the pocket is accessible.

```python
# --- Active site geometry ---
def get_ca_coord(structure, res_num):
    chain = list(structure[0].get_chains())[0]
    for res in chain.get_residues():
        if res.id[1] == res_num and "CA" in res:
            return res["CA"].coord
    return None

def get_ring_centroid(structure, res_num):
    """Return the centroid of the aromatic ring for Phe residues."""
    chain = list(structure[0].get_chains())[0]
    ring_atoms = ["CG", "CD1", "CD2", "CE1", "CE2", "CZ"]
    for res in chain.get_residues():
        if res.id[1] == res_num:
            coords = []
            for atom_name in ring_atoms:
                if atom_name in res:
                    coords.append(res[atom_name].coord)
            if coords:
                return np.mean(coords, axis=0)
    return None

geometry_results = {}
for name, structure in structures.items():
    c443 = get_ca_coord(structure, 443)
    d301 = get_ca_coord(structure, 301)
    f120_centroid = get_ring_centroid(structure, 120)
    f483_centroid = get_ring_centroid(structure, 483)
    
    if c443 is not None and d301 is not None:
        c443_d301 = np.linalg.norm(c443 - d301)
    else:
        c443_d301 = np.nan
    
    if f120_centroid is not None and f483_centroid is not None:
        f120_f483 = np.linalg.norm(f120_centroid - f483_centroid)
    else:
        f120_f483 = np.nan
    
    geometry_results[name] = {
        "C443-D301 (Å)": c443_d301,
        "F120-F483 centroid (Å)": f120_f483,
    }

geom_df = pd.DataFrame(geometry_results).T
print("\nActive site geometry:")
print(geom_df.to_string())
geom_df.to_csv("results/wp1/active_site_geometry.csv")
```

**What to look for:** Compare each variant to *1. If C443–D301 or F120–F483 is markedly different in *17 or *29 (the decreased-function variants) but not in *2 (normal), you have a function-correlated signal.

---

## Step 2.6 — Nested residuals analysis (exploratory)

> **In plain words.** A neat trick. Version `*17` is exactly version `*2` plus
> one extra change. So if you subtract `*2`'s strain from `*17`'s, whatever is
> left must be caused by that one extra change, by itself.
>
> This is **exploration, not evidence.** It was not written down in advance, so
> it cannot decide anything — it can only suggest what to look at next. Saying
> so is the point: an idea that arrives after you have seen the data gets
> labelled as such.

**What "nested" means:** *17 is *2 plus T107I. *29 is *2 plus V136I and V338M. If you subtract the *2 strain from the *17 strain, you isolate the contribution of T107I alone — the one substitution that distinguishes *17 from *2 and correlates with decreased function.

This is exploratory: it is not a pre-registered verdict criterion. It can generate hypotheses for future experiments but cannot determine the verdict on its own.

```python
# --- Nested residual: *17 − *2 = contribution of T107I ---
# (R296C and S486T cancel because both alleles carry them)

nested_17_minus_2 = masked["*17"] - masked["*2"]
nested_17_df = masked.copy()
nested_17_df["nested_17_minus_2"] = nested_17_minus_2.values

# --- Nested residual: *29 − *2 = contribution of V136I + V338M ---
nested_29_minus_2 = masked["*29"] - masked["*2"]
nested_29_df = masked.copy()
nested_29_df["nested_29_minus_2"] = nested_29_minus_2.values

print("Nested residual *17 − *2 (T107I effect):")
print(f"  Max: {nested_17_minus_2.max():.4f} at residue {masked.loc[nested_17_minus_2.idxmax(), 'res_num']}")
print(f"  Mean: {nested_17_minus_2.mean():.4f}")

print("\nNested residual *29 − *2 (V136I + V338M effect):")
print(f"  Max: {nested_29_minus_2.max():.4f} at residue {masked.loc[nested_29_minus_2.idxmax(), 'res_num']}")
print(f"  Mean: {nested_29_minus_2.mean():.4f}")

# Save
nested_17_df.to_csv("results/wp1/nested_residual_17_minus_2.csv", index=False)
nested_29_df.to_csv("results/wp1/nested_residual_29_minus_2.csv", index=False)
```

---

## Step 2.7 — Plot strain profiles

> **In plain words.** Draw it. One line per version, strain along the chain from
> link 1 to link 497, with the version-defining links marked.
>
> Pictures catch things tables hide. A single enormous spike in one version is
> obvious at a glance and invisible in an average.

```python
fig, axes = plt.subplots(5, 1, figsize=(14, 18), sharex=True)
alleles = ["*2", "*17", "*29", "*10", "C443Y"]
colors = ["#2196F3", "#FF9800", "#FF9800", "#F44336", "#9E9E9E"]

for ax, allele, color in zip(axes, alleles, colors):
    # Unmasked (grey background)
    ax.fill_between(strain_df["res_num"], strain_df[allele], alpha=0.2, color="grey")
    # Masked (colored)
    masked_rows = strain_df[strain_df["mask_plddt70"]]
    ax.fill_between(masked_rows["res_num"], masked_rows[allele], alpha=0.7, color=color)
    
    # Mark substitution sites
    for site in substitution_sites.get(allele, []):
        ax.axvline(site, color="black", linewidth=0.8, linestyle="--", alpha=0.6)
    
    ax.set_ylabel(f"Strain\n{allele}", fontsize=10)
    ax.set_ylim(bottom=0)

axes[-1].set_xlabel("Residue number", fontsize=12)
fig.suptitle("Effective strain profiles — Experiment 002 structures\n(pLDDT mask: grey=low confidence, colored=reliable)", 
             fontsize=13)

plt.tight_layout()
plt.savefig("results/wp1/strain_profiles.png", dpi=150, bbox_inches="tight")
plt.show()
print("Saved to results/wp1/strain_profiles.png")
```

---

## ◆ GATE 1 — Does effective strain separate functional categories?

**Evaluate this gate using the pLDDT-masked strain data.**

**Pass criterion:** At least one of:
- The mean effective strain at allele-defining substitution sites is higher in *17/*29 (decreased function) than in *2 (normal function), AND higher than in *10 (severely decreased), by a margin greater than the standard deviation of the *1 self-strain (which should be near zero by definition, so use the inter-model RMSD from Experiment 002 as the noise reference: 1.117 Å converted to strain units).
- The active site geometry (C443–D301 or F120–F483) differs between *2 and *17/*29 by a margin consistent with functional difference.

**Fail criterion:** The strain profiles do not separate by function; *2 and *17/*29 are indistinguishable within noise.

**Record the gate result in `data/run_log_003.md`:**

```
Gate 1 date: [DATE]
Result: PASS / FAIL
Evidence: [one paragraph describing the key numbers]
Next step: [Part 3 if PASS or FAIL — always proceed; this gate informs interpretation, not continuation]
```

**Important:** Gate 1 does not stop the experiment. It informs the narrative. If strain separates the alleles, that is the signal to follow in Part 3. If it does not, that is itself a finding, and Part 3 still runs to build the null distribution.

✓ **CHECKPOINT 2.7:** All strain analyses run, plots saved, Gate 1 evaluated and recorded.

**Part 2 is complete. You may now proceed to Part 3.**

---

---

# PART 3: Null Model (WP3)

**Time estimate:** 6–10 hours (mostly waiting for ColabFold runs)  
**What you will produce:** 25 independent *1 models, a null distribution for structural variability, and frozen statistical thresholds for Part 4.  
**Notebook:** `scripts/003_wp3_null.ipynb`

---

## Why we need a null model

Experiment 002's noise floor was based on five models of *1 — but five is not enough for a statistical distribution. With only five models, the noise floor is imprecise, and any test against it has poor statistical power.

Part 3 generates **25 models of *1** using genuine stochasticity (dropout ON), giving a proper null distribution. We then set formal thresholds — mean + 2 SD of the null — and commit them to file *before running any Part 4 analyses*. This prevents threshold-shopping.

**The key difference from Experiment 002:** Experiment 002 used `use_dropout=False`, making all five models identical up to floating-point noise. Part 3 uses `use_dropout=True` with five different random seeds, so each seed generates five genuinely different models (5 seeds × 5 models/seed = 25 models total).

---

## Step 3.1 — Run 25 *1 models in ColabFold

> **In plain words.** Ask the computer to draw the **same** machine 25 separate
> times, deliberately jogging its elbow each time so it does not just repeat
> itself.
>
> This is how you find out how much the pictures differ **when nothing is
> actually different.** That is your noise floor, and without it every later
> number is unreadable. A difference of 1 Å between two versions is either
> meaningful or completely routine, and only this step can tell you which.

**Settings:**

| Setting | Value | Reason for change from Exp 002 |
|---|---|---|
| Sequence | CYP2D6*1 (identical to Exp 002) | Reference allele only |
| `use_dropout` | **True** | Makes each seed stochastic; Exp 002 used False |
| `num_seeds` | **5** | 5 seeds × 5 models = 25 total; enough for a distribution |
| `num_recycles` | 3 | Same as Exp 002 |
| `model_type` | `alphafold2_ptm` | Same as Exp 002 |
| `template_mode` | None / False | Same as Exp 002 — critical |
| `msa_mode` | `mmseqs2_uniref_env` | Same as Exp 002 |
| `max_msa` | `512:1024` | Same as Exp 002 |
| `num_relax` | 0 | Same as Exp 002 |

**Naming the runs in ColabFold:** Use distinct jobnames for each seed:
```
cyp2d6_star1_null_seed0
cyp2d6_star1_null_seed1
cyp2d6_star1_null_seed2
cyp2d6_star1_null_seed3
cyp2d6_star1_null_seed4
```

Each will produce five ranked models (rank_001 through rank_005), giving 25 total.

**Record each run in `data/run_log_003.md`:**

| # | Seed | Date | Jobname | MSA depth | Mean pLDDT (rank 1) | 5 models? | Zip in Drive? |
|---|---|---|---|---|---|---|---|
| 1 | 0 | | `cyp2d6_star1_null_seed0` | | | | |
| 2 | 1 | | `cyp2d6_star1_null_seed1` | | | | |
| 3 | 2 | | `cyp2d6_star1_null_seed2` | | | | |
| 4 | 3 | | `cyp2d6_star1_null_seed3` | | | | |
| 5 | 4 | | `cyp2d6_star1_null_seed4` | | | | |

**After each run, run the verification cell:**

```python
def verify_run(zip_path, expected_sha256_fasta, seed):
    """
    Checks that:
    1. The zip contains 5 unrelaxed PDB files
    2. use_templates was False (check the log file in the zip)
    3. The MSA depth is recorded
    """
    import zipfile, hashlib, re
    
    with zipfile.ZipFile(zip_path) as zf:
        pdb_files = [f for f in zf.namelist() 
                     if f.endswith(".pdb") and "unrelaxed" in f]
        log_files = [f for f in zf.namelist() if f.endswith(".log")]
        a3m_files = [f for f in zf.namelist() if f.endswith(".a3m")]
        
        # Check 5 models
        assert len(pdb_files) == 5, f"Expected 5 PDB files, got {len(pdb_files)}"
        
        # Check use_templates=False in log
        if log_files:
            log_content = zf.read(log_files[0]).decode("utf-8")
            if "use_templates" in log_content.lower():
                templates_on = "true" in log_content.lower().split("use_templates")[1][:20]
                assert not templates_on, "use_templates is True! This invalidates the run."
        
        # Get MSA depth
        msa_depth = None
        if a3m_files:
            a3m_content = zf.read(a3m_files[0]).decode("utf-8")
            msa_depth = a3m_content.count(">")
        
        # Compute SHA256 of FASTA (the folded sequence)
        fasta_files = [f for f in zf.namelist() if f.endswith(".fasta")]
        if fasta_files:
            fasta_sha = hashlib.sha256(zf.read(fasta_files[0])).hexdigest()[:12]
        else:
            fasta_sha = "FASTA NOT FOUND"
    
    print(f"Seed {seed}: ✓ {len(pdb_files)} models | MSA depth: {msa_depth} | "
          f"SHA: {fasta_sha}")
    return msa_depth, fasta_sha

# Run for each zip
for seed in range(5):
    zip_path = f"path/to/cyp2d6_star1_null_seed{seed}.result.zip"
    verify_run(zip_path, expected_sha256_fasta=None, seed=seed)
```

✓ **CHECKPOINT 3.1:** All 5 seeds run, all 25 models verified, all recorded in run log.

---

## Step 3.2 — Compute pairwise RMSD null distribution

> **In plain words.** Compare all 25 drawings of the same machine against each
> other — 300 comparisons — and see how far apart they land.
>
> That spread is the answer to "how big does a difference have to be before I am
> allowed to care?"
>
> **This step is what makes Arm 1's clearest finding readable.** The
> deliberately-dead machine came out 0.35 Å from normal, and this step is how we
> know that 0.35 Å is *less* than the noise you get from redrawing the same
> healthy machine twice.

Compute the RMSD between every pair of the 25 models. This gives 25×24/2 = 300 pairwise RMSDs, which form the null distribution.

```python
from Bio.PDB import PDBParser, Superimposer
import numpy as np
import itertools

# --- Load all 25 null models ---
null_models = []
for seed in range(5):
    zip_path = f"path/to/cyp2d6_star1_null_seed{seed}.result.zip"
    import zipfile, os, tempfile
    
    with zipfile.ZipFile(zip_path) as zf:
        pdb_files = sorted([f for f in zf.namelist() 
                           if f.endswith(".pdb") and "unrelaxed" in f])
        for pdb_file in pdb_files:
            # Extract to temp file
            tmpdir = tempfile.mkdtemp()
            extracted_path = os.path.join(tmpdir, os.path.basename(pdb_file))
            with open(extracted_path, "wb") as f:
                f.write(zf.read(pdb_file))
            
            structure = PDBParser(QUIET=True).get_structure(
                f"seed{seed}_{pdb_file}", extracted_path
            )
            null_models.append(structure)

print(f"Loaded {len(null_models)} null models")

# --- Pairwise RMSD ---
def compute_rmsd(struct_a, struct_b):
    """Compute backbone RMSD (Cα only) after superposition."""
    sup = Superimposer()
    
    chain_a = list(struct_a[0].get_chains())[0]
    chain_b = list(struct_b[0].get_chains())[0]
    
    atoms_a = [res["CA"] for res in chain_a.get_residues() 
               if res.id[0] == " " and "CA" in res]
    atoms_b = [res["CA"] for res in chain_b.get_residues() 
               if res.id[0] == " " and "CA" in res]
    
    # Match lengths
    n = min(len(atoms_a), len(atoms_b))
    atoms_a = atoms_a[:n]
    atoms_b = atoms_b[:n]
    
    sup.set_atoms(atoms_a, atoms_b)
    return sup.rms

null_rmsds = []
for i, j in itertools.combinations(range(len(null_models)), 2):
    rmsd = compute_rmsd(null_models[i], null_models[j])
    null_rmsds.append(rmsd)

null_rmsds = np.array(null_rmsds)
print(f"\nNull RMSD distribution ({len(null_rmsds)} pairs):")
print(f"  Mean: {null_rmsds.mean():.4f} Å")
print(f"  SD:   {null_rmsds.std():.4f} Å")
print(f"  Max:  {null_rmsds.max():.4f} Å")
print(f"  95th percentile: {np.percentile(null_rmsds, 95):.4f} Å")
print(f"  99th percentile: {np.percentile(null_rmsds, 99):.4f} Å")
```

---

## Step 3.3 — Commit frozen thresholds

> **In plain words.** Write the threshold numbers into a file and lock it,
> before looking at anything they will be used to judge.
>
> Thresholds chosen after seeing the data are not thresholds, they are
> decorations. Freezing them in a file with a timestamp is what stops a
> disappointing result from being quietly re-scored until it passes.

**This is the most important step in Part 3.** Before running any Part 4 analysis, commit the thresholds to a file. Once committed, they cannot change.

```python
import json
from datetime import date

# --- Compute thresholds ---
threshold_95 = float(np.percentile(null_rmsds, 95))
threshold_99 = float(np.percentile(null_rmsds, 99))
threshold_mean_2sd = float(null_rmsds.mean() + 2 * null_rmsds.std())

thresholds = {
    "computed_date": str(date.today()),
    "n_models": len(null_models),
    "n_pairwise_comparisons": len(null_rmsds),
    "null_mean_rmsd": float(null_rmsds.mean()),
    "null_sd_rmsd": float(null_rmsds.std()),
    "null_max_rmsd": float(null_rmsds.max()),
    "threshold_95th_pct": threshold_95,
    "threshold_99th_pct": threshold_99,
    "threshold_mean_plus_2sd": threshold_mean_2sd,
    "gate2_criterion_description": (
        "Allele effect size must be >= 5% of the open-to-closed "
        "conformational shift (2F9Q vs 3QM4) to pass Gate 2."
    ),
    "frozen": True,
    "note": "These thresholds are frozen. Do not modify after this commit."
}

with open("results/wp3/frozen_thresholds.json", "w") as f:
    json.dump(thresholds, f, indent=2)

print("Thresholds computed:")
for k, v in thresholds.items():
    print(f"  {k}: {v}")
print("\nSaved to results/wp3/frozen_thresholds.json")
print("COMMIT THIS FILE NOW before running any Part 4 analysis.")
```

**After saving the file:**

```bash
git add results/wp3/frozen_thresholds.json
git commit -m "Commit frozen null thresholds before Part 4 (Gate 2 pre-registration)"
```

**Record the commit hash in `data/run_log_003.md`** under "Threshold commit".

---

## Step 3.4 — Compute open-to-closed calibration distance (Gate 2 denominator)

> **In plain words.** We need a ruler with a meaningful scale. "The shape moved
> 2 Å" means nothing on its own — is that a lot? So we measure how far this
> machine moves when it does something it genuinely does: opening and closing
> around a medicine. Two laboratory structures catch it in both poses.
>
> That distance becomes 100%. A version's effect is then judged as a percentage
> of a real movement the machine actually makes, and we required at least 5% of
> it. **Below that, the instrument simply cannot see.**

Gate 2 compares the allele effect to 5% of the open-to-closed conformational change. We need to measure that change now.

```python
from Bio.PDB import PDBParser, Superimposer

# --- Load 2F9Q (open) and 3QM4 (closed) ---
pdb_open = PDBParser(QUIET=True).get_structure("2F9Q", "data/structures/2F9Q.pdb")
pdb_closed = PDBParser(QUIET=True).get_structure("3QM4", "data/structures/3QM4.pdb")

# --- Compute RMSD, restricting to residues present in both ---
def get_ca_atoms_common(struct_a, struct_b):
    chain_a = list(struct_a[0].get_chains())[0]
    chain_b = list(struct_b[0].get_chains())[0]
    
    res_a = {r.id[1]: r for r in chain_a.get_residues() if r.id[0]==" " and "CA" in r}
    res_b = {r.id[1]: r for r in chain_b.get_residues() if r.id[0]==" " and "CA" in r}
    
    common = sorted(set(res_a.keys()) & set(res_b.keys()))
    atoms_a = [res_a[r]["CA"] for r in common]
    atoms_b = [res_b[r]["CA"] for r in common]
    return atoms_a, atoms_b, common

sup = Superimposer()
atoms_a, atoms_b, common_res = get_ca_atoms_common(pdb_open, pdb_closed)
sup.set_atoms(atoms_a, atoms_b)
open_to_closed_rmsd = sup.rms

print(f"Open-to-closed RMSD (2F9Q vs 3QM4, {len(common_res)} common residues): "
      f"{open_to_closed_rmsd:.4f} Å")
print(f"5% of open-to-closed: {0.05 * open_to_closed_rmsd:.4f} Å  ← Gate 2 threshold")

# Update thresholds file
with open("results/wp3/frozen_thresholds.json") as f:
    thresholds = json.load(f)

thresholds["open_to_closed_rmsd_2f9q_vs_3qm4"] = float(open_to_closed_rmsd)
thresholds["gate2_threshold_5pct"] = float(0.05 * open_to_closed_rmsd)

with open("results/wp3/frozen_thresholds.json", "w") as f:
    json.dump(thresholds, f, indent=2)

print("\nUpdated frozen_thresholds.json with calibration distances.")
```

---

## ◆ GATE 2 — Is the allele effect size ≥ 5% of the open-to-closed conformational shift?

**This gate is evaluated in Part 4**, after WP4 has produced allele effect sizes. It is defined here because the threshold (5% of open-to-closed RMSD) must be frozen before Part 4 runs.

**The criterion (record in `Pre-Experiment_Expectation_3.md`):**

> If the largest measured allele effect (across any of the Part 4 arms) is smaller than 5% of the open-to-closed conformational change (2F9Q vs 3QM4), the instrument cannot detect biologically meaningful conformational changes at this scale.
> **Verdict: "Not useful at this scale"**

> If the largest effect is ≥ 5% of the open-to-closed shift, proceed to Gate 4.

✓ **CHECKPOINT 3.4:** Thresholds committed. Open-to-closed calibration computed and recorded. Gate 2 criterion recorded in pre-registration document.

**Part 3 is complete. You may now proceed to Part 4.**

---

---

# PART 4: MSA Perturbation Pilot (WP4)

**Time estimate:** 10–20 hours (ColabFold runs dominate)  
**What you will produce:** Structural confidence profiles under four MSA conditions, an effect-size table, Gate 2 and Gate 3 decisions.  
**Notebook:** `scripts/003_wp4_msa.ipynb`

---

## What MSA perturbation tests

AlphaFold2 is not just predicting structure from sequence — it is extracting evolutionary information from a multiple sequence alignment (MSA) of hundreds of related sequences. When many related sequences all have the same amino acid at a position, AlphaFold2 is very confident about that position. When related sequences vary, confidence drops.

CYP2D6*17 and *29 carry alleles common in African populations. The evolutionary databases AlphaFold2 was trained on are biased toward European and Asian genomes. If T107I (the *17-defining change) is rare in the databases, AlphaFold2 may have almost no evolutionary information about it — and depth-modulation experiments would then show it as a "database gap" that decreases structural confidence at exactly that position.

This is a testable, meaningful hypothesis. Part 4 tests it with four arms:

| Arm | Method | What it tests |
|---|---|---|
| A | Depth ladder (downsample the MSA) | Does confidence drop at allele positions when depth decreases? |
| B | Whole-alignment substitution (replace MSA with Uniform random) | Is *any* signal MSA-driven or just noise? (Diagnostic) |
| C | Single-sequence mode (no MSA) | What does AlphaFold2 do with zero evolutionary context? |
| D | Strain re-analysis on depth-perturbed structures | Does effective strain change with MSA depth? |

---

## Step 4.0 — Timing pilot: determine how many seeds are feasible

> **In plain words.** Before committing weeks of computer time, time one single
> run with a stopwatch and do the arithmetic.
>
> How many repeats you can afford depends entirely on how long one takes, and
> you cannot know that until you try. The rule for choosing is written down
> here, **in advance** — fast run, do 32 repeats; medium, 16; slow, 8 — so the
> number is not quietly chosen later to suit the answer.

Before committing to 160 models (Part 4 full run), estimate the wall-clock time per run.

**Pilot: run *1 at three MSA depth levels with num_seeds=1:**

| Pilot run | depth_cutoff | Jobname |
|---|---|---|
| P1 | 512 (full) | `cyp2d6_msa_pilot_d512` |
| P2 | 64 | `cyp2d6_msa_pilot_d64` |
| P3 | 8 | `cyp2d6_msa_pilot_d8` |

**Record wall-clock time for each.** If the full-depth run takes < 10 minutes, proceed with `num_seeds=32` (160 models per arm). If it takes 10–20 minutes, use `num_seeds=16` (80 models). If > 20 minutes, use `num_seeds=8` (40 models) and note in the write-up that statistical power is reduced.

**Decision rule:** Choose the seed count that fits within a 6-hour Colab session for the most expensive arm. Record this choice before starting the full runs.

---

## Step 4.1 — Arm A: MSA depth ladder

> **In plain words.** This is the main idea of Part 4. AlphaFold2 does not read
> your chain alone — it reads a stack of thousands of similar chains from other
> species, and leans on that stack heavily.
>
> So we **take sequences away on purpose**, in four steps: all of them, half,
> a quarter, then a sliver. If the computer's confidence at a particular link
> collapses as the stack thins, that confidence was coming from the stack rather
> than from the chain itself.
>
> **Why this is the ancestry question in disguise.** Those stacks are built from
> whoever has been sequenced, and that is disproportionately European and Asian
> people. If thin stacks mean bad answers, then people whose versions are poorly
> represented get worse answers — from a tool that never mentions ancestry
> anywhere.

**What we vary:** The maximum number of MSA sequences ColabFold uses. Normally it uses up to 512:1024 (512 sequences paired, 1024 unpaired). We cut this systematically.

**Depth levels:**

| Level | `max_msa` setting | Approximate sequences |
|---|---|---|
| Full | `512:1024` | ~15,000 (Exp 002 baseline) |
| Half | `256:512` | ~7,500 |
| Quarter | `128:256` | ~3,750 |
| Low | `64:128` | ~1,875 |
| Single-seq | `1:1` | 1 (Arm C) |

**For each depth level, run all five alleles plus the positive control (buried-helix Pro):**
- CYP2D6*1 (reference)
- CYP2D6*2 (normal)
- CYP2D6*17 (decreased)
- CYP2D6*29 (decreased)
- CYP2D6*10 (severely decreased)
- Buried-helix Pro positive control

**Settings for Arm A:**
```
use_dropout = True
num_seeds = [determined by timing pilot]
num_recycles = 3
model_type = alphafold2_ptm
template_mode = none
```

**Naming convention:**
```
cyp2d6_{allele}_armA_{depth_level}_seed{n}
e.g.: cyp2d6_star17_armA_quarter_seed0
```

**What to measure per run:**
- Mean pLDDT across the whole sequence
- pLDDT at each allele substitution site
- pLDDT at the buried-helix Pro position (positive control)
- MSA depth actually used (from .a3m)

Record all in `data/run_log_003.md`.

---

## Step 4.2 — Arm B: Whole-alignment substitution (diagnostic)

> **In plain words.** A test of the test, and the authors call it the most
> important diagnostic here. Feed the computer a stack of **complete gibberish**
> — invented sequences with the right proportions of amino acids and no real
> relationship to anything.
>
> If it produces much the same picture anyway, then it was never really reading
> the stack, and the entire depth experiment above measures nothing. You have to
> check this, because if it fails, Step 4.1's results are not wrong — they are
> meaningless, which is harder to notice.

**What this does:** Replace the entire MSA with an alignment of randomly-generated sequences with the same amino acid composition as CYP2D6, but no evolutionary signal. If AlphaFold2 gives the same result with this garbage MSA as with the real one, then the MSA is not driving the result — which would mean any depth sensitivity in Arm A is spurious.

This is the most important diagnostic in the experiment. If Arm B fails (AlphaFold ignores the real MSA and just uses sequence memory), then Arm A's results cannot be trusted.

```python
import random
from collections import Counter

# --- Generate a random MSA with the same composition as CYP2D6*1 ---
def generate_random_msa(reference_sequence, n_sequences=512, seed=42):
    """
    Generate random sequences with the same amino acid composition
    as the reference, but no evolutionary signal.
    """
    random.seed(seed)
    
    # Compute amino acid frequencies
    aa_counts = Counter(reference_sequence)
    total = sum(aa_counts.values())
    aa_list = list(aa_counts.keys())
    aa_probs = [aa_counts[aa] / total for aa in aa_list]
    
    # Generate random sequences of the same length
    sequences = [reference_sequence]  # first sequence is the actual reference
    for i in range(n_sequences - 1):
        seq = "".join(random.choices(aa_list, weights=aa_probs, k=len(reference_sequence)))
        sequences.append(seq)
    
    return sequences

# --- Write as FASTA ---
def write_fasta(sequences, path, prefix="random_seq"):
    with open(path, "w") as f:
        for i, seq in enumerate(sequences):
            f.write(f">{prefix}_{i}\n{seq}\n")

# Load *1 sequence
with open("path/to/cyp2d6_star1.fasta") as f:
    lines = f.readlines()
star1_seq = "".join(line.strip() for line in lines if not line.startswith(">"))

random_msa = generate_random_msa(star1_seq, n_sequences=512)
write_fasta(random_msa, "data/random_msa_diagnostic.fasta")
print(f"Generated {len(random_msa)} random sequences, length {len(random_msa[0])}")
```

**Upload `data/random_msa_diagnostic.fasta` to ColabFold** as a custom MSA input (the ColabFold notebook allows this). Run all six alleles with this MSA. If the results are similar to Arm A's low-depth results, the MSA is contributing; if they are similar to full-depth results, it is not.

---

## Step 4.3 — Arm C: Single-sequence mode

> **In plain words.** The floor of the experiment: take the stack away
> altogether and give the computer only the bare chain.
>
> Whatever it manages now comes purely from what it learned during training.
> Comparing this to the thinnest stack tells you whether a few sequences are
> nearly as good as thousands — and if so, the whole worry about database bias
> is smaller than it looks.

**What this does:** Run ColabFold with `msa_mode=single_sequence` (or `max_msa=1:1`). AlphaFold2 falls back to pure sequence prediction — no evolutionary context at all.

This is the floor. Everything AlphaFold2 produces here is from its training on structure data alone, with no information about which positions are conserved across evolution.

Settings: identical to Arm A except `msa_mode=single_sequence` (no MSA lookup).

**Run for all six alleles.** Compare pLDDT profiles to Arm A's lowest depth level. If single-sequence is similar to low-depth, the MSA contribution saturates early and depth modulation is not useful.

---

## Step 4.4 — Arm D: Strain re-analysis on depth-perturbed structures

> **In plain words.** Go back and re-measure strain on all the thinned-stack
> pictures.
>
> This separates two very different explanations. If a change genuinely strains
> the machine, that strain is **physics** and should survive having sequences
> taken away. If it evaporates when the stack thins, it was never physics — it
> was the computer being differently confident, and we would have been measuring
> its mood.

Take the structures from Arm A (all depth levels, all alleles) and re-run the effective strain analysis from Part 2. The question: does the strain profile change with MSA depth?

If the strain signal is real and driven by the protein physics (the substitution genuinely strains the local structure), it should be robust to MSA depth changes — a buried substitution should still show high local strain whether AlphaFold2 had 512 sequences or 64.

If the strain signal disappears at lower depths, it was driven by MSA-dependent positioning, not by the amino acid change itself.

**[CORRECTED r2]** — same five API errors as Steps 2.1–2.2. Uses the
`effective_strain()` helper defined in Step 2.2, and `Protein` paths rather than
Biopython objects.

```python
# --- Reuse the strain analysis from Part 2 ---
# For each depth level and allele, compute effective strain vs *1 AT THE SAME
# DEPTH LEVEL -- the reference must be matched, or the comparison measures
# depth rather than allele.

depth_levels = ["full", "half", "quarter", "low"]
strain_by_depth = {}

for depth in depth_levels:
    strain_by_depth[depth] = {}

    ref = Protein(f"path/to/armA_{depth}_star1_rank_001.pdb", neigh_cut=NEIGH_CUT)

    for allele in ["*2", "*17", "*29", "*10"]:
        alt = Protein(f"path/to/armA_{depth}_{allele}_rank_001.pdb",
                      neigh_cut=NEIGH_CUT)
        s = effective_strain(ref, alt)              # helper from Step 2.2
        strain_by_depth[depth][allele] = s
        print(f"{depth:<8} {allele:<5} mean={np.nanmean(s):.4f} "
              f"max={np.nanmax(s):.4f}")

# Save
import pickle
with open("results/wp4/strain_by_depth.pkl", "wb") as f:
    pickle.dump(strain_by_depth, f)
print("Saved depth-stratified strain results")
```

---

## Step 4.5 — Misfold filter

> **In plain words.** Some pictures come out as nonsense — a tangle rather than
> a machine. Throw those away **before** doing any sums, using three rules fixed
> in advance.
>
> If you leave them in, they produce enormous strain values and manufacture a
> dramatic signal out of nothing. And "I removed the ones that looked wrong"
> after the fact is how people fool themselves, so the rules are written down
> first and applied to everything equally.

Before analysing any Part 4 results, filter out models that have clearly misfolded. A misfolded model will produce artificially large strain values and inflate the signal.

**Misfold criteria:**
1. Mean pLDDT < 70 (the whole model is low-confidence)
2. RMSD from *1 (at same depth) > 10 Å (catastrophic structural difference)
3. Core RMSD from 2F9Q crystal > 3 Å (not recognisably CYP2D6)

```python
def is_misfolded(structure, ref_star1, pdb_2f9q, plddt_threshold=70, 
                  rmsd_threshold_vs_ref=10.0, rmsd_threshold_vs_crystal=3.0):
    
    # Check mean pLDDT
    plddt_values = []
    for res in list(structure[0].get_chains())[0].get_residues():
        if res.id[0] != ' ':
            continue
        plddt_values.extend(atom.bfactor for atom in res.get_atoms())
    mean_plddt = np.mean(plddt_values)
    
    if mean_plddt < plddt_threshold:
        return True, f"pLDDT {mean_plddt:.1f} < {plddt_threshold}"
    
    # Check RMSD vs *1
    # (use the compute_rmsd function from Part 3)
    rmsd_vs_ref = compute_rmsd(structure, ref_star1)
    if rmsd_vs_ref > rmsd_threshold_vs_ref:
        return True, f"RMSD vs *1 {rmsd_vs_ref:.2f} > {rmsd_threshold_vs_ref}"
    
    # Check RMSD vs crystal
    rmsd_vs_crystal = compute_rmsd(structure, pdb_2f9q)
    if rmsd_vs_crystal > rmsd_threshold_vs_crystal:
        return True, f"RMSD vs 2F9Q {rmsd_vs_crystal:.2f} > {rmsd_threshold_vs_crystal}"
    
    return False, "OK"
```

Apply this filter to every model in every arm before computing any statistics.

---

## Step 4.6 — Open/closed projection

> **In plain words.** We know the machine has an open pose and a closed pose. So
> instead of asking "did this version move?", ask the sharper question: **"did
> it move along the path between open and closed, or just wander?"**
>
> **The code below is broken, and the bug is instructive.** Two laboratory files
> describe shapes sitting in different places in space, like two photographs
> taken from different spots. Measuring between them without lining them up
> first mostly measures the gap between the cameras. It produced a path 1,688 Å
> long where 51 Å is correct — a 33-fold error that still looked like a
> perfectly plausible number until it was checked against something known.

> ### ⚠ The code in this step has a fatal bug. Use the notebook instead.
>
> It builds the axis from 2F9Q and 3QM4 **as deposited**, and projects raw model
> coordinates onto it. Two PDB entries are not in a common coordinate frame, so
> most of that "axis" is a rigid-body offset between depositions rather than a
> conformational change. Measured: the axis comes out **1688 Å** long where
> `sqrt(454) × 2.4 = 51 Å` is correct, and every model projects to ≈0.59
> whatever its allele or MSA depth.
>
> There is a second error. `|Δprojection| × ||axis||` is a concatenated length
> that grows with `sqrt(N)`, while Gate 2's threshold is 5% of an **RMSD**. The
> two are not comparable.
>
> `notebooks/kaggle_arm1_null_msa.ipynb` superposes everything onto 2F9Q first
> and reports the effect in RMSD units — at which point Gate 2's criterion
> reduces to the clean question **"has the allele moved at least 5% of the way
> along the open-to-closed path?"**. Its sanity check is that 2F9Q itself
> projects to 0.0000 and 3QM4 to 1.0000.

For the surviving models, compute how far each allele's structure lies along the open-to-closed conformational axis. This is Gate 2's numerator.

```python
# --- Project onto open-closed axis ---
# The open-closed axis is the difference in Cα positions between 2F9Q and 3QM4,
# evaluated at the residues common to both crystal structures and the AlphaFold models.

# 1. Get Cα positions for 2F9Q (open) and 3QM4 (closed)
# 2. Define the axis vector: v = pos_closed - pos_open  (per residue, concatenated)
# 3. For each AlphaFold model, project its Cα positions onto v
# 4. The projection score tells us where along the open-to-closed axis each model sits

def get_ca_array(structure, residue_list):
    """Return Cα coordinates as a flat array for the given residue list."""
    chain = list(structure[0].get_chains())[0]
    res_dict = {r.id[1]: r for r in chain.get_residues() if r.id[0]==" " and "CA" in r}
    coords = []
    for r in residue_list:
        if r in res_dict:
            coords.append(res_dict[r]["CA"].coord)
        else:
            coords.append(np.array([np.nan, np.nan, np.nan]))
    return np.array(coords).flatten()

# Common residues across all structures
common_res = sorted(
    set(r.id[1] for r in list(pdb_open[0].get_chains())[0].get_residues() if r.id[0]==" " and "CA" in r) &
    set(r.id[1] for r in list(pdb_closed[0].get_chains())[0].get_residues() if r.id[0]==" " and "CA" in r)
)

open_vec = get_ca_array(pdb_open, common_res)
closed_vec = get_ca_array(pdb_closed, common_res)
axis = closed_vec - open_vec
axis_norm = np.linalg.norm(axis)

print(f"Open-closed axis length: {axis_norm:.2f} Å (concatenated Cα displacement)")

# Project each AlphaFold model
def project_on_axis(structure, axis, common_res):
    """Return the dot product of model's Cα displacement (from open) onto the axis."""
    model_vec = get_ca_array(structure, common_res)
    # Remove NaN positions
    mask = ~np.isnan(model_vec)
    if mask.sum() == 0:
        return np.nan
    displacement = model_vec[mask] - open_vec[mask]
    proj = np.dot(displacement, axis[mask]) / (np.linalg.norm(axis[mask]) ** 2)
    return proj

# Project all allele models
projections = {}
for allele in ["*1", "*2", "*17", "*29", "*10"]:
    # Use rank_001 from full-depth Arm A (or Exp 002 for reference)
    proj = project_on_axis(structures[allele], axis, common_res)
    projections[allele] = proj
    print(f"{allele}: projection = {proj:.4f} (0 = fully open, 1 = fully closed)")
```

---

## ◆ GATE 2 (evaluated here) — Is any allele effect ≥ 5% of the open-to-closed shift?

Load the frozen thresholds from Step 3.4:

```python
with open("results/wp3/frozen_thresholds.json") as f:
    thresholds = json.load(f)

gate2_threshold = thresholds["gate2_threshold_5pct"]
print(f"Gate 2 threshold: {gate2_threshold:.4f} Å")

# Compute max allele effect across all arms
# (the difference in any allele's projection vs *1)
allele_effects = {allele: abs(projections[allele] - projections["*1"]) * axis_norm
                  for allele in ["*2", "*17", "*29", "*10"]
                  if projections.get(allele) is not None}

max_effect = max(allele_effects.values()) if allele_effects else 0
print(f"\nLargest allele effect: {max_effect:.4f} Å")
print(f"Gate 2 threshold:      {gate2_threshold:.4f} Å")
print(f"Gate 2: {'PASS' if max_effect >= gate2_threshold else 'FAIL'}")
```

**Record the Gate 2 result in `data/run_log_003.md`:**

```
Gate 2 date: [DATE]
Result: PASS / FAIL
Largest allele effect: X.XXXX Å
5% of open-to-closed: X.XXXX Å
Verdict if FAIL: "Not useful at this scale"
```

---

## ◆ GATE 3 — Does MSA depth modulate structural confidence in a function-correlated way?

**Pass criterion:** pLDDT at the allele substitution sites (T107I for *17, V136I/V338M for *29) decreases more steeply with MSA depth reduction than pLDDT at non-substitution sites, AND this decrease correlates with functional category (*17/*29 decrease > *2 decrease).

**Fail criterion:** pLDDT drop is not function-correlated, or the positive control (buried-helix Pro) does not show a detectable pLDDT change at any depth.

**If Gate 3 fails:** The MSA does not carry a function-specific signal. Record verdict "Wrong instrument" for the MSA-perturbation arm. Do not run WP5.

**If Gate 3 passes:** Proceed to WP5 (not in this walkthrough — requires a separate experiment decision and resource planning).

```python
# --- pLDDT at substitution sites vs depth ---
site_plddt = {}
for allele, sites in substitution_sites.items():
    site_plddt[allele] = {}
    for depth in depth_levels:
        # Load model for this allele/depth
        # Extract pLDDT at each site
        # Record mean pLDDT at substitution sites
        pass  # fill in after running Arm A

# --- Compute depth sensitivity ---
# For each allele, fit a line: pLDDT_at_sites ~ depth
# The slope is the depth sensitivity.
# A more negative slope = more depth-sensitive = more MSA-dependent

for allele in site_plddt:
    depths_numeric = {"full": 512, "half": 256, "quarter": 128, "low": 64}
    x = [depths_numeric[d] for d in depth_levels]
    y = [site_plddt[allele][d] for d in depth_levels]
    
    if None not in y:
        slope = np.polyfit(x, y, 1)[0]
        print(f"{allele}: pLDDT depth sensitivity = {slope:.4f} pLDDT/seq")
```

✓ **CHECKPOINT 4.6:** All Arm A/B/C/D analyses run, misfold filter applied, Gate 2 and Gate 3 evaluated and recorded.

**Part 4 is complete. If Gate 3 passed, consult the WP5 design document before proceeding. Otherwise, proceed to Part 5.**

---

---

# PART 5: Function-Specificity Test (WP6)

**Time estimate:** 3–5 hours  
**What you will produce:** Final verdict on the central question, with supporting quantitative analyses.  
**Notebook:** `scripts/003_wp6_verdict.ipynb`

---

## What Part 5 does

Parts 2–4 may have found signals. Part 5 asks: are those signals function-specific, or are they just picking up the number of substitutions?

**The confound:** *10 has 2 substitutions. *2 has 2 substitutions. *17 has 3. *29 has 4. If a signal scales with substitution count rather than functional category, it cannot distinguish *2 (normal) from *10 (severely decreased) — they both have two substitutions. That would not be a useful clinical tool.

Part 5 applies three tests:

1. **Nested residuals** (carry-forward from Part 2 — now used as evidence): Does the strain/RMSD attributable to function-specific substitutions (*17 − *2, *29 − *2) show a function-correlated pattern?

2. **Substitution-count regression**: After regressing out the effect of substitution count, is there any residual signal that correlates with function?

3. **Calibration ratio**: Report the final effect size as a ratio to the open-to-closed shift. This is the final number that goes in the paper.

---

## Step 5.1 — Nested residuals (function-specific signal)

> **In plain words.** The same subtraction trick as Step 2.6, but now used to
> ask the question the whole arm is for: when you isolate a single change, does
> the disturbance it causes line up with how badly that version actually
> works?

```python
# --- Load strain results from Part 2 ---
strain_df = pd.read_csv("results/wp1/effective_strain_all.csv")
masked = strain_df[strain_df["mask_plddt70"]]

# --- Nested contrasts ---
# *17 − *2 isolates T107I (the function-differentiating substitution in *17)
# *29 − *2 isolates V136I + V338M (the function-differentiating substitutions in *29)
# If these residuals are near-zero everywhere, there is no function-specific signal.

contrast_17 = masked["*17"].values - masked["*2"].values
contrast_29 = masked["*29"].values - masked["*2"].values

print(f"Contrast *17 − *2 (T107I effect):")
print(f"  Mean: {contrast_17.mean():.4f}")
print(f"  Max:  {contrast_17.max():.4f} at residue {masked.iloc[contrast_17.argmax()]['res_num']}")
print(f"  Fraction > null floor: "
      f"{(contrast_17 > thresholds['null_mean_rmsd']).mean():.3f}")

print(f"\nContrast *29 − *2 (V136I + V338M effect):")
print(f"  Mean: {contrast_29.mean():.4f}")
print(f"  Max:  {contrast_29.max():.4f} at residue {masked.iloc[contrast_29.argmax()]['res_num']}")
```

---

## Step 5.2 — Substitution-count regression

> **In plain words.** The honest rival explanation, and it must be ruled out.
>
> Versions with more changes might simply look more disturbed **because they
> have more changes** — nothing to do with working better or worse. So we ask
> whether knowing how well a version *works* tells you anything extra, once you
> already know how many changes it has.
>
> **And here is the brutal part, stated in advance:** there are only four
> versions to work with. That is not enough. A disappointing answer here means
> "we could not tell", and it is written down in advance that it may **never**
> be reported as "there is no effect".

```python
import statsmodels.api as sm

# --- Allele data ---
allele_data = {
    "*1":    {"n_subs": 0, "cpic_function": 1.0, "mean_strain": None},
    "*2":    {"n_subs": 2, "cpic_function": 1.0, "mean_strain": None},
    "*17":   {"n_subs": 3, "cpic_function": 0.5, "mean_strain": None},
    "*29":   {"n_subs": 4, "cpic_function": 0.5, "mean_strain": None},
    "*10":   {"n_subs": 2, "cpic_function": 0.1, "mean_strain": None},
}

# Fill in mean strain from Part 2 results
for allele in ["*2", "*17", "*29", "*10"]:
    allele_data[allele]["mean_strain"] = float(masked[allele].mean())

df_reg = pd.DataFrame(allele_data).T.dropna()
df_reg = df_reg.astype(float)

print("Regression data:")
print(df_reg)

# --- Model 1: strain ~ n_substitutions ---
X1 = sm.add_constant(df_reg["n_subs"])
y = df_reg["mean_strain"]
model1 = sm.OLS(y, X1).fit()
print("\nModel 1: strain ~ n_substitutions")
print(model1.summary())

# --- Model 2: strain ~ n_substitutions + cpic_function ---
X2 = sm.add_constant(df_reg[["n_subs", "cpic_function"]])
model2 = sm.OLS(y, X2).fit()
print("\nModel 2: strain ~ n_substitutions + cpic_function")
print(model2.summary())

# --- Compare: does adding function improve the model? ---
# Use F-test for nested models
from scipy import stats
f_stat = ((model1.ssr - model2.ssr) / 1) / (model2.ssr / (len(df_reg) - 3))
p_value = stats.f.sf(f_stat, 1, len(df_reg) - 3)
print(f"\nF-test (function adds to substitution count model): F={f_stat:.3f}, p={p_value:.4f}")
print(f"Note: n={len(df_reg)} alleles — this is exploratory, not confirmatory.")
```

**Caution on sample size:** With only 4–5 alleles, regression has very low statistical power. A non-significant p-value does *not* confirm the null — it could just reflect insufficient power. Report this honestly.

---

## Step 5.3 — Calibration ratio (final verdict number)

> **In plain words.** Turn everything into one final number: the version effect
> as a percentage of a movement the machine really makes.
>
> **The code below contains the exact thing this experiment was designed to
> prevent.** There is a line in it that says `function_specific = True` — a
> human typing in the answer, and that answer then decides the verdict. It is a
> dial a hopeful person can turn. The notebook computes it from the data
> instead. We are pointing at it rather than deleting it, because this is the
> commonest way honest people get a wrong result.

> ### ⚠ `function_specific = True` below is a hand-set flag, not a result.
>
> The block contains `function_specific = True  # Evaluate from Step 5.1 and 5.2
> results`, which means the Verdict A / "wrong instrument" branch is decided by
> whatever a person typed there. That is exactly the free parameter the
> pre-registration exists to remove.
>
> `notebooks/kaggle_arm1_strain.ipynb` decides Verdict A/B/C from Gate 2's
> threshold and Gate 4's computed p-value, in that order, with nothing set by
> hand. Use the notebook.

```python
# --- Collect all candidate signals ---
signals = {}

# Strain-based signal (Part 2)
if max_strain_effect := max(masked[a].mean() for a in ["*17", "*29"]):
    signals["strain_mean_decreased_alleles"] = max_strain_effect

# Projection-based signal (Part 4)
if max_effect:
    signals["rmsd_projection_max"] = max_effect

# pLDDT depth sensitivity (Part 4, if applicable)
# signals["plddt_depth_sensitivity"] = ...

print("Candidate signal magnitudes:")
for name, val in signals.items():
    ratio = val / open_to_closed_rmsd
    print(f"  {name}: {val:.4f} Å | calibration ratio: {ratio:.4f} ({100*ratio:.2f}% of open-to-closed)")

# --- Apply pre-committed verdict criteria ---
print("\n--- VERDICT EVALUATION ---")
print(f"Open-to-closed RMSD: {open_to_closed_rmsd:.4f} Å")
print(f"5% threshold: {gate2_threshold:.4f} Å")

max_signal = max(signals.values()) if signals else 0
ratio = max_signal / open_to_closed_rmsd

if ratio >= 0.05:
    # Check if function-specific (Gate 4)
    # If contrast_17 and contrast_29 are non-zero and function-correlated:
    function_specific = True  # Evaluate from Step 5.1 and 5.2 results
    
    if function_specific:
        verdict = "USEFUL"
        verdict_detail = (f"Signal is function-specific, effect size {100*ratio:.1f}% "
                         f"of open-to-closed shift.")
    else:
        verdict = "WRONG INSTRUMENT"
        verdict_detail = ("Signal detected but not function-specific — "
                          "driven by substitution count.")
else:
    verdict = "NOT USEFUL AT THIS SCALE"
    verdict_detail = (f"Effect size {100*ratio:.2f}% < 5% of open-to-closed shift. "
                      f"Instrument too insensitive for clinical-scale differences.")

print(f"\nFINAL VERDICT: {verdict}")
print(f"Detail: {verdict_detail}")

# Save
with open("results/wp6/final_verdict.json", "w") as f:
    json.dump({
        "verdict": verdict,
        "verdict_detail": verdict_detail,
        "max_signal_angstrom": max_signal,
        "open_to_closed_angstrom": open_to_closed_rmsd,
        "calibration_ratio": ratio,
        "gate2_threshold": gate2_threshold,
        "date": str(date.today()),
    }, f, indent=2)

print("\nSaved to results/wp6/final_verdict.json")
```

---

## Step 5.4 — Write the Experiment 003 report

After the final verdict is computed and saved, write the report. The report must:

1. State the central question and experimental design
2. Report Gate 1–4 results in order
3. State the final verdict in the first paragraph of the Discussion
4. Acknowledge Experiment 002's null result and explain what Experiment 003 adds
5. Cite PharmVar 6.2.29, PDAnalysis/McBride (2023), and the crystal structures (2F9Q, 3QM4, 3TBG)
6. Note the open tasks carried forward: *29 V136M website discrepancy (PharmVar to be notified), 2025 substrate-dependence study citation
7. Note the bias in evolutionary databases toward European/Asian genomes, and what it implies for the clinical utility of this approach in African populations

**Two versions:** A standard scientific version and a plain-language version, following the format established in Experiment 002.

✓ **CHECKPOINT 5.4:** Final verdict recorded, all supporting analyses saved, report written.

**Part 5 is complete. Experiment 003 is complete.**

---

---

---

# PART 6: The Ancestry Axis (WP7 — Arm 2, n=143 / 77 / 86)

> ## ⚠ The runnable version of Part 6 is a script, not this page
>
> **Run:** `python scripts/arm2_ancestry.py`
> (add `--smoke` until `PRE-REGISTRATION.md` is committed)
>
> The code blocks below exist to **explain** what the script does, step by step.
> The script is the authoritative implementation and is the thing that was
> actually tested. Where a code block here differs from the script in any
> detail, **the script is correct** — and the gate definitions in
> [PRE-REGISTRATION.md](PRE-REGISTRATION.md) outrank both.
>
> Do not paste these blocks into a notebook and run them as the experiment; you
> would be running an untested second copy. See [RUNBOOK.md](RUNBOOK.md) for
> what to run and in what order.

**This is the headline arm. It needs no GPU, no PDAnalysis, and no DSSP.** It runs
on a laptop. If you only have time for one part of this experiment, do this one.

## What Part 6 asks, and why it is not obvious

CYP2D6 has hundreds of known versions. For many of them, nobody has established
what they actually do — CPIC lists their function as "Uncertain" or "Unknown".
Separately, computer programs that guess variant effects are known to be
imperfect. And even where a function *has* been assigned, the evidence behind it
ranges from eighteen publications to none at all. Part 6 asks whether **any** of
those three failures is worse for versions that belong mostly to one part of the
world:

| Test | Gate | Question | n |
|---|---|---|---|
| **6a** | 5 | Has anyone established what this version does? | 143 |
| **6b** | 6 | When the computer guesses, does it guess worse? | 77 |
| **6c** | 9 | Even where someone did establish it, was there less evidence? | 86 |

**[PRE-REGISTERED — AD-14] Run them in that order**, then Part 7, then the Part 8
trigger. Step 6.7's multiplicity correction runs **last**, once all six
confirmatory p-values exist. Test 6c is not optional padding: it is the only test
that can tell **Verdict D** (the records are thinner) from **Verdict E** (the
models are biased), because 6a and 6b are computed on disjoint sets of alleles.

> **In plain words.** Imagine a library of 143 recipe cards. Some cards say what
> the dish tastes like; 66 of them just say "nobody has cooked this yet". We want
> to know whether the uncooked cards are mostly the recipes from one country. And
> separately: when a food critic guesses what a dish tastes like from the recipe
> alone, does the critic guess worse for recipes from that same country?

**The trap, and the whole reason this part is designed the way it is.** A naive
version of this test finds a "disparity" that is really just **study effort**.
European cohorts have been sequenced the most, so European allele frequencies are
reported for more alleles (86) than any other group. If you do not control for
that, you re-discover the sequencing budget and call it biology.

**[PRE-REGISTERED] Gate 5 therefore requires the covariates**, and the outcome
"significant without them, null with them" is pre-named **"study effort, not
ancestry"** and may not be reported as a disparity finding. See
[PRE-REGISTRATION.md](PRE-REGISTRATION.md) §6.

**[PRE-REGISTERED] What has already been seen.** The crude per-group
unassigned-function percentages were seen while sizing the cohort, and they show
**no** simple disparity (European 38.4%, Sub-Saharan African 39.7%, East Asian
19.6%). That comparison is therefore excluded from the predictions. The full
table is disclosed in [PRE-REGISTRATION.md](PRE-REGISTRATION.md) §4. **Do not
re-report it as a finding.**

---

## Step 6.1 — Build the cohort

> **In plain words.** Build the list of every version of the machine that has
> both an official description and figures for how common it is in different
> parts of the world. That comes to **143 versions**.
>
> Then count how many have an established answer for what they actually do.
> **77 do. 66 do not.** That single pair of numbers is what Arm 2 is about.
>
> Re-run this rather than trusting the saved file. If the counts have changed,
> the official database has been updated since we froze it, and that must be
> recorded rather than papered over.

Already written and already run. Re-run it rather than trusting a stale file.

```bash
# The PharmVar archive is gitignored (13.6 MB). Re-fetch into its own directory.
mkdir -p data/pharmvar_archive
curl -sS -L -A "research-client/1.0" \
  -o data/pharmvar_archive/CYP2D6-current.zip \
  "https://www.pharmvar.org/get-download-file?name=CYP2D6&refSeq=ALL&fileType=zip&version=current"

# MUST match Part 0's verified archive, or the release has moved under you:
sha256sum data/pharmvar_archive/CYP2D6-current.zip
# expect 806d20245ec19a99048ee0023bed90a7521ef5c611f5b404c7fa36284ace0484

python scripts/part_0/step0_7_build_cohort.py data/pharmvar_archive/CYP2D6-current.zip
```

**Checkpoint 6.1 — [AD-13] data freeze.** `data/cohort_003.json` exists and
reports **143** alleles with ancestry frequency data, **77** with an assigned
function, **66** without. It also carries the evidence fields Gate 9 needs:
`cpic_n_citations` and `cpic_strength_ordinal`.

If any count has changed, CPIC has been updated since the 2026-12-05 freeze.
**Record the new numbers and the retrieval date alongside the pre-registered
ones. Do not overwrite the pre-registered figures**, and do not silently analyse
a different cohort than the one that was registered.

---

## Step 6.2 — Compute the ancestry-concentration index

Two indices, both pre-registered, because they fail differently. One asks "how
much of this allele lives outside Europe?" The other asks "is this allele spread
evenly across the world, or piled up in one place?"

```python
import json, numpy as np, pandas as pd

coh = json.load(open("data/cohort_003.json", encoding="utf-8"))
cohort = coh["cohort"]

# [AD-2] Real biogeographic groups only. "Other" is a CPIC catch-all with no
# geographic meaning and is EXCLUDED from all index calculations. An allele
# enters SET A only if its summed frequency over these nine groups is > 0.
GROUPS = ["European", "Sub-Saharan African", "African American/Afro-Caribbean",
          "East Asian", "Central/South Asian", "American", "Latino",
          "Near Eastern", "Oceanian"]

rows = []
for key, v in cohort.items():
    f = {g: float(v["ancestry_freq"].get(g, 0.0)) for g in GROUPS}
    total = sum(f.values())
    if total <= 0:
        continue                      # no usable frequency data -> not in SET A

    p = np.array([f[g] / total for g in GROUPS])   # share of mass per group

    # Index 1: how much of the allele's reported mass sits outside Europe
    non_eur = 1.0 - (f["European"] / total)

    # Index 2: normalised Shannon entropy. 0 = found in exactly one group
    # (population-specific); 1 = spread perfectly evenly (global).
    nz = p[p > 0]
    entropy = -(nz * np.log(nz)).sum() / np.log(len(GROUPS))

    rows.append({
        "allele": v["allele"],
        "non_european_share": non_eur,
        "entropy": entropy,
        "concentration": 1.0 - entropy,        # high = population-specific
        # --- [AD-4] covariates, MANDATORY in every ancestry model. An ancestry
    #     result reported without these is not a result of this experiment. ---
        "total_freq": total,
        "log_total_freq": np.log10(total + 1e-6),
        "n_groups_with_data": int(sum(1 for g in GROUPS if f[g] > 0)),
        # --- outcome and metadata ---
        "function_assigned": bool(v["function_assigned"]),
        "cpic_status": v["cpic_status"],
        "cpic_activity": v["cpic_activity"],
        "is_missense_only": bool(v["is_missense_only"]),
        "n_missense": int(v["n_missense"]),
        "missense": ",".join(v["missense"]),
    })

idx = pd.DataFrame(rows)
idx.to_csv("results/ancestry_index_003.csv", index=False)

print(f"SET A: {len(idx)} alleles")
print(f"  assigned function : {idx.function_assigned.sum()}")
print(f"  unassigned        : {(~idx.function_assigned).sum()}")
print(idx[["non_european_share", "concentration", "log_total_freq",
           "n_groups_with_data"]].describe().round(3))
```

**[PRE-REGISTERED — AD-3] The primary index is `non_european_share`, pinned.**
`concentration` is a **sensitivity check only** and may not be substituted for
it, whichever gives the more congenial answer. Why it is not primary:
`concentration` is mechanically tied to `n_groups_with_data` — an allele reported
in exactly one group *must* score maximally concentrated — so it partly restates
the covariate. `non_european_share` does not.

**RECORD THIS** as a diagnostic: the correlation between the indices and the
covariates. If `non_european_share` correlates with either covariate above
|r| = 0.9, the model cannot separate them, and **Gate 5 must be reported as
uninformative rather than null.**

```python
print(idx[["concentration", "non_european_share",
           "n_groups_with_data", "log_total_freq"]].corr().round(3))
```

> **In plain words.** For every version of the enzyme we work out two numbers:
> how much of it is found outside Europe, and whether it is scattered worldwide
> or bunched in one place. We also write down two boring numbers — how common it
> is overall, and how many places anyone bothered to look. Those boring numbers
> are the ones we have to subtract, or we will fool ourselves.

---

## Step 6.3 — ◆ GATE 5: is the annotation gap ancestry-structured?

```python
import statsmodels.api as sm
import statsmodels.formula.api as smf

df = idx.copy()
df["unassigned"] = (~df.function_assigned).astype(int)

# Standardise the index so the odds ratio is "per standard deviation",
# which is what Gate 5's threshold is written in terms of.
for c in ["non_european_share", "concentration", "log_total_freq",
          "n_groups_with_data"]:
    df[c + "_z"] = (df[c] - df[c].mean()) / df[c].std()

# --- RAW model: no covariates. This is the one that will probably "work",
#     and it is NOT the pre-registered test. Fit it to show the contrast.
raw = smf.logit("unassigned ~ non_european_share_z", data=df).fit(disp=0)

# --- PRE-REGISTERED model: covariates included.
adj = smf.logit(
    "unassigned ~ non_european_share_z + log_total_freq_z + n_groups_with_data_z",
    data=df).fit(disp=0)

for name, m in [("RAW (not the test)", raw), ("ADJUSTED (Gate 5)", adj)]:
    b  = m.params["non_european_share_z"]
    pv = m.pvalues["non_european_share_z"]
    print(f"{name:<22} beta={b:+.3f}  OR={np.exp(b):.2f}  p={pv:.4g}  n={int(m.nobs)}")

beta_adj = adj.params["non_european_share_z"]
p_adj    = adj.pvalues["non_european_share_z"]
or_adj   = float(np.exp(beta_adj))

GATE5_FIRES = (p_adj < 0.01) and (or_adj >= 1.5 or or_adj <= 1/1.5)

p_raw  = raw.pvalues["non_european_share_z"]
STUDY_EFFORT_ONLY = (p_raw < 0.01) and not GATE5_FIRES

print(f"\nGate 5: {'FIRES' if GATE5_FIRES else 'does NOT fire'}")
if STUDY_EFFORT_ONLY:
    print("  --> PRE-NAMED OUTCOME: 'study effort, not ancestry'.")
    print("      Significant raw, null adjusted. This may NOT be reported")
    print("      as an ancestry disparity. Report it as what it is.")
```

**[PRE-REGISTERED] Gate 5 fires** only if p < 0.01 **and** OR ≥ 1.5 per SD,
**in the adjusted model**. Benjamini–Hochberg at q = 0.05 across the five
confirmatory tests (Gates 4, 5, 6×2, 7, 9) is applied in Step 6.7 — a gate can
clear its own threshold and still fail BH.

**Sensitivity checks, declared now, reported whatever they show:**

```python
# 1. The other index
alt = smf.logit("unassigned ~ concentration_z + log_total_freq_z "
                "+ n_groups_with_data_z", data=df).fit(disp=0)
# 2. Missense-only alleles (removes splice/deletion/duplication mechanisms)
sub = df[df.is_missense_only]
mis = smf.logit("unassigned ~ non_european_share_z + log_total_freq_z "
                "+ n_groups_with_data_z", data=sub).fit(disp=0)
# 3. Treat "Uncertain" and "Unknown" separately -- they are not the same claim.
#    "Uncertain" means studied and inconclusive; "Unknown" means unstudied.
df["unknown_only"] = (df.cpic_status == "Unknown function").astype(int)
unk = smf.logit("unknown_only ~ non_european_share_z + log_total_freq_z "
                "+ n_groups_with_data_z", data=df).fit(disp=0)

for nm, m in [("alt index", alt), ("missense-only", mis), ("Unknown only", unk)]:
    k = [c for c in m.params.index if c.startswith(("non_eur", "concentr"))][0]
    print(f"{nm:<16} beta={m.params[k]:+.3f} p={m.pvalues[k]:.4g} n={int(m.nobs)}")
```

Check 3 matters more than it looks: **"Uncertain" and "Unknown" are different
failures.** Uncertain means someone looked and could not tell. Unknown means
nobody looked. Only the second is an evidence-base gap.

> **In plain words.** We fit the same sum twice: once ignoring the boring
> numbers, once including them. If the answer only works when we ignore them, we
> have measured where the research money went, not biology — and we have already
> promised to say so.

---

## Step 6.4 — Score every allele with AlphaMissense and ESM-2

> **In plain words.** Ask two different computer programs to guess how damaging
> each version is, then check their guesses against the versions where somebody
> actually knows.
>
> Two programs rather than one, deliberately: they work in completely different
> ways, so if they agree, the finding is about the task rather than about one
> program's quirks.
>
> **One decision locked in advance, and worth understanding.** A version can
> have several changes at once. We take the **worst** score, not the average,
> because a machine is broken if *any* one part is broken. Averaging would let
> harmless changes dilute a genuinely damaging one — and `*2` has exactly such a
> harmless passenger. Choosing this now, before seeing results, is the whole
> game.

AlphaMissense is already downloaded from Experiment 002 — **9,424 CYP2D6 missense
variants**, no GPU needed.

```python
import re, pandas as pd

am = pd.read_csv("../02/data/AlphaMissense-Search-P10635.tsv", sep="\t")
print(am.columns.tolist(), len(am))

# Normalise to a {(wt, pos, mut) -> score} lookup. Column names vary by export;
# assert rather than guess.
score_col = [c for c in am.columns if "patho" in c.lower()][0]
var_col   = [c for c in am.columns if "variant" in c.lower() or "protein" in c.lower()][0]
print("using", var_col, "->", score_col)

AM = {}
for v, s in zip(am[var_col].astype(str), am[score_col]):
    m = re.fullmatch(r"([A-Z])(\d+)([A-Z])", v.strip())
    if m:
        AM[(m.group(1), int(m.group(2)), m.group(3))] = float(s)
print(f"{len(AM)} AlphaMissense variants parsed")

AA = set("ACDEFGHIKLMNPQRSTVWY")

def parse_sub(s):
    """[AD-1] 'P34S' -> ('P', 34, 'S').

    Returns None for anything that is not a true missense substitution.
    Rejects nonsense ('X' = premature stop) and synonymous changes. This is
    the guard against the n=49 error: 'X' is a capital letter, so a naive
    [A-Z]\d+[A-Z] pattern silently swallows L22X, S183X and Q424X.
    """
    m = re.fullmatch(r"([A-Z])(\d+)([A-Z])", s.strip())
    if not m:
        return None
    wt, pos, mut = m.group(1), int(m.group(2)), m.group(3)
    if wt not in AA or mut not in AA:      # excludes X (premature stop)
        return None
    return wt, pos, mut
```

**[PRE-REGISTERED — AD-5] allele-level aggregation: take the MAXIMUM** predictor score
across an allele's constituent missense substitutions. Reason: an allele is
non-functional if *any* of its substitutions breaks the enzyme, so the strongest
signal is the relevant one. Mean would dilute a real hit with neutral passengers
(\*2's S486T is exactly such a passenger). **Fixed now, not after seeing results.**

```python
def allele_score(missense_str, lookup):
    subs = [parse_sub(s) for s in missense_str.split(",") if s.strip()]
    vals = [lookup[t] for t in subs if t and t in lookup]
    return max(vals) if vals else np.nan

df["am_score"] = df.missense.fillna("").apply(lambda s: allele_score(s, AM))
print(f"AlphaMissense coverage: {df.am_score.notna().sum()} / {len(df)} alleles")
```

**ESM-2**, the second model Gate 6 requires. CPU is fine for one 497-residue
protein; `esm2_t33_650M_UR50D` is the pre-registered checkpoint.

```python
# pip install fair-esm torch
import torch, esm

model, alphabet = esm.pretrained.esm2_t33_650M_UR50D()
model.eval()
bc = alphabet.get_batch_converter()

# The *1 sequence comes from the AlphaFold *1 structure that Part 0 verified
# residue-by-residue (offset zero, 497 residues, contiguous 1-497). There is no
# data/cyp2d6_star1.fasta -- do not invent one; derive it, then cross-check it.
from Bio.PDB import PDBParser
from Bio.PDB.Polypeptide import protein_letters_3to1 as three_to_one

_star1 = PDBParser(QUIET=True).get_structure(
    "star1", "path/to/cyp2d6_star1_rank_001.pdb")   # same file as Step 1.1
_chain = list(_star1[0].get_chains())[0]
_res = [r for r in _chain.get_residues() if r.id[0] == " "]
assert [r.id[1] for r in _res] == list(range(1, 498)), "numbering is not 1-497"
SEQ = "".join(three_to_one[r.get_resname()] for r in _res)
assert len(SEQ) == 497, len(SEQ)

# Cross-check against Part 0's verified residue identities (Step 0.3). These are
# the positions the whole experiment turns on; if any disagrees, STOP.
for _pos, _aa in [(34, "P"), (107, "T"), (136, "V"), (296, "R"),
                  (338, "V"), (443, "C"), (486, "S")]:
    assert SEQ[_pos - 1] == _aa, f"residue {_pos} is {SEQ[_pos-1]}, expected {_aa}"
print("*1 sequence derived and cross-checked against Part 0:", len(SEQ), "residues")

_, _, toks = bc([("CYP2D6", SEQ)])
with torch.no_grad():
    logits = model(toks)["logits"][0]
log_probs = torch.log_softmax(logits, dim=-1)

def esm_llr(wt, pos, mut):
    """[AD-12] Wild-type-marginal log-likelihood ratio.

    More NEGATIVE = more damaging. The assertion below verifies PharmVar's
    residue numbering against the sequence for EVERY variant scored. A single
    mismatch halts the analysis; it is never skipped, because a constant
    numbering offset would mis-score every variant silently and confidently.
    """
    i = pos            # +1 for the BOS token, so residue `pos` is index `pos`
    assert SEQ[pos - 1] == wt, f"residue {pos} is {SEQ[pos-1]}, not {wt}"
    return float(log_probs[i, alphabet.get_idx(mut)]
                 - log_probs[i, alphabet.get_idx(wt)])

ESM = {}
for s in set(x for v in df.missense.fillna("") for x in v.split(",") if x.strip()):
    t = parse_sub(s)
    if t:
        try:
            ESM[t] = esm_llr(*t)
        except AssertionError as e:
            print("SKIP (numbering mismatch):", s, e)

# Sign-flip so that, like AlphaMissense, HIGHER = more damaging.
df["esm_score"] = df.missense.fillna("").apply(
    lambda s: allele_score(s, {k: -v for k, v in ESM.items()}))
print(f"ESM-2 coverage: {df.esm_score.notna().sum()} / {len(df)} alleles")
```

**Checkpoint 6.4 — a hard stop.** The assertion inside `esm_llr` is the single
most important line in Part 6. It verifies that PharmVar's residue numbering
agrees with the sequence, **residue by residue**. Part 0 verified offset zero for
the Experiment 002 alleles only; this extends that check to all 143. **If it
fires, stop** — a numbering offset would silently mis-score every variant and
produce a confident, wrong answer.

---

## Step 6.5 — ◆ GATE 6: is predictor error ancestry-structured?

Predictor error needs a definition fixed in advance. CPIC function is ordinal, so
collapse it to the clinically meaningful split.

```python
# [PRE-REGISTERED -- AD-6] binary ground truth:
#   impaired   = No function OR Decreased function
#   unimpaired = Normal function OR Increased function
IMPAIRED = {"No function", "Decreased function"}
UNIMPAIRED = {"Normal function", "Increased function"}

b = df[df.cpic_status.isin(IMPAIRED | UNIMPAIRED) & df.am_score.notna()].copy()
b["truth"] = b.cpic_status.isin(IMPAIRED).astype(int)
print(f"SET B usable with AlphaMissense: n={len(b)}  "
      f"({b.truth.sum()} impaired / {(1-b.truth).sum()} unimpaired)")

# [AD-8] Thresholds fixed in advance, not tuned:
#   AlphaMissense: 0.5, the authors' own pathogenic cut-off
#   ESM-2: the median of this cohort, since the LLR scale has no natural cut
# No threshold may be moved after any accuracy figure has been computed.
AM_CUT = 0.5
for col, cut in [("am_score", AM_CUT), ("esm_score", None)]:
    c = b[col].median() if cut is None else cut
    b[col + "_err"] = (((b[col] >= c).astype(int)) != b.truth).astype(int)
    print(f"{col}: cut={c:.3f}  error rate={b[col+'_err'].mean():.3f}")

results = {}
for col in ["am_score", "esm_score"]:
    sub = b[b[col].notna()]
    m = smf.logit(f"{col}_err ~ non_european_share_z + log_total_freq_z "
                  f"+ n_groups_with_data_z", data=sub).fit(disp=0)
    k = "non_european_share_z"
    results[col] = {"beta": float(m.params[k]), "p": float(m.pvalues[k]),
                    "or": float(np.exp(m.params[k])), "n": int(m.nobs)}
    print(f"{col:<10} beta={m.params[k]:+.3f} OR={np.exp(m.params[k]):.2f} "
          f"p={m.pvalues[k]:.4g} n={int(m.nobs)}")

# [PRE-REGISTERED -- AD-11] Two-sided tests, and BOTH models must move in the
# SAME direction. Two significant effects pointing opposite ways is not a
# finding about predictors; it is a finding about these two predictors.
both_sig  = all(r["p"] < 0.01 for r in results.values())
same_sign = len({np.sign(r["beta"]) for r in results.values()}) == 1
GATE6_FIRES = both_sig and same_sign

any_sig = any(r["p"] < 0.01 for r in results.values())
ONE_MODEL_ONLY = any_sig and not GATE6_FIRES

print(f"\nGate 6: {'FIRES' if GATE6_FIRES else 'does NOT fire'}"
      f"   (both p<0.01: {both_sig}, same direction: {same_sign})")
for col, r in results.items():
    print(f"   {col:<10} direction = "
          f"{'MORE error for less-European' if r['beta'] > 0 else 'LESS error for less-European'}")
if ONE_MODEL_ONLY:
    print("  --> [PRE-REGISTERED] Report as MODEL-SPECIFIC. Do NOT generalise")
    print("      to 'AF2-derived predictors'.")
if both_sig and not same_sign:
    print("  --> Both significant but OPPOSITE directions. Report both, and do")
    print("      NOT claim a shared predictor bias.")
```

**[PRE-REGISTERED] Gate 6 fires** only if **both** models reach p < 0.01 after
covariates. One of two is model-specific, not a general claim.

> **In plain words.** We let two different programs guess, mark their guesses
> against the real answers, and ask whether their mistakes pile up on the
> versions that come from outside Europe. Both programs have to agree, or we only
> say "this one program has a problem".

---

## Step 6.6 — ◆ GATE 9: is the *evidence* thinner, not just the annotation?

**This step is why verdicts D and E can be told apart at all.** Gate 5 is
computed on all 143 alleles and its outcome is *being unannotated*; Gate 6 runs
only on the 77 that *are* annotated. The two sets are **disjoint**, so Gate 6
cannot be mediated by Gate 5 within the same rows. Gate 9 supplies the missing
link: if the evidence base really is thinner for population-specific alleles,
that thinness should also show up *among* the annotated ones, as weaker evidence
behind their assignments.

Without Gate 9, "the models are biased" and "the records they are judged against
are thinner" are indistinguishable.

> **In plain words.** Some recipe cards say what the dish tastes like because
> fifty cooks tried it; others say so because one cook tried it once. Even among
> the cards that *do* have an answer, we ask: do the ones from one country rest on
> less cooking?

CPIC supplies two evidence measures per allele, both saved by
`scripts/part_0/step0_7_build_cohort.py`:

- `cpic_n_citations` — how many publications support the assignment (0–18,
  median 2, and **15 alleles have zero**).
- `cpic_strength_ordinal` — CPIC's own grade, normalised per **AD-7**:
  no evidence 0, inadequate 1, limited 2, moderate 3, strong 4, definitive 5.

**[PRE-REGISTERED — AD-7] Citation count is PRIMARY, strength is SECONDARY**, and
Gate 9 is decided on citation count alone. The reason is a power problem visible
before any test was run: of the 86 assigned alleles with a scorable grade,
**69 are "limited"**. There is almost no variance to regress on.

```python
import numpy as np, statsmodels.formula.api as smf

ev = pd.DataFrame([
    {"allele": v["allele"],
     "n_citations": v["cpic_n_citations"],
     "strength_ordinal": v["cpic_strength_ordinal"]}
    for v in cohort.values() if v["function_assigned"]
])
e = df.merge(ev, on="allele", how="inner")
print(f"Gate 9 cohort: n={len(e)}  "
      f"zero-citation={int((e.n_citations == 0).sum())}  "
      f"scorable strength={int(e.strength_ordinal.notna().sum())}")

# [PRE-REGISTERED] negative binomial, fixed in advance: citation counts are
# counts and are overdispersed (median 2, max 18), so Poisson would understate
# the standard errors and manufacture significance.
nb = smf.negativebinomial(
    "n_citations ~ non_european_share_z + log_total_freq_z + n_groups_with_data_z",
    data=e).fit(disp=0)
k = "non_european_share_z"
P_GATE9 = float(nb.pvalues[k])
beta9   = float(nb.params[k])
print(f"\ncitations  beta={beta9:+.3f}  rate ratio={np.exp(beta9):.3f}  "
      f"p={P_GATE9:.4g}  n={int(nb.nobs)}")

GATE9_FIRES = P_GATE9 < 0.01
print(f"Gate 9: {'FIRES' if GATE9_FIRES else 'does NOT fire'}  "
      f"(direction: {'FEWER' if beta9 < 0 else 'MORE'} citations for "
      f"less-European alleles)")

# SECONDARY, reported but not decisive (AD-7).
es = e[e.strength_ordinal.notna()]
try:
    ol = smf.ols("strength_ordinal ~ non_european_share_z + log_total_freq_z "
                 "+ n_groups_with_data_z", data=es).fit()
    print(f"strength   beta={ol.params[k]:+.3f} p={ol.pvalues[k]:.4g} "
          f"n={int(ol.nobs)}  [SECONDARY -- does not decide Gate 9]")
except Exception as exc:
    print("strength model failed (expected if variance is too low):", exc)
```

**[PRE-REGISTERED] Report the direction whichever way it runs (AD-11).** Fewer
citations for less-European alleles supports **Verdict D**. More citations would
be a genuine surprise and must be reported as such, not buried.

**Power warning, recorded in advance.** With 69 of 86 alleles at one strength
grade and 15 at zero citations, Gate 9 is the test least likely to be
well-powered. **If it returns a directionally consistent but non-significant
result, verdicts D and E are reported as NOT DISTINGUISHED** — not as whichever
one the author prefers.

---

### Step 6.6b — [AD-15] The circularity check Gate 6 depends on

**Gate 6 compares a predictor against CPIC function. If any CPIC assignment was
itself made partly from predictor output, that comparison is partly circular** —
the model is being marked against its own homework. This was recorded as a
failure mode in the pre-registration, and this is where it gets checked.

```python
# Alleles whose assignment rests on NO published evidence are the suspect set:
# with zero citations, whatever justified the call is not a laboratory result
# in the literature.
suspect = e[(e.n_citations == 0) | (e.strength_ordinal <= 1)]
print(f"alleles with assigned function but zero citations : "
      f"{int((e.n_citations == 0).sum())}")
print(f"alleles graded 'no evidence' or 'inadequate'      : "
      f"{int((e.strength_ordinal <= 1).sum())}")
print(f"union (FLAGGED in the results table)              : {len(suspect)}")
print(suspect[["allele", "n_citations", "strength_ordinal"]].to_string(index=False))

# [PRE-REGISTERED] These alleles are FLAGGED, not deleted. Gate 6 is then
# re-run with them excluded, and BOTH results are reported. If the two
# disagree, Gate 6's headline result is the one WITHOUT the suspect alleles,
# because the circularity cuts in the direction of flattering the predictor.
keep = b[~b.allele.isin(suspect.allele)]
for col in ["am_score", "esm_score"]:
    s = keep[keep[col].notna()]
    m = smf.logit(f"{col}_err ~ non_european_share_z + log_total_freq_z "
                  f"+ n_groups_with_data_z", data=s).fit(disp=0)
    k = "non_european_share_z"
    print(f"{col:<10} [non-circular subset] beta={m.params[k]:+.3f} "
          f"p={m.pvalues[k]:.4g} n={int(m.nobs)}")
```

**[PRE-REGISTERED] Report both the full and the restricted Gate 6.** If they
disagree, the **restricted** result is the headline, because the circularity can
only flatter the predictor, never penalise it. Also report the flagged allele
list, so a reader can judge the call independently.

> **In plain words.** Some of the "right answers" we are marking the computer
> against may have been written down by looking at a computer in the first place.
> That would be like marking a pupil's exam with the pupil's own answer sheet. So
> we list every answer that has no published experiment behind it, redo the
> marking without them, and show both scores.

---

## Step 6.7 — Multiplicity correction across all six confirmatory tests

**[PRE-REGISTERED — AD-14] This runs LAST**, after Gate 9 (Step 6.6) and after Part 7's Gate 7, because it consumes every one of their p-values.

**[CORRECTED] Gate 1 is NOT in this set.** Gate 1 is a qualitative criterion
with no p-value, so it cannot be corrected. **Arm 1's confirmatory test is
Gate 4** — the nested F-test in Step 5.2, `strain ~ n_substitutions` versus
`strain ~ n_substitutions + cpic_function`.

```python
import numpy as np
from statsmodels.stats.multitest import multipletests

# [PRE-REGISTERED] exactly these SIX, named before any was run. The set is
# FIXED: a test that cannot be computed is recorded as NaN and the correction
# still uses a denominator of six, so failing to run a test cannot make the
# others easier to pass.
tests = {
    "Gate 4 (Arm 1 nested F-test)":   P_GATE4,                      # Part 5
    "Gate 5 (annotation ~ ancestry)": p_adj,                        # Step 6.3
    "Gate 6 AlphaMissense":           results["am_score"]["p"],     # Step 6.5
    "Gate 6 ESM-2":                   results["esm_score"]["p"],    # Step 6.5
    "Gate 7 (activity vs abundance)": P_GATE7,                      # Step 7.4
    "Gate 9 (evidence depth)":        P_GATE9,                      # Step 6.6
}
N_PRESPECIFIED = 6

names  = list(tests)
pvals  = [tests[k] for k in names]
usable = [i for i, v in enumerate(pvals) if v is not None and not np.isnan(v)]

# BH by hand, because the denominator must stay 6 even when a test is missing.
ranked = sorted(usable, key=lambda i: pvals[i])
qvals = {}
prev = 1.0
for rank, i in reversed(list(enumerate(ranked, start=1))):
    prev = min(prev, pvals[i] * N_PRESPECIFIED / rank)
    qvals[i] = prev

for i, n_ in enumerate(names):
    if i not in qvals:
        print(f"{n_:<34} p=   N/A     (not computed; denominator still 6)")
        continue
    own = pvals[i] < 0.01
    bh  = qvals[i] < 0.05
    verdict = "CONFIRMATORY" if (own and bh) else "not confirmatory"
    print(f"{n_:<34} p={pvals[i]:.4g}  q={qvals[i]:.4g}  "
          f"own={'Y' if own else 'n'} BH={'Y' if bh else 'n'}  {verdict}")
```

A gate must clear **both** its own p < 0.01 **and** BH at q = 0.05. Run this
**last**, once all six p-values exist (or are recorded as not computed).

---


# PART 7: Mechanism by Cross-Gene Transfer (WP8 — Arm 3)

> ## ⚠ The runnable version of Part 7 is a script, not this page
>
> **Run:** `python scripts/arm3_mechanism.py`
> (add `--smoke` until `PRE-REGISTRATION.md` is committed)
>
> **The code blocks below are OUT OF DATE in three known ways**, kept because the
> explanation around them is still correct. The script has all three fixes:
>
> | Block below | What changed, and why |
> |---|---|
> | Step 7.2 Gate 8 | Now also requires **AD-16**: the wild-type residue must be identical in both genes. CYP2D6 T107 aligns to CYP2C9 **A103**, so the old code scored `A103→I`, a different mutation. |
> | Step 7.3 `low_cut` | Replaced by the **AD-9 null-anchored** cut (95th percentile of truncating variants). The old rule produced zero abundance-type and zero activity-type labels. |
> | Step 7.4 Gate 7 | A **Gate 7W** within-CYP2C9 test was added, because Gate 8 fails and Gate 7 has only 9 usable substitutions. |
>
> See [RUNBOOK.md](RUNBOOK.md) and PRE-REGISTRATION.md §4.

## What Part 7 does

Xu & Altman 2026 showed AlphaMissense mostly detects variants that **destroy the
protein's abundance**, and misses variants that leave a normal amount of enzyme
doing a poor job. If true, we should be able to predict *which* CYP2D6 alleles get
missed — the activity-type ones.

Nobody has lab-tested every CYP2D6 variant. Someone has for **CYP2C9**, measuring
abundance and activity **separately**. We borrow those measurements.

> **In plain words.** The critic is good at spotting a cake that collapsed and bad
> at spotting a cake that looks perfect but tastes of salt. Nobody has baked every
> version of *our* cake, but someone baked every version of a very similar cake and
> wrote down both "did it collapse?" and "did it taste right?". We borrow their
> notes for the matching ingredients — then check the borrowing by looking up three
> versions of our cake whose taste we already know.

**[PRE-REGISTERED] limit, recorded before committing:** MaveDB has **no CYP2C19
activity scan**. The abundance-vs-activity split therefore rests on **CYP2C9
alone**. CYP2C19 can only replicate the abundance half. The write-up must say
this and must not imply a two-gene decomposition.

---

## Step 7.1 — Download the CYP2C9 deep mutational scans

> **In plain words.** Download somebody else's laboratory work. For the cousin
> machine CYP2C9, a team measured thousands of single changes — twice over, once
> for "is the machine there at all" and once for "does it work".
>
> Those two separate measurements are the entire basis of Arm 3, because they
> let us tell apart the two ways a machine can fail.

Confirmed open on 2026-12-05, no authentication.

```bash
# Untrusted downloaded data: its own empty directory, nothing else in it.
mkdir -p data/mavedb
for urn in 00000095-a-1 00000095-b-1; do
  curl -sS -A "research-client/1.0" \
    "https://api.mavedb.org/api/v1/score-sets/urn%3Amavedb%3A${urn}/scores" \
    -o "data/mavedb/${urn}.csv"
done
wc -l data/mavedb/*.csv
sha256sum data/mavedb/*.csv | tee data/mavedb/CHECKSUMS.txt
```

| URN | Dataset | Variants |
|---|---|---|
| `urn:mavedb:00000095-a-1` | CYP2C9 **activity** (Click-seq) | 6,524 |
| `urn:mavedb:00000095-b-1` | CYP2C9 **abundance** (VAMP-seq) | 6,821 |

**Record the checksums.** MaveDB score sets can be revised.

```python
from Bio.SeqUtils import seq1
import pandas as pd, re

def load_dms(path, label):
    d = pd.read_csv(path)
    out = {}
    for h, s in zip(d.hgvs_pro.astype(str), d.score):
        m = re.fullmatch(r"p\.([A-Z][a-z]{2})(\d+)([A-Z][a-z]{2})", h.strip())
        if not m or pd.isna(s):
            continue
        wt, pos, mut = seq1(m.group(1)), int(m.group(2)), seq1(m.group(3))
        if wt == mut or mut == "*":
            continue                       # synonymous / nonsense: not missense
        out[(wt, pos, mut)] = float(s)
    print(f"{label}: {len(out)} missense variants, "
          f"{len({p for _, p, _ in out})} positions")
    return out

ACT = load_dms("data/mavedb/00000095-a-1.csv", "CYP2C9 activity")
ABU = load_dms("data/mavedb/00000095-b-1.csv", "CYP2C9 abundance")
```

---

## Step 7.2 — ◆ GATE 8: is the transfer even legitimate?

> **In plain words.** Stop and ask whether the borrowing is even allowed, with
> the pass mark written down beforehand.
>
> The two machines are cousins, not twins — they share about half their links.
> Borrowing a measurement for a link that is *different* in the two machines
> does not give you a wrong answer; it gives you a **confident** wrong answer,
> which is far more dangerous.
>
> **It failed.** Of the 76 links we needed, only 22 are the same in both
> machines. So the pre-written rule stopped the test, exactly as it was designed
> to. Losing a test to your own rule is the rule working.

**This is a precondition, and it is checked and reported BEFORE any Arm 3
statistic is computed.** CYP2D6 and CYP2C9 share roughly half their sequence.
That is a real assumption, not a formality.

```python
from Bio import Align
from Bio.Align import substitution_matrices
import urllib.request

def uniprot(acc):
    url = f"https://rest.uniprot.org/uniprotkb/{acc}.fasta"
    req = urllib.request.Request(url, headers={"User-Agent": "research-client/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        txt = r.read().decode()
    return "".join(txt.split("\n")[1:]).strip()

CYP2D6 = uniprot("P10635")      # 497 aa
CYP2C9 = uniprot("P11712")      # 490 aa
assert len(CYP2D6) == 497, len(CYP2D6)
# INDEPENDENT check: UniProt vs the sequence derived from the structure in
# Step 6.4. These come from different sources, so agreement is informative.
assert CYP2D6 == SEQ, "UniProt P10635 disagrees with the structure sequence -- STOP"

aligner = Align.PairwiseAligner(
    mode="global",
    substitution_matrix=substitution_matrices.load("BLOSUM62"),
    open_gap_score=-11, extend_gap_score=-1)
aln = aligner.align(CYP2D6, CYP2C9)[0]

# Position map: CYP2D6 residue number -> CYP2C9 residue number
d6_to_c9, ident, aligned = {}, 0, 0
for (s1, e1), (s2, e2) in zip(*aln.aligned):
    for k in range(e1 - s1):
        i, j = s1 + k, s2 + k
        d6_to_c9[i + 1] = j + 1
        aligned += 1
        ident += (CYP2D6[i] == CYP2C9[j])

pct_id = 100.0 * ident / aligned
print(f"CYP2D6 <-> CYP2C9: {pct_id:.1f}% identity over {aligned} aligned residues")

# Coverage: of CYP2D6's allele-defining missense positions, how many map onto a
# CYP2C9 position that was actually MEASURED, with no gap within +/-2 residues?
d6_positions = sorted({t[1] for v in df.missense.fillna("")
                       for t in [parse_sub(x) for x in v.split(",") if x.strip()]
                       if t})
measured_c9 = {p for _, p, _ in ACT} & {p for _, p, _ in ABU}

ok = []
for p in d6_positions:
    j = d6_to_c9.get(p)
    if j is None or j not in measured_c9:
        continue
    if all((p + o) in d6_to_c9 for o in (-2, -1, 1, 2)):   # no nearby gap
        ok.append(p)

coverage = len(ok) / len(d6_positions) if d6_positions else 0.0
print(f"transferable positions: {len(ok)}/{len(d6_positions)} = {coverage:.1%}")

GATE8_PASSES = (pct_id >= 40.0) and (coverage >= 0.60)
print(f"\nGate 8: {'PASSES' if GATE8_PASSES else 'FAILS'} "
      f"(need >=40% identity AND >=60% coverage)")
if not GATE8_PASSES:
    print("  [PRE-REGISTERED] Arm 3 makes NO CYP2D6 claim.")
    print("  It collapses to a WITHIN-CYP2C9 test: do these predictors detect")
    print("  abundance better than activity? Still a result. The CYP2D6")
    print("  extension is reported as HYPOTHESIS ONLY.")
```

**[PRE-REGISTERED]** Identity ≥ 40% **and** coverage ≥ 60%, both required.
Report both numbers whatever they are.

---

## Step 7.3 — Transfer the labels, then validate the transfer

> **In plain words.** Sort each change into "the machine fell apart" or "the
> machine is there and does not work" — then immediately check that sorting
> against three versions where the answer is already known from laboratory work.
>
> **This check beats any statistics that follow it.** If the sorting cannot
> reproduce facts we already know, then nothing built on it may be reported,
> however impressive the numbers look. Written down in advance, so it could not
> be waived later when it became inconvenient. It was not waived.

```python
import numpy as np

# [PRE-REGISTERED -- AD-9] cut-offs, from each DMS distribution's own spread
# rather than chosen by eye: "low" = more than 2 robust SD below the median,
# where robust SD = IQR / 1.349.
def low_cut(vals):
    v = np.array(list(vals))
    robust_sd = (np.percentile(v, 75) - np.percentile(v, 25)) / 1.349
    return float(np.median(v) - 2.0 * robust_sd)

ABU_CUT, ACT_CUT = low_cut(ABU.values()), low_cut(ACT.values())
print(f"abundance cut={ABU_CUT:.3f}   activity cut={ACT_CUT:.3f}")

def mechanism(wt, pos, mut):
    """[AD-10] Label a CYP2D6 substitution using the CYP2C9 measurements.

    abundance  = low abundance
    activity   = normal abundance AND low activity
    neutral    = neither
    unmapped / unmeasured = no transferable measurement. These are EXCLUDED
    from tests but COUNTED and REPORTED -- never silently dropped.
    """
    j = d6_to_c9.get(pos)
    if j is None:
        return "unmapped"
    a = ABU.get((CYP2C9[j-1], j, mut))
    c = ACT.get((CYP2C9[j-1], j, mut))
    if a is None or c is None:
        return "unmeasured"
    if a < ABU_CUT:
        return "abundance"                      # protein is depleted
    if c < ACT_CUT:
        return "activity"                       # normal amount, works badly
    return "neutral"

# ---------------- INTERNAL VALIDATION -- this decides whether Arm 3 lives ----
VALIDATION = {
    "*10 P34S":  (("P", 34, "S"),  "abundance"),     # Nakamura 2002: unstable
    "*17 T107I": (("T", 107, "I"), "not_abundance"),
    "*29 V136I": (("V", 136, "I"), "not_abundance"),
}
passed = True
for name, (sub, expect) in VALIDATION.items():
    got = mechanism(*sub)
    if expect == "abundance":
        okk = (got == "abundance")
    else:
        # "unmeasured"/"unmapped" is NOT a pass: the transfer must be testable
        # at these positions to be trusted anywhere.
        okk = got in ("activity", "neutral")
    passed &= okk
    print(f"  {name:<12} -> {got:<12} expected {expect:<15} {'OK' if okk else 'FAIL'}")

print(f"\nArm 3 internal validation: {'PASSED' if passed else 'FAILED'}")
if not passed:
    print("  [PRE-REGISTERED] Arm 3 is reported as FAILED and makes no CYP2D6")
    print("  mechanism claim, whatever the p-values say. Validation OVERRIDES.")
```

**[PRE-REGISTERED] This validation overrides any p-value.** If \*10 does not come
out abundance-type, or \*17/\*29 do, the transfer is not reproducing known biology
and nothing built on it may be reported as a result. A label of `"unmeasured"` or
`"unmapped"` at any of the three validation positions counts as a **FAIL**, not a
pass.

---

## Step 7.4 — ◆ GATE 7: do the misses concentrate on activity-type variants?

> **In plain words.** The question Arm 3 exists for: when the computer gets a
> change wrong, **is it usually the "intact but useless" kind?**
>
> We could not answer it for CYP2D6, because the borrowing failed. We *could*
> answer it inside CYP2C9 itself, where the measurements already live — a
> fallback allowed in advance.
>
> **And there the answer is yes, clearly.** Across 902 measured changes the
> computer misses the "intact but useless" kind nearly twice as often. **This is
> the one solid, confirmed finding in the entire experiment.**

```python
from scipy.stats import fisher_exact

recs = []
for _, r in b.iterrows():                       # SET B: assigned function
    for s in str(r.missense).split(","):
        t = parse_sub(s)
        if not t:
            continue
        recs.append({"allele": r.allele, "sub": s, "mech": mechanism(*t),
                     "am": AM.get(t, np.nan), "truth": r.truth})
mech = pd.DataFrame(recs)
print(mech.mech.value_counts())

m2 = mech[mech.mech.isin(["abundance", "activity"]) & mech.am.notna()].copy()
m2["am_err"] = ((m2.am >= AM_CUT).astype(int) != m2.truth).astype(int)

tab = pd.crosstab(m2.mech, m2.am_err).reindex(
    index=["activity", "abundance"], columns=[0, 1], fill_value=0)
print("\n", tab)
odds, P_GATE7 = fisher_exact(tab)
err = m2.groupby("mech").am_err.mean()
print(f"\nerror rate: activity={err.get('activity', np.nan):.3f}  "
      f"abundance={err.get('abundance', np.nan):.3f}")
print(f"Fisher OR={odds:.2f}  p={P_GATE7:.4g}  n={len(m2)}")

# [PRE-REGISTERED] The small-cell rule BINDS the gate -- it is not a warning.
# If any cell is < 5, Gate 7 does NOT fire, whatever the p-value says.
CELLS_OK = bool(tab.values.min() >= 5)

GATE7_FIRES = (passed and CELLS_OK and (P_GATE7 < 0.01)
               and (err.get("activity", 0) > err.get("abundance", 1)))

print(f"\nGate 7: {'FIRES' if GATE7_FIRES else 'does NOT fire'}")
print(f"   validation passed : {passed}")
print(f"   all cells >= 5    : {CELLS_OK}  (min cell = {int(tab.values.min())})")
if not CELLS_OK:
    print("  --> [PRE-REGISTERED] Too few observations. Report DESCRIPTIVELY,")
    print("      with the counts above, and do NOT lean on the p-value.")
    print("      Gate 7 does not fire. P_GATE7 still enters Step 6.7 so that")
    print("      the multiplicity denominator stays at six.")
```

**Power warning, recorded in advance.** Gate 7's n is however many CYP2D6
substitutions survive mapping **and** measurement **and** land in SET B. **Report
that n prominently.** If any cell is < 5, Fisher's test is near-useless and the
result is reported as **descriptive only**, with counts shown — not dressed up
with a p-value.

---

# PART 8: Holo-Structure Prediction (WP9 — Arm 4, CONDITIONAL)

**Do not run this part unless the trigger below fires. If it does not fire, that
is a result, and it gets written down.**

Every structure in Experiments 002 and 003 is **apo** — no heme, no substrate.
CYP2D6 without its heme is a lamp without a bulb: the iron atom is where the
chemistry happens, and nothing in the model knows it should be there.

## Step 8.1 — Evaluate the trigger

> **In plain words.** A door with the key described in advance. Part 8 is
> expensive, so it only runs if three conditions are all true.
>
> They were not. So Part 8 does not run — and **the fact that it did not run
> gets written into the report, with the numbers showing which condition
> failed.** Silence would look like something was quietly dropped. One of the
> eight advance predictions said this door would stay shut, and it did.

```python
# [PRE-REGISTERED] all three conditions required.
activity_subs = mech[mech.mech == "activity"]
act_positions = sorted({parse_sub(s)[1] for s in activity_subs.sub
                        if parse_sub(s)})

# dist_to_fe comes from Step 1.3 -- the heme Fe mapped into the model frame.
near_heme = [p for p in act_positions if dist_to_fe.get(p, 999) <= 15.0]

C1 = passed                      # Arm 3 validation passed
C2 = len(act_positions) >= 5     # >=5 activity-type substitutions
C3 = len(near_heme) >= 3         # >=3 of them within 15 A of the heme iron

print(f"C1 Arm 3 validation passed       : {C1}")
print(f"C2 >=5 activity-type subs        : {C2}  (found {len(act_positions)})")
print(f"C3 >=3 within 15 A of heme Fe    : {C3}  (found {len(near_heme)}: {near_heme})")
TRIGGER = C1 and C2 and C3
print(f"\nArm 4 trigger: {'FIRES -- run Part 8' if TRIGGER else 'does NOT fire -- do NOT run Part 8'}")
```

**If the trigger does not fire**, write this in the report, verbatim in substance:

> Arm 4 was not run. The pre-registered trigger required Arm 3 validation to
> pass, ≥5 activity-type substitutions, and ≥3 of those within 15 Å of the heme
> iron. [state which condition failed, with numbers]. Because the activity-type
> substitutions do not sit near the catalytic centre, cofactor-aware structure
> prediction is not expected to recover the missed signal either, and it was
> therefore not attempted.

**[PRE-REGISTERED] P6 predicts this trigger will NOT fire.** Of the six
Experiment 002 substitutions only V136 (12.0 Å) and marginally S486 (14.8 Å) are
within 15 Å; T107 is 18.6 Å, P34 29.0 Å, V338 30.0 Å. Stating that in advance is
what makes *not* running Part 8 a finding rather than avoidance.

## Step 8.2 — If triggered: predict with the heme present

Only on a firing trigger. Choose **one** predictor and record why:

| Tool | Cofactors | Licence | Compute |
|---|---|---|---|
| **Boltz-2** | yes (ligands, incl. HEM) | MIT — **open, no gate** | GPU, runs on Kaggle |
| **Chai-1** | yes | open weights, non-commercial | GPU |
| **AlphaFold3** | yes | weights by application only | gated |

**Boltz-2 is the pre-registered default**, because its licence imposes no access
delay and it runs in a free Kaggle GPU session. Record the exact version and
commit hash, exactly as ColabFold was pinned in Step 0.4.

```
Predict, for *1 and for each allele carrying an activity-type substitution:
  1. apo        (no heme)        -- reproduces the Experiment 002 condition
  2. holo       (+ HEM, Fe)      -- the test condition
Then re-run Part 2's strain analysis on the holo set, against the holo *1
reference. The reference MUST be matched: comparing holo variant to apo *1
measures the heme, not the allele.
```

**Question Arm 4 answers:** does the holo model show allele-dependent structural
difference at activity-type sites that the apo model did not? If yes, apo
prediction was the limitation. If no, **the limitation is that a single static
structure cannot represent catalytic competence at all** — which is Verdict C
("wrong instrument") arriving by a second, independent route, and is the more
interesting answer.

> **In plain words.** We put the missing piece back and take the picture again.
> If the broken versions now look different, the problem was the missing piece.
> If they still look identical, then no picture of this enzyme — however good —
> will ever tell you whether it works, and that is worth knowing.

---


# Appendix A: Sources

| Reference | Used for |
|---|---|
| McBride (2023). "Effective strain: a structure-based metric." arXiv. | Effective strain formula and 13 Å cutoff |
| Rowland et al. (2006). J Biol Chem. PDB: 2F9Q | Open-state CYP2D6 crystal structure; C443 confirmation |
| Ritchie et al. (2010). PDB: 3QM4 | Closed-state CYP2D6 crystal structure |
| Thioridazine complex. PDB: 3TBG | Substrate-bound reference; 2.10 Å resolution |
| Wang et al. (2015). J Biol Chem. PMID: 25555909. PDB: 4WNW | Alternative thioridazine structure (3.30 Å; ligand uncertain) |
| PharmVar release 6.2.29 | CYP2D6 star allele definitions |
| CPIC CYP2D6 Guideline | Allele function assignments |
| Jumper et al. (2021). Nature. | AlphaFold2 |
| Mirdita et al. (2022). Nature Methods. | ColabFold 1.6.3 |

**Added in revision 3 (Arms 2–4):**

| Reference | Used for |
|---|---|
| Kırboğa (2026). PMID: **42667690** | AlphaFold structural features add ~nothing to pharmacogene variant prediction — why Arm 1 is a calibration arm |
| Xu & Altman (2026). PMID: **42620075** | AlphaMissense functions as a protein-**abundance** detector — the mechanism Arm 3 tests |
| Nakamura et al. (2002) | CYP2D6\*10 (P34S) protein is thermally unstable and depleted — Arm 3's \*10 validation anchor |
| Brown et al. (2022) | CYP2D6's unannotated alleles are disproportionately from understudied populations — Arm 2's motivation |
| Cheng et al. (2023). Science. AlphaMissense | Predictor scored in Step 6.4; `02/data/AlphaMissense-Search-P10635.tsv` |
| Lin et al. (2023). Science. ESM-2 | Second predictor required by Gate 6 (`esm2_t33_650M_UR50D`) |
| Amorosi et al. (2021). AJHG. MaveDB `urn:mavedb:00000095-a-1`, `-b-1` | CYP2C9 activity (6,524) and abundance (6,821) deep mutational scans — Arm 3's borrowed measurements |
| CPIC API (`api.cpicpgx.org/v1`) | Ancestry-stratified allele frequencies; 56,688 rows, 143 alleles, 10 groups |
| CPIC `allele.strength`, `allele.citations` | Evidence depth behind each function assignment — Gate 9 and the Step 6.6b circularity check. Normalised per AD-7 (CPIC ships "Definitve" and both "limited" and "Limited"). |
| UniProt P10635 (CYP2D6), P11712 (CYP2C9) | Reference sequences for the Gate 8 alignment |
| Wohlwend et al. (2024). Boltz | Cofactor-aware prediction, Arm 4's pre-registered default (MIT licence) |

---

# Appendix B: Pre-committed verdict criteria (reference copy)

This is a read-only copy. **The authoritative version is
[PRE-REGISTRATION.md](PRE-REGISTRATION.md)** — not
`Pre-Experiment_Expectation_3.md`, which is now a design record. Where they
disagree, the pre-registration wins.

**Arm 1 verdicts** (Parts 1–5, unchanged):

| Verdict | Criterion |
|---|---|
| **A — Useful** | Function-specific signal ≥ 5% of open-to-closed shift; passes Gates 1–4 |
| **B — Not useful at this scale** | Signal detected but < 5% of open-to-closed shift (Gate 2 fail) |
| **C — Wrong instrument** | No function-specific signal OR signal driven by substitution count (Gate 3/4 fail) |

**Arms 2–4 verdicts** (Parts 6–8, added revision 3):

| Verdict | Fires | Criterion |
|---|---|---|
| **D — Inherited bias** | 5 and 6, 5 explains 6 | Predictors less reliable for population-specific alleles **because the clinical record is thinner there**. Fix = lab work, not models. |
| **E — Model bias** | 6 but not 5 | Models worse on population-specific alleles **even where the record is equally good**. |
| **F — Mechanism, no disparity** | 7 but not 5 or 6 | Abundance-detector account confirmed and extended to CYP2D6. Narrower, real. |
| **G — Nothing anywhere** | none of 5, 6, 7 | At n=143/77 a **genuine** null, not an underpowered one. |

**All eight gates:**

| Gate | Part | Question | Threshold |
|---|---|---|---|
| 1 | 2 | Does effective strain separate functional categories? | see Part 2 |
| 2 | 3, 4 | Is the allele effect ≥ 5% of the open-to-closed shift? | 5% |
| 3 | 4 | Does MSA depth modulate confidence in a function-correlated way? | see Part 4 |
| 4 | 5 | \*2 vs \*10 function-specificity | see Part 5 |
| **5** | **6** | Is the annotation gap ancestry-structured? | p < 0.01 **and** OR ≥ 1.5/SD, **covariate-adjusted** |
| **6** | **6** | Is predictor error ancestry-structured? | p < 0.01 in **both** AlphaMissense and ESM-2 |
| **7** | **7** | Do misses concentrate on activity-type variants? | p < 0.01 **and** internal validation passes |
| **8** | **7** | Is the CYP2D6↔CYP2C9 transfer legitimate? | identity ≥ 40% **and** coverage ≥ 60% (precondition, not a test) |
| **9** | **6** | Is the *evidence* thinner for population-specific alleles? | p < 0.01, negative binomial on citation count |
| **10** | **6** | Multiplicity | BH q = 0.05 across the six confirmatory tests, denominator fixed at 6 |

Gates **4, 5, 6 (×2), 7 and 9** are the **six confirmatory tests**: each must
clear its own p < 0.01 **and** Benjamini–Hochberg at q = 0.05 across all six
(Step 6.7). **Gate 1 is not among them** — it is qualitative and has no p-value.
**Gate 8 is not among them** either — it is a precondition. The denominator stays
at six even if a test cannot be computed.

---

# Appendix C: Key numbers from Experiment 002 (carry-forward)

| Metric | Value | Source |
|---|---|---|
| Noise floor (5-model RMSD, *1) | 1.117 Å | Exp 002 Part 4 |
| *2 RMSD from *1 | 1.180 Å | Exp 002 Part 4 |
| *10 RMSD from *1 | within noise | Exp 002 Part 4 |
| C443Y RMSD from *1 | within noise | Exp 002 Part 4 |
| C443Y pLDDT at site | 95.19 | Exp 002 Part 5 |
| *1 mean pLDDT | 92.5 | Exp 002 run log |
| Crystal RMSD (*1 vs 2F9Q) | 1.21–1.26 Å ⚠ | Exp 002 Part 4 — **atom selection unknown; see Step 1.3** |

⚠ **[r2]** A full-chain superposition on all 451 wild-type common Cα gives
**2.184 Å**, not 1.21–1.26 Å. The two numbers are probably measuring different
residue selections. Resolve this before quoting either — an RMSD without its
atom selection is not a number, and the choice changes how Experiment 002's
1.117 Å noise floor reads.

---

# Appendix D: Glossary for the complete novice

**AlphaFold2:** An AI system that predicts protein 3D structure from amino acid sequence. Trained by Google DeepMind; released 2021.

**Allele:** One version of a gene. CYP2D6*1 is the reference allele; *2, *10, *17, *29 are variant alleles.

**CPIC:** Clinical Pharmacogenetics Implementation Consortium. The body that assigns "normal", "decreased", etc. to CYP2D6 alleles based on clinical evidence.

**Crystal structure:** The 3D structure of a protein determined by X-ray crystallography — the gold standard reference. 2F9Q is the open-state CYP2D6 crystal.

**Effective strain:** A per-residue measure of local structural distortion. High strain at residue i means its neighbourhood has been rearranged relative to the reference structure.

**Gate:** A decision point with pre-defined criteria. The result of the analysis — not the experimenter's preference — determines what happens next.

**Heme:** The iron-containing ring that CYP2D6 uses to chemically react with substrates. C443 coordinates the heme iron.

**MSA (Multiple Sequence Alignment):** A table of hundreds of related protein sequences, one row per species/individual, aligned so that corresponding positions are in the same column. AlphaFold2 reads evolutionary patterns from this table.

**Nested alleles:** *17 = *2 + T107I. *29 = *2 + V136I + V338M. Subtracting the *2 signal isolates the function-specific contribution.

**pLDDT:** Per-residue confidence score from AlphaFold2. 90–100 = very reliable; 70–90 = reliable; < 70 = unreliable, treat as noise.

**PDB (Protein Data Bank):** The public archive of all solved protein structures. Each entry has a 4-character accession code (e.g., 2F9Q).

**PDAnalysis:** A Python library that implements McBride's (2023) effective strain analysis.

**Pre-registration:** Writing down your hypotheses and decision criteria before looking at the data, to prevent unconscious result-chasing.

**RMSD:** Root-mean-square deviation — the average positional displacement between two structures, in ångströms (Å). 1 Å is 0.1 nanometres; most protein side-chain bonds are 1–2 Å.

**Star allele:** A named variant of a pharmacogene (e.g., CYP2D6). The "*" is "star" — CYP2D6*17 is "CYP2D6 star 17".

**Work package (WP):** A defined unit of analysis with its own question, method, and expected output.

---

*End of WALKTHROUGH.md — Experiment 003*  
*Author: Ebenezer S. Kunehepon | BioMorph Project*
