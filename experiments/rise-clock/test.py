"""Small falsifiable checks. No archives needed."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clockdata import Tick, band, context, crossing, features, motion, reissue
from forecast import predict, weights


class Tests(unittest.TestCase):
    def test_windows(self):
        marks = [(v-1, v, k, 0) for k, v in enumerate([10, 250, 260, 310])]
        self.assertIsNone(context(marks[:1], 320))
        x, starts = context(marks, 320)
        self.assertEqual(x, (np.log1p(3), 0, False, False, True))
        self.assertFalse(starts)
        self.assertFalse(context(marks[:2], 320)[0][-1])
        self.assertEqual(context(marks+[(319, 320, 7, 0)], 320)[1], [319])
        self.assertEqual(context(marks+[(319, 320.001, 7, 0)], 320), (x, starts))

    def test_crossing(self):
        z = np.full(601, 10.)
        z[0] = 12
        self.assertIsNone(band(z, 300))
        z[301:310], z[-10:] = 8, 12
        self.assertEqual(crossing(z, 300), -1)
        z[310] = 8
        self.assertEqual(crossing(z, 300), 1)
        z[310:] = 10
        self.assertEqual(crossing(z, 300), 0)

    def test_lost_slot(self):
        z = np.full(2400, 15.)
        marks = [(v, v+1, i, 0) for i, v in enumerate([40, 70, 100])]
        rows = reissue('tag', marks, z, lambda a, b: (a, b) != (399, 699))
        self.assertEqual(list(rows), [('tag', 2, 0, 0)])

    def test_axes_and_cutoff(self):
        rng = np.random.default_rng(9)
        a = rng.normal(size=(3401, 3))
        z = rng.uniform(10, 12, size=3401)
        q, _ = np.linalg.qr(rng.normal(size=(3, 3)))
        np.testing.assert_allclose(motion(a[:100]), motion(a[:100] @ q * [-1, 1, 1]))
        self.assertEqual(features(z, a, 3100), features(z[:3101], a[:3101], 3100))

    def test_holdout(self):
        tags = ['Xa', 'Xb', 'Xb', 'Ya', 'Yb', 'Za', 'Zb']
        np.testing.assert_allclose(weights(tags), np.array([2, 1, 1, 2, 2, 2, 2])/12)
        rows = [Tick(tag, k, (float(k % 3),)*15+(0,), k % 2, False, False)
                for k, tag in enumerate(tags)]
        p = predict(rows)[1]
        rows[1] = Tick('Xb', 1, (100.,)*16, 0, True, False)
        # Alter another tag's outcome and predictors on the held date.
        np.testing.assert_allclose(p[0], predict(rows)[1][0], atol=1e-12)
        np.testing.assert_allclose(p[:, 3], p[:, 5], atol=1e-9)  # constant lag


if __name__ == '__main__':
    unittest.main()
