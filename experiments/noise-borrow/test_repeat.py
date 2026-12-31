"""Check the repeat settings with fixtures only."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import repeat


class TestRepeat(unittest.TestCase):
    def test_range_and_paired_draws(self):
        b = repeat.borrow
        rows = np.arange(140., dtype=float).reshape(7, 4, 5)
        rng = np.random.default_rng([5135, 10304, 90])
        ids = rng.integers(0, 7, (251, 7), dtype=np.int64)
        expected = b.contrasts(rows[ids].mean(axis=1))

        def check(mode):
            self.assertEqual((b.FIRST, b.SIZE, b.DRAWS), (10304, 4096, 100000))
            if mode is None:
                np.testing.assert_allclose(b.resample(rows, draws=251), expected,
                                           rtol=0, atol=1e-12)

        self.assertEqual(b.FIRST + b.SIZE, repeat.FIRST)
        with patch.object(b, "main", side_effect=check) as run:
            for mode in (None, "continuous", "restart"):
                repeat.main(mode)
                run.assert_called_once_with(mode)
                run.reset_mock()
                self.assertEqual((b.FIRST, b.SIZE), (9280, 1024))


if __name__ == "__main__":
    unittest.main()
