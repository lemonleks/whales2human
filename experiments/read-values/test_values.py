"""Fixed reads, order averaging and record-level inference."""

from contextlib import redirect_stdout
from io import StringIO
from itertools import permutations
from pathlib import Path
import sys
import unittest

import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parent))
import values as study


class GeometryTests(unittest.TestCase):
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
        ids, offset, read, d = study.layout(grid/12.5, np.array([[1, 4]]), np.array([-1]))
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

    def test_two_read_phases_exclude_the_partner(self):
        scores = np.array([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
        np.testing.assert_array_equal(study.read_phases(scores, 2),
                                      [[[1, 2], [5, 6]], [[3, 4], [7, 8]]])


class DecompositionTests(unittest.TestCase):
    def test_reciprocal_and_invalid_lengths(self):
        study.close(study.inverse_length(np.array([[3., 4.]])), [.2])
        for value in (0., np.nan, np.inf):
            with self.assertRaises(ValueError):
                study.inverse_length(np.array([[value, 0.]]))

    def test_combinations_in_v_s_b_order(self):
        x = study.combinations([1., 3.], [2., 5.], [4., 8.])
        study.close(x, [2, 6, -1, 3, 6, 18, -3, 9])

    def test_all_six_paths_and_product_identity(self):
        v = np.array([[1., 2., 3.], [-2., 4., 5.]])
        s = study.inverse_length(v)
        b = np.array([.5, .8])
        x = study.combinations(v, s, b)
        total = np.zeros((3, 3))
        for order in permutations(range(3)):
            at = 0
            for factor in order:
                step = [4, 2, 1][factor]
                total[factor] += x[at+step]-x[at]
                at += step
        got = study.allocate(x)
        study.close(got, total/6)
        study.close(got, [(v[1]-v[0])*(b.mean()-s.mean()),
                          -v.mean(axis=0)*(s[1]-s[0]), v.mean(axis=0)*(b[1]-b[0])])
        study.close(study.allocate(x-x[:1]), got)

    def test_no_signal_cancels_both_norms(self):
        v = np.array([[3., 4.], [3., 0.]])
        b = study.inverse_length(v)
        parts = study.measure(study.combinations(v, b, b))
        study.close(parts[[0, 3, 4, 5]], 0.)
        self.assertGreater(np.linalg.norm(parts[1]), 0)
        study.close(parts[1], -parts[2])

    def test_reject_spurious_length_interaction(self):
        x = np.zeros(8)
        x[3] = 1
        with self.assertRaises(AssertionError):
            study.allocate(x)

    def test_all_eight_controls_count(self):
        study.close(study.streams(np.arange(9.)), [0, 4.5, -4.5])


class DecisionTests(unittest.TestCase):
    def test_two_families(self):
        for size in (4, 6):
            avg, lo, hi = study.bounds(np.arange(5), family=size)
            self.assertEqual(avg, 2)
            self.assertAlmostEqual(hi-avg, t.isf(.025/size, 4)*np.sqrt(.5))
            self.assertAlmostEqual(avg-lo, hi-avg)

    def test_all_four_bounds_required(self):
        x = np.ones((8, 2, 2))
        self.assertEqual(study.verdict(x), "supported")
        self.assertEqual(study.verdict(x, 1), "unresolved")
        self.assertEqual(study.verdict(x[:1]), "unresolved")
        for target in np.ndindex(2, 2):
            y = x.copy()
            y[:, target[0], target[1]] = 0
            self.assertEqual(study.verdict(y), "unresolved")
            y[:, target[0], target[1]] = -1
            self.assertEqual(study.verdict(y), "contradicted")

    def test_one_missing_record_and_omissions(self):
        x = np.zeros((8, 2, 1, 9))
        x[[2, 3, 6, 7], :, :, 0] = 1
        row = ([1, 1, 0], [[2, 5]], np.array([0]), None, x)
        missing = ([1, 1, 0], [], np.array([], dtype=int), None, None)
        log = StringIO()
        with redirect_stdout(log):
            study.output([missing]+[row]*(study.SIZE-1))
        self.assertIn("Decision unresolved stable False", log.getvalue())
        self.assertIn("Omissions supported 1\n", log.getvalue())
        self.assertIn("Omissions unresolved 127", log.getvalue())


if __name__ == "__main__":
    unittest.main()
