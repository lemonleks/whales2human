"""Synthetic checks for reuse and incremental window exclusions."""

from collections import Counter
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import earlier_paths as study


class Earlier(unittest.TestCase):
    def test_prior_and_repeats_evaluated_once(self):
        calls = Counter()
        cases = {"old": w}

        def classify(q):
            calls[q] += 1
            return x

        study.classify_once(["old", "new", "new"], cases, classify)
        self.assertEqual(calls, {"new": 1})
        self.assertEqual(cases["old"], w)

    def test_peak_reuse_needs_same_buoy(self):
        prior = {(1, 2, 3, 4)}
        partial = (7, 2, 9, 10)
        other = (2, 3, 4, 1)
        self.assertEqual(study.no_prior_peak({partial, other}, prior), {other})

    def test_exclusion_overrides_unknown(self):
        cases = {"w": w, "x": x, "u": u, "old": joint}
        rows = [("u", "x", "old"), ("w", "w", "w"), ("u", "w", "u"), ("old", "w", "w")]
        self.assertEqual(study.windows(rows, cases, {"old"}), (1, 2, 1, 1))

    def test_first_and_only_are_different(self):
        cases = {"x": x, "w": w, "j": joint, "u": u}
        rows = [("x", "j", "w"), ("w", "j", "u"), ("x", "w", "w")]
        first, second, third = list(study.by_position(rows, cases, {"j"}))
        self.assertEqual(first, (1, 1, 2, 0, 2, 0, 1, 2, 3, 2, 2, 1))
        self.assertEqual(second, (2, 1, 0, 2, 2, 0, 1, 1, 1, 0, 1, 0))
        self.assertEqual(third[4:8], (0, 1, 0, 0))

    def test_no_decisive_new_quartet(self):
        self.assertEqual(study.decision([], []), "no test")
        self.assertEqual(study.decision([w, u], []), "unresolved")
        self.assertEqual(study.decision([w], []), "failed")

    def test_deletions_must_keep_a_contradiction(self):
        self.assertEqual(study.decision([x], [[x], []]), "new exclusion, sensitive to checks")
        self.assertEqual(study.decision([x, u], [[u]]), "new exclusion, sensitive to checks")
        self.assertEqual(study.decision([x, joint], [[x], [joint]]), "new exclusion, robust to checks")


if __name__ == "__main__":
    root = Path(sys.argv.pop(1))
    _, geo = study.load(root).load(root)
    w = geo.Case(0, True, False, False)
    x = geo.Case(0, False, True, True)
    joint = geo.Case(0, False, False, True)
    u = geo.Case(0, False, False, False)
    unittest.main()
