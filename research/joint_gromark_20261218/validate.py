"""Replay every frozen single-letter cell and exhibit a joint contradiction."""
import argparse
import json
import platform
from pathlib import Path
import time

from kryptos.constants import ANCHORS, K4_CIPHERTEXT, STD
from kryptos.joint_gromark import decimal_stream, solve_seed
from .run import DECEMBER, HERE, ROOT, baseline_seeds, scanner, scan_cases, sha, write_json


def find_demonstration(predictions):
    for seed in baseline_seeds():
        key = decimal_stream(seed)
        allowed = predictions["allowed"][f"{seed:05d}"]
        for i in range(97):
            if i in ANCHORS:
                continue
            for j in range(i + 1, 97):
                if j in ANCHORS or K4_CIPHERTEXT[i] != K4_CIPHERTEXT[j] or key[i] != key[j]:
                    continue
                for x in allowed[i]:
                    for y in allowed[j]:
                        if x == y:
                            continue
                        first = solve_seed(K4_CIPHERTEXT, {**ANCHORS, i: x}, seed)
                        second = solve_seed(K4_CIPHERTEXT, {**ANCHORS, j: y}, seed)
                        together = solve_seed(K4_CIPHERTEXT, {**ANCHORS, i: x, j: y}, seed)
                        if (first["status"], second["status"], together["status"]) != ("compatible", "compatible", "incompatible"):
                            raise RuntimeError("Joint contradiction control failed")
                        return {"seed": f"{seed:05d}", "hypothetical_pairs_1_based": [[i + 1, x], [j + 1, y]],
                                "cipher_letters": [K4_CIPHERTEXT[i], K4_CIPHERTEXT[j]],
                                "key_digits": [key[i], key[j]],
                                "separately": [first["status"], second["status"]],
                                "jointly": together["status"],
                                "explanation": "Identical ciphertext letter and key digit require identical plaintext indices; distinct plaintext letters cannot share an index",
                                "not_a_plaintext_prediction": True}
    raise RuntimeError("No deterministic joint counterexample found")


def run():
    started = time.perf_counter()
    frozen_path = DECEMBER / "results/next_letter.json"
    predictions = json.loads(frozen_path.read_text())
    seeds = baseline_seeds()
    cases = []
    for i in range(97):
        for letter in STD:
            # Wrong letters at existing anchors contradict the public inputs;
            # clue parsing rejects them instead of replacing those anchors.
            if i in ANCHORS:
                continue
            cases.append({"id": f"p{i}_{letter}", "position": i, "letter": letter,
                          "ciphertext": K4_CIPHERTEXT, "anchors": {**ANCHORS, i: letter}})
    cells = 0
    with scanner() as (binary, compiler):
        baseline = {"id": "K4", "ciphertext": K4_CIPHERTEXT, "anchors": ANCHORS}
        _, statuses = list(scan_cases(binary, [baseline], range(100000)))[0]
        if [i for i, status in enumerate(statuses) if status == "Y"] != seeds or "U" in statuses:
            raise RuntimeError("Baseline scan disagrees with December")
        for case, statuses in scan_cases(binary, cases, seeds):
            i, letter = case["position"], case["letter"]
            for seed, status in zip(seeds, statuses):
                expected = letter in predictions["allowed"][f"{seed:05d}"][i]
                reference = solve_seed(K4_CIPHERTEXT, case["anchors"], seed)
                if status == "U" or reference["status"] == "unknown":
                    raise RuntimeError("Validation exhausted its budget")
                if (status == "Y") != expected or (reference["status"] == "compatible") != expected:
                    raise RuntimeError(f"Single-letter disagreement: {seed:05d} position {i+1} letter {letter}")
                cells += 1
    # Check the fixed anchor cells separately, preserving the original constraints.
    for seed in seeds:
        for i, letter in ANCHORS.items():
            if predictions["allowed"][f"{seed:05d}"][i] != letter:
                raise RuntimeError("Frozen table changed an anchor")
    return {"unknown_single_letter_cells_crosschecked": cells,
            "fixed_anchor_predictions_checked": len(seeds) * len(ANCHORS),
            "baseline_seeds_scanned": 100000, "baseline_compatible_seeds": [f"{s:05d}" for s in seeds],
            "frozen_predictions_sha256": sha(frozen_path.read_bytes()),
            "python_reference_sha256": sha((ROOT / "src/kryptos/joint_gromark.py").read_bytes()),
            "scanner_sha256": sha((HERE / "scan.cpp").read_bytes()),
            "validator_sha256": sha((HERE / "validate.py").read_bytes()),
            "python": platform.python_version(), "compiler": compiler,
            "elapsed_seconds": round(time.perf_counter() - started, 3),
            "joint_counterexample": find_demonstration(predictions), "complete": True, "is_solution": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = run()
    write_json(args.output, result)
    print(json.dumps({"cells": result["unknown_single_letter_cells_crosschecked"],
                      "demonstration": result["joint_counterexample"], "seconds": result["elapsed_seconds"]}))
