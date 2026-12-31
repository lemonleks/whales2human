"""Small exact checks. Run from any directory with the same dependencies."""
from fractions import Fraction as F
from pathlib import Path
import random
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from check import counts as grid, np
from continuous import counts, domain, events


class Clocks(unittest.TestCase):
    def test_discrete_contacts(self):
        rng=random.Random(5232)
        for _ in range(250):
            t=np.array(sorted(rng.sample(range(-100,101),8)))
            b=np.array(sorted(rng.choices(range(220),k=40)))
            direct=np.sum(np.any(abs(b[:,None,None]-t[None,:,None]-np.arange(111))<=10,axis=0),axis=0)
            np.testing.assert_array_equal(grid(b,t,110),direct)

    def test_point(self):
        self.assertEqual(domain([(1,0),(-1,0)],[(0,0)]),(F(0),F(0)))
        self.assertIsNone(domain([(0,1)],[(0,0)]))

    def test_boundaries(self):
        c=[(0,1,(0,-2),(0,0)),(1,2,(0,0),(0,2))]
        self.assertEqual([v for v,d in counts([(0,-2)],[(0,2)],c,F(0))],[1,1,2,1,1])

    def test_count_each_tag_once(self):
        c=[(1,1,(0,-2),(0,1)),(1,2,(0,0),(0,2))]
        self.assertEqual({v for v,d in counts([(0,-2)],[(0,2)],c,F(0))},{1})

    def test_interior_cut(self):
        cuts=list(events([(0,0),(1,-1)],F(0),F(2)))
        self.assertEqual(cuts,[F(0),F(1,2),F(1),F(3,2),F(2)])

    def test_arrangement(self):
        # Compare a complete subdivision to a direct enumeration of
        # all boundary contacts and samples to their left and right.
        rng=random.Random(195623)
        for _ in range(50):
            edges=[]
            for i in range(7):
                a,b=rng.randrange(-2,3),rng.randrange(-6,6)
                edges.append((i,i,(a,b),(a,b+3)))
            lines=[(0,-6),(0,6)]+[line for edge in edges for line in edge[2:]]
            for r in events(lines,F(-3),F(3)):
                vals={i*r+j for i,j in lines}
                vals=sorted(x for x in vals if -6<=x<=6)
                vals+= [(a+b)/2 for a,b in zip(vals,vals[1:])]
                direct={sum(a*r+b<=d<=c*r+e for _,_,(a,b),(c,e) in edges) for d in vals}
                self.assertEqual(direct,{v for v,d in counts([(0,-6)],[(0,6)],edges,r)})


if __name__=="__main__":
    unittest.main()
