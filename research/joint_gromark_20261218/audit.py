"""Check the committed joint solver evidence, optionally replay its full controls."""
import argparse
from collections import Counter
import json
from pathlib import Path
import tempfile

from kryptos.constants import ANCHORS, K4_CIPHERTEXT
from .run import HERE, ROOT, baseline_seeds, controls, sha, summarize_family


def require(condition, message):
    if not condition:
        raise ValueError(message)


def audit(replay=False):
    manifest = json.loads((HERE / "MANIFEST.json").read_text())
    for name, expected in manifest["files"].items():
        require(sha((ROOT / name).read_bytes()) == expected, f"Hash mismatch: {name}")
    inputs = json.loads((HERE / "inputs/controls.json").read_text())
    result = json.loads((HERE / "results/randomized_controls.json").read_text())
    validation = json.loads((HERE / "results/validation.json").read_text())
    baseline = json.loads((HERE / "results/baseline.json").read_text())
    require(result["complete"], "Control scan is incomplete")
    require(result["seed_checks"] == 25700000, "Unexpected seed/case count")
    require(result["seed_range"] == [0, 99999], "Controls did not scan the complete seed range")
    require(result["node_budget_per_seed"] == 100000, "Unexpected packing budget")
    require(result["inputs_sha256"] == sha((HERE / "inputs/controls.json").read_bytes()), "Input provenance mismatch")
    require(result["protocol_sha256"] == inputs["protocol_sha256"] == sha((HERE / "PROTOCOL.md").read_bytes()), "Protocol provenance mismatch")
    require(result["scanner_sha256"] == validation["scanner_sha256"] == sha((HERE / "scan.cpp").read_bytes()), "Scanner provenance mismatch")
    require(result["python_reference_sha256"] == validation["python_reference_sha256"] == sha((ROOT / "src/kryptos/joint_gromark.py").read_bytes()), "Reference provenance mismatch")
    require(result["runner_sha256"] == sha((HERE / "run.py").read_bytes()), "Runner provenance mismatch")
    require(validation["validator_sha256"] == sha((HERE / "validate.py").read_bytes()), "Validator provenance mismatch")
    require({int(i): p for i, p in inputs["anchors_zero_based"].items()} == ANCHORS, "Anchor mismatch")
    require(Counter(c["family"] for c in result["cases"]) == {"observed": 1, "shuffle": 128, "uniform": 128}, "Control family counts changed")
    require(len(inputs["cases"]) == len(result["cases"]) == 257, "Case count mismatch")
    observed_seeds = [f"{s:05d}" for s in baseline_seeds()]
    require(result["cases"][0]["compatible_seeds"] == observed_seeds == baseline["compatible_seeds"], "Baseline seed set mismatch")
    require(validation["baseline_compatible_seeds"] == observed_seeds, "Validation baseline mismatch")
    require(validation["unknown_single_letter_cells_crosschecked"] == 74022, "Single-letter coverage mismatch")
    for case, record in zip(inputs["cases"], result["cases"]):
        require(case["id"] == record["id"] and case["family"] == record["family"], "Cases reordered")
        require(case["ciphertext_sha256"] == record["ciphertext_sha256"] == sha(case["ciphertext"].encode()), "Case hash mismatch")
        require(len(case["ciphertext"]) == 97, "Ciphertext length mismatch")
        if case["family"] == "shuffle":
            require(Counter(case["ciphertext"]) == Counter(K4_CIPHERTEXT), "Shuffle histogram mismatch")
        require(sum(record["counts"].values()) == 100000 and record["counts"]["unknown"] == 0, "Incomplete case")
        require(not record["reference_crosscheck"]["incomplete_seeds"], "Reference checks incomplete")
        require(record["reference_crosscheck"]["checked"] == len(record["reference_crosscheck"]["selected_seeds"]), "Missing reference checks")
    for family in ("shuffle", "uniform"):
        actual = summarize_family([r for r in result["cases"] if r["family"] == family], result["cases"][0])
        require(actual == result["summary"][family], "Summary arithmetic mismatch")
    if replay:
        with tempfile.TemporaryDirectory(prefix="kryptos-joint-replay-") as temp:
            fresh = controls(HERE / "inputs/controls.json", Path(temp) / "controls.json")
            for name in ("cases", "summary", "seed_checks", "complete", "status_codes"):
                require(fresh[name] == result[name], f"Replay mismatch: {name}")
    return {"files_checked": len(manifest["files"]), "cases_checked": 257,
            "full_controls_replayed": replay, "is_solution": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    print(json.dumps(audit(args.replay)))
