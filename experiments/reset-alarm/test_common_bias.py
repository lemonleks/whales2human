"""T-5391 post hoc arithmetic checks. All distances below use 32 ticks per sample."""

import hashlib
import subprocess
import sys
import runpy
import unittest
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODEL = runpy.run_path(str(ROOT / "common_bias.py"))
STEPS = (-72, -48, 48, 72)


GRID, MINIMA, SUMMARY = MODEL["calculate"]()


def ticks(value):
    x = Fraction(value) * 32
    if x.denominator != 1:
        raise ValueError("outside tick grid")
    return x.numerator


def oracle(a, b, extra):
    # Compare distances to the two decision thresholds. No interval algorithm.
    excess = abs(a + b) - 48
    radius = 8 + extra
    if excess > radius:
        return "false_alarm" if abs(a) <= 48 else "true_alarm"
    if excess <= -radius:
        return "true_clear" if abs(a) <= 48 else "false_clear"
    return "defer_in" if abs(a) <= 48 else "defer_out"


def votes(a, readings):
    # A median is above a threshold exactly when a majority is above it.
    if any(sum(s * w > 56 for w in readings) >= 2 for s in (-1, 1)):
        return "true_alarm" if abs(a) > 48 else "false_alarm"
    if all(sum(s * w <= 40 for w in readings) >= 2 for s in (-1, 1)):
        return "true_clear" if abs(a) <= 48 else "false_clear"
    return "defer_in" if abs(a) <= 48 else "defer_out"


class BiasTests(unittest.TestCase):
    def test_grid(self):
        rows = GRID
        expected = set(product(("base", "expanded"), STEPS, range(-64, 65, 2)))
        for r in rows:
            a, b = ticks(r["A"]), ticks(r["b"])
            expected.remove((r["rule"], a, b))
            extra = abs(b) if r["rule"] == "expanded" else 0
            w, radius = a + b, 8 + extra
            self.assertEqual([ticks(r[k]) for k in ("w", "radius", "lo", "hi")],
                             [w, radius, w - radius, w + radius])
            label = oracle(a, b, extra)
            self.assertEqual(r["outcome"], label)
            self.assertEqual(r["decision"], "defer" if label.startswith("defer")
                             else label.split("_")[1])
            if r["rule"] == "expanded" or abs(b) <= 8:
                self.assertFalse(label.startswith("false"))
        self.assertFalse(expected)

    def test_section3_by_votes(self):
        # Generate the control in integer ticks, including duplicate corruptions.
        counts = Counter()
        for a in range(-80, 81, 8):
            if 0 < abs(a) < 40:
                continue
            for x, y, z in product((-8, 0, 8), (-8, 0, 8), (0, a, -a, a - 32, a + 32)):
                counts[a, votes(a, (a + x, a + y, z))] += 3  # permutation symmetry
        actual = Counter((ticks(a), label) for a, label in MODEL["contract"]())
        self.assertEqual(actual, counts)
        self.assertEqual(sum(counts.values()), 1755)
        self.assertFalse(any(label.startswith("false") for a, label in counts))
        self.assertEqual(counts[72, "true_alarm"] + counts[-72, "true_alarm"], 270)

    def test_summary_and_all_scales(self):
        table = SUMMARY
        totals = {(r["scope"], r["rule"]): r for r in table}
        self.assertEqual(len(table), len(totals))
        control = totals.pop(("section3", "base"))
        self.assertEqual([int(v) for v in list(control.values())[2:]],
                         [1755, 453, 0, 222, 762, 0, 318, 1215, 0, 270, 270])
        runs = {(scope, rule): rows for scope, rule, rows in MODEL["runs"]()}
        for scope, bound, step in (("grid", 64, 2), ("bounded_half", 16, 2),
                                   ("contract_slice", 8, 2), ("fine", 64, 1)):
            rules = ["base", "expanded"]
            if scope in ("grid", "bounded_half"):
                rules.append("fixed")
            for rule in rules:
                labels = {}
                for a, b in product(STEPS, range(-bound, bound + 1, step)):
                    extra = {"base": 0, "fixed": bound, "expanded": abs(b)}[rule]
                    labels[a, b] = oracle(a, b, extra)
                    self.assertEqual(labels[a, b], oracle(-a, -b, extra))
                    if rule != "base" or scope == "contract_slice":
                        self.assertFalse(labels[a, b].startswith("false"))
                rows = runs.pop((scope, rule))
                self.assertEqual(len(rows), len(labels))
                self.assertEqual({(ticks(r["A"]), ticks(r["b"])): r["outcome"]
                                  for r in rows}, labels)
                c = Counter(labels.values())
                c["total"] = len(labels)
                c["hits"] = c["true_alarm"]
                c["targets"] = len(labels) // 2
                c["errors"] = c["false_clear"] + c["false_alarm"]
                c["decisions"] = len(labels) - c["defer_in"] - c["defer_out"]
                for k, v in totals.pop((scope, rule)).items():
                    if k not in ("scope", "rule"):
                        self.assertEqual(int(v), c[k], (scope, rule, k))
        self.assertFalse(runs or totals)

    def test_signed_minima_and_neighbors(self):
        rows = MINIMA
        self.assertCountEqual([ticks(r["A"]) for r in rows], STEPS)
        for r in rows:
            a = ticks(r["A"])
            s = 1 if a > 0 else -1
            b = s * (-32 if abs(a) == 72 else 10)
            prev = b - (2 if b > 0 else -2)
            self.assertEqual((r["rule"], ticks(r["min_abs_b"]), r["sign_b"], ticks(r["b"])),
                             ("base", abs(b), "+" if b > 0 else "-", b))
            self.assertEqual(r["error"], oracle(a, b, 0))
            self.assertEqual(r["decision"], "clear" if abs(a) == 72 else "alarm")
            fields = ("w", "lo", "hi", "previous_b", "previous_lo", "previous_hi")
            self.assertEqual([ticks(r[k]) for k in fields],
                             [a + b, a + b - 8, a + b + 8, prev, a + prev - 8, a + prev + 8])
            self.assertEqual(r["previous_decision"], "defer")
            self.assertTrue(all(not oracle(a, i, 0).startswith("false")
                                for i in range(-abs(b) + 2, abs(b), 2)))

    def test_first_deferral_and_refinement(self):
        for s in (-1, 1):
            for d, enlarged in ((16, False), (8, True)):
                self.assertEqual(oracle(72*s, -d*s, d if enlarged else 0), "defer_out")
                self.assertTrue(all(oracle(72*s, -i*s, i if enlarged else 0) == "true_alarm"
                                    for i in range(d)))
            for step in (1, 2):
                first = next(i for i in range(0, 65, step)
                             if oracle(48*s, i*s, 0) == "false_alarm")
                self.assertEqual(first, 8 + step)

    def test_two_reliable_sensors_worst_case(self):
        # Both honest reports attain their error bounds toward zero.
        # The third is arbitrary. Equality at total radius 3/8 must defer.
        for s, bad in product((-1, 1), (-10, 0, 10)):
            for bound, required in ((Fraction(3, 32), "alarm"), (Fraction(1, 8), "defer")):
                radius = Fraction(1, 4) + bound
                w = s * (Fraction(9, 4) - radius)
                lo, hi, action = MODEL["classify"]((w, bad, w), radius)
                self.assertEqual(action, required)
                self.assertTrue(lo <= s * Fraction(9, 4) <= hi)

    def test_csv_cli_reproduces_reviewed_table(self):
        path = Path(__file__).with_name("bias.csv")
        expected = path.read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(hashlib.sha256(expected).hexdigest(),
                         "b0c74e6844cf327d16a0697d797b2522682d90aeb9044d7f304c767aa346820f")
        result = subprocess.run([sys.executable, "-I", "-B", "-S", str(path.with_name("common_bias.py")), "--csv"],
                                capture_output=True, check=True, timeout=30)
        self.assertEqual(result.stderr, b"")
        self.assertEqual(result.stdout, expected)


if __name__ == "__main__":
    unittest.main(verbosity=2)
