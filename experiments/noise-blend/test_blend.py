"""Checks for correlation estimates, scoring and paired record inference."""

from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blend as study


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
        for expected, basis in zip(full, (study.ar1(np.eye(9), .5), np.eye(9),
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
        raw = np.random.default_rng(13).standard_normal((31, 3))
        indices = np.arange(9)
        for rho in (.3, .5, .7, 0.):
            basis = study.ar1(np.eye(9), rho)
            study.close(basis @ basis.T, rho**np.abs(indices[:, None]-indices))
            check = raw.copy()
            for i in range(1, len(raw)):
                check[i] = rho*check[i-1]+np.sqrt(1-rho**2)*raw[i]
            study.close(study.ar1(raw, rho), check)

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

        with (patch.object(study, "raw_noise", draw),
              patch.object(study, "covariances", wraps=study.covariances) as cov):
            row = study.record(study.FIRST, "predict")
        cov.assert_called_once()
        rho = row[4]
        old, fresh = rho[[0, 0, 0, 1]], rho[2:]
        delta = fresh-old
        w = delta**2/(delta**2+.15**2)
        mixed = old*(1-w)+fresh*w
        study.close(cov.call_args.args[0], [.3, .5, .7, 0., *rho, *mixed, *((old+fresh)/2)])
        r = study.FIRST
        self.assertEqual(calls, [[5135, r, 25], [5143, r, 25], [28122026, r, 25], [5111, r, 25]])
        self.assertEqual(row[3].shape, (18, 2, len(row[1]), 9))

    def test_lock_rejects_changed_record(self):
        path = Path(__file__).with_name("forecast.txt")
        raw = path.read_text(encoding="utf-8")
        table = study.frozen(path)
        self.assertEqual(table.shape, (1024, 85))
        np.testing.assert_array_equal(table[:, 0], np.arange(7232, 8256))
        np.testing.assert_array_equal(table[:, 1], table[:, 5:9].sum(axis=1))
        for changed in (raw.replace("7232", "7231", 1), raw.rstrip()+"1\n"):
            with patch.object(Path, "read_text", return_value=changed):
                with self.assertRaises(ValueError):
                    study.frozen(path)

    def test_verify_checks_estimates_decisions_and_pair_counts(self):
        row = (np.array([1, 1, 0]), np.array([[0, 1]]), np.array([0]),
               np.ones((18, 2, 1, 9)), study.calibrate(study.FIRST))
        with patch.object(study, "SIZE", 1):
            table = study.forecasts([row])
            forecasts, flags = study.verify(table)
            study.close(forecasts[0], [[1, 1, 0]]*18)
            np.testing.assert_array_equal(flags, table[:, 15:19])
            for i in [0, 1, *range(9, 31)]:
                altered = table.copy()
                altered[0, i] += .001
                with self.assertRaises(AssertionError):
                    study.verify(altered)
            with self.assertRaises(ValueError):
                study.forecasts([])
            table[0, -1] = np.nan
            with self.assertRaises(ValueError):
                study.verify(table)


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

    def test_independent_segments_share_only_within_age(self):
        old = np.random.default_rng([5135, 77, 25]).standard_normal((125, 3))
        new = np.random.default_rng([5143, 77, 25]).standard_normal((50, 3))
        with patch.object(study, "estimate", wraps=study.estimate) as call:
            values = study.calibrate(77)
        self.assertEqual(call.call_count, 6)
        for i, rho in enumerate((.5, 0., .3, .5, .7, 0.)):
            expected = study.ar1(old if i < 2 else new, rho)
            study.close(call.call_args_list[i].args[0], expected)
            study.close(values[i], study.estimate(expected))

    def test_absolute_difference_and_strict_threshold(self):
        just_over = np.nextafter(.15, 1.)
        for sign in (-1, 1):
            self.assertFalse(study.update(0., sign*.15))
            self.assertTrue(study.update(0., sign*just_over))
        self.assertFalse(study.update(-.8, -.79))

    def test_each_condition_sees_only_its_two_estimates(self):
        rho = np.array([[.4, -.1, .3, .6, .35, -.29]])
        np.testing.assert_array_equal(study.decisions(rho), [[False, True, False, True]])
        rho[:, 1] = -.29
        rho[:, 2] = .2
        np.testing.assert_array_equal(study.decisions(rho), [[True, True, False, False]])

    def test_weight_increases_smoothly_for_either_sign(self):
        for sign in (-1, 1):
            rho = sign*np.array([0., 0., 0., .075, .15, .30])
            w, mixed, half = study.blend(rho)
            study.close(w, [0., .2, .5, .8])
            study.close(mixed, sign*np.array([0., .015, .075, .24]))
            study.close(half, rho[2:]/2)
            self.assertTrue((np.diff(w) > 0).all())

    def test_blend_is_inside_interval_and_sees_only_its_own_pair(self):
        rng = np.random.default_rng(43)
        rho = rng.uniform(-.99, .99, (500, 6))
        old, fresh = rho[:, [0, 0, 0, 1]], rho[:, 2:]
        w, mixed, half = study.blend(rho)
        self.assertTrue(((w >= 0) & (w <= 1)).all())
        study.close(mixed, (1-w)*old+w*fresh)
        study.close(half, .5*old+.5*fresh)
        self.assertTrue((np.minimum(old, fresh) <= mixed).all())
        self.assertTrue((np.maximum(old, fresh) >= mixed).all())
        rho[:, 2] = .6
        rho[:, 1] = -.7
        for before, after in zip((w, mixed, half), study.blend(rho), strict=True):
            np.testing.assert_array_equal(before[:, 1:3], after[:, 1:3])

    def test_blend_precedes_covariance_powers(self):
        w, mixed, half = study.blend(np.array([0., 0., .15, .2, .7, -.2]))
        cov = study.covariances(mixed)
        self.assertAlmostEqual(cov[0, 0, 2], .075**2)
        self.assertNotAlmostEqual(cov[0, 0, 2], w[0]*.15**2)
        study.close(cov[0], study.covariances(half)[0])
        with self.assertRaises(ValueError):
            study.blend(np.full(6, np.nan))


class RepeatTests(unittest.TestCase):
    def test_independent_draws_use_fixed_seeds_and_shared_indices(self):
        ix = np.array([[4, 6], [6, 7]])

        def fake_reads(raw):
            return raw[:, :, None]

        with patch.object(study, "LENGTH", 10):
            z, j = [study.late(88, col, ix, fake_reads) for col in (0, 1)]
        for col, track in enumerate((z, j)):
            self.assertEqual(track.shape, (4, 32, 2, 2, 3))
            for i in range(32):
                seed = [5126, 88, 25, i+1, col]
                white = np.random.default_rng(seed).standard_normal((10, 3))
                for k, rho in enumerate((.3, .5, .7, 0.)):
                    study.close(track[k, i], study.ar1(white, rho)[ix])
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

    def test_observations_match_frozen_group_counts(self):
        table = np.array([[7232, 1, 1, 1, 0, 1, 0, 0, 0]])
        with patch.object(study, "SIZE", 1), patch.object(study, "REPEATS", 2):
            row = (np.array([1, 1, 0]), np.array([[1, 2]]), np.array([0]),
                   np.ones((4, 2, 2, 1, 9)), None)
            self.assertEqual(study.outcomes(table, [row]).shape, (1, 4, 2, 3))
            with self.assertRaises(AssertionError):
                study.outcomes(table, [(*row[:2], np.array([1]), *row[3:])])
            with self.assertRaises(ValueError):
                study.outcomes(table, [(*row[:3], row[3][:1], None)])

    def test_out_of_panel_or_unknown_mode(self):
        with self.assertRaises(ValueError):
            study.record(7231, "redraw")
        with self.assertRaises(ValueError):
            study.record(7232, "unknown")


class LossTests(unittest.TestCase):
    def test_switch_takes_whole_forecast_and_never_uses_known(self):
        lock = np.arange(54.).reshape(1, 18, 3)
        flags = np.array([[True, False, True, False]])
        with patch.object(study, "SIZE", 1):
            models = study.policies(lock, flags)
            expected = [[3, 0, 4, 6, 6, 10, 14], [3, 1, 4, 7, 4, 11, 15],
                        [3, 2, 4, 8, 8, 12, 16], [3, 3, 5, 9, 5, 13, 17]]
            study.close(models[0], lock[0, expected])
            lock[:, :4] += 100
            study.close(models[:, :, 2:], study.policies(lock, flags)[:, :, 2:])

    def test_selected_loss_equals_one_constant_in_every_repeat(self):
        rng = np.random.default_rng(13)
        lock = rng.normal(size=(2, 18, 3))
        flags = rng.random((2, 4)) > .5
        y = rng.normal(size=(2, 4, 32, 3))
        with patch.object(study, "SIZE", 2):
            models = study.policies(lock, flags)
            loss, expected = study.metrics(models, y)
        study.close(loss[..., 4, :], np.where(flags[..., None, None],
                                              loss[..., 3, :], loss[..., 2, :]))
        study.close(expected, (models-models[:, :, 1:2])**2)

    def test_incomplete_or_nonfinite_data(self):
        lock = np.ones((1, 18, 3))
        with patch.object(study, "SIZE", 1):
            with self.assertRaises(ValueError):
                study.policies(lock, np.zeros((1, 4)))
            with self.assertRaises(ValueError):
                study.metrics(lock, np.ones((1, 4, 32, 3)))
            with self.assertRaises(ValueError):
                study.metrics(np.ones((1, 4, 7, 3)), np.full((1, 4, 32, 3), np.nan))
        for bad in (np.zeros((4, 7)), np.full((4, 7), np.inf), np.full((4, 7), -1.)):
            with self.assertRaises(ValueError):
                study.statistics(bad)

    def test_strict_limits_and_separate_verdicts(self):
        ci = np.tile([.01, .1], (21, 1))
        ci[4] = [.001, .009]

        def verdicts():
            return [study.decision(ci, cols) for cols in study.TESTS.values()]

        self.assertEqual(verdicts(), ["supported"]*2)
        for i, limit in enumerate([0., 0., 0., 0., .01]):
            saved = ci[i].copy()
            ci[i] = limit
            self.assertEqual(verdicts()[0], "unresolved")
            self.assertEqual(verdicts()[1], "unresolved" if i == 2 else "supported")
            ci[i] = saved
        ci[4] = [.011, .02]
        self.assertEqual(verdicts(), ["contradicted", "supported"])
        ci[2] = [-.1, -.01]
        self.assertEqual(verdicts(), ["contradicted"]*2)

    def test_influence_by_absolute_change_first_id_breaks_ties(self):
        point = np.ones(21)
        excluded = np.ones((4, 21))
        excluded[:, :3] = [[1, 2, 3], [2, -2, 1], [3, 0, -1], [1, 4, 2]]
        np.testing.assert_array_equal(study.influence(point, excluded), [2, 1, 0, 0, 0])

    def test_bootstrap_resamples_records_and_recomputes_rmse(self):
        records = np.random.default_rng(6).uniform(.1, 1., (5, 4, 7))
        with patch.object(study, "BOOTSTRAPS", 251):
            point, ci, draws, omitted = study.compare(records)
        ids = np.random.default_rng([5135, 7232, 90]).integers(0, 5, (251, 5), dtype=np.int64)

        def direct(data):
            mse = data.mean(axis=0)
            g = 1-np.sqrt(mse/mse[:, :1])
            diff = g[:, 5:6]-g[:, [2, 3, 4, 6]]
            return [*diff.mean(axis=0), -g[3, 5], *diff.ravel()]

        study.close(point, direct(records))
        study.close(draws, [direct(records[i]) for i in ids])
        for i in range(21):
            p = .025/5 if i < 5 else .025
            study.close(ci[i], np.quantile(draws[:, i], [p, 1-p]))
        study.close(omitted, [direct(np.delete(records, i, axis=0)) for i in range(5)])

    def test_record_gain_distinguishes_adjacent_floats_from_a_tie(self):
        from fractions import Fraction

        rival = .00803620389675377
        mix = np.nextafter(rival, 0.)
        observations = [.003, .013666050557845296]
        mean = np.mean(observations)

        def exact(pred):
            return sum((Fraction(x)-Fraction(float(pred)))**2 for x in observations)/2

        expected = float(exact(rival)-exact(mix))
        self.assertLess(expected, 0.)
        actual = study.record_gain(mean, rival, mix)
        self.assertLess(actual, 0.)
        np.testing.assert_allclose(actual, expected, atol=0, rtol=1e-12)
        self.assertEqual(study.record_gain(mean, rival, rival), 0.)
        self.assertEqual(study.record_gain(mean, mix, rival), -actual)

    def test_output_with_one_row_per_record_and_repeat(self):
        from contextlib import redirect_stdout
        from io import StringIO

        out = StringIO()
        flags = np.tile([True, False, False, True], (3, 1))
        table = np.ones((3, 85))
        with patch.object(study, "SIZE", 3), patch.object(study, "REPEATS", 2):
            with redirect_stdout(out), patch.object(study, "BOOTSTRAPS", 251):
                y = np.ones((3, 4, 2, 3))
                study.output(table, flags, np.zeros((3, 4, 7, 3)), y)
        lines = out.getvalue().splitlines()
        self.assertEqual([s.split()[0] for s in lines[1:4]], ["7232", "7233", "7234"])
        self.assertEqual([s.split()[0] for s in lines[5:7]], ["1", "2"])
        self.assertIn("AR3 Switch updates 3", lines)
        self.assertIn("AR5 Switch updates 0", lines)
        self.assertIn("Records repeats paired draws 3 2 6", lines)


if __name__ == "__main__":
    unittest.main()
