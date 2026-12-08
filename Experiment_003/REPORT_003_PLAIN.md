# Experiment 003, explained simply

**Author:** Ebenezer S. Kunehepon · **Project:** BioMorph  
**Date:** 2026-12-08  
**Pre-registration:** commit `fb166ae7dd84`  
**Made by:** `scripts/build_report.py`, from the files in `results/`

This is the same experiment as [REPORT_003.md](REPORT_003.md), with the statistics taken out. No biology is assumed. Nothing here is simplified into being untrue; where something is uncertain, it says so. Every number is gathered at the end, in section 9, so you can check any sentence in this file.

---

## 1. What we wanted to know

Your liver has a tiny machine in it. It is called **CYP2D6**.

Its job is to chop up medicines. It handles about one in four of the common ones. Codeine. Some antidepressants. Some heart drugs.

Everybody's machine is a little bit different. Some chop fast. Some chop slowly. **This matters a lot.**

Give a normal dose to a fast chopper, and the medicine is gone before it helps. Give the same dose to a slow chopper, and it piles up until it hurts them.

So doctors want to know, for each kind of machine: **how fast does it chop?**

Finding that out in a laboratory is slow and expensive. For most kinds, nobody has ever done it. So people hope a computer can guess instead.

**We wanted to know two things about those guesses.** Are they any good? And are they worse for some people than for others?

> **Why the second question.** Some kinds of this machine are common in Africa and rare in Europe. The laboratory record for those kinds is already thin. If the computer guesses worst in exactly the same places, then the thing meant to close the gap makes it wider.

## 2. What we did

Four separate checks.

| | What it asked |
|---|---|
| **Check 1** | The computer draws pictures of six kinds of machine (the ordinary one, four real variants, and one deliberately dead control). Do the broken ones look broken? |
| **Check 2** | Line up every known kind. Are the unstudied ones the African ones? |
| **Check 3** | When the computer is wrong, is it wrong in one particular way? |
| **Check 4** | A follow-up, only if check 3 found damage near the working tip. |

**One rule mattered more than all the rest.** Before we computed anything, we wrote down what would count as a yes — every cutoff and verdict — and committed it publicly on GitHub (`fb166ae7dd84`, 2026-12-05 23:55 UTC) before running any analysis.

> **Why, with a card game.** Imagine betting on which card comes up. But you get to say what you bet on *after* you see it. You would win every time. And your winning would mean nothing at all.

That rule has a cost, and we paid it. We were not allowed to change our minds later. We made eight guesses in advance. **Four of them were wrong.** They are all still in the report, marked wrong.

We also ran every test once on **shuffled** answers first. If a test finds something in nonsense, the test is broken. None did.

## 3. What we found

### Are the unstudied machines the African ones?

**No.** But what we found instead is worse.

There are **143 known kinds** of this machine. **66 of them have no answer at all.** Nobody has ever established what they do.

That is almost half.

Even before any statistical adjustment, African and non-European kinds were **not** more likely to be unstudied than European ones. Accounting for how common or widely surveyed each kind is did not reveal an ancestry gap either.

> **In plain words.** It is not that African kinds alone get ignored. Almost half of **all** known kinds — regardless of where they come from — have never been established in a laboratory.

### Does the computer guess worse for African kinds?

**No.**

We tested two different guessing programs. One looks at shape. One reads the machine's recipe like a sentence. Neither was reliably worse for African or non-European kinds — both on the full test set (45 kinds) and in a follow-up check restricted to the 28 kinds whose change is a clean single-letter protein swap.

The pre-registration predicted the opposite before looking. That prediction was wrong, and it stays written down.

### Where somebody did study a machine, was the evidence thinner for some?

**No. But look at how thin it is for everybody.**

| How good is the evidence? | How many kinds |
|---|---|
| Definitive | 1 |
| Strong | 4 |
| Moderate | 12 |
| Limited | 59 |

**One kind.** Out of all 143, exactly one has evidence anybody would call definitive. 59 are rated as thin.

> **In plain words.** The evidence is not shared out unfairly. There is just barely any evidence for anyone.

### Could we test the computer's mistakes on this machine?

**No. This is the honest failure of the experiment.**

The plan was to borrow laboratory measurements from a cousin machine. Somebody has measured the cousin properly. The two machines are about **half** the same, and that sounded like enough.

It was not. We needed **76** particular spots. Only **22** of them were the same part in both machines.

Borrowing a measurement from the wrong part does not give you a wrong answer. It gives you a **confident** wrong answer. That is far worse.

So the rule we wrote in advance stopped the test. **Losing a test to your own rule is the rule working.**

> **In plain words.** You cannot learn what happens when you swap a car's left mirror by studying what happens when somebody swaps a different car's steering wheel. However alike the two cars are overall.

**This is a warning for anybody else planning the same shortcut.** Check the parts one at a time. Do not trust how alike the two things look overall.

### So is there anything solid here?

**Yes. One thing, and it is solid.**

We could not test the cousin trick on our machine. But we could test the idea **inside the cousin itself**, where the measurements already exist. We had allowed ourselves that fallback in advance.

There are two ways a machine like this can fail.

1. **It falls apart.** Built wrong. Never comes together. There is nothing there.
2. **It is there, and it does not work.** Looks perfect. The working tip is ruined.

**The computer is much better at spotting the first kind.** Across 902 measured changes, it missed the second kind nearly **twice as often**.

> **In plain words.** The computer is a very good carpenter and a poor mechanic. Show it a chair with a snapped leg and it says "broken" straight away. Show it a chair that is perfectly built, but bolted to the floor so nobody can sit in it, and it says "looks fine to me".

This matters for medicine. **The failures doctors care about are usually the second kind.** The machine is there, built correctly, and it simply does not chop the drug.

### Check 1 — do the broken machines look broken?

**No.**

We asked whether a single computer picture can tell a working machine from a slow one. It cannot.

**But the test was tiny, and we knew that in advance.** We drew six kinds of machine: the ordinary one, four real clinical variants, and one deliberately dead control. Leaving out the ordinary baseline and the artificial knockout leaves only **4 real kinds** to compare statistically. You cannot learn much from four of anything.

So on its own, this check means we **could not tell**. It does **not** mean there is nothing there. That distinction was written down before we looked, so a thin result could not later be dressed up as a finding.

**There is a far clearer way to see it, though. It needs no statistics at all.**

We built one machine on purpose to be completely dead. We threw away the single part that holds the iron. The iron is where all the chemistry happens. Without that part, the machine does not work slowly. **It does not work at all.**

So the computer's picture of it should look obviously wrong. Here is how different each picture looked from the ordinary machine. Bigger means more different.

| The machine | Does it work? | How different did its picture look? |
|---|---|---|
| `*2` | yes, normally | 1.17 |
| `*17` | partly | 1.15 |
| `*29` | partly | 2.22 |
| `*10` | barely | 0.28 |
| `C443Y` | **not at all** | 0.35 |
| *the ordinary machine, drawn five times* | *yes* | *typical redraw noise up to 1.16 (95th pct)* |

**Read the last two rows together.** The completely dead machine scored 0.35. Drawing the *same healthy machine* twice gives up to 1.16 (95th percentile; max 1.17).

So the dead machine looked **more normal** than the ordinary machine looks compared to itself. Meanwhile `*29`, which still works about half as well as normal, scored 2.22 (inflated by a floppy tail end; in the main body it is 1.14, the same as normal-working `*2`).

> **In plain words.** You ask an artist to draw five cars. Then you ask which ones are roadworthy. The car with no engine comes back looking the most normal of all of them. A car that only needs a service comes back looking the most wrecked.
> You would not then argue about whether five cars was enough. **You would stop asking the artist.**

**And this is not the artist being bad at drawing.** The missing part is a chemical one. The iron it holds is not in the picture at all. The machine still folds into the right shape. It just cannot do any chemistry.

So there was never anything for the drawing to show. **That is the same blind spot the cousin-machine test found, from a completely different direction.** Intact but useless is what these tools cannot see.

## 4. The answer

Two halves.

**We did not find the unfairness we went looking for.** The computer is not worse at the African kinds of this machine. Not in any way these kinds can show.

**We found something real instead, and it is worse.** What is missing for African kinds is missing for nearly every kind. **Nobody has done the laboratory work.** 66 of 143 kinds have no answer. Exactly one has good evidence.

And the tool people hope will fill that gap has a specific blind spot. It is good at spotting a machine that fell apart. It is poor at spotting one that is intact and simply does not work. **That second kind is the one that changes a prescription.**

> **The whole thing in one sentence.** The computer is not unfair. It is **unfinished** — and so is the laboratory record it was supposed to replace.

## 5. What we got wrong

We made eight guesses before we started. **Four were wrong. Two were right. One was half right. One could not be tested.**

They are all listed, with what happened to each, in section 7 of [REPORT_003.md](REPORT_003.md).

**Four out of eight is not a bad score.** It is the point of writing guesses down. If all your guesses come true, it usually means you wrote them afterwards, or they were too safe to be worth making.

The biggest miss: the pre-registration expected the computer to be worse for African kinds. **It is not.** The real problem turned out to be somewhere else entirely — in the laboratory record, not in the computer.

## 6. What this does not say

A result without its limits is a slogan. Here are the limits.

- Gate 4 has n=4 alleles and 1 denominator degree of freedom. The test was pre-registered at this size; a non-significant p-value is an underpowered result, not evidence for the null.
- Gate 3 was not computed here: the MSA depth ladder needs fresh ColabFold runs (kaggle_arm1_null_msa.ipynb). Gate 3 is NOT one of the six confirmatory tests, so Gate 10 is unaffected.
- The null distribution used here comes from the five ranked models already on disk (10 pairs), not the pre-registered 25-model dropout null. It is reported as such and the dropout null remains outstanding.
- DSSP was unavailable (failed: Exception): secondary structure, solvent accessibility and the buried-helix proline control are missing. Gates 1, 2 and 4 do not depend on them.
- Gate 8 FAILED (coverage 28.9%): Arm 3 makes no CYP2D6 claim; the CYP2D6 extension is HYPOTHESIS ONLY.
- Arm 3's internal validation FAILED: no CYP2D6 mechanism claim, whatever the p-value. Validation OVERRIDES.
- Arm 4 trigger did not fire: Part 8 is NOT run, and the report must state which condition failed, with numbers.

And three more, in plain words.

- **This is one machine.** CYP2D6 is unusually well studied. It also has a very large family of relatives, which is what these computer tools feed on. A machine with fewer relatives could behave completely differently. Do not carry the fairness result over to it.

- **"We found no difference" is not "there is no difference."** We could only score the computer on 45 kinds. A small unfairness would be invisible to us. What we can say is that a **large** one is not there.

- **The solid finding is in the cousin machine, not ours.** It is real there. Carrying it over to CYP2D6 needs CYP2D6's own measurements, and those do not exist yet. Nothing here lets anybody skip that.

## 7. What should happen next

**1. Measure things.** Not a better computer program — measurements. 66 kinds with no laboratory answer is the bottleneck. No amount of guessing fixes that.

**2. Test the blind spot where it counts.** The carpenter-and-mechanic finding is solid in the cousin machine. Confirming it in ours needs our own measurements.

**3. Stop borrowing between machines without checking each part.** Being half the same overall hid the fact that most of the parts we needed were different.

**4. Where we stopped.** One optional extra check (Gate 3: testing how much the number of related genes matters) would have taken about five weeks of GPU time and was deliberately **skipped** to close out this experiment. None of the six main tests depend on it.

## 8. How to check any of this

Nothing in this file was typed by hand. A program read the result files and wrote it.

| If you want to | Look at |
|---|---|
| see the raw results | the files in `results/` |
| see the program that wrote this | `scripts/build_report.py` |
| see the rules, fixed before any result existed | `PRE-REGISTRATION.md` |
| see the full scientific version | [REPORT_003.md](REPORT_003.md) |
| do the whole thing yourself | [WALKTHROUGH.md](WALKTHROUGH.md), from **START HERE** |

**Disagreeing with how we read these numbers is welcome. Disagreeing with the numbers themselves is checkable.**

## 9. The numbers, for anybody who wants them

Kept out of the text above on purpose, so the story stays readable. Nothing here is new — it is the same figures, written the way a scientist would.

A **p-value** is the chance of seeing a pattern this strong if nothing real were going on. Small means surprising. We required below **0.01**. A **q-value** is the same thing after allowing for the fact that we ran six tests at once, which we fixed in advance so nobody could keep adding tests until one passed.

| The six locked tests | p | q | Fired? |
|---|---|---|---|
| Gate 4  Arm 1 nested F-test | 0.20110 | 0.52565 | no |
| Gate 5  annotation ~ ancestry | 0.52565 | 0.52565 | no |
| Gate 6  AlphaMissense error | 0.38565 | 0.52565 | no |
| Gate 6  ESM-2 error | 0.39383 | 0.52565 | no |
| Gate 7W mechanism (within CYP2C9) | 0.00154 | 0.00924 | **YES** |
| Gate 9  evidence depth | 0.45307 | 0.52565 | no |

**Final verdict: F — Mechanism without disparity.**

**Check 1 verdict: C — Wrong instrument.** The picture test covered 4 kinds of machine, which leaves one degree of freedom — close to the minimum a test of this shape can have.

**The solid finding, in full.** In the cousin machine, across 902 measured changes: the computer missed 17.6% of the intact-but-useless kind, against 9.6% of the fell-apart kind. Odds ratio 0.495.

**Why the borrowing was stopped.** The two machines are 41.2% identical over 485 aligned positions, but coverage of the positions we needed was only 28.9%, against a pre-registered requirement of 60%.

