"""Negative controls for changes to the report and conditional proof."""

from pathlib import Path
import json
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify import evidence, require_same
from check_lean import match_inputs

ROOT = Path(__file__).resolve().parent


class Corruption(unittest.TestCase):
    def setUp(self):
        self.results = json.loads((ROOT / "evidence/results.json").read_text())
        self.report = json.loads((ROOT / "evidence/exact.json").read_text())
        self.lean = (ROOT / "Depth.lean").read_text()

    def reject(self):
        with self.assertRaises(AssertionError):
            evidence(self.results, self.report)

    def test_altered_cap_same_sum(self):
        caps = self.report["measured"]["caps"]
        caps[0] -= 1
        caps[-1] += 1
        self.assertEqual(sum(caps), -608482)
        with self.assertRaises(AssertionError):
            match_inputs(self.lean, self.report)

    def test_sharper_claim_uses_wrong_target(self):
        interval = self.report["measured"]["select_billionths"]["max"]
        self.report["measured"]["select_billionths"]["max"] = [i - 1 for i in interval]
        self.reject()

    def test_independent_errors_are_not_feasible_witness(self):
        u = self.results["completion"]["measured"]["all_issued"]
        u["coupled_pct"] = u["independent_pct"]
        self.reject()

    def test_wrong_clock_is_not_another_control(self):
        self.results["linkage"]["at_31"] = 1
        self.reject()

    def test_false_denominator(self):
        self.results["identity"]["original"]["scores"]["all"]["HP"]["bounds"]["min_pct"] = 4.98
        self.reject()

    def test_known_outcomes_partition(self):
        self.results["primary"]["recovered"]["n"] = 0
        self.reject()

    def test_changed_leaf_and_omissions(self):
        reference = {"check": [0, 2.1, 4.0, None]}
        require_same(reference, {"check": [0, 2.1 + 1e-9, 4.0, None]})
        for wrong in (
            {"check": [0, 2.2, 4.0, None]},
            {"check": [0, 2.1, 4.0]},
            {"check": [False, 2.1, 4.0, None]},
            {"check": [0, 2.1, float("nan"), None]},
        ):
            with self.assertRaises(AssertionError):
                require_same(reference, wrong)


if __name__ == "__main__":
    unittest.main()
