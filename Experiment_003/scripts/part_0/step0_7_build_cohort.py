"""
Experiment 003 (revised) — Step 0.7
Build and size the analysis cohort, from PharmVar + CPIC, before anything is
pre-registered. The point of this script is that the sample size in the
pre-registration is a measured fact, not a hope.

The original Experiment 003 design rested on 5 alleles, and its own
pre-registration conceded that the regression was "underpowered by
construction". This script establishes what is actually available.

Sources
  PharmVar 6.2.29 release archive  -> allele definitions (which substitutions)
  CPIC API (api.cpicpgx.org/v1)    -> clinical function + activity value
                                   -> ancestry-stratified allele frequencies

Outputs
  data/cohort_003.json   machine-readable cohort
  data/cohort_003.md     human-readable sizing report

Usage
  python scripts/step0_7_build_cohort.py <path to CYP2D6 PharmVar zip>
"""

import collections
import io
import json
import re
import sys
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "data" / "cohort_003.json"
OUT_MD = ROOT / "data" / "cohort_003.md"

CPIC = "https://api.cpicpgx.org/v1"
# Generic client string. Never send the user's identity to a third-party API.
HEADERS = {"User-Agent": "research-client/1.0", "Accept": "application/json"}

# A true missense substitution: one letter, number, one letter, where neither
# letter is X. 'X' denotes a premature stop (nonsense), which is NOT missense --
# including those would contaminate the cohort with a different mutation class.
MISSENSE = re.compile(r"^([ACDEFGHIKLMNPQRSTVWY])(\d+)([ACDEFGHIKLMNPQRSTVWY])$")
NONSENSE = re.compile(r"^([ACDEFGHIKLMNPQRSTVWY])(\d+)X$")

# Pre-registration AD-7. CPIC's `strength` field contains a spelling error
# ("Definitve") and a case inconsistency ("limited" vs "Limited"); both are
# repaired here rather than downstream, so every consumer sees one spelling.
STRENGTH_ORDINAL = {
    "no evidence": 0,
    "inadequate": 1,
    "limited": 2,
    "moderate": 3,
    "strong": 4,
    "definitive": 5,
}


def normalise_strength(s):
    """CPIC strength -> canonical lower-case label, or None if absent."""
    if not s:
        return None
    t = str(s).strip().lower()
    if t == "definitve":          # CPIC's own typo, present as of 2026-12-05
        t = "definitive"
    return t if t in STRENGTH_ORDINAL else None


ASSIGNED = {
    "Normal function",
    "Decreased function",
    "No function",
    "Increased function",
}
UNASSIGNED = {"Uncertain function", "Unknown function", None}


def get(url, tries=3):
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if attempt == tries - 1:
                raise
            time.sleep(2 * (attempt + 1))
    raise RuntimeError("unreachable")


# ---------------------------------------------------------------- PharmVar
def parse_pharmvar(zip_path: Path):
    """core allele -> {'missense': set, 'nonsense': set, 'other': set}"""
    out = {}
    with zipfile.ZipFile(zip_path) as zf:
        tops = {n.split("/")[0] for n in zf.namelist()}
        release = tops.pop().replace("CYP2D6-", "") if len(tops) == 1 else "?"
        for n in zf.namelist():
            if not (n.endswith(".vcf") and "/RefSeqGene/" in n):
                continue
            stem = Path(n).stem.replace("CYP2D6_", "")
            core = stem.split(".")[0]
            mis, non, oth = set(), set(), set()
            for ln in zf.read(n).decode("utf-8", "replace").splitlines():
                if not ln or ln.startswith("#"):
                    continue
                f = ln.split("\t")
                if len(f) < 8:
                    continue
                for kv in f[7].split(";"):
                    if not kv.startswith("VI="):
                        continue
                    for item in kv[3:].split(","):
                        item = item.strip()
                        if not item:
                            continue
                        if MISSENSE.match(item):
                            mis.add(item)
                        elif NONSENSE.match(item):
                            non.add(item)
                        else:
                            oth.add(item)
            # prefer the bare core-allele VCF; else first suballele seen
            if stem == core or core not in out:
                out[core] = {
                    "missense": sorted(mis),
                    "nonsense": sorted(non),
                    "other": sorted(oth),
                    "source_vcf": f"CYP2D6_{stem}.vcf",
                }
    return release, out


# ---------------------------------------------------------------- CPIC
def fetch_cpic():
    alleles = get(
        f"{CPIC}/allele?genesymbol=eq.CYP2D6"
        "&select=id,name,clinicalfunctionalstatus,activityvalue,strength,citations"
    )
    pops = get(f"{CPIC}/population?select=id,ethnicity,population,subjectcount")
    pmap = {p["id"]: (p.get("ethnicity") or "unknown") for p in pops}

    ids = [str(a["id"]) for a in alleles]
    freqs = []
    for i in range(0, len(ids), 50):
        chunk = ",".join(ids[i : i + 50])
        freqs += get(
            f"{CPIC}/allele_frequency?alleleid=in.({chunk})"
            "&select=alleleid,population,frequency"
        )
    return alleles, pmap, freqs


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    zip_path = Path(sys.argv[1])
    if not zip_path.exists():
        print(f"PharmVar archive not found: {zip_path}")
        return 2

    print("Parsing PharmVar release ...")
    release, pv = parse_pharmvar(zip_path)
    print(f"  release {release}: {len(pv)} distinct core alleles")

    print("Fetching CPIC (function + ancestry frequencies) ...")
    alleles, pmap, freqs = fetch_cpic()
    print(f"  {len(alleles)} CPIC CYP2D6 alleles, {len(freqs)} frequency rows")

    func = {}
    for a in alleles:
        key = a["name"].lstrip("*")
        func[key] = {
            "cpic_name": a["name"],
            "status": a.get("clinicalfunctionalstatus"),
            "activity": a.get("activityvalue"),
            # Evidence fields, for Gate 9. Normalised per pre-registration AD-7:
            # lower-cased, and CPIC's spelling error "Definitve" repaired.
            "strength_raw": a.get("strength"),
            "strength": normalise_strength(a.get("strength")),
            "strength_ordinal": STRENGTH_ORDINAL.get(
                normalise_strength(a.get("strength"))),
            "citations": list(a.get("citations") or []),
            "n_citations": len(a.get("citations") or []),
        }

    amap = {a["id"]: a["name"].lstrip("*") for a in alleles}
    freq_by_allele = collections.defaultdict(dict)
    for f in freqs:
        if not f.get("frequency"):
            continue
        eth = pmap.get(f["population"], "unknown")
        key = amap.get(f["alleleid"])
        if key is None:
            continue
        prev = freq_by_allele[key].get(eth, 0.0)
        freq_by_allele[key][eth] = max(prev, float(f["frequency"]))

    # ---------------- assemble ----------------
    cohort = {}
    for key in set(pv) | set(func):
        d = pv.get(key, {})
        fn = func.get(key, {})
        fr = freq_by_allele.get(key, {})
        mis = d.get("missense", [])
        non = d.get("nonsense", [])
        oth = d.get("other", [])
        cohort[key] = {
            "allele": f"*{key}",
            "missense": mis,
            "nonsense": non,
            "other_impact": oth,
            "n_missense": len(mis),
            "is_missense_only": bool(mis) and not non and not oth,
            "is_single_missense": len(mis) == 1 and not non and not oth,
            "cpic_status": fn.get("status"),
            "cpic_activity": fn.get("activity"),
            "cpic_strength": fn.get("strength"),
            "cpic_strength_raw": fn.get("strength_raw"),
            "cpic_strength_ordinal": fn.get("strength_ordinal"),
            "cpic_citations": fn.get("citations", []),
            "cpic_n_citations": fn.get("n_citations", 0),
            "function_assigned": fn.get("status") in ASSIGNED,
            "ancestry_freq": fr,
            "n_ancestry_groups": len(fr),
            "has_ancestry_freq": bool(fr),
            "in_pharmvar": key in pv,
            "in_cpic": key in func,
        }

    # ---------------- sizing ----------------
    def n(pred):
        return sum(1 for v in cohort.values() if pred(v))

    sizes = {
        "pharmvar_core_alleles": len(pv),
        "cpic_alleles": len(func),
        "union": len(cohort),
        "missense_only": n(lambda v: v["is_missense_only"]),
        "single_missense": n(lambda v: v["is_single_missense"]),
        "function_assigned": n(lambda v: v["function_assigned"]),
        "has_ancestry_freq": n(lambda v: v["has_ancestry_freq"]),
        # the three analysis sets
        "SET_A_ancestry_gap": n(lambda v: v["has_ancestry_freq"]),
        "SET_B_benchmark": n(
            lambda v: v["has_ancestry_freq"] and v["function_assigned"]
        ),
        "SET_C_unassigned_with_freq": n(
            lambda v: v["has_ancestry_freq"] and not v["function_assigned"]
        ),
        "SET_B_missense_only": n(
            lambda v: v["has_ancestry_freq"]
            and v["function_assigned"]
            and v["is_missense_only"]
        ),
    }

    # Evidence-field sizing: Gate 9's power depends entirely on these.
    assigned_vals = [v for v in cohort.values() if v["function_assigned"]]
    strength_counts = collections.Counter(
        str(v["cpic_strength"]) for v in assigned_vals)
    cites = sorted(v["cpic_n_citations"] for v in assigned_vals)
    evidence = {
        "n_assigned": len(assigned_vals),
        "strength_counts_assigned": dict(strength_counts.most_common()),
        "n_strength_null": sum(1 for v in assigned_vals
                               if v["cpic_strength"] is None),
        "citations_min": cites[0] if cites else None,
        "citations_median": cites[len(cites) // 2] if cites else None,
        "citations_max": cites[-1] if cites else None,
        "n_zero_citations": sum(1 for c in cites if c == 0),
    }

    status_counts = collections.Counter(
        str(v["cpic_status"]) for v in cohort.values()
    )
    status_with_freq = collections.Counter(
        str(v["cpic_status"]) for v in cohort.values() if v["has_ancestry_freq"]
    )
    per_group = collections.Counter()
    per_group_unassigned = collections.Counter()
    for v in cohort.values():
        for eth in v["ancestry_freq"]:
            per_group[eth] += 1
            if not v["function_assigned"]:
                per_group_unassigned[eth] += 1

    report = {
        "generated": time.strftime("%Y-%m-%d"),
        "pharmvar_release": release,
        "pharmvar_archive": str(zip_path),
        "cpic_api": CPIC,
        "sizes": sizes,
        "evidence_fields": evidence,
        "cpic_status_counts_all": dict(status_counts),
        "cpic_status_counts_with_ancestry_freq": dict(status_with_freq),
        "alleles_per_biogeographic_group": dict(per_group.most_common()),
        "unassigned_per_biogeographic_group": dict(
            per_group_unassigned.most_common()
        ),
        "cohort": cohort,
    }
    OUT_JSON.write_text(json.dumps(report, indent=2), encoding="utf-8")

    # ---------------- print + markdown ----------------
    L = []
    L.append("# Analysis cohort — Experiment 003 (revised)\n")
    L.append(f"**Generated:** {report['generated']}  ")
    L.append(f"**PharmVar release:** {release}  ")
    L.append(f"**CPIC:** `{CPIC}` (live API)  ")
    L.append(f"**Script:** `scripts/step0_7_build_cohort.py`  ")
    L.append(f"**Machine-readable:** `data/cohort_003.json`\n")
    L.append("## Cohort sizes\n")
    L.append("| Set | Definition | n |")
    L.append("|---|---|---|")
    L.append(f"| PharmVar core alleles | distinct core alleles in {release} | {sizes['pharmvar_core_alleles']} |")
    L.append(f"| CPIC alleles | CYP2D6 alleles known to CPIC | {sizes['cpic_alleles']} |")
    L.append(f"| Missense-only | defined by missense substitutions alone | {sizes['missense_only']} |")
    L.append(f"| Single-missense | exactly one missense, nothing else | {sizes['single_missense']} |")
    L.append(f"| Function assigned | CPIC normal/decreased/no/increased | {sizes['function_assigned']} |")
    L.append(f"| **SET A** | **has ancestry-stratified frequency** | **{sizes['SET_A_ancestry_gap']}** |")
    L.append(f"| **SET B** | **ancestry frequency AND assigned function** | **{sizes['SET_B_benchmark']}** |")
    L.append(f"| SET B (missense-only) | SET B restricted to missense-only | {sizes['SET_B_missense_only']} |")
    L.append(f"| **SET C** | **ancestry frequency, function NOT assigned** | **{sizes['SET_C_unassigned_with_freq']}** |")
    L.append("")
    L.append("## CPIC function status\n")
    L.append("| Status | All alleles | With ancestry frequency |")
    L.append("|---|---|---|")
    for k in sorted(set(status_counts) | set(status_with_freq)):
        L.append(f"| {k} | {status_counts.get(k,0)} | {status_with_freq.get(k,0)} |")
    L.append("")
    L.append("## Alleles with frequency data, per biogeographic group\n")
    L.append("| Group | Alleles | Of those, function NOT assigned | % unassigned |")
    L.append("|---|---|---|---|")
    for eth, cnt in per_group.most_common():
        un = per_group_unassigned.get(eth, 0)
        L.append(f"| {eth} | {cnt} | {un} | {100*un/cnt:.1f}% |")
    L.append("")
    OUT_MD.write_text("\n".join(L), encoding="utf-8")

    print()
    print("=== COHORT SIZES ===")
    for k, v in sizes.items():
        print(f"  {k:<32} {v}")
    print()
    print("=== evidence fields (assigned-function alleles; Gate 9 power) ===")
    for k, v in evidence.items():
        print(f"  {k:<28} {v}")
    print()
    print("=== function status (alleles WITH ancestry frequency) ===")
    for k, v in status_with_freq.most_common():
        print(f"  {k:<24} {v}")
    print()
    print("=== per biogeographic group: alleles / unassigned ===")
    for eth, cnt in per_group.most_common():
        un = per_group_unassigned.get(eth, 0)
        print(f"  {eth:<42} {cnt:>4}  unassigned {un:>3} ({100*un/cnt:>5.1f}%)")
    print()
    print(f"Wrote {OUT_JSON}")
    print(f"Wrote {OUT_MD}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
