"""Pair geometry, averaging and record-level decisions with eight controls."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import unittest

import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parent))
import controls as study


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
        x = np.array([[1, 4, 6, 12]])
        np.testing.assert_array_equal(study.conditional(x).ravel(), [-5, -8, -3, -6])

    def test_eight_unique_controls_with_reproducible_times(self):
        trains = [study.schedule(1216, i) for i in range(9)]
        for block in range(2):
            self.assertEqual(len({x[block].tobytes() for x in trains}), 9)
            np.testing.assert_array_equal(trains[8][block], study.schedule(1216, 8)[block])

    def test_first_control_in_eight_but_not_seven(self):
        x = np.array([[[50., 10, 1, 2, 3, 4, 5, 6, 7]]])
        s = study.summaries(x)
        self.assertEqual(s["C7"].item(), 4.)
        self.assertEqual(s["C8"].item(), 4.75)
        self.assertEqual(s["Net1"].item(), 40.)
        self.assertEqual(s["Net8"].item(), 45.25)

    def test_interaction_cancels_listed_train_in_paired_change(self):
        x = np.random.default_rng(42).normal(size=(5, 4, 9))
        y = study.summaries(x)
        z = {k: study.interaction(v) for k, v in y.items()}
        study.close(z["Net8"]-z["Net1"], z["C1"]-z["C8"])
        study.close(z["C8"], study.interaction(x)[:, 1:].mean(axis=1))
        study.close(study.interaction(np.array([[1, 2, 4, 8]])), [3])

    def test_family_sizes(self):
        for m in (1, 2, 8):
            avg, low, high = study.bounds(np.arange(5), m)
            self.assertEqual(avg, 2)
            self.assertAlmostEqual(high-avg, t.isf(.025/m, 4)*np.sqrt(.5))
            self.assertAlmostEqual(avg-low, high-avg)

    def test_joint_prediction_and_two_separate_factors(self):
        first = np.tile([-1., 1.], (3, 1))
        second = -np.ones((3, 4, 2))
        self.assertEqual(study.decisions(first, second), ("supported",)*3)
        first[:, 1] = 0
        second[:, 0, 1] = 0
        second[:, 2, 0] = 1
        self.assertEqual(study.decisions(first, second),
                         ("unresolved", "unresolved", "contradicted"))
        first[:, 0] = 1
        self.assertEqual(study.decisions(first, second)[0], "contradicted")
        self.assertEqual(study.decisions(first[:1], second[:1]), ("unresolved",)*3)

    def test_partial_record_excluded_from_every_comparison(self):
        partial = ([1, 1, 0], [[1, 2]], np.array([0]), np.ones((1, 2, 9)))
        full = ([4, 4, 0], np.arange(8).reshape(4, 2), np.arange(4), np.ones((4, 2, 9)))
        batch = study.aggregate([full]+[partial]*(study.SIZE-1))
        self.assertTrue(np.isnan(batch[2][1:, 1:]).all())
        log = StringIO()
        with redirect_stdout(log):
            study.output(batch, study.FIRST)
        self.assertIn("Complete records 1 pairs 4", log.getvalue())
        self.assertIn("Primary unresolved", log.getvalue())
        self.assertNotIn("omissions", log.getvalue())


if __name__ == "__main__":
    unittest.main()
