# Active research roadmap

## December 30, 2026 update

The [exact families study](../research/exact_families_20261230/README.md) closes
several gaps left by the October–December work. Results are exact within scope:

| Question | Result | Still open |
|---|---|---|
| Can a standard transposition sit under the clues? | No. Clue words must stay contiguous; columnar (w 2–48), rail fence (2–75 rails) and decimation routes all split them, whatever the substitution | Rearrangements that move whole words |
| Do key interruptions rescue short periods? | No for fixed STD/KRYPTOS tableaux: periods 1–19 fail with three jumps anywhere, 1–22 for any word rearrangement | Unknown alphabets at period 6+ |
| Two keywords stacked? | Same alphabet: every testable pair fails. Mixed KRYPTOS/STD: every cell with chance survival below 5% fails | Pairs and cells the cribs cannot test |
| Hill, autokey, Porta, Enigma, Playfair family? | Hill 2–3 (and linear 4), ciphertext autokey to lag 70, plaintext autokey 1–25 and 33–49, and all fixed-point-free or 25-letter ciphers fail | Hill n ≥ 5; long autokey lags |

Route searches must now pair each crib with the ciphertext letter Sanborn named.
The workbench `S_T`/`T_S` convention moves those letters and is retired for route
tests (see the ledger entry `route-models-pair-moved-ciphertext`).

Every fixed-tableau family tested so far fails. The open space is unknown alphabets
with a key from an independent source, clue-preserving rearrangements, and block
ciphers too large for 24 letters. Each needs a new authenticated letter or an
independently sourced key or alphabet, not a larger blind search.

### Physical model (December 30)

The [physical study](../research/physical_20261230/README.md) verified the
line-by-line layout against the K1–K4 ciphertexts and built a parametric 3D
screen with a solar model. Tableau overlays on K4's cribs showed no signal across
576 assumed shapes. The next step is measurement: a plan view for curvature,
straight-on photos for letter spacing, the front's compass bearing, and the base
height. With those, the registered test reruns on one measured screen.

## December 18, 2026 update

The [joint solver and randomized comparison](../research/joint_gromark_20261218/README.md)
are implemented and executed. All 39 decimal seeds remain compatible with the
original 24 anchors. Proposed extra letters must now fit jointly in the same two
permutations; separate single-letter compatibility is insufficient.

Across all 100,000 seeds per case, 19 of 128 histogram shuffles and 27 of 128
uniform controls had at most 39 survivors. This limits the evidential value of
the survivor count alone. It neither identifies the cipher nor eliminates it.
The full 25.7 million checks completed without budget exhaustion.

Next work should obtain independently justified alphabet construction or measured
geometry before fitting more plaintext. The joint checker can evaluate additional
clues in the existing alignment; transpositions require their own model and cannot
inherit the 39-seed restriction. The December 12 single-letter report remains valid.

## December 12, 2026 update

[The December study](../research/december_20261212/README.md) tested specific models from
each proposal below. The [ledger](HYPOTHESIS_LEDGER.json) records the exact limits.

| November question | Result | Still open |
|---|---|---|
| Decimal Gromark | No catalog alphabet works with the specified five digit recurrence and an arbitrary plaintext alphabet. | Two unrestricted alphabets allow 39 primers. Another confirmed letter could narrow them. |
| Alternating parity | All six tested affine projections through order five fail. | Other independently specified generators and nonlinear schedules. |
| Interrupted keys | Periods 1 through 22 fail for independent line starts and directions. One movable internal split still excludes 1 through 20. | Independently measured YAR and extra L geometry, or multiple interruptions justified by physical evidence. |

The following specifications reproduce the November 23 plan for context.
Freeze any additional tests and their controls before examining K4 results.

## 1. Bounded base-10 keyword Gromark

**Question:** Can a dictionary-derived ciphertext alphabet and a five-digit
base-10 recurrence fit the anchors with one arbitrary plaintext alphabet?

- Register a legally usable wordlist, its exact bytes, normalization rules and
  thematic additions. Hash both the input and the ordered deduplicated alphabet
  list. An English wordlist constrains keys, not the language of the plaintext.
- State the equation as `index_CT(C[i]) = M(P[i]) + sign*k[i] (mod 26)`, with
  sign in `{+1,-1}`, M an injective plaintext-letter mapping, and
  `k[i]=(k[i-5]+k[i-4]) mod 10`. Exhaust all 100,000 primers including leading
  zeros. Any alphabet rotation or starting offset must be registered explicitly.
- For each repeated anchor plaintext letter, the shortest circular arc containing
  its ciphertext indices must span at most **9 steps**. This is necessary for
  digits 0..9 under this equation, not a sufficient solution test.
- Check equal plaintext letters require equal M values, and different letters
  require different M values. A partial injection extends to a full permutation,
  so existence can be checked without literal enumeration of 26! alphabets.
  Unobserved mappings remain unknown; do not fill them arbitrarily to score text.
- Before running, compare the scope with
  [October S2](OPUS_K4_EXPERIMENT_PREREG.md). That campaign used fixed dictionary
  alphabet pairs, ABC/KRYPTOS combinations, and pairs of context alphabets.
  Allowing **any** plaintext alphabet for each dictionary ciphertext alphabet
  expands that scope. Dictionary-versus-dictionary overlap must be identified,
  not counted again as independent evidence.
- Require planted recoveries, a scalar/vectorized cross-check, tampering tests,
  exact survivor records and identical-budget random controls. Save any cap as
  an incomplete search. Do not promise the full campaign will take minutes.

The span filter already uses both cribs. A later BERLINCLOCK check is therefore a
withheld fitting check, not untouched validation. A hit identifies a compatible
model; it does not by itself identify every plaintext letter or prove K4 solved.

## 2. Independently specified alternating-parity generators

**Question:** Does a small, independently motivated key generator explain the
observed pairwise parity relation and the ciphertext beyond the fitted cribs?

- Specify generator equations, allowed parameter values and alphabet mapping
  before searching. Free shifts at every position are not an explanatory model.
- Treat globally alternating key parity as one hypothesis. The observed
  repeated-letter relation does not establish it. Do not ban shift then substitute
  without the universal-key assumption required by the stronger order theorem.
- Demonstrate recovery on novel seeded plaintext/key instances and rejection of
  tampered cases. Bound every free alphabet value and generator parameter.
- Report 64 unknown-only and 12 boundary quadgram scores separately, with the
  corpus hash and full-pipeline controls. Do not use the earlier -5.20 threshold
  on a different scorer. Show a comparison branch without the parity assumption.

Conditional on a completely specified substitution and parity rule, parity may
leave 13 letter choices at a position. The observed crib partition alone does
not supply that complete rule or recover unknown letters.

## 3. Masking and rearrangements beyond a constant phase change

**Question:** Can a reversible physical or positional rule produce a genuinely
different correspondence from a simple gap between intact crib blocks?

- Retain disrupted routes, interrupted key advances and measured sculpture
  alignments as hypotheses. Define gather permutations, null positions, key
  advancement and inverse reconstruction exactly. Preserve the confirmed cribs.
- A **key-index skip inside an anchor span** may interrupt the schedule while
  retaining each public plaintext/ciphertext pair. A **ciphertext null at a
  confirmed anchor position** removes a known correspondence and contradicts the
  current direct anchor model. Do not quietly treat these as the same operation.
  Any alternative alignment requires an explicit, justified mapping back to the
  original positions and synthetic controls validating that mapping.
- Record YAR/extra-L coordinates, front/back orientation, units and measurement
  uncertainty. If using clock cities or bearings, document the historical list,
  source date, origin and rounding convention. Do not invent an official city ring.
- Prove the proposed rule cannot be reduced to a single relative phase shift.
  Such shifts already fail periods 1–23 in the tested STD/KRYPTOS models with
  intact crib blocks, regardless of gap length. The old period 1–16 gap-null
  campaign is retired.
- Keep unassigned key residues explicit and retain valid sparse-collision
  constructions. Compare the complete registered search against matched controls.

## Shared reporting contract

The existing [ledger](HYPOTHESIS_LEDGER.json) keeps **status** separate from
**evidence type**. Gemini's four proposed labels map as follows:

| Proposed evidence label | Existing representation |
|---|---|
| `exact_contradiction` | `status=eliminated`, `evidence_type=exact_conflict` |
| `exhaustive_bounded_search` | `status=eliminated`, `evidence_type=exhaustive_bounded` |
| `heuristic_rejection` | `status=sampled_null` or `statistical`, with the actual scoring evidence and limits |
| `reported_unverified` | `status=unverified`, `evidence_type=reported_only` |

Retain `open` and `retired` for proposals and withdrawn interpretations. A score
rejection is not an exact impossibility proof. The reported 61.8 million campaign
remains unverified locally. No candidate is sent to a paid verifier by these plans.
