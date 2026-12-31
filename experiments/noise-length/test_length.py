"""Checks for correlation estimates, scoring and paired record inference."""

from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import length as study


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
        full = study.numerator(pulse, a, weights, study.covariances([.5, 0., -.3]))/k
        for expected, basis in zip(full, (study.ar1(np.eye(9)), np.eye(9),
                                          study.ar1(np.eye(9), -.3)), strict=True):
            joint = np.zeros_like(expected)
            for column in basis.T:
                z = np.zeros_like(pulse)
                z[..., ::3] = (a @ column)[:, :, None, None]
                joint += observed(pulse, z, np.zeros_like(z), weights, k)
            study.close(expected, joint)
        white = study.numerator(pulse, a, weights, study.covariances([0., 0.]))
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
        self.assertEqual(calls, [[5135, r, 25], [28122026, r, 25], [5111, r, 25]])
        self.assertEqual(row[3].shape, (8, 2, len(row[1]), 9))

    def test_lock_rejects_changed_record(self):
        path = Path(__file__).with_name("forecast.txt")
        raw = path.read_text(encoding="utf-8")
        table = study.frozen(path)
        self.assertEqual(table.shape, (256, 39))
        np.testing.assert_array_equal(table[:, 0], np.arange(3904, 4160))
        np.testing.assert_array_equal(table[:, 1], table[:, 5:9].sum(axis=1))
        with patch.object(Path, "read_text", return_value=raw.replace("3904", "3903", 1)):
            with self.assertRaises(ValueError):
                study.frozen(path)

    def test_verify_checks_estimates_and_all_predictions(self):
        row = (np.array([1, 1, 0]), np.array([[0, 1]]), np.array([0]),
               np.ones((8, 2, 1, 9)), np.tile([.4, -.1], (3, 1)))
        with patch.object(study, "SIZE", 1):
            table = study.forecasts([row])
            for i in range(9, 39):
                altered = table.copy()
                altered[0, i] += .001
                with self.assertRaises(AssertionError):
                    study.verify([row], altered)
            with self.assertRaises(ValueError):
                study.forecasts([])


class CalibrationTests(unittest.TestCase):
    def test_center_each_axis_and_keep_negative_sign(self):
        raw = np.random.default_rng(41).standard_normal((125, 3))
        x = raw-raw.mean(axis=0)
        dots = [np.dot(p, q) for p, q in zip(x[:-1], x[1:], strict=True)]
        energy = sum(np.dot(v, v) for group in (x[:-1], x[1:]) for v in group)
        study.close(study.estimate(raw+[17., 0., -10.]), 2*sum(dots)/energy)
        alternating = np.tile((-1.)**np.arange(125)[:, None], (1, 3))
        self.assertLess(study.estimate(alternating), -.99)

    def test_invalid_calibration_fails(self):
        for x in (np.zeros((125, 3)), np.full((125, 3), np.nan), np.ones((124, 3))):
            with self.assertRaises(ValueError):
                study.estimate(x)

    def test_separate_segment_with_shared_innovations(self):
        raw = np.random.default_rng([5135, 77, 25]).standard_normal((125, 3))
        with patch.object(study, "estimate", wraps=study.estimate) as call:
            values = study.calibrate(77)
        self.assertEqual(call.call_count, 6)
        for i, n in enumerate((25, 50, 125)):
            filtered = study.ar1(raw[:n])
            study.close(call.call_args_list[2*i].args[0], filtered)
            study.close(call.call_args_list[2*i+1].args[0], raw[:n])
            study.close(values[i], [study.estimate(filtered), study.estimate(raw[:n])])

    def test_suffix_changes_cannot_change_shorter_estimates(self):
        raw = np.random.default_rng(72).standard_normal((125, 3))
        expected = study.prefixes(raw)
        for i, n in enumerate((25, 50), 1):
            altered = raw.copy()
            altered[n:] += 25
            values = study.prefixes(altered)
            np.testing.assert_array_equal(values[:i], expected[:i])
            self.assertTrue((values[i:] != expected[i:]).all())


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
            study.record(3903, "redraw")
        with self.assertRaises(ValueError):
            study.record(3904, "unknown")


class LossTests(unittest.TestCase):
    def test_output_with_one_row_per_record_and_repeat(self):
        from contextlib import redirect_stdout
        from io import StringIO

        row = (np.array([1, 1, 0]), np.array([[0, 1]]), np.array([0]),
               np.ones((2, 2, 2, 1, 9)))
        out = StringIO()
        with patch.object(study, "SIZE", 3), patch.object(study, "REPEATS", 2):
            with redirect_stdout(out), patch.object(study, "BOOTSTRAPS", 251):
                study.output([row]*3, [row]*3, np.ones((3, 8, 3)))
        lines = out.getvalue().splitlines()
        self.assertEqual([s.split()[0] for s in lines[1:4]], ["3904", "3905", "3906"])
        self.assertEqual([s.split()[0] for s in lines[5:7]], ["1", "2"])
        self.assertIn("Records repeats paired draws 3 2 6", lines)
        self.assertIn("Retained fraction unstable denominator", lines)

    def test_model_order_and_loss_before_averaging(self):
        lock = np.broadcast_to(np.array([2., 1., 3., 4., 5., 6., 7., 8.])[:, None], (1, 8, 3))
        y = np.broadcast_to(np.array([1., -1.])[None, None, :, None], (1, 2, 2, 3))
        with patch.object(study, "SIZE", 1), patch.object(study, "REPEATS", 2):
            losses, predicted = study.metrics(lock, y)
        study.close(losses.mean(axis=2)[0, :, :, 2],
                    [[2., 5., 10., 26., 50.], [2., 2., 17., 37., 65.]])
        study.close(predicted[0, :, :, 2], [[1., 9., 25.], [9., 25., 49.]])

    def test_incomplete_or_nonfinite_data(self):
        lock = np.zeros((256, 8, 3))
        with self.assertRaises(ValueError):
            study.metrics(lock, np.zeros((256, 2, 31, 3)))
        y = np.zeros((256, 2, 32, 3))
        y[-1, -1, -1, -1] = np.nan
        with self.assertRaises(ValueError):
            study.metrics(lock, y)
        with self.assertRaises(ValueError):
            study.statistics(np.zeros((2, 5)))

    def test_strict_boundaries_and_separate_references(self):
        ci = np.tile([.001, .009], (12, 1))

        def checks():
            return [study.decision(ci, test) for test in study.TESTS]

        self.assertEqual(checks(), ["supported"]*5)
        ci[6, 1] = .01
        self.assertEqual(checks(), ["supported", "unresolved", "supported",
                                    "supported", "supported"])
        ci[3, 1] = .01
        ci[6] = [.011, .02]
        ci[8] = [-.02, 0.]
        ci[10] = [-.02, -.001]
        self.assertEqual(checks(), ["unresolved", "contradicted", "unresolved",
                                    "contradicted", "supported"])
        ci[7] = [-.02, -.001]
        self.assertEqual(checks()[2:], ["contradicted"]*3)
        ci[0] = [-.02, -.001]
        self.assertEqual(checks(), ["contradicted"]*5)

    def test_direct_share_has_no_cap_or_discarded_replicates(self):
        point = np.full(12, .1)
        point[1] = .11
        ci = np.tile([.01, .2], (12, 1))
        draws = np.tile(point, (10, 1))
        value, bounds = study.retained(point, ci, draws, 1, 7)
        study.close(value, 1.1)
        study.close(bounds, [1.1, 1.1])
        draws[0, 7] = 0.
        self.assertIsNone(study.retained(point, ci, draws, 1, 7)[1])
        ci[7, 0] = 0.
        self.assertEqual(study.retained(point, ci, draws, 1, 7), (None, None))
        study.close(study.retained(point, ci, draws, 1, 0)[1], [1.1, 1.1])

    def test_bootstrap_resamples_records_and_recomputes_rmse(self):
        records = np.arange(1., 51.).reshape(5, 2, 5)
        with patch.object(study, "BOOTSTRAPS", 251):
            point, ci, draws, omitted = study.compare(records)
        ids = np.random.default_rng([5135, 3904, 90]).integers(0, 5, (251, 5), dtype=np.int64)

        def direct(data):
            (b, a, c, e, g), (w, _, d, f, h) = np.sqrt(data.mean(axis=0))
            k, u, v, t = 1-a/b, 1-c/b, 1-e/b, 1-g/b
            return [k, u, u-.9*k, d/w-1, v, v-.9*k, f/w-1, t, t-.9*k, h/w-1,
                    u-.9*t, v-.9*t]

        study.close(point, direct(records))
        study.close(draws, [direct(records[i]) for i in ids])
        study.close(ci, np.quantile(draws, [.025/12, 1-.025/12], axis=0).T)
        study.close(omitted, [direct(np.delete(records, i, axis=0)) for i in range(5)])


if __name__ == "__main__":
    unittest.main()
