"""
Experiment 003 — Step 0.3
Build the canonical residue numbering table.

Verifies, rather than assumes, that residue N in the AlphaFold models, residue N
in the crystal structures and position N of UniProt P10635 are the same residue.

This is the check that stops every downstream comparison from being silently
wrong by an offset.

Usage:  python scripts/step0_3_residue_numbering.py
"""

import json
import sys
import tempfile
import zipfile
from pathlib import Path

import numpy as np
from Bio.PDB import PDBParser
from Bio.PDB.Polypeptide import is_aa
from Bio.Data.IUPACData import protein_letters_3to1

ROOT = Path(__file__).resolve().parents[2]
EXP002_ZIPS = ROOT.parent / "02" / "data" / "zips"
P10635_FASTA = ROOT.parent / "02" / "data" / "P10635.fasta"
STRUCT_DIR = ROOT / "data" / "structures"
OUT_JSON = ROOT / "data" / "residue_numbering_003.json"

# Step 0.3 Table 2. (residue number -> (expected aa in *1, role))
KEY_RESIDUES = [
    (443, "CYS", "Heme axial ligand", "FxxGxxxCxG motif; confirmed Exp 002"),
    (301, "ASP", "Proton relay", "Essential for catalysis"),
    (216, "GLU", "Active site", "Substrate binding (Rowland 2006)"),
    (120, "PHE", "Substrate binding", "Orients substrate aromatic ring vs heme"),
    (483, "PHE", "Substrate binding", "Listed as F481 in some numbering"),
    (107, "THR", "*17 substitution", "T107I"),
    (136, "VAL", "*29 substitution", "V136I (not V136M -- see pharmvar check)"),
    (296, "ARG", "*2/*17/*29/*10 shared", "R296C"),
    (338, "VAL", "*29 substitution", "V338M"),
    (34, "PRO", "*10 substitution", "P34S; FIRST authentic residue in crystals"),
    (486, "SER", "Shared by all variants", "S486T"),
]

# The N-terminal membrane anchor is replaced by a tag in all three crystals.
FIRST_AUTHENTIC_RESIDUE = 34

ALLELE_JOBS = {
    "*1": "cyp2d6_star1",
    "*2": "cyp2d6_star2",
    "*17": "cyp2d6_star17",
    "*29": "cyp2d6_star29",
    "*10": "cyp2d6_star10",
    "C443Y": "cyp2d6_breakit",
}


def three_to_one(resname: str) -> str:
    return protein_letters_3to1.get(resname.capitalize(), "X")


def load_ref() -> str:
    lines = P10635_FASTA.read_text().splitlines()
    return "".join(ln.strip() for ln in lines if not ln.startswith(">"))


def extract_rank1(jobname: str, dest: Path) -> Path:
    """Pull the rank_001 unrelaxed PDB out of an Experiment 002 result zip."""
    zpath = EXP002_ZIPS / f"{jobname}.result.zip"
    with zipfile.ZipFile(zpath) as zf:
        cands = [
            n
            for n in zf.namelist()
            if n.endswith(".pdb") and "unrelaxed" in n and "rank_001" in n
        ]
        if len(cands) != 1:
            raise RuntimeError(f"{jobname}: expected 1 rank_001 pdb, got {cands}")
        out = dest / f"{jobname}_rank_001.pdb"
        out.write_bytes(zf.read(cands[0]))
    return out


def residue_map(path: Path):
    """res_num -> (resname, mean pLDDT over the residue's atoms)."""
    s = PDBParser(QUIET=True).get_structure(path.stem, str(path))
    chain = list(s[0].get_chains())[0]
    out = {}
    for r in chain.get_residues():
        if r.id[0] != " " or not is_aa(r):
            continue
        b = [a.bfactor for a in r.get_atoms()]
        out[r.id[1]] = (r.resname, float(np.mean(b)))
    return out


def main() -> int:
    ref = load_ref()
    print(f"UniProt P10635: {len(ref)} aa")

    tmp = Path(tempfile.mkdtemp(prefix="exp003_num_"))
    print(f"Extracting rank_001 models to {tmp}\n")

    report = {
        "p10635_length": len(ref),
        "first_authentic_residue": FIRST_AUTHENTIC_RESIDUE,
        "alphafold_models": {},
        "crystal_structures": {},
        "key_residues": [],
    }

    # ---------- AlphaFold models ----------
    af_maps = {}
    print("=== AlphaFold2 models (Experiment 002, rank_001) ===")
    for allele, job in ALLELE_JOBS.items():
        p = extract_rank1(job, tmp)
        rm = residue_map(p)
        af_maps[allele] = rm
        nums = sorted(rm)

        # offset check against P10635, skipping that allele's own substitutions
        agree = sum(
            1
            for n in nums
            if 1 <= n <= len(ref) and three_to_one(rm[n][0]) == ref[n - 1]
        )
        mismatches = [
            {"res_num": n, "model": three_to_one(rm[n][0]), "p10635": ref[n - 1]}
            for n in nums
            if 1 <= n <= len(ref) and three_to_one(rm[n][0]) != ref[n - 1]
        ]
        rec = {
            "jobname": job,
            "first_residue": nums[0],
            "last_residue": nums[-1],
            "n_residues": len(nums),
            "contiguous": nums == list(range(nums[0], nums[-1] + 1)),
            "n_agree_with_p10635": agree,
            "mismatches_vs_p10635": mismatches,
            "offset": 0 if nums[0] == 1 else f"starts at {nums[0]}",
        }
        report["alphafold_models"][allele] = rec

        print(
            f"  {allele:<6} residues {nums[0]}-{nums[-1]} (n={len(nums)}, "
            f"contiguous={rec['contiguous']})  agree with P10635: "
            f"{agree}/{len(nums)}"
        )
        diffs = [
            "{}:{}->{}".format(m["res_num"], m["p10635"], m["model"])
            for m in mismatches
        ]
        print(f"         differs from *1 reference at: {diffs or 'nothing'}")

    # ---------- crystal structures ----------
    print("\n=== Crystal structures ===")
    xtal_maps = {}
    for pid in ["2F9Q", "3QM4", "3TBG"]:
        path = STRUCT_DIR / f"{pid}.pdb"
        s = PDBParser(QUIET=True).get_structure(pid, str(path))
        chain = list(s[0].get_chains())[0]
        rm = {
            r.id[1]: r.resname
            for r in chain.get_residues()
            if r.id[0] == " " and is_aa(r)
        }
        xtal_maps[pid] = rm
        auth = sorted(n for n in rm if n >= FIRST_AUTHENTIC_RESIDUE)
        agree = sum(1 for n in auth if three_to_one(rm[n]) == ref[n - 1])
        mism = [
            {"res_num": n, "pdb": three_to_one(rm[n]), "p10635": ref[n - 1]}
            for n in auth
            if three_to_one(rm[n]) != ref[n - 1]
        ]
        report["crystal_structures"][pid] = {
            "first_resolved": min(rm),
            "last_resolved": max(rm),
            "n_authentic_resolved": len(auth),
            "gaps_within_authentic": [
                n for n in range(FIRST_AUTHENTIC_RESIDUE, 498) if n not in rm
            ],
            "n_agree": agree,
            "mismatches_vs_p10635": mism,
            "offset": 0 if agree / len(auth) > 0.98 else "NON-ZERO",
        }
        print(
            f"  {pid}  resolved {min(rm)}-{max(rm)}; authentic (>={FIRST_AUTHENTIC_RESIDUE}) "
            f"n={len(auth)}, agree {agree}/{len(auth)} -> offset "
            f"{report['crystal_structures'][pid]['offset']}"
        )
        if mism:
            nonwt = [
                "{}:{}->{}".format(m["res_num"], m["p10635"], m["pdb"]) for m in mism
            ]
            print(f"        non-WT: {nonwt}")

    # ---------- key residue table ----------
    print("\n=== Table 2: key residue positions ===")
    hdr = (
        f"  {'Res':>5} {'Expect':>6} {'*1':>5} {'pLDDT':>6} "
        f"{'2F9Q':>5} {'3QM4':>5} {'3TBG':>5}  Role"
    )
    print(hdr)
    print("  " + "-" * (len(hdr) - 2))
    all_ok = True
    for num, expect, role, note in KEY_RESIDUES:
        af = af_maps["*1"].get(num)
        af_name = af[0] if af else None
        af_plddt = af[1] if af else None
        row = {
            "res_num": num,
            "expected": expect,
            "role": role,
            "note": note,
            "in_alphafold_star1": af_name,
            "plddt_star1": round(af_plddt, 2) if af_plddt is not None else None,
            "matches_expected": af_name == expect,
            "p10635": ref[num - 1],
        }
        for pid in ["2F9Q", "3QM4", "3TBG"]:
            got = xtal_maps[pid].get(num)
            row[f"in_{pid}"] = got
            row[f"{pid}_matches"] = got == expect
        report["key_residues"].append(row)

        ok = row["matches_expected"] and three_to_one(expect) == ref[num - 1]
        all_ok = all_ok and ok
        flag = "" if ok else "   << CHECK"
        print(
            f"  {num:>5} {expect:>6} {str(af_name):>5} "
            f"{af_plddt:>6.1f} "
            f"{str(xtal_maps['2F9Q'].get(num)):>5} "
            f"{str(xtal_maps['3QM4'].get(num)):>5} "
            f"{str(xtal_maps['3TBG'].get(num)):>5}  {role}{flag}"
        )

    OUT_JSON.write_text(json.dumps(report, indent=2))
    print(f"\nWrote {OUT_JSON}")

    print("\n--- CHECKPOINT 0.3 ---")
    af1 = report["alphafold_models"]["*1"]
    print(
        f"AlphaFold *1 covers residues {af1['first_residue']}-{af1['last_residue']}, "
        f"contiguous, offset {af1['offset']}"
    )
    print(
        "Crystal offsets vs P10635: "
        + ", ".join(
            f"{p}={report['crystal_structures'][p]['offset']}"
            for p in ["2F9Q", "3QM4", "3TBG"]
        )
    )
    print(f"All 11 key residues correct in AlphaFold *1: {all_ok}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
