"""Geometry, shared covariance and record-level checks."""

from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import expect as study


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


class PredictionTests(unittest.TestCase):
    def test_common_indices_against_unit_inputs(self):
        at = np.array([[32.91, 50.02], [33.09, 49.98]])
        grid = study.operators(at)
        ix, u = study.rates.spans(at, 80)
        q = np.array([33, 50])
        for k in range(9):
            signal = np.zeros((80, 3))
            signal[q-4+k, 0] = 1
            reads = study.rates.reads(signal[ix], u)[:, 0, ..., ::3]
            study.close(grid[..., k], reads.swapaxes(0, 1))

    def test_sum_over_basis_matches_full_and_rival(self):
        # Sum quadratic scores on raw unit inputs, with and without sharing.
        rng = np.random.default_rng(3)
        pulse = np.zeros((2, 2, 1, 1, 1, 15))
        pulse[..., ::3] = rng.standard_normal(pulse[..., ::3].shape)
        y = rng.standard_normal(pulse.shape)
        weights = rng.standard_normal((2, 15))
        a = study.operators(np.array([[29.95], [30.05]]))
        full, within, cross, shared, exclusive = study.forecast(pulse, y, a, weights)

        def score(z):
            _, _, zy, jy = study.interaction(pulse, z, np.zeros_like(z), y, weights)
            return zy-jy

        joint = np.zeros_like(full)
        separate = np.zeros_like(full)
        common = np.zeros_like(full)
        for k in range(9):
            z = np.zeros_like(pulse)
            z[..., ::3] = a[..., k][:, :, None, None]
            joint += score(z)
            common += score(z)*np.any(z != 0, axis=-1).all(axis=0)
            for phase in range(2):
                single = z.copy()
                single[phase] = 0
                separate += score(single)
        study.close(full, joint)
        study.close(within, separate)
        study.close(cross, joint-separate)
        study.close(shared, common)
        study.close(exclusive, joint-common)
        self.assertGreater(np.max(abs(cross)), 1e-5)

    def test_prediction_draws_only_prefix_and_y(self):
        with patch.object(study, "raw_noise", wraps=study.raw_noise) as noise:
            study.record(study.REPLAY, True)
        prefix, y = noise.call_args_list
        self.assertEqual(prefix.args[0], [28122026, study.REPLAY, 25])
        self.assertLess(prefix.args[1], study.LENGTH)
        self.assertEqual(y.args, ([5111, study.REPLAY, 25], study.LENGTH))

    def test_padding_overlap_and_zero_divisor_rejected(self):
        self.assertEqual(study.prefix_limit(np.array([3]), np.array([4])), 4)
        with self.assertRaises(ValueError):
            study.prefix_limit(np.array([3]), np.array([3]))
        with self.assertRaises(ValueError):
            study.divisor(np.ones((2, 15)), -np.ones((2, 15)))


class RecordTests(unittest.TestCase):
    def test_forecast_lock_and_incomplete_batch(self):
        with self.assertRaises(ValueError):
            study.forecasts([])
        record = (np.array([1, 1, 0]), np.array([[1, 2]]), np.array([0]),
                  np.ones((5, 2, 1, 9)))
        with patch.object(study, "SIZE", 1):
            table = study.forecasts([record])
            with patch.object(Path, "read_text", return_value=table+"\n"):
                study.locked([record], Path("forecast.txt"))
            with patch.object(Path, "read_text", return_value=table.replace("1.", "2.")+"\n"):
                with self.assertRaises(ValueError):
                    study.locked([record], Path("forecast.txt"))

    def test_paired_gain_uses_the_adjusted_record(self):
        pred = np.zeros((5, 3))
        pred[0] = [2, 1, 1]
        pred[1] = [4, 2, 2]
        obs = np.zeros((9, 3))
        obs[5] = [4, 3, 1]
        obs[3] = [1, 0, 1]
        scores = study.metrics(pred, obs)
        study.close(scores[5:7], obs[[5, 3]])
        study.close(scores[7:], [[2, 2, 0], [0, 1, -1], [-4, -3, 1]])

    def test_joint_margin_is_strict(self):
        m = study.MARGIN
        self.assertEqual(study.equivalence(np.array([0, -m/2, m/2])), "supported")
        for edge in ([0, -m, m/2], [0, 0, m], [m, 0, 2*m]):
            self.assertEqual(study.equivalence(np.array(edge)), "unresolved")
        for sign in (-1, 1):
            x = np.zeros((3, 2, 2))
            x[:, 1, 0] = sign*2*m
            self.assertEqual(study.verdict(x, 0), "contradicted")

    def test_missing_data_and_singletons(self):
        x = np.zeros((3, 2, 2))
        self.assertEqual(study.verdict(x, 0), "supported")
        self.assertEqual(study.verdict(x, 1), "unresolved")
        self.assertEqual(study.verdict(x[:1], 0), "unresolved")
        self.assertEqual(study.bounds(x[:1]).shape, (2, 2, 1))
        with self.assertRaises(ValueError):
            study.output([], [])

    def test_secondary_comparison(self):
        gain = np.array([[1., 4.], [1., 4.]])
        self.assertEqual(study.advantage(study.bounds(gain, 2)), "supported")
        gain[:, 1] = 0
        self.assertEqual(study.advantage(study.bounds(gain, 2)), "unresolved")
        gain[:, 1] = -1
        self.assertEqual(study.advantage(study.bounds(gain, 2)), "contradicted")
        self.assertEqual(study.advantage(study.bounds(gain[:1], 2)), "unresolved")


if __name__ == "__main__":
    unittest.main()
