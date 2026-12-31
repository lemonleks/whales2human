"""Check the paired decomposition, interval levels and single-record omissions."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import unittest

import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parent))
import components as study


class Components(unittest.TestCase):
    def test_matched_changes_are_paired_before_subtraction(self):
        scores = np.zeros((2, 2, 7, 2))
        scores[:, 0, :, 0] = [10, 4, 9, 1, 5, 8, 3]
        scores[:, 1, :, 0] = [20, 17, 16, 7, 16, 17, 9]
        scores[1, 1, 1, 1] = 6
        _, _, results = study.contrasts(scores)
        np.testing.assert_array_equal(study.streams(results["C"]), [[-2, 0, -2], [-2, 0, -2]])
        np.testing.assert_array_equal(study.streams(results["T"]), [[2, 0, 2], [2, 3, -1]])
        np.testing.assert_array_equal(study.streams(results["B"]), [[-4, 0, -4], [-4, -3, -1]])

    def test_common_reference_cancels_only_in_the_difference(self):
        scores = np.zeros((1, 2, 7, 2))
        scores[0, 0, 0, 0] = 4
        _, _, results = study.contrasts(scores)
        for key in ("C", "T"):
            self.assertEqual(results[key][0, 0], 4)
        np.testing.assert_array_equal(results["B"], 0)

    def test_gate_and_strict_sides(self):
        bounds = np.array([[-2., -3., -1.], [4., 3., 5.], [-6., -8., -4.]])
        self.assertEqual(study.verdict(bounds, -1), "supported")
        self.assertEqual(study.verdict(bounds, 1), "contradicted")
        self.assertEqual(study.verdict(bounds, 1, gate=False), "descriptive only")
        bounds[2, 2] = 0
        self.assertEqual(study.verdict(bounds, -1), "unresolved")
        bounds[2] = [1, .5, 1.5]
        self.assertEqual(study.verdict(bounds, -1), "unresolved")

    def test_levels_and_degrees_of_freedom(self):
        self.assertEqual(study.TESTS, (("B", -1, .95), ("C", -1, .975), ("T", 1, .975)))
        self.assertEqual((study.FIRST, study.SIZE), (576, 128))
        x = np.arange(384.).reshape(128, 3)
        for level in (.95, .975):
            full, omit = study.intervals(x, level), study.omissions(x, level)
            for rows, bounds in ((x, full), (x[1:], omit[0]), (x[:-1], omit[-1]),
                                 (np.delete(x, 37, axis=0), omit[37])):
                low, high = t.interval(level, df=len(rows)-1, loc=rows.mean(axis=0),
                                       scale=rows.std(axis=0, ddof=1)/np.sqrt(len(rows)))
                np.testing.assert_allclose(bounds[:, 1:], np.column_stack([low, high]))

    def test_positive_component_uses_the_lowest_lower_bound(self):
        x = np.tile([1., 0.], (128, 1))
        x[7, 0] = 2
        x[8, 0] = -1
        omit = study.omissions(study.streams(x), .975)
        expected = 576+omit[:, 2, 1].argmin()
        out = StringIO()
        with redirect_stdout(out):
            result = study.test_contrast("T", x, 1, .975, True)
        self.assertEqual(result, "supported")
        self.assertIn("T net omitted intervals containing zero 0 least favorable omission "
                      +str(expected)+" ", out.getvalue())

    def test_truncated_batch_cannot_pass(self):
        with self.assertRaisesRegex(ValueError, "incomplete batch"):
            study.output([(None,)*8]*127)


if __name__ == "__main__":
    unittest.main()
