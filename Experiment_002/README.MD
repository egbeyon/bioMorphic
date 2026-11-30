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
sub-Saharan African populations. Each differs from the normal version by just
one or two swapped amino acids — single letters changed in a chain of 497.

**AlphaFold2** is a program that predicts a protein's 3D shape from its
sequence of letters. Our question: if we change those one or two letters, does
AlphaFold2 predict a different shape?

We expect **no**. We expect it to return essentially the same shape every time,
because it leans heavily on sequences of similar proteins from other species,
and one changed letter gets drowned out.

**If we're right, that's the result.** It would show that shape prediction can't
be used to assess these alleles — which matters, because people might otherwise
assume it can.

### The trick that makes this a real experiment

We fold six sequences, not two. The important one is **\*2**.

- \*17 differs from normal at 3 positions. Two of those 3 are also in \*2.
- But \*2 **works normally**. \*17 does not.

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
| **seed** | A random starting number. Same sequence + different seed = slightly different answer. This is noise, and we must measure it. |

### The one statistical idea you need

Run the same sequence twice and you get slightly different shapes — maybe 0.2 Å
apart — from randomness alone. That's the **noise floor**.

So if \*17 differs from normal by 0.15 Å, that is **not a finding**. It's smaller
than the noise. We compute the noise floor *first*, before looking at any
variant, so we can't fool ourselves later.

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

**Two small boxes remain open** in that file: confirming C443 against the 2F9Q
structure, and citing the 2025 substrate-dependence study. Neither blocks
folding. There's also a box asking you to eyeball two or three alleles on the
PharmVar site yourself — worth doing before you publish a claim resting on it,
but not before you fold.

**Part 1 is done. Go to Part 2.**

---

## Part 2 — Write down your predictions, then stop

**Goal:** your predictions recorded and committed *before* any data exists.
**Time:** ten minutes.

Read [PREREGISTRATION.md](PREREGISTRATION.md). Change anything you disagree
with. Then commit it, with a message like
`Pre-register predictions for Experiment 002 (no folds run)`.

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

Record all of these in your notebook before run one, and never change them:

| Setting | Value | Why |
|---|---|---|
| ColabFold version | copy the exact version string it prints | the method must be the same each time |
| `msa_mode` | `mmseqs2_uniref_env` | how it finds similar sequences |
| `pair_mode` | `unpaired_paired` | leave at default |
| `model_type` | note exactly what it used | different models, different answers |
| `num_recycles` | fix a number, e.g. `3` | how many refinement passes |
| `use_templates` | **`False`** | see the warning below |
| `num_seeds` / models | enough to get **5 ranked models** | **required** — this is the noise floor |
| random seed | fix it, e.g. `0` | makes runs repeatable |

**Two things to get right:**

1. **Turn templates OFF.** Templates let AlphaFold copy from known CYP2D6
   structures — which are all wild-type. It would be copying the normal shape
   onto your variants, guaranteeing a null result for the wrong reason. That
   would destroy the experiment's meaning.
2. **You need 5 models per sequence.** Not 1. Those five are how you measure the
   noise floor, and without it no result is interpretable. Check the output zip
   contains `rank_001` through `rank_005`.

### Step 3.3 — Fold one sequence, then save it immediately

For each sequence, in this order — reference first:

1. `CYP2D6*1` ← do this one first
2. `CYP2D6*2`
3. `CYP2D6*17`
4. `CYP2D6*29`
5. `CYP2D6*10`
6. `CYP2D6_breakit`

For each one:

1. Open your FASTA, copy the sequence letters only — **no title line, no line
   breaks, no spaces**
2. Paste into the `query_sequence` box
3. Set `jobname` to something unambiguous: `cyp2d6_star17`
4. **Runtime → Run all**
5. Wait 15–30 minutes
6. **The moment the zip appears, copy it to Google Drive.** Before anything
   else. Free Colab will disconnect you, and an unsaved result is gone.

```python
from google.colab import drive
drive.mount('/content/drive')

!mkdir -p "/content/drive/MyDrive/Experiment_002/results"
!cp *.result.zip "/content/drive/MyDrive/Experiment_002/results/"
!ls -la "/content/drive/MyDrive/Experiment_002/results/"
```

7. Also record: the ColabFold version string, and **the MSA depth** it reports
   (how many similar sequences it found). You need that number for prediction 4.

**Use a fresh session per sequence.** It avoids leftover state, and a
disconnection then costs you one sequence rather than six.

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

print("pairwise RMSDs among the 5 wild-type models:")
print("  ", np.round(pairs, 3))
print(f"\nmean {np.mean(pairs):.3f} Å, max {noise_floor:.3f} Å")
print(f"\n>>> DETECTION THRESHOLD: {noise_floor:.3f} Å")
print(">>> Any variant difference below this is NO DETECTABLE EFFECT.")
```

Write that number down. It is the yardstick for everything that follows.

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

```python
def plddt(pdb_path):
    s = parser.get_structure("m", pdb_path)
    return {r.id[1]: r["CA"].get_bfactor()
            for r in s[0].get_residues() if "CA" in r}

wt_p = plddt(wt_rank1)

SITES = {"CYP2D6*2": [296, 486], "CYP2D6*17": [107, 296, 486],
         "CYP2D6*29": [136, 296, 338, 486], "CYP2D6*10": [34, 486],
         "breakit": [443]}

for name, path in variants.items():
    v_p = plddt(path)
    print(f"\n{name}  (mean pLDDT {np.mean(list(v_p.values())):.1f} "
          f"vs wild-type {np.mean(list(wt_p.values())):.1f})")
    for pos in SITES[name]:
        if pos in wt_p and pos in v_p:
            d = wt_p[pos] - v_p[pos]
            print(f"   position {pos}: {wt_p[pos]:.1f} -> {v_p[pos]:.1f}  (Δ {d:+.1f})")
```

**You also need the pLDDT noise floor**, per prediction 2 — the same logic as for
RMSD. Add this before interpreting any Δ above:

```python
# per-residue pLDDT spread across the 5 wild-type models, at the substituted sites
all_sites = sorted({p for s in SITES.values() for p in s})
wt_all = [plddt(m) for m in wt_models]
print("site   seed spread (max-min across the 5 WT models)")
for pos in all_sites:
    vals = [p[pos] for p in wt_all if pos in p]
    print(f"  {pos:4d}   {max(vals) - min(vals):5.2f}   (values {np.round(vals, 1)})")
```

A 4-point ΔpLDDT means nothing if seed variation at that residue is 6 points.

**Watch the break-it control's mean pLDDT.** If C443Y comes back at 90-something
— as confident as the working protein — that is your headline. A protein that
cannot possibly function, predicted with total confidence. Prediction 3 sets the
bar numerically: mean within 3 points of wild-type, and pLDDT at residue 443
above 80.

### Step 4.5 — Remaining steps

- **Local RMSD within 8 Å** of each mutated position. A real local change could
  hide inside a flat global number, so look locally too.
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
- ☑ PharmVar check — all five definitions match release 6.2.29
- ☑ **Part 2** — commit the predictions. **No folding before this. You are here.**
- ☐ **Part 3** — fold all six, identical settings, save each zip to Drive at once
- ☐ **Part 4** — analyse: noise floor first, always
- ☐ **Part 5** — AlphaMissense cross-check

### If the result is boring

If all six folds come back the same, that is the expected answer and it is still
worth having. The limitation is documented in the literature; its consequences
for African pharmacogenomics are not. You will have **measured** it rather than
cited it — and on alleles nobody has tested this way.

A negative result with controls is a finding. Write it as one, not as an apology.

