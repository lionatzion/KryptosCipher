# Joint Gromark constraints and randomized controls

December 18, 2026. **No additional confirmed plaintext or K4 solution.** The solver
reproduces the 39 surviving decimal seeds and checks all proposed extra letters
together in one pair of alphabet permutations. The randomized results provide
limited support for treating the survivor count itself as evidence for this model.

## Executed results

Each control preserves the 24 public plaintext letters and their original positions.
Every case searches all 100,000 five digit seeds, not just K4's 39 survivors.

| Ciphertext family | Cases | Minimum seeds | Median seeds | Maximum seeds | Cases with at most K4's 39 |
|---|---:|---:|---:|---:|---:|
| K4 | 1 | 39 | 39 | 39 | 1 |
| Histogram preserving shuffles | 128 | 0 | 388 | 11,413 | 19 of 128 |
| Uniform random letters | 128 | 0 | 374.5 | 11,009 | 27 of 128 |

All **25,700,000 seed/case checks** completed with zero budget exhaustion. K4 has
fewer compatible seeds than the control medians, but control strings with as few
or fewer are not unusual in these samples. The registered inclusive lower-tail
ranks, using `(1 + count) / 129`, are **0.1550** for shuffles and **0.2171** for
uniform controls. Both tails and all per-case counts are recorded in
[randomized_controls.json](results/randomized_controls.json).

These are descriptive ranks conditional on a previously selected cipher model.
They are not probabilities that Gromark is correct, and they do not eliminate the
model. Counting seeds also does not count independent constructions or full keys:
the two unknown alphabets retain substantial freedom. No alphabet was filled to
produce a preferred sentence, and no language scorer or paid verifier was used.

The [protocol](PROTOCOL.md) was committed at
[`52b7755`](https://github.com/lionatzion/KryptosCipher/commit/52b7755e361c7224e1eb73749b02a8952a784c8d)
before generating the new randomized outcomes. Inputs use independent random streams
2026121801 and 2026121802 and are included in full for replay.

## Why joint constraints matter

For seed **10319**, the hypothetical assignments **position 1 = A** and
**position 6 = B** each pass independently with the existing anchors. They fail
when required together. Both ciphertext positions contain O and both key digits
are 1, so both plaintext letters would need the same alphabet index. Distinct
letters cannot share an index in a permutation.

This is a deliberately inconsistent test, not a proposed plaintext. It proves why
intersecting the December single-letter lookup results is insufficient. The new
solver handles phrases, overlapping consistent clues and multiple separate clues
using one shared assignment.

## Model and algorithm

The direct model is `C_index(cipher[i]) - P_index(plain[i]) = k[i] mod 26`, with
`k[i] = (k[i-5] + k[i-4]) mod 10`. Both alphabets are independent permutations.
The first five digits are the seed, including leading zeros. Reflecting both
alphabet index maps covers the negative sign without duplicating the seed scan.

The Python reference uses weighted union-find to solve difference equations.
The C++17 scanner independently propagates graph potentials. A component has one
free translation. Both implementations test translations that keep indices
distinct on each alphabet, including collisions between separate components.
One component is pinned to remove simultaneous rotation. Partial injections can
always be completed independently into full alphabet permutations.

Each returned witness contains only assigned letter indices. It is a certificate
of compatibility, not recovered plaintext. Queries use the 39 seeds validated by
the complete K4 scan. Randomized controls always scan the entire 100,000-seed
universe. The 100,000-node packing cap returns `unknown` if exhausted; it never
turns an incomplete search into an exclusion. No such cases occurred in this run.

## Use and reproduction

From the repository root, install the workbench with
`python -m pip install -e '.[test]'`. Python 3.11 or newer is required. The
reference solver and individual clue queries use only the standard library.
Compiled validation and randomized replay require a C++17 compiler; set `CXX`
to its executable path if necessary.

```bash
# Original 24 anchors, all 39 seeds, with partial feasibility witnesses.
python -m research.joint_gromark_20261218.run solve --output out/local/joint-baseline.json

# Deliberately inconsistent example for one seed. Clue positions are one based.
python -m research.joint_gromark_20261218.run solve --seed 10319 \
  --clue 1:A --clue 6:B --output out/local/joint-example.json

# A hypothetical consecutive phrase; this is an example input, not a discovery.
python -m research.joint_gromark_20261218.run solve \
  --clue 53:AB --output out/local/joint-phrase.json

# Unit controls, full single-letter regression and committed evidence audit.
python -m unittest discover -s tests -v
python -m research.joint_gromark_20261218.validate --output out/local/joint-validation.json
python -m research.joint_gromark_20261218.audit

# Replay all 25.7 million control checks and compare exact per-case status hashes.
python -m research.joint_gromark_20261218.audit --replay
```

Use `--clue POSITION:TEXT` repeatedly to add constraints. Contradictions with
confirmed anchors or overlapping clues are input errors. Successful queries report
compatible, incompatible and unknown seeds explicitly; zero compatible seeds only
exclude that collection of hypothetical letters within this model and alignment.

To write fresh control output without comparing it to the committed result:

```bash
python -m research.joint_gromark_20261218.run controls \
  --inputs research/joint_gromark_20261218/inputs/controls.json \
  --output out/local/joint-controls.json
```

`prepare-controls --output out/local/joint-inputs.json` regenerates the registered
inputs. Replay normally uses the frozen strings so it does not depend on random
library changes. Elapsed times and toolchain metadata can differ; status hashes,
case counts and summaries must match. The production controls are replayed on
request; CI runs the unit suite, evidence audit and complete single-letter check.

## Validation and evidence

- All 70 project tests pass, including 14 joint solver tests.
- The reference agrees with exhaustive permutation search on 120 small systems.
- Sixteen seeded complete-message controls recover feasible alphabet assignments,
  covering both shift signs. Tests cover inconsistent joint clues, packing
  failures, alphabet relabeling, invalid inputs and explicit budget exhaustion.
- Python and C++ both reproduce all **74,022** unknown-position single-letter
  seed/cell decisions from the frozen December table. The 936 fixed anchor
  predictions are also checked.
- The compiled baseline scans all 100,000 seeds and reproduces the exact 39-seed
  list. During the production controls, the Python reference cross-checks **12,220**
  selected seed/case decisions, including compatible witnesses. None are incomplete.

See [validation.json](results/validation.json), [baseline.json](results/baseline.json),
[control inputs](inputs/controls.json), [test output](results/tests.txt) and
[MANIFEST.json](MANIFEST.json). Every control records counts and a SHA-256 of its
ordered 100,000-character status string; `audit --replay` verifies these hashes.
The original December 12 artifacts remain unchanged.

## Implication for the next search

The joint checker is ready for independently justified alphabet constraints or
authenticated additional letters. The 39-seed count alone does not justify a
large unconstrained English optimization campaign. Physical YAR/extra-L rules
still need measured inputs and a registered construction; rules that rearrange
the original alignment require a separate model rather than this seed list.
