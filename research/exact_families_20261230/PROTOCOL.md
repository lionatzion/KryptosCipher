# Exact tests of untested cipher families

Registered December 30, 2026, before running any of these models on K4.
Base commit: `00d4f97`. Positions are zero based unless marked "1b".

## Why these families

The October to December work (OpenAI Astra, Gemini reports, Opus review and the
December studies) tested direct periodic keys, Gromark, recurrences, progressive
keys, plaintext feedback to lag 48, sculpture running keys and the World Clock.
It did not test Hill ciphers, compound keys, ciphertext autokey or
fixed-point-free ciphers. Its transposition tests paired plaintext anchors with
moved ciphertext letters, which conflicts with how Sanborn stated the clues.

Facts already public and recorded in this repository: K4 uses all 26 letters,
and positions 32 (S) and 73 (K) encrypt to themselves. E6 only formalizes them.

## Clue semantics (CS)

Sanborn's four clues name ciphertext letters and say what they decrypt to:
FLRV at 21–24 is EAST, QQPRNGKSS at 25–33 is NORTHEAST, NYPVTT at 63–68 is
BERLIN and MZFPK at 69–73 is CLOCK. For any letter-wise cipher, possibly with a
transposition layer, CS means:

1. Each named ciphertext letter decrypts to its stated plaintext letter.
2. Each word is contiguous and in order in the plaintext. If ciphertext
   position j maps to plaintext position g(j), then g(j+1) = g(j) + 1 inside a word.

CS2 also joins EAST to NORTHEAST and BERLIN to CLOCK as phrases. CS-identity
adds g(j) = j for every anchor (Schmeh: BERLIN starts at character 64).

## E1. Transposition routes under CS

With gather convention `T(x)[j] = x[g[j]]`, ciphertext position j holds the
letter from plaintext position g[j] in **both** layer orders. CS2 of a route
depends only on g, not on the substitution. Count routes that keep all four
words contiguous and ascending:

- incomplete columnar, widths 2–10, every column order, and their inverses
  (all orders enumerated); widths 11–48 by the lemma below, with 10,000 random
  orders per width as a check;
- rail fence, 2–96 rails, every starting phase and direction, and inverses;
- affine routes `g(j) = (a*j + b) mod 97`, a = 1–96, b = 0–96;
- every route in the workbench `route_catalog(97, 3)` used by the clock study.

Lemma to verify: if every column holds at least two letters (w ≤ 48), a run of
four consecutive read positions contains two letters from one column, whose
plaintext positions differ by w ≥ 2. Inverse routes differ by at least one
column length. Either way a four-letter word breaks.

Also report how many workbench catalog routes fix all 24 anchors. A route that
moves an anchor pairs it with a ciphertext letter the clue did not name.

## E2. Rearranged or interrupted periodic keys under CS

Any CS-consistent rearrangement moves each word as a block. A periodic key
indexed by ciphertext position is the direct model. A key indexed by plaintext
position gives each block its own phase. Skipped, repeated or restarted key
steps have the same effect. Model this as the 24 anchors, in order, split into
segments; each segment has a free phase. Find the minimum number of breaks
needed, for 0–3 breaks at any of the 23 gaps between consecutive anchors.

Named cases: **W2** (one break at 33|63; repeats the ledger's relative-phase
result as a cross-check) and **W4** (breaks at 24|25, 33|63 and 68|69).

Substitution models, strongest first:

- **T4**: fixed STD or KRYPTOS alphabets, Vigenere or Beaufort. Variant Beaufort
  equals Vigenere under key negation, so six conventions form four classes.
- **Q**: Vigenere with two unknown mixed alphabets (Quagmire I–IV). W2 and W4
  only, using the Opus exact solver approach; a result may be "open".
- **L**: one unknown Latin-square tableau. W2 and W4 only.
- **G**: an arbitrary, unrelated alphabet for each residue.

Periods 1–26. Infeasible under G implies infeasible under L, Q and T4.

## E3. Compound periodic keys

`k[i] = a[i mod p1] + b[i mod p2] (mod 26)` with direct alignment and T4.
Stacked Vigenere/Beaufort layers in one alphabet reduce to this form. Test all
pairs 2 ≤ p1 < p2 ≤ 26, and triples 2 ≤ p1 < p2 < p3 ≤ 16 with a third term.
Solve exactly over GF(2) and GF(13). Report feasibility, rank and the number of
independent checks (24 minus rank). Check pairs independently with a weighted
union-find on the bipartite residue graph. Layers with different alphabets are
out of scope.

## E4. Hill ciphers

`c = K p (mod 26)` on blocks of n letters, n = 2–13, every block offset, with
and without an added vector v. Letter numbering: STD or KRYPTOS, chosen
separately for plaintext and ciphertext. K need not be invertible for the
feasibility test. Only blocks wholly inside anchor runs are used. Each matrix
row is solved separately over GF(2) and GF(13). For feasible cells, look for an
invertible witness with 2,000 random solutions; otherwise report "open".
Check n ≤ 4 rows by brute force.

## E5. Autokey

Ciphertext autokey: `C(i) = a*P(i) + b*N(C[i-L]) + t`, with P, C, N each
numbered in STD or KRYPTOS, a and b units mod 26, t = 0–25 and L = 1–96.
Primer letters (i < L) are free. Plaintext autokey uses the same form with
`P[i-L]`, L = 1–96. Lags 1–48 repeat Astra's result as a cross-check.

## E6. Structural exclusions

- A final layer whose output uses at most 25 letters cannot produce K4.
- A direct letter-wise cipher with no fixed point at any position cannot encrypt
  S to S or K to K. This covers the Porta tableau with any key stream and
  Enigma-type reflector machines with any settings.
- For each of the six fixed conventions, list the required shifts at the 24
  anchors. Any key stream whose possible values omit one of them is excluded.

## Controls and validation

- Planted positives: K1–K3 plaintext windows with the cribs inserted, encrypted
  under random instances of every model, must be found feasible.
- Independent checks: union-find versus elimination (E3), brute force versus
  elimination (E4), scalar loops versus vectorized code (E2, E5).
- Matched controls: 128 histogram shuffles (seed 2026123001) and 128 uniform
  strings (seed 2026123002), with the 24 anchor plaintext letters kept. Run E2
  (T4 and G), E3, E4 and E5 on each. Report descriptive ranks, not significance.

## Decision rules

- Infeasible: the stated model is eliminated within its scope.
- Feasible: compatible, not supported. Report checks and control rates.
- No language scoring, candidate plaintext, completed alphabets or paid verifier.
- All searches are exhaustive. Only the Q sampling step may report "open".
- Deviations from this file are listed in the results.
