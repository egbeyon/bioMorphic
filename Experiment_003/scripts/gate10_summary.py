"""
Experiment 003 — Gate 10: multiplicity correction and the final verdict.
(WALKTHROUGH.md Step 6.7)

AD-14: this runs LAST, after Arm 2 and Arm 3, because it consumes every
confirmatory p-value they produce.

Gate 10 applies Benjamini-Hochberg at q = 0.05 across the SIX pre-specified
confirmatory tests, with the denominator FIXED at six. A test that could not be
computed is recorded as not available and the denominator does not shrink, so
failing to run a test cannot make the others easier to pass.

A gate is confirmatory only if it clears BOTH its own p < 0.01 AND BH.

Gate 4's p-value is read automatically from results/arm1_strain_003.json, which
the Arm 1 CPU notebook (notebooks/kaggle_arm1_strain.ipynb) writes. --gate4-p
overrides it only if you have a reason to.

Usage
  python scripts/gate10_summary.py
  python scripts/gate10_summary.py --gate4-p 0.42    # override Arm 1's F-test
"""

from __future__ import annotations

import argparse
import json

import numpy as np

import bm_common as bm

OUT_JSON = bm.RESULTS / "gate10_summary_003.json"
OUT_MD = bm.RESULTS / "gate10_summary_003.md"

# PRE-REGISTRATION.md Gate 10: exactly these six, named before any was run.
N_PRESPECIFIED = 6
OWN_THRESHOLD = 0.01
BH_Q = 0.05


def bh_fixed_denominator(pvals: dict, n_total: int) -> dict:
    """Benjamini-Hochberg with a denominator that does not shrink.

    Standard BH divides by the number of tests performed. Here the denominator
    is the number of tests PRE-SPECIFIED, so an uncomputed test cannot lower
    the bar for the rest.
    """
    usable = {k: v for k, v in pvals.items() if v is not None and not np.isnan(v)}
    ranked = sorted(usable.items(), key=lambda kv: kv[1])
    out, running = {}, 1.0
    for rank in range(len(ranked), 0, -1):
        name, p = ranked[rank - 1]
        running = min(running, p * n_total / rank)
        out[name] = running
    return out


def load(path, label):
    if not path.exists():
        print(f"  MISSING  {label}: {path}")
        return None
    d = json.loads(path.read_text(encoding="utf-8"))
    print(f"  loaded   {label}  (smoke={d.get('smoke')})")
    return d


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gate4-p", type=float, default=None,
                    help="Override Gate 4's p-value. Normally omitted: it is "
                         "read from results/arm1_strain_003.json.")
    args = ap.parse_args()

    print("Loading arm results")
    a1 = load(bm.RESULTS / "arm1_strain_003.json", "Arm 1 (Parts 1/2/5)")
    a2 = load(bm.RESULTS / "arm2_ancestry_003.json", "Arm 2")
    a3 = load(bm.RESULTS / "arm3_mechanism_003.json", "Arm 3")
    if a2 is None and a3 is None:
        raise SystemExit("Nothing to summarise. Run the arm scripts first.")

    smoke = bool((a1 or {}).get("smoke") or (a2 or {}).get("smoke")
                 or (a3 or {}).get("smoke"))
    if smoke:
        print(bm.SMOKE_BANNER)

    p1 = (a1 or {}).get("pvalues_for_gate10", {})
    p2 = (a2 or {}).get("pvalues_for_gate10", {})
    p3 = (a3 or {}).get("pvalues_for_gate10", {})

    # Gate 4 comes from Arm 1's results file. An explicit --gate4-p wins, but
    # say so, so a hand-typed number can never be mistaken for a computed one.
    gate4_p = p1.get("gate4_arm1_ftest")
    if args.gate4_p is not None:
        if gate4_p is not None and args.gate4_p != gate4_p:
            print(f"  NOTE: --gate4-p {args.gate4_p} OVERRIDES the "
                  f"{gate4_p} in arm1_strain_003.json")
        gate4_p = args.gate4_p
        gate4_source = "--gate4-p (manual override)"
    elif gate4_p is not None:
        gate4_source = "results/arm1_strain_003.json"
    else:
        gate4_source = "not available (Arm 1 Parts 1/2/5 not run)"
    print(f"  Gate 4 p-value: {gate4_p}  [{gate4_source}]")

    # PRE-REGISTRATION.md section 4: Gate 7W "enters Gate 10 in Gate 7's place
    # if Gate 7 cannot be computed, and the denominator stays at six either
    # way." Gate 7 is the CYP2D6 transfer; 7W is the within-CYP2C9 fallback.
    # Exactly ONE of them occupies the mechanism slot -- never both.
    p7 = p3.get("gate7_mechanism")
    if p7 is None:
        p7 = p3.get("gate7w_within_cyp2c9")
        slot = "Gate 7W mechanism (within CYP2C9)"
    else:
        slot = "Gate 7  mechanism (CYP2D6)"

    tests = {
        "Gate 4  Arm 1 nested F-test": gate4_p,
        "Gate 5  annotation ~ ancestry": p2.get("gate5_annotation"),
        "Gate 6  AlphaMissense error": p2.get("gate6_alphamissense"),
        "Gate 6  ESM-2 error": p2.get("gate6_esm2"),
        slot: p7,
        "Gate 9  evidence depth": p2.get("gate9_evidence"),
    }
    print(f"  mechanism slot: {slot}")
    assert len(tests) == N_PRESPECIFIED, "the pre-specified set is six"

    qs = bh_fixed_denominator(tests, N_PRESPECIFIED)

    print()
    print("=" * 78)
    print(f"GATE 10 -- BH q={BH_Q} over {N_PRESPECIFIED} pre-specified tests "
          f"(denominator fixed)")
    print("=" * 78)
    rows = []
    for name, p in tests.items():
        if p is None or (isinstance(p, float) and np.isnan(p)):
            print(f"  {name:<32}      not computed   (denominator still "
                  f"{N_PRESPECIFIED})")
            rows.append({"test": name, "p": None, "q": None,
                         "own": False, "bh": False, "confirmatory": False})
            continue
        q = qs[name]
        own, bh = p < OWN_THRESHOLD, q < BH_Q
        conf = own and bh
        print(f"  {name:<32} p={p:<10.4g} q={q:<10.4g} "
              f"own={'Y' if own else 'n'} BH={'Y' if bh else 'n'}  "
              f"{'CONFIRMATORY' if conf else '-'}")
        rows.append({"test": name, "p": float(p), "q": float(q),
                     "own": bool(own), "bh": bool(bh), "confirmatory": bool(conf)})

    conf = {r["test"]: r["confirmatory"] for r in rows}

    def fired(key):
        return any(v for k, v in conf.items() if k.startswith(key))

    g5 = fired("Gate 5")
    g6 = fired("Gate 6")
    g7 = fired("Gate 7")      # matches 'Gate 7 ' and 'Gate 7W' alike
    g9 = fired("Gate 9")

    # PRE-REGISTRATION.md §8.
    if g6 and (g5 or g9):
        verdict, label = "D", "Inherited bias"
        gloss = ("Predictors are less reliable for population-specific alleles "
                 "because the clinical evidence base is thinner there. The "
                 "remedy is laboratory characterisation, not better models.")
    elif g6 and not (g5 or g9):
        verdict, label = "E", "Model bias"
        gloss = ("Models are worse on population-specific alleles even where "
                 "the evidence base is equally good.")
    elif g7 and not (g5 or g6 or g9):
        verdict, label = "F", "Mechanism without disparity"
        if slot.startswith("Gate 7W"):
            # Gate 8 failed, so the mechanism was established in CYP2C9 ONLY.
            # Saying "extended to CYP2D6" here would contradict the caveats.
            gloss = ("The abundance-detector account is CONFIRMED IN CYP2C9: "
                     "AF2-derived prediction misses activity-type variants "
                     "significantly more often than abundance-type ones. It is "
                     "NOT extended to CYP2D6 -- Gate 8 failed, so that step is "
                     "HYPOTHESIS ONLY. It does not fall unevenly across "
                     "ancestry.")
        else:
            gloss = ("The abundance-detector account is confirmed and extended "
                     "to CYP2D6, but does not fall unevenly across ancestry.")
    elif not (g5 or g6 or g7 or g9):
        verdict, label = "G", "No structure in any axis"
        gloss = ("At n=143/77 this is a GENUINE null, not an underpowered one. "
                 "Report as such, noting that the marginals disclosed in "
                 "PRE-REGISTRATION.md section 4 already pointed this way.")
    else:
        verdict, label = "outside the table", "Reported as stated in section 8"
        gloss = ("Evidence-base bias without demonstrated downstream model "
                 "harm: a finding about the record, not about the models.")

    print()
    print("=" * 78)
    print(f"VERDICT {verdict} -- {label}")
    print("=" * 78)
    print(f"  Gate 5 {'FIRED' if g5 else 'did not fire':<13} "
          f"Gate 6 {'FIRED' if g6 else 'did not fire'}")
    print(f"  Gate 7 {'FIRED' if g7 else 'did not fire':<13} "
          f"Gate 9 {'FIRED' if g9 else 'did not fire'}")
    print(f"\n  {gloss}")

    # Arm 1 has its own verdict (A/B/C), on a different question from D-G.
    # Report it beside them rather than folding it in.
    if a1:
        print()
        print("-" * 78)
        print(f"ARM 1 VERDICT {a1.get('verdict')} -- {a1.get('verdict_label')}")
        print("-" * 78)
        print(f"  {a1.get('verdict_detail', '')}")
        gg = lambda k, f="passes": (a1.get(k) or {}).get(f)
        print(f"  Gate 1 {'PASSES' if gg('gate1') else 'does not pass':<14} "
              f"Gate 2 {'PASSES' if gg('gate2') else 'FAILS'}")
        print(f"  Gate 3 {'computed' if gg('gate3', 'computed') else 'not computed':<14} "
              f"Gate 4 p={gate4_p}")
    else:
        print()
        print("  Arm 1 (Parts 1/2/5) has not been run: no arm1_strain_003.json.")
        print("  Run notebooks/kaggle_arm1_strain.ipynb. Gate 4 is recorded as "
              "not computed and the denominator stays at six.")

    # Mandatory caveats that must travel with the verdict.
    notes = []
    if a1 is None:
        notes.append("Arm 1 Parts 1/2/5 were not run, so Gate 4 could not be "
                     "computed. No Arm 1 verdict (A, B or C) is claimed.")
    else:
        notes.extend(a1.get("mandatory_caveats", []))
    if a2 and a2.get("gate5", {}).get("study_effort_only"):
        notes.append("Gate 5 was significant RAW but null ADJUSTED: report as "
                     "'study effort, not ancestry', NOT as a disparity.")
    if a2 and a2.get("gate5", {}).get("uninformative_collinear"):
        notes.append("Gate 5's index is collinear with its covariates: report "
                     "as UNINFORMATIVE, which is not the same as null.")
    if a2 and not a2.get("gate6", {}).get("esm_available"):
        notes.append("ESM-2 scores absent, so Gate 6 could not fire. Verdicts "
                     "D and E are unavailable until it is run.")
    if a2 and a2.get("gate6", {}).get("one_model_only"):
        notes.append("Only one predictor was significant: MODEL-SPECIFIC, do "
                     "not generalise to 'AF2-derived predictors'.")
    if a3 and not a3.get("gate8", {}).get("passes", True):
        notes.append(f"Gate 8 FAILED (coverage "
                     f"{a3['gate8'].get('coverage', 0):.1%}): Arm 3 makes no "
                     "CYP2D6 claim; the CYP2D6 extension is HYPOTHESIS ONLY.")
    if a3 and not a3.get("validation", {}).get("passed", True):
        notes.append("Arm 3's internal validation FAILED: no CYP2D6 mechanism "
                     "claim, whatever the p-value. Validation OVERRIDES.")
    if a3 and a3.get("gate7", {}).get("computed") and not a3["gate7"].get("cells_ok", True):
        notes.append(f"Gate 7 had a cell below 5 (min "
                     f"{a3['gate7'].get('min_cell')}): report DESCRIPTIVELY "
                     "with counts, not via the p-value.")
    if a3 and not a3.get("arm4_trigger", {}).get("fires", False):
        notes.append("Arm 4 trigger did not fire: Part 8 is NOT run, and the "
                     "report must state which condition failed, with numbers.")
    if notes:
        print("\n  MANDATORY CAVEATS -- these travel with the verdict:")
        for n in notes:
            print(f"    - {n}")

    summary = {"smoke": smoke, "n_prespecified": N_PRESPECIFIED,
               "own_threshold": OWN_THRESHOLD, "bh_q": BH_Q,
               "gate4_source": gate4_source,
               "arm1": ({"verdict": a1.get("verdict"),
                         "verdict_label": a1.get("verdict_label"),
                         "verdict_detail": a1.get("verdict_detail"),
                         "gate1_passes": (a1.get("gate1") or {}).get("passes"),
                         "gate2_passes": (a1.get("gate2") or {}).get("passes"),
                         "gate3_computed": (a1.get("gate3") or {}).get("computed"),
                         "gate4_p": gate4_p} if a1 else None),
               "tests": rows,
               "gates_fired": {"gate5": g5, "gate6": g6, "gate7": g7, "gate9": g9},
               "verdict": verdict, "verdict_label": label, "gloss": gloss,
               "mandatory_caveats": notes}
    bm.write_json(OUT_JSON, summary)

    md = ["# Gate 10 summary — Experiment 003\n"]
    if smoke:
        md.append("> **SMOKE RUN — outcome labels were permuted. "
                  "Every number here is meaningless.**\n")
    md.append(f"BH q = {BH_Q} across {N_PRESPECIFIED} pre-specified tests, "
              f"denominator fixed.\n")
    md.append("| Test | p | q | p<0.01 | BH | Confirmatory |")
    md.append("|---|---|---|---|---|---|")
    for r in rows:
        if r["p"] is None:
            md.append(f"| {r['test']} | not computed | — | — | — | no |")
        else:
            md.append(f"| {r['test']} | {r['p']:.4g} | {r['q']:.4g} | "
                      f"{'yes' if r['own'] else 'no'} | "
                      f"{'yes' if r['bh'] else 'no'} | "
                      f"{'**yes**' if r['confirmatory'] else 'no'} |")
    if a1:
        md.append(f"\n## Arm 1 verdict {a1.get('verdict')} — "
                  f"{a1.get('verdict_label')}\n\n"
                  f"{a1.get('verdict_detail', '')}\n")
    md.append(f"\n## Arms 2–4 verdict {verdict} — {label}\n\n{gloss}\n")
    if notes:
        md.append("## Mandatory caveats\n")
        md += [f"- {n}" for n in notes]
    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"wrote {OUT_MD}")

    if smoke:
        print(bm.SMOKE_BANNER)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
