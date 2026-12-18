# Joint decimal Gromark constraints and randomized controls

Registered December 18, 2026, before generating or inspecting the new randomized
outcomes. Base repository commit: `5976eaea5918bc23d0628425cd42158d4cf88cf2`.

## Model and questions

Keep original K4 alignment. Generate 97 decimal digits from a five digit seed,
including leading zeros, with `k[i] = (k[i-5] + k[i-4]) mod 10`. Require
`C_index(cipher[i]) - P_index(plain[i]) = k[i] mod 26`, where P and C are independent
permutations of the alphabet. Negating both index maps covers the negative sign;
do not count this symmetry as an independent seed. Fix one connected component's
origin to zero to remove simultaneous alphabet rotation.

All public anchors and all additional user supplied pairs must hold together in
the same two permutations. Additional letters are hypotheses unless independently
authenticated. Return partial maps as feasibility witnesses, not completed English
plaintext. Unobserved letters remain unassigned. A collision or inconsistent cycle
rejects a seed; packing disjoint component translations enforces global injectivity.

1. Reproduce the 39 seeds from the December 12 study, then test multiple additional
   letters jointly. Check single-letter behavior against its frozen prediction table.
2. Measure the number of feasible seeds under two explicitly defined random null
   families. This measures model flexibility, not the probability that K4 uses it.

## Frozen random experiment

- 128 independent shuffles of the complete K4 ciphertext, preserving its histogram.
- 128 independent strings of 97 uniform A to Z letters.
- Independent Python `random.Random` streams: shuffle seed `2026121801`, uniform
  seed `2026121802`. Store every generated ciphertext and its SHA-256.
- Keep the original 24 anchor plaintext letters and their positions in every case.
  Do not plant their ciphertext values or restrict controls to the 39 K4 seeds.
- Scan all 100,000 seeds for K4 and each control: 25,700,000 seed/case checks.
- At most 100,000 packing search nodes per seed. Record budget exhaustion as
  `unknown`, never as incompatible. If any occur, report survivor count intervals
  and withhold point ranks for that family. No early stopping based on results.
- Primary statistic: number of compatible seeds. Report minimum, median, maximum,
  and counts below/equal/above K4 per family. Report both inclusive empirical tails
  `(1 + count)/(128 + 1)`. They are descriptive ranks conditional on this selected
  model, not corrected discovery probabilities. No significance cutoff or pooling
  of the two families. No English scores, word guesses or verifier submissions.

## Validation and reproducibility

Validate before the production controls: planted complete alphabet examples,
independent brute force over small alphabets, inconsistent joint constraints that
pass separately, negative-sign symmetry, alphabet relabeling invariance, and a
Python/C++ cross-check. Test unknown status under an intentional zero node budget.
The Python reference uses weighted union-find; the C++ scanner uses graph traversal.
Both independently enforce permutation injectivity across components.

Save the 39-seed baseline, the jointly inconsistent demonstration, control inputs,
per-case counts, rejection reasons and hashes of the ordered per-seed status strings.
Publish source/input/output hashes, exact commands, toolchain and elapsed times.
Replay controls from the committed input strings rather than regenerating them with
an unspecified random library. Do not update the December 12 frozen artifacts.
