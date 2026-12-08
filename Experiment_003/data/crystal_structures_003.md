# Crystal structure download log — Experiment 003

**Step:** 0.5
**Date performed:** 2026-12-04
**Script:** [scripts/step0_5_crystal_structures.py](../scripts/step0_5_crystal_structures.py)
**Machine-readable output:** [data/crystal_structures_003.json](crystal_structures_003.json)

Downloaded from `https://files.rcsb.org/download/{ID}.pdb` on the date above.

---

## Checksums

| PDB ID | SHA256 | Size (bytes) |
|---|---|---|
| 2F9Q | `c621ce279d102d6cb01f79019daaa58da890db3f6408a48d3d65644903cd6d7e` | 1,281,744 |
| 3QM4 | `a54fb446ff5f6de50bf780531f9a038a11f18db59dc65f02ffc3a4dc96af6e56` | 668,250 |
| 3TBG | `378ba25f138b2416bd1fc1ef0897474027b7ba93365a943d912301ba3f4992b8` | 1,384,695 |

Re-verify with:

```bash
cd data/structures && sha256sum 2F9Q.pdb 3QM4.pdb 3TBG.pdb
```

---

## What was downloaded

| PDB ID | Title (from header) | Resolution | Chains | Ligands (non-water) |
|---|---|---|---|---|
| 2F9Q | Crystal structure of human cytochrome P450 2D6 | 3.00 Å | A, B, C, D | HEM ×4, SO4 ×2 |
| 3QM4 | Human cytochrome P450 (CYP) 2D6 – prinomastat complex | 2.85 Å | A, B | HEM ×2, PN0 ×2, NI ×1 |
| 3TBG | Human cytochrome P450 2D6 with two thioridazines bound in active site | 2.10 Å | A, B, C, D | HEM ×4, RTZ ×8, ZN ×7, GOL ×7, PO4 ×1 |

Resolutions match the walkthrough's Step 0.5 table exactly. 3TBG carries 8 RTZ
(thioridazine) copies across 4 chains = **two per chain**, confirming the
walkthrough's "Thioridazine (×2)" annotation and confirming the ligand is in
fact modelled (the stated reason for preferring 3TBG over 4WNW).

---

## ✓ CHECKPOINT 0.5 — C443 verification (carry-forward from Experiment 002)

**2F9Q residue 443 = CYS. CONFIRMED.**

Verified further than the walkthrough asks: the heme iron is present in all
three structures and C443 is its axial ligand in each, at a distance consistent
with a genuine Fe–S coordination bond (~2.3 Å).

| PDB ID | Heme Fe coordinates (chain A) | Fe–C443(SG) distance |
|---|---|---|
| 2F9Q | (−12.796, 50.784, −6.164) | 2.431 Å |
| 3QM4 | (−12.824, −16.785, 37.045) | 2.340 Å |
| 3TBG | (7.824, 26.318, 4.250) | 2.388 Å |

All 11 key residues from Step 0.3 Table 2 are present and are the expected
amino acid in all three structures (11/11 in each).

This is the measurement that makes Experiment 002's central finding concrete:
in a real CYP2D6, C443 sits 2.3–2.4 Å from the heme iron and holds it in place.
In the AlphaFold models there is no heme at all, so the C443Y break-it control
removes a bond to a ligand the model never had. That is why its pLDDT was
unchanged (95.19 vs 96.0), and it is the thing to keep in view through Part 2.

---

## ⚠ Finding: 2F9Q is not wild-type CYP2D6

Checked each structure's sequence against UniProt P10635 residue by residue
(not assumed). **2F9Q differs from wild-type at three positions, in all four
chains:**

| Position | P10635 (WT) | 2F9Q | 3QM4 | 3TBG | PDB SEQADV annotation |
|---|---|---|---|---|---|
| 230 | Leu | **Asp** | Leu | Leu | `ENGINEERED MUTATION` |
| 231 | Leu | **Arg** | Leu | Leu | `ENGINEERED MUTATION` |
| 374 | Val | **Met** | Val | Val | *not annotated* |

L230D and L231R are deliberate solubilising mutations declared by the
depositors. V374M is **not** declared in SEQADV, which means the 2006
deposition was checked against a UniProt P10635 that had Met at 374 — i.e. the
reference sequence itself has been revised since. Either way, 2F9Q's modelled
sequence is not the *1 reference sequence that Experiment 002 folded.

**Why this matters.** The walkthrough assigns 2F9Q two jobs: open-state
calibration endpoint (Gate 2's denominator) and *structural alignment
reference*. Both import these three non-wild-type residues into every number
derived from them. 3QM4 and 3TBG are wild-type at all three positions.

**Decisions recorded here, before any analysis:**

1. Residues **230, 231 and 374 are excluded** from any superposition or RMSD
   computed against 2F9Q, including the Gate 2 open-to-closed calibration in
   Step 3.4. The exclusion is symmetric — the same three residues are dropped
   from 3QM4 — so the open-to-closed axis is measured on wild-type residues at
   both endpoints.
2. 2F9Q is retained as the **open-state endpoint** (it is the only open-state
   CYP2D6 structure available, so there is no alternative) but **3TBG replaces
   it as the structural alignment reference** wherever one is needed. 3TBG is
   better on every axis: 2.10 Å vs 3.00 Å, wild-type at all three positions,
   and no unresolved residues (see below).
3. Both the excluded-residue and all-residue versions of the open-to-closed
   RMSD will be reported in Step 3.4, so the effect of this choice is visible
   rather than buried.

---

## ⚠ Finding: residues 23–33 are not CYP2D6 in any of the three structures

The N-terminal membrane anchor was replaced with a soluble tag in all three
constructs. The PDB's own SEQADV records classify residues 23–33 as
`CLONING ARTIFACT` (2F9Q) or `EXPRESSION TAG` (3QM4, 3TBG), and 498–501 as a
His tag.

**The first authentic CYP2D6 residue in all three structures is residue 34.**

This corrects the walkthrough's Step 0.3 Table 1, which states that 2F9Q
"begins at residue 23". Two things are wrong with that:

- 2F9Q's `DBREF` claims 23–497, but the first residue actually *resolved* in
  the coordinates is **34**. 3QM4's and 3TBG's DBREF correctly say 34–497.
- Residues 23–33 are not CYP2D6 sequence at all, so even where they are
  resolved (3QM4 from 33, 3TBG from 31) they must not be compared to anything.

The walkthrough's conclusion — offset zero — is nevertheless **correct and now
verified**, not assumed: 99.3–99.8% of resolved residues carry exactly the
amino acid P10635 has at that number, and every disagreement is accounted for
by the tag region or the three 2F9Q mutations above. See
[residue_numbering_003.md](residue_numbering_003.md).

**Consequence for CYP2D6\*10 (P34S).** P34 is residue 34 — the *first*
authentic residue, directly abutting the expression tag, at the chain terminus
where both crystallographic order and AlphaFold confidence are at their worst.
Any P34S signal must be interpreted against that, and Part 1's pLDDT and RSA
columns for residue 34 should be read before any claim is made about \*10.

---

## ⚠ Finding: 2F9Q has a 10-residue unresolved gap

| PDB ID | Resolved range (chain A) | Unresolved within 34–497 |
|---|---|---|
| 2F9Q | 34–497 | **42–51 (10 residues)** |
| 3QM4 | 33–497 | none |
| 3TBG | 31–497 | none |

2F9Q is missing residues 42–51 entirely. Any residue-wise comparison involving
2F9Q must intersect residue sets rather than assume 1:1 correspondence — the
Step 3.4 code already does this via `get_ca_atoms_common`, so no change is
needed there, but the open-to-closed axis is defined on 454 − 3 = **451
residues**, not 464, and that number should be reported alongside the RMSD.

---

## Completed Table 1 (replaces the walkthrough's Step 0.3 Table 1)

| PDB ID | First resolved | First authentic | Last | Offset vs P10635 | Gaps | Non-WT residues | Notes |
|---|---|---|---|---|---|---|---|
| 2F9Q | 34 | 34 | 497 | **0 — verified** | 42–51 | L230D, L231R, V374M | Open state; 3.00 Å; Rowland et al. 2006 |
| 3QM4 | 33 | 34 | 497 | **0 — verified** | none | none | Closed state; 2.85 Å; prinomastat |
| 3TBG | 31 | 34 | 497 | **0 — verified** | none | none | Closed/substrate-bound; 2.10 Å; **preferred reference** |

---

## Source

According to PubMed, the 2F9Q structure paper is Rowland P, Blaney FE, Smyth MG,
et al. "Crystal structure of human cytochrome P450 2D6." *J Biol Chem* 2006;
281(11):7614–22. PMID 16352597.
[DOI](https://doi.org/10.1074/jbc.M511232200)

Its abstract independently confirms the four active-site residues this
experiment relies on in Step 0.3 Table 2 and Step 2.5: "many important residues
that have been implicated in substrate recognition and binding, including
Asp-301, Glu-216, Phe-483, and Phe-120", and states the role of Phe-120 is "to
control the orientation of the aromatic ring found in most substrates with
respect to the heme". The walkthrough's F120/F483 substrate-channel measurement
in Step 2.5 therefore rests on the depositors' own structural interpretation.

Note that the paper reports the structure at 3.0 Å, matching the header.
