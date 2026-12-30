# Physical model: the Kryptos screen, sunlight and overlays

December 30, 2026. **No K4 solution and no new plaintext.** This study builds a
verified letter map of the copper screen, a solar model for the site, a parametric
3D model of the S-shaped screen, and a Blender scene. It then tests one physical
theory: that light or sight through the tableau half lands on K4's crib letters
and reveals the plaintext or the key.

![Parametric Blender render: sunlight through the letters on the dedication date](figures/blender_front_1990-11-03.png)

*Parametric illustration, not a replica. Sun position computed for November 3, 1990
(dedication day), 19:00 UTC. The screen's orientation, curvature and size are
assumed, not measured. Kryptos © 1988 James Sanborn; this model is independent of
the artist.*

## Decisions

| Question | Result |
|---|---|
| Is the published line layout consistent with the repository? | Yes. The transcript's 869 characters equal the K1–K4 ciphertexts exactly. |
| Was the tableau reconstructed correctly? | Yes, letter for letter, including the extra L ending line 15. |
| Do overlays from the tableau reveal K4's cribs? | No signal in the tested family. K4's best is 6 of 24 crib letters; random targets reach 6 (median) to 8. |

## Sources

| Fact | Source |
|---|---|
| Line-by-line text of both halves | [Elonka Dunin's transcript](https://elonka.com/kryptos/transcript.html) of Doug Gwyn's transcription, hand-verified 2002, extra L added 2003 |
| Left half is the cipher, right half the tableau, seen from the courtyard; tableau "flipped so it can only be read from the back"; 1,735 letters | [CIA, About the Kryptos Sculpture](https://www.cia.gov/legacy/headquarters/kryptos-sculpture/) |
| About 12 ft by 20 ft; reported heights range from 10 to 12 ft | [Wikipedia](https://en.wikipedia.org/wiki/Kryptos), [WTOP](https://wtop.com/government/2020/07/sculpture-at-cia-headquarters-holds-one-of-the-worlds-most-famous-unsolved-mysteries/), [Copper Development Association](https://copper.org/publications/newsletters/discover/1991/Ct72/sculpture.php) |
| Four 3/8-inch copper panels | [Copper Development Association, 2011](https://copper.org/consumers/arts/2011/march/Artist_Jim_Sanborn_Cracking_Code_Copper_Art.php) |
| Site 38°57′06″N, 77°08′48″W (campus, not courtyard) | [Wikipedia, George Bush Center for Intelligence](https://en.wikipedia.org/wiki/George_Bush_Center_for_Intelligence) |

The declassified NSA papers (media.defense.gov) refused automated downloads, so
their line-15 notes are cited only through secondary summaries.

## What the transcript shows

- **Both physical anomalies sit on line 15**, the first line of the bottom half: the
  raised Y, A and R of `ENDYAHR` on the cipher side, and the extra L on the
  tableau side. Whether this is design or coincidence is open.
- **The bottom half is not a regular grid.** Lines 15–24 hold 29 to 33 letters; only
  K4's lines 25–28 hold exactly 31. An earlier guess of 31 per line was wrong for
  8 of those 10 lines; K4's positions were unaffected.
- **K4 occupies the end of line 25 and lines 26–28.** BERLIN breaks across lines 27
  and 28 (BER | LIN), matching the December study.
- **Letter count.** The transcript has 865 + 867 = 1,732 letters. The CIA states
  1,735. The difference is unexplained.

## The overlay test

The [protocol](PROTOCOL.md) was committed at `0851492`, and its support rule was
amended at `f576551` after synthetic timing runs, both before any K4 matching.

- **Geometry:** 576 screens (two opposite circular arcs; length 18–22 ft, height
  10–12 ft, bend 15–120° per half, three margin settings).
- **Rays:** 64,440 parallel directions per screen from each of K4's 24 crib cells.
  This covers every sun position for any orientation.
- **Tests:** ten ways the overlaid tableau cell could carry the plaintext or key,
  each compared with 200 random targets on the identical sweep.

| Variant (overlaid cell carries…) | K4 best | Controls: median best (max) | Controls ≥ K4 |
|---|---:|---:|---:|
| tableau letter = key, STD Vigenere | 6 | 5 (8) | 57 / 200 |
| tableau letter = plaintext | 5 | 5 (7) | 132 / 200 |
| tableau letter = key, other five conventions | 4–5 | 5 (7–8) | 131–200 / 200 |
| column header or row label | 3–4 | 3–4 (5–6) | 104–200 / 200 |

No direction overlays every reached crib cell correctly (m = h ≥ 10), for K4 or
for any of the controls. **This is no support within the tested family, not an
elimination of physical masking:** the real curvature, letter spacing and
orientation are unmeasured. [overlay_summary.json](results/overlay_summary.json)
has every number; [overlay_k4.json.gz](results/overlay_k4.json.gz) has every screen.

![K4 versus random targets](figures/overlay_results.png)

## Renders and figures

| File | Shows |
|---|---|
| [blender_front_1990-11-03.png](figures/blender_front_1990-11-03.png) | Backlit screen casting letter-shaped light (assumed front azimuth 20°) |
| [blender_ground_1990-11-03.png](figures/blender_ground_1990-11-03.png) | The light on the ground: K4 appears inverted; the mirrored tableau reads the right way round |
| [schematic_screen.png](figures/schematic_screen.png) | Model geometry, K4 cells and rays toward the sun |
| [ground_light_1990-11-03.png](figures/ground_light_1990-11-03.png) | Where K4's letters land on the ground through the day |
| [overlay_reach.png](figures/overlay_reach.png) | How many crib cells the tableau can reach, by curvature |

All renders are illustrations of an assumed geometry. None is evidence.

## What would make this test decisive

Measurements, not more computation:

1. **Plan view of the screen** (photo from above, or a site plan): sets the curvature.
2. **Straight-on photos of each half** with a scale reference: sets letter
   positions and spacing.
3. **Orientation** of the screen's front (compass bearing, or a satellite image
   with the screen visible): converts directions into real dates and times.
4. **Base height** above the petrified wood and ground.

With these, the same code reruns in minutes on a single measured screen instead of
576 guesses. A full match on the measured screen would be strong evidence; no
match would close this theory.

## Reproduction

```bash
python -m research.physical_20261230.run validate --output out/local/physical-validation.json
python -m research.physical_20261230.run k4 --output out/local/overlay_k4.json
python -m research.physical_20261230.run letter-map --output out/local/letter_map.json
python -m research.physical_20261230.render --output-dir out/local/figures --results out/local/overlay_k4.json
python -m unittest tests.test_physical -v
```

The sweep takes about 9 minutes on four cores. Optional cross-checks use
`pysolar` and `matplotlib` (`pip install pysolar matplotlib`).

**Blender renders.** Install Blender 5.x (or `pip install bpy` on Python 3.13), then:

```bash
python -m research.physical_20261230.render --output-dir out/local/blender --texture-only
python research/physical_20261230/blender_scene.py --texture out/local/blender/copper_letters_texture.png \
  --output out/local/blender/front.png --front-azimuth 20 --when 1990-11-03T19:00:00+00:00
```

Use `--camera ground` for the ground view, and `--bend`, `--front-azimuth` and
`--when` to explore other shapes, orientations and times.
