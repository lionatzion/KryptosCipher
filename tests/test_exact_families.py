"""Regression tests for research/exact_families_20261230 (fast subsets only)."""
import hashlib
import json
from pathlib import Path
import random
import unittest

from research.exact_families_20261230 import experiments as ex
from research.exact_families_20261230.core import (ALPHABETS, K4, T4, W2_BREAKS, W4_BREAKS,
                                                    anchor_keys, conflicts_fixed)
from research.exact_families_20261230.validate import check_breaks, plant_autokey, plant_breaks

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "research" / "exact_families_20261230"


class RoutesUnderClueSemantics(unittest.TestCase):
    def test_small_columnar_widths_break_every_clue_word(self):
        from itertools import permutations
        for w in range(2, 7):
            g, inv = ex._columnar_block(w, list(permutations(range(w))))
            self.assertEqual(int(ex._cs_vector(g, ex.WORDS).sum()), 0)
            self.assertEqual(int(ex._cs_vector(inv, ex.WORDS).sum()), 0)

    def test_lemma_premise(self):
        self.assertTrue(ex.lemma_check(range(2, 49))["premise_holds"])
        self.assertFalse(ex.lemma_check(range(49, 50))["premise_holds"])

    def test_only_cyclic_affine_routes_survive(self):
        for a in (2, 3, 48, 96):
            self.assertFalse(any(ex.cs_ok([(a * j + b) % 97 for j in range(97)]) for b in range(97)))
        self.assertTrue(ex.cs_ok([(j + 3) % 97 for j in range(97)]))


class InterruptedKeys(unittest.TestCase):
    def test_w2_reproduces_ledger_relative_phase_result(self):
        for model in T4:
            conf = ex.conflict_matrix(conflicts_fixed(K4, model))
            ok = [p for p in range(1, 27) if ex.specific_breaks(conf, p, W2_BREAKS)[0]]
            self.assertEqual(ok, [24, 25, 26], model)

    def test_fixed_tableaux_need_more_than_three_breaks_below_20(self):
        for model in T4:
            conf = ex.conflict_matrix(conflicts_fixed(K4, model))
            for p in (2, 7, 13, 19):
                self.assertIsNone(ex.min_breaks(conf, p, 3)["min_breaks"], (model, p))

    def test_w4_fixed_tableaux_fail_through_22(self):
        for model in T4:
            conf = ex.conflict_matrix(conflicts_fixed(K4, model))
            self.assertFalse(any(ex.specific_breaks(conf, p, W4_BREAKS)[0] for p in range(1, 23)))

    def test_vectorized_scan_and_planted_recovery(self):
        rng = random.Random(7)
        self.assertEqual(check_breaks(rng, trials=40)["mismatches"], 0)
        self.assertEqual(plant_breaks(rng, trials=10)["failures"], [])


class CompoundKeys(unittest.TestCase):
    def test_sculpture_keyword_lengths_fail(self):
        for model in T4:
            keys = anchor_keys(K4, model)
            for pair in ((7, 8), (7, 10), (8, 10)):
                self.assertFalse(ex.compound_feasible(keys, pair)["feasible"], (model, pair))

    def test_union_find_agrees_with_elimination(self):
        for model in T4:
            keys = anchor_keys(K4, model)
            for p1, p2 in ((3, 5), (9, 16), (11, 15), (12, 15), (13, 14)):
                self.assertEqual(ex.compound_unionfind(keys, p1, p2),
                                 ex.compound_feasible(keys, (p1, p2))["feasible"])


class Hill(unittest.TestCase):
    def test_two_and_three_by_three_fail(self):
        for n in (2, 3):
            for offset in range(n):
                for pa in ALPHABETS.values():
                    for ca in ALPHABETS.values():
                        for affine in (False, True):
                            self.assertFalse(ex.hill_cell(K4, n, offset, pa, ca, affine, 1)["feasible"])
                            self.assertFalse(ex.hill_bruteforce(K4, n, offset, pa, ca, affine))


class Autokey(unittest.TestCase):
    def test_ciphertext_autokey_short_lags_fail(self):
        rows = ex.e5_ciphertext_autokey(K4, lags=[1, 7, 21, 42, 70])
        self.assertEqual(sum(r["feasible_tuples"] for r in rows), 0)

    def test_plaintext_autokey_matches_astra_scope(self):
        counts = {}
        for L in (25, 26, 30, 31):
            counts[L] = sum(int(ex.plaintext_autokey_feasible(K4, L, pa, ca, pa, a, b).sum())
                            for pa in ALPHABETS.values() for ca in ALPHABETS.values()
                            for a in (1, 25) for b in (1, 25))
        self.assertEqual(counts, {25: 0, 26: 34, 30: 16, 31: 0})

    def test_planted_autokey(self):
        self.assertEqual(plant_autokey(random.Random(3), trials=8)["failures"], [])


class Structural(unittest.TestCase):
    def test_alphabet_and_fixed_points(self):
        s = ex.e6_structural(K4)
        self.assertEqual(s["distinct_letters"], 26)
        self.assertEqual([f["position_1b"] for f in s["fixed_points_1b"]], [33, 74])
        self.assertTrue(all(not v["digit_stream_0_9_possible"] for v in s["required_shifts"].values()))


class CommittedEvidence(unittest.TestCase):
    def test_manifest_hashes(self):
        manifest = json.loads((STUDY / "MANIFEST.json").read_text())
        for rel, digest in manifest["files"].items():
            data = (STUDY / rel).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), digest, rel)


if __name__ == "__main__":
    unittest.main()
