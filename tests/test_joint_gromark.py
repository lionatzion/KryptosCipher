"""Independent small-alphabet and compiled checks of joint feasibility."""
import itertools
import random
import unittest

from kryptos.constants import ANCHORS, K4_CIPHERTEXT, STD
from kryptos.joint_gromark import add_clues, decimal_stream, solve_equations, solve_seed
from research.joint_gromark_20261218.run import baseline_seeds, scanner, scan_cases, summarize_family


class JointReferenceTests(unittest.TestCase):
    def test_stream_leading_zeros_and_independent_recurrence(self):
        self.assertEqual(decimal_stream(1, 10), [0, 0, 0, 0, 1, 0, 0, 0, 1, 1])
        digits = [1, 2, 3, 4, 5]
        for _ in range(92):
            digits.append(sum(digits[-5:-3]) % 10)
        self.assertEqual(decimal_stream(12345), digits)

    def test_joint_rejection_despite_separate_compatibility(self):
        self.assertEqual(solve_seed("AA", {0: "B"}, 0)["status"], "compatible")
        self.assertEqual(solve_seed("AA", {1: "C"}, 0)["status"], "compatible")
        self.assertEqual(solve_seed("AA", {0: "B", 1: "C"}, 0)["status"], "incompatible")

    def test_global_packing_not_only_component_consistency(self):
        result = solve_equations([(0, 0, 0), (1, 1, 0), (2, 2, 1)], modulus=3)
        self.assertEqual((result["status"], result["reason"]), ("incompatible", "component_packing"))

    def test_small_alphabets_against_exhaustive_permutations(self):
        rng = random.Random(2026121804)
        for n in range(2, 5):
            permutations = list(itertools.permutations(range(n)))
            for _ in range(40):
                rows = [(rng.randrange(n), rng.randrange(n), rng.randrange(n))
                        for _ in range(rng.randrange(1, 2 * n + 1))]
                expected = any(all((c[y] - p[x] - d) % n == 0 for x, y, d in rows)
                               for p in permutations for c in permutations)
                actual = solve_equations(rows, modulus=n)
                self.assertNotEqual(actual["status"], "unknown")
                self.assertEqual(actual["status"] == "compatible", expected, rows)

    def test_planted_full_messages_both_signs_and_witnesses(self):
        rng = random.Random(2026121803)
        for j in range(16):
            p = rng.sample(list(STD), 26); c = rng.sample(list(STD), 26)
            plain = "".join(rng.choices(STD, k=97)); seed = rng.randrange(100000)
            sign = 1 if j % 2 else -1
            key = decimal_stream(seed)
            cipher = "".join(c[(p.index(x) + sign * key[i]) % 26] for i, x in enumerate(plain))
            result = solve_seed(cipher, dict(enumerate(plain)), seed, sign)
            self.assertEqual(result["status"], "compatible")
            pm, cm = result["plain_map"], result["cipher_map"]
            self.assertEqual(len(set(pm.values())), len(pm))
            self.assertEqual(len(set(cm.values())), len(cm))
            self.assertTrue(all((cm[cipher[i]] - pm[x] - sign * key[i]) % 26 == 0
                                for i, x in enumerate(plain)))

    def test_all_39_seeds_and_both_signs(self):
        self.assertEqual(len(baseline_seeds()), 39)
        for seed in baseline_seeds():
            for sign in (-1, 1):
                self.assertEqual(solve_seed(K4_CIPHERTEXT, ANCHORS, seed, sign)["status"], "compatible")

    def test_alphabet_relabeling_invariance(self):
        relabel = dict(zip(STD, STD[7:] + STD[:7]))
        cipher = "".join(relabel[c] for c in K4_CIPHERTEXT)
        anchors = {i: STD[::-1][STD.index(p)] for i, p in ANCHORS.items()}
        for seed in (0, 10319, 12345, 98850):
            self.assertEqual(solve_seed(cipher, anchors, seed)["status"],
                             solve_seed(K4_CIPHERTEXT, ANCHORS, seed)["status"])

    def test_budget_exhaustion_is_unknown(self):
        result = solve_seed("A", {0: "B"}, 0, node_budget=0)
        self.assertEqual(result["status"], "unknown")
        self.assertNotIn("plain_map", result)
        self.assertEqual(solve_seed("A", {}, 0, node_budget=0)["status"], "compatible")

    def test_clue_positions_overlaps_and_rejections(self):
        anchors, added = add_clues(ANCHORS, ["53:ab", "54:B", "22:EAST"])
        self.assertEqual(added, {52: "A", 53: "B"})
        self.assertEqual(len(anchors), 26)
        for clues in (["22:X"], ["0:A"], ["97:AB"], ["1:A B"], ["1:"], ["53:A", "53:B"]):
            with self.assertRaises(ValueError):
                add_clues(ANCHORS, clues)

    def test_invalid_api_inputs(self):
        for seed in (-1, 100000, True, "00000"):
            with self.assertRaises(ValueError):
                decimal_stream(seed)
        for anchors in ({-1: "A"}, {1: "A"}, {0: "AB"}, {0: "a"}):
            with self.assertRaises(ValueError):
                solve_seed("A", anchors, 0)

    def test_incomplete_control_counts_do_not_get_point_ranks(self):
        observed = {"complete": True, "counts": {"compatible": 39, "unknown": 0}}
        result = summarize_family([{"complete": False, "counts": {"compatible": 2, "unknown": 4}}], observed)
        self.assertFalse(result["complete"])
        self.assertEqual(result["survivor_intervals"], [[2, 6]])
        self.assertNotIn("inclusive_lower_tail", result)


class JointCompiledTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.context = scanner()
        cls.binary, _ = cls.context.__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.context.__exit__(None, None, None)

    def test_complete_seed_scan_matches_december(self):
        case = {"id": "K4", "ciphertext": K4_CIPHERTEXT, "anchors": ANCHORS}
        _, status = list(scan_cases(self.binary, [case], range(100000)))[0]
        self.assertNotIn("U", status)
        self.assertEqual([i for i, s in enumerate(status) if s == "Y"], baseline_seeds())

    def test_python_cpp_crosscheck_on_new_messages_and_joint_pairs(self):
        rng = random.Random(2026121805)
        seeds = [0, 1, 10319, 12345, 98850, 99999]
        cases = []
        for j in range(12):
            cases.append({"id": f"random_{j}", "ciphertext": "".join(rng.choices(STD, k=97)),
                          "anchors": {i: rng.choice(STD) for i in rng.sample(range(97), 30)}})
        cases.extend([{"id": "joint", "ciphertext": "AA", "anchors": {0: "B", 1: "C"}},
                      {"id": "single", "ciphertext": "AA", "anchors": {0: "B"}}])
        for case, status in scan_cases(self.binary, cases, seeds):
            for seed, got in zip(seeds, status):
                expected = solve_seed(case["ciphertext"], case["anchors"], seed)["status"]
                self.assertEqual("compatible" if got == "Y" else "unknown" if got == "U" else "incompatible", expected)

    def test_compiled_budget_and_input_validation(self):
        case = {"id": "budget", "ciphertext": "A", "anchors": {0: "B"}}
        _, status = list(scan_cases(self.binary, [case], [0], node_budget=0))[0]
        self.assertEqual(status, "U")
        with self.assertRaises(ValueError):
            list(scan_cases(self.binary, [case], [0, 0]))


if __name__ == "__main__":
    unittest.main()
