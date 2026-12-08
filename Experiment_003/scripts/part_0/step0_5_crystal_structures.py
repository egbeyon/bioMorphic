"""
Experiment 003 — Step 0.5 (and the data for Step 0.3)
Download the three CYP2D6 crystal structures, record checksums, and verify
residue numbering against UniProt P10635.

  2F9Q  open, 3.00 A, apo              -- open-state calibration endpoint
  3QM4  closed, 2.85 A, prinomastat    -- closed-state calibration endpoint
  3TBG  closed, 2.10 A, thioridazine   -- substrate-bound reference

Also verifies C443 = CYS in 2F9Q (carry-forward check from Experiment 002)
and reports the heme Fe coordinates needed in Part 1.

Usage:  python scripts/step0_5_crystal_structures.py
"""

import hashlib
import json
import sys
import urllib.request
from pathlib import Path

from Bio.PDB import PDBParser
from Bio.PDB.Polypeptide import is_aa
from Bio.Data.IUPACData import protein_letters_3to1

ROOT = Path(__file__).resolve().parents[2]
STRUCT_DIR = ROOT / "data" / "structures"
OUT_JSON = ROOT / "data" / "crystal_structures_003.json"

PDB_IDS = ["2F9Q", "3QM4", "3TBG"]

# UniProt P10635 (CYP2D6_HUMAN), canonical 497-aa sequence.
# Taken from Experiment 002's verified copy rather than re-downloaded, so the
# two experiments are checked against the same reference.
P10635_FASTA = ROOT.parent / "02" / "data" / "P10635.fasta"

# Residues the experiment depends on (walkthrough Step 0.3, Table 2).
KEY_RESIDUES = {
    443: ("CYS", "Heme axial ligand; FxxGxxxCxG motif"),
    301: ("ASP", "Proton relay; essential for catalysis"),
    216: ("GLU", "Active site"),
    120: ("PHE", "Substrate binding"),
    483: ("PHE", "Substrate binding"),
    107: ("THR", "*17 substitution T107I"),
    136: ("VAL", "*29 substitution V136I"),
    296: ("ARG", "*2/*17/*29/*10 shared R296C"),
    338: ("VAL", "*29 substitution V338M"),
    34: ("PRO", "*10 substitution P34S"),
    486: ("SER", "Shared by all variants S486T"),
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download_pdb(pdb_id: str) -> Path:
    STRUCT_DIR.mkdir(parents=True, exist_ok=True)
    out = STRUCT_DIR / f"{pdb_id}.pdb"
    if out.exists():
        print(f"  {pdb_id}: already present, not re-downloading")
        return out
    url = f"https://files.rcsb.org/download/{pdb_id}.pdb"
    req = urllib.request.Request(url, headers={"User-Agent": "python-urllib"})
    with urllib.request.urlopen(req, timeout=120) as r, open(out, "wb") as f:
        f.write(r.read())
    print(f"  {pdb_id}: downloaded -> {out}")
    return out


def load_p10635() -> str:
    lines = P10635_FASTA.read_text().splitlines()
    return "".join(ln.strip() for ln in lines if not ln.startswith(">"))


def three_to_one(resname: str) -> str:
    return protein_letters_3to1.get(resname.capitalize(), "X")


def analyse(pdb_id: str, path: Path, ref_seq: str) -> dict:
    rec = {
        "pdb_id": pdb_id,
        "path": str(path),
        "sha256": sha256_file(path),
        "size_bytes": path.stat().st_size,
    }

    structure = PDBParser(QUIET=True).get_structure(pdb_id, str(path))
    model = structure[0]

    # --- resolution and title from the header ---
    hdr = structure.header
    rec["resolution"] = hdr.get("resolution")
    rec["name"] = (hdr.get("name") or "").strip()

    # --- first protein chain: coverage and numbering ---
    chains = list(model.get_chains())
    rec["chain_ids"] = [c.id for c in chains]

    chain = chains[0]
    aa = [r for r in chain.get_residues() if r.id[0] == " " and is_aa(r)]
    nums = [r.id[1] for r in aa]
    rec["chain_used"] = chain.id
    rec["first_residue"] = min(nums)
    rec["last_residue"] = max(nums)
    rec["n_residues_resolved"] = len(aa)
    rec["n_gaps"] = (max(nums) - min(nums) + 1) - len(set(nums))

    # --- numbering offset vs P10635 ---
    # For each resolved residue, is the amino acid at that number the same as
    # P10635 position number? If yes for (nearly) all, the offset is zero.
    agree = 0
    checked = 0
    disagreements = []
    for r in aa:
        n = r.id[1]
        if 1 <= n <= len(ref_seq):
            checked += 1
            got = three_to_one(r.resname)
            want = ref_seq[n - 1]
            if got == want:
                agree += 1
            elif len(disagreements) < 20:
                disagreements.append({"res_num": n, "pdb": got, "p10635": want})
    rec["numbering_checked"] = checked
    rec["numbering_agree"] = agree
    rec["numbering_agreement_pct"] = round(100 * agree / checked, 2) if checked else None
    rec["numbering_disagreements_first20"] = disagreements
    rec["offset_vs_p10635"] = 0 if checked and agree / checked > 0.98 else "NON-ZERO -- investigate"

    # --- key residues present and correct? ---
    resmap = {r.id[1]: r for r in aa}
    key = {}
    for num, (expect, role) in KEY_RESIDUES.items():
        r = resmap.get(num)
        key[num] = {
            "role": role,
            "expected": expect,
            "found": r.resname if r else None,
            "present": r is not None,
            "matches": (r.resname == expect) if r else False,
        }
    rec["key_residues"] = key

    # --- heteroatoms: heme and ligands ---
    hets = {}
    heme_fe = None
    for c in model:
        for r in c.get_residues():
            if r.id[0] != " ":
                hets[r.resname] = hets.get(r.resname, 0) + 1
                if r.resname == "HEM" and heme_fe is None:
                    for atom in r:
                        if atom.element == "FE" or atom.name.strip() == "FE":
                            heme_fe = [round(float(x), 3) for x in atom.coord]
    rec["heteroatoms"] = {k: v for k, v in sorted(hets.items()) if k != "HOH"}
    rec["waters"] = hets.get("HOH", 0)
    rec["heme_fe_coord"] = heme_fe

    # --- distance from heme Fe to C443 SG (the axial bond, should be ~2.3 A) ---
    if heme_fe is not None and 443 in resmap:
        import numpy as np

        r443 = resmap[443]
        if "SG" in r443:
            d = float(np.linalg.norm(np.array(heme_fe) - r443["SG"].coord))
            rec["fe_to_c443_sg_angstrom"] = round(d, 3)

    return rec


def main() -> int:
    print("Loading UniProt P10635 reference sequence")
    ref_seq = load_p10635()
    print(f"  length {len(ref_seq)} aa  (expected 497)")
    if len(ref_seq) != 497:
        print("  !! unexpected reference length -- stopping")
        return 2

    print("\nDownloading crystal structures")
    paths = {pid: download_pdb(pid) for pid in PDB_IDS}

    results = []
    for pid in PDB_IDS:
        print(f"\n=== {pid} ===")
        rec = analyse(pid, paths[pid], ref_seq)
        results.append(rec)

        print(f"  sha256       {rec['sha256']}")
        print(f"  title        {rec['name'][:70]}")
        print(f"  resolution   {rec['resolution']} A")
        print(f"  chains       {rec['chain_ids']} (using {rec['chain_used']})")
        print(
            f"  coverage     residues {rec['first_residue']}-{rec['last_residue']}, "
            f"{rec['n_residues_resolved']} resolved, {rec['n_gaps']} missing"
        )
        print(
            f"  numbering    {rec['numbering_agreement_pct']}% agreement with P10635 "
            f"({rec['numbering_agree']}/{rec['numbering_checked']}) "
            f"-> offset {rec['offset_vs_p10635']}"
        )
        if rec["numbering_disagreements_first20"]:
            print(f"               disagreements: {rec['numbering_disagreements_first20']}")
        print(f"  ligands      {rec['heteroatoms']}  (+{rec['waters']} waters)")
        print(f"  heme Fe      {rec['heme_fe_coord']}")
        if "fe_to_c443_sg_angstrom" in rec:
            print(f"  Fe-C443(SG)  {rec['fe_to_c443_sg_angstrom']} A  (axial bond, expect ~2.3)")

        missing = [n for n, k in rec["key_residues"].items() if not k["present"]]
        wrong = [
            f"{n}: expected {k['expected']}, found {k['found']}"
            for n, k in rec["key_residues"].items()
            if k["present"] and not k["matches"]
        ]
        print(f"  key residues {len(KEY_RESIDUES) - len(missing)}/{len(KEY_RESIDUES)} present")
        if missing:
            print(f"               not resolved: {sorted(missing)}")
        if wrong:
            for w in wrong:
                print(f"               !! {w}")

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_JSON, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nWrote {OUT_JSON}")

    # --- explicit checkpoint statements ---
    print("\n--- CHECKPOINT 0.5 ---")
    r2f9q = next(r for r in results if r["pdb_id"] == "2F9Q")
    c443 = r2f9q["key_residues"][443]
    print(f"2F9Q residue 443: {c443['found']}  (expected CYS) -> "
          f"{'CONFIRMED' if c443['matches'] else 'FAILED'}")
    print(f"All three structures downloaded and checksummed: "
          f"{'yes' if len(results) == 3 else 'no'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
