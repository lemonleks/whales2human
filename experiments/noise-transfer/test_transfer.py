"""Checks for the frozen forecast and independent redraws."""

from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import transfer as study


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
        joint = np.zeros_like(full)
        for i in range(9):
            z = np.zeros_like(pulse)
            z[..., ::3] = a[..., i][:, :, None, None]
            joint += observed(pulse, z, np.zeros_like(z), weights, k)
        study.close(full, joint)
        self.assertGreater(np.max(abs(full)), 1e-5)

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
        self.assertEqual(calls, [[28122026, r, 25], [5111, r, 25], [5124, r, 25]]
                         + [[5125, r, 25, k] for k in range(2, 9)])
        self.assertEqual(row[3].shape, (9, 2, len(row[1]), 9))

    def test_lock_rejects_changed_record(self):
        path = Path(__file__).with_name("forecast.txt")
        raw = path.read_text(encoding="utf-8")
        table = study.frozen(path)
        self.assertEqual(table.shape, (256, 42))
        np.testing.assert_array_equal(table[:, 0], np.arange(3136, 3392))
        np.testing.assert_array_equal(table[:, 1], table[:, 5:9].sum(axis=1))
        with patch.object(Path, "read_text", return_value=raw.replace("3136", "3135", 1)):
            with self.assertRaises(ValueError):
                study.frozen(path)

    def test_verify_checks_each_substitute_before_averaging(self):
        row = (np.array([1, 1, 0]), np.array([[0, 1]]), np.array([0]),
               np.ones((9, 2, 1, 9)))
        with patch.object(study, "SIZE", 1):
            table = study.forecasts([row])
            table[0, 12] += .001
            table[0, 15] -= .001
            with self.assertRaises(AssertionError):
                study.verify([row], table)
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
            self.assertEqual(track.shape, (32, 2, 2, 3))
            for i, block in enumerate(track, 1):
                expected = np.random.default_rng([5126, 88, 25, i, col]).standard_normal((10, 3))
                np.testing.assert_array_equal(block, expected[ix])
                np.testing.assert_array_equal(block[0, 1], block[1, 0])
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
                   np.ones((2, 2, 1, 9)))
            self.assertEqual(study.outcomes([row], [row]).shape, (1, 2, 3))
            with self.assertRaises(AssertionError):
                study.outcomes([row], [(row[0], np.array([[2, 1]]), *row[2:])])
            with self.assertRaises(ValueError):
                study.outcomes([row], [(*row[:3], row[3][:1])])

    def test_out_of_panel_or_unknown_mode(self):
        with self.assertRaises(ValueError):
            study.record(3135, "redraw")
        with self.assertRaises(ValueError):
            study.record(3136, "unknown")


class LossTests(unittest.TestCase):
    def test_output_with_one_row_per_record_and_repeat(self):
        from contextlib import redirect_stdout
        from io import StringIO

        row = (np.array([1, 1, 0]), np.array([[0, 1]]), np.array([0]),
               np.ones((2, 2, 1, 9)))
        out = StringIO()
        with patch.object(study, "SIZE", 3), patch.object(study, "REPEATS", 2):
            with redirect_stdout(out):
                study.output([row]*3, [row]*3, np.zeros((3, 2, 3)))
        lines = out.getvalue().splitlines()
        self.assertEqual([s.split()[0] for s in lines[1:4]], ["3136", "3137", "3138"])
        self.assertEqual([s.split()[0] for s in lines[5:7]], ["1", "2"])
        self.assertIn("Records repeats outcomes 3 2 6", lines)
        self.assertIn("Omissions unresolved 3", lines)

    def test_gain_identity_and_loss_before_averaging(self):
        lock = np.zeros((1, 2, 3))
        lock[0, 1] = [1., 0., 1.]
        y = np.array([[[1., 0., 1.], [-1., 0., -1.]]])
        with patch.object(study, "SIZE", 1), patch.object(study, "REPEATS", 2):
            losses, gain, h, residual = study.metrics(lock, y)
            study.close(gain[0, :, 2], [-1., 3.])
            study.close(residual[0, :, 2], [-2., 2.])
            study.close(losses.mean(axis=1)[0, :, 2], [1., 2.])
            study.close(gain.mean(axis=1), h)

    def test_incomplete_or_nonfinite_data(self):
        lock = np.zeros((256, 2, 3))
        with self.assertRaises(ValueError):
            study.metrics(lock, np.zeros((256, 31, 3)))
        y = np.zeros((256, 32, 3))
        y[-1, -1, -1] = np.nan
        with self.assertRaises(ValueError):
            study.metrics(lock, y)

    def test_strict_boundaries(self):
        margin = np.array([2., 1.])
        ci = np.array([[0., -1., 1.], [0., -.5, .5]])
        self.assertEqual(study.decision(ci, margin), "supported")
        ci[0] = [-1., -2., 0.]
        self.assertEqual(study.decision(ci, margin), "unresolved")
        ci[0] = [-3., -4., -2.]
        self.assertEqual(study.decision(ci, margin), "unresolved")
        ci[0] = [-3., -4., -2.1]
        self.assertEqual(study.decision(ci, margin), "contradicted")
        ci[0] = [3., 2.1, 4.]
        self.assertEqual(study.decision(ci, margin), "contradicted")

    def test_intervals_group_by_record_and_repeat(self):
        from scipy.stats import t

        records = np.arange(15.).reshape(5, 3)*[1., 2., 3.]
        draws = np.arange(9.).reshape(3, 3)*[3., 1., 2.]
        expected = np.array([10., 20., 30.])
        ci, gain_ci, margin, omitted, mc, c8 = study.intervals(records, draws, expected)
        study.close(margin, [5., 15.])
        study.close(gain_ci-ci, np.repeat([[10.], [30.]], 3, axis=1))
        self.assertEqual(omitted.shape, (5, 2, 3))
        study.close(omitted[0], study.bounds(records[1:, [0, 2]]))
        for i, (source, interval) in enumerate(((records, ci), (draws, mc))):
            n = len(source)
            se = source.std(axis=0, ddof=1)/np.sqrt(n)
            study.close(interval[:, 2]-interval[:, 0], se[[0, 2]]*t.ppf(.9875, n-1))
            study.close(c8[i, 2]-c8[i, 0], se[1]*t.ppf(.975, n-1))


if __name__ == "__main__":
    unittest.main()
