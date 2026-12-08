"""
Experiment 003 — Step 0.1
Verify that the Experiment 002 result artefacts are present and intact.

Checks, per allele zip:
  1. the file exists
  2. SHA256 of the zip (recorded as the Experiment 003 baseline)
  3. the zip contains exactly 5 unrelaxed rank_001..rank_005 PDB files
  4. the .a3m is present, its sequence count (MSA depth) and the SHA256 of the
     folded query sequence read back out of the a3m  -- this is the number
     Experiment 002's run log recorded, so it is a real cross-check
  5. use_templates is False in the run log inside the zip

Usage:  python scripts/step0_1_verify_exp002.py
"""

import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

EXP002_ZIPS = Path(__file__).resolve().parents[3] / "02" / "data" / "zips"
OUT = Path(__file__).resolve().parents[2] / "data" / "exp002_artefact_check_003.json"

# Experiment 002 data/run_log.md, "Per-run verification" table.
# These are sha256[:12] of the folded query sequence as read back from the .a3m.
EXPECTED_FOLDED_SHA12 = {
    "cyp2d6_star1": "14269a668e47",
    "cyp2d6_star2": "3ed6c828c947",
    "cyp2d6_star17": "f6a0ec572c64",
    "cyp2d6_star29": "81ce7a4ec1ff",
    "cyp2d6_star10": "c6c2e81991ca",
    "cyp2d6_breakit": "3ad3cf01c7aa",
}

# Experiment 002 data/run_log.md, "Runs" table.
EXPECTED_MSA_DEPTH = {
    "cyp2d6_star1": 15124,
    "cyp2d6_star2": 15592,
    "cyp2d6_star17": 15582,
    "cyp2d6_star29": 15253,
    "cyp2d6_star10": 15273,
    "cyp2d6_breakit": 14866,
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def first_a3m_query(a3m_text: str):
    """Return (query_sequence, n_sequences) from a ColabFold .a3m.

    ColabFold a3m files begin with a '#' header line giving lengths/cardinality,
    then '>' records. The first record is the query itself.
    """
    lines = [ln.rstrip("\n") for ln in a3m_text.splitlines()]
    n_seqs = sum(1 for ln in lines if ln.startswith(">"))

    query = None
    seen_header = False
    buf = []
    for ln in lines:
        if ln.startswith("#"):
            continue
        if ln.startswith(">"):
            if seen_header:
                break
            seen_header = True
            continue
        if seen_header:
            buf.append(ln.strip())
    if buf:
        query = "".join(buf)
    return query, n_seqs


def check_zip(zip_path: Path) -> dict:
    name = zip_path.name.replace(".result.zip", "")
    rec = {"jobname": name, "zip": str(zip_path), "problems": []}

    if not zip_path.exists():
        rec["problems"].append("FILE MISSING")
        return rec

    rec["size_bytes"] = zip_path.stat().st_size
    rec["sha256_zip"] = sha256_file(zip_path)

    with zipfile.ZipFile(zip_path) as zf:
        names = zf.namelist()

        # --- 5 unrelaxed ranked models ---
        unrelaxed = sorted(
            n for n in names if n.endswith(".pdb") and "unrelaxed" in n
        )
        rec["n_unrelaxed_pdb"] = len(unrelaxed)
        rec["unrelaxed_pdb"] = [Path(n).name for n in unrelaxed]
        if len(unrelaxed) != 5:
            rec["problems"].append(
                f"expected 5 unrelaxed PDB files, found {len(unrelaxed)}"
            )
        ranks = sorted(
            {m.group(1) for n in unrelaxed if (m := re.search(r"rank_(\d+)", n))}
        )
        rec["ranks_present"] = ranks
        if ranks != ["001", "002", "003", "004", "005"]:
            rec["problems"].append(f"rank set is {ranks}, expected 001..005")

        # --- a3m: MSA depth and the sequence actually folded ---
        a3m = [n for n in names if n.endswith(".a3m")]
        rec["a3m_files"] = [Path(n).name for n in a3m]
        if not a3m:
            rec["problems"].append("no .a3m in zip -- cannot verify folded sequence")
        else:
            text = zf.read(a3m[0]).decode("utf-8", errors="replace")
            query, n_seqs = first_a3m_query(text)
            rec["msa_depth_a3m"] = n_seqs
            if query:
                rec["query_len"] = len(query)
                folded_sha = hashlib.sha256(query.encode()).hexdigest()
                rec["sha256_folded_seq"] = folded_sha
                rec["sha256_folded_seq_12"] = folded_sha[:12]
                exp = EXPECTED_FOLDED_SHA12.get(name)
                rec["expected_folded_sha12"] = exp
                rec["folded_seq_matches_exp002"] = (folded_sha[:12] == exp)
                if exp and folded_sha[:12] != exp:
                    rec["problems"].append(
                        f"folded-sequence sha mismatch: got {folded_sha[:12]}, "
                        f"run log says {exp}"
                    )
            else:
                rec["problems"].append("could not parse query sequence from a3m")

            exp_depth = EXPECTED_MSA_DEPTH.get(name)
            rec["expected_msa_depth"] = exp_depth
            rec["msa_depth_matches_exp002"] = (n_seqs == exp_depth)
            if exp_depth and n_seqs != exp_depth:
                rec["problems"].append(
                    f"MSA depth {n_seqs} != run log value {exp_depth}"
                )

        # --- settings: read config.json, the authoritative record ---
        # The ColabFold progress log holds only per-recycle pLDDT lines and does
        # not state the settings. config.json does, so verify against that.
        if "config.json" not in names:
            rec["problems"].append("no config.json in zip -- settings unverifiable")
        else:
            cfg = json.loads(zf.read("config.json"))
            rec["config"] = cfg

            rec["use_templates"] = cfg.get("use_templates")
            if cfg.get("use_templates") is not False:
                rec["problems"].append(
                    f"use_templates is {cfg.get('use_templates')!r}, must be False "
                    "-- every solved CYP2D6 structure is wild-type, so templates "
                    "would let AlphaFold copy the WT fold onto the variants"
                )

            # Settings fixed before Experiment 002 run 1 (02/data/run_log.md).
            expected_cfg = {
                "version": "1.6.3",
                "commit": "eb061aa6706959fdffe15e86d27ca08083d6ed8d",
                "model_type": "alphafold2_ptm",
                "msa_mode": "mmseqs2_uniref_env",
                "pair_mode": "unpaired_paired",
                "num_recycles": 3,
                "recycle_early_stop_tolerance": 0.0,
                "max_seq": 512,
                "max_extra_seq": 1024,
                "num_seeds": 1,
                "use_dropout": False,
                "num_relax": 0,
                "random_seed": 0,
                "num_models": 5,
            }
            mismatches = {
                k: {"expected": v, "actual": cfg.get(k)}
                for k, v in expected_cfg.items()
                if cfg.get(k) != v
            }
            rec["config_mismatches"] = mismatches
            rec["config_matches_exp002"] = not mismatches
            for k, mm in mismatches.items():
                rec["problems"].append(
                    f"setting {k}: got {mm['actual']!r}, run log says "
                    f"{mm['expected']!r}"
                )

    rec["ok"] = not rec["problems"]
    return rec


def main() -> int:
    if not EXP002_ZIPS.is_dir():
        print(f"Experiment 002 zip directory not found: {EXP002_ZIPS}")
        return 2

    jobnames = [
        "cyp2d6_star1",
        "cyp2d6_star2",
        "cyp2d6_star17",
        "cyp2d6_star29",
        "cyp2d6_star10",
        "cyp2d6_breakit",
    ]

    results = []
    for job in jobnames:
        rec = check_zip(EXP002_ZIPS / f"{job}.result.zip")
        results.append(rec)

        status = "OK " if rec["ok"] else "FAIL"
        print(f"[{status}] {job}")
        print(f"        sha256(zip)   {rec.get('sha256_zip', '-')}")
        print(
            f"        models        {rec.get('n_unrelaxed_pdb', '-')} unrelaxed, "
            f"ranks {rec.get('ranks_present', '-')}"
        )
        print(
            f"        MSA depth     {rec.get('msa_depth_a3m', '-')} "
            f"(run log: {rec.get('expected_msa_depth', '-')})"
        )
        print(
            f"        folded seq    {rec.get('sha256_folded_seq_12', '-')} "
            f"(run log: {rec.get('expected_folded_sha12', '-')}) "
            f"len={rec.get('query_len', '-')}"
        )
        print(f"        use_templates {rec.get('use_templates', 'not stated')}")
        print(
            f"        settings      {'match Exp 002 run log' if rec.get('config_matches_exp002') else 'MISMATCH'}"
            f"  (ColabFold {rec.get('config', {}).get('version', '-')}"
            f" {str(rec.get('config', {}).get('commit', '-'))[:8]})"
        )
        for p in rec["problems"]:
            print(f"        !! {p}")
        print()

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Wrote {OUT}")

    n_ok = sum(1 for r in results if r["ok"])
    print(f"\nCHECKPOINT 0.1: {n_ok}/{len(results)} artefacts verified.")
    return 0 if n_ok == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
