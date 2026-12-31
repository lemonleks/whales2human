"""Synthetic method checks. No source data required."""
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import study
study.verify(HERE.parents[1], HERE / "repo.sha256")
sys.path.insert(0, str(HERE.parent / "dive-risk"))
import risk
import allocation


class AuditTests(unittest.TestCase):
    def test_pin(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            manifest = folder / "hashes"
            manifest.write_text("0"*64 + "  sample\n")
            (folder/"sample").write_text("changed")
            with self.assertRaises(ValueError):
                study.verify(folder, manifest)

    def test_cell_totals_and_odds(self):
        x = pd.DataFrame(dict(g=[1,1,1,2,2,3], event=[0,1,0,0,0,1],
                              eta=[0,np.log(2),.1,3,0,-5]))
        p = study.calibrated(x, ["g"])
        self.assertAlmostEqual(p[:3].sum(), 1)
        self.assertAlmostEqual((p[1]/(1-p[1]))/(p[0]/(1-p[0])), 2)
        np.testing.assert_array_equal(p[3:], [0,0,1])

    def test_minute(self):
        self.assertFalse(study.has(np.array([40.,100.01]), 100))
        self.assertTrue(study.has(np.array([100.]), 100))
        self.assertFalse(study.has(np.array([]), 100))

    def test_forward_issue(self):
        z = np.zeros(1200)
        z[70:130] = 220
        t = 330
        expected = list(risk.issue(z[:t]))
        self.assertEqual(expected[-1][0], t)
        for future in (0, 240):
            z[t:] = future
            self.assertEqual([v for v in risk.issue(z) if v[0] <= t], expected)
        z[t-1] = 10
        self.assertNotIn(t, [v[0] for v in risk.issue(z)])

    def test_outcome_clock_and_censoring(self):
        z = np.zeros(1000)
        z[310:911] = 12
        z[910] = 200
        h, d = risk.targets(z, np.array([300,301,391]))
        np.testing.assert_equal(h, [0,1,np.nan])
        np.testing.assert_equal(d, [0,1,np.nan])
        z[910] = 199
        self.assertEqual(list(risk.targets(z, np.array([301])))[1][0], 0)

    def test_pair_end_and_shift(self):
        # Native A time at B's last observed sample is 129.83.
        issued = pd.DataFrame(dict(b=["sw14_119a"],lo=[0],t=[2001]))
        z = np.zeros(500)
        z[80:130] = 2
        seg = [("sw14_119b",0,z,np.array([129.8]),np.array([129.9]))]
        row = study.pairs(issued, seg).iloc[0]
        self.assertTrue(row.wet and row.recent and not row.focal)
        z[130:] = 500
        self.assertTrue(study.pairs(issued, seg).iloc[0].wet)
        moved = study.pairs(issued, seg, delta=3).iloc[0]
        self.assertFalse(moved.wet or moved.recent)
        issued["t"] = 1900
        self.assertTrue(study.pairs(issued, seg).empty)

    def test_gap(self):
        self.assertEqual(study.offset("sw15_091a", 0), 0)
        self.assertEqual(study.offset("sw15_091a", 6433), 11.23)
        self.assertEqual(study.bounds("sw15_078c")[-1][1], 16346)

    def test_fixed_score(self):
        empty = np.array([False,False,False])
        y = np.array([0,1,0])
        eta = np.array([-1.,.5,-.7])
        self.assertEqual(allocation.increment(eta,y,empty), 0)
        h = np.array([True,False,False])
        adjustment = allocation.increment(eta,y,h)*h
        self.assertLess(adjustment[0],0)
        self.assertFalse(adjustment[1:].any())


if __name__ == "__main__":
    unittest.main()
