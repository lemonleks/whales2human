import sys,unittest
from pathlib import Path
import numpy as np
from dataclasses import replace
sys.path.insert(0,str(Path(__file__).resolve().parent))
from forecast import direction, build, evaluate, summarize, logistic, ll
from inputs import Tag, M, PAIR, regular_summary


def synthetic(extra=False):
    tags={}
    for f,(name,(left,right)) in enumerate(PAIR.items()):
        for offset,tag in enumerate((left,right)):
            times=[3*M+1000,4*M+1000,9*M+1000,11*M+1000]
            if offset: times=[7*M+1000,13*M+1000]
            if extra and tag==left: times+=[5*M+42_000]
            size=16
            marks=[int(any(i*M<=t<(i+1)*M for t in times)) for i in range(size)]
            tags[tag]=Tag(tag,0,[100*(f*2+offset)+i for i in range(size)],
                          [70.]*size,[3.]*size,marks,[True]*size,sorted(times),[])
    return tags


class Controls(unittest.TestCase):
    def test_zero_and_nonzero_contrast_after_scoring(self):
        x=synthetic()
        p=build(x)
        o=evaluate(p)
        self.assertTrue(o)
        r=evaluate(build(x,30_000))
        # A minute starts coincide. Moving each end 30 s forward can reassign
        # early events. A 60 s guard reproduces every original bin.
        self.assertEqual(o,evaluate(build(x,60_000)))
        self.assertTrue(o.keys()!=r.keys() or any(r[k]['x']!=o[k]['x'] for k in o))
        self.assertNotAlmostEqual(summarize(o)['equal']['G'],summarize(r)['equal']['G'])
        self.assertEqual({v['pair'] for v in o.values()}, set(PAIR))

    def test_ownership_of_edges(self):
        t=synthetic()['241a']
        self.assertEqual(replace(t,buzz=[5*M]).flags(5*M)[-1],0)
        self.assertEqual(replace(t,buzz=[4*M]).flags(5*M)[-1],1)
        self.assertEqual(replace(t,buzz=[5*M-1]).flags(5*M)[-1],1)
        self.assertEqual(regular_summary([(1000,20000),(14000,26000),(22000,29000)],22000),
                         (2,8,21))

    def test_blind_to_future(self):
        x=synthetic()
        a,b=x['241a'],x['241b']
        q=direction('241',a,b,30_000)[0]
        self.assertTrue(q)
        for row in q:
            b2=replace(b,marks=b.marks[:row.i]+[1-k for k in b.marks[row.i:]],
                       stroke=b.stroke[:row.i]+[700.]*(len(b.ids)-row.i),
                       z=b.z[:row.i+1]+[900.]*(len(b.ids)-row.i-1))
            a2=replace(a,buzz=[t for t in a.buzz if t<row.u]+[row.u,row.u+3],
                       marks=a.marks[:row.e]+[1-k for k in a.marks[row.e:]])
            self.assertIn(row,direction('241',a2,b2,30_000)[0])

    def test_partial_minutes_use_the_schedule_in_both_readers(self):
        from rawcheck import panel, prep

        def record(tag):
            n=len(tag.ids)
            return dict(t=tag.t0, ids=tag.ids, z=np.array(tag.z), f=np.array(tag.stroke),
                        flag=np.array(tag.marks), buzz=np.array(tag.buzz), rc=tag.rc,
                        base=np.array(tag.base), known=np.array([tag.usable(i) for i in range(n)]))

        # Motion through e requires five complete minutes. A sixth, partial
        # minute contributes only its schedule and timestamped starts.
        for i,age,edge in [(6,30_000,5),(7,75_000,0)]:
            for covered in (True,False):
                tags=synthetic()
                a,b=tags['241a'],tags['241b']
                a.marks[edge]=-1
                a.base[edge]=covered
                with self.subTest(age=age,covered=covered):
                    primary=[r for r in direction('241',a,b,age)[0] if r.i==i
                             and any(r.flags[-3:-1])]
                    data=prep({'a':record(a),'b':record(b)},(('a','b'),))
                    check=[r for r in panel(data,age) if r[1]==b.ids[i]]
                    self.assertEqual(len(primary),int(covered))
                    self.assertEqual(len(check),len(primary))
                    if covered:
                        self.assertEqual(check[0][2],primary[0].x)

    def test_zero_duration_keeps_a_start_but_adds_no_time(self):
        self.assertEqual(regular_summary([(1000,5000),(8000,8000)],10000),(2,2,4))
        self.assertEqual(regular_summary([(1000,5000),(10000,10000)],10000),(1,9,4))

    def test_fractional_guard(self):
        q=synthetic()
        x,y=q['241a'],q['241b']
        for lag in (29_999,30_000,30_001):
            r=direction('241',x,y,30_000,{'241b':lag})[0][0]
            self.assertEqual(r.lag,(lag if lag>=30_000 else M+lag)/1000)


if __name__=='__main__':
    unittest.main()
