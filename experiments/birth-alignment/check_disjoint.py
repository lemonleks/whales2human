"""Independent containment and fixed-interval dynamic program, no interval union."""
from bisect import bisect_right
from fractions import Fraction as F
from itertools import pairwise
from math import lcm
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import disjoint


def schedule(values, width):
    starts = sorted(values)
    best = [()]
    for i, t in enumerate(starts):
        j = bisect_right(starts, t-width, 0, i)
        best.append(max(best[i], best[j]+(t,), key=len))
    return best[-1]


def verify(times, clips):
    # Lattice doubled to include midpoints. Values need no decimal rounding.
    den = 2*lcm(3, *(v.denominator for v in times),
                *(v.denominator for ab in clips for v in ab))
    rows = [int(x*den) for x in times]
    film = [(int(a*den)+70*den//3, int(b*den)-95*den//3) for a,b in clips]
    bound = 60*den
    cuts = sorted({-bound, 0, bound} |
                  {v-t for ab in film for v in ab for t in rows if abs(v-t) <= bound})
    result = []
    lengths = [0,0]
    latest = ()
    for point in cuts + [(a+b)//2 for a,b in pairwise(cuts)]:
        active = [t+point for t in rows if any(a <= t+point <= b for a,b in film)]
        picked = schedule(active, 55*den)
        if point in cuts and len(picked) >= len(latest):
            latest = tuple(F(x,den) for x in picked)
        pair = (len(active),len(picked))
        result.append(pair)
        if point not in cuts:
            j = bisect_right(cuts,point)
            for i,n in enumerate(pair):
                lengths[i] += (n >= 15)*(cuts[j]-cuts[j-1])
    return [(min(x),max(x),F(lengths[i],den))
            for i,x in enumerate(zip(*result))], latest


class Edges(unittest.TestCase):
    def test_exact_contact(self):
        self.assertEqual(len(schedule([0,55,110],55)), 3)
        self.assertEqual(len(schedule([0,54,108],55)), 2)

    def test_singleton(self):
        a,b = -F(70,3), F(95,3)
        self.assertEqual(verify([F(0)], [(a,b)])[0][1][:2], (0,1))
        self.assertEqual(verify([F(0)], [(a,b-F(1,1000))])[0][1][:2], (0,0))

    def test_union_is_not_a_clip(self):
        self.assertEqual(verify([F(0)], [(F(-30),F(0)),(F(0),F(40))])[0][0][1], 0)
        self.assertEqual(verify([F(0)], [(F(-100),F(100))]*2)[0][0][:2], (1,1))


def main(folder):
    # Reconstruct eligibility by comparing against all other candidates.
    source = disjoint.source
    data,_ = source.inputs(folder)
    events = {}
    for k, origin in source.ORIGIN.items():
        starts = [b for a,b in pairwise(sorted(data[k])) if b-a >= 10]
        events[k] = [v+origin for v in starts
                     if sum(abs(v-u)*3 < 70 for u in starts) == 1]
    print("case earliest_witness latest_witness upper")
    for label, grouped, film in disjoint.cases(folder):
        assert events == grouped
        common, low, high = disjoint.schedule(grouped, film)
        other,_ = verify(sum(grouped.values(),[]), film)
        assert common == other
        pieces = [verify(seq,film)[1] for seq in events.values()]
        exact_upper = sum(map(len,pieces))
        assert high == exact_upper
        latest = len(schedule(sum(pieces,()),55))
        print(label,low,latest,high)
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Edges)
    if not unittest.TextTestRunner().run(suite).wasSuccessful():
        raise SystemExit(1)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
