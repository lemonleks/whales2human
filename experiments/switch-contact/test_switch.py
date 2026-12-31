"""Phase switches, direct rendering and record-level inference."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import unittest

import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parent))
import switch as study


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

    def test_opposite_sides_and_fixed_nearest_sample(self):
        at = np.array([96.16, 99.96, 103.86, 196.14, 200.04, 203.84])
        target, shift, d = study.phases(at/12.5, np.array([1, 4]), np.array([-1, 1]))
        study.close(d, [.05, .05])
        study.close(target, [[99.95, 200.05], [100.05, 199.95]])
        study.close(at[[1, 4]] + 12.5*shift, target)
        np.testing.assert_array_equal(study.rates.readout.nearest(target), [[100, 200]]*2)

    def test_four_sample_gap_prevents_switch(self):
        with self.assertRaises(ValueError):
            study.phases(np.array([0., .32, .63]), np.array([1]), np.array([1]))

    def test_same_block_partner_stays_fixed(self):
        grid = np.array([[96.16, 99.96, 103.86, 107.67, 111.52, 115.40]])
        ids, offset, read, d = study.layout(grid/12.5, np.array([[1, 4]]), np.array([-1]), True)
        np.testing.assert_array_equal(ids.ravel(), [1, 1, 1, 1, 4])
        study.close(read.ravel(), [99.95, 100.05, 99.95, 100.05, 111.52])
        study.close(offset.ravel()*12.5, [-.01, -.01, .09, .09, 0.])

    def test_local_pulses_against_full_train(self):
        # The second row puts a different ordinal near the listed read.
        train = np.array([10+np.arange(49)*.305, 10.68+np.arange(49)*.319])
        ids = np.array([[13, 49+13]])
        side = np.array([-1, 1])
        shift = np.array([[-.008, .013]])
        ix, _ = study.rates.spans(np.array([174.99, 175.01]), 512)
        render = study.local_pulses(train, ids, shift, side, ix)
        keep = np.arange(98).reshape(2, 49) % 3 == 0
        expected = []
        for delta in (-.040, .040):
            for sign in (1, -1):
                block = train+shift.T
                block[np.arange(2), 13+sign*side] += delta
                rows = []
                for times, mask, span in zip(block, keep, ix, strict=True):
                    signal = np.zeros(512)
                    for t0, original in zip(times, mask, strict=True):
                        pos = 12.5*t0
                        k = int(pos)
                        u = pos-k
                        taps = np.array([1-u, u])*.5
                        signal[k:k+2] += taps if original else taps[::-1]
                    rows.append(signal[span])
                expected.append(rows)
        study.close(render(keep), expected)

    def test_fraction_guard_at_integer_boundary(self):
        # The two probes of ordinal 12 land at 181 and 181.99999999999997
        # in binary64. Continuing would silently violate the one-step check.
        train = (10.68+np.arange(49)*.319)[None]
        with self.assertRaises(AssertionError):
            study.local_pulses(train, np.array([[13]]), np.array([[.012]]),
                               np.array([1]), np.arange(172, 180)[None])

    def test_reject_overlapping_raw_taps(self):
        with self.assertRaises(ValueError):
            study.local_pulses(np.array([[.5, .7, .9]]), np.array([[1]]),
                               np.zeros((1, 1)), np.array([1]), np.arange(6, 14)[None])


class ScoreTests(unittest.TestCase):
    def test_signed_change_and_split(self):
        x = np.array([[1., 4., 6., 12.]]).T
        study.close(study.changes(x).ravel(), [11, 6.5, 4.5])
        study.close(study.changes(x-71), study.changes(x))

    def test_read_only_switch(self):
        study.close(study.changes(np.array([2., 5., 2., 5.])), [3, 0, 3])

    def test_all_eight_controls_count(self):
        study.close(study.streams(np.arange(9.)), [0, 4.5, -4.5])

    def test_two_simultaneous_intervals(self):
        avg, lo, hi = study.bounds(np.arange(5), family=2)
        self.assertEqual(avg, 2)
        self.assertAlmostEqual(hi-avg, t.isf(.05/4, 4)*np.sqrt(.5))
        self.assertAlmostEqual(avg-lo, hi-avg)

    def test_both_bounds_required_and_missing_records(self):
        positive = np.tile([2., 1., 1.], (3, 1))
        self.assertEqual(study.verdict(positive), "supported")
        self.assertEqual(study.verdict(positive, 1), "unresolved")
        self.assertEqual(study.verdict(positive[:1]), "unresolved")
        self.assertEqual(study.verdict(np.tile([2., 2., 0.], (3, 1))), "unresolved")
        self.assertEqual(study.verdict(np.tile([1., 2., -1.], (3, 1))), "contradicted")

    def test_missing_original_groups_do_not_drop_records(self):
        x = np.zeros((4, 1, 9))
        x[3, 0, 0] = 1
        row = ([1, 1, 0], [[2, 5]], np.array([0]), np.array([-1]), np.array([.1]), x)
        log = StringIO()
        with redirect_stdout(log):
            study.output([row]*study.SIZE)
        self.assertIn("Decision supported stable True", log.getvalue())
        self.assertIn("W=F pairs 0 records 0", log.getvalue())


if __name__ == "__main__":
    unittest.main()
