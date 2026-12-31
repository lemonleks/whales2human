"""Regression checks for independent pulse and read offsets."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import offsets as study


class OffsetTests(unittest.TestCase):
    def test_pulse_is_first_digit(self):
        self.assertEqual(study.CROSS, ((0, 0), (0, 1), (1, 0), (1, 1)))
        scores = np.array([[[9., 0.], [7., 2.], [2., 1.], [3., 4.]]])
        d = study.contrasts(scores)
        for key, val in (("P0", 7), ("P1", 4), ("Q0", 2), ("Q1", -1),
                         ("P", 5.5), ("Q", .5), ("D", 5), ("J", 6), ("I", 3)):
            self.assertEqual(d[key][0, 0], val)
        self.assertEqual(d["D"][0, 1], 1.)

    def test_joint_drop_does_not_decide_the_order(self):
        scores = np.tile([[8., 0.], [5., 0.], [5., 0.], [0., 0.]], (study.N, 1, 1))
        d = study.contrasts(scores)
        self.assertEqual(study.matched.verdict(d["J"], True), "supported")
        self.assertEqual(study.matched.verdict(d["D"], True), "unresolved")
        scores[0] = study.matched.paired(None, [])
        self.assertEqual(study.matched.verdict(study.contrasts(scores)["D"], True),
                         "inconclusive")

    def test_focal_pulse_uses_planted_indices(self):
        noise = np.zeros((24, 3))
        signal = np.zeros(24)
        signal[[8, 9, 11, 12]] = [.2, .3, .1, .4]
        ix, u = study.rates.spans(np.array([[10.2]]), len(noise))
        for start, expected in ((8, [.2, .3]), (11, [.1, .4]), (18, [0., 0.])):
            _, clean = study.local_reads(noise, signal, np.array([[start]]), ix, u)
            np.testing.assert_array_equal(clean[0], signal[ix])
            self.assertAlmostEqual(clean[1].sum(), sum(expected))
            if start != 18:
                np.testing.assert_array_equal(clean[1][ix >= start][:2], expected)

    def test_batched_windows_match_reference_and_share_weights(self):
        rate = study.RATES[1]
        rep = 0
        times = [study.base.schedule(rep, c) for c in (0, 1)]
        arms = [study.rates.masks(t, 10, rep, c)[:1] for c, t in enumerate(times)]
        noise = next(study.rates.readout.records(rep, rate))
        stream = study.render(noise, rate, times, arms, study.CROSS)
        next(stream)
        free = next(stream)
        early, late = times[0]
        for c, stream_data in enumerate(free):
            for (p, q), (parts, _) in stream_data.items():
                source = times[c][0], times[c][1]-p*.040
                raw = noise.copy()
                raw[:, 0] += study.rates.plant(source, rate, arms[c][0], len(noise))
                listed = late-q*.040
                train, test, _ = study.rates.readout.indices(early, listed, rate)
                for i, op in enumerate(study.rates.readout.operators(raw)):
                    weights, windows = study.rates.parent.parts(op, rate, early, listed,
                                                                train[0], test[:, :, :2])
                    self.assertIs(parts[i][0], stream_data[0, 0][0][i][0])
                    np.testing.assert_allclose(parts[i][0], weights, rtol=1e-12, atol=1e-12)
                    np.testing.assert_allclose(parts[i][1], windows, rtol=1e-12, atol=1e-12)

    def test_control_uses_unrelated_draws_and_all_steps(self):
        votes = np.full((2, 5, 99, 2, 4, 3, 3), 48.)
        ties = np.zeros_like(votes)
        with redirect_stdout(StringIO()):
            votes[:, :, 1::2] = 96  # Listed arms are allowed to differ from chance.
            self.assertTrue(study.controls(votes, ties))
            votes[:, 2, 8::6, 1, 3, 2, 1] = 54
            self.assertFalse(study.controls(votes, ties))
            votes[:, 2, 8::6, 1, 3, 2, 1] = 48
            votes[:, 3, 0, 0, 2, :, 0] = [52, 44, 44]
            self.assertFalse(study.controls(votes, ties))

    def test_first_replay_record(self):
        scores, counts, _, _, ties, _ = study.record(study.REPLAY)
        np.testing.assert_array_equal(counts, [22, 154, 20])
        np.testing.assert_allclose(scores[0]-scores[1], [.0270901, .0305405],
                                   rtol=0, atol=1e-7)
        self.assertEqual(ties.sum(), 0)


if __name__ == "__main__":
    unittest.main()
