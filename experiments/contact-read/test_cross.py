"""Geometry, score signs and uncertainty for the two matched marks."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import unittest

import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cross as study


class GeometryTests(unittest.TestCase):
    def test_order_of_cells_and_mark_roles(self):
        # Earlier is closer throughout. Phase selects the contact or the read.
        center = np.array([10.90, 10.35, 10.90, 10.65, 10.10, 10.35, 10.10, 10.65])
        grid = center[:, None] + [-3.76, 0, 3.88]
        ids = np.arange(1, grid.size, 3)
        times = grid/12.5
        left = -np.ones(len(ids), dtype=int)
        np.testing.assert_array_equal(study.labels(times, ids, left), [0, 1, 2, 3])
        np.testing.assert_array_equal(study.labels(times, ids, -left), [3, 2, 1, 0])
        with self.assertRaises(AssertionError):
            study.labels(times, ids[::-1], left)

    def test_nearest_half_step_and_two_tap_edges(self):
        raw, nearest = study.reach(np.array([10.49, 10.5, 10.49, 10.5, 10.5]),
                                   np.array([6, 6, 14, 14, 15]))
        np.testing.assert_array_equal(raw, [1, 1, 1, 1, 0])
        np.testing.assert_array_equal(nearest, [1, 0, 0, 1, 0])

    def test_unrelated_train_only_moves_selected_ordinal(self):
        # The listed read is displaced. The next pulse beyond its neighbor is visible.
        fixed = np.array([[2.2, 6.2, 10.2, 14.2, 18.2]])
        ix = np.arange(11, 19)[None]
        build = study.shifted_windows([fixed, fixed-.5, fixed+.5], np.array([2]),
                                      ix, np.array([1]), False)
        raw = np.array([[1, 0, 0, 2, 3, 0, 0, 4]])
        earlier = np.array([[0, 0, 5, 6, 0, 0, 7, 8]])
        later = np.array([[9, 0, 0, 8, 7, 0, 0, 6]])
        ne, fe, nl, fl = build([raw, earlier, later])
        np.testing.assert_array_equal(ne, [[1, 0, 5, 6, 0, 0, 0, 4]])
        np.testing.assert_array_equal(nl, [[1, 0, 0, 8, 7, 0, 0, 4]])
        np.testing.assert_array_equal(fe, raw)
        np.testing.assert_array_equal(fl, raw)

    def test_reject_bad_mixed_spacing(self):
        x = np.array([[6.1, 9.2, 12.3]])
        with self.assertRaises(ValueError):
            study.shifted_windows([x, x-.5, x+.5], np.array([1]), np.arange(6, 14)[None],
                                  np.array([-1]), True)


class ScoreTests(unittest.TestCase):
    def test_components_keep_signed_w_and_cancel_fixed_terms(self):
        h = np.zeros((2, 4, 2))
        h[0] = [[8, 4], [1, 0], [5, 3], [2, 1]]
        h[1, 0] = [2, 4]
        np.testing.assert_array_equal(study.components(h), [[4, -1]])
        np.testing.assert_array_equal(study.components(h+21), [[4, -1]])

    def test_every_difference_holds_one_label_fixed(self):
        x = np.array([1, 4, 6, 12])[None, :, None]
        np.testing.assert_array_equal(study.conditional(x).ravel(), [-5, -8, -3, -6])

    def test_control_subtracted_before_interval(self):
        x = study.streams(np.array([[1., 2.], [2., 3.], [5., 6.]]))
        np.testing.assert_array_equal(study.bounds(x)[2], [-1, -1, -1])

    def test_eight_simultaneous_intervals(self):
        x = np.arange(5)
        avg, low, high = study.bounds(x, family=8)
        self.assertEqual(avg, 2)
        self.assertAlmostEqual(high-avg, t.isf(.05/16, 4)*np.sqrt(.5))
        self.assertAlmostEqual(avg-low, high-avg)

    def test_each_factor_requires_four_negative_intervals(self):
        x = -np.ones((3, 4, 3))
        x[:, :, 1] = 0
        self.assertEqual(study.decisions(x), ("supported", "supported"))
        x[:, 0, 2] = 0
        x[:, 3, 0] = 1
        self.assertEqual(study.decisions(x), ("unresolved", "contradicted"))
        self.assertEqual(study.decisions(x[:1]), ("unresolved", "unresolved"))

    def test_empty_cells_are_never_imputed(self):
        partial = ([1, 1, 0], [[1, 2]], np.array([0]), np.ones((1, 2, 2)))
        full = ([4, 4, 0], np.arange(8).reshape(4, 2), np.arange(4), np.ones((4, 2, 2)))
        log = StringIO()
        with redirect_stdout(log):
            study.output([full]+[partial]*(study.SIZE-1))
        self.assertIn("Complete records 1 pairs 4", log.getvalue())
        self.assertIn("NA NA NA", log.getvalue())
        self.assertIn("Insufficient complete records", log.getvalue())


if __name__ == "__main__":
    unittest.main()
