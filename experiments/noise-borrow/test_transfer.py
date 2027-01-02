"""Check transfer on old fixtures only."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import choice
from near import check
import transfer as r
import upper


class TransferTests(unittest.TestCase):
    def test_original_shift_replays_upper(self):
        expected, old = upper.block(7, 8192)
        count, rows = r.block(7, 8192, shift=choice.SHIFT)
        self.assertEqual(count, expected)
        check(rows, old)
        check(choice.SHIFT, [np.sqrt(3)*.50, 0., 0.])
        check(r.SHIFT, [np.sqrt(3)*.45, 0., 0.])

    def test_shift_in_both_stages(self):
        rng = np.random.default_rng(7)
        d = rng.standard_normal((14, 2, 3))
        u = rng.standard_normal((14, 500, 3))
        shifted = d + [np.sqrt(3)*.45, 0., 0.]
        v = shifted/np.linalg.norm(shifted, axis=2, keepdims=True)
        check(r.cosine(d, r.SHIFT), (v[:, 0]*v[:, 1]).sum(1))
        x = r.restore(d, u, r.SHIFT)-r.restore(d, u, np.zeros(3))
        check(x[:, :375], np.broadcast_to(r.SHIFT, x[:, :375].shape))
        check(x[:, 375:], np.zeros_like(x[:, 375:]))
        for bad in (np.zeros(1), np.full(3, np.nan)):
            with self.assertRaises(ValueError):
                r.cosine(d, bad)
            with self.assertRaises(ValueError):
                r.restore(d, u, bad)

    def test_streams_and_direct_references(self):
        n = 8192
        count, rows = r.block(7, n, n)
        other, small = r.block(7, n, 401)
        self.assertEqual(count, other)
        check(rows, small)
        chol = r.projection()[2]
        d = chol @ np.random.default_rng([5135, 7, 25]).standard_normal((n, 2, 3))
        idx = np.flatnonzero(r.cosine(d, r.SHIFT) < .5)
        u = np.random.default_rng([5290, 7, 25]).standard_normal((len(idx), 500, 3))
        x = r.restore(d[idx], u, r.SHIFT)
        a, b = x[:, :375].mean(1), x[:, 375:].mean(1)
        scale = np.sqrt((.75*x[:, :375].var(1)+.25*x[:, 375:].var(1)).mean(1))
        gap = np.linalg.norm(a-b, axis=1)/np.sqrt(3)/scale
        keep = gap >= .475
        check(rows[:, 0], 7+idx[keep])
        check(rows[:, 1], gap[keep])
        check(rows[:, 2], r.cosine(d, r.SHIFT)[idx[keep]])
        noise = np.random.default_rng([5143, 7, 25]).standard_normal((len(rows), 64, 50, 3))
        high = gap[keep] >= .580
        self.assertEqual(set(high), {False, True})
        y = np.empty_like(noise)
        prev = x[keep, None, -1]
        for t in range(50):
            y[:, :, t] = prev = .5*prev + np.sqrt(.75)*noise[:, :, t]
        for j, low, upper_weight in [(3, .07806, .07806), (4, .06191, .21013),
                                     (5, .07806, .21013)]:
            weight = np.where(high, upper_weight, low)[:, None]
            ref = weight*a[keep]+(1-weight)*b[keep]
            z = y-ref[:, None, None]
            energy = (z[:, :, :-1]**2+z[:, :, 1:]**2).sum(axis=(2, 3))
            err = .5-(np.diff(z, axis=2)**2).sum(axis=(2, 3))/energy
            check(rows[:, j], (err**2).mean(axis=1))

    def test_no_retention_claim_when_full_loses(self):
        bounds = np.array([[-3., 1., 2.], [-1., 2., 4.]])
        high = np.array([False, True])
        self.assertEqual(upper.verdict(bounds, np.ones(3), high), "unresolved")
        bounds[:, 0] = [1., 2.]
        self.assertEqual(upper.verdict(bounds, np.ones(3), high), "retained")


if __name__ == "__main__":
    unittest.main()
