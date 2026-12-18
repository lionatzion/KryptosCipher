"""Exact joint constraints for direct decimal Gromark with two unknown alphabets.

Maps are partial letter-to-index injections, never claimed plaintext solutions.
Zero based positions are used in this API. The two alphabet permutations must be
shared by every constraint, including every additional hypothesized letter.
"""
from collections import defaultdict
from string import ascii_uppercase as AZ


def decimal_stream(seed, length=97):
    if isinstance(seed, bool) or not isinstance(seed, int) or not 0 <= seed < 100000:
        raise ValueError("Seed must be an integer in 0..99999")
    if isinstance(length, bool) or not isinstance(length, int) or length < 0:
        raise ValueError("Length must be a nonnegative integer")
    digits = [int(x) for x in f"{seed:05d}"]
    for i in range(5, length):
        digits.append((digits[i - 5] + digits[i - 4]) % 10)
    return digits[:length]


def solve_equations(equations, modulus=26, node_budget=100000):
    """Solve (plain letter, cipher letter, difference) triples over Z/modulus.

    Each side has modulus distinct letters numbered 0..modulus-1. Weighted
    union-find handles equations; exact component packing handles inequalities.
    Budget exhaustion returns unknown. It never certifies incompatibility.
    """
    if isinstance(modulus, bool) or not isinstance(modulus, int) or not 2 <= modulus <= 26:
        raise ValueError("Modulus must be an integer in 2..26")
    if isinstance(node_budget, bool) or not isinstance(node_budget, int) or node_budget < 0:
        raise ValueError("Node budget must be a nonnegative integer")
    rows = list(equations)
    for p, c, difference in rows:
        if any(isinstance(v, bool) or not isinstance(v, int) for v in (p, c, difference)):
            raise ValueError("Equation values must be integers")
        if not (0 <= p < modulus and 0 <= c < modulus):
            raise ValueError("Letter index outside alphabet")
    parent = list(range(2 * modulus))
    weight = [0] * (2 * modulus)  # index(node) - index(parent)
    active = set()

    def find(x):
        if parent[x] != x:
            old = parent[x]
            parent[x] = find(old)
            weight[x] = (weight[x] + weight[old]) % modulus
        return parent[x]

    def result(status, reason, nodes=0, maps=None):
        out = {"status": status, "reason": reason, "packing_nodes": nodes}
        if maps is not None:
            out["plain_map"], out["cipher_map"] = maps
        return out

    for p, c, difference in rows:
        c += modulus
        active.update((p, c))
        rp, rc = find(p), find(c)
        offset = (difference + weight[p] - weight[c]) % modulus
        if rp == rc:
            if offset:
                return result("incompatible", "cycle")
        else:
            parent[rc], weight[rc] = rp, offset
    groups = defaultdict(list)
    for x in sorted(active):
        groups[find(x)].append((x, weight[x]))
    parts = sorted(groups.values(), key=lambda part: (-len(part), part[0][0]))
    for part in parts:
        if len({(x // modulus, value) for x, value in part}) != len(part):
            return result("incompatible", "within_component_collision")
    if not parts:
        return result("compatible", "empty", maps=({}, {}))

    options = []
    for j, part in enumerate(parts):
        # Pin a vertex in the largest component. All global rotations are equal.
        shifts = [(-part[0][1]) % modulus] if j == 0 else range(modulus)
        choices = []
        for delta in shifts:
            placed = [(x, (value + delta) % modulus) for x, value in part]
            masks = [0, 0]
            for x, value in placed:
                masks[x // modulus] |= 1 << value
            choices.append((masks[0], masks[1], placed))
        options.append(choices)
    nodes = 0
    exhausted = False
    assignment = {}

    def visit(remaining, used_p, used_c):
        nonlocal nodes, exhausted
        if not remaining:
            return dict(assignment)
        if nodes >= node_budget:
            exhausted = True
            return None
        nodes += 1
        selected, available = None, None
        for j in remaining:
            choices = [choice for choice in options[j]
                       if not (choice[0] & used_p or choice[1] & used_c)]
            if not choices:
                return None
            if available is None or len(choices) < len(available):
                selected, available = j, choices
        rest = tuple(j for j in remaining if j != selected)
        for pmask, cmask, placed in available:
            assignment.update(placed)
            witness = visit(rest, used_p | pmask, used_c | cmask)
            if witness is not None:
                return witness
            for x, _ in placed:
                del assignment[x]
            if exhausted:
                break
        return None

    witness = visit(tuple(range(len(parts))), 0, 0)
    if witness is None:
        return result("unknown" if exhausted else "incompatible",
                      "node_budget" if exhausted else "component_packing", nodes)
    maps = ({x: value for x, value in witness.items() if x < modulus},
            {x - modulus: value for x, value in witness.items() if x >= modulus})
    if any((maps[1][c] - maps[0][p] - d) % modulus for p, c, d in rows):
        raise RuntimeError("Internal witness verification failed")
    return result("compatible", "partial_injections", nodes, maps)


def solve_seed(ciphertext, anchors, seed, sign=1, node_budget=100000):
    """Check one seed and all anchor pairs jointly; return partial witnesses."""
    if not isinstance(ciphertext, str) or not ciphertext or set(ciphertext) - set(AZ):
        raise ValueError("Ciphertext must be nonempty uppercase A to Z")
    if isinstance(sign, bool) or sign not in (-1, 1):
        raise ValueError("Sign must be +1 or -1")
    for i, letter in anchors.items():
        if isinstance(i, bool) or not isinstance(i, int) or not 0 <= i < len(ciphertext):
            raise ValueError("Anchor position outside ciphertext")
        if not isinstance(letter, str) or len(letter) != 1 or letter not in AZ:
            raise ValueError("Anchor letters must be uppercase A to Z")
    key = decimal_stream(seed, len(ciphertext))
    rows = [(AZ.index(p), AZ.index(ciphertext[i]), sign * key[i])
            for i, p in sorted(anchors.items())]
    out = solve_equations(rows, node_budget=node_budget)
    for name in ("plain_map", "cipher_map"):
        if name in out:
            out[name] = {AZ[i]: value for i, value in sorted(out[name].items())}
    out.update(seed=f"{seed:05d}", sign=sign, constraints=len(rows), is_solution=False)
    return out


def add_clues(anchors, clues, length=97):
    """Merge CLI POSITION:TEXT strings using one based starting positions."""
    merged = dict(anchors)
    added = {}
    for clue in clues:
        try:
            location, text = clue.split(":", 1)
            start = int(location) - 1
        except (ValueError, AttributeError) as exc:
            raise ValueError("Use POSITION:TEXT, for example 53:AB") from exc
        text = text.upper()
        if not text or set(text) - set(AZ) or start < 0 or start + len(text) > length:
            raise ValueError("Clue must contain A to Z and fit the ciphertext")
        for i, letter in enumerate(text, start):
            if i in merged and merged[i] != letter:
                raise ValueError(f"Conflicting letters at position {i + 1}")
            merged[i] = letter
            if i not in anchors:
                added[i] = letter
    return merged, added
