"""Maximum number of time-compatible peaks with one mandatory mark.

Only integers are used for the matching problem. Time scale = 1 + u/250,
-1 <= u <= 1. Mark times in 100 ns ticks, peak times in native frames.
"""
from dataclasses import dataclass
from itertools import combinations
from fractions import Fraction
import numpy as np

TICKS = 10**7
Q = 250*TICKS


@dataclass(frozen=True)
class Trace:
    component: int
    channel: int
    hz: int
    frames: int
    peaks: np.ndarray

    def __post_init__(self):
        assert self.hz in (44100,48000,96000,120000)
        assert 0 < self.frames < 10**8 and self.peaks.dtype == np.int64
        assert np.all((self.peaks >= 0) & (self.peaks < self.frames))
        assert np.all(250*np.diff(self.peaks) > self.hz)


def candidates(trace, times, mark, floor):
    """Bound each anchor before doing the exact two-dimensional search.

    In units of 1/Q frame, a hit requires
    |Q*p - start - (250+u)*t*hz| <= Q*hz/500.
    Subtract the required mark. For a given required peak, first count
    marks that could fit some scale, allowing twice the tolerance. These
    necessary conditions are not used as scores.
    """
    p = trace.peaks*Q
    t = np.array(times, dtype=np.int64)*trace.hz
    span = trace.frames*Q
    w = Q*trace.hz//500
    if not len(p) or 249*int(t[-1]) > span:
        return
    x = t-t[mark]
    lower = 250*x - abs(x) - 2*w
    upper = 250*x + abs(x) + 2*w
    ok = (p+w >= 249*t[mark]) & (p-w+249*x[-1] <= span)
    if not ok.any():
        return
    anchors = p[ok]
    lo = np.searchsorted(p, anchors[:,None]+lower, side='left')
    hi = np.searchsorted(p, anchors[:,None]+upper, side='right')
    bounds = np.count_nonzero(hi>lo,axis=1)
    for a in np.flatnonzero(bounds>=floor):
        must = (-int(t[mark]), int(anchors[a])-250*int(t[mark]))
        edges = []
        for i in np.flatnonzero(hi[a]>lo[a]):
            if i != mark:
                tick = int(t[i])
                for j in range(lo[a,i],hi[a,i]):
                    edges.append((-tick, int(p[j])-250*tick))
        yield int(bounds[a]), must, edges


def vertices(anchor, edges, w, tlast, span):
    """Emit feasible polygon vertices (u numerator, start numerator, denominator)."""
    m,b = anchor
    lower = [(0,0), (m,b-w)]
    upper = [(-tlast,span-250*tlast), (m,b+w)]
    walls = lower+upper+[(x,y+sign*w) for x,y in edges for sign in (-1,1)]

    def valid(r,s,d):
        return (0 <= s <= (span-250*tlast)*d-tlast*r
                and abs(s-m*r-b*d)<=w*d)

    for x,y in walls:
        for r in (-1,1):
            s = x*r+y
            if valid(r,s,1):
                yield r,s,1
    for (x,y),(z,h) in combinations(walls,2):
        if x==z:
            continue
        r,d = h-y,x-z
        if d<0:
            r,d = -r,-d
        if abs(r)>d:
            continue
        s = x*r+y*d
        if valid(r,s,d):
            yield r,s,d


def direct(trace, times, mark, vertex):
    """Recheck a witness from scratch by native-sample inequalities."""
    r,s,d = vertex
    assert abs(r)<=d and d>0
    hit = {}
    for i,t in enumerate(times):
        z = s+(250*d+r)*int(t)*trace.hz
        assert 0 <= z <= trace.frames*Q*d
        for p in trace.peaks:
            if abs(int(p)*Q*d-z) <= Q*trace.hz*d//500:
                assert i not in hit
                hit[i] = int(p)
    assert mark in hit and sorted(set(hit.values()))==list(hit.values())
    return hit


def search(traces, times, mark):
    """Best score and a witness in each tying component, across channels."""
    assert 0 <= mark < len(times) and times[0]==0 and times[-1]<=60*TICKS
    assert all((b-a)*249>10**7 for a,b in zip(times,times[1:]))
    top = 0
    winners = {}
    for trace in traces:
        span = trace.frames*Q
        w = Q*trace.hz//500
        last = int(times[-1])*trace.hz
        key = trace.component
        minimum = max(1,top+(key in winners))
        if len(trace.peaks)<minimum:
            continue
        for ceiling,anchor,edges in candidates(trace,times,mark,minimum):
            if ceiling < top+(key in winners):
                continue
            for r,s,d in vertices(anchor,edges,w,last,span):
                # Distinct clicks cannot share a peak, and nonmaximum
                # suppression makes simultaneous alternatives impossible.
                score = 1+sum(abs(x*r+y*d-s)<=w*d for x,y in edges)
                if score>top:
                    winners = {}
                    top = score
                if score==top and key not in winners:
                    witness = (r,s,d)
                    assert len(direct(trace,times,mark,witness))==score
                    winners[key] = (trace,witness)
                if top>=ceiling and key in winners:
                    break
    return top,winners


def describe(winner, times, mark):
    trace,vertex = winner
    r,s,d = vertex
    hits = direct(trace,times,mark,vertex)
    ppm = Fraction(r*4000,d)
    start_frames = Fraction(s,Q*d)
    return (trace.component,trace.channel, f'{float(ppm):.5f}',
            f'{float(start_frames):.5f}', hits[mark],
            ','.join(str(i+1) for i in hits))
