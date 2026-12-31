"""Geometry, shared covariance and record-level checks."""

from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import record_scores as study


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

    def test_sum_over_basis_matches_full(self):
        # Sum quadratic scores on the common raw grid.
        rng = np.random.default_rng(3)
        pulse = np.zeros((2, 2, 1, 1, 1, 15))
        pulse[..., ::3] = rng.standard_normal(pulse[..., ::3].shape)
        y = rng.standard_normal(pulse.shape)
        weights = rng.standard_normal((2, 15))
        a = study.operators(np.array([[29.95], [30.05]]))
        k = study.divisor(pulse, y)
        full = study.forecast(pulse, a, weights, k)
        joint = np.zeros_like(full)
        for i in range(9):
            z = np.zeros_like(pulse)
            z[..., ::3] = a[..., i][:, :, None, None]
            joint += study.observed(pulse, z, np.zeros_like(z), weights, k)
        study.close(full, joint)
        self.assertGreater(np.max(abs(full)), 1e-5)

    def test_replay_cannot_score_a_fresh_record(self):
        with self.assertRaises(ValueError):
            study.record(study.FIRST, "replay")
        with self.assertRaises(ValueError):
            study.record(study.FIRST, "typo")

    def test_prediction_draws_only_prefix_and_y(self):
        with patch.object(study, "raw_noise", wraps=study.raw_noise) as noise:
            study.record(study.REPLAY, "predict")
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
                  np.ones((1, 2, 1, 9)))
        with patch.object(study, "SIZE", 1):
            table = study.forecasts([record])
            with patch.object(Path, "read_text", return_value=table+"\n"):
                study.locked([record], Path("forecast.txt"))
            with patch.object(Path, "read_text", return_value=table.replace("1.", "2.")+"\n"):
                with self.assertRaises(ValueError):
                    study.locked([record], Path("forecast.txt"))

    def test_expected_gains_are_paired_after_averaging(self):
        scores = np.zeros((1, 2, 2, 9))
        scores[0, 0, 0, 0] = 8
        scores[0, 1, 1, 1:] = 4
        row = (None, np.array([[1, 2], [3, 4]]), None, scores)
        study.close(study.averages(row), [[2, 1, 1]])
        with patch.object(study, "SIZE", 2):
            zero = (None, np.array([[5, 6]]), None, np.zeros((1, 2, 1, 9)))
            table = study.forecasts([row, zero]).splitlines()
        self.assertEqual(table[-3], "Mean "+study.fmt([1, .5, .5]))
        self.assertEqual(table[-1], "Expected gain Random "+study.fmt([4, 1, 1], 12))


class ComparisonTests(unittest.TestCase):
    def test_random_loss_matches_all_derangements(self):
        from itertools import permutations

        f = np.array([[1., 3., -2.], [4., 2., 2.], [3., 4., -1.], [8., 2., 6.]])
        y = f[::-1]+.125
        loss, donor = study.losses(f, y)
        shifts = [list(p) for p in permutations(range(4)) if all(i != j for i, j in enumerate(p))]
        self.assertEqual(len(shifts), 9)
        expected = np.mean([(y-f[p])**2 for p in shifts], axis=0)
        study.close(loss[:, 2], expected)
        self.assertIn(donor.tolist(), shifts)
        study.close(loss[:, 3], (y-f[donor])**2)
        study.close(study.gains(f, y), (loss[:, 1:3]-loss[:, :1]).mean(axis=0))

    def test_mean_loss_differs_from_loss_of_the_mean_forecast(self):
        f = np.array([[0., 0., 0.], [1., 0., 1.], [-1., 0., -1.]])
        loss, _ = study.losses(f, np.zeros_like(f))
        study.close(loss[0, 2], [1., 0., 1.])

    def test_exact_forecasts_and_constant_forecasts(self):
        f = np.arange(15.).reshape(5, 3)
        expected = np.stack([((f-study.FIXED)**2).mean(axis=0), 2*f.var(axis=0, ddof=1)])
        study.close(study.gains(f, f), expected)
        flat = np.tile(study.FIXED, (5, 1))
        study.close(study.gains(flat, f), np.zeros((2, 3)))

    def test_delete_both_recipient_and_donor(self):
        from scipy.stats import t

        f = np.random.default_rng(72).standard_normal((6, 3))
        y = f+np.arange(6)[:, None]*.2

        def direct(which):
            scores = []
            for i in which:
                own = (y[i]-f[i])**2
                others = np.mean([(y[i]-f[j])**2 for j in which if j != i], axis=0)
                scores.append(np.stack([(y[i]-study.FIXED)**2-own, others-own]))
            return np.mean(scores, axis=0)[:, [0, 2]]

        ids = np.arange(len(f))
        for keep in [ids, ids[1:], ids[:-1]]:
            n = len(keep)
            mean = direct(keep)
            dropped = [direct(keep[keep != i]) for i in keep]
            half = t.ppf(.99375, n-1)*np.std(dropped, axis=0)*np.sqrt(n-1)
            study.close(study.intervals(f[keep], y[keep]),
                        np.stack([mean, mean-half, mean+half], axis=-1))

    def test_strict_boundaries_and_missing_record(self):
        ci = np.ones((2, 2, 3))
        self.assertEqual(study.verdict(ci), "supported")
        self.assertEqual(study.verdict(ci, 1), "unresolved")
        self.assertEqual(study.verdict(None), "unresolved")
        ci[1, 1] = [0, -1, 0]
        self.assertEqual(study.verdict(ci), "unresolved")
        ci[1, 1] = [-2, -3, -1]
        self.assertEqual(study.verdict(ci), "contradicted")
        self.assertEqual(study.verdict(ci[0]), "supported")

    def test_single_record_and_missing_pair(self):
        from contextlib import redirect_stdout
        from io import StringIO

        f = np.ones((1, 3))
        self.assertIsNone(study.losses(f, f)[1])
        with self.assertRaises(ValueError):
            study.intervals(f, f)
        missing = (np.array([1, 0, 0]), np.empty((0, 2), int), np.array([], int), None)
        record = (np.array([1, 1, 0]), np.array([[1, 2]]), np.array([0]),
                  np.ones((1, 2, 1, 9)))
        with patch.object(study, "SIZE", 2), redirect_stdout(StringIO()) as out:
            study.output([record, missing], [record, missing])
            self.assertIn("Joint unresolved", out.getvalue())
            with self.assertRaises(AssertionError):
                study.output([record, missing], [record, record])


if __name__ == "__main__":
    unittest.main()
