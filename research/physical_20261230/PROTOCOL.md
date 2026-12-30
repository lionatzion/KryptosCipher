# Light and sight-line overlay test

Registered December 30, 2026, before matching any overlay against K4's cribs.
Base commit: `7c53e32`. Lines are 1-based; columns are 0-based in reading order.

## Question

The cipher half and the tableau half are two parts of one S-shaped, see-through
copper screen. Light from the sun, or a line of sight, can pass through a
tableau letter and land on a cipher letter. Do such overlays put tableau letters
on K4's 24 crib cells that reveal the plaintext or the key?

K1 opens "Between subtle shading and the absence of light lies the nuance of
iqlusion", and Scheidt described K4 as using a masking technique. Neither is
evidence that an overlay exists; this test asks whether one could.

## Fixed inputs

- Cipher lines 15–28: K3 with its "?", then K4, 31 characters per line (lines
  25–28 documented, 15–24 inferred). K4's cribs lie on lines 26–28.
- Tableau: the transcript if obtained before the K4 run; otherwise the
  reconstruction in `layout.py` (header, rows A–Z of the KRYPTOS alphabet, repeated
  header, extra L ending line 15). Any correction made from the transcript is listed.
- No photographs. The screen is unmeasured, so geometry is a parameter grid.

## Geometry family

Two vertical circular arcs of opposite curvature, each half of the length.
Grid: length 18, 20, 22 ft; height 10, 11, 12 ft; bend per half 15–120° in 15°
steps; top/bottom margin 0.5 or 1.0 ft; end margin 0.25 or 0.75 ft; gap at the
middle 0 or 0.5 ft: 576 screens. Text fills 28 lines by 31 columns per half; the
tableau half is mirrored. Orientation and S handedness only rotate or reflect the
direction sweep, so they do not change which overlays exist.

## Rays

Parallel rays on a 1° azimuth/elevation grid (64,440 directions) leave each crib
cell centre. The first screen cell each ray meets is that cell's overlay. Parallel
rays cover every sun position for every orientation, and approximate distant
viewpoints. Hits on the cipher half are recorded separately.

## Matching variants

For each screen and direction, count m = crib cells whose overlay matches:

1. tableau letter = crib plaintext letter;
2. tableau letter = required key letter, for each of the six STD/KRYPTOS
   Vigenere, Beaufort and variant Beaufort conventions;
3. column header of the hit cell = plaintext;
4. row label of the hit cell = plaintext;
5. row label = STD letter of the KRYPTOS-Vigenere key shift.

## Controls and decision

- Planted positives: targets copied from the overlay at a random screen and
  direction must reach m = 24 there.
- Nulls: 200 random alphabet relabelings of each variant's 24-letter target,
  keeping its repeat pattern, on the identical sweep. Report K4's maximum m and
  its rank among the control maxima, overall and per variant.
- Support requires m ≥ 20 somewhere and a K4 maximum above every control maximum.
  Anything less means no support **within this geometry family**. It does not
  eliminate physical masking, because the real geometry is unmeasured.
- For the ten best configurations, list front azimuths and dates (1990–2026, sun
  above the horizon) whose sun direction lies within 0.5°. Descriptive only.
- Renders made for sharing are schematic, labelled unmeasured, and not evidence.

## Addendum, December 30, 2026 (before any K4 matching)

Timing runs with random synthetic targets showed that no direction in this family
reaches more than about 19 of the 24 crib cells, because the S blocks some rays.
The rule "m ≥ 20" could therefore never be met. Revised rules, fixed before K4:

- Let h be the number of crib cells a direction reaches on the tableau. A true
  overlay matches every reached cell, so the planted positives must give m = h.
- Support requires either m ≥ 20, or m = h with h ≥ 10, at some configuration,
  and a K4 maximum m above every control maximum for that variant.
- Report the maximum m, the best m/h with h ≥ 6, and both control distributions.
