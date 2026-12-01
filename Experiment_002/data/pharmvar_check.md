# PharmVar verification record — Experiment 002

Star-allele definitions get revised, so the amino-acid changes used to build
`cyp2d6_six_sequences.fasta` must be checked against PharmVar before folding.
This file is the record of that check.

- **PharmVar release checked against: 6.2.29** (file date 2026-09-22)
- **Date checked: 2026-11-30**
- **How:** programmatically, against the official PharmVar CYP2D6 release
  download, not by reading the web page. The PharmVar REST API returns 401
  without a key, so the gene release archive was used instead:
  `https://www.pharmvar.org/get-download-file?name=CYP2D6&refSeq=ALL&fileType=zip&version=current`
- **Evidence committed alongside this file:**
  [pharmvar_core_definitions_6.2.29.tsv](pharmvar_core_definitions_6.2.29.tsv)
  (sha256 `7645b59b3e5d9c5ae8c7e5d9f763936d301d413b9d7bf6aedcb2cac9f1827706`)
- Checked by: Claude, programmatically from the release archive, 2026-11-30;
  website spot-check of \*17 and \*29 by the author, same day. The spot-check
  surfaced a website/archive discrepancy on \*29 — see "V136I vs V136M" below.

## Result: all five allele definitions match

PharmVar's own `VI` (variant impact) annotations, from the per-allele VCFs in
the 6.2.29 release, against what was folded:

| Allele | PharmVar 6.2.29 core missense | Used in this experiment | Match |
|---|---|---|---|
| CYP2D6\*1 | REFERENCE (no variants) | reference | ☑ |
| CYP2D6\*2 | R296C, S486T | R296C, S486T | ☑ |
| CYP2D6\*17 | T107I, R296C, S486T | T107I, R296C, S486T | ☑ |
| CYP2D6\*29 | V136I, R296C, V338M, S486T | V136I, R296C, V338M, S486T | ☑ † |
| CYP2D6\*10 | P34S, S486T | P34S, S486T | ☑ |
| break-it control | n/a — not a real allele | C443Y | n/a |

† The PharmVar **website** shows V136M for \*29, contradicting its own release
archive. Resolved in favour of V136I — see "V136I vs V136M" below.

Checks performed:

- ☑ **Core (allele-defining) variants match** at protein level for all five
- ☑ **No missense change has been added** to any definition — the core VCFs
  contain exactly the substitutions used, no more
- ☑ **None of the alleles has been deprecated, merged or renamed** — all five
  are present in the current 6.2.29 release, and the archive contains no
  deprecation or merge notice
- ☑ **CYP2D6\*1 is the reference haplotype**, and so is \*1.001. No \*1 suballele
  carries any missense variant, so the \*1 sequence folded is correct.

## Suballeles do not matter here, and that is a finding

The usual worry — "which suballele does this correspond to?" — turns out not to
apply at protein level. Every suballele of every allele in the set carries
**exactly the same missense set as its core allele**:

| Allele | Suballeles in 6.2.29 | Any with a different missense set? |
|---|---|---|
| \*2 | 39 (\*2.001–\*2.039) | **No** — all 2 missense, identical |
| \*10 | 9 | **No** — all 2 missense, identical |
| \*17 | 9 | **No** — all 3 missense, identical |
| \*29 | 1 (\*29.001) | **No** — 4 missense, identical |
| | **58 total** | |

The suballeles differ by intronic and synonymous variants only — e.g. \*2.001
carries 20 variants of which just 2 are missense. Since this experiment folds
protein sequence, **all suballeles of a given allele produce the same input**,
and the choice of suballele is irrelevant to the result.

Worth one line in the write-up: it means the six sequences represent the alleles
completely, at the protein level, rather than one arbitrary suballele each.

## One trap: \*29's V136I takes **two** nucleotide changes

This is the kind of thing that silently corrupts a result, so it is recorded in
full.

V136I is not a single-nucleotide change. The codon goes `GTG` → `ATC`, which
needs **both** of these, and PharmVar's core definition of \*29 lists them as two
separate rows:

| rsID | Position (NG_008376.4) | Change | On its own |
|---|---|---|---|
| rs61736512 | 6679 | `G` → `A` | `GTG`→`ATG` = **V136M** (methionine) |
| rs1058164 | 6681 | `G` → `C` | `GTG`→`GTC` = **synonymous**, still valine |
| **together** | 6679 + 6681 | `GTG` → `ATC` | **V136I** ✓ |

The per-allele VCF merges them into one multi-nucleotide row, `GTG` → `ATC`,
annotated `VI=V136I`. The haplotype TSV splits them, and **neither row on its
own says V136I**.

**Why this is easy to get wrong:** rs1058164 looks like background. It is
synonymous in isolation, and it appears in **230 CYP2D6 haplotypes** — including
\*1 suballeles and nearly every \*2 suballele — so it reads as a common
polymorphism with no protein consequence, exactly the kind of row you would
filter out as irrelevant. Drop it here and you build V136**M**: a different
amino acid, a different experiment, and no error anywhere.

**The lesson for anyone reusing this:** work from protein-level definitions or
the `VI` annotations, not from nucleotide rows you have judged individually.

### V136I vs V136M — resolved on three independent lines of evidence

The PharmVar **website** displays **V136M** on the CYP2D6\*29 page (checked
2026-11-30). That contradicts the release archive, so it was run down rather
than assumed either way. **V136I is correct**, on this evidence:

**1. Ensembl VEP, independent of PharmVar.** For CYP2D6 transcript
ENST00000645361, the reference codon at residue 136 is `GTG`:

| Variant | Codon change | Result |
|---|---|---|
| rs61736512 alone | `Gtg` → `Atg` | `ATG` = Met → **V136M** |
| rs1058164 alone | `gtG` → `gtC` | `GTC` = Val → **synonymous** |
| both together | `GTG` → `ATC` | `ATC` = Ile → **V136I** |

**2. PharmVar's own annotations distinguish the two cases correctly.** The
difference tracks exactly which variants an allele carries:

| Allele | Carries | PharmVar `VI` |
|---|---|---|
| CYP2D6\*107 | rs61736512 **only** | `V136M` |
| CYP2D6\*29 | **both** (`GTG`→`ATC`) | `V136I` |
| CYP2D6\*70, \*149, \*155, \*156, \*157, \*164, \*165, \*171 | **both** | `V136I` |

So PharmVar is internally consistent: one allele in the whole gene (\*107) has
V136M, and it is the only one carrying rs61736512 without rs1058164. Nine
alleles including \*29 carry both and are annotated V136I.

**3. Co-occurrence across the whole gene.** Of the haplotypes in release 6.2.29:
20 carry rs61736512, and 18 of those also carry rs1058164 (the exceptions being
\*107 and \*107.001). Separately, 212 haplotypes carry rs1058164 without
rs61736512, where it is synonymous — which is why it looks like background.

**Conclusion: CYP2D6\*29 is V136I, which is what was folded.** The website's
V136M appears to show the standalone impact of rs61736512 rather than the
combined effect of the allele's actual variant set.

- ☐ **Open, non-blocking:** report the website display discrepancy to PharmVar,
  and state it in the write-up. It does not change the sequence, but a reader
  who checks the website will see V136M and should find the discrepancy already
  addressed rather than appearing to be an error on our part.

### Correction notice

An earlier version of this file claimed the haplotype TSV omitted the second
change and would therefore yield V136M. That was wrong — the TSV lists both
rows; the first pass at it was truncated and missed the rs1058164 row. The
`GTG`→`ATC` outcome and the V136I assignment were unaffected. Recorded here
rather than quietly edited.

## Heme-ligating cysteine (the break-it control)

Found two independent ways, which agreed:

- **UniProt sequence features**: the only heme binding site annotated in P10635
  is residue **443**, which is a cysteine.
- **FxxGxxxCxG motif**: a single match in the sequence, cysteine at **443**.
  Context (residues 435–447): `PFSAGRRACLGEP` → F436-x-x-G439-x-x-x-**C443**-x-G445.
- 54 residues from the C-terminus, as expected for a P450.

Control is C443Y (cysteine → tyrosine).

- ☑ **Done (Part 4, 2026-12-01):** confirmed against 2F9Q (Rowland et al. 2006).
  All six AlphaFold models align to the crystal at 1.21–1.26 Å core RMSD with
  >90% sequence identity, confirming the pipeline is producing a sane CYP2D6
  fold. The UniProt and PDB residue numbering agree at position 443 (the 2F9Q
  structure starts at residue 23 with N-terminal substitutions that do not shift
  the numbering). C443 is the axial cysteine ligand coordinating the heme iron
  in the holo crystal. The break-it C443Y local RMSD at the destruction site is
  0.134 Å (well within the 0.384 Å local noise floor) — confirming the fold
  around the destroyed residue is undisturbed, exactly as the null result predicts.

## Allele deliberately not folded

**CYP2D6\*4** — the commonest non-functional allele in European populations — is
a splice-site defect, not a missense change. No structure-prediction method can
see it from a protein sequence, because the defective protein is never made.
This belongs in the write-up: it marks the outer boundary of what this entire
class of method can do.

## Contested ground truth

The CPIC function assignments are the comparison standard, and they are not
fixed. A 2025 study reported CYP2D6\*17 showing higher activity than its assigned
value for risperidone while \*29 showed very little, and argued activity values
should be substrate-dependent. State this in the write-up rather than hiding it.

- ☐ **Still open:** locate and cite that study properly before the write-up.

## Remaining open boxes

- ☑ **Spot-checked on [pharmvar.org/gene/CYP2D6](https://www.pharmvar.org/gene/CYP2D6)
  on 2026-11-30.** \*17 confirmed as T107I, R296C, S486T. \*29 displayed **V136M**
  on the website, contradicting the release archive — run down and resolved in
  favour of **V136I** on three independent lines of evidence (see above). This
  spot-check earned its keep: it surfaced a real inconsistency in the source.
- ☑ **C443 confirmed against 2F9Q (Part 4, 2026-12-01).** See "Heme-ligating
  cysteine" section above.
- ☐ **Still open (write-up task):** report the \*29 V136M website display
  discrepancy to PharmVar.
- ☐ **Still open (write-up task):** locate and cite the 2025 substrate-dependence
  study properly (CYP2D6\*17 higher activity for risperidone, \*29 very little;
  argues activity values should be substrate-dependent).
