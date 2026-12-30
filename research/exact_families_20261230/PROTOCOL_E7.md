# E7 addendum: stacked periodic layers in different alphabets

Registered December 30, 2026, after E1–E6 ran on K4 and before E7 ran on K4.
E3 covers two layers in one alphabet. This addendum covers two layers in
different alphabets, motivated by K1/K2 using the KRYPTOS tableau and by the
"layer two" phrase in K2. It is a new hypothesis, not a reported claim.

## Model

Direct alignment. Layer 1 enciphers the plaintext, layer 2 enciphers the result:

- alphabets (layer 1, layer 2) are (KRYPTOS, STD) or (STD, KRYPTOS);
- each layer is Vigenere `y = A[A(x) + k]` or Beaufort `y = A[k - A(x)]`.
  Variant Beaufort is Vigenere with a negated key, so it adds nothing;
- layer keys have periods p1 and p2 in 1–26 and are otherwise free.

Scope: every (p1, p2) with min(p1, p2) ≤ 8, eight alphabet/mode combinations.

## Test

The smaller-period key is the variable set. For each anchor and each value of
its variable, the other layer's required shift is fixed. Anchors sharing a
residue of the larger period must require the same shift. This is a binary
constraint problem, solved by exhaustive backtracking with a budget of
50 million nodes per cell. A cell over budget is "unknown", never infeasible.
For min(p1, p2) ≤ 4, also count all solutions by direct enumeration.

## Controls and decisions

- 40 planted instances (random cell, keys and K1–K3 plaintext windows) must be
  feasible. Backtracking must agree with enumeration on every cell with
  min(p1, p2) ≤ 3 for 10 random ciphertexts.
- 32 histogram shuffles (seed 2026123004) and 32 uniform strings (seed
  2026123005): number of feasible cells, as a descriptive comparison.
- Infeasible cells are eliminated within this scope. Feasible cells are only
  compatible; report the expected number of chance solutions,
  `26^min(p1,p2) * 26^-(24 - r)`, where r is the number of distinct anchor
  residues modulo max(p1, p2). No language scoring or candidate plaintext.
