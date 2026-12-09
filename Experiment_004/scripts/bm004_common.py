"""
Experiment 004 — shared primitives: config, CPIC HTTP access, and the
variant-class parser.

STDLIB ONLY, deliberately. Stage 0 must be able to build and size the cohort on
a bare Python install, because the pre-registration depends on Stage 0's
numbers and nothing should stand between the author and those numbers.

----------------------------------------------------------------------------
THE PARSER IS THE WHOLE BALL GAME. READ THIS BEFORE CHANGING IT.
----------------------------------------------------------------------------
Experiment 003's single worst defect was a variant-class parser that matched
`[A-Z]\\d+[A-Z]` against substitution strings. 'X' is a capital letter, so
premature stops (L22X, S183X, Q424X) were silently pooled with missense and the
cohort size was wrong (n=49). Experiment 004 inherits that lesson and faces a
strictly harder version of the same problem, because CPIC's
`sequence_location.proteinlocation` field is NOT one change per row.

Four hazards, all observed in the live API on 2026-12-09:

  1. MULTI-ALLELIC ROWS. One genomic position with two alternate bases is
     shipped as ONE row carrying BOTH protein changes, semicolon-joined:
         name                '1022C>A; 1022C>T'
         chromosomelocation  'g.42129770G>T; g.42129770G>A'
         proteinlocation     'p.T107N; p.T107I'
     Taking either item blindly assigns the wrong amino acid to the allele.

  2. MIXED CLASSES WITHIN ONE ROW. At CYP2D6 residue 169:
         chromosomelocation  'g.42129033C>A; g.42129033C>T'
         proteinlocation     'p.G169X; p.G169R'
     `*8` carries the C>A (a STOP) and `*14` carries the C>T (a MISSENSE).
     A parser that ignores which base the allele actually carries pools a
     nonsense allele with a missense allele at the same residue. This is
     exactly the Exp 003 bug, re-armed.

  3. THREE-LETTER NOTATION. G6PD ships 'p.Arg439Pro' in an otherwise
     one-letter field. A one-letter-only regex drops it without complaint.

  4. CLASS COMBINATIONS IN FREE TEXT. CYP2B6 ships
     'p.Q172H, splice defect' -- a missense AND a splice defect in one string.
     Such an allele is NOT missense-only and must not enter the strict set.

RESOLUTION RULE (verified against known pharmacogenetics, see below).
Split `chromosomelocation` and `proteinlocation` on ';' only -- never on ','
because ',' occurs INSIDE a single item ('p.Q172H, splice defect'). If both
fields yield the same item count k, the i-th alternate base corresponds to the
i-th protein change. Match the allele's `variantallele` to an alternate base to
select its protein change. An allele whose `variantallele` equals the reference
base carries no change at that position.

Verified on three independent cases against the published literature:
    CYP2D6 g.42129770G>A -> *17        -> p.T107I   (correct; cf. Exp 003)
    CYP2D6 g.42129033C>T -> *14        -> p.G169R   (missense, not the stop)
    G6PD   c.1376G>T     -> Canton     -> p.R459L   (correct)
    G6PD   c.1376G>C     -> Cosenza    -> p.R459P   (correct)

When a row CANNOT be resolved deterministically (item counts disagree, no
alternate base is parseable, or `variantallele` matches no alternate), the
change is recorded with class 'unresolved' and the allele is EXCLUDED from the
strict missense-only set. Exp 003's governing principle applies: a wrong answer
you are confident about is far worse than a test you declined to run.
"""

from __future__ import annotations

import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "genes_004.json"
DATA = ROOT / "data"
RESULTS = ROOT / "results"

# Generic client string. The user's identity is never sent to a third party.
HEADERS = {"User-Agent": "research-client/1.0", "Accept": "application/json"}


# ---------------------------------------------------------------- config
def load_config(path: Path | None = None) -> dict:
    cfg = json.loads((path or CONFIG).read_text(encoding="utf-8"))
    cfg["genes_by_symbol"] = {g["symbol"]: g for g in cfg["genes"]}
    return cfg


def groups(cfg: dict) -> list:
    return list(cfg["biogeographic_groups"])


# ---------------------------------------------------------------- CPIC HTTP
class CpicError(RuntimeError):
    pass


def cpic_get(cfg: dict, path: str, tries: int = 4):
    """GET one CPIC endpoint with bounded retry. Returns parsed JSON."""
    url = f"{cfg['cpic_api']}/{path}"
    last = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.loads(r.read().decode("utf-8"))
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as e:
            last = e
            if attempt < tries - 1:
                time.sleep(2 * (attempt + 1))
    raise CpicError(f"GET {url} failed after {tries} tries: {last}")


def cpic_get_in(cfg: dict, endpoint: str, field: str, ids, select: str,
                chunk: int = 40) -> list:
    """GET with an `in.(...)` filter, chunked to keep URLs short."""
    ids = [str(i) for i in ids]
    out = []
    for i in range(0, len(ids), chunk):
        part = ",".join(ids[i:i + chunk])
        out += cpic_get(cfg, f"{endpoint}?{field}=in.({part})&select={select}")
    return out


# ---------------------------------------------------------------- CPIC labels
IMPAIRED = {"No function", "Decreased function"}
UNIMPAIRED = {"Normal function", "Increased function"}
ASSIGNED = IMPAIRED | UNIMPAIRED
# Anything else -- 'Uncertain function', 'Unknown function', None -- is the
# annotation gap, which is an OUTCOME in Gate 1, not a row to be dropped.

# --------------------------------------------------------------------------
# G6PD DOES NOT USE THE CPIC FUNCTION VOCABULARY.
#
# Measured from the live API on 2026-12-09: all 187 G6PD alleles carry a WHO
# severity class, not a CPIC function term, and `activityvalue` is null for
# every one of them:
#     'I/Deficient with CNSHA'  86    'II/Deficient'  53
#     'III/Deficient'           37    'IV/Normal'      5
#     'Uncertain function'       6
#
# Scoring G6PD against {No function, Decreased function, ...} therefore yields
# ZERO analysable alleles, which is how the X-linked track in the Experiment 004
# blueprint would have failed. The WHO classes carry strictly MORE information
# than the CPIC terms, so they are mapped rather than discarded:
#
#   Class I   severe deficiency WITH chronic non-spherocytic haemolytic
#             anaemia   -> impaired, severe
#   Class II  severe deficiency, residual activity < 10%
#                        -> impaired, severe
#   Class III moderate deficiency, residual activity 10-60%
#                        -> impaired, partial   (the 'decreased function' analogue)
#   Class IV  normal activity 60-150%
#                        -> unimpaired
#
# The severity axis is what Gate 4 tests, so this mapping also lets G6PD
# participate in the mechanism gate instead of sitting out.
# --------------------------------------------------------------------------
_STATUS_TABLE = {
    # CPIC function vocabulary
    "no function":          ("impaired", "severe"),
    "decreased function":   ("impaired", "partial"),
    "normal function":      ("unimpaired", None),
    "increased function":   ("unimpaired", None),
    # G6PD WHO severity classes
    "i/deficient with cnsha": ("impaired", "severe"),
    "ii/deficient":           ("impaired", "severe"),
    "iii/deficient":          ("impaired", "partial"),
    "iv/normal":              ("unimpaired", None),
}


def interpret_status(status):
    """CPIC or G6PD status string -> (assigned, impaired, severity).

    assigned  False for 'Uncertain function', 'Unknown function' and None --
              the annotation gap, which is Gate 1's outcome.
    impaired  True/False when assigned, else None.
    severity  'severe' | 'partial' | None. Gate 4's axis.
    """
    if status is None:
        return (False, None, None)
    hit = _STATUS_TABLE.get(str(status).strip().lower())
    if hit is None:
        return (False, None, None)
    kind, sev = hit
    return (True, kind == "impaired", sev)

STRENGTH_ORDINAL = {
    "no evidence": 0, "inadequate": 1, "limited": 2,
    "moderate": 3, "strong": 4, "definitive": 5,
}


def normalise_strength(s):
    """CPIC strength -> canonical lower-case label, or None.

    CPIC ships a spelling error ('Definitve') and inconsistent casing. Both are
    repaired here, once, so no downstream consumer sees two spellings.
    """
    if not s:
        return None
    t = str(s).strip().lower()
    if t in ("definitve", "defintive"):
        t = "definitive"
    return t if t in STRENGTH_ORDINAL else None


# ---------------------------------------------------------------- the parser
AA1 = "ACDEFGHIKLMNPQRSTVWY"
_THREE_TO_ONE = {
    "ala": "A", "arg": "R", "asn": "N", "asp": "D", "cys": "C",
    "gln": "Q", "glu": "E", "gly": "G", "his": "H", "ile": "I",
    "leu": "L", "lys": "K", "met": "M", "phe": "F", "pro": "P",
    "ser": "S", "thr": "T", "trp": "W", "tyr": "Y", "val": "V",
}

_MIS_1 = re.compile(rf"^(?:p\.)?([{AA1}])(\d+)([{AA1}])$", re.I)
_MIS_3 = re.compile(r"^(?:p\.)?([A-Za-z]{3})(\d+)([A-Za-z]{3})$")
_STOP_1 = re.compile(rf"^(?:p\.)?([{AA1}])(\d+)(?:X|\*|Ter)$", re.I)
_ALT = re.compile(r"[gc]\.[\d_]+(?:[ACGT]+)>([ACGT]+)", re.I)
_REF = re.compile(r"[gc]\.[\d_]+([ACGT]+)>(?:[ACGT]+)", re.I)

# Classes that disqualify an allele from the strict missense-only set.
# Note: 'synonymous' (silent coding change) does NOT disqualify a missense
# allele; an allele with ONLY synonymous changes still has n_missense == 0 and
# therefore never enters is_missense_only. 'start_loss' (Met1 initiation codon)
# IS excluded because translation-start loss is not a missense substitution and
# is unscored by AlphaMissense (pos >= 2).
NON_MISSENSE_CLASSES = {
    "nonsense", "frameshift", "indel", "splice", "start_loss",
    "other", "unresolved",
}

# CPIC sequence_location rows whose proteinlocation is null in the API even
# though the site is a well-established coding synonymous polymorphism.
# Audited across all 8 genes (2026-12-09):
#   CYP2D6 1662G>C (rs1058164, c.408G>C, g.42129130C>G) is p.Val136Val on 95
#   alleles (including *2, *10, *14, *17, *35, *45). On alleles that ALSO carry
#   1660G>A (g.42129132C>T, e.g. *29), the two bases sit in the same codon
#   (GTG -> ATC) and encode p.V136I rather than p.V136M; stage0_ingest handles
#   that codon-136 MNV explicitly.
KNOWN_SYNONYMOUS_NO_PROT = {
    ("CYP2D6", "1662G>C"): ("V", 136, "V", "rs1058164 c.408G>C p.Val136Val"),
}


def classify_protein_change(p):
    """One proteinlocation ITEM -> (class, wt, pos, mut).

    class is one of: missense, nonsense, frameshift, indel, splice, other.
    wt/pos/mut are populated for missense only; otherwise None.

    Order of tests is load-bearing. 'splice' is checked first because it can be
    glued onto a missense call ('p.Q172H, splice defect'); 'fs' before stop
    because 'p.K32KfsX58' contains both markers and is a frameshift.
    """
    if p is None:
        return ("other", None, None, None)
    t = str(p).strip()
    if not t:
        return ("other", None, None, None)

    low = t.lower()
    if "splic" in low:
        return ("splice", None, None, None)
    if "fs" in low:
        return ("frameshift", None, None, None)
    if any(k in low for k in ("del", "dup", "ins")):
        return ("indel", None, None, None)

    m = _STOP_1.match(t)
    if m:
        return ("nonsense", None, None, None)

    m = _MIS_1.match(t)
    if m:
        wt, pos, mut = m.group(1).upper(), int(m.group(2)), m.group(3).upper()
        if wt == mut:
            return ("synonymous", wt, pos, mut)
        if pos == 1 and wt == "M":
            return ("start_loss", wt, pos, mut)
        return ("missense", wt, pos, mut)

    m = _MIS_3.match(t)
    if m:
        wt = _THREE_TO_ONE.get(m.group(1).lower())
        mut = _THREE_TO_ONE.get(m.group(3).lower())
        if wt and mut:
            pos = int(m.group(2))
            if wt == mut:
                return ("synonymous", wt, pos, mut)
            if pos == 1 and wt == "M":
                return ("start_loss", wt, pos, mut)
            return ("missense", wt, pos, mut)

    return ("other", None, None, None)


def _split_items(s):
    """Split a CPIC multi-allelic field on ';' ONLY.

    Never on ',': a comma occurs inside a single item ('p.Q172H, splice
    defect'), and splitting there would manufacture a phantom second change.
    """
    if not s:
        return []
    return [x.strip() for x in str(s).split(";") if x.strip()]


def reference_base(loc: dict):
    """The reference base at a location, from chromosomelocation. None if absent."""
    for item in _split_items(loc.get("chromosomelocation")):
        m = _REF.search(item)
        if m:
            return m.group(1).upper()
    return None


def resolve_change(loc: dict, variantallele, gene: str | None = None):
    """Which protein change does `variantallele` cause at this location?

    Returns (class, wt, pos, mut, note). class 'reference' means the allele
    carries the reference base and so has NO change here. class 'synonymous'
    means a silent coding change (does not disqualify a missense allele).
    class 'unresolved' means the row could not be disambiguated and the allele
    must be excluded from the strict missense-only set.
    """
    prot_items = _split_items(loc.get("proteinlocation"))
    chrom_items = _split_items(loc.get("chromosomelocation"))
    va = None if variantallele is None else str(variantallele).strip().upper()
    ref = reference_base(loc)

    if ref is not None and va == ref:
        return ("reference", None, None, None, "variantallele is reference")

    if not prot_items:
        syn = KNOWN_SYNONYMOUS_NO_PROT.get((gene, loc.get("name")))
        if syn is not None:
            wt, pos, mut, desc = syn
            return ("synonymous", wt, pos, mut, f"documented synonymous: {desc}")
        # No protein consequence recorded: intronic / regulatory / untranslated.
        return ("other", None, None, None, "no proteinlocation")

    # Unambiguous: a single protein change on the row.
    if len(prot_items) == 1:
        cls, wt, pos, mut = classify_protein_change(prot_items[0])
        return (cls, wt, pos, mut, "single-item row")

    # Multi-allelic: pair the i-th alternate base with the i-th protein change.
    alts = []
    for item in chrom_items:
        m = _ALT.search(item)
        alts.append(m.group(1).upper() if m else None)

    if len(alts) != len(prot_items):
        return ("unresolved", None, None, None,
                f"item count mismatch: {len(chrom_items)} chrom vs "
                f"{len(prot_items)} protein")

    if va is None:
        return ("unresolved", None, None, None, "no variantallele")

    hits = [i for i, a in enumerate(alts) if a is not None and a == va]
    if len(hits) != 1:
        # Zero matches, or an ambiguous repeat. Decline rather than guess.
        return ("unresolved", None, None, None,
                f"variantallele {va!r} matched {len(hits)} of alts {alts}")

    cls, wt, pos, mut = classify_protein_change(prot_items[hits[0]])
    return (cls, wt, pos, mut, f"resolved alt #{hits[0] + 1} of {len(alts)}")


def fmt_sub(wt, pos, mut) -> str:
    return f"{wt}{pos}{mut}"


# --------------------------------------------------------------------------
# Frequency normalisation.
#
# The Hardy-Weinberg patient simulation treats each gene x group frequency
# vector as a probability distribution over alleles, so it must sum to 1.
# Measured on the live API (2026-12-09), most gene x group cells already do,
# to four decimals, because CPIC ships a reference allele (*1, B (reference)).
# Two classes of exception exist and BOTH need a rule fixed in advance:
#
#   DPYD      sums 0.49-0.86 and ships NO reference-allele row. The missing
#             mass is the reference haplotype.
#   SLCO1B1   sums to 1.19 in Sub-Saharan African and African American groups:
#             the per-study weighted averages over-count.
#
# RULE (pre-registered, applied identically to every gene x group cell):
#   1. If the cell's alleles sum to s < 1, insert an implicit reference allele
#      of mass (1 - s). This leaves every real allele's frequency UNCHANGED,
#      which is the conservative choice: it cannot inflate any group's carrier
#      burden, and carrier burden is the headline quantity.
#   2. If s > 1, divide every frequency by s. This DEFLATES the affected cells,
#      again the conservative direction.
#   3. Record the raw sum for every cell so an auditor can see which rule fired.
#
# Doing (1) by renormalising instead -- dividing DPYD's frequencies by 0.69 --
# would inflate DPYD carrier mass by ~45% and DPYD is 43% of the benchmark set.
# That is why the asymmetric rule is the correct one, and why it is written
# down before any gate is computed.
# --------------------------------------------------------------------------
REF_MASS_KEY = "__implicit_reference__"


def normalise_cell(freqs: dict):
    """{allele -> f} for ONE gene x group -> (normalised, diagnostics)."""
    s = float(sum(freqs.values()))
    if s <= 0:
        return (dict(freqs), {"raw_sum": s, "rule": "empty", "factor": 1.0,
                              "implicit_reference": 0.0})
    if s > 1.0:
        out = {k: v / s for k, v in freqs.items()}
        return (out, {"raw_sum": s, "rule": "scaled_down", "factor": 1.0 / s,
                      "implicit_reference": 0.0})
    return (dict(freqs), {"raw_sum": s, "rule": "implicit_reference_added",
                          "factor": 1.0, "implicit_reference": 1.0 - s})


# --------------------------------------------------------------------------
# Group inclusion threshold.
#
# Measured per group, the number of impaired strict-missense alleles actually
# present (core autosomal panel) is:
#   European 56, East Asian 48, Central/South Asian 31,
#   African American 26, Latino 26, Sub-Saharan African 22, Near Eastern 19,
#   American 12, Oceanian 4.
#
# A pairwise test against European on n=2 alleles is not a test. The threshold
# below is fixed BEFORE any gate runs; groups under it are reported
# descriptively and excluded from every confirmatory comparison, so the
# multiplicity denominator is known in advance and cannot be shopped.
# --------------------------------------------------------------------------
MIN_IMPAIRED_ALLELES_FOR_CONFIRMATORY = 15
REFERENCE_GROUP = "European"


# ---------------------------------------------------------------- io
def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, default=str), encoding="utf-8")
    print(f"wrote {path}")


def sha256_of(path: Path) -> str:
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()
