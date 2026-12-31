"""Small deterministic checks for the late method split and paired contrasts."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import methods as study


class LateReads(unittest.TestCase):
    def test_late_method_keeps_both_training_templates(self):
        # Actual projection order, training first. Unequal fits expose an axis swap.
        weights = [np.array([[2.]]), np.array([[4.]])]
        windows = [np.array([[3.]]), np.array([[7.]])]
        products = study.rates.stages.cross(weights, windows).ravel()
        z = np.zeros((2, 4, 2, 2, 1, 1))
        z[0, :, 1, 0, 0, 0] = products
        np.testing.assert_array_equal(study.split_reads(z).ravel(), [9., 21., 15.])

    def test_neighbor_scale_and_operator_signs(self):
        z = np.zeros((2, 4, 2, 2, 1, 1))
        z[0, :, 1, 0] = 16
        z[0, :, 1, 1] = 8
        z[0, :, 0, 0] = 4
        z[1, :, 1, 0] = 2
        z[1, :, 0, 0] = 1
        np.testing.assert_array_equal(study.split_reads(z), 3)
        z[1, 2, 0, 1] = np.nan
        with self.assertRaises(ValueError):
            study.split_reads(z)

    def test_nearest_index_and_unchanged_control(self):
        # Includes an exact half-sample tie rounded up and an exact integer.
        late = np.array([[.04, .08, .10, .14]])
        pairs = np.array([[0, 1], [3, 2]])
        high = np.zeros((7, 2, 3, 1, 4))
        high[1, :, 1, 0] = [1, 0, 0, 1]
        high[4, :, 1, 0] = [0, 1, 1, 0]
        high[1, :, 0] = 5
        np.testing.assert_array_equal(study.retained(late, pairs, high), [[2, 0, 2], [2, 2, 0]])
        high[4, 1, 1, 0, 0] = 1
        with self.assertRaises(AssertionError):
            study.retained(late, pairs, high)

    def test_paired_sign_and_common_baseline(self):
        scores = np.zeros((2, 2, 7, 2))
        scores[:, 0, :, 0] = [10, 3, 9, 0, 6, 8, 2]
        scores[:, 1, :, 0] = [12, 9, 8, 0, 4, 7, 0]
        scores[1, 1, 4, 1] = 4
        tables, diff = study.contrasts(scores)
        np.testing.assert_array_equal(tables["linear"]["M"][:, 0], [-4, -4])
        np.testing.assert_array_equal(diff["B"], [[-3, 0], [-3, -2]])
        scores[:, :, 0] += 27
        np.testing.assert_array_equal(study.contrasts(scores)[1]["B"], diff["B"])

    def test_listed_and_net_must_agree(self):
        b = np.tile([-1., 0.], (study.N, 1))
        self.assertEqual(study.matched.verdict(-b, True), "supported")
        self.assertEqual(study.matched.verdict(b, True), "contradicted")
        self.assertEqual(study.matched.verdict(-b, False), "inconclusive")
        b[:, 1] = -2
        self.assertEqual(study.matched.verdict(-b, True), "unresolved")
        b[0] = np.nan
        self.assertEqual(study.matched.verdict(-b, True), "inconclusive")


if __name__ == "__main__":
    unittest.main()
