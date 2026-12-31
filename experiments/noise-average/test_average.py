"""Geometry, projection and eight-track forecast checks."""

from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import average as study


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
        full = study.numerator(pulse, a, weights)/k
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

    def test_prediction_draws_only_prefix_and_nine_divisors(self):
        with patch.object(study, "raw_noise", wraps=study.raw_noise) as noise:
            study.record(study.REPLAY, "predict")
        prefix, y, v, *extra = noise.call_args_list
        self.assertEqual(prefix.args[0], [28122026, study.REPLAY, 25])
        self.assertLess(prefix.args[1], study.LENGTH)
        self.assertEqual(y.args, ([5111, study.REPLAY, 25], study.LENGTH))
        self.assertEqual(v.args, ([5124, study.REPLAY, 25], study.LENGTH))
        self.assertEqual([call.args for call in extra],
                         [([5125, study.REPLAY, 25, i], study.LENGTH) for i in range(2, 9)])

    def test_swapping_first_and_last_keeps_average_and_matched(self):
        original = study.raw_noise
        first, last = [5124, study.REPLAY, 25], [5125, study.REPLAY, 25, 8]

        def swap(seed, length):
            other = last if seed == first else first if seed == last else seed
            return original(other, length)

        x = study.averages(study.record(study.REPLAY, "predict"))
        with patch.object(study, "raw_noise", side_effect=swap):
            changed = study.averages(study.record(study.REPLAY, "predict"))
        study.close(x[[0, 8, 2, 3, 4, 5, 6, 7, 1]], changed)
        study.close(study.predict(x)[0], study.predict(changed)[0])
        self.assertGreater(np.max(abs(x[1]-changed[1])), 1e-6)

    def test_replay_uses_the_original_first_track_only(self):
        with patch.object(study, "raw_noise", wraps=study.raw_noise) as noise:
            row = study.record(study.REPLAY, "replay")
        self.assertEqual([call.args[0][0] for call in noise.call_args_list],
                         [28122026, 5111, 5124, 5109])
        self.assertEqual(study.averages(row).shape, (3, 3))

    def test_observation_never_uses_the_substitute(self):
        with patch.object(study, "raw_noise", wraps=study.raw_noise) as noise:
            study.record(study.REPLAY, "observe")
        self.assertEqual([call.args[0][0] for call in noise.call_args_list],
                         [28122026, 5111, 5109])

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
                  np.ones((9, 2, 1, 9)))
        with patch.object(study, "SIZE", 1):
            table = study.forecasts([record])
            with patch.object(Path, "read_text", return_value=table+"\n"):
                study.locked([record], Path("forecast.txt"))
            with patch.object(Path, "read_text", return_value=table.replace("1.", "2.")+"\n"):
                with self.assertRaises(ValueError):
                    study.locked([record], Path("forecast.txt"))

    def test_prediction_uses_mean_of_reduced_substitutes(self):
        scores = np.zeros((9, 2, 2, 9))
        scores[0, 0, 0, 0] = 8
        scores[0, 1, 1, 1:] = 4
        scores[1, :, :, 0] = 3
        scores[8, :, :, 0] = 5
        row = (None, np.array([[1, 2], [3, 4]]), None, scores)
        x = study.averages(row)
        study.close(x[:2], [[2, 1, 1], [3, 0, 3]])
        e, d, h = study.predict(x)
        study.close(e, [1, 0, 1])
        study.close(d, [0, 0, 4])
        study.close(h, [1, 1, 0])
        with patch.object(study, "SIZE", 1):
            table = study.forecasts([row])
        self.assertTrue(table.endswith(study.fmt([d, h], 12)))

    def test_missing_draw_and_nonfinite_prediction_rejected(self):
        x = np.ones((9, 3))
        with self.assertRaises(ValueError):
            study.predict(x[:8])
        x[-1, 1] = np.nan
        with self.assertRaises(ValueError):
            study.predict(x)


class ComparisonTests(unittest.TestCase):
    def test_paired_losses_and_control_subtraction(self):
        # First substitute is exactly right. Its own comparison can be negative
        # even when averaging beats the mean loss of all eight by identity.
        x = np.zeros((1, 9, 3))
        x[0, 0] = [6., 1., 5.]
        x[0, 1] = [8., 0., 8.]
        y = np.array([[8., 0., 8.]])
        errors, gains, single, checks = study.metrics(x, y)
        study.close(errors[:, 0], y-x[:, 0])
        study.close(errors[:, 1], np.zeros((1, 3)))
        study.close(errors[:, 2], [[7., 0., 7.]])
        study.close(errors[:, 3], y-study.FIXED)
        study.close(gains[0, 0], [-49., 0., -49.])
        study.close(gains[:, 1], (y-study.FIXED)**2-errors[:, 2]**2)
        study.close(gains[0, 2], [45., -1., 40.])
        study.close(single[:, 0], gains[:, 0])
        study.close(checks[0, 2], [7., 0., 7.])
        study.close(single.mean(axis=1), checks[:, 2])

    def test_average_is_independent_of_observation_and_excludes_matched(self):
        x = np.arange(54.).reshape(2, 9, 3)
        _, _, _, checks = study.metrics(x, np.zeros((2, 3)))
        altered = x.copy()
        altered[:, 0] += 3
        study.close(study.predict(x)[0], study.predict(altered)[0])
        _, _, _, other = study.metrics(altered, np.ones((2, 3)))
        study.close(checks[:, 2], other[:, 2])
        self.assertGreater(np.max(abs(checks[:, 1]-other[:, 1])), 1.)

    def test_matching_forecast_as_outcome_verifies_predicted_differences(self):
        x = np.arange(54.).reshape(2, 9, 3)
        _, d, h = study.predict(x)
        _, gains, _, checks = study.metrics(x, x[:, 0])
        study.close(gains[:, 0], d)
        study.close(gains[:, 2], h)
        study.close(checks[:, :2], np.zeros((2, 2, 3)))

    def test_changing_only_y_leaves_all_substitutes_fixed(self):
        original = study.raw_noise

        def replace_y(seed, length):
            if seed[0] == 5111:
                return -original(seed, length)
            return original(seed, length)

        x = study.averages(study.record(study.REPLAY, "predict"))
        with patch.object(study, "raw_noise", side_effect=replace_y):
            changed = study.averages(study.record(study.REPLAY, "predict"))
        np.testing.assert_array_equal(x[1:], changed[1:])
        self.assertGreater(np.max(abs(x[0]-changed[0])), 1e-6)

    def test_bounds_use_record_count_and_family(self):
        from scipy.stats import t

        x = np.array([[1., -2.], [2., 1.], [3., 4.]])
        for m in (1, 2, 4):
            half = np.array([1., 3.])*t.ppf(1-.025/m, 2)/np.sqrt(3)
            study.close(study.bounds(x, m), np.column_stack(([2., 1.], [2., 1.]-half,
                                                             [2., 1.]+half)))
        self.assertIsNone(study.bounds(x[:1]))

    def test_strict_bounds_and_missing_record(self):
        ci = np.ones((2, 3))
        self.assertEqual(study.verdict(ci), "supported")
        self.assertEqual(study.verdict(ci, 1), "unresolved")
        self.assertEqual(study.verdict(None), "unresolved")
        ci[0] = [1, 0, 2]
        self.assertEqual(study.verdict(ci), "unresolved")
        ci[1] = [-1, -2, 0]
        self.assertEqual(study.verdict(ci), "unresolved")
        ci[1] = [-2, -3, -1]
        self.assertEqual(study.verdict(ci), "contradicted")

    def test_omission_rechecks_eligibility(self):
        from contextlib import redirect_stdout
        from io import StringIO

        with redirect_stdout(StringIO()) as out:
            study.decisions(np.ones((4, 3, 3)), 1)
        self.assertIn("Primary B-E unresolved", out.getvalue())
        self.assertIn("Stable False", out.getvalue())
        self.assertIn("Omissions supported 1", out.getvalue())
        self.assertIn("Omissions unresolved 4", out.getvalue())

    def test_no_pairs_leaves_all_comparisons_unresolved(self):
        from contextlib import redirect_stdout
        from io import StringIO

        empty = (np.array([1, 0, 0]), np.empty((0, 2), dtype=int),
                 np.array([], dtype=int), None)
        with patch.object(study, "SIZE", 2), redirect_stdout(StringIO()) as out:
            study.output([empty]*2, [empty]*2)
        for label in ("B-E", "C-E", "E-A"):
            self.assertIn(label+" unresolved", out.getvalue())
        self.assertIn("Omissions unresolved 2", out.getvalue())

    def test_counts_are_positive_zero_negative(self):
        values = np.array([-1., 2., 0., 2., 3., 0.])
        np.testing.assert_array_equal(study.terms.signs(values), [3, 2, 1])

    def test_incomplete_or_different_pairs_stop_scoring(self):
        from contextlib import redirect_stdout
        from io import StringIO

        with self.assertRaises(ValueError):
            study.output([], [])
        row = (np.array([1, 1, 0]), np.array([[1, 2]]), np.array([0]), None)
        other = (row[0], np.array([[1, 3]]), row[2], None)
        with patch.object(study, "SIZE", 1), redirect_stdout(StringIO()):
            with self.assertRaises(AssertionError):
                study.output([row], [other])


if __name__ == "__main__":
    unittest.main()
