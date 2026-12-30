# Exact tests of untested K4 cipher families

December 30, 2026. **No K4 solution and no new plaintext.** This study reviews the
October–December work by OpenAI (Astra), Gemini and Opus, then tests seven cipher
families that earlier work had not covered. Each result is exact within its
stated scope, uses no language scoring and sends nothing to a paid verifier.

The [protocol](PROTOCOL.md) was committed at `7a3fdc6` before any K4 run. The
[E7 addendum](PROTOCOL_E7.md) was committed at `1e394ec`, after E1–E6 and before E7.

## Decisions

| # | Family | Eliminated | Still open |
|---|---|---|---|
| E1 | Standard transpositions with **any** letter-wise substitution | Columnar widths 2–48, every order and direction; rail fence 2–75 rails; affine routes mod 97 except shifts; every non-identity workbench route | Width 49+, and rearrangements that keep each clue word whole (E2) |
| E2 | Periodic keys with skips, restarts or clue-preserving rearrangement | Fixed STD/KRYPTOS tableaux: periods 1–19 with up to 3 key jumps anywhere; 1–22 for any rearrangement of the four words. Unknown alphabets: 1–5 | Longer periods; unknown alphabets at 6+ |
| E3 | Compound keys (two or three stacked periodic keys, one alphabet) | Every pair with ≥2 independent checks; every pair with both periods ≤13; K1–K3 keyword lengths 7+8, 7+10, 8+10 | Pairs with no checks (the cribs cannot test them) |
| E4 | Hill ciphers | All 2×2 and 3×3; linear 4×4; 10 of 16 affine 4×4 cells | n ≥ 5: fewer equations than unknowns |
| E5 | Autokey | Ciphertext autokey, lags 1–70; plaintext autokey, lags 1–25 and 33–49 (wider scope than Astra) | Plaintext lags 26–32 and 50+; ciphertext lags 71+ |
| E6 | Ciphers that cannot produce K4's letters | Porta (any key stream); Enigma-type machines; Playfair, two-square, four-square and 5×5 Bifid as the last layer; in a fixed tableau, any key stream whose shifts stay inside a run of fewer than 20 consecutive values, including digits 0–9 and base-12 values used directly as shifts | Unknown alphabets |
| E7 | Two periodic layers in **different** alphabets | All 2,416 cells with meaningful constraint (min period ≤8) | Cells with a period of 17 or more |

## What is new

1. **Clue wording excludes standard transpositions.** Sanborn's clues name
   ciphertext letters: NYPVTT decrypts to BERLIN. A transposition sends ciphertext
   position j to plaintext position g(j) in either layer order, so each clue word
   must map to consecutive plaintext positions. None of 4,037,912 columnar orders
   (widths 2–10, both directions) does this. A lemma extends it to width 48: two
   letters from one column always land w positions apart. Only cyclic shifts,
   identity-like rail fences (76+ rails) and the identity route survive.
2. **Earlier route searches tested excluded models.** The workbench pairs a
   plaintext anchor with ciphertext letter `C[inv[i]]`. Only the identity route in
   its 71-route catalog fixes all 24 anchors. The November clock-route results
   remain correct as bounded searches, but their non-identity routes contradict the
   clue wording. Future route tests must keep the named ciphertext letters.
3. **Interruptions do not rescue short periods.** With fixed alphabets, three key
   jumps placed anywhere still leave periods 1–19 impossible. The single break
   between blocks (W2) reproduces the ledger's 1–23 relative-phase result
   exactly, a direct cross-check.
4. **K4 is not two keywords added together.** Stacked same-alphabet layers fail at
   every pair the cribs can test, and mixed KRYPTOS/STD layers (E7) fail at every
   cell where chance survival is below 5%.
5. **Hill, Porta, Enigma, Playfair-family and Gronsfeld/decimal keys in a fixed
   tableau are excluded** by exact arguments with explicit scopes.

## Matched controls

256 controls keep the 24 anchor letters: 128 histogram shuffles (seed 2026123001)
and 128 uniform strings (seed 2026123002). E7 used 32 + 32 (seeds 2026123004–05).
Ranks are descriptive, not significance tests. [summary.json](results/summary.json)
holds both tails for every statistic.

| Statistic | K4 | Shuffle median (range) | Uniform median (range) |
|---|---:|---:|---:|
| E2 fixed-tableau periods blocked with ≤3 jumps (STD Vigenere) | 20 | 20 (18–21) | 20 (18–21) |
| E2 same, KRYPTOS Beaufort | 19 | 20 (18–21) | 20 (17–21) |
| E2 arbitrary alphabets, periods blocked | 3 | 3 (2–5) | 3 (2–5) |
| E3 feasible compound pairs (STD Vigenere) | 118 | 119 (118–123) | 118.5 (118–121) |
| E4 feasible constrained Hill cells | 344 | 343 (342–348) | 343 (342–348) |
| E5 smallest feasible ciphertext-autokey lag | 71 | 71 (70–72) | 71 (70–72) |
| E7 feasible stacked cells | 275 | 259.5 (216–284) | 259 (226–287) |

K4 looks like random text under every family here. The exclusions hold because
the planted positives always pass while K4 fails; the controls show these
families leave no unusual trace in K4. The lowest rank is KRYPTOS Beaufort in E2
(16 of 128 shuffles at or below K4): a mild, unremarkable value.

## Review of the earlier OpenAI and Gemini work

- **Reproduced.** All 70 project tests pass. The December audit replay matches
  every recorded hash. The joint Gromark replay re-ran all 25.7 million checks and
  matched all 257 case hashes. Astra's plaintext-feedback counts for lags 1–48 are
  reproduced exactly by independent code.
- **Corrected.** Route experiments paired anchors with ciphertext letters the clues
  did not name (finding 2). The ledger now records this as a methodological
  correction, not a reversal.
- **Extended.** Astra's feedback test assumed coefficients ±1 and one numbering.
  E5 allows any unit coefficients and independent key numbering, and extends the
  lags to 96. The Gemini 61.8 million campaign remains unverified; nothing here
  depends on it.

## New hypotheses this leaves

The exact eliminations narrow K4 to families that the cribs cannot test alone:

- **H1. Mixed or unknown alphabets with a non-periodic key.** Every fixed-tableau
  family tested so far fails. Unknown alphabets with a key from an independent
  source (running text, a sculpture-derived sequence) remain open. Test: any
  pre-declared key source through the [joint solver](../joint_gromark_20261218/README.md).
- **H2. Clue-preserving rearrangement with unknown alphabets.** Moving whole words
  (strips, block moves, nulls) survives at periods 6+ with unknown alphabets. The
  RR Auction description of plaintext strips taped out of order is not evidence of a
  cipher stage, but a measured strip layout would make this testable.
- **H3. Larger block ciphers.** Hill n ≥ 5 cannot be tested from 24 letters. One
  more authenticated letter inside a crib-adjacent block would test n = 5 directly.

Each needs an independent constraint, not a larger blind search.

## Reproduction

From the repository root, with the workbench installed (`python -m pip install -e '.[test]'`):

```bash
python -m research.exact_families_20261230.validate --output out/local/ef-validation.json
python -m research.exact_families_20261230.run k4 --output-dir out/local/exact_families
python -m research.exact_families_20261230.run controls --output out/local/ef-controls.json
python -m research.exact_families_20261230.e7 validate --output out/local/e7-validation.json
python -m research.exact_families_20261230.e7 k4 --output out/local/e7.json
python -m research.exact_families_20261230.e7 controls --output out/local/e7-controls.json
python -m unittest tests.test_exact_families -v
```

The K4 run takes about 70 seconds; the 256 controls take about 20 minutes on four
cores. Results are deterministic apart from timing fields. [MANIFEST.json](MANIFEST.json)
lists SHA-256 hashes for code, protocols and results.

## Files

| File | Content |
|---|---|
| [results/e1_routes.json](results/e1_routes.json) | Route counts per family and width |
| [results/e2_interrupted.json](results/e2_interrupted.json) | Minimum jumps per period and model; W2/W4 with unknown alphabets |
| [results/e3_compound.json](results/e3_compound.json) | Every pair and triple with ranks and checks |
| [results/e4_hill.json](results/e4_hill.json) | Every Hill cell, with invertible witnesses where feasible |
| [results/e5_autokey.json](results/e5_autokey.json) | Ciphertext and plaintext autokey by lag and numbering |
| [results/e6_structural.json](results/e6_structural.json) | Letter set, fixed points, required shifts |
| [results/e7_stacked.json](results/e7_stacked.json) | Every stacked-layer cell |
| [results/controls.json](results/controls.json), [results/e7_controls.json](results/e7_controls.json) | Control strings, hashes and outcomes |
| [results/validation.json](results/validation.json), [results/e7_validation.json](results/e7_validation.json) | Planted positives and cross-checks |
