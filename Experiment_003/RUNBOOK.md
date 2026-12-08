# RUNBOOK — Experiment 003

**What to run, where, and in what order. Nothing else.**

- Why each step exists → `WALKTHROUGH.md` (the long manual)
- What was promised in advance → `PRE-REGISTRATION.md` (the contract)
- **This file → what to type**

---

## The one-minute version

```
STEP 1  commit PRE-REGISTRATION.md ......... you, 2 minutes      ← DO THIS FIRST
STEP 2  python scripts/arm2_ancestry.py .... THIS MACHINE, 20 sec
STEP 3  Kaggle: kaggle_esm2_scoring ........ KAGGLE CPU, 5 minutes
STEP 4  python scripts/arm2_ancestry.py .... THIS MACHINE, again
STEP 5  Kaggle: kaggle_arm1_strain ......... KAGGLE CPU, 15 minutes  ← Gate 4
STEP 6  python scripts/arm3_mechanism.py ... THIS MACHINE, 1 min
STEP 7  python scripts/gate10_summary.py ... THIS MACHINE, 2 sec   ← the answer
STEP 8  python scripts/build_report.py ..... THIS MACHINE, 2 sec   ← both write-ups
        python scripts/make_report_pdf.py ... THIS MACHINE, 6 sec   ← the PDFs
        ------------------------------------------------------------
        SLOW, AND NOT IN THE CONFIRMATORY SIX:
STEP 9  Kaggle: kaggle_arm1_null_msa ....... KAGGLE GPU, ~165 h  ← Gate 3
STEP 10 Arm 4, only if Step 6 says FIRES ... KAGGLE GPU, if ever
```

**Everything through Step 8 takes about half an hour of your attention.** Step 9
is the long one, and it is the only step that needs a GPU: ~581 folding calls,
2905 models, about 20 Kaggle sessions. That is what the pre-registered Step 4.0
decision rule asks for, not a padded figure — it resumes between sessions, and
you can look at the partial results at any point.

> **Why is the cheap part the important part?** Because five of the six
> confirmatory tests are table arithmetic, and the sixth — Gate 4 — turns out to
> need no new structure prediction either: the pictures it compares were already
> drawn in Experiment 002 and are sitting on your disk.

---

## First, the picture

Think of the experiment as **four questions**, which we call Arms.

| Arm | The question, plainly | Where | Cost |
|---|---|---|---|
| **Arm 1** | Do broken versions of the enzyme *look* different in a predicted picture? | Kaggle CPU, then GPU | 15 min, then hours |
| **Arm 2** | Are the versions common outside Europe the ones nobody studied, and the ones the computer gets wrong? | **this machine** | seconds |
| **Arm 3** | Are the computer's mistakes the "works badly but looks fine" kind? | **this machine** | a minute |
| **Arm 4** | Does adding the missing iron atom to the picture help? | Kaggle GPU | only if triggered |

**Arm 2 is the experiment. Arm 1 is the calibration control**, and two 2026
papers already published the answer we expect — which is a reason to run it as a
check, not a reason to skip it. Arm 4 almost certainly never runs.

**Arm 1 splits in two, and the split matters.** Gates 1, 2 and 4 reuse the six
structures Experiment 002 already produced, so they need **no GPU and about
fifteen minutes** (Step 5). Only Gate 3 needs fresh folding (Step 9). Gate 4 is
the only Arm 1 member of the six confirmatory tests, and it is in the cheap
half.

> **Like you're six.** We have a liver machine that chops up medicine. Different
> people have slightly different machines. We want to know if the computer that
> guesses "is this machine broken?" guesses worse for some people than others.
> Arm 2 asks that directly, with 143 machines, on your own computer. Arm 1 looks
> at photos of the machines instead. We already have six photos from last time,
> so looking at *those* is quick. Taking *new* photos, with bits of the
> instructions hidden, takes hours — and that part comes last.

---

## Which machine, and why

**This machine (Windows, `03/.venv`)** — everything in Arms 2 and 3.
They are **table arithmetic**: read numbers, fit a few small models. No pictures
get predicted, so no GPU is wanted. Everything needed is already installed
(`pandas`, `numpy`, `scipy`, `statsmodels`, `biopython`).

**Kaggle** — three things only:

1. **ESM-2 scoring** (Step 3). Needs `torch`, which is **not installed here**.
   It is one forward pass over one 497-letter protein, so even Kaggle's CPU is
   enough; a GPU just makes it instant.
2. **Arm 1, Parts 1, 2 and 5** (Step 5). **No GPU.** It reads the six
   Experiment 002 result zips straight off your disk. It is on Kaggle only
   because it needs `PDAnalysis` and `mkdssp`: **`mkdssp` does not exist for
   Windows**, and the `PDAnalysis` install was blocked here. Fifteen minutes on
   Kaggle's free CPU.
3. **Arm 1, Parts 3 and 4** (Step 9). **This one does need a GPU**, because it
   predicts structures again with the evolutionary alignment deliberately
   thinned. Roughly **165 GPU-hours** at the pre-registered seed count — about
   20 Kaggle sessions, or five and a half weeks at a 30 GPU-hour weekly quota.
   It resumes between sessions in 17-minute units, so nothing is lost when one
   ends.

> **Like you're six.** Your computer is great at sums and bad at drawing
> pictures. Kaggle is a borrowed computer that is good at drawing. So we do all
> the sums here, and we only borrow the drawing computer for drawing.

---

## STEP 1 — Commit the contract. Do this before anything else.

```bash
git add -A
git commit -m "Pre-register Experiment 003"
git tag -a prereg-003 -m "Pre-registration frozen"
git log -1 --format=%H          # copy this hash
```

Paste that hash into the `**Witness:**` line near the top of
`PRE-REGISTRATION.md`, then commit again. (A commit cannot contain its own hash
— that is why there is also a tag.)

**Also still yours to write: §11, Part B.** It has a bracketed slot. It is the
one section nobody but you can write, because its whole value is that it records
what *you* believed beforehand.

> **Why first?** The entire point of a pre-registration is that it exists
> *before* the results. Running the analysis first and committing afterwards
> makes the document worthless, and anyone checking the git dates will see it.

**Until you have done this, add `--smoke` to every command below.** Smoke mode
shuffles the answers before analysing them, so the pipeline runs end to end and
proves it works, while every number it prints is deliberately meaningless. It
shouts a warning banner at the top and bottom so you cannot mistake it for real.

```bash
# before committing  (safe, meaningless numbers, proves the code runs)
python scripts/arm2_ancestry.py --smoke

# after committing   (the real thing)
python scripts/arm2_ancestry.py
```

**Delete the smoke output before the real run**, so no permuted result is ever
mistaken for a finding:

PowerShell (your default shell):

```powershell
Remove-Item results/*.json, results/*.csv, results/*.md -Force -ErrorAction SilentlyContinue
```

Git Bash:

```bash
rm -f results/*.json results/*.csv results/*.md
```

(This leaves `results/wp2/` alone, which is Arm 1 output.)

---

## STEP 2 — Arm 2, on this machine

```bash
cd path/to/BioMorph/03
.venv/Scripts/python.exe scripts/arm2_ancestry.py
```

**Runs Gates 5, 6, 9 and the AD-15 circularity check.** About 20 seconds.

**What you should see:**

```
SET A: 143 alleles   assigned=77   unassigned=66
AlphaMissense variants: 9424
GATE 5 ... Gate 5: FIRES / does NOT fire
GATE 6 ... ESM-2 scores absent -> Gate 6 CANNOT fire
GATE 9 ... Gate 9: FIRES / does NOT fire
```

**If `143 / 77 / 66` is not what prints, stop and read Checkpoint 6.1** in the
walkthrough — it means CPIC changed under you, and AD-13 says you must record
the new numbers rather than quietly analyse a different cohort.

**Gate 6 will say it cannot fire.** That is correct and expected: it needs a
second predictor, which is Step 3. Everything else is already final.

Writes `results/arm2_ancestry_003.json` and `results/ancestry_index_003.csv`.

> **Like you're six.** This asks the three main questions and writes the answers
> in a file. One of the three has to wait for the borrowed computer.

---

## STEP 3 — ESM-2, on Kaggle

Gate 6 deliberately requires **two** independent predictors to agree before it
counts. One (AlphaMissense) is already downloaded. This gets the second.

1. Go to kaggle.com → **New Notebook**.
2. **Add Data → Upload** → upload `03/data/cohort_003.json`.
3. **File → Import Notebook** → upload `notebooks/kaggle_esm2_scoring.ipynb`.
4. Accelerator: **GPU T4** if offered, otherwise CPU is fine.
5. **Run All**. Takes about 5 minutes, most of it downloading the model.
6. Download `esm2_scores_003.csv` from the Output panel.
7. Save it as **`03/data/esm2_scores_003.csv`**.

**The notebook will stop itself** if the protein sequence does not match the
residues verified during setup, or if any variant's wild-type letter disagrees
with the sequence. That is AD-12 and it is deliberate: a numbering slip of even
one position would mis-score every variant and still look perfectly confident.

> **Like you're six.** We ask a second computer for its own opinion. We only
> believe the answer if both computers agree *and* point the same way. The
> notebook refuses to work if the protein it was handed looks wrong, so it can't
> give us a confident wrong answer.

---

## STEP 4 — Arm 2 again, now with both predictors

```bash
.venv/Scripts/python.exe scripts/arm2_ancestry.py
```

Same command as Step 2. Now it reports `ESM-2 variants: <n>` and Gate 6 can
actually fire or not fire.

---

## STEP 5 — Arm 1 Parts 1, 2 and 5, on Kaggle CPU

**This produces Gate 4, which is one of the six confirmatory tests.** Run it
before Step 6, because Step 6's Arm 4 trigger reads a file this step writes.

**Notebook:** `notebooks/kaggle_arm1_strain.ipynb`

1. Make a Kaggle Dataset holding the six Experiment 002 result zips from
   `BioMorph/02/data/zips/`:
   `cyp2d6_star1.result.zip`, `_star2`, `_star10`, `_star17`, `_star29`,
   `_breakit`. Any dataset name — the notebook finds them.
2. Upload the notebook, **Add Data → Your Datasets**, attach it.
3. Settings → Accelerator **None**, Internet **On**. Run all.
4. Download `arm1_outputs.zip` and unzip it into `03/`. The paths inside are
   already right:

```
results/arm1_strain_003.json          ← Gate 4's p-value; gate10 reads it itself
results/wp1/*.csv                     ← the Arm 1 tables for the report
results/wp2/residue_features.csv      ← the Arm 4 trigger's condition C3
results/wp3/frozen_thresholds.json    ← Gate 2's denominator, frozen here
```

**Fifteen minutes, no GPU.** Every structure it reads already exists; nothing is
folded. It will stop with an error rather than carry on if the pLDDT fingerprint
of the `*1` model, the 451-residue 2F9Q superposition or the 4.73 Å heme-iron
mapping fails to reproduce Part 0 — those are checks on the *inputs*, so a
failure means the wrong file was attached, not an interesting result.

> **Why `frozen_thresholds.json` must be written now.** It holds Gate 2's
> denominator, and the contract requires that to be frozen **before** any
> MSA-perturbation analysis runs. Step 9 is that analysis. Running Step 5 first
> is what makes the ordering real.

---

## STEP 6 — Arm 3, on this machine

```bash
.venv/Scripts/python.exe scripts/arm3_mechanism.py
```

About a minute the first time (it downloads ~2.8 MB from MaveDB and two
sequences from UniProt, then caches them and records SHA256 checksums).

**Runs Gate 8, the validation, Gate 7, Gate 7W, and the Arm 4 trigger.**

**What you should see, and it is already known:**

```
identity: 41.2% over 485 aligned residues
AD-16 also wild-type-identical : 22  (30.6% of mapped)
GATE 8: FAILS   (need >=40.0% identity AND >=60% coverage)
  *10 P34S  -> abundance    OK
  *17 T107I -> wt_mismatch  FAIL
  *29 V136I -> wt_mismatch  FAIL
Arm 3 internal validation: FAILED
Arm 4 trigger: does NOT fire -- do NOT run Part 8
```

**This is not a bug and it is not a disappointment.** It is a recorded result,
disclosed in PRE-REGISTRATION.md §4. Arm 3 borrows lab measurements from a
cousin gene, CYP2C9. The borrowing only works where both genes have the *same
starting letter* at a position. For \*17 and \*29 they do not — CYP2D6's T107
lines up with CYP2C9's A103 — so the borrowed measurement describes a different
mutation, and the script refuses to pretend otherwise.

So **Arm 3 makes no CYP2D6 claim**, exactly as the contract's fallback says, and
falls back to **Gate 7W**, which asks the same question *inside CYP2C9*, where
there are thousands of measurements instead of nine.

**Gate 7W needs one file you must fetch by hand:** an AlphaMissense export for
UniProt **P11712** (CYP2C9) — the same kind of file as the P10635 one already in
`02/data/`. Save it as `03/data/AlphaMissense-Search-P11712.tsv`. Without it the
script records Gate 7W as "not computed" and carries on correctly.

> **Like you're six.** Nobody has tested every version of our machine in a lab.
> Someone tested every version of a *cousin* machine. We tried to borrow their
> notes. It turns out the cousin has different parts in the two places we cared
> about most, so the notes don't apply there — and we say so out loud instead of
> pretending. We can still read the cousin's notes about the *cousin*, and that
> part works beautifully.

---

## STEP 7 — The answer

```bash
.venv/Scripts/python.exe scripts/gate10_summary.py
```

Add `--gate4-p <number>` only if you have run Arm 1 and have its F-test p-value.

This applies the multiple-comparison correction across the **six** tests named in
advance, then prints the verdict (D, E, F or G) and a list of **mandatory
caveats** that must travel with it.

Writes `results/gate10_summary_003.md` — that is your result.

> **Like you're six.** We took six shots at the goal, so we raise the bar to make
> sure one lucky shot doesn't count. Then the computer tells us which of the four
> endings we got, and reminds us of everything we promised to admit.

---

## STEP 8 — Build the two reports

```bash
.venv/Scripts/python.exe scripts/build_report.py
```

Writes **two files**, because `WALKTHROUGH.md` Step 5.4 requires two versions:

| File | For |
|---|---|
| **`REPORT_003.md`** | the scientific version — all ten sections, including §8 open tasks carried forward, §9 references and §10 provenance |
| **`REPORT_003_PLAIN.md`** | the plain-language version — the same findings and the same numbers, no statistics |

Both are generated in the same run from the same `results/*.json`, so the two cannot disagree about a number and the prose cannot drift from the analysis.

### Then make the PDFs

```bash
.venv/Scripts/python.exe scripts/make_report_pdf.py
```

Writes **`REPORT_003.pdf`** and **`REPORT_003_PLAIN.pdf`** — A4, cover page, the verdict on the front, styled tables and callouts. Run it **after** `build_report.py`, every time, or the PDFs describe an older state of the experiment than the Markdown does.

It needs nothing installed: it converts the Markdown itself and renders through the copy of Chrome or Edge already on the machine. Add `--keep-html` to also write the intermediate HTML next to each PDF, which is the quickest way to see why something looks wrong.

> **Like you're six.** This turns the two write-ups into proper documents you can print, email or hand to someone. The words do not change — only how they look. If the cover shows an orange warning strip, that is the missing git tag telling on you.

Interpretive sections are drafted, not left blank; the script prints which ones they are (§3 closing, §5, §6, §7) so you can read them as **yours to accept, amend or reject**. If any `[AUTHOR]` marker does survive, it tells you how many.

It **refuses to build from smoke output**, and warns if the `prereg-003` git tag
is missing, since without the tag the report cannot show that the contract came
first.

> **Like you're six.** The computer writes down all the numbers for you, twice —
> once for scientists and once in ordinary words — so you cannot accidentally
> type one wrong, and the two cannot end up saying different things. The parts
> that say what the numbers *mean* are written out for you to agree or disagree
> with; they are not yet your opinion until you have read them.

---

## STEP 9 — Arm 1 Parts 3 and 4, on Kaggle GPU

**This is the long one.** It produces Gate 3, the pre-registered 25-model
dropout null, and a second way of measuring Gate 2's effect size. **None of them
is one of the six confirmatory tests**, so the Gate 10 verdict does not wait on
this step — but the experiment is not finished without it, and
`frozen_thresholds.json` keeps an empty `dropout_null` slot until it runs.

**Notebook:** `notebooks/kaggle_arm1_null_msa.ipynb`

It runs in five stages, set by one variable at the top. Each stage needs the
previous stage's output zip attached as a Kaggle Dataset, and each resumes: a
folding call that already produced its five models is skipped.

**The seed count is not a choice you make.** `WALKTHROUGH.md` Step 4.0 fixes it
by rule — under 10 minutes a call → 32 seeds, 10–20 min → 16, over 20 min → 8 —
and the notebook measures the real time in Cell 5 and applies it. For this
protein Experiment 002's log implies ~17 min a call, so the rule gives
**`num_seeds = 16`**:

| `STAGE` | What it folds | Calls | Models | GPU-hours |
|---|---|---|---|---|
| `null` | `*1`, dropout on, 5 seeds | 5 | 25 | ~1.4 |
| `ladder` | 6 sequences × 4 depths × 16 seeds | 384 | 1920 | ~109 |
| `singleseq` | 6 sequences, no alignment, 16 seeds | 96 | 480 | ~27 |
| `armB` | 6 sequences, random alignment, 16 seeds | 96 | 480 | ~27 |
| `analyse` | nothing — reads the other four | 0 | 0 | minutes |
| **total** | | **581** | **2905** | **~165** |

**About 20 sessions, or five and a half weeks at a 30 GPU-hour weekly quota.**

Run them in that order. Settings → Accelerator **GPU**, Internet **On**. Attach
the six Experiment 002 zips, `results/arm1_strain_003.json` from Step 5, and
every stage zip produced so far.

**One call is one seed — five models, ~17 minutes.** That is the resume unit, so
an ending session costs at most the call in flight. Re-run the same `STAGE` with
the new zip attached and it picks up where it stopped, printing how many seeds
each of the 24 ladder cells has.

**You can run `analyse` whenever you like.** It uses only the models that exist
and prints, as a number, how far short of the target each stage still is. If you
set `LADDER_SEEDS` to something smaller than the rule, that is recorded in
`arm1_msa_003.json` as a **deviation** with the rule's figure beside yours — so
a shortened run cannot be presented later as the designed one.

From the final `arm1_gpu_analyse.zip`, copy into `03/`:

```
results/arm1_msa_003.json
results/wp3/frozen_thresholds.json    ← same file, dropout_null now filled in
results/wp4/*.csv
```

Then re-run Steps 7 and 8. Section 6 of the report fills itself in.

**Two things it will not do.** It will not re-query the sequence databases: it
feeds Experiment 002's own `.a3m` alignments back in and subsamples them, so MSA
depth is the only thing that varies. And it will not pad an interrupted run —
a half-written output directory is recorded as incomplete and excluded from the
statistics.

**If Step 5 did not select the buried-helix proline control, run Step 5 again before starting this one.** [CORRECTED 2026-12-07 — an earlier version of this line said Gate 3 "cannot pass" without the control. That was wrong, and `PRE-REGISTRATION.md` outranks this page: the contract's Gate 3 criterion is the per-allele pLDDT-vs-depth slope and does not name the control at all.]

What the control actually buys you is the ability to interpret a **null**. It is the walkthrough's positive control for Part 3: a buried-helix proline is a perturbation AlphaFold2 is known to detect, so if the ladder shows no depth effect *and* no effect on the proline either, the instrument is blind and the null means nothing. Without it, a flat Gate 3 slope is **uninterpretable**, not negative.

It also costs GPU time to skip it: `PROCTRL` is one of six ladder targets, so dropping it saves about a sixth of Step 9 and buys you a result you cannot read. Fifteen minutes of Step 5 is the better trade.

---

## STEP 10 — Arm 4: almost certainly skipped


Only run Part 8 if Step 6 printed `Arm 4 trigger: FIRES`. It currently does not,
and prediction **P6** said in advance that it would not.

**If it does not fire, that is a finding, and you must write it down.** Part 8
gives you the paragraph to use. Silence would look like avoidance; the
pre-registration exists so it cannot be.

---

## The last step is always Step 8

**Step 8 is the terminal step, not Step 10, and not the Kaggle notebooks.** `PRE-REGISTRATION.md` AD-14 puts Gate 10's multiplicity correction last, *after* all six confirmatory p-values exist, and `WALKTHROUGH.md` Step 5.4 puts the two-version write-up after that. So whenever a new result lands — ESM-2 from Step 3, Gate 4 from Step 5, Gate 3 from Step 9, Arm 4 from Step 10 — the sequence that closes it out is the same:

```bash
$PY scripts/gate10_summary.py      # re-correct across the fixed denominator of six
$PY scripts/build_report.py        # regenerate BOTH reports from the new files
```

Both are idempotent and safe to repeat. Running the notebooks and stopping there leaves the verdict uncorrected and the report describing a state of the experiment that no longer exists.

---

## Cheat sheet

```bash
cd path/to/BioMorph/03
PY=.venv/Scripts/python.exe

# --- setup, already done; re-run only to re-verify -----------------------
$PY scripts/part_0/step0_1_verify_exp002.py
$PY scripts/part_0/step0_2_pharmvar_check.py
$PY scripts/part_0/step0_3_residue_numbering.py
$PY scripts/part_0/step0_5_crystal_structures.py
$PY scripts/part_0/step0_7_build_cohort.py data/pharmvar_archive/CYP2D6-current.zip

# --- the experiment ------------------------------------------------------
$PY scripts/arm2_ancestry.py        # Gates 5, 6, 9, AD-15
#   -> Kaggle: notebooks/kaggle_esm2_scoring.ipynb      (CPU, 5 min)
$PY scripts/arm2_ancestry.py        # again, now with ESM-2 present
#   -> Kaggle: notebooks/kaggle_arm1_strain.ipynb       (CPU, 15 min; Gate 4)
$PY scripts/arm3_mechanism.py       # Gates 8, 7, 7W, Arm 4 trigger
$PY scripts/gate10_summary.py       # the verdict
$PY scripts/build_report.py         # REPORT_003.md + REPORT_003_PLAIN.md
$PY scripts/make_report_pdf.py      # the same two, as PDFs
#   -> Kaggle: notebooks/kaggle_arm1_null_msa.ipynb     (GPU, ~165 h; Gate 3)
#      STAGE = null -> ladder -> singleseq -> armB -> analyse, resuming
$PY scripts/gate10_summary.py       # re-run after each Kaggle result lands
$PY scripts/build_report.py
```

Nothing is lost by running `gate10_summary.py` and `build_report.py` more than
once. Both read whatever result files exist and record the rest as not computed,
with the Gate 10 denominator fixed at six either way.

`scripts/bm_common.py` is a library. **Never run it directly** — it is imported
by the other three and holds the frozen decisions they share.

### Which file is in charge

1. **`PRE-REGISTRATION.md`** — the contract. Beats everything.
2. **`scripts/*.py`** — the tested implementation. Beats the walkthrough.
3. **`WALKTHROUGH.md`** — the explanation. Teaching copy; may lag.

If the walkthrough's code and a script ever disagree, the script is right, and
the walkthrough has a bug. Parts 6 and 7 carry banners saying exactly this.

### Experiment 003 completion status (concluded 2026-12-08)

| Item | Status | Notes |
|---|---|---|
| `PRE-REGISTRATION.md` §11 Part B | **Omitted (closed)** | Recorded in `PRE-REGISTRATION.md` Amendments |
| `Witness:` commit hash | **Done (verified on GitHub)** | `fb166ae7dd84` (`2026-12-05T23:55:44Z`; witness `9df39f3` `2026-12-06T15:49:35Z`), preceding all Arms 1–3 |
| `data/esm2_scores_003.csv` | **Done** | 113 allele variants scored via `notebooks/kaggle_esm2_scoring.ipynb` |
| `data/AlphaMissense-Search-P11712.tsv` | **Done** | 9,291 CYP2C9 variants fetched for Gate 7W |
| `results/wp2/residue_features.csv` & `results/arm1_strain_003.json` | **Done** | Step 5 executed on Kaggle CPU (2026-12-07); Gate 4 computed |
| Step 9 (`notebooks/kaggle_arm1_null_msa.ipynb`, Gate 3) | **Skipped (closed)** | Deliberately skipped (~165 GPU-h, outside confirmatory six) |
| Step 10 (Arm 4 holo-structure prediction) | **Skipped (trigger did not fire)** | Pre-registered trigger failed on C1, C2, and C3 |
