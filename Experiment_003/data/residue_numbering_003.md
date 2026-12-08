# Canonical residue numbering table — Experiment 003

**Step:** 0.3
**Date performed:** 2026-12-04
**Script:** [scripts/step0_3_residue_numbering.py](../scripts/step0_3_residue_numbering.py)
**Machine-readable output:** [data/residue_numbering_003.json](residue_numbering_003.json)
**Reference sequence:** UniProt P10635 (CP2D6_HUMAN), 497 aa, from
[02/data/P10635.fasta](../../02/data/P10635.fasta) — the same copy Experiment 002
used, so both experiments are checked against one reference.

> The point of this step is that the numbering is **verified**, not assumed.
> Residue 296 in the AlphaFold model, residue 296 in 2F9Q and position 296 of
> P10635 are confirmed to be the same residue. Every comparison in Parts 1–5
> depends on this.

---

## Table 1 — Crystal structure coverage

| PDB ID | First resolved | First authentic | Last | Offset vs P10635 | Unresolved (34–497) | Non-WT residues |
|---|---|---|---|---|---|---|
| 2F9Q | 34 | 34 | 497 | **0 — verified (451/454)** | 42–51 | L230D, L231R, V374M |
| 3QM4 | 33 | 34 | 497 | **0 — verified (464/464)** | none | none |
| 3TBG | 31 | 34 | 497 | **0 — verified (464/464)** | none | none |

**Offset is zero in all three.** Verified residue by residue: for 98%+ of
resolved residues, the amino acid at number *N* in the structure is the amino
acid at position *N* of P10635. 3QM4 and 3TBG agree at **100%** of authentic
residues (464/464). 2F9Q's three disagreements are fully accounted for (see
below) — none of them is an offset.

**Two corrections to the walkthrough's Step 0.3 Table 1:**

1. It states 2F9Q's first residue is 23. The first *resolved* residue is **34**.
   2F9Q's `DBREF` does claim 23–497, but those coordinates are not in the file.
2. It lists 3QM4's first residue as 32; it is **33**.

**Residues 23–33 are not CYP2D6 in any of the three structures.** The
N-terminal membrane anchor was replaced with a soluble tag; the PDB's own
`SEQADV` records mark 23–33 as `CLONING ARTIFACT` (2F9Q) or `EXPRESSION TAG`
(3QM4, 3TBG), and 498–501 as a His tag. **The first authentic CYP2D6 residue in
every crystal structure is 34.** Residues below 34 must be excluded from any
crystal-vs-model comparison even where they are resolved.

**2F9Q is not wild-type** at three positions, consistently across all four
chains: L230D and L231R are declared `ENGINEERED MUTATION` (solubilising);
V374M is undeclared, implying P10635 has been revised since the 2006
deposition. Exclusion decisions are recorded in
[crystal_structures_003.md](crystal_structures_003.md).

---

## Table 1b — AlphaFold2 model coverage (Experiment 002, rank_001)

| Allele | Residues | n | Contiguous | Offset | Differs from P10635 at |
|---|---|---|---|---|---|
| \*1 | 1–497 | 497 | yes | **0** | *nothing* |
| \*2 | 1–497 | 497 | yes | **0** | 296 R→C, 486 S→T |
| \*17 | 1–497 | 497 | yes | **0** | 107 T→I, 296 R→C, 486 S→T |
| \*29 | 1–497 | 497 | yes | **0** | 136 V→**I**, 296 R→C, 338 V→M, 486 S→T |
| \*10 | 1–497 | 497 | yes | **0** | 34 P→S, 486 S→T |
| C443Y | 1–497 | 497 | yes | **0** | 443 C→Y |

AlphaFold models start at residue 1 of the input FASTA and are complete and
contiguous, so model numbering **is** P10635 numbering with no offset. Combined
with Table 1, residue *N* means the same thing everywhere in this experiment.

### This independently re-derives the Experiment 002 sequences

Each variant differs from the reference at **exactly** its defining
substitutions and at no other position. Read backwards out of the folded
coordinates, this confirms what AlphaFold actually folded — independently of
Experiment 002's own records and of PharmVar:

- \*2 = R296C + S486T ✓
- \*17 = T107I + R296C + S486T ✓ (= \*2 + T107I — the nested structure holds)
- \*29 = V136I + R296C + V338M + S486T ✓ (= \*2 + V136I + V338M)
- \*10 = P34S + S486T ✓
- C443Y break-it control = C443Y only ✓

**The \*29 trap is confirmed resolved the right way.** Residue 136 in the folded
\*29 model is **isoleucine**, not methionine. Experiment 002 folded V136**I**, as
the PharmVar release archive specifies, not the V136M the PharmVar website
displays. See [pharmvar_check_003.md](pharmvar_check_003.md).

---

## Table 2 — Key residue positions (all verified against P10635)

| Residue | Expected | In \*1 | pLDDT in \*1 | In 2F9Q | In 3QM4 | In 3TBG | Role |
|---|---|---|---|---|---|---|---|
| C443 | CYS | CYS ✓ | **96.0** | CYS | CYS | CYS | Heme axial ligand; FxxGxxxCxG |
| D301 | ASP | ASP ✓ | **93.6** | ASP | ASP | ASP | Proton relay; essential for catalysis |
| E216 | GLU | GLU ✓ | **75.3** | GLU | GLU | GLU | Active site |
| F120 | PHE | PHE ✓ | **92.8** | PHE | PHE | PHE | Substrate binding; orients aromatic ring |
| F483 | PHE | PHE ✓ | **87.1** | PHE | PHE | PHE | Substrate binding |
| T107 | THR | THR ✓ | **82.8** | THR | THR | THR | \*17 substitution (T107I) |
| V136 | VAL | VAL ✓ | **92.1** | VAL | VAL | VAL | \*29 substitution (V136I) |
| R296 | ARG | ARG ✓ | **94.6** | ARG | ARG | ARG | \*2/\*17/\*29/\*10 shared (R296C) |
| V338 | VAL | VAL ✓ | **98.2** | VAL | VAL | VAL | \*29 substitution (V338M) |
| P34 | PRO | PRO ✓ | **96.9** | PRO | PRO | PRO | \*10 substitution (P34S) |
| S486 | SER | SER ✓ | **94.0** | SER | SER | SER | Shared by all variants (S486T) |

**11/11 correct in the AlphaFold \*1 model and in all three crystal
structures.** F483 is confirmed as phenylalanine at 483 — the walkthrough's
caveat that it "may be listed as F481 in some numbering" does not apply here.

### RECORD THIS — pLDDT at the residues the experiment depends on

The pLDDT spread across these eleven residues is wide, and it is not random
with respect to what we want to measure:

| Residue | pLDDT | Note |
|---|---|---|
| V338 | 98.2 | highest |
| P34 | 96.9 | high, despite being the chain terminus |
| C443 | 96.0 | matches Exp 002's wild-type value |
| R296 | 94.6 | |
| S486 | 94.0 | |
| D301 | 93.6 | |
| F120 | 92.8 | |
| V136 | 92.1 | |
| F483 | 87.1 | |
| **T107** | **82.8** | **the \*17-defining residue — second lowest** |
| **E216** | **75.3** | **active site — lowest; only 5.3 above the mask cut-off** |

Two of these are load-bearing and shaky:

- **T107 at 82.8** is the single substitution that distinguishes \*17 (decreased
  function) from \*2 (normal function). The entire \*17 nested contrast in
  Step 2.6 and Step 5.1 rests on this one position, and it is the second-least
  confident residue in the table — while V338, which does *not* differentiate
  function on its own, sits at 98.2. If the \*17 contrast comes out near zero,
  low confidence at T107 is a candidate explanation that must be stated rather
  than attributed to biology.
- **E216 at 75.3** passes the pLDDT ≥ 70 mask by 5.3 points. It is an active
  site residue named in Rowland et al. 2006. It survives masking, but it is
  close enough to the cut-off that Step 2.3 should report it explicitly.

**P34's pLDDT of 96.9 is a surprise worth flagging.** Residue 34 is the first
authentic residue and sits at the terminus, where confidence is normally
poorest — yet AlphaFold is more confident here than at the active site. Since
P34 is \*10's defining substitution, this is relevant to interpreting \*10 and
should be checked against the per-residue profile in Part 1 (Step 1.5 asks
whether low-pLDDT regions coincide with substitution sites; for \*10 the answer
appears to be no).

---

## ✓ CHECKPOINT 0.3 — complete

- AlphaFold \*1 covers residues 1–497, contiguous, **offset 0**.
- Crystal offsets vs P10635: 2F9Q = **0**, 3QM4 = **0**, 3TBG = **0**.
- All 11 key residues correct in AlphaFold \*1 and in all three crystals.
- No offset correction scheme is required.
- **Constraint carried forward:** residues < 34 exist in the models but not
  authentically in any crystal; residues 42–51 are absent from 2F9Q; residues
  230, 231 and 374 are non-WT in 2F9Q. Intersect residue sets; never assume 1:1.
