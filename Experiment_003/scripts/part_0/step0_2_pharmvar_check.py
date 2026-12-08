"""
Experiment 003 — Step 0.2
Re-derive the CYP2D6 star-allele definitions from the CURRENT PharmVar release
and compare them against what Experiment 002 actually folded.

Works from the per-allele VCFs in the release archive, never from the website
display -- the two disagree on *29 (see Experiment 002's pharmvar_check.md).

The comparison target is not Experiment 002's notes but the amino acid sequences
read back out of the folded AlphaFold models, so this closes the loop:
  PharmVar release  ->  expected missense set  ->  what was really folded.

Usage:
  python scripts/step0_2_pharmvar_check.py <path to CYP2D6 release zip>
"""

import hashlib
import json
import re
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "data" / "pharmvar_check_003.json"
NUMBERING_JSON = ROOT / "data" / "residue_numbering_003.json"

ALLELES_OF_INTEREST = ["1", "2", "10", "17", "29"]

# What Experiment 002 recorded for release 6.2.29, from
# 02/data/pharmvar_core_definitions_6.2.29.tsv
EXP002_DEFINITIONS = {
    "1": set(),  # reference haplotype
    "2": {"R296C", "S486T"},
    "10": {"P34S", "S486T"},
    "17": {"T107I", "R296C", "S486T"},
    "29": {"V136I", "R296C", "V338M", "S486T"},
}

MISSENSE_RE = re.compile(r"^([A-Z])(\d+)([A-Z])$")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def core_allele(stem: str):
    """'CYP2D6_2.037' -> ('2', '2.037');  'CYP2D6_8' -> ('8', '8')."""
    name = stem.replace("CYP2D6_", "")
    return name.split(".")[0], name


def parse_vcf(text: str):
    """Return the set of missense protein changes annotated in a PharmVar VCF.

    PharmVar annotates protein impact in the INFO field as VI=<impact>.
    A row may carry a non-missense impact (intronic, synonymous, frameshift);
    only strict single-residue substitutions are collected here.
    """
    missense = set()
    other_impacts = set()
    n_variants = 0
    for line in text.splitlines():
        if not line or line.startswith("#"):
            continue
        n_variants += 1
        fields = line.split("\t")
        if len(fields) < 8:
            continue
        info = fields[7]
        for kv in info.split(";"):
            if not kv.startswith("VI="):
                continue
            val = kv[3:].strip()
            for item in val.split(","):
                item = item.strip()
                if not item:
                    continue
                if MISSENSE_RE.match(item):
                    missense.add(item)
                else:
                    other_impacts.add(item)
    return missense, other_impacts, n_variants


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    zip_path = Path(sys.argv[1])
    if not zip_path.exists():
        print(f"Archive not found: {zip_path}")
        return 2

    report = {
        "archive_path": str(zip_path),
        "archive_sha256": sha256_file(zip_path),
        "archive_size_bytes": zip_path.stat().st_size,
    }
    print(f"Archive : {zip_path.name}")
    print(f"SHA256  : {report['archive_sha256']}")
    print(f"Size    : {report['archive_size_bytes']:,} bytes")

    with zipfile.ZipFile(zip_path) as zf:
        names = zf.namelist()

        # --- release version, from the archive's own top-level folder ---
        tops = {n.split("/")[0] for n in names}
        if len(tops) != 1:
            print(f"!! expected one top-level folder, got {tops}")
            return 1
        top = tops.pop()
        release = top.replace("CYP2D6-", "")
        report["release_version"] = release
        report["top_level_folder"] = top
        print(f"Release : {release}  (from archive folder name '{top}')")

        # --- newest file date inside the archive ---
        dates = sorted(zf.getinfo(n).date_time for n in names)
        report["archive_file_date_earliest"] = "%04d-%02d-%02d" % dates[0][:3]
        report["archive_file_date_latest"] = "%04d-%02d-%02d" % dates[-1][:3]
        print(
            f"Dates   : {report['archive_file_date_earliest']} .. "
            f"{report['archive_file_date_latest']}"
        )

        # --- collect per-allele VCFs ---
        vcfs = [n for n in names if n.endswith(".vcf") and "/RefSeqGene/" in n]
        report["n_vcf_files"] = len(vcfs)
        print(f"VCFs    : {len(vcfs)} per-allele files under RefSeqGene/\n")

        by_core = defaultdict(dict)
        for n in vcfs:
            stem = Path(n).stem
            core, full = core_allele(stem)
            if core not in ALLELES_OF_INTEREST:
                continue
            text = zf.read(n).decode("utf-8", errors="replace")
            missense, other, n_var = parse_vcf(text)
            by_core[core][full] = {
                "missense": sorted(missense),
                "other_impacts": sorted(other),
                "n_variant_rows": n_var,
            }

    # ---------- compare ----------
    results = {}
    all_match = True
    print("=== Core allele definitions, current release vs Experiment 002 ===\n")

    for core in ALLELES_OF_INTEREST:
        subs = by_core.get(core, {})
        if not subs:
            print(f"*{core}: !! NO VCF FOUND -- allele may have been removed")
            all_match = False
            results[core] = {"error": "no vcf found"}
            continue

        # The core allele's definition: prefer the bare 'CYP2D6_<n>' file if
        # present, else the set shared by every suballele.
        bare = subs.get(core)
        sets = {k: set(v["missense"]) for k, v in subs.items()}

        if bare is not None:
            core_set = set(bare["missense"])
            source = f"CYP2D6_{core}.vcf"
        else:
            # all suballeles agree? then that is the core definition
            distinct = {frozenset(v) for v in sets.values()}
            core_set = set(next(iter(distinct))) if len(distinct) == 1 else set()
            source = f"{len(subs)} suballele VCFs"

        distinct_sets = {frozenset(v) for v in sets.values()}
        suballeles_agree = len(distinct_sets) == 1

        expected = EXP002_DEFINITIONS[core]
        match = core_set == expected
        all_match = all_match and match

        results[core] = {
            "n_suballele_vcfs": len(subs),
            "definition_source": source,
            "missense_current_release": sorted(core_set),
            "missense_exp002": sorted(expected),
            "match": match,
            "added": sorted(core_set - expected),
            "removed": sorted(expected - core_set),
            "all_suballeles_same_missense": suballeles_agree,
            "n_distinct_missense_sets": len(distinct_sets),
        }

        status = "MATCH" if match else "CHANGED"
        print(f"*{core:<3} [{status}]  ({len(subs)} VCF(s), source: {source})")
        print(f"      current release : {sorted(core_set) or 'REFERENCE (none)'}")
        print(f"      Experiment 002  : {sorted(expected) or 'REFERENCE (none)'}")
        if not match:
            if results[core]["added"]:
                print(f"      !! ADDED   : {results[core]['added']}")
            if results[core]["removed"]:
                print(f"      !! REMOVED : {results[core]['removed']}")
        print(
            f"      suballeles: {len(subs)}, "
            f"{'all share one missense set' if suballeles_agree else f'{len(distinct_sets)} DIFFERENT missense sets'}"
        )
        if not suballeles_agree:
            for k, v in sorted(sets.items()):
                print(f"         {k}: {sorted(v)}")
        print()

    report["alleles"] = results

    # ---------- cross-check against what was actually folded ----------
    print("=== Cross-check: current release vs the folded AlphaFold models ===\n")
    folded_ok = True
    if NUMBERING_JSON.exists():
        numbering = json.loads(NUMBERING_JSON.read_text())
        label_to_core = {"*1": "1", "*2": "2", "*17": "17", "*29": "29", "*10": "10"}
        folded = {}
        for label, core in label_to_core.items():
            rec = numbering["alphafold_models"].get(label)
            if not rec:
                continue
            got = {
                f"{m['p10635']}{m['res_num']}{m['model']}"
                for m in rec["mismatches_vs_p10635"]
            }
            want = set(results.get(core, {}).get("missense_current_release", []))
            ok = got == want
            folded_ok = folded_ok and ok
            folded[label] = {
                "folded_substitutions": sorted(got),
                "current_release": sorted(want),
                "match": ok,
            }
            print(f"  {label:<5} [{'MATCH' if ok else 'MISMATCH'}]")
            print(f"        folded          : {sorted(got) or 'reference'}")
            print(f"        current release : {sorted(want) or 'reference'}")
            if not ok:
                print(f"        !! folded-only : {sorted(got - want)}")
                print(f"        !! release-only: {sorted(want - got)}")
        report["folded_cross_check"] = folded
        report["folded_cross_check_all_match"] = folded_ok
    else:
        print(f"  (skipped: {NUMBERING_JSON} not found -- run step0_3 first)")
        report["folded_cross_check"] = None

    # ---------- the *29 trap, explicitly ----------
    print("\n=== The *29 V136I / V136M trap ===")
    star29 = results.get("29", {})
    cur = set(star29.get("missense_current_release", []))
    has_i = "V136I" in cur
    has_m = "V136M" in cur
    report["star29_trap"] = {
        "archive_says_V136I": has_i,
        "archive_says_V136M": has_m,
    }
    print(f"  Release archive annotates *29 residue 136 as: "
          f"{'V136I' if has_i else ''}{'V136M' if has_m else ''}"
          f"{'NEITHER' if not (has_i or has_m) else ''}")
    print("  The PharmVar WEBSITE displays V136M. The archive is authoritative.")
    print(f"  -> Experiment 002 folded V136I, which the archive confirms: "
          f"{'YES' if has_i else 'NO -- INVESTIGATE'}")

    OUT_JSON.write_text(json.dumps(report, indent=2))
    print(f"\nWrote {OUT_JSON}")

    print("\n--- CHECKPOINT 0.2 ---")
    print(f"Release checked                     : {report.get('release_version')}")
    print(f"All five definitions unchanged      : {all_match}")
    print(f"Folded sequences match the release  : {folded_ok}")
    print(
        "Re-fold required                    : "
        f"{'NO' if (all_match and folded_ok) else 'YES -- see mismatches above'}"
    )
    return 0 if (all_match and folded_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
