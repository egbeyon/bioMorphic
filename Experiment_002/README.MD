# Walkthrough — Experiment 002, step by step

Written to be followed in order, with nothing assumed. Every code block is a
Colab cell you can paste and run. Where something can silently ruin the
experiment, it says so.

**Read this first:** the single most important rule in this experiment is that
you do not fold anything until Part 3. Parts 1 and 2 exist to make the folds
mean something. Skipping ahead doesn't save time, it just produces numbers you
can't defend.

---

## Part 0 — What are we actually doing, in plain words

Your body breaks down medicines using enzymes. One of the most important is
called **CYP2D6**. Different people carry slightly different versions of the
gene for it, and some of those versions work less well — meaning the same dose
of a drug can be too much or too little for different people.

Two of those weaker versions, called **\*17** and **\*29**, are common in
sub-Saharan African populations. `*17` differs from the normal version at three
positions and `*29` at four — a handful of single letters changed in a chain of
497. And as you'll see below, only one or two of those letters are what actually
distinguish them from a normal-working version.

**AlphaFold2** is a program that predicts a protein's 3D shape from its
sequence of letters. Our question: if we change those few letters, does
AlphaFold2 predict a different shape?

We expect **no**. We expect it to return essentially the same shape every time,
because it leans heavily on sequences of similar proteins from other species,
and one changed letter gets drowned out.

**If we're right, that's the result.** It would show that shape prediction can't
be used to assess these alleles — which matters, because people might otherwise
assume it can.

### The trick that makes this a real experiment

We fold six sequences, not two. The important one is **\*2**.

- \*17 differs from normal at 3 positions. **Two of those 3 are also in \*2.**
- But \*2 **works normally**. \*17 does not.
- So the only thing that can explain \*17's reduced function is its one
  remaining change, T107I. Same logic for \*29, which shares the same two with
  \*2 and adds V136I and V338M.

So if AlphaFold2 says "\*17 looks different from normal", we must ask: does it
*also* say \*2 looks different? If yes, it isn't detecting broken function — it's
just detecting "these letters aren't the usual ones". Useless.

And we include a **break-it control**: a sequence we deliberately sabotaged so
it absolutely cannot work. If AlphaFold2 returns a confident, healthy-looking
shape for *that*, the limitation is proven beyond argument.

### Glossary — look things up here rather than guessing

| Term | What it means |
|---|---|
| **amino acid / residue** | One link in the protein chain. 497 of them here. Each has a one-letter code. |
| **substitution** like `T107I` | At position 107, the amino acid `T` was replaced by `I`. Read it: "T at 107 becomes I". |
| **allele** / **star allele** (`*17`) | A named version of a gene found in real people. |
| **wild-type** | The normal reference version. Here, `CYP2D6*1`. |
| **Cα (C-alpha)** | The central atom of each residue. We compare shapes using just these — one point per residue. |
| **RMSD** | One number for "how different are these two shapes", in ångströms (Å). 0 Å = identical. Under ~0.5 Å = basically the same shape. |
| **pLDDT** | AlphaFold's own confidence, 0–100, for each residue. Above 90 = very confident. Below 50 = it's guessing. |
| **MSA** | The pile of similar sequences from other species that AlphaFold reads to make its prediction. **This is why we expect a null result.** |
| **heme** | An iron-containing molecule CYP2D6 must hold to do its job. |
| **apo** | "Without its partner molecule." Our predictions are apo — no heme in them. |
| **ColabFold** | A free, easy way to run AlphaFold2 in Colab. |
| **the 5 models** | AlphaFold2 is really five trained networks. Each gives its own answer for the same sequence, and ColabFold returns all five, ranked. Their disagreement with each other is our measure of noise. |
| **seed** | A random starting number. Fixing it makes a run repeatable. We fix it and leave it alone. |

### The one statistical idea you need

Give AlphaFold2 a sequence and it returns **five models** — five slightly
different shapes for the very same input, because five different trained
networks produced them. How far apart those five are is the **noise floor**.

So if `*17` differs from normal by 0.15 Å, but the wild-type's own five models
differ from each other by 0.4 Å, then 0.15 Å is **not a finding**. It's smaller
than the method's disagreement with itself.

We compute the noise floor *first*, before looking at any variant, so we can't
fool ourselves later.

> **A note on naming.** This is sometimes loosely called the "between-seed
> spread", including in an earlier draft of the pre-registration. That name is
> wrong: with a fixed seed, the five models differ because they are five
> *different networks*, not because of seed randomness. The correct name is the
> **between-model spread**. The quantity is the same either way — the pipeline
> disagreeing with itself on identical input.

---

## Part 1 — Build the six sequences

**Goal:** six sequences in one file, each verified correct.
**Do not fold anything yet.**

### Why we do this with code instead of typing

If you typed a 497-letter sequence and changed a letter by hand, a mistake would
look completely normal and you would never find it. Code can *check itself*:
before changing position 107, it asserts that position 107 currently holds the
letter we expect. If it doesn't, the program stops with an error instead of
quietly producing a wrong sequence.

This is the single most likely way to ruin the experiment, so this is where the
care goes.

### Step 1.1 — Open a Colab notebook

1. Go to [colab.research.google.com](https://colab.research.google.com)
2. **File → New notebook**
3. Name it `Experiment_002_Session_1.ipynb`

A notebook is a list of boxes called **cells**. You type code in a cell and
press **Shift+Enter** to run it. Output appears underneath.

You do *not* need a GPU for Part 1. Leave the runtime on CPU.

### Step 1.2 — Install the one library we need

```python
!pip install -q biopython
print("done")
```

### Step 1.3 — Get the official reference sequence

We never type the sequence in. We download it from **UniProt**, the standard
protein database, where CYP2D6 has the ID **P10635**.

```python
import json, hashlib, urllib.request

ACCESSION = "P10635"
UA = {"User-Agent": "experiment-002/1.0 (python-urllib)"}

def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()

fasta_text = fetch(f"https://rest.uniprot.org/uniprotkb/{ACCESSION}.fasta").decode()
entry = json.loads(fetch(f"https://rest.uniprot.org/uniprotkb/{ACCESSION}.json").decode())

# the FASTA format is a title line, then the sequence across many lines
wt = "".join(line.strip() for line in fasta_text.strip().splitlines()[1:])

# two different downloads should agree with each other - check that they do
assert wt == entry["sequence"]["value"], "the two downloads disagree, stop"

# CYP2D6 is 497 residues. If this fails, we downloaded the wrong thing.
assert len(wt) == 497, f"got {len(wt)} residues, expected 497"

print("length:", len(wt))
print("checksum:", entry["sequence"]["crc64"])
print("first 60:", wt[:60])
```

**What `assert` means:** "this must be true; if it isn't, stop immediately." It
is a tripwire. Every assert in this experiment is there to catch a specific way
of being wrong.

**Expected output:** length 497, checksum `542B1D505DF3CDAC`.

If the checksum differs, UniProt has revised the entry since this was written.
Stop and note it — don't carry on.

### Step 1.4 — The self-checking substitution function

This is the heart of Part 1.

```python
import re

def apply_variants(seq, subs):
    """Apply substitutions like ['T107I', 'R296C'] to a sequence.

    Positions are 1-based: position 1 is the first residue.
    Python lists are 0-based, so position 107 is index 106.
    Getting this wrong by one is the classic error - hence the check below.
    """
    residues = list(seq)
    for code in subs:
        m = re.fullmatch(r"([A-Z])(\d+)([A-Z])", code)
        if not m:
            raise ValueError(f"cannot read substitution {code!r}")
        wt_aa, pos, var_aa = m.group(1), int(m.group(2)), m.group(3)

        found = residues[pos - 1]
        if found != wt_aa:
            raise AssertionError(
                f"{code}: expected {wt_aa} at position {pos} but found {found}. "
                "The numbering is wrong. Stop and check PharmVar."
            )
        residues[pos - 1] = var_aa
    return "".join(residues)

# prove the tripwire works before trusting it:
try:
    apply_variants(wt, ["A107I"])   # deliberately wrong: 107 is T, not A
    print("PROBLEM: the check did not fire")
except AssertionError as e:
    print("tripwire works:", e)
```

**Why test it with something wrong?** A safety check you've never seen fire is a
safety check you don't know works. This proves it does.

### Step 1.5 — Find the sabotage target ourselves

For the break-it control we need to destroy one specific residue: the cysteine
that grips the heme's iron atom. Break that, and the enzyme cannot function —
guaranteed, by chemistry.

We find it two independent ways and require them to agree. One method could be
wrong; two agreeing is much harder to get wrong.

```python
# Method 1: UniProt's own annotation of which residues bind heme
feat_hits = []
for feat in entry.get("features", []):
    if feat.get("type") != "Binding site":
        continue
    if "heme" not in (feat.get("ligand") or {}).get("name", "").lower():
        continue
    loc = feat["location"]
    if loc["start"]["value"] == loc["end"]["value"]:
        feat_hits.append(loc["start"]["value"])

feat_cys = [p for p in feat_hits if wt[p - 1] == "C"]

# Method 2: all enzymes in this family share a pattern, FxxGxxxCxG,
# where x is any amino acid. We search for that pattern and take its C.
motif_cys = [m.start(1) + 1 for m in re.finditer(r"F..G...(C).G", wt)]

print("UniProt heme sites:", feat_hits, "-> cysteines:", feat_cys)
print("motif cysteines:   ", motif_cys)

assert len(motif_cys) == 1, "motif is ambiguous, resolve by hand"
assert feat_cys == motif_cys, "the two methods disagree, do NOT proceed"

heme_cys = motif_cys[0]
print(f"\nheme-ligating cysteine: C{heme_cys}")
print("context:", wt[heme_cys - 9 : heme_cys + 4])
```

**Expected output:** `C443`, context `PFSAGRRACLGEP`.

Read that context against the pattern: `F`436 `S A` `G`439 `R R A` **`C`443**
`L` `G`445. The F, G, C and G land exactly where the pattern says they should.

### Step 1.6 — Build all six and save them

```python
ALLELES = [
    ("CYP2D6*1",  [],                                  "Normal"),
    ("CYP2D6*2",  ["R296C", "S486T"],                   "Normal"),
    ("CYP2D6*17", ["T107I", "R296C", "S486T"],          "Decreased"),
    ("CYP2D6*29", ["V136I", "R296C", "V338M", "S486T"], "Decreased"),
    ("CYP2D6*10", ["P34S", "S486T"],                    "Severely decreased"),
]

records = []
for name, subs, function in ALLELES:
    seq = apply_variants(wt, subs)
    n_diff = sum(1 for a, b in zip(wt, seq) if a != b)
    assert n_diff == len(subs), f"{name}: {n_diff} changes for {len(subs)} subs"
    assert len(seq) == 497
    records.append((f"{name} | subs={','.join(subs) or 'none'} | CPIC={function}", seq))
    print(f"{name:11s} {n_diff} change(s)  {', '.join(subs) or 'reference'}")

# the break-it control
break_seq = apply_variants(wt, [f"C{heme_cys}Y"])
records.append((f"CYP2D6_breakit | subs=C{heme_cys}Y | CPIC=None (by construction)", break_seq))
print(f"{'breakit':11s} 1 change(s)  C{heme_cys}Y")

# final sanity checks
seqs = [s for _, s in records]
assert len(set(seqs)) == 6, "two sequences came out identical"
assert all(len(s) == 497 for s in seqs)
assert seqs[0] == wt, "the *1 record is not the reference"

with open("cyp2d6_six_sequences.fasta", "w", newline="\n") as fh:
    for header, seq in records:
        fh.write(f">{header}\n")
        for i in range(0, len(seq), 60):
            fh.write(seq[i:i+60] + "\n")

print("\nwrote cyp2d6_six_sequences.fasta")
print({h.split(" |")[0]: hashlib.sha256(s.encode()).hexdigest()[:12] for h, s in records})
```

### Step 1.7 — Save the file somewhere permanent

**Colab deletes everything when the session ends.** Download it now:

```python
from google.colab import files
files.download("cyp2d6_six_sequences.fasta")
```

Put it in your `Experiment_002` folder and commit it.

### Step 1.8 — Check the allele definitions against PharmVar ☑ DONE

The asserts in 1.4 proved the *numbering* is right — position 107 really is T.
They cannot prove the *definitions* are right, i.e. that \*17 is still officially
defined as those three changes. Star-allele definitions get revised, and if one
had moved, you would be folding an allele that no longer exists under that name.

**This has now been done**, against PharmVar release **6.2.29**, and the result
is written up in [data/pharmvar_check.md](data/pharmvar_check.md) with the
evidence in
[data/pharmvar_core_definitions_6.2.29.tsv](data/pharmvar_core_definitions_6.2.29.tsv).

**All five definitions match.** Three things came out of it worth knowing:

1. **Suballeles turn out not to matter.** All 58 suballeles across the set (39
   for \*2, 9 each for \*10 and \*17, 1 for \*29) carry
   the same missense changes as their core allele — they differ only by intronic
   and synonymous variants. So your six sequences represent the alleles
   completely at protein level, not one arbitrary suballele each.
2. **A trap in \*29: V136I needs two nucleotide changes, not one.** The codon
   goes `GTG`→`ATC`, which requires rs61736512 (6679 `G`→`A`) **and** rs1058164
   (6681 `G`→`C`). Apply only the first and you get `ATG` = **methionine**,
   V136**M**. And rs1058164 is easy to throw away: on its own it is synonymous,
   and it appears in 230 CYP2D6 haplotypes, so it looks like a common
   polymorphism with no consequence. **V136I is what you folded, and it's
   correct** — but build these from nucleotide rows you have judged one at a
   time and you'd get a different amino acid with no error.

   The website spot-check caught a real inconsistency here: **pharmvar.org
   displays V136M on the \*29 page**, contradicting its own release archive.
   Resolved in favour of V136I on three independent lines — Ensembl's codon
   arithmetic, PharmVar's own `VI` annotations, and the contrast with \*107,
   which is the one allele in the gene carrying rs61736512 *without* rs1058164
   and is annotated V136M. Full working in
   [data/pharmvar_check.md](data/pharmvar_check.md).
3. **Nothing is deprecated.** All five alleles are current in 6.2.29.

The website spot-check is **done** — you checked \*17 and \*29 on pharmvar.org,
and it was that check which surfaced the V136M discrepancy above. **Three boxes
remain open** in that file, none of which blocks folding: confirming C443
against the 2F9Q structure, citing the 2025 substrate-dependence study, and
reporting the website display discrepancy to PharmVar. All three are write-up
tasks.

**Part 1 is done. Go to Part 2.**

---

## Part 2 — Write down your predictions, then stop

**Goal:** your predictions recorded and committed *before* any data exists.
**Time:** ten minutes.

Read [Pre-Experiment_Expectation_2.md](Pre-Experiment_Expectation_2.md). Change
anything you disagree with. Then commit it, with a message like
`Pre-register predictions for Experiment 002 (no folds run)`.

**☑ Done.** Committed as `Pre-Experiment_Expectation_2.md` with zero folds run.
The file's revision note records the four changes made to it — three before the
first commit, one terminology correction after — all with no fold in existence.

### Why this is not bureaucracy

Once you have seen an RMSD of 0.3 Å, it becomes genuinely easy to believe that
is what you expected all along. Not dishonesty — just how memory works. A
committed prediction with a timestamp removes the option.

It is also what lets the write-up say "predicted in advance, here's the commit"
instead of "we found what we expected". Those are very different claims.

**Nothing gets folded until this commit exists.**

---

## Part 3 — Fold the six sequences

**Goal:** six result zips, all produced with identical settings.
**Time:** 15–30 min per sequence, one per session. Budget several hours.

### Step 3.1 — Open ColabFold

[ColabFold AlphaFold2 notebook](https://colab.research.google.com/github/sokrypton/ColabFold/blob/main/AlphaFold2.ipynb)

**Runtime → Change runtime type → GPU.** Without a GPU this will not work.

### Step 3.2 — Write your settings down before the first run

This is the rule that protects the whole experiment: **every sequence gets
identical settings.** If settings drift between runs, any difference you see
might be the settings rather than the mutation, and you cannot tell which.

Record all of these in [data/run_log.md](data/run_log.md) before run one, and
never change them. Where the form says `auto`, write down the value ColabFold
actually resolved it to — it prints them — because "auto" is not a record.

| Setting | Value | Why |
|---|---|---|
| ColabFold version | copy the exact version string it prints | the method must be the same each time |
| `template_mode` / `use_templates` | **none / `False`** | **critical — see below** |
| `msa_mode` | `mmseqs2_uniref_env` | how it finds similar sequences |
| `pair_mode` | `unpaired_paired` | leave at default |
| `model_type` | **`alphafold2_ptm`** — set it explicitly, don't leave `auto` | this is what Experiment 001 used; keeping it matches the two experiments |
| `num_recycles` | fix a number, e.g. `3` | how many refinement passes |
| `recycle_early_stop_tolerance` | set explicitly if the form offers it | otherwise runs can stop at different points |
| `max_msa` | **`512:1024`** — set explicitly, not `auto` | caps how much of the MSA the model uses; see below |
| `num_seeds` | `1` | see the note below |
| `use_dropout` | `False` | dropout would add randomness we don't want |
| `num_relax` | `0` | relaxation adds variance and we don't need it |
| random seed | fix it, e.g. `0` | makes runs repeatable |
| GPU type | from `!nvidia-smi` | may vary between sessions; worth recording |

**Three things to get right:**

1. **Turn templates OFF.** Templates let AlphaFold copy from known CYP2D6
   structures — and every one of them is wild-type. It would be copying the
   normal shape onto your variants, producing your predicted null result for
   entirely the wrong reason. This single setting decides whether the experiment
   means anything. The verification cell in 3.3 checks it from the run's own
   config, so you aren't trusting your memory of what you clicked.
2. **You need 5 ranked models per sequence.** They *are* the noise floor, and
   without them no RMSD is interpretable. With `num_seeds = 1` you get five,
   because ColabFold runs AlphaFold2's five model parameter sets by default —
   five networks, one seed. Don't raise `num_seeds` to get more: it multiplies
   the runtime, and five is what Experiment 001 used. Check the zip contains
   `rank_001` through `rank_005`.

   **Rank is not model number.** In Experiment 001, `rank_001` was internally
   `model_4`. Rank is the ordering by confidence; the model number says which of
   the five networks produced it. Don't assume `rank_001` is the same network
   across your six runs — it may not be, and that is fine, because the noise
   floor is computed across all five regardless.
3. **Set `max_msa` to `512:1024`, not `auto`.** It takes the form
   `max_seq:max_extra_seq` — how many MSA sequences the model actually reads, as
   opposed to how many the search found. `512:1024` is what `auto` resolves to
   for `alphafold2_ptm`, so setting it explicitly changes nothing about the run
   and everything about the record.

   This matters for **prediction 4**, because it means there are *two* different
   "MSA depths" and they are not the same number:

   - **depth found** — how many homologues the MMseqs2 search returned. This
     varies with the query, so it is the number prediction 4 is actually about,
     and the one to record per run.
   - **depth used** — capped at 512 cluster centres plus 1024 extra. CYP2D6 is a
     cytochrome P450, a very large and well-sampled family, so the search will
     almost certainly return far more than that and the cap will bite in every
     run.

   So "depth used" will be identical across all six **by construction**, and
   proves nothing. Record **depth found**, and compare MSA *composition*, not
   just the count. That is what actually tests whether one changed residue is
   being drowned out by its homologues.

> **A possible Experiment 003, deliberately not done here.** Lowering `max_msa`
> (to `16:32`, say) is a known way to make AlphaFold2 produce more diverse
> structures, because it leans less on the homologue consensus. It is a
> reasonable hypothesis — untested, as far as I know — that a shallower MSA
> would make the model *more* sensitive to a single substitution, which is
> precisely what this experiment expects it to be blind to. That is a separate
> experiment needing its own pre-registration. **Do not try it mid-run.**
> Changing `max_msa` between the six sequences would make every comparison
> between them meaningless.

### Step 3.3 — Fold one sequence, then save it immediately

## ▸ The run card — this is the whole of Part 3

Everything below is detail. **The loop itself is six steps, repeated six times:**

```
  1. loader cell:  WHICH = "CYP2D6*17"      <- change
  2. paste the printed sequence into         query_sequence
  3. jobname =     cyp2d6_star17             <- change (MUST be unique)
  4. check         template_mode = none      <- every single time
  5. Runtime -> Run all                      (15-30 min)
  6. zip saved to Drive + verification passes
```

**Only two things change between runs: `WHICH` and `jobname`.** Nothing else is
touched. That is what "identical settings across all six" means in practice.

| # | `WHICH` | `jobname` | Done |
|---|---|---|---|
| 1 | `CYP2D6*1` | `cyp2d6_star1` | ☐ |
| 2 | `CYP2D6*2` | `cyp2d6_star2` | ☐ |
| 3 | `CYP2D6*17` | `cyp2d6_star17` | ☐ |
| 4 | `CYP2D6*29` | `cyp2d6_star29` | ☐ |
| 5 | `CYP2D6*10` | `cyp2d6_star10` | ☐ |
| 6 | `CYP2D6_breakit` | `cyp2d6_breakit` | ☐ |

Six runs, six zips, one per row. **`CYP2D6*1` must be first** — it is the
baseline everything is measured against and it is where you find out whether the
settings are right. After that the order is bookkeeping, not science, though
`*2` and `*17` are the two that make the experiment mean anything, so do those
next if time or compute is tight.

**`jobname` must be different every run.** ColabFold names the output folder and
the zip after it, so reusing a jobname risks overwriting the previous result or
copying the wrong file to Drive. This is the easiest way to quietly lose a run.

---

**Don't copy sequences out of the FASTA by hand.** A 497-letter paste that
silently loses its last line looks completely normal and would invalidate the
run. Put `cyp2d6_six_sequences.fasta` in your Drive at
`MyDrive/Experiment_002/`, then add this cell **above** the ColabFold form and
run it to get a clean one-line sequence:

```python
from google.colab import drive
import hashlib, os
drive.mount('/content/drive')

FASTA = "/content/drive/MyDrive/Experiment_002/cyp2d6_six_sequences.fasta"

def load_fasta(path):
    seqs, name = {}, None
    for line in open(path):
        line = line.strip()
        if line.startswith(">"):
            name = line[1:].split(" |")[0]
            seqs[name] = ""
        elif line and name:
            seqs[name] += line
    return seqs

seqs = load_fasta(FASTA)
assert len(seqs) == 6, f"expected 6 sequences in the FASTA, found {len(seqs)}"

# ---- change this one line per run ----
WHICH = "CYP2D6*1"
# --------------------------------------

assert WHICH in seqs, f"{WHICH!r} not found. Available: {list(seqs)}"
s = seqs[WHICH]
assert len(s) == 497, f"{WHICH} is {len(s)} residues, expected 497"
assert set(s) <= set("ACDEFGHIKLMNPQRSTVWY"), "unexpected characters"
print(f"{WHICH}   length {len(s)}   sha256 {hashlib.sha256(s.encode()).hexdigest()[:12]}")
print("\n--- copy the single line below into query_sequence ---\n")
print(s)
```

Expected sha256 prefixes — check these match, they are your proof you folded
what you think you folded:

| Sequence | sha256 (first 12) |
|---|---|
| CYP2D6\*1 | `14269a668e47` |
| CYP2D6\*2 | `3ed6c828c947` |
| CYP2D6\*17 | `f6a0ec572c64` |
| CYP2D6\*29 | `81ce7a4ec1ff` |
| CYP2D6\*10 | `c6c2e81991ca` |
| CYP2D6_breakit | `3ad3cf01c7aa` |

### Set up the notebook once, before the first run

**Do not hit Run all yet.** The settings are spread across several form cells,
and Run all executes each one with whatever is currently in its boxes. Set them
all first. These are dropdowns and tick-boxes — you change the widget, not the
code.

The cells are titled roughly as below; exact titles and ordering vary between
ColabFold versions, so go by the **field name**, not the cell number:

| Form cell | Set |
|---|---|
| **Input protein sequence(s)** | `query_sequence` (pasted), `jobname`, `num_relax` = **0**, `template_mode` = **none** |
| **MSA options** | `msa_mode` = `mmseqs2_uniref_env`, `pair_mode` = `unpaired_paired` |
| **Advanced settings** | `model_type` = `alphafold2_ptm`, `num_recycles` = `3`, `max_msa` = `512:1024`, `num_seeds` = `1`, `use_dropout` = **unticked**, and `random_seed` = `0` if your version has it |

`num_relax` and `template_mode` are easy to miss — they sit in the **first**
cell alongside the sequence, not in Advanced settings.

**Then append two cells at the very bottom of the notebook**, after the existing
"Package and download results" cell: the Drive-copy cell and the verification
cell, both below. Putting them there means a single Run all folds, saves to
Drive, and verifies — so a disconnection after the fold can't cost you the
result. That is the whole reason to put them in the notebook rather than running
them by hand afterwards.

### Then, for each sequence

1. Set `WHICH` in the loader cell and run **just that cell** (Shift+Enter)
2. Triple-click the printed sequence line to select it, and copy it into
   `query_sequence`
3. Set `jobname` to something unambiguous: `cyp2d6_star17`
4. Confirm `template_mode` is still **none** — check it every single time
5. **Runtime → Run all**
6. Wait 15–30 minutes. If a Drive authorisation pop-up appears during the run,
   approve it — the loader cell re-mounts Drive, which is harmless, but it will
   block until you do.
7. The appended cells then save the zip to Drive and verify it. If you did *not*
   append them, run them by hand now, **starting with the Drive copy** — free
   Colab will disconnect you, and an unsaved result is gone.

```python
from google.colab import drive
drive.mount('/content/drive')

!mkdir -p "/content/drive/MyDrive/Experiment_002/results"
!cp *.result.zip "/content/drive/MyDrive/Experiment_002/results/"
!ls -la "/content/drive/MyDrive/Experiment_002/results/"
```

**The verification cell.** Three things are checked, and all three are fatal if
wrong — none of them produces an error on its own:

```python
import glob, zipfile, json, hashlib, os

z = sorted(glob.glob("*.result.zip"))[-1]
print("checking", z)
zf = zipfile.ZipFile(z)
names = zf.namelist()

# (a) five ranked models - the noise floor.
#     Filter on "unrelaxed" so relaxed copies can't inflate the count.
ranks = sorted(n for n in names
               if "rank_00" in n and "unrelaxed" in n and n.endswith(".pdb"))
print(f"\nranked unrelaxed PDB models: {len(ranks)}")
for n in ranks:
    print("   ", os.path.basename(n))
assert len(ranks) == 5, f"NOT 5 MODELS (found {len(ranks)}) - no noise floor, redo this run"

# (b) templates really were off - read it from the run's own config,
#     and fail loudly if the config or the key is missing rather than
#     silently passing.
cfg = [n for n in names if n.endswith("config.json")]
assert cfg, "no config.json in the zip - cannot verify settings"
c = json.loads(zf.read(cfg[0]))
print("\nconfig as recorded by the run:")
for k in sorted(c):
    print(f"   {k} = {c[k]}")
assert "use_templates" in c, f"config has no use_templates key; keys are {sorted(c)}"
assert c["use_templates"] is False, f"TEMPLATES WERE ON ({c['use_templates']}) - redo this run"

# (c) the folded sequence is the one you intended
a3m = [n for n in names if n.endswith(".a3m")]
assert a3m, "no .a3m in the zip - cannot verify the query sequence"
lines = zf.read(a3m[0]).decode().splitlines()
query, seen_header = None, False
for l in lines:
    l = l.strip()
    if not l or l.startswith("#"):          # a3m can start with a "#len cardinality" line
        continue
    if l.startswith(">"):
        if seen_header:                      # second header = query already read
            break
        seen_header = True
        continue
    if seen_header:
        query = l
        break
assert query, "could not read the query sequence from the a3m"
query = query.replace("-", "")               # defensive: query row carries no gaps
print(f"\nquery folded: {len(query)} residues, "
      f"sha256 {hashlib.sha256(query.encode()).hexdigest()[:12]}")
assert len(query) == 497, f"folded {len(query)} residues, expected 497 - redo this run"

depth = sum(1 for l in lines if l.startswith(">"))
print(f"MSA depth: {depth} sequences (counted from the a3m, query included)")
print("   ^ record this for prediction 4, and count it the same way every run")
```

Compare that sha256 against the table above. If it doesn't match, you pasted the
wrong sequence or lost characters — **redo the run**. This check is why the
sha256 column exists: it proves after the fact what AlphaFold actually folded,
rather than what you meant to give it.

A note on MSA depth: counting `>` lines in the `.a3m` is not necessarily the
same number ColabFold prints in its own output, since the two can count the
query and filtered sequences differently. That's fine — prediction 4 is about
whether depth is *the same across the six runs*, so any consistent counting
method works. Just use the same one every time, and record which.

**Then record it.** The ColabFold version string, the MSA depth found, and the
settings go in [data/run_log.md](data/run_log.md). MSA depth is prediction 4's
measurement and is not recoverable later without redoing the MSA.

**Fresh session per sequence, or stay in one?** Both are defensible, and this
is a genuine trade-off rather than a rule:

- **Staying in the same session** is usually better. The form settings persist,
  so you change only `WHICH` and `jobname` and cannot accidentally re-enter a
  setting wrongly. It also skips the dependency install each time. **Re-entering
  nine settings six times by hand is a bigger threat to "identical settings"
  than leftover state is.**
- **A fresh session** avoids any leftover state and is what to use if a run
  errors oddly, or if you are returning after a break. The cost is that you must
  re-set every form field — so check them against
  [data/run_log.md](data/run_log.md) before folding, not after.

Either way, each zip goes to Drive before you start the next run.

**Fill in the settings table in [data/run_log.md](data/run_log.md) before run 1**,
resolving every `auto` to the value ColabFold actually used. "Identical settings
across all six runs" is a claim you want to be able to demonstrate, not assert.

### Step 3.4 — Expect to be disconnected

You will be. It's a free tier. Fold again, and note in your notebook that you
did. This is normal and not a problem — *losing an unsaved result* is the
problem, which is why step 6 comes before everything else.

---

## Part 4 — Analyse, in this exact order

**Goal:** the numbers. The order matters, because each step validates the one
before it.

### Why the order is not negotiable

**The noise floor comes first.** If you compute variant-vs-wild-type RMSD first
and see 0.3 Å, you'll start interpreting it. Then you compute the noise floor,
find it's 0.4 Å, and have to throw your interpretation away — except you've
already formed it.

Compute the threshold before the measurement, every time.

### Step 4.1 — Load the structures

```python
!pip install -q biopython

from Bio.PDB import PDBParser, Superimposer
import numpy as np, itertools, glob

parser = PDBParser(QUIET=True)

def ca_atoms(pdb_path, first=31, last=497):
    """Return Cα atoms for residues first..last.

    We skip residues 1-30: that's the membrane anchor, which flops around
    freely and is predicted in an essentially arbitrary position. Including it
    would swamp the real signal with meaningless movement.
    """
    structure = parser.get_structure("m", pdb_path)
    out = {}
    for res in structure[0].get_residues():
        rid = res.id[1]
        if first <= rid <= last and "CA" in res:
            out[rid] = res["CA"]
    return out

def rmsd(path_a, path_b):
    """One number: how different are these two shapes, in ångströms."""
    a, b = ca_atoms(path_a), ca_atoms(path_b)
    shared = sorted(set(a) & set(b))          # only residues present in both
    fixed  = [a[i] for i in shared]
    moving = [b[i] for i in shared]
    sup = Superimposer()
    sup.set_atoms(fixed, moving)              # rotate/slide into best overlap
    return sup.rms, len(shared)
```

**What superposition means:** two identical shapes sitting in different places
would look different if you just compared coordinates. So we first rotate and
slide one onto the other as well as possible, *then* measure what's left over.
That leftover is the RMSD — real shape difference, not position.

### Step 4.2 — The noise floor (do this first)

```python
wt_models = sorted(glob.glob("star1/*_unrelaxed_rank_00*.pdb"))
assert len(wt_models) == 5, f"expected 5 models, found {len(wt_models)}"

pairs = [rmsd(a, b)[0] for a, b in itertools.combinations(wt_models, 2)]
noise_floor = max(pairs)

print("pairwise RMSDs among the 5 wild-type models (between-model spread):")
print("  ", np.round(pairs, 3))
print(f"\nmean {np.mean(pairs):.3f} Å, max {noise_floor:.3f} Å")
print(f"\n>>> DETECTION THRESHOLD: {noise_floor:.3f} Å")
print(">>> Any variant difference below this is NO DETECTABLE EFFECT.")
```

Write that number down. It is the yardstick for everything that follows.

**The threshold uses `max`, not `mean`** — the most conservative choice, and it
is fixed here deliberately. If you used the mean you could call a difference
"detectable" that sits inside the range the method already produces on identical
input. Decide this once, here, and don't revisit it after seeing the variants.

### Step 4.3 — The actual measurement

```python
variants = {
    "CYP2D6*2":  "star2/..._rank_001_....pdb",
    "CYP2D6*17": "star17/..._rank_001_....pdb",
    "CYP2D6*29": "star29/..._rank_001_....pdb",
    "CYP2D6*10": "star10/..._rank_001_....pdb",
    "breakit":   "breakit/..._rank_001_....pdb",
}
wt_rank1 = wt_models[0]

print(f"threshold = {noise_floor:.3f} Å\n")
for name, path in variants.items():
    r, n = rmsd(wt_rank1, path)
    verdict = "above noise - investigate" if r > noise_floor else "no detectable effect"
    print(f"{name:11s} {r:5.3f} Å  ({n} residues)  {verdict}")
```

**Then apply the specificity rule.** If \*17 is above the threshold, check \*2. If
\*2 is above it too, you have not detected function — you've detected "not the
reference sequence". That distinction is the experiment.

### Step 4.4 — Did confidence notice?

pLDDT is stored in the PDB file's B-factor column, one value per atom.

**Same rule as before: the noise floor comes first.** Run this cell before you
look at a single Δ, for exactly the reason given in 4.2.

```python
def plddt(pdb_path):
    s = parser.get_structure("m", pdb_path)
    return {r.id[1]: r["CA"].get_bfactor()
            for r in s[0].get_residues() if "CA" in r}

SITES = {"CYP2D6*2": [296, 486], "CYP2D6*17": [107, 296, 486],
         "CYP2D6*29": [136, 296, 338, 486], "CYP2D6*10": [34, 486],
         "breakit": [443]}

# pLDDT noise floor: spread across the 5 wild-type models, per substituted site
all_sites = sorted({p for s in SITES.values() for p in s})
wt_all = [plddt(m) for m in wt_models]

plddt_floor = {}
print("site   between-model spread (max-min across the 5 WT models)")
for pos in all_sites:
    vals = [p[pos] for p in wt_all if pos in p]
    assert vals, f"residue {pos} missing from the wild-type models"
    plddt_floor[pos] = max(vals) - min(vals)
    print(f"  {pos:4d}   {plddt_floor[pos]:5.2f}   (values {np.round(vals, 1)})")
```

A 4-point ΔpLDDT means nothing if the five wild-type models already disagree by
6 points at that residue. Now, and only now, the comparison:

```python
wt_p = plddt(wt_rank1)
wt_mean = np.mean(list(wt_p.values()))
signed = []

for name, path in variants.items():
    v_p = plddt(path)
    v_mean = np.mean(list(v_p.values()))
    print(f"\n{name}  (mean pLDDT {v_mean:.1f} vs wild-type {wt_mean:.1f}, "
          f"Δ {wt_mean - v_mean:+.1f})")
    for pos in SITES[name]:
        assert pos in wt_p and pos in v_p, f"residue {pos} missing from a model"
        d = wt_p[pos] - v_p[pos]
        signed.append(d)
        flag = "" if abs(d) < 5 else "   <-- EXCEEDS 5 POINTS (prediction 2 fails)"
        noise = plddt_floor[pos]
        vs_noise = "within noise" if abs(d) <= noise else f"above noise ({noise:.2f})"
        print(f"   position {pos}: {wt_p[pos]:.1f} -> {v_p[pos]:.1f}  "
              f"(Δ {d:+.1f}, {vs_noise}){flag}")

# prediction 2's third criterion: no systematic direction of change
mean_signed = np.mean(signed)
print(f"\nmean signed ΔpLDDT across all substituted positions: {mean_signed:+.2f}")
print("prediction 2 requires this within ±2 points:",
      "HOLDS" if abs(mean_signed) <= 2 else "FAILS")
```

That last block is prediction 2's third criterion, which is easy to forget: it
is not enough that each individual shift is small, there must also be **no
systematic direction** to them. A consistent 3-point drop at every mutated site
would pass the per-residue test and still mean AlphaFold is registering
something.

**Watch the break-it control's mean pLDDT.** If C443Y comes back at 90-something
— as confident as the working protein — that is your headline. A protein that
cannot possibly function, predicted with total confidence. Prediction 3 sets the
bar numerically: mean within 3 points of wild-type, and pLDDT at residue 443
above 80.

### Step 4.5 — Remaining steps

- **Local RMSD within 8 Å** of each mutated position. A real local change can
  hide inside a flat global number, and the size of that effect is worth knowing
  concretely: in a synthetic test on a 497-residue chain, moving 8 consecutive
  residues by a full 1.5 Å produced a **global** Cα RMSD of only **0.19 Å** —
  under a plausible noise floor, and well under prediction 1a's 0.5 Å. A real
  structural change at a mutated site could therefore pass every global test in
  this experiment unnoticed. This step is not optional, and prediction 1 should
  not be reported without it.
- **Compare against the crystal structure 2F9Q** to confirm the pipeline is
  producing a sane CYP2D6 at all. This needs genuine pairwise alignment
  (`Bio.Align.PairwiseAligner`) — 2F9Q covers residues 23–497 and has cloning
  artifacts at 24–29, so residue numbers **do not line up**. Map by alignment,
  never by number. Your ubiquitin code asserted the sequences were identical;
  that assertion will now fail, and it should.
- **Compare the MSAs** across the six runs — depth and composition. This tests
  the proposed *mechanism*: near-identical MSAs explain why the folds are
  near-identical.

Before moving on: **restart the runtime and run the whole notebook top to
bottom.** If it doesn't work from clean, it isn't reproducible, and fixing that
later is much harder.

---

## Part 5 — Ask a tool built for the job

**Goal:** check whether a method designed for variant effects separates what
folding did not. Costs a download, not compute.

Look up **AlphaMissense** scores for the same substitutions — P34S, T107I,
V136I, R296C, V338M, S486T, and C443Y if available. These are precomputed.

Two possible outcomes, both worth having:

- **It separates them** → folding is the wrong tool, variant-effect predictors
  are the right one, and you have evidence rather than an opinion.
- **It doesn't either** → *the stronger finding*. Nobody can currently predict
  these effects computationally, which means the gap is in the underlying data,
  not the tooling. That is a much better argument for funding African functional
  studies than a complaint about tools.

---

## The six things that will bite you

From hardest to spot to easiest:

1. **Templates left on.** AlphaFold copies the wild-type structure onto your
   variants and the null result is an artifact. Check this before every run.
2. **Only one model per sequence.** No noise floor, so no interpretable result.
   You need `rank_001`–`rank_005`.
3. **Settings drifting between runs.** Any difference becomes unattributable.
   Identical settings, all six, no exceptions.
4. **The membrane anchor.** Residues ~1–30 are predicted in an arbitrary
   position and will swamp your global RMSD. Always exclude them, and say so.

   **And a consequence specific to this allele set:** `*10`'s substitution is
   **P34S** — residue 34, just four residues past the anchor you are excluding.
   It sits in the least reliable part of the model, where pLDDT is lowest and
   model-to-model variation highest. So `*10`, the allele with the largest
   functional drop, is also the one whose mutated site you can measure least
   well. Report its ΔpLDDT and local RMSD with that caveat attached, and check
   the pLDDT noise floor at residue 34 specifically before drawing any
   conclusion from it. `S486T` is also near the C-terminus, though far less
   exposed to this problem.
5. **Residue numbers that don't line up with the crystal structure.** 2F9Q
   starts at residue 23 with artifacts at 24–29. Align, don't assume.
6. **No heme in the prediction.** ColabFold predicts the apo-protein, so the
   active site is empty. Every active-site claim carries that caveat — including
   claims about your own break-it control.

None of these throw an error. They all quietly produce a wrong answer, which is
why they're listed.

---

## Where you are

- ☑ **Part 1** — sequences built, every assertion passed (`C443` confirmed twice)
- ☑ PharmVar check — all five definitions match release 6.2.29; website
  spot-check done, and the `*29` V136M discrepancy run down and resolved
- ☑ **Part 2** — predictions committed as `Pre-Experiment_Expectation_2.md`,
  with zero folds run
- ☑ **Part 3** — all six sequences folded (ColabFold 1.6.3, identical settings,
  5 models each, templates off). Results verified in `data/run_log.md`.
- ☑ **Part 4** — analysis complete. Noise floor 1.117 Å (model_2 outlier loop
  at ~residue 150); *2/*17/*29 just above floor but *2 is also above → no
  function-specific signal; *10/break-it well within noise; C443Y pLDDT 95.2
  at the destroyed site — indistinguishable from WT. Results in `part4_outputs/`.
- ☑ **Part 5** — AlphaMissense cross-check complete. P34S and C443Y flagged
  likely_pathogenic; T107I, V136I, R296C, V338M, S486T all likely_benign.
  Neither tool resolves the clinically important African alleles (\*17, \*29).
  **Write the report.**

### If the result is boring

If all six folds come back the same, that is the expected answer and it is still
worth having. The limitation is documented in the literature; its consequences
for African pharmacogenomics are not. You will have **measured** it rather than
cited it — and on alleles nobody has tested this way.

A negative result with controls is a finding. Write it as one, not as an apology.
