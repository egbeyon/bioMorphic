"""
Experiment 003 — shared analysis helpers.

Everything in this module implements a decision that is FROZEN by
PRE-REGISTRATION.md. The AD-numbers in the docstrings refer to that file's
"Analysis decisions, fixed now" section. If you change behaviour here, you are
changing the contract, which is not allowed after the pre-registration commit.

Nothing in this module fits a model or computes a p-value.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

# CPIC allele names contain characters outside cp1252 (e.g. '*1x>=3' is shipped
# as *1x≥3), and the default Windows console encoding cannot print them.
# Reconfigure rather than strip, so allele names stay faithful in the output.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding='utf-8', errors='replace')
    except (AttributeError, ValueError):
        pass

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RESULTS = ROOT / "results"

# --------------------------------------------------------------------------
# The commit that carries PRE-REGISTRATION.md, supplied by the author.
# It is recorded here rather than read from git because the repository is not
# on the machine this analysis runs on, so `git` here cannot resolve it.
# Override for a single run with: build_report.py --prereg-commit <id>
# --------------------------------------------------------------------------
PREREG_COMMIT = "fb166ae7dd8486cb232f369f2121dd46ffe2a155"

# --------------------------------------------------------------------------
# AD-2: the nine real biogeographic groups. CPIC's "Other" is a catch-all with
# no geographic meaning and is excluded from every index calculation.
# --------------------------------------------------------------------------
GROUPS = [
    "European",
    "Sub-Saharan African",
    "African American/Afro-Caribbean",
    "East Asian",
    "Central/South Asian",
    "American",
    "Latino",
    "Near Eastern",
    "Oceanian",
]

# AD-6: binary ground truth.
IMPAIRED = {"No function", "Decreased function"}
UNIMPAIRED = {"Normal function", "Increased function"}

# AD-8: predictor cut-offs, fixed and untuned.
AM_CUT = 0.5

# AD-7: CPIC evidence strength, normalised.
STRENGTH_ORDINAL = {
    "no evidence": 0,
    "inadequate": 1,
    "limited": 2,
    "moderate": 3,
    "strong": 4,
    "definitive": 5,
}

# AD-4: covariates, mandatory in every ancestry model.
COVARIATES = ["log_total_freq_z", "n_groups_with_data_z"]

# AD-3: the primary index, pinned.
PRIMARY_INDEX = "non_european_share_z"
SECONDARY_INDEX = "concentration_z"

_STANDARD_AA = set("ACDEFGHIKLMNPQRSTVWY")
_SUB_RE = re.compile(r"^([A-Za-z])(\d+)([A-Za-z])$")


# --------------------------------------------------------------------------
# AD-1: a true missense substitution only.
# --------------------------------------------------------------------------
def parse_sub(s: str):
    """'P34S' -> ('P', 34, 'S'). None for anything that is not missense.

    Rejects nonsense ('X' = premature stop) and synonymous changes.

    This is the guard against the n=49 error recorded in PRE-REGISTRATION.md
    §2: 'X' is a capital letter, so a naive [A-Z]\\d+[A-Z] pattern silently
    swallows L22X, S183X and Q424X and pools premature stops with missense.
    """
    if not isinstance(s, str):
        return None
    m = _SUB_RE.match(s.strip())
    if not m:
        return None
    wt, pos, mut = m.group(1).upper(), int(m.group(2)), m.group(3).upper()
    if wt not in _STANDARD_AA or mut not in _STANDARD_AA:
        return None                      # excludes X, and any odd letter
    if wt == mut:
        return None                      # synonymous
    return wt, pos, mut


def split_missense(field) -> list:
    """Comma-separated PharmVar substitutions -> list of parsed triples."""
    if not isinstance(field, str) or not field.strip():
        return []
    out = []
    for part in field.split(","):
        t = parse_sub(part)
        if t:
            out.append(t)
    return out


# --------------------------------------------------------------------------
# Cohort -> per-allele table with the AD-3 indices and AD-4 covariates
# --------------------------------------------------------------------------
def load_cohort(path: Path | None = None) -> dict:
    path = path or (DATA / "cohort_003.json")
    if not path.exists():
        raise SystemExit(
            f"{path} not found.\n"
            "Run: python scripts/step0_7_build_cohort.py <pharmvar zip>"
        )
    return json.loads(path.read_text(encoding="utf-8"))


def build_index_table(cohort_json: dict) -> pd.DataFrame:
    """SET A, with both ancestry indices and both covariates.

    AD-2: an allele enters SET A only if its summed frequency across the nine
    groups is greater than zero.
    """
    rows = []
    for v in cohort_json["cohort"].values():
        freq = {g: float(v["ancestry_freq"].get(g) or 0.0) for g in GROUPS}
        total = sum(freq.values())
        if total <= 0:
            continue

        share = np.array([freq[g] / total for g in GROUPS], dtype=float)

        # AD-3 primary index.
        non_eur = 1.0 - (freq["European"] / total)

        # AD-3 secondary index: normalised Shannon entropy.
        nz = share[share > 0]
        entropy = float(-(nz * np.log(nz)).sum() / np.log(len(GROUPS)))

        rows.append({
            "allele": v["allele"],
            "non_european_share": non_eur,
            "concentration": 1.0 - entropy,
            "entropy": entropy,
            # AD-4 covariates
            "total_freq": total,
            "log_total_freq": float(np.log10(total + 1e-6)),
            "n_groups_with_data": int(sum(1 for g in GROUPS if freq[g] > 0)),
            # outcome and metadata
            "cpic_status": v["cpic_status"],
            "cpic_activity": v["cpic_activity"],
            "function_assigned": bool(v["function_assigned"]),
            "cpic_strength": v.get("cpic_strength"),
            "cpic_strength_ordinal": v.get("cpic_strength_ordinal"),
            "n_citations": int(v.get("cpic_n_citations") or 0),
            "is_missense_only": bool(v["is_missense_only"]),
            "n_missense": int(v["n_missense"]),
            "missense": ",".join(v["missense"]),
        })

    df = pd.DataFrame(rows).sort_values("allele").reset_index(drop=True)
    return standardise(df)


def standardise(df: pd.DataFrame) -> pd.DataFrame:
    """Add _z columns so effect sizes read 'per standard deviation' (AD-3)."""
    for c in ["non_european_share", "concentration",
              "log_total_freq", "n_groups_with_data"]:
        sd = df[c].std()
        df[c + "_z"] = 0.0 if (sd == 0 or np.isnan(sd)) else (df[c] - df[c].mean()) / sd
    return df


# --------------------------------------------------------------------------
# AlphaMissense
# --------------------------------------------------------------------------
def load_alphamissense(path: Path | None = None) -> dict:
    """{(wt, pos, mut) -> pathogenicity score} for CYP2D6.

    The export's `protein variant` column is three-letter HGVS ('p.Gly2Ala'),
    NOT 'G2A' -- a one-letter regex over it returns nothing. The file also
    carries clean `a.a.1` / `position` / `a.a.2` columns, which are used here.
    The header line begins with '#', so it is stripped rather than skipped.
    """
    path = path or (ROOT.parent / "02" / "data" / "AlphaMissense-Search-P10635.tsv")
    if not path.exists():
        raise SystemExit(f"AlphaMissense export not found: {path}")

    df = pd.read_csv(path, sep="\t")
    df.columns = [c.lstrip("# ").strip() for c in df.columns]

    for need in ("a.a.1", "position", "a.a.2", "pathogenicity score"):
        if need not in df.columns:
            raise SystemExit(
                f"AlphaMissense export is missing column {need!r}. "
                f"Found: {list(df.columns)}"
            )

    out = {}
    for wt, pos, mut, score in zip(df["a.a.1"], df["position"],
                                   df["a.a.2"], df["pathogenicity score"]):
        if pd.isna(score):
            continue
        t = parse_sub(f"{wt}{int(pos)}{mut}")
        if t:
            out[t] = float(score)
    return out


def load_esm(path: Path | None = None) -> dict:
    """{(wt, pos, mut) -> damage score, higher = more damaging}.

    Produced by notebooks/kaggle_esm2_scoring.ipynb, which writes the raw
    log-likelihood ratio (more negative = more damaging). AD-8 requires both
    models to point the same way, so the sign is flipped here.
    """
    path = path or (DATA / "esm2_scores_003.csv")
    if not path.exists():
        return {}
    df = pd.read_csv(path)
    for need in ("wt", "pos", "mut", "llr"):
        if need not in df.columns:
            raise SystemExit(f"{path} is missing column {need!r}")
    out = {}
    for wt, pos, mut, llr in zip(df.wt, df.pos, df.mut, df.llr):
        if pd.isna(llr):
            continue
        t = parse_sub(f"{wt}{int(pos)}{mut}")
        if t:
            out[t] = -float(llr)
    return out


# --------------------------------------------------------------------------
# AD-5: allele-level score is the MAXIMUM over constituent substitutions.
# --------------------------------------------------------------------------
def allele_score(missense_field, lookup: dict) -> float:
    vals = [lookup[t] for t in split_missense(missense_field) if t in lookup]
    return max(vals) if vals else np.nan


def add_predictor_scores(df: pd.DataFrame, am: dict, esm: dict) -> pd.DataFrame:
    df = df.copy()
    df["am_score"] = df.missense.apply(lambda s: allele_score(s, am))
    df["esm_score"] = (df.missense.apply(lambda s: allele_score(s, esm))
                       if esm else np.nan)
    return df


def set_b(df: pd.DataFrame) -> pd.DataFrame:
    """SET B with the AD-6 binary ground truth attached."""
    b = df[df.cpic_status.isin(IMPAIRED | UNIMPAIRED)].copy()
    b["truth"] = b.cpic_status.isin(IMPAIRED).astype(int)
    return b


# --------------------------------------------------------------------------
# Blinding, so the pipeline can be proven to work before the contract is
# committed, without anybody seeing a real result.
# --------------------------------------------------------------------------
def permute_outcomes(df: pd.DataFrame, seed: int = 0) -> pd.DataFrame:
    """Shuffle every OUTCOME column, leaving predictors and covariates intact.

    Used by --smoke. It exercises the whole pipeline while guaranteeing the
    numbers are meaningless, so a dry run cannot reveal a gate result.
    """
    rng = np.random.default_rng(seed)
    df = df.copy()
    for col in ["cpic_status", "function_assigned", "n_citations",
                "cpic_strength_ordinal", "cpic_strength"]:
        if col in df.columns:
            df[col] = rng.permutation(df[col].to_numpy())
    return df


SMOKE_BANNER = """
================================================================================
  SMOKE TEST -- OUTCOME LABELS ARE PERMUTED. EVERY NUMBER BELOW IS MEANINGLESS.
  This mode exists to prove the pipeline runs end to end without revealing a
  gate result before PRE-REGISTRATION.md has been committed.
  Re-run without --smoke only AFTER that commit.
================================================================================
"""


def write_json(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    def default(o):
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.floating,)):
            return None if np.isnan(o) else float(o)
        if isinstance(o, (np.bool_,)):
            return bool(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        return str(o)

    path.write_text(json.dumps(obj, indent=2, default=default), encoding="utf-8")
    print(f"wrote {path}")
