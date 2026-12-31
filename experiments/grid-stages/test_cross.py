"""Check the origin order, paired contrasts, controls and the #5084 replay."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cross as study


class StageTests(unittest.TestCase):
    def test_early_first_and_interaction_sign(self):
        self.assertEqual(study.CROSS, ((0, 0), (0, 1), (1, 0), (1, 1)))
        # Each column is a stream. The late drop in the first shrinks from 6 to 2.
        x = np.array([[[8., 0.], [2., 2.], [5., 1.], [3., 5.]]])
        d = study.contrasts(x)
        for label, pair in (("L0", [6, -2]), ("L1", [2, -4]), ("T0", [3, -1]),
                            ("T1", [-1, -3]), ("J", [5, -5]), ("interaction", [4, 2])):
            np.testing.assert_array_equal(d[label][0], pair)

    def test_training_change_alone_cannot_pass(self):
        scores = np.tile([[3., 0.], [3., 0.], [0., 0.], [0., 0.]], (study.N, 1, 1))
        d = study.contrasts(scores)
        self.assertEqual(study.matched.verdict(d["J"], True), "supported")
        self.assertEqual(study.matched.verdict(d["L0"], True), "unresolved")

    def test_missing_pair_invalidates_primary(self):
        scores = np.zeros((study.N, 4, 2))
        scores[:, 0, 0] = 1.
        scores[0] = study.matched.paired(None, [])
        self.assertEqual(study.matched.verdict(study.contrasts(scores)["L0"], True),
                         "inconclusive")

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
        scores, counts, _, _, ties = study.record(study.REPLAY)
        np.testing.assert_array_equal(counts, [18, 134, 17])
        np.testing.assert_allclose(scores, [[.0842390, .0262919], [.0626491, .1089128]],
                                   rtol=0, atol=1e-7)
        self.assertEqual(ties.sum(), 0)


if __name__ == "__main__":
    unittest.main()
