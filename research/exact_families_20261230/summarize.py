"""Compare K4 with the matched controls and write results/summary.json."""
from __future__ import annotations

import json
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
MODELS = ("STD_vigenere", "STD_beaufort", "KA_vigenere", "KA_beaufort", "G_any_alphabets")


def tails(k4, values):
    n = len(values)
    return {"k4": k4, "min": min(values), "median": median(values), "max": max(values),
            "controls_le_k4": sum(v <= k4 for v in values), "controls_ge_k4": sum(v >= k4 for v in values),
            "lower_tail": round((1 + sum(v <= k4 for v in values)) / (n + 1), 4),
            "upper_tail": round((1 + sum(v >= k4 for v in values)) / (n + 1), 4)}


def blocked(seq):
    """Number of periods 1..26 that stay infeasible with up to three breaks."""
    return sum(v is None for v in seq)


def first_feasible(seq):
    return next((p + 1 for p, v in enumerate(seq) if v is not None), 27)


def main():
    e2 = json.loads((RES / "e2_interrupted.json").read_text())
    e3 = json.loads((RES / "e3_compound.json").read_text())
    e4 = json.loads((RES / "e4_hill.json").read_text())["cells"]
    e5 = json.loads((RES / "e5_autokey.json").read_text())
    ctrl = json.loads((RES / "controls.json").read_text())["cases"]
    families = {"shuffle": [c for c in ctrl if c["name"].startswith("shuffle")],
                "uniform": [c for c in ctrl if c["name"].startswith("uniform")]}
    k4_e2 = e2["min_breaks_by_model"]
    k4_pairs = {m: sum(r["feasible"] for r in rows) for m, rows in e3["pairs"].items()}
    k4_hill = sum(r["feasible"] for r in e4 if r["blocks"])
    out = {"n_per_family": {k: len(v) for k, v in families.items()}, "families": {}}
    for fam, cases in families.items():
        f = {}
        for m in MODELS:
            f[f"e2_{m}_periods_blocked_up_to_3_breaks"] = tails(
                blocked(k4_e2[m]), [blocked(c["e2_min_breaks"][m]) for c in cases])
            f[f"e2_{m}_first_period_feasible"] = tails(
                first_feasible(k4_e2[m]), [first_feasible(c["e2_min_breaks"][m]) for c in cases])
        for m, k in k4_pairs.items():
            f[f"e3_{m}_feasible_pairs"] = tails(k, [len(c["e3"]["feasible_pairs"][m]) for c in cases])
        f["e4_feasible_constrained_hill_cells"] = tails(
            k4_hill, [c["e4"]["feasible_constrained_cells"] for c in cases])
        f["e5_ct_autokey_feasible_tuples_with_checks"] = tails(
            e5["summary"]["ct_feasible_tuples_checked"], [c["e5"]["ct_feasible_tuples_checked"] for c in cases])
        f["e5_ct_autokey_smallest_feasible_lag"] = tails(
            min(e5["summary"]["ct_feasible_lags_with_checks"], default=97),
            [min(c["e5"]["ct_feasible_lags_with_checks"], default=97) for c in cases])
        f["e5_pt_autokey_feasible_lags"] = tails(
            len(e5["summary"]["pt_feasible_lags"]), [len(c["e5"]["pt_feasible_lags"]) for c in cases])
        out["families"][fam] = f
    (RES / "summary.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    return out


if __name__ == "__main__":
    s = main()
    for fam, f in s["families"].items():
        print("==", fam)
        for k, v in f.items():
            print(f"{k:58s} K4={v['k4']!s:>5} min={v['min']!s:>5} med={v['median']!s:>6} max={v['max']!s:>5} "
                  f"le={v['controls_le_k4']:>3} ge={v['controls_ge_k4']:>3}")
