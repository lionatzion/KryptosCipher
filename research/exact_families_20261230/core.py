"""Shared definitions and exact solvers for the December 30 study.

Positions are zero based. Every function takes the ciphertext as an argument so
the same code runs on K4, planted positives and randomized controls.
"""
from __future__ import annotations

from itertools import combinations, product
from math import gcd
import random

from kryptos.constants import ANCHORS, K4_CIPHERTEXT, KRYPTOS, STD

K4 = K4_CIPHERTEXT
KA = KRYPTOS
ALPHABETS = {"STD": STD, "KA": KA}
POSITIONS = tuple(sorted(ANCHORS))
WORDS = ((21, "EAST"), (25, "NORTHEAST"), (63, "BERLIN"), (69, "CLOCK"))
UNITS = tuple(a for a in range(26) if gcd(a, 26) == 1)
# Gap g lies between POSITIONS[g] and POSITIONS[g + 1].
GAP_INDEX = {(POSITIONS[g], POSITIONS[g + 1]): g for g in range(len(POSITIONS) - 1)}
W2_BREAKS = (GAP_INDEX[(33, 63)],)
W4_BREAKS = (GAP_INDEX[(24, 25)], GAP_INDEX[(33, 63)], GAP_INDEX[(68, 69)])

# Four fixed-tableau classes. Variant Beaufort is Vigenere under key negation, so
# it gives identical consistency results for any key family closed under negation.
T4 = {"STD_vigenere": ("STD", 1), "STD_beaufort": ("STD", -1),
      "KA_vigenere": ("KA", 1), "KA_beaufort": ("KA", -1)}
SIX = {"STD_vigenere": ("STD", "vigenere"), "STD_beaufort": ("STD", "beaufort"),
       "STD_variant_beaufort": ("STD", "variant_beaufort"),
       "KA_vigenere": ("KA", "vigenere"), "KA_beaufort": ("KA", "beaufort"),
       "KA_variant_beaufort": ("KA", "variant_beaufort")}


def required_shift(alphabet, plain, cipher, mode):
    """Shift k so that the stated convention maps plain to cipher."""
    p, c = alphabet.index(plain), alphabet.index(cipher)
    if mode in ("vigenere", 1):
        return (c - p) % 26
    if mode in ("beaufort", -1):
        return (c + p) % 26
    if mode == "variant_beaufort":
        return (p - c) % 26
    raise ValueError(mode)


def anchor_keys(cipher, model, anchors=ANCHORS):
    """Required shift at each anchor for a T4 or SIX model name."""
    if model in T4:
        name, mode = T4[model]
    else:
        name, mode = SIX[model]
    alphabet = ALPHABETS[name]
    return {i: required_shift(alphabet, p, cipher[i], mode) for i, p in anchors.items()}


def encrypt_letter(alphabet, plain, key, mode):
    p = alphabet.index(plain)
    if mode in ("vigenere", 1):
        return alphabet[(p + key) % 26]
    if mode in ("beaufort", -1):
        return alphabet[(key - p) % 26]
    return alphabet[(p - key) % 26]


# --------------------------------------------------------------- conflict relations
def conflicts_fixed(cipher, model, anchors=ANCHORS):
    """Pairs that may not share a key residue under a fixed tableau."""
    keys = anchor_keys(cipher, model, anchors)
    return {(i, j) for i, j in combinations(sorted(anchors), 2) if keys[i] != keys[j]}


def conflicts_any_alphabets(cipher, anchors=ANCHORS):
    """Pairs that may not share a residue with an arbitrary alphabet per residue."""
    return {(i, j) for i, j in combinations(sorted(anchors), 2)
            if (anchors[i] == anchors[j]) != (cipher[i] == cipher[j])}


def equal_pairs(cipher, anchors=ANCHORS):
    return {(i, j) for i, j in combinations(sorted(anchors), 2)
            if anchors[i] == anchors[j] and cipher[i] == cipher[j]}


# ------------------------------------------------------------ segmentation helpers
def segment_of(breaks, positions=POSITIONS):
    """Segment number of each anchor when the key phase may change at the breaks."""
    seg, out = 0, {}
    cut = set(breaks)
    for g, i in enumerate(positions):
        out[i] = seg
        if g in cut:
            seg += 1
    return out


def residues(segments, phases, period):
    return {i: (i + phases[s]) % period for i, s in segments.items()}


def feasible_pairs(conflicts, segments, period, max_segments=None):
    """Exact search over segment phases (first phase fixed at 0).

    Returns the first feasible phase tuple in lexicographic order, or None.
    A pair (i, j) in different segments t, u collides exactly when
    phase[u] - phase[t] == i - j (mod period).
    """
    nseg = max(segments.values()) + 1
    forbidden = {}
    for i, j in conflicts:
        t, u = segments[i], segments[j]
        if t == u:
            if (i - j) % period == 0:
                return None
            continue
        if t > u:
            i, j, t, u = j, i, u, t
        forbidden.setdefault((t, u), set()).add((i - j) % period)
    for rest in product(range(period), repeat=nseg - 1):
        phase = (0,) + rest
        if all((phase[u] - phase[t]) % period not in bad for (t, u), bad in forbidden.items()):
            return phase
    return None


def feasible_naive(conflicts, segments, period):
    """Independent check: assign residues directly and test every conflict pair."""
    nseg = max(segments.values()) + 1
    for rest in product(range(period), repeat=nseg - 1):
        phase = (0,) + rest
        res = residues(segments, phase, period)
        if all(res[i] != res[j] for i, j in conflicts):
            return phase
    return None


def latin_feasible(cipher, res, anchors=ANCHORS):
    """One unknown Latin-square tableau; rows chosen by residue (Opus construction)."""
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i, j in equal_pairs(cipher, anchors):
        parent[find(res[i])] = find(res[j])
    return all(find(res[i]) != find(res[j]) for i, j in conflicts_any_alphabets(cipher, anchors))


def quagmire_feasible(graph, res, samples=4000, seed=0):
    """Opus QuagmireGraph logic with an arbitrary residue label per anchor."""
    from research.opus_review.core import crt26, solve_mod

    labels = sorted(set(res.values()))
    index = {r: n for n, r in enumerate(labels)}

    def lift(form):
        row = [0] * len(labels)
        for i, c in form.items():
            row[index[res[i]]] += c
        return row

    rows = [lift(c) for c in graph.cycles]
    kernels = {q: solve_mod(rows, [0] * len(rows), len(labels), q)[1] for q in (2, 13)}
    for pair, diff in graph.distinct:
        f = lift(diff)
        if all(sum(a * b for a, b in zip(f, v)) % q == 0 for q in (2, 13) for v in kernels[q]):
            return "infeasible", {"forced_equal_letters": [list(x) for x in pair]}
    rng = random.Random(seed)
    for _ in range(samples):
        parts = []
        for q in (2, 13):
            x = [0] * len(labels)
            for v in kernels[q]:
                t = rng.randrange(q)
                x = [(a + t * b) % q for a, b in zip(x, v)]
            parts.append(x)
        x = crt26(*parts)
        keys = {i: x[index[res[i]]] for i in graph.cribs}
        found, _ = graph.witness(keys)
        if found:
            return "feasible", found
    return "open", {"samples": samples}


# ------------------------------------------------------------ modular linear algebra
def rank_solve(rows, rhs, q):
    """Gaussian elimination over GF(q). Returns (consistent, rank)."""
    m = [[v % q for v in row] + [b % q] for row, b in zip(rows, rhs)]
    nvars = len(rows[0]) if rows else 0
    r = 0
    for col in range(nvars):
        piv = next((k for k in range(r, len(m)) if m[k][col]), None)
        if piv is None:
            continue
        m[r], m[piv] = m[piv], m[r]
        inv = pow(m[r][col], -1, q)
        m[r] = [(v * inv) % q for v in m[r]]
        for k in range(len(m)):
            if k != r and m[k][col]:
                f = m[k][col]
                m[k] = [(x - f * y) % q for x, y in zip(m[k], m[r])]
        r += 1
    consistent = not any(row[-1] and not any(row[:-1]) for row in m)
    return consistent, r


def solve_basis(rows, rhs, q):
    """Particular solution and nullspace basis over GF(q), or None if inconsistent."""
    from research.opus_review.core import solve_mod
    return solve_mod(rows, rhs, len(rows[0]), q)


# ------------------------------------------------------------------- randomness
def shuffled(text, rng):
    letters = list(text)
    rng.shuffle(letters)
    return "".join(letters)


def uniform(rng, length=97):
    return "".join(rng.choice(STD) for _ in range(length))


def control_ciphertexts(n=128, shuffle_seed=2026123001, uniform_seed=2026123002):
    rs, ru = random.Random(shuffle_seed), random.Random(uniform_seed)
    return ([("shuffle_%03d" % k, shuffled(K4, rs)) for k in range(n)],
            [("uniform_%03d" % k, uniform(ru)) for k in range(n)])
