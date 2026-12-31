"""Deterministic checks for local interventions, noise and paired inference."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import unittest

import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shift


class ShiftSides(unittest.TestCase):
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

        at = {key: x+12.5*dt for key, dt in shift.SHIFT.items()}
        parts = {key: shift.separate(plant(a), indices, np.floor(a[1:2]))
                 for key, a in at.items()}
        complete, isolated = shift.assemble(parts, shift.CELLS)
        for k, (i, j) in enumerate(shift.CELLS):
            mixed = np.array([at[i][0], x[1], at[j][2]])
            np.testing.assert_array_equal(complete[k], plant(mixed)[indices])
            np.testing.assert_array_equal(isolated[k], plant(x[1:2])[indices])

    def test_unrelated_pulse_outside_the_read_is_not_reassigned(self):
        signal = np.arange(40.)
        ix = np.arange(8, 16)[None, :]
        before, center, after = shift.separate(signal, ix, np.array([27]))
        np.testing.assert_array_equal(center+after, 0)
        np.testing.assert_array_equal(before, signal[ix])
        before, center, after = shift.separate(signal, ix, np.array([3]))
        np.testing.assert_array_equal(before+center, 0)
        np.testing.assert_array_equal(after, signal[ix])

    def test_mixed_contacts_include_block_edges(self):
        positions = {"0": np.array([[10.1, 13.9, 17.8]])}
        positions.update(E=positions["0"]-.5, L=positions["0"]+.5)
        counts = shift.geometry(positions, np.array([0, 2]), shift.CELLS)
        np.testing.assert_array_equal(counts[0], [1, 0])
        # Only moving the middle pulse later changes either edge contact.
        np.testing.assert_array_equal(counts[:4], [[1, 0]]*4)
        np.testing.assert_array_equal(counts[4:], [[1, 1], [0, 0], [0, 1]])
        with self.assertRaises(ValueError):
            shift.geometry({"0": np.array([[10., 12.]])}, np.array([0, 1]), ("00",))

    def test_noise_and_isolated_pulses_have_no_neighbor_contribution(self):
        raw = np.random.default_rng(19).normal(size=(2, 8, 3))
        frac = np.array([.1, .5])
        lengths = shift.rates.noise_norm(raw, frac)
        clean = np.zeros((2, 7, 2, 8))
        for amplitude in (0., .5):
            clean[..., 3] = amplitude
            z = shift.neighbor_terms(raw, clean, frac, lengths)
            np.testing.assert_array_equal(z, 0)

    def test_interaction_requires_both_sides_in_the_read(self):
        raw = np.random.default_rng(19).normal(size=(1, 8, 3))
        frac = np.array([.5])
        clean = np.zeros((2, 7, 1, 8))
        clean[0, [1, 3], 0, 0] = .4
        clean[0, [2, 3], 0, 7] = .3
        z = shift.neighbor_terms(raw, clean, frac, shift.rates.noise_norm(raw, frac))
        interaction = z[:, :, 0]+z[:, :, 3]-z[:, :, 1]-z[:, :, 2]
        np.testing.assert_array_equal(interaction[1], 0)
        self.assertGreater(np.linalg.norm(interaction[0, 0]), 0)

    def test_both_orders_and_signed_interaction(self):
        cells = np.array([[10., 7., 9., 4., 8., 5., 6.]])
        early, late, mean = shift.contrasts(cells)
        self.assertEqual((early["P"][0], early["F"][0], early["K"][0]), (3, 1, 2))
        self.assertEqual((early["preceding"][0], early["following"][0]), (4, 2))
        self.assertEqual((early["D"][0], late["D"][0], mean["D"][0]), (2, -3, -.5))
        self.assertEqual(mean["C"][0], 5)

    def test_two_stream_criterion_and_omission_degrees_of_freedom(self):
        values = np.arange(127.)[:, None]+np.array([-150, 100, -250])
        bounds = shift.bounds(values, .975)
        lo, hi = t.interval(.975, 126, loc=values.mean(axis=0),
                            scale=values.std(axis=0, ddof=1)/np.sqrt(127))
        np.testing.assert_allclose(bounds[:, 1:], np.column_stack([lo, hi]))
        self.assertEqual(shift.decision("C", bounds), "supported")
        self.assertEqual(shift.decision("D", bounds, False), "descriptive only")
        self.assertEqual(shift.decision("D", -bounds[:, [0, 2, 1]]), "following")
        self.assertEqual(shift.decision("D", bounds), "preceding")
        bounds[2, 2] = 0
        self.assertEqual(shift.decision("C", bounds), "unresolved")

    def test_omitted_gate_is_applied_to_the_same_record(self):
        out = StringIO()
        with redirect_stdout(out):
            shift.decide("D", np.tile([1., 0.], (128, 1)), .95,
                         [True]*128+[False])
        self.assertIn("omissions following 127 of 128", out.getvalue())
        self.assertIn("omissions descriptive only 1 of 128", out.getvalue())
        self.assertIn("stable to single omissions False", out.getvalue())

    def test_missing_pairs_and_incomplete_batches(self):
        rows = [([0, 0, 0], None)]*128
        with self.assertRaises(ValueError):
            shift.output(rows[:-1])
        out = StringIO()
        with redirect_stdout(out):
            shift.output(rows)
        self.assertIn("Inconclusive", out.getvalue())


if __name__ == "__main__":
    unittest.main()
