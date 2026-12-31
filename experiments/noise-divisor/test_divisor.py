"""Crossed noise sources, fixed numerators and record-level inference."""

from contextlib import redirect_stdout
from io import StringIO
from itertools import permutations
from pathlib import Path
import sys
import unittest

import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parent))
import divisor as study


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

    def test_vector_axis_and_partner_exclusion(self):
        reads = np.arange(2*2*4*15*15).reshape(2, 2, 4, 15, 15)
        split = study.linear_vectors(reads, 3)
        self.assertEqual(split.shape, (2, 2, 4, 2, 3, 15))
        for phase, render in np.ndindex(2, 2):
            start = 3*(2*render+phase)
            np.testing.assert_array_equal(split[phase, :, :, render],
                                          reads[:, 0, :, start:start+3])

    def test_signed_energy_increments(self):
        pulse = np.array([[1., 2.], [3., 1.]])
        noise = np.array([[3., 4.], [1., -1.]])
        study.close(study.increments(pulse, noise), [5., -23., -18.])
        study.close(study.increments(pulse, -noise), [5., -23., 18.])
        x = pulse+noise
        inv = study.inverse_length(x)
        factors = study.split(x, noise, inv)
        k = np.sqrt(52)*4*(np.sqrt(52)+4)
        study.close(factors*k, [5., -23., -18.])
        study.close(factors.sum(), 1/np.sqrt(52)-.25)

    def test_pure_interaction_at_constant_input_energies(self):
        pulse = np.array([[1., 0.], [1., 0.]])
        z = np.array([[0., 2.], [2., 0.]])
        x = pulse+z
        study.close(study.increments(pulse, z), [0, 0, 4])
        study.close(study.split(x, z, study.inverse_length(x)),
                    [0, 0, 1/np.sqrt(5)-1/3])

    def test_unchanged_length_with_nonzero_opposing_terms(self):
        x = np.array([[3., 4.], [4., 3.]])
        z = np.array([[0., 4.], [0., 3.]])
        study.close(study.split(x, z, study.inverse_length(x)), [7/250, -7/250, 0])

    def test_noise_only_offsets_the_other_divisor(self):
        z = np.array([[3., 4.], [3., 0.]])
        b = study.inverse_length(z)
        study.noise_check(z, b)
        study.close(study.split(z, z, b), [0, .2-1/3, 0])

    def test_common_noise_broadcast_separate_probe_weights(self):
        z = np.array([[[1., 2.]], [[2., 3.]]])
        pulse = np.array([[[0., 0.], [1., 0.]], [[0., 0.], [1., 0.]]])
        x = z+pulse
        factors = study.split(x, z, study.inverse_length(x))
        self.assertNotEqual(factors[1, 0], factors[1, 1])
        for j in range(2):
            study.close(factors[:, j], study.split(x[:, j], z[:, 0],
                                                  study.inverse_length(x[:, j])))

    def test_reject_spurious_length_interaction(self):
        x = np.zeros(8)
        x[3] = 1
        with self.assertRaises(AssertionError):
            study.allocate(x)

    def test_all_eight_controls_count(self):
        study.close(study.streams(np.arange(9.)), [0, 4.5, -4.5])


class NoiseTests(unittest.TestCase):
    def test_same_raw_record_for_both_phases_and_renderings(self):
        coords = np.array([18.95, 19.05, 18.95, 19.05, 22.1])
        ix, u = study.rates.spans(coords, 64)
        got = study.auxiliary(5109, 13, (64, 3), ix, u, 1).mean(axis=0)
        raw = np.random.default_rng([5109, 13, 25]).standard_normal((64, 3))
        expected = []
        for data in (np.diff(raw, n=2, axis=0), raw[1:-1]):
            reads = []
            for at in coords[:2]:
                k = int(at)
                a = at-k
                reads.append(((1-a)*data[k-3:k+2]+a*data[k-2:k+3]).ravel())
            expected.append(np.mean(reads, axis=0))
        self.assertEqual(got.shape, (2, 1, 2, 1, 15))
        for render in range(2):
            study.close(got[:, 0, render, 0], expected)
        for seed, rep in ((5109, 14), (5111, 13)):
            other = study.auxiliary(seed, rep, (64, 3), ix, u, 1).mean(axis=0)
            self.assertFalse(np.array_equal(got, other))

    def test_fixed_factor_and_no_renormalization(self):
        pulse = np.array([[[1., 2.], [2., 1.]]])
        source = np.array([[[3., -1.]]])
        fresh = np.array([[[-2., 4.]]])
        weights = np.array([[2., 1.]])
        factor = np.array([[.5, -2.]])
        projected = study.project_noise(factor, pulse, source, fresh, weights)
        actual = study.comparison(np.array([[4.5, -20.]]), projected)
        study.close(actual[:, 0], [[2., -10.], [2.5, -10.], [0., 0.],
                                   [2., -10.], [4.5, -20.], [2.5, -10.]])

    def test_restoration_and_noise_sign_flip(self):
        rng = np.random.default_rng(31)
        pulse, z, j = rng.normal(size=(3, 2, 4, 15))
        weights = rng.normal(size=(2, 15))
        factor = rng.normal(size=(2, 4))
        c = np.einsum("opk,ok->op", pulse+z, weights)*factor

        def run(other):
            values = study.project_noise(factor, pulse, z, other, weights)
            return study.comparison(c, values)

        study.close(run(z)[5], 0.)
        plus, minus = run(j), run(-j)
        study.close(plus[:2], minus[:2])
        study.close(plus[2], -minus[2])
        study.close((plus[3]+minus[3])/2, plus[0])
        study.close((plus[5]+minus[5])/2, plus[1])

    def test_reject_contamination_of_original(self):
        with self.assertRaises(AssertionError):
            study.comparison(1., np.zeros(6))


class DivisorTests(unittest.TestCase):
    def setUp(self):
        self.p = np.array([[[1., 0.]], [[2., 0.]]])
        self.z = np.array([[[0., 1.]], [[1., 0.]]])
        self.j = np.array([[0., -2.]])
        self.w = np.array([[1., 2.]])
        # M = 4. Original lengths sqrt(2), 3. Projected midpoints 3 and -2.5.
        self.kz = np.sqrt(2)*3*(np.sqrt(2)+3)
        self.base = study.project_noise(4/self.kz, self.p.mean(axis=0),
                                        self.z.mean(axis=0), self.j, self.w)

    def run_swap(self, y):
        values = study.change_divisor(self.p, self.z, self.j, y, self.w, self.base)
        study.close((values[1]+values[4])/2, values[3])
        return values[:3]

    def test_y_changes_both_lengths_only(self):
        y = np.array([[[2., 0.]], [[2., 0.]]])
        ky = 3*4*7
        zy, jy, direct = self.run_swap(y)
        study.close(zy, 12/ky)
        study.close(jy, -10/ky)
        study.close(direct, 22*(1/self.kz-1/ky))
        # Reverse both noisy vectors without changing their lengths.
        study.close(self.run_swap(-2*self.p-y), self.run_swap(y))

    def test_restore_original_divisor(self):
        zy, jy, direct = self.run_swap(self.z)
        study.close(zy, self.base[5])
        study.close(jy, self.base[3])
        study.close(direct, 0.)

    def test_no_change_in_noise_projection(self):
        j = self.z.mean(axis=0)
        old = study.project_noise(4/self.kz, self.p.mean(axis=0), j, j, self.w)
        zy, jy, direct = study.change_divisor(self.p, self.z, j, -self.z, self.w, old)[:3]
        study.close(zy, jy)
        study.close(direct, 0.)

    def test_zero_length_in_third_track_stops(self):
        with self.assertRaises(ValueError):
            self.run_swap(-self.p)

    def test_interaction_sign_and_cell_order(self):
        got = study.contrasts(6., 2., 4., 3., 3.)
        study.close(got, [6., 2., 4., 3., 4., 1., 2., -1., 3.])
        with self.assertRaises(AssertionError):
            study.contrasts(6., 2., 4., 3., -3.)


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
        x = np.zeros((9, 2, 1, 9))
        x[[0, 2, 4, 5], :, :, 0] = 1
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
