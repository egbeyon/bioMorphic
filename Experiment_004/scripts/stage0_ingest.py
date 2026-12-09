"""
Experiment 004 — Stage 0: parallel ingest, cohort build, and sizing.

Runs BEFORE the pre-registration is written, and its output is what the
pre-registration quotes. The point, inherited from Experiment 003, is that
every sample size in the contract is a MEASURED FACT and not a hope.

What it does
  * fetches all genes in config/genes_004.json concurrently (one thread each)
  * reconstructs each allele's protein-level change set from CPIC
    allele_definition x allele_location_value x sequence_location, using the
    disambiguating resolver in bm004_common (see that module's header)
  * attaches CPIC clinical function, evidence strength, citation count
  * attaches subject-count-weighted biogeographic allele frequencies from
    population_frequency_view
  * writes the cohort plus a sizing report that states, per gene and per
    ancestry group, exactly how much statistical power exists

Deliberate change from Experiment 003
  Exp 003 aggregated raw per-study frequency rows with max(), which biases
  every frequency upward toward the single most extreme study. Stage 0 uses
  CPIC's own `population_frequency_view.freq_weighted_avg`, which is weighted
  by subject count, and carries `subjectcount` through so that sampling
  precision is available to the analysis. This is a correction, not a
  preference.

No PharmVar archive is required. Experiment 003 needed a manually downloaded
ZIP; the CPIC API carries protein-level consequences directly, so all genes are
ingested programmatically and the run is reproducible from a clean checkout.

Usage
  python scripts/stage0_ingest.py
  python scripts/stage0_ingest.py --gene CYP2D6      # one gene, for debugging
"""

from __future__ import annotations

import argparse
import collections
import concurrent.futures
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bm004_common as bm


# ---------------------------------------------------------------- per gene
def ingest_gene(cfg: dict, gene: dict) -> dict:
    """Everything Experiment 004 needs about one gene. Thread-safe."""
    g = gene["symbol"]
    t0 = time.time()

    alleles = bm.cpic_get(
        cfg, f"allele?genesymbol=eq.{g}"
        "&select=id,name,clinicalfunctionalstatus,activityvalue,strength,citations")
    defs = bm.cpic_get(
        cfg, f"allele_definition?genesymbol=eq.{g}"
        "&select=id,name,matchesreferencesequence,structuralvariation")
    locs = bm.cpic_get(cfg, f"sequence_location?genesymbol=eq.{g}&limit=20000")
    freqs = bm.cpic_get(
        cfg, f"population_frequency_view?genesymbol=eq.{g}"
        "&select=name,population_group,subjectcount,freq_weighted_avg,freq_avg")

    loc_by_id = {L["id"]: L for L in locs}
    alv = bm.cpic_get_in(
        cfg, "allele_location_value", "alleledefinitionid",
        [d["id"] for d in defs],
        "alleledefinitionid,locationid,variantallele") if defs else []

    # ---- reconstruct each allele definition's change set
    by_def = collections.defaultdict(list)
    for v in alv:
        by_def[v["alleledefinitionid"]].append(v)

    ref_def_ids = {d["id"] for d in defs if d.get("matchesreferencesequence")}
    unresolved_notes = []
    mnv_notes = []
    defn = {}
    for d in defs:
        is_ref = d["id"] in ref_def_ids
        changes, classes = [], collections.Counter()
        has_cyp2d6_1662_alt = False
        if not is_ref:
            for v in by_def.get(d["id"], []):
                loc = loc_by_id.get(v["locationid"])
                if loc is None:
                    continue
                cls, wt, pos, mut, note = bm.resolve_change(
                    loc, v["variantallele"], gene=g)
                if cls == "reference":
                    continue
                if g == "CYP2D6" and loc.get("name") == "1662G>C":
                    va_u = str(v.get("variantallele") or "").strip().upper()
                    if va_u == "G":
                        has_cyp2d6_1662_alt = True
                classes[cls] += 1
                if cls == "unresolved":
                    unresolved_notes.append({
                        "allele": d["name"], "locationid": v["locationid"],
                        "proteinlocation": loc.get("proteinlocation"),
                        "variantallele": v["variantallele"], "note": note,
                    })
                if cls == "missense":
                    changes.append({"sub": bm.fmt_sub(wt, pos, mut),
                                    "wt": wt, "pos": pos, "mut": mut})
            # Dinucleotide MNV correction (verified against PharmVar v6.2.30 in
            # Exp 003): CYP2D6 codon 136 carries 1660G>A (p.V136M) + 1662G>C
            # (p.V136V) together on *29 and related alleles -> GTG->ATC = p.V136I.
            if g == "CYP2D6" and has_cyp2d6_1662_alt:
                for ch in changes:
                    if ch["sub"] == "V136M":
                        ch["mut"] = "I"
                        ch["sub"] = "V136I"
                        mnv_notes.append({
                            "allele": d["name"],
                            "from": "V136M", "to": "V136I",
                            "reason": "codon-136 dinucleotide MNV (1660G>A + 1662G>C -> GTG>ATC)",
                        })
        subs = sorted({c["sub"] for c in changes})
        n_other = sum(classes[k] for k in bm.NON_MISSENSE_CLASSES)
        defn[d["name"]] = {
            "definition_id": d["id"],
            "is_reference": is_ref,
            "structural_variation": bool(d.get("structuralvariation")),
            "missense": subs,
            "n_missense": len(subs),
            "class_counts": dict(classes),
            "n_non_missense_changes": n_other,
            # STRICT: at least one missense and nothing of any other class.
            "is_missense_only": bool(subs) and n_other == 0
                                and not d.get("structuralvariation"),
            "is_single_missense": len(subs) == 1 and n_other == 0
                                  and not d.get("structuralvariation"),
            "has_unresolved": classes.get("unresolved", 0) > 0,
        }

    # ---- clinical function. interpret_status handles BOTH the CPIC function
    # vocabulary and G6PD's WHO severity classes; see bm004_common.
    func = {}
    for a in alleles:
        st = bm.normalise_strength(a.get("strength"))
        assigned, impaired, severity = bm.interpret_status(
            a.get("clinicalfunctionalstatus"))
        func[a["name"]] = {
            "cpic_allele_id": a["id"],
            "cpic_status": a.get("clinicalfunctionalstatus"),
            "cpic_activity": a.get("activityvalue"),
            "function_assigned": assigned,
            "impaired": impaired,
            "severity": severity,
            "cpic_strength": st,
            "cpic_strength_raw": a.get("strength"),
            "cpic_strength_ordinal": bm.STRENGTH_ORDINAL.get(st),
            "cpic_n_citations": len(a.get("citations") or []),
        }

    # ---- frequencies, by the nine real biogeographic groups
    GR = set(bm.groups(cfg))
    by_group = collections.defaultdict(dict)       # group -> {allele: f}
    subj = collections.defaultdict(dict)
    dropped_groups = collections.Counter()
    for r in freqs:
        grp = r.get("population_group")
        if grp not in GR:
            dropped_groups[str(grp)] += 1
            continue
        val = r.get("freq_weighted_avg")
        if val is None:
            val = r.get("freq_avg")
        if val is None:
            continue
        by_group[grp][r["name"]] = float(val)
        subj[r["name"]][grp] = int(r.get("subjectcount") or 0)

    # Normalise each gene x group cell to a probability distribution over
    # alleles, by the pre-registered asymmetric rule in bm004_common.
    freq = collections.defaultdict(dict)
    norm_diag = {}
    for grp, cell in by_group.items():
        normed, diag = bm.normalise_cell(cell)
        norm_diag[grp] = diag
        for name, f in normed.items():
            freq[name][grp] = f

    # ---- assemble
    cohort = {}
    for name in set(defn) | set(func) | set(freq):
        d = defn.get(name, {})
        fn = func.get(name, {})
        fr = freq.get(name, {})
        total = sum(fr.values())
        cohort[name] = {
            "gene": g,
            "allele": name,
            "ploidy": gene["ploidy"],
            "track": gene["track"],
            **{k: d.get(k) for k in (
                "missense", "n_missense", "class_counts", "n_non_missense_changes",
                "is_missense_only", "is_single_missense", "has_unresolved",
                "is_reference", "structural_variation")},
            **{k: fn.get(k) for k in (
                "cpic_status", "cpic_activity", "cpic_strength",
                "cpic_strength_ordinal", "cpic_n_citations",
                "function_assigned", "impaired", "severity")},
            "ancestry_freq": fr,
            "ancestry_subjects": subj.get(name, {}),
            "total_freq": total,
            "n_groups_with_data": len(fr),
            "has_ancestry_freq": bool(fr),
            "in_definition": name in defn,
            "in_cpic_allele": name in func,
        }
        # An allele present only in the definition tables has no status at all.
        cohort[name]["function_assigned"] = bool(
            cohort[name].get("function_assigned"))

    return {
        "gene": g,
        "uniprot": gene["uniprot"],
        "length_aa": gene["length_aa"],
        "ploidy": gene["ploidy"],
        "track": gene["track"],
        "counts_raw": {
            "cpic_alleles": len(alleles), "allele_definitions": len(defs),
            "sequence_locations": len(locs), "allele_location_values": len(alv),
            "frequency_rows": len(freqs),
        },
        "dropped_population_groups": dict(dropped_groups),
        "frequency_normalisation": norm_diag,
        "unresolved": unresolved_notes,
        "mnv_corrections": mnv_notes,
        "cohort": cohort,
        "seconds": round(time.time() - t0, 1),
    }


# ---------------------------------------------------------------- sizing
def size_report(cfg: dict, genes: dict) -> dict:
    GR = bm.groups(cfg)

    def rows(track=None):
        for gi in genes.values():
            if track and gi["track"] != track:
                continue
            for v in gi["cohort"].values():
                yield v

    def count(pred, track="core"):
        return sum(1 for v in rows(track) if pred(v))

    strict = lambda v: bool(v.get("is_missense_only"))
    has_f = lambda v: v["has_ancestry_freq"]
    assigned = lambda v: v["function_assigned"]

    per_gene = {}
    for gi in genes.values():
        c = list(gi["cohort"].values())
        n_strict_freq = [v for v in c if strict(v) and has_f(v)]
        analysable = [v for v in n_strict_freq if assigned(v)]
        imp = [v for v in analysable if v["impaired"]]
        per_gene[gi["gene"]] = {
            "track": gi["track"],
            "alleles_total": len(c),
            "missense_only": sum(1 for v in c if strict(v)),
            "with_frequency": sum(1 for v in c if has_f(v)),
            "SET_A_strict_with_freq": len(n_strict_freq),
            "SET_B_strict_freq_assigned": len(analysable),
            "SET_B_impaired": len(imp),
            "SET_B_unimpaired": len(analysable) - len(imp),
            "SET_C_strict_freq_unassigned": len(n_strict_freq) - len(analysable),
            "has_unresolved_alleles": sum(1 for v in c if v.get("has_unresolved")),
            "n_unresolved_rows": len(gi["unresolved"]),
            "seconds": gi["seconds"],
        }

    # Per-group power AND the carrier-burden quantities.
    #
    # Gate 3's power is NOT the allele count: it is how many IMPAIRED
    # strict-missense alleles are actually present in a group. Reported here so
    # the pre-registration can set its confirmatory group list from measured
    # power rather than from hope.
    #
    # `unannotated_carrier_mass` is the quantity that turned out to carry the
    # strongest ancestry signal in this cohort: the summed frequency of
    # strict-missense alleles a group's members actually carry that have NO
    # assigned clinical function. Experiment 003 counted such alleles
    # (unweighted) and found no ancestry structure. Weighting them by who
    # carries them is a different question, and the answer is not the same.
    per_group = {}
    for grp in GR:
        n_imp = n_unassigned = 0
        imp_mass = gap_mass = 0.0
        subj_counts = []
        for v in rows("core"):
            if not strict(v):
                continue
            f = (v["ancestry_freq"] or {}).get(grp, 0.0)
            if f <= 0:
                continue
            sc = (v.get("ancestry_subjects") or {}).get(grp)
            if sc:
                subj_counts.append(sc)
            if v["function_assigned"]:
                if v["impaired"]:
                    n_imp += 1
                    imp_mass += f
            else:
                n_unassigned += 1
                gap_mass += f
        denom = imp_mass + gap_mass
        subj_counts.sort()
        per_group[grp] = {
            "impaired_strict_alleles_present": n_imp,
            "impaired_carrier_mass": round(imp_mass, 6),
            "unassigned_strict_alleles_present": n_unassigned,
            "unannotated_carrier_mass": round(gap_mass, 6),
            "unannotated_share_of_actionable_mass": (
                round(gap_mass / denom, 5) if denom > 0 else None),
            "median_subjectcount": (subj_counts[len(subj_counts) // 2]
                                    if subj_counts else None),
            "eligible_for_confirmatory":
                n_imp >= bm.MIN_IMPAIRED_ALLELES_FOR_CONFIRMATORY,
        }

    status = collections.Counter(str(v["cpic_status"]) for v in rows("core"))
    status_strict = collections.Counter(
        str(v["cpic_status"]) for v in rows("core") if strict(v))

    return {
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "pooled_core_autosomal": {
            "alleles_total": count(lambda v: True),
            "missense_only": count(strict),
            "SET_A_strict_with_freq": count(lambda v: strict(v) and has_f(v)),
            "SET_B_strict_freq_assigned": count(
                lambda v: strict(v) and has_f(v) and assigned(v)),
            "SET_B_impaired": count(
                lambda v: strict(v) and has_f(v) and assigned(v) and v["impaired"]),
            "SET_C_strict_freq_unassigned": count(
                lambda v: strict(v) and has_f(v) and not assigned(v)),
        },
        "per_gene": per_gene,
        "per_biogeographic_group_core": per_group,
        "cpic_status_counts_core": dict(status.most_common()),
        "cpic_status_counts_core_strict_missense": dict(status_strict.most_common()),
    }


def write_markdown(path: Path, cfg: dict, sizes: dict, genes: dict) -> None:
    L = []
    L.append("# Experiment 004 — Stage 0 cohort sizing\n")
    L.append(f"**Generated:** {sizes['generated_utc']}  ")
    L.append("**Source:** CPIC API (live), no PharmVar archive required  ")
    L.append("**Script:** `scripts/stage0_ingest.py`  ")
    L.append("**Machine-readable:** `data/cohort_004.json`\n")
    L.append("> `SET A` = strict missense-only **and** has biogeographic frequency.  ")
    L.append("> `SET B` = `SET A` **and** CPIC has assigned a function (the benchmark set).  ")
    L.append("> `SET C` = `SET A` but function unassigned (the annotation gap, Gate 1's outcome).\n")

    p = sizes["pooled_core_autosomal"]
    L.append("## Pooled core autosomal panel (7 genes; G6PD excluded by design)\n")
    L.append("| Set | n |")
    L.append("|---|---|")
    for k, lab in (("alleles_total", "All alleles"),
                   ("missense_only", "Strict missense-only"),
                   ("SET_A_strict_with_freq", "**SET A**"),
                   ("SET_B_strict_freq_assigned", "**SET B** (benchmark)"),
                   ("SET_B_impaired", "SET B, impaired"),
                   ("SET_C_strict_freq_unassigned", "**SET C** (annotation gap)")):
        L.append(f"| {lab} | {p[k]} |")
    L.append("")

    L.append("## Per gene\n")
    L.append("| Gene | Track | Alleles | Missense-only | SET A | SET B | impaired | SET C | unresolved rows |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for g, d in sizes["per_gene"].items():
        L.append(f"| `{g}` | {d['track']} | {d['alleles_total']} | {d['missense_only']} "
                 f"| {d['SET_A_strict_with_freq']} | {d['SET_B_strict_freq_assigned']} "
                 f"| {d['SET_B_impaired']} | {d['SET_C_strict_freq_unassigned']} "
                 f"| {d['n_unresolved_rows']} |")
    L.append("")

    L.append("## Per biogeographic group (core autosomal, strict missense-only)\n")
    L.append("Power is **not** the allele count. It is how many impaired "
             "strict-missense alleles are actually present in each group. "
             f"Groups with fewer than **{bm.MIN_IMPAIRED_ALLELES_FOR_CONFIRMATORY}** "
             "are reported descriptively and excluded from every confirmatory "
             "comparison, by a rule fixed before any gate ran.\n")
    L.append("| Group | Impaired alleles | Impaired mass | Unannotated alleles "
             "| Unannotated mass | Unannotated share | Median subjects | Confirmatory |")
    L.append("|---|---|---|---|---|---|---|---|")
    for grp, d in sizes["per_biogeographic_group_core"].items():
        sh = d["unannotated_share_of_actionable_mass"]
        L.append(f"| {grp} | {d['impaired_strict_alleles_present']} "
                 f"| {d['impaired_carrier_mass']} "
                 f"| {d['unassigned_strict_alleles_present']} "
                 f"| **{d['unannotated_carrier_mass']}** "
                 f"| {('%.1f%%' % (100 * sh)) if sh is not None else 'n/a'} "
                 f"| {d['median_subjectcount'] or 'n/a'} "
                 f"| {'yes' if d['eligible_for_confirmatory'] else 'no'} |")
    L.append("")
    L.append("> **Median subjects** is how many people were genotyped to "
             "produce that group's frequency estimates. It varies by more than "
             "two orders of magnitude across groups, so Gate 3's intervals must "
             "carry the binomial sampling error in each frequency, not treat "
             "the frequencies as known constants.\n")

    L.append("## CPIC function status (core autosomal)\n")
    L.append("| Status | All alleles | Strict missense-only |")
    L.append("|---|---|---|")
    a = sizes["cpic_status_counts_core"]
    b = sizes["cpic_status_counts_core_strict_missense"]
    for k in sorted(set(a) | set(b)):
        L.append(f"| {k} | {a.get(k, 0)} | {b.get(k, 0)} |")
    L.append("")

    tot_unres = sum(len(gi["unresolved"]) for gi in genes.values())
    L.append("## Parser audit\n")
    L.append(f"Multi-allelic rows that could not be disambiguated: **{tot_unres}**. "
             "Every allele touching one is excluded from the strict missense-only "
             "set rather than guessed; see `data/parser_audit_004.json`.\n")

    path.write_text("\n".join(L), encoding="utf-8")
    print(f"wrote {path}")


# ---------------------------------------------------------------- main
def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gene", action="append", help="restrict to this gene")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    cfg = bm.load_config()
    wanted = [g for g in cfg["genes"]
              if not args.gene or g["symbol"] in set(args.gene)]
    if not wanted:
        print("no matching gene in config")
        return 2

    print(f"Stage 0: ingesting {len(wanted)} gene(s) "
          f"on {min(args.workers, len(wanted))} threads ...")
    t0 = time.time()
    genes, errors = {}, {}
    with concurrent.futures.ThreadPoolExecutor(
            max_workers=min(args.workers, len(wanted))) as ex:
        futs = {ex.submit(ingest_gene, cfg, g): g["symbol"] for g in wanted}
        for fut in concurrent.futures.as_completed(futs):
            sym = futs[fut]
            try:
                gi = fut.result()
                genes[sym] = gi
                print(f"  {sym:<9} ok  ({gi['seconds']}s, "
                      f"{len(gi['cohort'])} alleles, "
                      f"{len(gi['unresolved'])} unresolved rows)")
            except Exception as e:
                errors[sym] = f"{type(e).__name__}: {e}"
                print(f"  {sym:<9} FAILED  {errors[sym]}")

    if errors:
        print("\nStage 0 did not complete cleanly. Fix these before "
              "pre-registering:\n  " + "\n  ".join(
                  f"{k}: {v}" for k, v in errors.items()))
        return 1

    # keep config order, not completion order
    genes = {g["symbol"]: genes[g["symbol"]] for g in wanted if g["symbol"] in genes}
    sizes = size_report(cfg, genes)

    bm.DATA.mkdir(parents=True, exist_ok=True)
    bm.write_json(bm.DATA / "cohort_004.json", {
        "experiment": "004",
        "generated_utc": sizes["generated_utc"],
        "cpic_api": cfg["cpic_api"],
        "biogeographic_groups": bm.groups(cfg),
        "config": {k: v for k, v in cfg.items() if k != "genes_by_symbol"},
        "sizes": sizes,
        "genes": {k: {kk: vv for kk, vv in v.items() if kk != "unresolved"}
                  for k, v in genes.items()},
    })
    bm.write_json(bm.DATA / "parser_audit_004.json", {
        "generated_utc": sizes["generated_utc"],
        "rule": "See bm004_common.resolve_change. Unresolved rows exclude the "
                "allele from the strict missense-only set.",
        "per_gene": {k: v["unresolved"] for k, v in genes.items()},
        "mnv_corrections": {k: v["mnv_corrections"] for k, v in genes.items()
                            if v.get("mnv_corrections")},
    })
    write_markdown(bm.DATA / "cohort_004.md", cfg, sizes, genes)

    # ---- console sizing, so the author sees power before writing the contract
    p = sizes["pooled_core_autosomal"]
    print(f"\n=== POOLED CORE AUTOSOMAL (7 genes) ===")
    for k, v in p.items():
        print(f"  {k:<34} {v}")
    print("\n=== PER GENE ===")
    print(f"  {'gene':<9} {'all':>5} {'mis':>5} {'SETA':>5} {'SETB':>5} "
          f"{'imp':>5} {'SETC':>5} {'unres':>6}")
    for g, d in sizes["per_gene"].items():
        print(f"  {g:<9} {d['alleles_total']:>5} {d['missense_only']:>5} "
              f"{d['SET_A_strict_with_freq']:>5} {d['SET_B_strict_freq_assigned']:>5} "
              f"{d['SET_B_impaired']:>5} {d['SET_C_strict_freq_unassigned']:>5} "
              f"{d['n_unresolved_rows']:>6}")
    print("\n=== PER GROUP (core autosomal, strict missense-only) ===")
    print(f"  {'group':<34} {'n_imp':>5} {'imp_mass':>9} {'gap_mass':>9} "
          f"{'gap_share':>9} {'subjects':>9}  conf")
    for grp, d in sizes["per_biogeographic_group_core"].items():
        sh = d["unannotated_share_of_actionable_mass"]
        print(f"  {grp:<34} {d['impaired_strict_alleles_present']:>5} "
              f"{d['impaired_carrier_mass']:>9.4f} "
              f"{d['unannotated_carrier_mass']:>9.4f} "
              f"{(('%.1f%%' % (100*sh)) if sh is not None else 'n/a'):>9} "
              f"{str(d['median_subjectcount'] or 'n/a'):>9}  "
              f"{'Y' if d['eligible_for_confirmatory'] else '-'}")
    print(f"\nStage 0 finished in {time.time() - t0:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
