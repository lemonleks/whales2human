"""Small constructed examples for the field reader, score and masks."""
from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import field
import gaps


def fake(flags):
    m = np.arange(len(flags))
    frame = pd.DataFrame(dict(time=m*60, depth_first=m*10, base=True, before=True, flag=flags))
    return field.Tag(frame, [0, 60, 120.001])


class TestField(unittest.TestCase):
    def test_independent_transcripts(self):
        def rows(filename):
            lines = Path(__file__).with_name(filename).read_text().splitlines()
            return [(v[:4], v[-4], tuple(map(float, v[-3:])))
                    for line in lines if line.startswith("sw") and len(v := line.split()) >= 8]
        first, second = rows("field.txt"), rows("field_check.txt")
        self.assertEqual(len(first), 14)
        self.assertEqual(first, second)

    def test_end_excluded_and_start_included(self):
        tag = fake([1, 1, 1])
        self.assertEqual(list(tag.buzz(np.array([1, 60000, 60001, 60002]))), [1, 1, 0, 1])
        self.assertEqual(list(tag.buzz(np.array([-60000, 120001]))), [0, 1])

    def test_no_interpolation_through_gap(self):
        tag = fake([1, 0, np.nan, 1])
        t = np.array([-1, 0, 1, 60000, 60001, 120000, 180000, 180001])
        ok, z = tag.at(t, "base")
        self.assertEqual(list(ok), [False, True, True, True, False, False, True, False])
        self.assertEqual(list(z[ok]), [0, 0, 10, 30])

    def test_baseline_requires_both_bins(self):
        tag = fake([0, 0])
        tag.base[1] = False
        t = np.array([0, 1])
        self.assertEqual(list(tag.at(t, "base")[0]), [True, False])
        self.assertTrue(tag.at(t, "finite")[0].all())

    def test_smoothing_and_fallback(self):
        rows = [(g, "pair", 0, x, x, 25.0) for g in (0, 1) for x in (0, 1) for _ in range(5)]
        d = pd.DataFrame(rows, columns=["group","pair","history","cue","target","dz"])
        s = field.score(d)
        self.assertAlmostEqual(s[7], 1/4-1/49)
        # One subgroup in block 0 drops below 5. All ten held rows in block 1 fall back.
        low = field.score(d.iloc[1:])
        self.assertEqual(low[3], 10)
        self.assertAlmostEqual(low[7], s[7]/2)

    def test_masks_and_last_target(self):
        r = np.random.default_rng(42).random((3, 2, 120))
        for mode in ["common","separate","scattered"]:
            keep = gaps.masks(r, 60, mode)
            self.assertTrue((keep.sum(2) == 60).all())
            if mode == "common":
                np.testing.assert_array_equal(keep[:,0], keep[:,1])
        seq = np.arange(240).reshape(1,2,120)
        prev, now, other, target = gaps.windows(seq)
        self.assertEqual(tuple(a[0,-1] for a in (prev,now,other,target)), (116,117,237,118))


if __name__ == "__main__":
    unittest.main()
