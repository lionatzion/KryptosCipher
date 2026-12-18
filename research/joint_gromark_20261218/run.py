"""Joint K4 clue queries and the registered unrestricted-alphabet control scan."""
import argparse
from collections import Counter
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import random
import re
import statistics
import subprocess
import sys
import tempfile
import time

from kryptos.constants import ANCHORS, K4_CIPHERTEXT, STD
from kryptos.joint_gromark import add_clues, solve_seed

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DECEMBER = HERE.parent / "december_20261212"
STATUS_NAMES = {"C": "cycle", "I": "within_component_collision",
                "P": "component_packing", "U": "unknown", "Y": "compatible"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n")


def baseline_seeds():
    data = json.loads((DECEMBER / "results/bounds.json").read_text())
    return [int(seed) for seed, entry in sorted(data["by_primer"].items()) if entry["orbits"]]


@contextmanager
def scanner():
    with tempfile.TemporaryDirectory(prefix="kryptos-joint-") as directory:
        binary = Path(directory) / "scan"
        compiler = os.environ.get("CXX", "c++")
        command = [compiler, "-std=c++17", "-O3", str(HERE / "scan.cpp"), "-o", str(binary)]
        subprocess.run(command, check=True)
        version = subprocess.check_output([compiler, "--version"], text=True).splitlines()[0]
        yield binary, version


def scan_cases(binary, cases, seeds, node_budget=100000):
    """Yield exact per-seed statuses; caller controls selection and recording."""
    seeds, cases = list(seeds), list(cases)
    if not seeds or len(seeds) != len(set(seeds)):
        raise ValueError("Provide a nonempty set of distinct seeds")
    if any(type(seed) is not int or not 0 <= seed < 100000 for seed in seeds):
        raise ValueError("Seeds must be integers in 0..99999")
    if not cases or len({case['id'] for case in cases}) != len(cases):
        raise ValueError("Provide cases with distinct identifiers")
    if type(node_budget) is not int or node_budget < 0:
        raise ValueError("Node budget must be a nonnegative integer")
    chunks = [f"{len(cases)} {len(seeds)} {node_budget}\n", " ".join(map(str, seeds)) + "\n"]
    for case in cases:
        if not re.fullmatch(r"[A-Za-z0-9_-]+", case["id"]):
            raise ValueError("Invalid case identifier")
        # Reference validation also covers anchor positions and alphabet inputs.
        solve_seed(case["ciphertext"], case["anchors"], seeds[0], node_budget=0)
        chunks.append(f"{case['id']} {case['ciphertext']} {len(case['anchors'])}\n")
        chunks.extend(f"{i} {STD.index(p)}\n" for i, p in sorted(case["anchors"].items()))
    with tempfile.TemporaryFile(mode="w+t") as input_file:
        input_file.write("".join(chunks)); input_file.seek(0)
        proc = subprocess.Popen([str(binary)], stdin=input_file, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True)
        try:
            for case in cases:
                line = proc.stdout.readline()
                tokens = line.split()
                if len(tokens) != 2 or tokens[0] != case["id"]:
                    raise RuntimeError("Scanner omitted or reordered a case")
                status = tokens[1]
                if len(status) != len(seeds) or set(status) - set(STATUS_NAMES):
                    raise RuntimeError("Invalid scanner status output")
                yield case, status
            extra = proc.stdout.read()
            error = proc.stderr.read()
            if proc.wait() or extra:
                raise RuntimeError(f"Scanner failed: {error}")
        finally:
            if proc.poll() is None:
                proc.kill(); proc.wait()
            proc.stdout.close()
            proc.stderr.close()


def solve(clues, seeds=None, node_budget=100000):
    anchors, added = add_clues(ANCHORS, clues)
    candidates = baseline_seeds() if seeds is None else seeds
    if any(seed not in baseline_seeds() for seed in candidates):
        raise ValueError("K4 solve mode accepts only baseline-compatible seeds")
    answers = [solve_seed(K4_CIPHERTEXT, anchors, seed, node_budget=node_budget) for seed in candidates]
    return {"model": "direct decimal (5,4), two unrestricted alphabets",
            "additional_pairs_1_based": {str(i + 1): p for i, p in sorted(added.items())},
            "additional_pairs_are_hypotheses": True,
            "constraints_checked_jointly": len(anchors), "seeds_checked": len(answers),
            "node_budget_per_seed": node_budget,
            "complete": all(row["status"] != "unknown" for row in answers),
            "compatible_seeds": [row["seed"] for row in answers if row["status"] == "compatible"],
            "unknown_seeds": [row["seed"] for row in answers if row["status"] == "unknown"],
            "witnesses_are_partial": True, "answers": answers, "is_solution": False}


def prepare_inputs():
    cases = [{"id": "K4", "family": "observed", "ciphertext": K4_CIPHERTEXT}]
    for family, seed in (("shuffle", 2026121801), ("uniform", 2026121802)):
        rng = random.Random(seed)
        for j in range(128):
            if family == "shuffle":
                letters = list(K4_CIPHERTEXT)
                rng.shuffle(letters)
            else:
                letters = [rng.choice(STD) for _ in range(97)]
            cipher = "".join(letters)
            cases.append({"id": f"{family}_{j:03d}", "family": family, "ciphertext": cipher})
    for case in cases:
        case["ciphertext_sha256"] = sha(case["ciphertext"].encode())
    return {"protocol_sha256": sha((HERE / "PROTOCOL.md").read_bytes()),
            "random_seeds": {"shuffle": 2026121801, "uniform": 2026121802},
            "anchors_zero_based": {str(i): p for i, p in sorted(ANCHORS.items())},
            "cases": cases}


def summarize_family(records, observed):
    complete = observed["complete"] and all(r["complete"] for r in records)
    result = {"cases": len(records), "complete": complete,
              "unknown_seed_checks": sum(r["counts"]["unknown"] for r in records)}
    if not complete:
        result["survivor_intervals"] = [[r["counts"]["compatible"],
                                          r["counts"]["compatible"] + r["counts"]["unknown"]] for r in records]
        return result
    values = [r["counts"]["compatible"] for r in records]
    target = observed["counts"]["compatible"]
    below = sum(x < target for x in values)
    equal = sum(x == target for x in values)
    above = sum(x > target for x in values)
    result.update(minimum=min(values), median=statistics.median(values), maximum=max(values),
                  below_observed=below, equal_observed=equal, above_observed=above,
                  inclusive_lower_tail=(1 + below + equal) / (len(values) + 1),
                  inclusive_upper_tail=(1 + above + equal) / (len(values) + 1))
    return result


def controls(inputs, output):
    raw = inputs.read_bytes(); data = json.loads(raw)
    if data["protocol_sha256"] != sha((HERE / "PROTOCOL.md").read_bytes()):
        raise ValueError("Input protocol hash differs from registration")
    anchors = {int(i): p for i, p in data["anchors_zero_based"].items()}
    if anchors != ANCHORS or Counter(c["family"] for c in data["cases"]) != {"observed": 1, "shuffle": 128, "uniform": 128}:
        raise ValueError("Inputs do not match the registered experiment")
    for case in data["cases"]:
        if len(case["ciphertext"]) != 97 or sha(case["ciphertext"].encode()) != case["ciphertext_sha256"]:
            raise ValueError("Ciphertext length or hash mismatch")
        if case["family"] == "shuffle" and Counter(case["ciphertext"]) != Counter(K4_CIPHERTEXT):
            raise ValueError("Shuffle changed the histogram")
        case["anchors"] = anchors
    if data["cases"][0]["id"] != "K4" or data["cases"][0]["ciphertext"] != K4_CIPHERTEXT:
        raise ValueError("First case must be canonical K4")
    records = []
    started = time.perf_counter()
    crosscheck_sample = random.Random(2026121806).sample(range(100000), 32)
    with scanner() as (binary, compiler):
        for case, status in scan_cases(binary, data["cases"], range(100000)):
            counts = {name: status.count(code) for code, name in STATUS_NAMES.items()}
            record = {"id": case["id"], "family": case["family"], "counts": counts,
                      "ciphertext_sha256": case["ciphertext_sha256"],
                      "ordered_status_sha256": sha(status.encode()), "complete": "U" not in status}
            selected = sorted(set(crosscheck_sample +
                                  [i for i, s in enumerate(status) if s == "Y"][:8] +
                                  [i for i, s in enumerate(status) if s in "CIP"][:8]))
            checked, incomplete = 0, []
            for seed in selected:
                reference = solve_seed(case["ciphertext"], anchors, seed)
                if reference["status"] == "unknown" or status[seed] == "U":
                    incomplete.append(seed)
                elif (reference["status"] == "compatible") != (status[seed] == "Y"):
                    raise RuntimeError(f"Python/C++ disagreement in {case['id']} seed {seed:05d}")
                else:
                    checked += 1
            record["reference_crosscheck"] = {"selected_seeds": selected, "checked": checked,
                                               "incomplete_seeds": incomplete}
            if case["id"] == "K4":
                observed = [i for i, code in enumerate(status) if code == "Y"]
                if observed != baseline_seeds() or "U" in status:
                    raise RuntimeError("The complete K4 baseline did not reproduce the 39 seeds")
                record["compatible_seeds"] = [f"{i:05d}" for i in observed]
            records.append(record)
            print(f"{len(records)}/257 {case['id']}: {counts['compatible']} compatible, {counts['unknown']} unknown",
                  file=sys.stderr, flush=True)
    result = {"inputs_sha256": sha(raw), "protocol_sha256": data["protocol_sha256"],
              "scanner_sha256": sha((HERE / "scan.cpp").read_bytes()),
              "python_reference_sha256": sha((ROOT / "src/kryptos/joint_gromark.py").read_bytes()),
              "runner_sha256": sha(Path(__file__).read_bytes()), "python": sys.version.split()[0],
              "compiler": compiler, "compile_flags": ["-std=c++17", "-O3"],
              "elapsed_seconds": round(time.perf_counter() - started, 3),
              "seed_checks": 100000 * len(records), "seed_range": [0, 99999],
              "node_budget_per_seed": 100000, "complete": all(r["complete"] for r in records),
              "reference_sample_seed": 2026121806,
              "status_codes": STATUS_NAMES, "cases": records,
              "summary": {family: summarize_family([r for r in records if r["family"] == family], records[0])
                          for family in ("shuffle", "uniform")},
              "interpretation": "Conditional descriptive ranks for a previously selected model, not discovery probabilities",
              "is_solution": False}
    write_json(output, result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    query = sub.add_parser("solve", help="Check additional K4 letters together")
    query.add_argument("--clue", action="append", default=[], help="One based POSITION:TEXT; repeat for multiple clues")
    query.add_argument("--seed", action="append", type=int)
    query.add_argument("--node-budget", type=int, default=100000)
    query.add_argument("--output", type=Path, required=True)
    prep = sub.add_parser("prepare-controls")
    prep.add_argument("--output", type=Path, required=True)
    control = sub.add_parser("controls")
    control.add_argument("--inputs", type=Path, required=True)
    control.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "solve":
            result = solve(args.clue, args.seed, args.node_budget)
            write_json(args.output, result)
        elif args.command == "prepare-controls":
            write_json(args.output, prepare_inputs())
        else:
            result = controls(args.inputs, args.output)
            print(json.dumps(result["summary"]))
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
