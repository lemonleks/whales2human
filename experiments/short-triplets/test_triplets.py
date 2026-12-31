"""Deterministic checks for local interventions, noise and paired inference."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import unittest

import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parent))
import triplets as d


class TestTriplets(unittest.TestCase):
    def test_only_eight_late_gaps_change_per_block(self):
        for c in (0, 1):
            early, late = d.schedule(d.FIRST, c)
            original, broad = d.base.schedule(d.FIRST, c)
            np.testing.assert_array_equal(early, original)
            np.testing.assert_array_equal(late[:, 0], broad[:, 0])
            selected = np.zeros(48, dtype=bool)
            selected[[5, 6, 17, 18, 29, 30, 41, 42]] = True
            gaps = np.diff(late)
            self.assertTrue(((.300 <= gaps[:, selected]) & (gaps[:, selected] < .320)).all())
            np.testing.assert_allclose(gaps[:, ~selected], np.diff(broad)[:, ~selected],
                                       rtol=0, atol=4e-12)

    def test_centers_only_with_matching_sides_and_durations(self):
        _, times = d.schedule(d.FIRST, 0)
        pairs, counts, gaps = d.triplets(times)
        self.assertEqual(counts[0]+counts[1]+counts[4], 192)
        self.assertGreater(len(pairs), 0)
        self.assertTrue(np.isin(pairs % 49, [6, 18, 30, 42]).all())
        t = times.ravel()
        side = t[pairs]-t[pairs-1] < t[pairs+1]-t[pairs]
        np.testing.assert_array_equal(side[:, 0], side[:, 1])
        self.assertLessEqual(abs(np.diff(gaps.ravel()[pairs])).max(), d.LIMIT)
        self.assertEqual(np.unique(pairs).size, pairs.size)

    def test_ties_excluded_and_broad_target_gap_fails(self):
        gaps = np.full(48, .5)
        gaps[[5, 6, 17, 18, 29, 30, 41, 42]] = .3125
        times = np.r_[0., gaps.cumsum()][None, :]
        pairs, counts, _ = d.triplets(times)
        self.assertEqual(len(pairs), 0)
        self.assertEqual(counts[4], 4)
        times[0, 7] += .1
        with self.assertRaises(ValueError):
            d.triplets(times)

    def test_eight_positions_and_nearest_seven(self):
        center = np.array([20.25, 20.5])[:, None]
        raw, seven = d.reach(center, np.array([15., 16., 24., 25.]))
        np.testing.assert_array_equal(raw, [[False, True, True, False]]*2)
        np.testing.assert_array_equal(seven, [[False, True, False, False],
                                              [False, False, True, False]])

    def test_farther_contact_and_nearer_visible_are_distinct(self):
        # On R the first tap of the farther neighbor is three indices away.
        grid = np.array([[17.01, 20.8, 24.56], [16.7, 20.6, 24.36]])
        ids = np.array([1, 4])
        bits = np.zeros((2, 3), dtype=bool)
        moved = bits.copy()
        moved[1, 2] = True
        groups, taps, changed = d.geometry_counts(
            grid/12.5, ids, np.array([1, 1]), [(None, bits), (None, moved)])
        np.testing.assert_array_equal(groups[:4, 0], [False, True, True, False])
        np.testing.assert_array_equal(taps[:2, 0], 1)
        np.testing.assert_array_equal(changed, [1, 0])

    def test_move_only_one_ordinal_in_either_stream(self):
        x = np.array([12.5, 16.5, 20.3, 24.1, 28.2])
        ids = np.array([2, 2])
        near = np.array([-1, 1])
        at = {k: (x+12.5*dt)[None, :] for k, dt in d.SHIFT.items()}

        def plant(pos):
            signal = np.zeros(40)
            i = np.floor(pos).astype(int)
            u = pos-i
            signal[i], signal[i+1] = .5*(1-u), .5*u
            return signal

        # In the second window a pulse beyond the adjacent one must stay put.
        for start in (17, 24):
            ix = np.tile(np.arange(start, start+8), (2, 1))
            windows = {k: plant(pos)[ix] for k, pos in at.items()}
            center, moves, _ = d.geometry(at, ids, ix, near)
            full, isolated = d.assemble(windows, center, moves, start == 17)
            for i, (which, when) in enumerate(d.CELLS):
                for row, side in enumerate(near):
                    pos = x.copy()
                    j = 2 + (side if which == "N" else -side)
                    pos[j] += 12.5*d.SHIFT[when]
                    np.testing.assert_array_equal(full[i, row], plant(pos)[ix[row]])
                    np.testing.assert_array_equal(isolated[i, row], plant(x[2:3])[ix[row]])

    def test_noise_and_isolated_pulses_cancel(self):
        raw = np.random.default_rng(19).normal(size=(2, 8, 3))
        frac = np.array([.1, .5])
        lengths = d.rates.noise_norm(raw, frac)
        clean = np.zeros((2, 5, 2, 8))
        for amplitude in (0., .5):
            clean[..., 3] = amplitude
            np.testing.assert_array_equal(d.neighbor_terms(raw, clean, frac, lengths), 0)

    def test_sign_and_direction_average(self):
        early, late, mean = d.contrasts(np.array([10., 7., 9., 8., 5.]))
        self.assertEqual((early["N"], early["F"], early["D"]), (3, 1, 2))
        self.assertEqual((late["D"], mean["D"]), (-3, -.5))

    def test_intervals_require_both_streams_and_exclude_zero(self):
        values = np.arange(127.)[:, None]+np.array([-150, 100, -250])
        bounds = d.bounds(values)
        lo, hi = t.interval(.95, 126, loc=values.mean(axis=0),
                            scale=values.std(axis=0, ddof=1)/np.sqrt(127))
        np.testing.assert_allclose(bounds[:, 1:], np.column_stack([lo, hi]))
        self.assertEqual(d.decision(bounds), "supported")
        self.assertEqual(d.decision(-bounds[:, [0, 2, 1]]), "contradicted")
        bounds[2, 2] = 0
        self.assertEqual(d.decision(bounds), "unresolved")

    def test_missing_pairs_and_incomplete_batches(self):
        rows = [([0]*6, None)]*128
        with self.assertRaises(ValueError):
            d.output(rows[:-1])
        out = StringIO()
        with redirect_stdout(out):
            d.output(rows)
        self.assertIn("Inconclusive", out.getvalue())


if __name__ == "__main__":
    unittest.main()
