# PharmVar verification record — Experiment 003

**Step:** 0.2
**Date checked:** 2026-12-04
**Script:** [scripts/step0_2_pharmvar_check.py](../scripts/step0_2_pharmvar_check.py)
**Machine-readable output:** [data/pharmvar_check_003.json](pharmvar_check_003.json)

Experiment 002 verified these definitions on 2026-11-30. This is an independent
re-check against the release that is current *today*, as Step 0.2 requires —
PharmVar revises definitions, and a new experiment must not inherit an
assumption.

---

## What was checked, and how

- **Release checked: 6.2.29** — still the current release. Determined two ways
  that agree: the server's `Content-Disposition` header named the download
  `CYP2D6-6.2.29.zip`, and the archive's own top-level folder is
  `CYP2D6-6.2.29/`.
- **File date inside archive: 2026-09-22** (every file; `fileDate=20260922` in
  the VCF headers). Matches the file date Experiment 002 recorded.
- **Downloaded from:**
  `https://www.pharmvar.org/get-download-file?name=CYP2D6&refSeq=ALL&fileType=zip&version=current`
- **Archive SHA256:**
  `806d20245ec19a99048ee0023bed90a7521ef5c611f5b404c7fa36284ace0484`
  (13,598,851 bytes, 2,275 files, 566 per-allele VCFs under `RefSeqGene/`)
- **Method:** parsed the `VI=` (variant impact) annotation out of every
  per-allele VCF in the release archive, programmatically. **The website display
  was not used** — it disagrees with the archive on \*29, which is the trap the
  walkthrough warns about and which Experiment 002 documented.
- **Reference sequence:** NG_008376.4 (RefSeqGene), as used by PharmVar.

**Evidence retained** in [data/pharmvar_vcf_6.2.29/](pharmvar_vcf_6.2.29/) — the
four allele-defining VCFs, straight out of the archive, so this check can be
re-run without re-downloading:

| File | Bytes | SHA256 (first 16) |
|---|---|---|
| `CYP2D6_2.vcf` | 333 | `edc29622589e9ef9` |
| `CYP2D6_10.vcf` | 334 | `1271aefde58a6215` |
| `CYP2D6_17.vcf` | 379 | `718e5c123925467b` |
| `CYP2D6_29.vcf` | 420 | `0f3153914b344172` |

---

## ✓ CHECKPOINT 0.2 — Result: all five definitions unchanged. No re-fold required.

| Allele | PharmVar 6.2.29 (current, re-derived) | Used in Exp 002 | Match | Suballele VCFs |
|---|---|---|---|---|
| CYP2D6\*1 | REFERENCE (no missense) | reference | ☑ | 68 |
| CYP2D6\*2 | R296C, S486T | R296C, S486T | ☑ | 40 |
| CYP2D6\*17 | T107I, R296C, S486T | T107I, R296C, S486T | ☑ | 10 |
| CYP2D6\*29 | V136I, R296C, V338M, S486T | V136I, R296C, V338M, S486T | ☑ | 2 |
| CYP2D6\*10 | P34S, S486T | P34S, S486T | ☑ | 10 |

- ☑ No missense change added to, or removed from, any definition.
- ☑ No allele deprecated, merged or renamed — all five present in 6.2.29.
- ☑ Within each allele, **every suballele carries an identical missense set**
  (checked across all 130 suballele VCFs for these five alleles). So the choice
  of suballele cannot change the folded protein, and the six sequences
  represent the alleles completely at protein level. This reproduces
  Experiment 002's finding.
- ☑ **\*1 is the reference at protein level.** There is no bare `CYP2D6_1.vcf`;
  \*1's 68 suballele VCFs do each carry variants, but **not one of them has any
  `VI=` protein impact** — they are intronic/synonymous only. So every \*1
  suballele translates to the reference sequence.

---

## The loop is closed: release → folded coordinates

Experiment 002's check compared the release against its *intended* sequences.
This check goes one step further and compares the release against the amino acid
sequences **read back out of the folded AlphaFold models** (via
[residue_numbering_003.md](residue_numbering_003.md)). That tests the
definitions and the folding together:

| Allele | Substitutions in the folded model | Current release | Match |
|---|---|---|---|
| \*1 | *reference* | *reference* | ☑ |
| \*2 | R296C, S486T | R296C, S486T | ☑ |
| \*17 | T107I, R296C, S486T | T107I, R296C, S486T | ☑ |
| \*29 | V136I, R296C, V338M, S486T | V136I, R296C, V338M, S486T | ☑ |
| \*10 | P34S, S486T | P34S, S486T | ☑ |

Each folded model differs from P10635 at exactly its defining substitutions and
at **no other position**. Nothing was pasted wrong, truncated or silently
altered, and nothing has drifted since Experiment 002.

---

## The \*29 trap: V136I confirmed, website still wrong

The walkthrough's warning is confirmed intact. From `CYP2D6_29.vcf` in the
current release archive, verbatim:

```
#CHROM        POS   ID           REF  ALT  QUAL FILTER INFO
NG_008376.4   6679  .            GTG  ATC  .    .      VI=V136I;
NG_008376.4   7870  rs16947      C    T    .    .      VI=R296C;
NG_008376.4   8203  rs59421388   G    A    .    .      VI=V338M;
NG_008376.4   9200  rs1135840    G    C    .    .      VI=S486T;
```

**PharmVar's own archive annotates residue 136 as V136I**, via a
multi-nucleotide change `GTG→ATC` at position 6679 — two simultaneous
nucleotide substitutions (rs61736512 at 6679 G>A plus rs1058164 at 6681 G>C).
The 6679 change alone would give V136M, which is why the website's
single-variant display shows V136M. **Both nucleotide changes are required**,
and together they give isoleucine.

Note that the archive now represents this as a *single* VCF row with a
compound REF/ALT (`GTG→ATC`), rather than as two separate rows. That is the
unambiguous form, and it makes PharmVar's intent explicit.

**Experiment 002 folded V136I. The archive confirms this is correct**, and the
folded \*29 model carries isoleucine at 136 (verified in Step 0.3). Had the
website been followed, \*29 would have been folded with the wrong residue and
every \*29 result would be invalid.

### Open task carried forward from Experiment 002

The website/archive discrepancy **has not been fixed** as of release 6.2.29
(file date 2026-09-22). The open task from Experiment 002 — report it to
PharmVar — remains open, and should be noted in the Experiment 003 write-up
(walkthrough Step 5.4, item 6).

> **Update (2026-12-08 — CLOSED):** Live inspection of
> `https://www.pharmvar.org/gene/CYP2D6` (PharmVar Version 6.2.30, updated
> 2026-12-08) confirmed that both `CYP2D6*29` (`PV00453`) and `CYP2D6*29.001`
> (`PV02350`) display the grouped variant `1660G>A+1662G>C (rs61736512,
> rs1058164, V136I)` (`6679G>A+6681G>C` in Sequence Start view). `V136M` is
> shown only on `CYP2D6*107` (`1660G>A` without `1662G>C`), which is
> biologically correct. No bug report to PharmVar is required; the parsing
> warning against evaluating `rs61736512` and `rs1058164` independently from
> ungrouped single-SNV rows still applies.

---

## Notes

- The archive SHA256 above is not comparable to the checksum in Experiment 002's
  `pharmvar_check.md`: that one was the SHA256 of the derived
  `pharmvar_core_definitions_6.2.29.tsv`, not of the download. Experiment 002
  did not record an archive checksum; it is recorded here for the first time, so
  future releases can be diffed against this one.
- The PharmVar REST API returns 401 without a key, so the release archive is the
  access route, as in Experiment 002.
