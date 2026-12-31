"""Artificial recordings and a small exhaustive reference with no peak pruning."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from random import Random
import sys
import unittest

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from join import Audio, edges, offsets, assemble
from recover import pick, rms, variants
from match import TICKS, Trace, search


def exhaustive(t, a, z):
    """Eliminate the start from every ordered subset by all pairs of bounds."""
    # For any two lower and upper bounds L(s) <= start <= H(s),
    # it is necessary and sufficient that L_i(s) <= H_j(s) for all i,j.
    # Fractions here are seconds. The scale is s.
    for count in range(min(len(t),len(z.peaks)),0,-1):
        for i in combinations(range(len(t)),count):
            if a not in i:
                continue
            for j in combinations(z.peaks,count):
                terms = [(-F(t[k],TICKS),F(int(p),z.hz)) for k,p in zip(i,j)]
                low = [(0,0)] + [(x,y-F(1,500)) for x,y in terms]
                high = [(-F(t[-1],TICKS),F(z.frames,z.hz))]+[(x,y+F(1,500)) for x,y in terms]
                l,u = F(249,250), F(251,250)
                for m,b in low:
                    for n,c in high:
                        if m==n:
                            if b>c:
                                u = 0
                        elif m>n:
                            u = min(u,(c-b)/(m-n))
                        else:
                            l = max(l,(c-b)/(m-n))
                if l<=u:
                    return count
    return 0


class Check(unittest.TestCase):
    def test_assembled(self):
        r = np.random.default_rng(46)
        for channels in (1,2):
            raw = r.integers(-2048,2048,(12000,channels),dtype=np.int16).astype('<i2')
            clips = {i:Audio(48000,channels,raw[j:k].tobytes())
                     for i,(j,k) in enumerate([(3500,9900),(0,5900),(7400,12000),(400,3500)],1)}
            links = edges(clips)
            self.assertEqual(links,[(1,2,-3500),(1,3,3900),(2,4,400)])
            g = offsets(clips,links)
            self.assertEqual(assemble(clips,g[1]).pcm,raw.tobytes())
            with self.assertRaises(ValueError):
                offsets(clips,links+[(2,3,7401)])
            with self.assertRaises(ValueError):
                assemble(clips,{1:0,3:7000})
            with self.assertRaises(ValueError):
                assemble(clips,{1:0,3:3901})
            self.assertFalse(edges({1:clips[1],2:Audio(48000,channels,raw[7501:].tobytes())}))

    def test_richness(self):
        x = Audio(44100,1,bytes(5000))
        self.assertEqual(edges({1:x,2:x}),[])

    def test_endpoint(self):
        # Hit both peaks only by using the largest scale and both error limits.
        t = [0,TICKS]
        for drift in (-1,1):
            for extra in (-1,0,1):
                p = [300,300+48000+drift*(384+extra)]
                z = Trace(1,1,48000,51000,np.array(p,dtype=np.int64))
                self.assertEqual(search([z],t,1)[0],2 if extra<=0 else 1)

    def test_coverage(self):
        for frames in (47807,47808):
            z = Trace(1,1,48000,frames,np.array([10,47780],dtype=np.int64))
            self.assertEqual(search([z],[0,TICKS],0)[0],2 if frames==47808 else 0)

    def test_misses(self):
        z = Trace(1,1,48000,48000,np.array([15000,19800,34200],dtype=np.int64))
        t = [0,TICKS//10,TICKS//4,4*TICKS//10]
        self.assertEqual(search([z],t,0)[0],3)
        self.assertLess(search([z],t,2)[0],3)
        _,b,j = next(variants(t,0))
        self.assertLess(search([z],b,j)[0],3)
        self.assertEqual(search([z,z],t,0)[0],3)

    def test_signal(self):
        for hz in (44100,48000,96000,120000):
            x = np.zeros(hz)
            self.assertEqual(len(pick(rms(x,hz),hz)),0)
            t = [0,1100000,2400000,3300000,4310000]
            shifts = np.rint(np.array(t)*hz/TICKS+.2*hz).astype(int)
            x[shifts] = 1
            z = Trace(1,1,hz,hz,pick(rms(x,hz),hz))
            self.assertEqual(search([z],t,2)[0],5)

    def test_subsets(self):
        rng = Random(5317)
        for k in range(160):
            rate = rng.choice([44100,48000,96000,120000])
            t = [0]+sorted(rng.sample(range(1,14),rng.choice([2,3,4])))
            t = [j*300000 for j in t]
            a = rng.randrange(len(t))
            n = round(rate*rng.uniform(.25,.8))
            start = rng.randrange(-100,max(1,n-round(t[-1]*rate/TICKS)+100))
            p = sorted(set([round(start+v*rate/TICKS+rng.uniform(-.004,.004)*rate)
                            for v in t if rng.random()<.8]+[rng.randrange(n)]))
            keep = []
            for v in p:
                if 0<=v<n and (not keep or (v-keep[-1])*250>rate):
                    keep.append(v)
            z = Trace(1,1,rate,n,np.array(keep,dtype=np.int64))
            self.assertEqual(search([z],t,a)[0],exhaustive(t,a,z),k)


if __name__=='__main__':
    unittest.main()
