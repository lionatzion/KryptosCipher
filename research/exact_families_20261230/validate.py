"""Planted positives and independent cross-checks. Runs on synthetic data only."""
from __future__ import annotations

import argparse
import json
import random
from itertools import product

import numpy as np

from kryptos.constants import ANCHORS, FIXTURES, STD

from . import experiments as ex
from .core import (ALPHABETS, KA, POSITIONS, T4, UNITS, W4_BREAKS, conflicts_any_alphabets,
                   conflicts_fixed, encrypt_letter, feasible_naive, feasible_pairs, residues,
                   segment_of)

PLAIN_SOURCE = "".join(c for k in ("K1_PLAINTEXT", "K2_PLAINTEXT", "K3_PLAINTEXT")
                       for c in FIXTURES[k] if c in STD)


def planted_plaintext(rng):
    s = rng.randrange(len(PLAIN_SOURCE) - 97)
    text = list(PLAIN_SOURCE[s:s + 97])
    for i, p in ANCHORS.items():
        text[i] = p
    return "".join(text)


def random_cipher(rng):
    return "".join(rng.choice(STD) for _ in range(97))


def check_routes(rng):
    bad = 0
    for _ in range(200):
        w = rng.randrange(2, 12)
        order = tuple(rng.sample(range(w), w))
        g, inv = ex._columnar_block(w, [order])
        scalar = ex.columnar_gather(order)
        sinv = [0] * 97
        for j, i in enumerate(scalar):
            sinv[i] = j
        bad += g[0].tolist() != scalar or inv[0].tolist() != sinv
    identity = ex.cs_ok(list(range(97)))
    shift = ex.cs_ok([(j + 5) % 97 for j in range(97)])
    return {"vectorized_columnar_mismatches": bad, "identity_passes": identity,
            "cyclic_shift_5_passes": shift}


def check_breaks(rng, trials=300):
    """Vectorized break scan versus two scalar implementations on random conflicts."""
    mismatches = 0
    for _ in range(trials):
        p = rng.randrange(1, 12)
        b = rng.randrange(0, 3)
        pairs = {(i, j) for i, j in ex.combinations(POSITIONS, 2) if rng.random() < 0.15}
        conf = ex.conflict_matrix(pairs)
        placements, feasible, _ = ex.break_scan(conf, p, b)
        for k in rng.sample(range(len(placements)), min(5, len(placements))):
            segs = segment_of(placements[k])
            a = feasible_pairs(pairs, segs, p) is not None
            c = feasible_naive(pairs, segs, p) is not None
            mismatches += (a != c) or (a != bool(feasible[k]))
    return {"trials": trials, "mismatches": mismatches}


def plant_breaks(rng, trials=60):
    """Planted interrupted periodic keys must be recovered with at most the planted breaks."""
    failures = []
    for t in range(trials):
        model = rng.choice(list(T4) + ["G"])
        p = rng.randrange(2, 27)
        nb = rng.randrange(0, 4)
        breaks = tuple(sorted(rng.sample(range(23), nb)))
        phases = (0,) + tuple(rng.randrange(p) for _ in range(nb))
        segs = segment_of(breaks)
        res = residues(segs, phases, p)
        cipher = list(random_cipher(rng))
        if model == "G":
            alph = {r: rng.sample(STD, 26) for r in range(p)}
            for i in POSITIONS:
                cipher[i] = alph[res[i]][STD.index(ANCHORS[i])]
            conf = ex.conflict_matrix(conflicts_any_alphabets("".join(cipher)))
        else:
            an, sign = T4[model]
            key = [rng.randrange(26) for _ in range(p)]
            for i in POSITIONS:
                cipher[i] = encrypt_letter(ALPHABETS[an], ANCHORS[i], key[res[i]], sign)
            conf = ex.conflict_matrix(conflicts_fixed("".join(cipher), model))
        got = ex.min_breaks(conf, p, 3)
        placements, feas, _ = ex.break_scan(conf, p, nb)
        if got["min_breaks"] is None or got["min_breaks"] > nb or not feas[placements.index(breaks)]:
            failures.append({"trial": t, "model": model, "period": p, "breaks": breaks})
    return {"trials": trials, "failures": failures}


def plant_quagmire(rng, trials=20):
    """Keyed Vigenere with random alphabets and W4 phases must not be called infeasible."""
    from research.opus_review.core import QuagmireGraph
    from .core import quagmire_feasible
    statuses = []
    for _ in range(trials):
        p = rng.randrange(3, 14)
        phases = (0,) + tuple(rng.randrange(p) for _ in range(3))
        segs = segment_of(W4_BREAKS)
        res = residues(segs, phases, p)
        pa, ca = "".join(rng.sample(STD, 26)), "".join(rng.sample(STD, 26))
        key = [rng.randrange(26) for _ in range(p)]
        cipher = list(random_cipher(rng))
        for i in POSITIONS:
            cipher[i] = ca[(pa.index(ANCHORS[i]) + key[res[i]]) % 26]
        graph = QuagmireGraph(cipher="".join(cipher), cribs=ANCHORS)
        statuses.append(quagmire_feasible(graph, res, samples=4000, seed=p)[0])
    return {"trials": trials, "statuses": dict(ex.Counter(statuses)),
            "infeasible_count": statuses.count("infeasible")}


def plant_compound(rng, trials=200):
    failures = 0
    disagreements = 0
    for _ in range(trials):
        model = rng.choice(list(T4))
        an, sign = T4[model]
        ps = sorted(rng.sample(range(2, 27), rng.choice((2, 3))))
        comps = [[rng.randrange(26) for _ in range(p)] for p in ps]
        cipher = list(random_cipher(rng))
        for i in POSITIONS:
            k = sum(c[i % p] for c, p in zip(comps, ps)) % 26
            cipher[i] = encrypt_letter(ALPHABETS[an], ANCHORS[i], k, sign)
        keys = ex.anchor_keys("".join(cipher), model)
        failures += not ex.compound_feasible(keys, ps)["feasible"]
        # random (unplanted) keys: union-find must agree with elimination
        rk = {i: rng.randrange(26) for i in POSITIONS}
        p1, p2 = sorted(rng.sample(range(2, 27), 2))
        disagreements += ex.compound_unionfind(rk, p1, p2) != ex.compound_feasible(rk, (p1, p2))["feasible"]
    return {"trials": trials, "planted_failures": failures, "unionfind_disagreements": disagreements}


def plant_hill(rng, trials=60):
    failures, not_invertible = [], 0
    for t in range(trials):
        n = rng.randrange(2, 7)
        offset = rng.randrange(n)
        pn, cn = rng.choice(list(ALPHABETS)), rng.choice(list(ALPHABETS))
        pa, ca = ALPHABETS[pn], ALPHABETS[cn]
        affine = rng.random() < 0.5
        while True:
            M = np.array([[rng.randrange(26) for _ in range(n)] for _ in range(n)])
            if ex._det_unit(M):
                break
        v = np.array([rng.randrange(26) for _ in range(n)]) if affine else np.zeros(n, dtype=int)
        plain = planted_plaintext(rng)
        cipher = list(random_cipher(rng))
        for s in range(offset, 97 - n + 1, n):
            pv = np.array([pa.index(plain[s + k]) for k in range(n)])
            cv = (M @ pv + v) % 26
            for k in range(n):
                cipher[s + k] = ca[int(cv[k])]
        cell = ex.hill_cell("".join(cipher), n, offset, pa, ca, affine, samples=2000, seed=t)
        if not cell["feasible"]:
            failures.append({"n": n, "offset": offset})
        elif cell["invertible"] is not True and cell["invertible"] != "unconstrained":
            not_invertible += 1
    return {"trials": trials, "failures": failures, "no_invertible_witness": not_invertible}


def cross_hill(rng, trials=60):
    mismatches = []
    for _ in range(trials):
        n = rng.choice((2, 3, 4))
        affine = n < 4 and rng.random() < 0.5
        offset = rng.randrange(n)
        pn, cn = rng.choice(list(ALPHABETS)), rng.choice(list(ALPHABETS))
        cipher = random_cipher(rng)
        # Plant a random matrix on half the trials so both outcomes are exercised.
        if rng.random() < 0.5:
            cipher = list(cipher)
            M = np.array([[rng.randrange(26) for _ in range(n)] for _ in range(n)])
            for s in ex.hill_blocks(n, offset):
                pv = np.array([ALPHABETS[pn].index(ANCHORS[s + k]) for k in range(n)])
                cv = (M @ pv) % 26
                for k in range(n):
                    cipher[s + k] = ALPHABETS[cn][int(cv[k])]
            cipher = "".join(cipher)
        a = ex.hill_cell(cipher, n, offset, ALPHABETS[pn], ALPHABETS[cn], affine, samples=1)["feasible"]
        b = ex.hill_bruteforce(cipher, n, offset, ALPHABETS[pn], ALPHABETS[cn], affine)
        if a != b:
            mismatches.append({"n": n, "offset": offset, "affine": affine})
    return {"trials": trials, "mismatches": mismatches}


def plant_autokey(rng, trials=40):
    failures = []
    for t in range(trials):
        pn, cn, nn = (rng.choice(list(ALPHABETS)) for _ in range(3))
        pa, ca, na = ALPHABETS[pn], ALPHABETS[cn], ALPHABETS[nn]
        a, b, tt = rng.choice(UNITS), rng.choice(UNITS), rng.randrange(26)
        L = rng.randrange(1, 60)
        plain = planted_plaintext(rng)
        primer = [rng.randrange(26) for _ in range(L)]
        # ciphertext autokey
        c = []
        for i in range(97):
            key = primer[i] if i < L else na.index(c[i - L])
            c.append(ca[(a * pa.index(plain[i]) + b * key + tt) % 26])
        rows = ex.e5_ciphertext_autokey("".join(c), lags=[L])
        hit = any(r["P"] == pn and r["C"] == cn and r["N"] == nn and r["feasible_tuples"] > 0
                  for r in rows)
        # plaintext autokey
        c2 = []
        for i in range(97):
            key = primer[i] if i < L else na.index(plain[i - L])
            c2.append(ca[(a * pa.index(plain[i]) + b * key + tt) % 26])
        ok = ex.plaintext_autokey_feasible("".join(c2), L, pa, ca, na, a, b)[tt]
        if not hit or not ok:
            failures.append({"trial": t, "lag": L, "ct_autokey": hit, "pt_autokey": bool(ok)})
    return {"trials": trials, "failures": failures}


def run(seed=20261230):
    rng = random.Random(seed)
    out = {"seed": seed,
           "routes": check_routes(rng),
           "break_scan_vs_scalar": check_breaks(rng),
           "planted_breaks": plant_breaks(rng),
           "planted_quagmire_w4": plant_quagmire(rng),
           "compound": plant_compound(rng),
           "planted_hill": plant_hill(rng),
           "hill_bruteforce_vs_elimination": cross_hill(rng),
           "planted_autokey": plant_autokey(rng)}
    out["all_passed"] = (out["routes"]["vectorized_columnar_mismatches"] == 0
                         and out["routes"]["identity_passes"] and out["routes"]["cyclic_shift_5_passes"]
                         and out["break_scan_vs_scalar"]["mismatches"] == 0
                         and not out["planted_breaks"]["failures"]
                         and out["planted_quagmire_w4"]["infeasible_count"] == 0
                         and out["compound"]["planted_failures"] == 0
                         and out["compound"]["unionfind_disagreements"] == 0
                         and not out["planted_hill"]["failures"]
                         and not out["hill_bruteforce_vs_elimination"]["mismatches"]
                         and not out["planted_autokey"]["failures"])
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output")
    args = parser.parse_args()
    result = run()
    text = json.dumps(result, indent=1, sort_keys=True)
    if args.output:
        open(args.output, "w").write(text + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "planted_hill"}, indent=1)[:4000])
