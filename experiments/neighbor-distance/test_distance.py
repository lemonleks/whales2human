"""Deterministic checks for local interventions, noise and paired inference."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import unittest

import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parent))
import distance as d


class TestDistance(unittest.TestCase):
    def test_filter_drops_whole_pairs_and_freezes_side(self):
        times = np.array([[0., .31, .68, 1.2], [0., .317, .638, 1.2],
                          [0., .5, 1., 1.5], [0., .5, .81, 1.25],
                          [0., .49, .8, 1.23]])
        pairs = np.array([[0, 5], [1, 9], [1, 5], [13, 17], [2, 7]])
        kept, near, stable, edges, ties = d.select(times, pairs)
        np.testing.assert_array_equal(kept, pairs[2:4])
        np.testing.assert_array_equal(near, [-1, -1, 1, 1])
        np.testing.assert_array_equal(stable, [False, True])
        self.assertEqual((edges, ties), (2, 1))
        with self.assertRaises(AssertionError):
            d.select(times, np.array([[1, 13]]))

    def test_reach_uses_both_taps_at_all_three_positions(self):
        # Left tap at i-4 just reaches i-3. Only one right pulse can shift in.
        times = np.array([[16.25, 20.25, 25.125], [16.25, 20.25, 25.75]])/12.5
        possible, groups, counts = d.coverage(
            times, np.array([1, 4]), np.array([-1, -1]), np.array([True]))
        np.testing.assert_array_equal(possible, [[True, True], [True, False]])
        np.testing.assert_array_equal(counts, [[2, 1], [2, 0]])
        np.testing.assert_array_equal(groups[:, 0], [False, True, False, True, False, True])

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

    def test_replay_moves_the_whole_side_and_keeps_empty_edges(self):
        x = np.array([[10.1, 13.9, 17.8]])
        at = {k: x+12.5*dt for k, dt in d.SHIFT.items()}
        ix = np.tile(np.arange(10, 18), (2, 1))
        _, moves, hits = d.geometry(at, np.array([0, 2]), ix, None)
        np.testing.assert_array_equal(hits, [[1, 0], [1, 0], [1, 0], [1, 1], [0, 0]])
        self.assertFalse(moves[0][1][0][0].any())
        self.assertFalse(moves[1][1][0][1].any())
        with self.assertRaises(ValueError):
            d.geometry({"0": np.array([[10., 12.]])}, np.array([0, 1]), ix, None)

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
