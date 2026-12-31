"""Checks for paired AR(1) and white forecasts and observations."""

from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import covariance as study


def observed(pulse, z, j, weights, k):
    """Single-repeat reference with both full projections, including the pulse."""
    mn, mf = (pulse*z).sum(axis=-1)
    mixed = 2*(mf-mn)/k

    def score(noise):
        projected = np.einsum("o...i,oi->o...", (pulse+noise).mean(axis=0), weights)
        return projected*mixed

    return score(z)-score(j)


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
        for expected, basis in zip(full, (study.ar1(np.eye(9)), np.eye(9)), strict=True):
            joint = np.zeros_like(expected)
            for column in basis.T:
                z = np.zeros_like(pulse)
                z[..., ::3] = (a @ column)[:, :, None, None]
                joint += observed(pulse, z, np.zeros_like(z), weights, k)
            study.close(expected, joint)
        white = study.numerator(pulse, a, weights, rho=0.)
        study.close(white[0], white[1])
        study.close(white[1]/k, full[1])
        self.assertGreater(np.max(abs(full[0]-full[1])), 1e-5)

    def test_stationary_filter_including_start_and_axes(self):
        eye = np.eye(9)
        basis = study.ar1(eye)
        indices = np.arange(9)
        study.close(basis @ basis.T, .5**np.abs(indices[:, None]-indices))
        raw = np.random.default_rng(13).standard_normal((31, 3))
        check = raw.copy()
        for i in range(1, len(raw)):
            check[i] = .5*check[i-1]+np.sqrt(.75)*raw[i]
        study.close(study.ar1(raw), check)
        study.close(study.ar1(raw, rho=0.), raw)

    def test_disjoint_indices_and_valid_lengths(self):
        self.assertEqual(study.prefix_limit(np.array([3]), np.array([4])), 4)
        with self.assertRaises(ValueError):
            study.prefix_limit(np.array([3]), np.array([3]))
        with self.assertRaises(ValueError):
            study.divisor(np.ones((2, 15)), -np.ones((2, 15)))

    def test_early_prefix_and_backgrounds_are_identical(self):
        seed = [28122026, 2880, 25]
        prefix = study.raw_noise(seed, 80)
        np.testing.assert_array_equal(prefix, study.raw_noise(seed, 240)[:80])

    def test_predictions_never_draw_observation_noise(self):
        calls = []
        original = study.raw_noise

        def draw(seed, rows):
            self.assertNotIn(seed[0], (5109, 5126))
            if seed[0] == 28122026:
                self.assertLess(rows, 120*33*study.RATE)
            calls.append(seed)
            return original(seed, rows)

        with patch.object(study, "raw_noise", draw):
            row = study.record(study.FIRST, "predict")
        r = study.FIRST
        self.assertEqual(calls, [[28122026, r, 25], [5111, r, 25]])
        self.assertEqual(row[3].shape, (2, 2, len(row[1]), 9))

    def test_lock_rejects_changed_record(self):
        path = Path(__file__).with_name("forecast.txt")
        raw = path.read_text(encoding="utf-8")
        table = study.frozen(path)
        self.assertEqual(table.shape, (256, 18))
        np.testing.assert_array_equal(table[:, 0], np.arange(3392, 3648))
        np.testing.assert_array_equal(table[:, 1], table[:, 5:9].sum(axis=1))
        with patch.object(Path, "read_text", return_value=raw.replace("3392", "3391", 1)):
            with self.assertRaises(ValueError):
                study.frozen(path)

    def test_verify_checks_both_predictions_and_expected_gain(self):
        row = (np.array([1, 1, 0]), np.array([[0, 1]]), np.array([0]),
               np.ones((2, 2, 1, 9)))
        with patch.object(study, "SIZE", 1):
            table = study.forecasts([row])
            for i in (9, 12, 15):
                altered = table.copy()
                altered[0, i] += .001
                with self.assertRaises(AssertionError):
                    study.verify([row], altered)
            with self.assertRaises(ValueError):
                study.forecasts([])


class RepeatTests(unittest.TestCase):
    def test_independent_draws_use_fixed_seeds_and_shared_indices(self):
        ix = np.array([[4, 6], [6, 7]])

        def fake_reads(raw):
            return raw[:, :, None]

        with patch.object(study, "LENGTH", 10):
            z, j = [study.late(88, col, ix, fake_reads) for col in (0, 1)]
        for col, track in enumerate((z, j)):
            self.assertEqual(track.shape, (2, 32, 2, 2, 3))
            for i in range(32):
                seed = [5126, 88, 25, i+1, col]
                white = np.random.default_rng(seed).standard_normal((10, 3))
                np.testing.assert_array_equal(track[1, i], white[ix])
                study.close(track[0, i], study.ar1(white)[ix])
                np.testing.assert_array_equal(track[:, i, 0, 1], track[:, i, 1, 0])
        self.assertFalse(np.array_equal(z, j))

    def test_repeats_agree_with_full_single_observation(self):
        rng = np.random.default_rng(88)
        pulse = rng.standard_normal((2, 2, 4, 2, 5, 15))
        weights = rng.standard_normal((2, 15))
        y = rng.standard_normal((2, 2, 1, 2, 5, 15))
        k = study.divisor(pulse, y)
        z, j = rng.standard_normal((2, 3, 2, 2, 2, 5, 15))
        result = study.redraw(pulse, z, z.mean(1)-j.mean(1), weights, k)
        for i in range(3):
            full = observed(pulse, z[i, :, :, None], j[i, :, :, None], weights, k)
            study.close(result[i], study.probes(full[0]-full[1]))
        self.assertGreater(np.max(abs(result)), 1e-6)
        study.close(study.redraw(pulse, z, np.zeros_like(z.mean(1)), weights, k), 0.)
        study.close(study.redraw(pulse, np.zeros_like(z), -j.mean(1), weights, k), 0.)

    def test_forecasts_and_new_draws_use_the_same_pairs(self):
        with patch.object(study, "SIZE", 1), patch.object(study, "REPEATS", 2):
            row = (np.array([1, 1, 0]), np.array([[1, 2]]), np.array([0]),
                   np.ones((2, 2, 2, 1, 9)))
            self.assertEqual(study.outcomes([row], [row]).shape, (1, 2, 2, 3))
            with self.assertRaises(AssertionError):
                study.outcomes([row], [(row[0], np.array([[2, 1]]), *row[2:])])
            with self.assertRaises(ValueError):
                study.outcomes([row], [(*row[:3], row[3][:1])])

    def test_out_of_panel_or_unknown_mode(self):
        with self.assertRaises(ValueError):
            study.record(3391, "redraw")
        with self.assertRaises(ValueError):
            study.record(3392, "unknown")


class LossTests(unittest.TestCase):
    def test_output_with_one_row_per_record_and_repeat(self):
        from contextlib import redirect_stdout
        from io import StringIO

        row = (np.array([1, 1, 0]), np.array([[0, 1]]), np.array([0]),
               np.ones((2, 2, 2, 1, 9)))
        out = StringIO()
        with patch.object(study, "SIZE", 3), patch.object(study, "REPEATS", 2):
            with redirect_stdout(out):
                study.output([row]*3, [row]*3, np.zeros((3, 2, 3)))
        lines = out.getvalue().splitlines()
        self.assertEqual([s.split()[0] for s in lines[1:4]], ["3392", "3393", "3394"])
        self.assertEqual([s.split()[0] for s in lines[5:7]], ["1", "2"])
        self.assertIn("Records repeats paired draws 3 2 6", lines)
        self.assertIn("Omissions unresolved 3", lines)

    def test_gain_identity_and_loss_before_averaging(self):
        lock = np.array([[[1., 0., 1.], [0., 0., 0.]]])
        y = np.array([[[[1., 0., 1.], [3., 0., 3.]],
                       [[1., 0., 1.], [-1., 0., -1.]]]])
        with patch.object(study, "SIZE", 1), patch.object(study, "REPEATS", 2):
            losses, g, h, residual = study.metrics(lock, y)
            study.close(g[0, :, :, 2], [[1., 5.], [-1., 3.]])
            study.close(residual[0, :, :, 2], [[0., 4.], [-2., 2.]])
            study.close(losses.mean(axis=2)[0, :, :, 2], [[2., 5.], [2., 1.]])
            study.close(h, [[1., 0., 1.]])
            _, swapped, _, _ = study.metrics(lock[:, ::-1], y[:, ::-1])
            study.close(swapped, g[:, ::-1])

    def test_incomplete_or_nonfinite_data(self):
        lock = np.zeros((256, 2, 3))
        with self.assertRaises(ValueError):
            study.metrics(lock, np.zeros((256, 2, 31, 3)))
        y = np.zeros((256, 2, 32, 3))
        y[-1, -1, -1, -1] = np.nan
        with self.assertRaises(ValueError):
            study.metrics(lock, y)

    def test_strict_boundaries(self):
        ci = np.tile([2., 1., 3.], (4, 1))
        self.assertEqual(study.decision(ci), "supported")
        for row in ([1., 0., 2.], [-1., -2., 0.]):
            ci[1] = row
            self.assertEqual(study.decision(ci), "unresolved")
        ci[1] = [-2., -3., -1.]
        self.assertEqual(study.decision(ci), "contradicted")

    def test_intervals_group_by_record_and_repeat(self):
        from scipy.stats import t

        scale = np.arange(1., 7.).reshape(2, 3)
        gains = np.arange(30.).reshape(5, 2, 3)*scale
        residual = gains/2
        draws = np.arange(18.).reshape(3, 2, 3)/scale
        ci, omitted, r, mc = study.intervals(gains, residual, draws)
        self.assertEqual(omitted.shape, (5, 4, 3))
        study.close(omitted[0], study.bounds(gains[1:]))
        for x, interval in ((gains, ci), (residual, r), (draws, mc)):
            n = len(x)
            cols = x.reshape(n, 6)[:, [0, 2, 3, 5]]
            se = cols.std(axis=0, ddof=1)/np.sqrt(n)
            study.close(interval[:, 0], cols.mean(axis=0))
            study.close(interval[:, 2]-interval[:, 1], 2*se*t.ppf(.99375, n-1))


if __name__ == "__main__":
    unittest.main()
