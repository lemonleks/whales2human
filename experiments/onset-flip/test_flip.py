"""Tests of flip.py on made-up numbers only. No table of the repository is read.

    python3 -I -B experiments/onset-flip/test_flip.py
"""
import contextlib
import io
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import flip


def naive_p_flipped(num, flips):
    """Reference implementation directly from plan.md using +1/-1 signs and dot product."""
    if not num:
        return 1.0
    rng = random.Random(0)
    least = abs(sum(num)) - flip.ZERO
    k = 0
    for _ in range(flips):
        s = sum((1 if rng.getrandbits(1) else -1) * x for x in num)
        if abs(s) >= least:
            k += 1
    return (k + 1) / (flips + 1)


class SignMasksAndF(unittest.TestCase):
    def test_first_999_masks_match_level_signs(self):
        for w in (1, 7, 25, 55):
            ms = flip.masks(w, 1200)
            self.assertEqual(len(ms), 1200)
            self.assertIs(ms, flip.masks(w, 1200))
            level_s = flip.level.signs(w)
            self.assertEqual(len(level_s), 999)
            for row_m, row_s in zip(ms[:999], level_s):
                self.assertEqual([1 if b else -1 for b in row_m], row_s)

    def test_matches_level_p_flipped_at_999(self):
        rng = random.Random(42)
        for w in (1, 3, 12, 25, 55):
            for _ in range(10):
                num = [rng.gauss(0.0, 2.0) for _ in range(w)]
                self.assertEqual(flip.p_flipped(num, 999), flip.level.p_flipped(num))

    def test_matches_naive_at_larger_flips(self):
        rng = random.Random(99)
        for w in (5, 25, 55):
            num = [rng.gauss(0.0, 1.5) for _ in range(w)]
            self.assertEqual(flip.p_flipped(num, 1999), naive_p_flipped(num, 1999))

    def test_edge_cases(self):
        self.assertEqual(flip.p_flipped([], 999), 1.0)
        self.assertFalse(flip.found_flipped([], 999))
        self.assertEqual(flip.p_flipped([5.0], 999), 1.0)
        self.assertFalse(flip.found_flipped([5.0], 999))
        self.assertEqual(flip.p_flipped([0.0, 0.0, 0.0], 999), 1.0)
        self.assertEqual(flip.p_flipped([1.0] * 30, 1999), 1 / 2000)
        self.assertTrue(flip.found_flipped([1.0] * 30, 1999))
        # Tie within 1e-9 room counts on every set; beyond 1e-9 does not
        self.assertEqual(flip.p_flipped([1.0, 4e-10], 999), 1.0)
        p_beyond = flip.p_flipped([1.0, 4e-9], 999)
        self.assertGreater(p_beyond, 0.4)
        self.assertLess(p_beyond, 0.6)
        # Symmetry under negation
        num = [3.0, -1.0, 2.5, 0.5, -4.0, 1.0, 2.0, 6.0]
        self.assertEqual(flip.p_flipped(num, 1999), flip.p_flipped([-x for x in num], 1999))
        # Impossible cut when flips + 1 < 20
        self.assertFalse(flip.found_flipped([1.0] * 10, flips=10, cut=0.05))

    def test_found_flipped_early_stop_matches_full_p(self):
        rng = random.Random(2026)
        for flips in (999, 1999):
            for w in (8, 25, 55):
                for scale in (0.0, 0.3, 0.6):
                    for _ in range(15):
                        num = [rng.gauss(scale, 1.0) for _ in range(w)]
                        p = flip.p_flipped(num, flips)
                        self.assertEqual(flip.found_flipped(num, flips, 0.05), p <= 0.05 + 1e-12)

    def test_exact_boundary_k_for_19999(self):
        # Directly check the threshold formula at FLIPS = 19,999: k = 999 -> p = 0.05000 (found); k = 1000 -> 0.05005 (not found)
        self.assertAlmostEqual((999 + 1) / (flip.FLIPS + 1), 0.05, places=12)
        self.assertGreater((1000 + 1) / (flip.FLIPS + 1), 0.05 + 1e-12)
        # Also verify on a small vector where we check exact p == 0.05 vs > 0.05 with flips=19
        # With flips=19, limit = floor((0.05 + 1e-12) * 20) - 1 = 0, so only k = 0 is found
        self.assertTrue(flip.found_flipped([1.0] * 25, flips=19, cut=0.05))
        self.assertFalse(flip.found_flipped([1.0, 1.0], flips=19, cut=0.05))


class WilsonAndLevel(unittest.TestCase):
    def test_thresholds_at_35000(self):
        k_gen, k_str = flip.thresholds(35_000)
        self.assertEqual(k_gen, 1865)
        self.assertEqual(k_str, 1635)

    def test_wilson995_endpoints(self):
        lo_g, hi_g = flip.wilson995(1865, 35_000)
        self.assertGreater(lo_g, 0.05)
        self.assertAlmostEqual(100 * lo_g, 5.002, places=3)
        self.assertAlmostEqual(100 * hi_g, 5.676, places=3)
        self.assertLess(flip.wilson995(1864, 35_000)[0], 0.05)

        lo_s, hi_s = flip.wilson995(1635, 35_000)
        self.assertLess(hi_s, 0.05)
        self.assertAlmostEqual(100 * lo_s, 4.365, places=3)
        self.assertAlmostEqual(100 * hi_s, 4.998, places=3)
        self.assertGreater(flip.wilson995(1636, 35_000)[1], 0.05)

    def test_level_flags(self):
        self.assertEqual(flip.level_flag(1865, 35_000), "generous")
        self.assertEqual(flip.level_flag(1864, 35_000), "")
        self.assertEqual(flip.level_flag(1750, 35_000), "")
        self.assertEqual(flip.level_flag(1636, 35_000), "")
        self.assertEqual(flip.level_flag(1635, 35_000), "strict")


class Seeds(unittest.TestCase):
    def test_all_48_cells_disjoint_and_above_excluded(self):
        intervals = []
        total = 0
        for r in flip.RECORD_SETS:
            for share, n in ((None, flip.N_NULL), (0.05, flip.N_SIGHT), (0.10, flip.N_SIGHT)):
                for w in flip.WORLD_NAMES:
                    sr = flip.seed_range(r, w, share, n)
                    self.assertEqual(len(sr), n)
                    intervals.append((sr.start, sr.stop - 1, (r, w, share)))
                    total += n
        self.assertEqual(len(intervals), 48)
        self.assertEqual(total, 720_000)
        intervals.sort()
        # No overlap between any two cells
        for (a0, a1, ka), (b0, b1, kb) in zip(intervals, intervals[1:]):
            self.assertLess(a1, b0, f"overlap between {ka} and {kb}")
        # Disjoint from every earlier onset seed range (0..9,900,999 and 20,261,230)
        excluded = [
            (0, 1_999), (10_000, 14_999), (20_000, 39_999), (424_242, 424_342),
            (500_000, 501_999), (600_000, 604_999), (700_000, 701_999), (800_000, 804_999),
            (1_000_000, 1_014_999), (2_000_000, 2_003_999), (3_000_000, 3_003_999),
            (4_000_000, 4_003_999), (4_010_000, 4_013_999), (4_100_000, 4_104_999),
            (7_000_000, 7_039_999), (7_100_000, 7_119_999), (8_000_000, 8_004_999),
            (9_000_000, 9_004_999), (9_900_000, 9_900_999), (20_261_230, 20_261_230),
        ]
        for s0, s1, key in intervals:
            for e0, e1 in excluded:
                self.assertTrue(s1 < e0 or s0 > e1, f"{key} overlaps excluded {e0}..{e1}")


class SummariesAndVerdicts(unittest.TestCase):
    def _clean_inputs(self):
        n_null, n_sight = 35_000, 5_000
        null_stats = {}
        for r in flip.RECORD_SETS:
            for w in flip.WORLD_NAMES:
                kf = 1750 if r == "test" else 1660
                bf = 1100 if (r, w) == ("test", "R") else kf // 2
                kj = 1880 if (r == "test" and w == "R") or (r == "development" and w in ("R", "U", "M-", "M+")) else 1780
                null_stats[r, w] = {
                    "n": n_null, "mean_w": 55.5 if r == "test" else 24.8,
                    "k_f": kf, "below_f": bf, "flag_f": flip.level_flag(kf, n_null),
                    "k_j": kj, "below_j": kj // 2, "flag_j": flip.level_flag(kj, n_null),
                    "both": 1500, "f_only": 160, "j_only": 200,
                }
        sight_stats = {}
        base = {("test", 0.05): 2000, ("test", 0.10): 4450, ("development", 0.05): 1150, ("development", 0.10): 3050}
        for r in flip.RECORD_SETS:
            for _, share in flip.SILENCES:
                for w in flip.WORLD_NAMES:
                    sight_stats[r, share, w] = {"n": n_sight, "k_f": base[r, share], "k_j": base[r, share] + 50}
        return null_stats, sight_stats, n_null, n_sight

    def test_summarize_null_and_sight(self):
        rows = [
            (True, True, True, 50),
            (True, False, False, 52),
            (False, True, True, 54),
            (False, False, True, 56),
        ]
        st = flip.summarize_null(rows)
        self.assertEqual(st["n"], 4)
        self.assertAlmostEqual(st["mean_w"], 53.0)
        self.assertEqual((st["k_f"], st["below_f"]), (2, 1))
        self.assertEqual((st["k_j"], st["below_j"]), (2, 2))
        self.assertEqual((st["both"], st["f_only"], st["j_only"]), (1, 1, 1))
        ss = flip.summarize_sight(rows)
        self.assertEqual(ss, {"n": 4, "k_f": 2, "k_j": 2})

    def test_clean_pass(self):
        ns, ss, n_null, n_sight = self._clean_inputs()
        v = flip.judge(ns, ss, n_null, n_sight)
        self.assertTrue(v["keeps_all"])
        self.assertTrue(v["keeps_sight"])
        self.assertTrue(v["usable"])
        self.assertTrue(all(ok for ok, _ in v["expectations"]))

    def test_test_generous_fails_level_and_exp1(self):
        ns, ss, n_null, n_sight = self._clean_inputs()
        ns["test", "R"]["k_f"] = 1865
        ns["test", "R"]["flag_f"] = flip.level_flag(1865, n_null)
        v = flip.judge(ns, ss, n_null, n_sight)
        self.assertFalse(v["keeps_set"]["test"])
        self.assertFalse(v["keeps_all"])
        self.assertFalse(v["usable"])
        self.assertFalse(v["expectations"][0][0])

    def test_dev_strict_still_keeps_level_and_exp2_until_43pct(self):
        ns, ss, n_null, n_sight = self._clean_inputs()
        # 1635 of 35,000 is 4.67% -> strict, but > 4.3% so keeps level and Exp 2 still comes out
        ns["development", "Q-"]["k_f"] = 1635
        ns["development", "Q-"]["flag_f"] = flip.level_flag(1635, n_null)
        v = flip.judge(ns, ss, n_null, n_sight)
        self.assertTrue(v["keeps_all"])
        self.assertTrue(v["expectations"][1][0])
        # 1505 of 35,000 is exactly 4.30% -> fails Exp 2 floor, still keeps level (not generous)
        ns["development", "Q-"]["k_f"] = 1505
        ns["development", "Q-"]["flag_f"] = flip.level_flag(1505, n_null)
        v = flip.judge(ns, ss, n_null, n_sight)
        self.assertTrue(v["keeps_all"])
        self.assertFalse(v["expectations"][1][0])

    def test_side_symmetry_exp3(self):
        ns, ss, n_null, n_sight = self._clean_inputs()
        ns["test", "R"]["below_f"] = 875          # exactly 50%, not strictly above half
        v = flip.judge(ns, ss, n_null, n_sight)
        self.assertFalse(v["expectations"][2][0])

        ns, ss, n_null, n_sight = self._clean_inputs()
        ns["development", "U"]["below_f"] = 920   # 55.4% > 55%
        v = flip.judge(ns, ss, n_null, n_sight)
        self.assertFalse(v["expectations"][2][0])

    def test_positive_control_j_exp4(self):
        ns, ss, n_null, n_sight = self._clean_inputs()
        ns["development", "R"]["k_j"] = 1750
        ns["development", "R"]["flag_j"] = ""
        v = flip.judge(ns, ss, n_null, n_sight)
        self.assertTrue(v["usable"])             # J decides nothing about F
        self.assertFalse(v["expectations"][3][0])

    def test_sight_250_boundary_and_floors(self):
        ns, ss, n_null, n_sight = self._clean_inputs()
        # 249 studies apart from U (< 5 points) passes
        ss["development", 0.05, "Q+"]["k_f"] = ss["development", 0.05, "U"]["k_f"] + 249
        v = flip.judge(ns, ss, n_null, n_sight)
        self.assertTrue(v["keeps_sight"])
        self.assertTrue(v["expectations"][4][0])
        # 250 studies apart (exactly 5 points) fails sight and Exp 5
        ss["development", 0.05, "Q+"]["k_f"] = ss["development", 0.05, "U"]["k_f"] + 250
        v = flip.judge(ns, ss, n_null, n_sight)
        self.assertFalse(v["keeps_sight"])
        self.assertFalse(v["usable"])
        self.assertFalse(v["expectations"][4][0])

        # Floor miss on test U sil5 (34.9% < 35%)
        ns, ss, n_null, n_sight = self._clean_inputs()
        ss["test", 0.05, "U"]["k_f"] = 1745
        for w in flip.ENDS:
            ss["test", 0.05, w]["k_f"] = 1745
        v = flip.judge(ns, ss, n_null, n_sight)
        self.assertFalse(v["keeps_sight"])
        self.assertFalse(v["usable"])
        self.assertFalse(v["expectations"][4][0])


class ParserAndCLI(unittest.TestCase):
    def test_parse_extra_small_on_synthetic_text(self):
        lines = [
            "small. Synthetic.",
            "  R fresh           of 4000, 24.8 weeks:  H P 328 (328) generous  H2 P 343 (343) generous  H2 J 254 (254) generous  H2 F 197 (197)",
            "  U fresh           of 4000, 24.8 weeks:  H2 P 290 (290) generous  H2 J 202 (202)  H2 F 176 (176)",
            "  The same count in both programs: 64 of 64.",
        ]
        got = flip.parse_extra_small(lines)
        self.assertEqual(got["R", "fresh", "H2", "P"], 343)
        self.assertEqual(got["R", "fresh", "H2", "J"], 254)
        self.assertEqual(got["R", "fresh", "H2", "F"], 197)
        self.assertEqual(got["U", "fresh", "H2", "P"], 290)
        self.assertEqual(got["U", "fresh", "H2", "J"], 202)
        self.assertEqual(got["U", "fresh", "H2", "F"], 176)

    def test_design_option_runs_without_computing(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            flip.main(["--design"])
        out = buf.getvalue()
        self.assertIn("Nothing computed (--design).", out)
        self.assertIn("10,000,000..10,034,999", out)
        self.assertIn("15,700,000..15,704,999", out)
        self.assertIn("generous >= 1,865", out)


if __name__ == "__main__":
    unittest.main()
