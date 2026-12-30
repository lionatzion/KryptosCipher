"""Experiments E1-E6 of PROTOCOL.md. Every function is exact within its stated scope."""
from __future__ import annotations

from collections import Counter
from itertools import combinations, islice, permutations, product
import random

import numpy as np

from kryptos.constants import ANCHORS, STD
from kryptos.primitives import route_catalog

from .core import (ALPHABETS, K4, KA, POSITIONS, SIX, T4, UNITS, W2_BREAKS, W4_BREAKS, WORDS,
                   anchor_keys, conflicts_any_alphabets, conflicts_fixed, latin_feasible,
                   quagmire_feasible, rank_solve, residues, segment_of)

N = 97
PHRASES = ((21, "EASTNORTHEAST"), (63, "BERLINCLOCK"))


# =============================================================== E1: routes under CS
def _runs(units):
    return [(start, len(word)) for start, word in units]


def cs_ok(g, units=WORDS):
    """g maps ciphertext position j to plaintext position g[j] (gather convention)."""
    return all(g[s + k + 1] == g[s + k] + 1 for s, m in _runs(units) for k in range(m - 1))


def _cs_vector(G, units):
    """G: array (routes, 97) or a dict-like with columns for the needed positions."""
    ok = np.ones(G.shape[0], dtype=bool)
    for s, m in _runs(units):
        for k in range(m - 1):
            ok &= G[:, s + k + 1] == G[:, s + k] + 1
    return ok


def columnar_gather(order, n=N):
    w = len(order)
    return [i for c in order for i in range(c, n, w)]


def _columnar_block(w, orders):
    """Vectorized gather values at all 97 positions for many column orders."""
    orders = np.asarray(orders, dtype=np.int64)
    lengths = np.array([len(range(c, N, w)) for c in range(w)])
    read_len = lengths[orders]                                   # (R, w)
    starts = np.concatenate([np.zeros((len(orders), 1), dtype=np.int64),
                             np.cumsum(read_len, axis=1)], axis=1)  # (R, w+1)
    j = np.arange(N)
    k = (j[None, :, None] >= starts[:, None, 1:]).sum(axis=2)    # column slot per position
    col = np.take_along_axis(orders, k, axis=1)
    row = j[None, :] - np.take_along_axis(starts, k, axis=1)
    gather = row * w + col
    # Inverse route: ciphertext position j takes plaintext from read position of j.
    slot = np.argsort(orders, axis=1)                            # slot of each column
    inv = np.take_along_axis(starts, slot[:, j % w], axis=1) + j[None, :] // w
    return gather, inv


def e1_routes(max_enumerated_width=10, sample_widths=range(11, 49), samples=10000, seed=2026123003):
    out = {"convention": "T(x)[j] = x[g[j]]; ciphertext position j holds plaintext letter g[j] "
                         "in either layer order", "families": {}}
    fam = out["families"]

    # Columnar, every order, both directions.
    rows = []
    for w in range(2, max_enumerated_width + 1):
        counts = {"width": w, "orders": 0, "gather_cs_words": 0, "inverse_cs_words": 0,
                  "gather_cs_phrases": 0, "inverse_cs_phrases": 0}
        all_orders = permutations(range(w))
        while True:
            chunk = list(islice(all_orders, 40000))
            if not chunk:
                break
            gth, inv = _columnar_block(w, chunk)
            counts["orders"] += len(chunk)
            counts["gather_cs_words"] += int(_cs_vector(gth, WORDS).sum())
            counts["inverse_cs_words"] += int(_cs_vector(inv, WORDS).sum())
            counts["gather_cs_phrases"] += int(_cs_vector(gth, PHRASES).sum())
            counts["inverse_cs_phrases"] += int(_cs_vector(inv, PHRASES).sum())
        rows.append(counts)
    rng = random.Random(seed)
    sampled = []
    for w in sample_widths:
        chunk = [tuple(rng.sample(range(w), w)) for _ in range(samples)]
        gth, inv = _columnar_block(w, chunk)
        sampled.append({"width": w, "random_orders": samples,
                        "gather_cs_words": int(_cs_vector(gth, WORDS).sum()),
                        "inverse_cs_words": int(_cs_vector(inv, WORDS).sum())})
    lemma = lemma_check(range(2, 49))
    fam["columnar"] = {"enumerated": rows, "sampled": sampled, "lemma": lemma}

    # Rail fence: rails 2..96, every phase of the zigzag cycle, both rail read orders.
    rail_total = rail_cs = 0
    rail_hits = []
    for r in range(2, N):
        cycle = 2 * r - 2
        for phase in range(cycle):
            rail = [((i + phase) % cycle) if ((i + phase) % cycle) < r
                    else cycle - ((i + phase) % cycle) for i in range(N)]
            for top_down in (True, False):
                g = sorted(range(N), key=lambda i: (rail[i] if top_down else -rail[i], i))
                inv = [0] * N
                for j, i in enumerate(g):
                    inv[i] = j
                for name, route in (("gather", g), ("inverse", inv)):
                    rail_total += 1
                    if cs_ok(route):
                        rail_cs += 1
                        rail_hits.append({"rails": r, "phase": phase, "top_down": top_down,
                                          "direction": name})
    fam["rail_fence"] = {"routes": rail_total, "cs_words": rail_cs, "survivors": rail_hits}

    # Affine mod 97.
    aff_total, aff_hits = 0, []
    for a in range(1, N):
        for b in range(N):
            aff_total += 1
            g = [(a * j + b) % N for j in range(N)]
            if cs_ok(g):
                aff_hits.append({"a": a, "b": b, "identity_on_anchors": all(g[i] == i for i in ANCHORS)})
    fam["affine_mod97"] = {"routes": aff_total, "cs_words": len(aff_hits),
                           "survivors_a": sorted({h["a"] for h in aff_hits}),
                           "survivors_identity_on_anchors": sum(h["identity_on_anchors"] for h in aff_hits)}

    # Workbench catalog used by the November clock study.
    cat_total, cat_cs, cat_fix, fixed_names = 0, 0, 0, []
    for name, g in route_catalog(97, 3, True):
        cat_total += 1
        cat_cs += cs_ok(g)
        inv = [0] * N
        for j, i in enumerate(g):
            inv[i] = j
        # Workbench pairs plaintext anchor i with C[inv[i]]; CS needs inv[i] == i.
        if all(inv[i] == i for i in ANCHORS):
            cat_fix += 1
            fixed_names.append(name)
    fam["workbench_catalog"] = {"routes": cat_total, "cs_words": cat_cs,
                                "routes_fixing_all_anchors": cat_fix, "fixing_names": fixed_names}
    return out


def lemma_check(widths):
    """Check the lemma's premise: every column has at least two letters."""
    return {"widths": [min(widths), max(widths)],
            "min_column_length": {w: min(len(range(c, N, w)) for c in range(w)) for w in widths},
            "premise_holds": all(min(len(range(c, N, w)) for c in range(w)) >= 2 for w in widths)}


# ============================================================ E2: interrupted keys
def conflict_matrix(pairs):
    idx = {p: n for n, p in enumerate(POSITIONS)}
    m = np.zeros((24, 24), dtype=bool)
    for i, j in pairs:
        a, b = sorted((idx[i], idx[j]))
        m[a, b] = True
    return m


def _prefix(conf, period):
    pos = np.array(POSITIONS)
    d = (pos[:, None] - pos[None, :]) % period
    H = np.zeros((24, 24, period), dtype=np.int32)
    a, b = np.nonzero(np.triu(conf, 1))
    H[a, b, d[a, b]] = 1
    P = np.zeros((25, 25, period), dtype=np.int32)
    P[1:, 1:] = H.cumsum(0).cumsum(1)
    return P


def _rect(P, a0, a1, b0, b1):
    return P[a1 + 1, b1 + 1] - P[a0, b1 + 1] - P[a1 + 1, b0] + P[a0, b0]


def break_scan(conf, period, nbreaks):
    """Feasibility of every placement of nbreaks among the 23 gaps (vectorized).

    Returns (placements, feasible_mask, first_phases). Phase of segment 0 is 0.
    """
    placements = list(combinations(range(23), nbreaks))
    P = _prefix(conf, period)
    G = np.array(placements, dtype=np.int64).reshape(len(placements), nbreaks)
    starts = np.concatenate([np.zeros((len(G), 1), dtype=np.int64), G + 1], axis=1)
    ends = np.concatenate([G, np.full((len(G), 1), 23, dtype=np.int64)], axis=1)
    nseg = nbreaks + 1
    ok_within = np.ones(len(G), dtype=bool)
    for t in range(nseg):
        r = _rect(P, starts[:, t], ends[:, t], starts[:, t], ends[:, t])
        ok_within &= r[:, 0] == 0
    F = {}
    for t, u in combinations(range(nseg), 2):
        F[(t, u)] = _rect(P, starts[:, t], ends[:, t], starts[:, u], ends[:, u]) > 0
    p = period
    if nbreaks == 0:
        ok = ok_within
        return placements, ok, [(0,) if v else None for v in ok]
    grids = np.indices((p,) * nbreaks)          # grids[k] = phase of segment k+1
    phase = [np.zeros((p,) * nbreaks, dtype=np.int64)] + [grids[k] for k in range(nbreaks)]
    ok = np.broadcast_to(ok_within.reshape((-1,) + (1,) * nbreaks), (len(G),) + (p,) * nbreaks).copy()
    for (t, u), f in F.items():
        diff = (phase[u] - phase[t]) % p
        ok &= ~f[:, diff]
    flat = ok.reshape(len(G), -1)
    feasible = flat.any(axis=1)
    first = []
    for n in range(len(G)):
        if feasible[n]:
            k = int(np.argmax(flat[n]))
            first.append((0,) + tuple(int(x) for x in np.unravel_index(k, (p,) * nbreaks)))
        else:
            first.append(None)
    return placements, feasible, first


def specific_breaks(conf, period, breaks):
    placements, feasible, first = break_scan(conf, period, len(breaks))
    k = placements.index(tuple(breaks))
    return bool(feasible[k]), first[k]


def min_breaks(conf, period, max_breaks=3):
    for b in range(max_breaks + 1):
        placements, feasible, first = break_scan(conf, period, b)
        if feasible.any():
            k = int(np.argmax(feasible))
            return {"min_breaks": b, "feasible_placements": int(feasible.sum()),
                    "placements": len(placements),
                    "example_breaks_after_1b": [POSITIONS[g] + 1 for g in placements[k]],
                    "example_phases": list(first[k])}
    return {"min_breaks": None, "note": f"infeasible with up to {max_breaks} breaks"}


def e2_models(cipher):
    models = {name: conflict_matrix(conflicts_fixed(cipher, name)) for name in T4}
    models["G_any_alphabets"] = conflict_matrix(conflicts_any_alphabets(cipher))
    return models


def e2_min_breaks(cipher, periods=range(1, 27), max_breaks=3):
    out = {}
    for name, conf in e2_models(cipher).items():
        out[name] = {p: min_breaks(conf, p, max_breaks) for p in periods}
    return out


def e2_named(cipher=K4, periods=range(1, 27), q_samples=4000):
    """W2 and W4 under T4, G, L and Q. Partition caching makes L and Q exhaustive."""
    from research.opus_review.core import QuagmireGraph
    graph = QuagmireGraph(cipher=cipher, cribs=ANCHORS)
    models = e2_models(cipher)
    out = {}
    for label, breaks in (("W2", W2_BREAKS), ("W4", W4_BREAKS)):
        segs = segment_of(breaks)
        rows = []
        for p in periods:
            row = {"period": p}
            for name, conf in models.items():
                ok, phases = specific_breaks(conf, p, breaks)
                row[name] = {"feasible": ok, "phases": list(phases) if ok else None}
            # L and Q only where G is feasible; G infeasible implies both infeasible.
            cache_l, cache_q = {}, {}
            l_ok = q_status = None
            q_detail = None
            if row["G_any_alphabets"]["feasible"]:
                l_ok, q_status = False, "infeasible"
                open_seen = False
                for rest in product(range(p), repeat=len(breaks)):
                    phase = (0,) + rest
                    res = residues(segs, phase, p)
                    key = frozenset(frozenset(i for i in res if res[i] == r) for r in set(res.values()))
                    if key not in cache_l:
                        cache_l[key] = latin_feasible(cipher, res)
                    if not cache_l[key]:
                        continue
                    l_ok = True
                    if any(row[n]["feasible"] for n in T4):
                        q_status, q_detail = "feasible", {"via": "fixed tableau witness"}
                        break
                    if key not in cache_q:
                        cache_q[key] = quagmire_feasible(graph, res, samples=q_samples, seed=p)
                    status, detail = cache_q[key]
                    if status == "feasible":
                        q_status, q_detail = "feasible", {"phases": list(phase),
                                                          "plain_alphabet": detail["plain_alphabet"],
                                                          "cipher_alphabet": detail["cipher_alphabet"]}
                        break
                    if status == "open":
                        open_seen = True
                if q_status == "infeasible" and open_seen:
                    q_status = "open"
                if not l_ok:
                    q_status = "infeasible"
            else:
                l_ok, q_status = False, "infeasible"
            row["L_latin_square"] = {"feasible": l_ok}
            row["Q_unknown_alphabets"] = {"status": q_status, "detail": q_detail,
                                          "partitions_checked": len(cache_q)}
            rows.append(row)
        out[label] = rows
    return out


# ================================================================ E3: compound keys
def compound_rows(periods, positions=POSITIONS):
    offsets = np.cumsum([0] + list(periods))
    rows = []
    for i in positions:
        row = [0] * int(offsets[-1])
        for n, p in enumerate(periods):
            row[offsets[n] + i % p] = 1
        rows.append(row)
    return rows


def compound_feasible(keys, periods):
    rows = compound_rows(periods)
    rhs = [keys[i] for i in POSITIONS]
    ok2, r2 = rank_solve(rows, rhs, 2)
    ok13, r13 = rank_solve(rows, rhs, 13)
    return {"feasible": ok2 and ok13, "rank_mod2": r2, "rank_mod13": r13,
            "checks_mod13": 24 - r13}


def compound_unionfind(keys, p1, p2):
    """Independent check: a[r] - b'[s] = k with b' = -b, weighted union-find mod 26."""
    parent, pot = {}, {}

    def find(x):
        if x not in parent:
            parent[x], pot[x] = x, 0
        if parent[x] == x:
            return x
        root = find(parent[x])
        pot[x] = (pot[x] + pot[parent[x]]) % 26
        parent[x] = root
        return root

    for i in POSITIONS:
        a, b, k = ("A", i % p1), ("B", i % p2), keys[i]
        ra, rb = find(a), find(b)
        # value(node) = value(root) + pot[node]; need value(a) - value(b) = k.
        if ra == rb:
            if (pot[a] - pot[b]) % 26 != k:
                return False
        else:
            parent[ra] = rb
            pot[ra] = (k + pot[b] - pot[a]) % 26
    return True


def e3_compound(cipher=K4, max_pair=26, max_triple=16):
    out = {"pairs": {}, "triples": {}}
    for name in T4:
        keys = anchor_keys(cipher, name)
        pairs = []
        for p1, p2 in combinations(range(2, max_pair + 1), 2):
            r = compound_feasible(keys, (p1, p2))
            uf = compound_unionfind(keys, p1, p2)
            if uf != r["feasible"]:
                raise RuntimeError(f"union-find disagreement {name} {p1} {p2}")
            pairs.append({"p1": p1, "p2": p2, **r})
        triples = []
        for ps in combinations(range(2, max_triple + 1), 3):
            triples.append({"periods": list(ps), **compound_feasible(keys, ps)})
        out["pairs"][name] = pairs
        out["triples"][name] = triples
    return out


# ===================================================================== E4: Hill
def hill_blocks(n, offset, anchors=ANCHORS):
    blocks = []
    for s in range(offset, N - n + 1, n):
        if all(s + k in anchors for k in range(n)):
            blocks.append(s)
    return blocks


def hill_cell(cipher, n, offset, pa, ca, affine, samples=2000, seed=0, anchors=ANCHORS):
    blocks = hill_blocks(n, offset, anchors)
    if not blocks:
        return {"blocks": 0, "feasible": True, "invertible": "unconstrained"}
    P = [[pa.index(anchors[s + k]) for k in range(n)] + ([1] if affine else []) for s in blocks]
    rows_ok, bases = True, []
    for r in range(n):
        rhs = [ca.index(cipher[s + r]) for s in blocks]
        sol = {}
        for q in (2, 13):
            from research.opus_review.core import solve_mod
            got = solve_mod(P, rhs, len(P[0]), q)
            if got is None:
                rows_ok = False
                break
            sol[q] = got
        if not rows_ok:
            break
        bases.append(sol)
    if not rows_ok:
        return {"blocks": len(blocks), "feasible": False, "invertible": False}
    rng = random.Random(seed)
    for _ in range(samples):
        K = []
        for sol in bases:
            parts = []
            for q in (2, 13):
                part, basis = sol[q]
                x = list(part)
                for v in basis:
                    t = rng.randrange(q)
                    x = [(a + t * b) % q for a, b in zip(x, v)]
                parts.append(x)
            K.append([(13 * a + 14 * b) % 26 for a, b in zip(*parts)])
        M = np.array([row[:n] for row in K], dtype=np.int64)
        if _det_unit(M):
            return {"blocks": len(blocks), "feasible": True, "invertible": True,
                    "witness_matrix": M.tolist(), "witness_vector": [row[n] for row in K] if affine else None}
    return {"blocks": len(blocks), "feasible": True, "invertible": "open"}


def _det_mod(M, q):
    M = [[int(x) % q for x in row] for row in M]
    n, det = len(M), 1
    for c in range(n):
        piv = next((r for r in range(c, n) if M[r][c]), None)
        if piv is None:
            return 0
        if piv != c:
            M[c], M[piv] = M[piv], M[c]
            det = -det
        det = det * M[c][c] % q
        inv = pow(M[c][c], -1, q)
        for r in range(c + 1, n):
            f = M[r][c] * inv % q
            M[r] = [(x - f * y) % q for x, y in zip(M[r], M[c])]
    return det % q


def _det_unit(M):
    return _det_mod(M, 2) != 0 and _det_mod(M, 13) != 0


def hill_bruteforce(cipher, n, offset, pa, ca, affine, anchors=ANCHORS):
    """Independent row enumeration for small n: does every row have a solution?"""
    blocks = hill_blocks(n, offset, anchors)
    if not blocks:
        return True
    width = n + (1 if affine else 0)
    P = np.array([[pa.index(anchors[s + k]) for k in range(n)] + ([1] if affine else [])
                  for s in blocks], dtype=np.int64)
    cand = np.array(list(product(range(26), repeat=width)), dtype=np.int64)  # (26^w, w)
    vals = (cand @ P.T) % 26                                                # (26^w, B)
    for r in range(n):
        rhs = np.array([ca.index(cipher[s + r]) for s in blocks])
        if not (vals == rhs).all(axis=1).any():
            return False
    return True


def e4_hill(cipher=K4, sizes=range(2, 14), samples=2000):
    rows = []
    for n in sizes:
        for offset in range(n):
            for (pn, pa), (cn, ca) in product(ALPHABETS.items(), ALPHABETS.items()):
                for affine in (False, True):
                    cell = hill_cell(cipher, n, offset, pa, ca, affine, samples, seed=n * 1000 + offset)
                    rows.append({"n": n, "offset": offset, "plain_numbering": pn,
                                 "cipher_numbering": cn, "affine": affine, **cell})
    return rows


# =================================================================== E5: autokey
def e5_ciphertext_autokey(cipher=K4, lags=range(1, 97)):
    """C(i) = a*P(i) + b*N(C[i-L]) + t; each anchor i >= L is a full check."""
    rows = []
    for (pn, pa), (cn, ca), (nn, na) in product(ALPHABETS.items(), repeat=3):
        for L in lags:
            idx = [i for i in POSITIONS if i >= L]
            if not idx:
                rows.append({"P": pn, "C": cn, "N": nn, "lag": L, "checked_anchors": 0,
                             "feasible_tuples": 12 * 12 * 26})
                continue
            x = np.array([pa.index(ANCHORS[i]) for i in idx])
            y = np.array([ca.index(cipher[i]) for i in idx])
            z = np.array([na.index(cipher[i - L]) for i in idx])
            feasible = []
            for a, b in product(UNITS, UNITS):
                t = (y - a * x - b * z) % 26
                if (t == t[0]).all():
                    feasible.append({"a": a, "b": b, "t": int(t[0])})
            rows.append({"P": pn, "C": cn, "N": nn, "lag": L, "checked_anchors": len(idx),
                         "feasible_tuples": len(feasible), "examples": feasible[:5]})
    return rows


def plaintext_autokey_feasible(cipher, L, pa, ca, na, a, b, anchors=ANCHORS):
    """Vector over t: C(i) = a*P(i) + b*N(P[i-L]) + t.

    Each residue chain mod L is determined by one letter; with a and b units the
    step map is a bijection, so the earliest anchor fixes the chain and later
    anchors are checked by forward propagation through unknown positions.
    """
    ainv = pow(a, -1, 26)
    to_na = np.array([na.index(c) for c in pa])          # P-number -> N-number
    ok = np.ones(26, dtype=bool)
    tvec = np.arange(26)
    for r in range(L):
        chain = list(range(r, N, L))
        known = [i for i in chain if i in anchors]
        if len(known) < 2:
            continue
        start = chain.index(known[0])
        cur = np.full(26, pa.index(anchors[known[0]]))     # P-number per t
        for i in chain[start + 1:]:
            cur = (ainv * (ca.index(cipher[i]) - b * to_na[cur] - tvec)) % 26
            if i in anchors:
                ok &= cur == pa.index(anchors[i])
    return ok


def e5_plaintext_autokey(cipher=K4, lags=range(1, 97)):
    rows = []
    for (pn, pa), (cn, ca), (nn, na) in product(ALPHABETS.items(), repeat=3):
        for L in lags:
            count, examples = 0, []
            for a, b in product(UNITS, UNITS):
                ok = plaintext_autokey_feasible(cipher, L, pa, ca, na, a, b)
                count += int(ok.sum())
                for t in np.nonzero(ok)[0][:1]:
                    if len(examples) < 5:
                        examples.append({"a": a, "b": b, "t": int(t)})
            rows.append({"P": pn, "C": cn, "N": nn, "lag": L, "feasible_tuples": count,
                         "examples": examples})
    return rows


# ================================================================ E6: structural
def e6_structural(cipher=K4):
    counts = Counter(cipher)
    fixed = [i for i in POSITIONS if cipher[i] == ANCHORS[i]]
    shifts = {}
    for name, (an, mode) in SIX.items():
        keys = anchor_keys(cipher, name)
        values = sorted(set(keys.values()))
        shifts[name] = {"required_values": values, "count": len(values),
                        "max": max(values), "min": min(values),
                        "digit_stream_0_9_possible": max(values) <= 9,
                        "values_0_11_possible": max(values) <= 11,
                        "values_0_23_possible": max(values) <= 23,
                        "values_1_24_possible": min(values) >= 1 and max(values) <= 24,
                        "shortest_cyclic_window": _cyclic_window(values)}
    return {"distinct_letters": len(counts), "missing_letters": sorted(set(STD) - set(counts)),
            "fixed_points_1b": [{"position_1b": i + 1, "letter": cipher[i]} for i in fixed],
            "required_shifts": shifts}


def _cyclic_window(values):
    """Length of the shortest cyclic arc of Z/26 containing every value."""
    vals = sorted(set(values))
    if len(vals) == 1:
        return 1
    gaps = [(vals[(k + 1) % len(vals)] - vals[k]) % 26 for k in range(len(vals))]
    return 26 - max(gaps) + 1
