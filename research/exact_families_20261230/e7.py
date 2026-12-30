"""E7: two stacked periodic layers in different alphabets (PROTOCOL_E7.md).

python -m research.exact_families_20261230.e7 validate --output FILE
python -m research.exact_families_20261230.e7 k4 --output FILE
python -m research.exact_families_20261230.e7 controls --output FILE
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import json
from itertools import product
from multiprocessing import Pool
import random
import time

import numpy as np

from kryptos.constants import ANCHORS, STD

from .core import K4, KA, POSITIONS, shuffled, uniform
from .validate import planted_plaintext, random_cipher

COMBOS = [(a1, m1, a2, m2) for a1, a2 in (("KA", "STD"), ("STD", "KA"))
          for m1 in ("vigenere", "beaufort") for m2 in ("vigenere", "beaufort")]
ALPHA = {"KA": KA, "STD": STD}
BUDGET = 50_000_000


def enc(alpha, mode, x, k):
    return (x + k) % 26 if mode == "vigenere" else (k - x) % 26


def dec(alpha, mode, y, k):
    return (y - k) % 26 if mode == "vigenere" else (k - y) % 26


def req(mode, x, y):
    """Shift k with enc(x, k) == y."""
    return (y - x) % 26 if mode == "vigenere" else (y + x) % 26


def tables(cipher, combo, p1, p2, anchors=ANCHORS):
    """Variables are the smaller-period key; returns (n_vars, var_of, T, groups)."""
    a1, m1, a2, m2 = combo
    A1, A2 = ALPHA[a1], ALPHA[a2]
    first = p1 <= p2
    small, large = (p1, p2) if first else (p2, p1)
    T = {}
    for i in POSITIONS:
        p, c = anchors[i], cipher[i]
        row = []
        for v in range(26):
            if first:   # enumerate layer-1 key, infer layer-2 shift
                x = A1[enc(A1, m1, A1.index(p), v)]
                row.append(req(m2, A2.index(x), A2.index(c)))
            else:       # enumerate layer-2 key, infer layer-1 shift
                x = A2[dec(A2, m2, A2.index(c), v)]
                row.append(req(m1, A1.index(p), A1.index(x)))
        T[i] = row
    groups = defaultdict(list)
    for i in POSITIONS:
        groups[i % large].append(i)
    return small, {i: i % small for i in POSITIONS}, T, {g: v for g, v in groups.items() if len(v) > 1}


def csp_feasible(n, var_of, T, groups, budget=BUDGET):
    """Exhaustive backtracking. Returns (status, assignment or None, nodes)."""
    group_of = {i: g for g, members in groups.items() for i in members}
    by_var = defaultdict(list)
    for i, r in var_of.items():
        if i in group_of:
            by_var[r].append(i)
    order = sorted(range(n), key=lambda r: -len(by_var[r]))
    current = {}
    assign = [None] * n
    nodes = 0

    def place(depth):
        nonlocal nodes
        if depth == n:
            return True
        r = order[depth]
        for v in range(26):
            nodes += 1
            if nodes > budget:
                raise TimeoutError
            set_here, ok = [], True
            for i in by_var[r]:
                g, val = group_of[i], T[i][v]
                have = current.get(g)
                if have is None:
                    current[g] = val
                    set_here.append(g)
                elif have != val:
                    ok = False
                    break
            if ok:
                assign[r] = v
                if place(depth + 1):
                    return True
            for g in set_here:
                del current[g]
        return False

    try:
        found = place(0)
    except TimeoutError:
        return "unknown", None, nodes
    return ("feasible", list(assign), nodes) if found else ("infeasible", None, nodes)


def csp_count(n, var_of, T, groups):
    """Direct enumeration of all 26^n assignments (n <= 4)."""
    grid = np.array(list(product(range(26), repeat=n)), dtype=np.int64).reshape(-1, n)
    ok = np.ones(len(grid), dtype=bool)
    for members in groups.values():
        vals = [np.array(T[i])[grid[:, var_of[i]]] for i in members]
        for v in vals[1:]:
            ok &= v == vals[0]
    return int(ok.sum())


def expected_chance(p1, p2):
    small, large = min(p1, p2), max(p1, p2)
    r = len({i % large for i in POSITIONS})
    return 26.0 ** small * 26.0 ** -(24 - r)


def run_cipher(cipher, count=True, max_small=8):
    rows = []
    for combo in COMBOS:
        for p1, p2 in product(range(1, 27), repeat=2):
            if min(p1, p2) > max_small:
                continue
            n, var_of, T, groups = tables(cipher, combo, p1, p2)
            status, assign, nodes = csp_feasible(n, var_of, T, groups)
            row = {"layer1": f"{combo[0]}_{combo[1]}", "layer2": f"{combo[2]}_{combo[3]}",
                   "p1": p1, "p2": p2, "status": status, "nodes": nodes,
                   "expected_chance_solutions": expected_chance(p1, p2)}
            if count and n <= 4:
                row["solutions"] = csp_count(n, var_of, T, groups)
            if assign is not None:
                row["witness_small_key"] = assign
            rows.append(row)
    return rows


def plant(rng):
    combo = rng.choice(COMBOS)
    p1, p2 = rng.randrange(1, 27), rng.randrange(1, 27)
    if min(p1, p2) > 8:
        p1 = rng.randrange(1, 9)
    k1 = [rng.randrange(26) for _ in range(p1)]
    k2 = [rng.randrange(26) for _ in range(p2)]
    a1, m1, a2, m2 = combo
    A1, A2 = ALPHA[a1], ALPHA[a2]
    plain = planted_plaintext(rng)
    out = []
    for i, p in enumerate(plain):
        x = A1[enc(A1, m1, A1.index(p), k1[i % p1])]
        out.append(A2[enc(A2, m2, A2.index(x), k2[i % p2])])
    return "".join(out), combo, p1, p2


def validate(seed=2026123006):
    rng = random.Random(seed)
    failures = []
    for t in range(40):
        cipher, combo, p1, p2 = plant(rng)
        n, var_of, T, groups = tables(cipher, combo, p1, p2)
        status = csp_feasible(n, var_of, T, groups)[0]
        if status != "feasible":
            failures.append({"trial": t, "p1": p1, "p2": p2, "status": status})
    mismatches = 0
    checked = 0
    for _ in range(10):
        cipher = random_cipher(rng)
        for combo in COMBOS:
            for p1, p2 in product(range(1, 27), repeat=2):
                if min(p1, p2) > 3:
                    continue
                n, var_of, T, groups = tables(cipher, combo, p1, p2)
                a = csp_feasible(n, var_of, T, groups)[0] == "feasible"
                b = csp_count(n, var_of, T, groups) > 0
                checked += 1
                mismatches += a != b
    return {"planted": 40, "planted_failures": failures, "cross_checked_cells": checked,
            "backtracking_vs_enumeration_mismatches": mismatches,
            "all_passed": not failures and mismatches == 0}


def _control(item):
    name, cipher = item
    rows = run_cipher(cipher, count=False)
    return {"name": name, "sha256": hashlib.sha256(cipher.encode()).hexdigest(), "ciphertext": cipher,
            "feasible_cells": sum(r["status"] == "feasible" for r in rows),
            "unknown_cells": sum(r["status"] == "unknown" for r in rows),
            "feasible_cells_min_period_le_4_max_le_20":
                sum(r["status"] == "feasible" and min(r["p1"], r["p2"]) <= 4 and max(r["p1"], r["p2"]) <= 20
                    for r in rows)}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("validate", "k4", "controls"))
    ap.add_argument("--output", required=True)
    args = ap.parse_args(argv)
    t0 = time.time()
    if args.cmd == "validate":
        out = validate()
    elif args.cmd == "k4":
        rows = run_cipher(K4)
        out = {"experiment": "E7", "cells": rows,
               "feasible_cells": sum(r["status"] == "feasible" for r in rows),
               "unknown_cells": sum(r["status"] == "unknown" for r in rows),
               "ciphertext_sha256": hashlib.sha256(K4.encode()).hexdigest()}
    else:
        rs, ru = random.Random(2026123004), random.Random(2026123005)
        items = ([("shuffle_%02d" % k, shuffled(K4, rs)) for k in range(32)] +
                 [("uniform_%02d" % k, uniform(ru)) for k in range(32)])
        with Pool() as pool:
            cases = list(pool.imap(_control, items))
        out = {"experiment": "E7 controls", "cases": cases}
    out["seconds"] = round(time.time() - t0, 1)
    with open(args.output, "w") as f:
        f.write(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k not in ("cells", "cases")}))


if __name__ == "__main__":
    main()
