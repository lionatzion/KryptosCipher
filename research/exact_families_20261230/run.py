"""Run the registered experiments on K4 and on the matched controls.

python -m research.exact_families_20261230.run k4 --output-dir DIR
python -m research.exact_families_20261230.run controls --output DIR/controls.json [--n 128]
"""
from __future__ import annotations

import argparse
import hashlib
import json
from multiprocessing import Pool
import platform
from pathlib import Path
import sys
import time

import numpy as np

from kryptos.constants import ANCHORS

from . import experiments as ex
from .core import K4, T4, control_ciphertexts

HERE = Path(__file__).resolve().parent


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def provenance():
    files = ["PROTOCOL.md", "core.py", "experiments.py", "run.py", "validate.py"]
    return {"python": sys.version.split()[0], "numpy": np.__version__, "platform": platform.platform(),
            "ciphertext_sha256": hashlib.sha256(K4.encode()).hexdigest(),
            "source_sha256": {f: sha256(HERE / f) for f in files}}


def dump(obj, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, indent=1, sort_keys=True, default=_default) + "\n")


def _default(x):
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    raise TypeError(type(x))


# ------------------------------------------------------------------ summaries
def e2_summary(cipher):
    full = ex.e2_min_breaks(cipher)
    return {m: [full[m][p]["min_breaks"] for p in range(1, 27)] for m in full}, full


def e3_summary(cipher):
    res = ex.e3_compound(cipher)
    pairs = {m: [r["p1"] * 100 + r["p2"] for r in rows if r["feasible"]] for m, rows in res["pairs"].items()}
    triples = {m: sum(r["feasible"] for r in rows) for m, rows in res["triples"].items()}
    return {"feasible_pairs": pairs, "feasible_triples": triples}, res


def e4_summary(cipher):
    rows = ex.e4_hill(cipher, samples=200)
    constrained = [r for r in rows if r["blocks"]]
    return {"feasible_constrained_cells": sum(r["feasible"] for r in constrained),
            "constrained_cells": len(constrained),
            "max_feasible_n_nonaffine": max([r["n"] for r in constrained if r["feasible"] and not r["affine"]], default=None),
            "min_feasible_n_nonaffine": min([r["n"] for r in constrained if r["feasible"] and not r["affine"]], default=None),
            "min_feasible_n_affine": min([r["n"] for r in constrained if r["feasible"] and r["affine"]], default=None)}, rows


def e5_summary(cipher):
    ct = ex.e5_ciphertext_autokey(cipher)
    pt = ex.e5_plaintext_autokey(cipher)
    return {"ct_feasible_lags_with_checks": sorted({r["lag"] for r in ct if r["feasible_tuples"] and r["checked_anchors"]}),
            "ct_feasible_tuples_checked": sum(r["feasible_tuples"] for r in ct if r["checked_anchors"]),
            "pt_feasible_lags": sorted({r["lag"] for r in pt if r["feasible_tuples"]})}, (ct, pt)


def control_case(item):
    name, cipher = item
    t0 = time.time()
    e2, _ = e2_summary(cipher)
    e3, _ = e3_summary(cipher)
    e4, _ = e4_summary(cipher)
    e5, _ = e5_summary(cipher)
    return {"name": name, "ciphertext": cipher,
            "sha256": hashlib.sha256(cipher.encode()).hexdigest(),
            "e2_min_breaks": e2, "e3": e3, "e4": e4, "e5": e5, "seconds": round(time.time() - t0, 1)}


# ----------------------------------------------------------------------- main
def run_k4(outdir):
    outdir = Path(outdir)
    meta = provenance()
    t = {}
    t0 = time.time(); e1 = ex.e1_routes(); t["e1"] = time.time() - t0
    dump({"experiment": "E1", **e1, "provenance": meta}, outdir / "e1_routes.json")
    t0 = time.time(); e2s, e2full = e2_summary(K4); named = ex.e2_named(K4); t["e2"] = time.time() - t0
    dump({"experiment": "E2", "min_breaks_by_model": e2s, "min_breaks_detail": e2full,
          "named_cases": named, "provenance": meta}, outdir / "e2_interrupted.json")
    t0 = time.time(); e3s, e3full = e3_summary(K4); t["e3"] = time.time() - t0
    dump({"experiment": "E3", "summary": e3s, **e3full, "provenance": meta}, outdir / "e3_compound.json")
    t0 = time.time(); e4rows = ex.e4_hill(K4); t["e4"] = time.time() - t0
    dump({"experiment": "E4", "cells": e4rows, "provenance": meta}, outdir / "e4_hill.json")
    t0 = time.time(); e5s, (ct, pt) = e5_summary(K4); t["e5"] = time.time() - t0
    dump({"experiment": "E5", "summary": e5s, "ciphertext_autokey": ct, "plaintext_autokey": pt,
          "provenance": meta}, outdir / "e5_autokey.json")
    e6 = ex.e6_structural(K4)
    dump({"experiment": "E6", **e6, "provenance": meta}, outdir / "e6_structural.json")
    dump({"seconds": {k: round(v, 1) for k, v in t.items()}}, outdir / "timing_k4.json")


def run_controls(output, n):
    shuffles, uniforms = control_ciphertexts(n)
    items = shuffles + uniforms
    t0 = time.time()
    with Pool() as pool:
        cases = []
        for k, case in enumerate(pool.imap(control_case, items)):
            cases.append(case)
            print(f"{k + 1}/{len(items)} {case['name']} {case['seconds']}s", flush=True)
    dump({"experiment": "controls", "n_per_family": n,
          "seeds": {"shuffle": 2026123001, "uniform": 2026123002},
          "cases": cases, "seconds": round(time.time() - t0, 1), "provenance": provenance()}, output)


def main(argv=None):
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("k4"); a.add_argument("--output-dir", required=True)
    b = sub.add_parser("controls"); b.add_argument("--output", required=True)
    b.add_argument("--n", type=int, default=128)
    c = sub.add_parser("one"); c.add_argument("--index", type=int, default=0)
    args = parser.parse_args(argv)
    if args.cmd == "k4":
        run_k4(args.output_dir)
    elif args.cmd == "controls":
        run_controls(args.output, args.n)
    else:
        s, u = control_ciphertexts(1)
        print(json.dumps(control_case(s[0]), default=_default)[:2000])


if __name__ == "__main__":
    main()
