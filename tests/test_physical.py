"""Tests for research/physical_20261230 (numpy only; no Blender or matplotlib)."""
from datetime import datetime, timezone
import random
import unittest

import numpy as np

from kryptos.constants import ANCHORS, K4_CIPHERTEXT
from research.physical_20261230 import overlay as ov
from research.physical_20261230.geometry import Screen, cast, direction_grid
from research.physical_20261230.layout import (cipher_lines, k4_cells, letter_map, tableau_hypothesis,
                                               tableau_lines)
from research.physical_20261230.solar import SITE_LAT, sun_position


class Solar(unittest.TestCase):
    def test_equinox_noon_elevation(self):
        # Near the March equinox, the highest solar elevation is about 90 - latitude.
        best = max(sun_position(datetime(2024, 3, 20, 16, m, tzinfo=timezone.utc))[1] for m in range(0, 60, 2))
        self.assertAlmostEqual(best, 90 - SITE_LAT, delta=0.6)

    def test_azimuth_south_at_solar_noon(self):
        az, el = sun_position(datetime(1990, 11, 3, 16, 56, tzinfo=timezone.utc))
        self.assertAlmostEqual(az, 180, delta=1.5)

    def test_against_pysolar_if_available(self):
        try:
            from pysolar.solar import get_azimuth
        except ImportError:
            self.skipTest("pysolar not installed")
        t = datetime(2001, 6, 21, 15, 0, tzinfo=timezone.utc)
        self.assertAlmostEqual(sun_position(t)[0], get_azimuth(SITE_LAT, -77.1467, t), delta=0.1)


class Layout(unittest.TestCase):
    def test_transcript_matches_fixtures_and_reconstruction(self):
        m = letter_map()
        self.assertEqual(m["counts"]["cipher_characters"], 869)
        self.assertEqual(m["counts"]["cipher_letters"], 865)
        self.assertEqual(m["counts"]["tableau_letters"], 867)
        self.assertTrue(m["reconstruction_matches_transcript"])
        self.assertTrue(m["checks"]["hill_check"])

    def test_k4_cells_and_anomalies_on_line_15(self):
        cells = k4_cells()
        self.assertEqual("".join(cipher_lines()[l - 1]["text"][c] for l, c in cells.values()), K4_CIPHERTEXT)
        self.assertEqual(cells[63], (27, 28))     # BER | LINCLOCK split across lines 27/28
        self.assertTrue(cipher_lines()[14]["text"].startswith("ENDYAHR"))
        self.assertEqual(len(tableau_lines()[14]["text"]), 32)


class Geometry(unittest.TestCase):
    def test_planted_rays_and_on_surface_hits(self):
        rng = random.Random(4)
        recovered = 0
        for _ in range(200):
            sc = Screen(bend_deg=rng.choice([30, 60, 90, 120]))
            lc, cc, lt, ct = rng.randrange(1, 29), rng.randrange(31), rng.randrange(1, 29), rng.randrange(31)
            P, _ = sc.point(sc.cell_center_s("cipher", cc), sc.cell_center_z(lc))
            Q, _ = sc.point(sc.cell_center_s("tableau", ct), sc.cell_center_z(lt))
            dist = np.linalg.norm(Q - P)
            u = (Q - P) / dist
            h = cast(sc, P[None], u[None])
            Y, _ = sc.point(float(h["s"][0]), float(h["z"][0]))
            self.assertTrue(np.allclose(P + h["t"][0] * u, Y, atol=1e-6))
            if h["t"][0] >= dist - 1e-6:
                line, col, ok = sc.cell_of(1, h["s"], h["z"])
                self.assertTrue(ok[0] and line[0] == lt and col[0] == ct)
                recovered += 1
        self.assertGreater(recovered, 40)

    def test_flat_screen_never_overlays(self):
        flat = Screen(bend_deg=0.0)
        line, _, _ = ov.overlay_cells(flat, direction_grid(5.0))
        self.assertFalse((line >= 0).any())


class Overlay(unittest.TestCase):
    def test_planted_overlay_found(self):
        grids = ov.tableau_grids(tableau_lines())
        dirs = direction_grid(2.0)
        line, col, _ = ov.overlay_cells(Screen(bend_deg=105), dirs)
        codes = ov.codes_for(line, col, grids)["letter"]
        h = (codes != ov.NONE).sum(axis=0)
        d = int(np.argmax(h))
        target = np.where(codes[:, d] != ov.NONE, codes[:, d], 0)
        r = ov.best_matches(codes, target[None], full_min=min(10, int(h[d])))
        self.assertTrue(r["full"][0])
        self.assertGreaterEqual(int(r["max_m"][0]), int(h[d]))

    def test_targets_have_24_letters(self):
        for name, (kind, t) in ov.targets().items():
            self.assertEqual(len(t), 24, name)
            self.assertTrue(all(0 <= x < 26 for x in t), name)


if __name__ == "__main__":
    unittest.main()
