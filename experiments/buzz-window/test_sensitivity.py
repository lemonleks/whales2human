"""Negative controls for conditional placements, gates and strength bounds."""
from dataclasses import replace
import hashlib
from itertools import product
from pathlib import Path
from random import Random
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from inputs import check,regular_summary,M
from forecast import K,build,evaluate,direction,logistic,ll,summarize
from sensitivity import envelope
from placements import chain,brute,options,flag
from test_core import synthetic


class Timing(unittest.TestCase):
    def test_lag_shifting_both_clocks_preserves_issued_queries(self):
        tags=synthetic()
        for age in (None,30_000,60_000,89_999):
            p=build(tags,age)
            other=build(tags,age,shifts={k:133333 for k in tags})
            self.assertEqual(p,other)

    def test_cue_onset_at_each_end_and_history_boundary(self):
        tags=synthetic()
        a,b=tags['241a'],tags['241b']
        first=direction('241',a,b,30_000)[0][0]
        end=first.u
        for offset,flag_ in [(-M-1,0),(-M,1),(-1,1),(0,0),(M,0)]:
            donor=replace(a,buzz=[end+offset])
            q=direction('241',donor,b,30_000)[0][0]
            self.assertEqual(q.x,flag_)
        b=replace(b,rc=[(end-M-5000,end+M)])
        v=direction('241',a,b,30_000)[0][0]
        self.assertEqual(v.rc,(1,5.,5.))

    def test_no_overlap_double_count(self):
        intervals=[(0,50),(0,50),(10,20),(19,200),(198,201)]
        self.assertEqual(regular_summary(intervals,200),(4,.002,.2))

    def test_eligibility_of_partial_minute(self):
        a,b=synthetic()['241a'],synthetic()['241b']
        row=direction('241',a,b,30_000)[0][0]
        base=a.base.copy()
        base[row.e]=False
        bad=replace(a,base=base)
        self.assertNotIn(row,direction('241',bad,b,30_000)[0])
        self.assertIn(row,direction('241',bad,b,30_000,cover=False)[0])
        self.assertIn(row.key,{r.key for r in direction('241',bad,b,None)[0]})

    def test_right_boundary_year_assignment(self):
        a,b=synthetic()['241a'],synthetic()['241b']
        q=direction('241',a,b,30000,{'241a':30000})[0][0]
        t=b.start(q.i)
        self.assertEqual(q.u,t-60000)
        self.assertEqual(q.lag,30)
        self.assertEqual(q.u,a.start(q.e))

    def test_tamper_detection(self):
        with tempfile.TemporaryDirectory() as t:
            file=Path(t)/'data'
            file.write_bytes(b'changed release')
            with self.assertRaises(ValueError):
                check(file,'mtab')


class Bounds(unittest.TestCase):
    def test_positive_has_one_placement(self):
        self.assertEqual(options(0,500), (0,))
        self.assertEqual(options(1,500), (1,2))
        self.assertEqual(options(2,500),(1,2,3))
        self.assertEqual(options(1,0),(2,))
        self.assertEqual(options(2,1),(2,3))

    def test_relaxation_can_be_strict(self):
        # One mark in the common minute. It cannot light both queried windows.
        states=[(0,), (1,2), (0,)]
        self.assertEqual(chain(states,[(0.,1.),(0.,1.)]),(1.,1.))
        self.assertEqual(chain([(0,),(1,2,3),(0,)],[(0.,1.),(0.,1.)]),(1.,2.))

    def test_chain_matches_enumeration(self):
        r=Random(712)
        for i in range(120):
            states=[options(r.randrange(3),r.randrange(60000))for j in range(6)]
            edges=[(r.randint(-6,6),r.randint(-6,6))for j in range(5)]
            self.assertEqual(chain(states,edges),brute(states,edges))

    def test_weight_optimum(self):
        scores={k:dict(pair='a',x=1,y=int(k<3),eta=0.,q=.5,C=np.log(2))for k in range(4)}
        got=envelope(scores)
        self.assertAlmostEqual(got['w'],2*np.log(3),places=8)
        self.assertGreater(got['upper'],0.)
        other={k:dict(v,y=1-v['y']) for k,v in scores.items()}
        self.assertLess(envelope(other)['zero_slope'],0)
        self.assertEqual(envelope(other)['upper'],0.)

    def test_same_assignment_across_windows(self):
        for a,b,c in product(range(4),repeat=3):
            i=flag(a,b);j=flag(b,c)
            if a==0 and c==0 and b in (1,2):self.assertEqual(i+j,1)


if __name__=='__main__':unittest.main()
