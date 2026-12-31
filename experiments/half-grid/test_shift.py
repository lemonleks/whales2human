"""Check fixed matches, sign and the origin shift throughout the signal path."""

from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shift as study


class GridTests(unittest.TestCase):
    def test_contacts_exchange_without_rematching(self):
        late = np.array([[0., .31, 1., 1.31]])
        matches, *_ = study.parent.design(late)
        pairs = np.concatenate(matches[:2])
        d, counts = study.geometry(late, pairs)
        np.testing.assert_array_equal(counts, [[2, 0], [0, 2]])
        np.testing.assert_allclose(d[0], [[.125, .375], [0., .5]])
        np.testing.assert_allclose(d[1], .5-d[0], atol=1e-14)
        np.testing.assert_array_equal(pairs, [[1, 3], [0, 2]])

    def test_reject_labels_from_shifted_grid(self):
        with self.assertRaises(AssertionError):
            study.geometry(np.array([[0., .31, 1., 1.31]]), np.array([[2, 0]]))

    def test_low_grid_cancels_in_signed_difference(self):
        original = np.array([[2., 5.], [3., 4.]])
        shifted = np.array([[9., 6.], [4., 3.]])
        pairs = np.array([[0, 1]])
        a = study.contrast(np.zeros_like(original), original, shifted, pairs)
        b = study.contrast(original, original, shifted, pairs)
        np.testing.assert_array_equal(a, [[3, 1], [-3, -1], [6, 2]])
        np.testing.assert_array_equal(a[2], b[2])

    def test_missing_record_cannot_be_dropped(self):
        data = np.zeros((2, 1, 2))
        empty = np.empty((0, 2), dtype=int)
        estimates = np.tile([1., 0.], (study.N, 1))
        estimates[0] = study.contrast(data, data, data, empty)[2]
        self.assertEqual(study.parent.verdict(estimates, True), "inconclusive")

    def test_origin_equals_translating_both_schedules_once(self):
        rep = 0
        times = [study.base.schedule(rep, c) for c in (0, 1)]
        arms = [study.rates.masks(t, 10, rep, c) for c, t in enumerate(times)]
        inputs = study.HIGH, rep, arms, [arms[0][0][1]]
        shifted = study.rates.cell(*inputs, origin=study.SHIFT)

        def translated(r, c):
            self.assertEqual(r, rep)
            return tuple(t - .040 for t in times[c])

        with patch.object(study.base, "schedule", translated):
            expected = study.rates.cell(*inputs)
        for a, b in zip(shifted, expected, strict=True):
            np.testing.assert_array_equal(a, b)


if __name__ == "__main__":
    unittest.main()
