"""Check the reversal, score signs, paired interaction and decision gates."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import direction as study


class DirectionTests(unittest.TestCase):
    def test_later_means_subtracting_a_negative_offset(self):
        self.assertEqual(tuple(study.CELLS[i] for i in study.LATER),
                         ((0, 0), (0, -1), (-1, 0), (-1, -1)))
        t = np.array([[30.012, 30.32, 30.75, 31.06]])
        self.assertLess(study.check_grid(t), 1e-10)
        self.assertLess(study.check_grid(t, reverse=True), 2e-10)
        rate = study.RATES[1]
        noise = np.arange(1500.).reshape(500, 3)**2
        _, a, u, _ = study.parent.read_grid(noise, t-study.SHIFT, rate)
        _, b, v, _ = study.parent.read_grid(noise, t+study.SHIFT, rate)
        np.testing.assert_array_equal(b, a+1)
        np.testing.assert_allclose(u, v, rtol=0, atol=1e-10)

    def test_fractional_error_cannot_hide_a_rounding_change(self):
        # In binary64 these two positions are 99.5 and 100.49999999999999.
        # Both round to 100. A tolerance on fractions alone would miss this.
        with self.assertRaises(AssertionError):
            study.check_grid(np.array([[8.]]))

    def test_both_directions_preserve_the_same_shifted_contacts(self):
        late = np.array([[0., .31, 1., 1.31]])
        pairs = np.array([[1, 3], [0, 2]])
        np.testing.assert_array_equal(study.contacts(late, pairs), [[2, 0], [0, 2], [0, 2]])

    def test_pair_before_subtracting_directions(self):
        # 00, 0E, E0, EE, 0L, L0, LL. Keep streams separate.
        data = np.array([[[10., 3.], [1., 0.], [5., 2.], [3., 2.],
                          [6., 2.], [4., 1.], [2., 0.]]])
        e, l, change = study.compare(data)
        np.testing.assert_array_equal(e["D"], [[-4., -2.]])
        np.testing.assert_array_equal(l["D"], [[2., 1.]])
        np.testing.assert_array_equal(change["K"], [[6., 3.]])
        np.testing.assert_array_equal(change["M"], [[-1., -.5]])
        np.testing.assert_array_equal(change["change J"], [[1., 2.]])

    def test_controls_and_both_streams_are_required(self):
        x = np.tile([-1., 0.], (study.N, 1))
        self.assertEqual(study.decision(x, x, True),
                         ("supported", "Q > P in both directions"))
        self.assertEqual(study.decision(x, -x, True), ("contradicted", "reversed"))
        self.assertEqual(study.decision(x, x, False)[0], "inconclusive")
        mixed = np.tile([-1., -2.], (study.N, 1))
        self.assertEqual(study.decision(x, mixed, True)[0], "unresolved")
        self.assertEqual(study.decision(mixed, x, True)[1], "persistence not established")
        x[0] = np.nan
        self.assertEqual(study.decision(x, x, True)[0], "inconclusive")


if __name__ == "__main__":
    unittest.main()
