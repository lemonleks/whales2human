"""Synthetic checks of both directions of the file 27 filter audit."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit as a


class FilterTests(unittest.TestCase):
    def test_skips_belong_to_last_kept_mark(self):
        times = np.array([0., .029, .149, .150, .200, .300])
        _, _, keep = a.check.match.train(times)
        self.assertEqual(keep.tolist(), [0, 3, 5])
        skipped, owners = a.skipped_rows(times, keep)
        self.assertEqual(owners.tolist(), [0, 0, 1])
        self.assertEqual(skipped.tolist(), [.029, .149, .200])

    def test_dropped_better_partner_and_controls(self):
        # Two dropped central alternatives count once. The second early
        # pair has a right control only. The last has no skip.
        tag = np.array([0., .020, .029, .031, 1., 1.040, 2.])
        _, _, keep = a.check.match.train(tag)
        d = tag[:, None] - np.array([.03, 1.03, 2.03])
        indices, rows = a.audit(d[keep], *a.skipped_rows(d, keep), 0.)
        self.assertEqual(indices.tolist(), [0, 1, 2])
        self.assertEqual(a.counts(rows), (3, 2, 1, 1, 1, 2, 0, 0, 0, 1, 1))

    def test_no_skips_and_empty_quarter(self):
        kept = np.array([[-.025, -.33], [.28, -.025]])
        indices, rows = a.audit(kept, np.empty((0, 2)), np.array([], dtype=int), 0.)
        self.assertEqual(len(indices), 2)
        self.assertEqual(a.counts(rows)[:6], (2, 0, 0, 0, 0, 2))
        self.assertEqual(a.counts(rows[:0]), (0,) * 11)

    def test_closed_boundaries_and_outside(self):
        self.assertEqual(a.inside(np.array([-.038, -.021, -.02099]), 0., a.EARLY).tolist(),
                         [True, True, False])
        for band in a.BANDS:
            d = np.array(band) / 1000
            self.assertTrue(a.inside(d, 0., band).all())

    def test_cut_from_each_source_and_each_open_cell(self):
        kept = np.array([[-.0208]])
        skipped = np.array([[.0034]])
        extra = np.array([[.0136]])
        points = a.probes((0., .001), kept, skipped, extra)
        np.testing.assert_allclose(points, np.array([0, 1, 2, 3, 4, 5, 6, 8, 10]) / 10000,
                                   rtol=0, atol=2e-10)

    def test_parent_interval_must_reproduce(self):
        offsets = np.zeros(46)
        offsets[:2] = [-.002, .002]
        fit = a.recover(offsets, (-.001, .001))
        np.testing.assert_allclose(fit, (-.001 - a.EPS, .001 + a.EPS))
        with self.assertRaises(ValueError):
            a.recover(offsets, (-.002, .002))
        with self.assertRaises(ValueError):
            a.recover(offsets[:-1], (-.001, .001))

    def test_skipped_boat_time_outside_the_early_group(self):
        boat = np.array([.875, 1., 1.025, 1.875, 2., 2.085])
        _, kept, _ = a.check.match.train(boat)
        tag = np.array([[1.], [2.]])
        extra = tag - np.setdiff1d(boat, kept)
        self.assertEqual(a.boat_counts(tag - kept, extra, 0.), (1, 0, 1, 0, 2))

    def test_majority_and_both_controls_required_at_every_fit(self):
        low = (24, 12, 1, 12, 1)
        high = (25, 13, 1, 13, 2)
        self.assertEqual(a.verdict([low]), "rejected")
        self.assertEqual(a.verdict([high]), "possible")
        self.assertEqual(a.verdict([high, low]), "unresolved")
        self.assertEqual(a.verdict([(25, 14, 1, 13, 13)]), "unresolved")


if __name__ == "__main__":
    unittest.main()
