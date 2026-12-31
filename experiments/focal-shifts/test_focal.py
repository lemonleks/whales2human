"""Deterministic checks for local interventions, noise and paired inference."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import unittest

import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parent))
import focal


class FocalShifts(unittest.TestCase):
    def test_local_recombination_matches_planting_by_ordinal(self):
        # The two neighbors can enter and leave opposite ends of the read.
        x = np.array([16.6, 20.3, 24.1])
        indices = np.arange(17, 25)[None, :]

        def plant(at):
            signal = np.zeros(30)
            i = np.floor(at).astype(int)
            u = at-i
            signal[i], signal[i+1] = .5*(1-u), .5*u
            return signal

        at = {key: x+12.5*dt for key, dt in focal.SHIFT.items()}
        parts = {key: focal.separate(plant(a), indices, np.floor(a[1:2]))
                 for key, a in at.items()}
        complete, isolated = focal.assemble(parts, focal.CELLS)
        for k, (i, j) in enumerate(focal.CELLS):
            mixed = at[j].copy()
            mixed[1] = at[i][1]
            np.testing.assert_array_equal(complete[k], plant(mixed)[indices])
            np.testing.assert_array_equal(isolated[k], plant(at[i][1:2])[indices])

    def test_unrelated_pulse_outside_the_read_is_not_reassigned(self):
        signal = np.arange(40.)
        ix = np.arange(8, 16)[None, :]
        center, rest = focal.separate(signal, ix, np.array([27]))
        np.testing.assert_array_equal(center, 0)
        np.testing.assert_array_equal(rest, signal[ix])

    def test_mixed_contacts_include_block_edges(self):
        positions = {"0": np.array([[10.1, 13.9, 17.8]])}
        positions.update(E=positions["0"]-.5, L=positions["0"]+.5)
        counts = focal.geometry(positions, np.array([0, 2]), focal.CELLS)
        np.testing.assert_array_equal(counts[0], [1, 0])
        # 17.8 moves to 17.3 with the same floor. Moving its neighbor
        # from 13.9 to 14.4 instead creates the three-sample gap.
        np.testing.assert_array_equal(counts[1], [0, 0])
        np.testing.assert_array_equal(counts[2], [1, 0])
        np.testing.assert_array_equal(counts[5], [0, 1])
        with self.assertRaises(ValueError):
            focal.geometry({"0": np.array([[10., 12.]])}, np.array([0, 1]), ("00",))

    def test_noise_and_isolated_pulses_have_no_neighbor_contribution(self):
        raw = np.random.default_rng(19).normal(size=(2, 8, 3))
        frac = np.array([.1, .5])
        lengths = focal.rates.noise_norm(raw, frac)
        clean = np.zeros((2, 7, 2, 8))
        for amplitude in (0., .5):
            clean[..., 3] = amplitude
            z = focal.neighbor_terms(raw, clean, frac, lengths, focal.CELLS)
            np.testing.assert_array_equal(z, 0)

    def test_both_orders_and_signed_interaction(self):
        cells = np.array([[10., 7., 9., 4., 8., 5., 6.]])
        early, late, mean = focal.contrasts(cells)
        self.assertEqual((early["U"][0], early["V"][0], early["K"][0]), (3, 1, 2))
        self.assertEqual((early["focal"][0], early["neighbors"][0]), (4, 2))
        self.assertEqual((early["D"][0], late["D"][0], mean["D"][0]), (-2, 3, .5))
        self.assertEqual(mean["C"][0], 5)

    def test_two_stream_criterion_and_omission_degrees_of_freedom(self):
        values = np.arange(127.)[:, None]+np.array([-150, 100, -250])
        bounds = focal.bounds(values, .975)
        lo, hi = t.interval(.975, 126, loc=values.mean(axis=0),
                            scale=values.std(axis=0, ddof=1)/np.sqrt(127))
        np.testing.assert_allclose(bounds[:, 1:], np.column_stack([lo, hi]))
        self.assertEqual(focal.decision(bounds, True), "supported")
        self.assertEqual(focal.decision(bounds, False), "descriptive only")
        self.assertEqual(focal.decision(-bounds[:, [0, 2, 1]], True), "contradicted")
        bounds[2, 2] = 0
        self.assertEqual(focal.decision(bounds, True), "unresolved")

    def test_missing_pairs_and_incomplete_batches(self):
        rows = [([0, 0, 0], None)]*128
        with self.assertRaises(ValueError):
            focal.output(rows[:-1])
        out = StringIO()
        with redirect_stdout(out):
            focal.output(rows)
        self.assertIn("Inconclusive", out.getvalue())


if __name__ == "__main__":
    unittest.main()
