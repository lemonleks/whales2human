"""Fixtures only. No training or test histories."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import heading as r


class TestHeading(unittest.TestCase):
    def test_disjoint_halves(self):
        x = np.zeros((4, 500, 3))
        x[:, :187, 0] = 1.
        x[0, 188:375, 0] = 1.
        x[1, 438:, 0] = 1.
        x[2, 188:375, 1] = 1.
        x[:, [187, 437]] = 99.
        np.testing.assert_array_equal(r.cosine(x), [1., -1., 0., 0.])

    def test_observed_inputs(self):
        rng = np.random.default_rng(72)
        x = rng.normal(size=(2, 500, 3))
        y = rng.normal(size=(2, 50, 3))
        d = r.normalize(rng.normal(size=(2, 3)))
        before = x.copy(), y.copy()
        gap, angle, values = r.evaluate(x, y, d)
        np.testing.assert_array_equal(x, before[0])
        np.testing.assert_array_equal(y, before[1])
        j = r.STEPS.index(-.35)
        early = x[:, :375] - .35*np.sqrt(3)*d[:, None]
        a = early.mean(1, keepdims=True)
        b = x[:, 375:].mean(1, keepdims=True)
        np.testing.assert_allclose(values[:, j, 0], r.estimate(y-b))
        np.testing.assert_allclose(values[:, j, 1], r.estimate(y-(.24691*a+.75309*b)))
        changed = x.copy()
        changed[:, 187] += 100.
        g2, c2, v2 = r.evaluate(changed, -y, d)
        np.testing.assert_array_equal(angle, c2)
        self.assertFalse(np.array_equal(gap, g2))
        self.assertFalse(np.array_equal(values, v2))
        np.testing.assert_array_equal(gap, r.evaluate(x, -y, d)[0])

    def test_boundaries_and_orientation(self):
        g = np.array([.49, .5, .51])
        c = np.array([.5, np.nextafter(.5, 0.), .5])
        np.testing.assert_array_equal(r.keep(g, 100), [True, False, False])
        np.testing.assert_array_equal(r.keep(g, 252), [False, True, True])
        np.testing.assert_array_equal(r.choices(g, c, [0, 151, 303]),
                                      [[False, True], [False, False], [False, True]])

    def test_all_candidates(self):
        g = np.array([0., .01, .013, .375, .75, .91])
        losses = np.random.default_rng(3).random((len(g), 2))
        expected = []
        for reverse in [False, True]:
            for t in [k/200 for k in range(151)]+[np.inf]:
                use = g >= t if reverse else g < t
                expected.append(np.where(use, losses[:, 1], losses[:, 0]).sum())
        np.testing.assert_allclose(r.costs(g, losses), expected, atol=1e-14, rtol=0)

    def test_weights_empty_group_and_ties(self):
        g = np.full((1, 21), .1)
        c = np.ones_like(g)
        v = np.full((1, 21, 2), .5)
        np.testing.assert_array_equal(r.fit(g, c, v), [0, 0, 0])
        v[0, 0, 0] += .1
        v[0, 1, 1] += .12
        # The double weight on the first view reverses the unweighted choice.
        np.testing.assert_array_equal(r.fit(g, c, v), [21, 21, 21])
        c[0, 1] = -.5
        np.testing.assert_array_equal(r.fit(g, c, v), [21, 21, 0])
        loss = (v-.5)**2
        np.testing.assert_allclose(r.weighted(loss), [[.02/22, .0144/22]])

    def test_resampling(self):
        rows = np.random.default_rng(100).random((9, 2))
        ids = np.random.default_rng([5135, 428096, 90]).integers(9, size=(103, 9))
        roots = np.sqrt(rows[ids].mean(1))
        np.testing.assert_allclose(r.resample(rows, 103), roots[:, 0]-roots[:, 1],
                                   rtol=0, atol=1e-14)
        rows[:, 1] = rows[:, 0]
        np.testing.assert_array_equal(r.resample(rows, 3), 0.)


if __name__ == "__main__":
    unittest.main()
