"""Checks for correlation estimates, scoring and paired record inference."""

from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import drift as study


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

        with patch.object(study, "raw_noise", draw):
            row = study.record(study.FIRST, "predict")
        r = study.FIRST
        self.assertEqual(calls, [[5135, r, 25], [28122026, r, 25], [5111, r, 25]])
        self.assertEqual(row[3].shape, (12, 2, len(row[1]), 9))

    def test_lock_rejects_changed_record(self):
        path = Path(__file__).with_name("forecast.txt")
        raw = path.read_text(encoding="utf-8")
        table = study.frozen(path)
        self.assertEqual(table.shape, (1024, 53))
        np.testing.assert_array_equal(table[:, 0], np.arange(5184, 6208))
        np.testing.assert_array_equal(table[:, 1], table[:, 5:9].sum(axis=1))
        with patch.object(Path, "read_text", return_value=raw.replace("5184", "5183", 1)):
            with self.assertRaises(ValueError):
                study.frozen(path)

    def test_verify_checks_estimates_and_all_predictions(self):
        row = (np.array([1, 1, 0]), np.array([[0, 1]]), np.array([0]),
               np.ones((12, 2, 1, 9)), np.tile([.2, .4, .6, -.1], (2, 1)))
        with patch.object(study, "SIZE", 1):
            table = study.forecasts([row])
            for i in range(9, 53):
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
        self.assertEqual(call.call_count, 8)
        for i, n in enumerate((50, 125)):
            for j, rho in enumerate((.3, .5, .7, 0.)):
                track = study.ar1(raw[:n], rho)
                study.close(call.call_args_list[4*i+j].args[0], track)
                study.close(values[i, j], study.estimate(track))

    def test_suffix_changes_cannot_change_shorter_estimates(self):
        raw = np.random.default_rng(72).standard_normal((125, 3))
        expected = study.prefixes(raw)
        altered = raw.copy()
        altered[50:] += 25
        values = study.prefixes(altered)
        np.testing.assert_array_equal(values[0], expected[0])
        self.assertTrue((values[1] != expected[1]).all())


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

    def test_forecasts_and_new_draws_use_the_same_pairs(self):
        with patch.object(study, "SIZE", 1), patch.object(study, "REPEATS", 2):
            row = (np.array([1, 1, 0]), np.array([[1, 2]]), np.array([0]),
                   np.ones((4, 2, 2, 1, 9)))
            self.assertEqual(study.outcomes([row], [row]).shape, (1, 4, 2, 3))
            with self.assertRaises(AssertionError):
                study.outcomes([row], [(row[0], np.array([[2, 1]]), *row[2:])])
            with self.assertRaises(ValueError):
                study.outcomes([row], [(*row[:3], row[3][:1])])

    def test_out_of_panel_or_unknown_mode(self):
        with self.assertRaises(ValueError):
            study.record(5183, "redraw")
        with self.assertRaises(ValueError):
            study.record(5184, "unknown")


class LossTests(unittest.TestCase):
    def test_output_with_one_row_per_record_and_repeat(self):
        from contextlib import redirect_stdout
        from io import StringIO

        row = (np.array([1, 1, 0]), np.array([[0, 1]]), np.array([0]),
               np.ones((4, 2, 2, 1, 9)))
        out = StringIO()
        with patch.object(study, "SIZE", 3), patch.object(study, "REPEATS", 2):
            with redirect_stdout(out), patch.object(study, "BOOTSTRAPS", 251):
                study.output([row]*3, [row]*3, np.ones((3, 12, 3)))
        lines = out.getvalue().splitlines()
        self.assertEqual([s.split()[0] for s in lines[1:4]], ["5184", "5185", "5186"])
        self.assertEqual([s.split()[0] for s in lines[5:7]], ["1", "2"])
        self.assertIn("Records repeats paired draws 3 2 6", lines)
        self.assertIn("U4_3 over U10_3 unstable denominator 95% descriptive unstable denominator", lines)

    def test_same_primary_estimates_at_both_changes_with_own_matched_controls(self):
        lock = np.broadcast_to(np.arange(1., 13.)[:, None], (1, 12, 3))
        y = np.broadcast_to(np.array([1., -1.])[None, None, :, None], (1, 4, 2, 3))
        with patch.object(study, "SIZE", 1), patch.object(study, "REPEATS", 2):
            losses, predicted = study.metrics(lock, y)
        values = np.array([[4, 1, 6, 10, 5, 9], [4, 2, 6, 10, 6, 10],
                           [4, 3, 6, 10, 7, 11], [4, 4, 8, 12, 8, 12]])
        study.close(losses.mean(axis=2)[0, :, :, 2], 1+values**2)
        study.close(predicted[0, :, :, 2], (values[:, 2:4]-values[:, 1:2])**2)

    def test_matched_calibration_is_not_available_to_the_primary_forecasts(self):
        lock = np.ones((1, 12, 3))
        y = np.zeros((1, 4, 2, 3))
        with patch.object(study, "SIZE", 1), patch.object(study, "REPEATS", 2):
            base, _ = study.metrics(lock, y)
            lock[:, [4, 6, 8, 10]] = 2
            changed, _ = study.metrics(lock, y)
        np.testing.assert_array_equal(base[..., :4, :], changed[..., :4, :])
        self.assertTrue((changed[:, [0, 2], :, 4:] > base[:, [0, 2], :, 4:]).all())

    def test_incomplete_or_nonfinite_data(self):
        lock = np.zeros((1024, 12, 3))
        with self.assertRaises(ValueError):
            study.metrics(lock, np.zeros((1024, 4, 31, 3)))
        y = np.zeros((1024, 4, 32, 3))
        y[-1, -1, -1, -1] = np.nan
        with self.assertRaises(ValueError):
            study.metrics(lock, y)
        with self.assertRaises(ValueError):
            study.statistics(np.zeros((4, 6)))
        mse = np.ones((4, 6))
        mse[1, 4] = 2.
        with self.assertRaises(ValueError):
            study.statistics(mse)

    def test_directional_and_shared_limits(self):
        ci = np.tile([-.2, -.1], (18, 1))
        ci[:6] = [.01, .12]
        ci[6] = [-.003, .009]

        def verdicts():
            return [study.decision(ci, cols) for cols in study.TESTS.values()]

        self.assertEqual(verdicts(), ["supported"]*3)
        ci[0] = [-.1, 0.]
        self.assertEqual(verdicts(), ["unresolved", "supported", "unresolved"])
        ci[5] = [-.1, -.01]
        self.assertEqual(verdicts(), ["unresolved", "contradicted", "contradicted"])
        ci[:6] = [.01, .12]
        ci[6, 1] = .01
        self.assertEqual(verdicts(), ["unresolved"]*3)
        ci[6] = [.011, .013]
        self.assertEqual(verdicts(), ["contradicted"]*3)

    def test_influence_by_absolute_change_first_id_breaks_ties(self):
        point = np.ones(18)
        excluded = np.ones((4, 18))
        excluded[:, :3] = [[1, 2, 3], [2, -2, 1], [3, 0, -1], [1, 4, 2]]
        np.testing.assert_array_equal(study.influence(point, excluded), [2, 1, 0]+[0]*8)

    def test_direct_share_has_no_cap_or_discarded_replicates(self):
        point = np.full(18, .1)
        point[0] = .11
        ci = np.tile([.01, .2], (18, 1))
        draws = np.tile(point, (10, 1))
        value, bounds = study.retained(point, ci, draws, 0, 1)
        study.close(value, 1.1)
        study.close(bounds, [1.1, 1.1])
        draws[0, 1] = 0.
        self.assertIsNone(study.retained(point, ci, draws, 0, 1)[1])
        ci[1, 0] = 0.
        self.assertEqual(study.retained(point, ci, draws, 0, 1), (None, None))
        study.close(study.retained(point, ci, draws, 0, 11)[1], [1.1, 1.1])
        point[0] = -.02
        self.assertAlmostEqual(study.retained(point, ci, draws, 0, 11)[0], -.2)

    def test_bootstrap_resamples_records_and_recomputes_rmse(self):
        records = np.arange(1., 121.).reshape(5, 4, 6)
        records[:, [1, 3], 4:] = records[:, [1, 3], 2:4]
        with patch.object(study, "BOOTSTRAPS", 251):
            point, ci, draws, omitted = study.compare(records)
        ids = np.random.default_rng([5135, 5184, 90]).integers(0, 5, (251, 5), dtype=np.int64)

        def direct(data):
            b, a, four, ten, match4, match10 = np.sqrt(data.mean(axis=0)).T
            k, u, v = 1-a/b, 1-four/b, 1-ten/b
            e, f = (four-match4)/b, (ten-match10)/b
            return [u[0], v[0], u[0]-.9*v[0], u[2], v[2], u[2]-.9*v[2], -u[3],
                    e[0], f[0], e[2], f[2], *k[:3], u[1], v[1], u[1]-.9*v[1], -v[3]]

        study.close(point, direct(records))
        study.close(draws, [direct(records[i]) for i in ids])
        for i in range(18):
            p = .025/11 if i < 11 else .025
            study.close(ci[i], np.quantile(draws[:, i], [p, 1-p]))
        study.close(omitted, [direct(np.delete(records, i, axis=0)) for i in range(5)])


if __name__ == "__main__":
    unittest.main()
