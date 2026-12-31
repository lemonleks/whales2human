"""Conservative search for alternate sets of 79 C matches in 195623."""
from fractions import Fraction as F
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from continuous import data,N,boats,units,redirect_stdout,StringIO,MAIN


def envelope(x,boat,pairs,ms):
    # Round input seconds to microseconds. The combined error of
    # scaling and differencing is <= 1.004 * 0.5 + 0.5 < 2 us.
    # Work in integer picoseconds. Intervals cover whole slices of
    # slopes, with no rounding of the shift assumed.
    assert max(map(abs,x+boat)) < 1000*N and min(boat)>=0
    us=lambda times: np.array([round(F(t*10**6,N)) for t in times],dtype=np.int64)
    t=us(x)[:,None]*1000000
    b=us(boat)[None,:]
    pad=(1000*ms+2)*1000000
    reach=(b.max()+1)*1000000
    anchors=set(pairs)
    total=0
    spans=[]
    for start in range(-4000,4000,100):
        low=(b*(1000000+start)-t-pad)
        high=(b*(1000000+start+100)-t+pad)
        # Keep every 1 ms cell in shift containing any candidate point.
        # Counting edges rather than tag marks is a safe upper bound.
        a=(low//10**9).clip(0,reach//10**9+1)
        z=(high//10**9+1).clip(0,reach//10**9+1)
        length=int(reach//10**9+2)
        freq=np.bincount(a.ravel(),minlength=length)-np.bincount(z.ravel(),minlength=length)
        good=np.flatnonzero(np.cumsum(freq)>=len(anchors))
        if not len(good):
            continue
        total+=len(good)
        # Refine candidate edges down to full, integer-picosecond
        # lower and upper envelopes, never dropping a possible edge.
        for left,right in zip(good[np.r_[True,np.diff(good)>1]],
                              good[np.r_[np.diff(good)>1,True]]):
            take=(low<=(right+1)*10**9)&(high>=left*10**9)
            relevant=set(zip(*np.where(take)))
            spans.append((int(start),int(left),int(right),len(relevant),
                          len(relevant-anchors),len(anchors-relevant)))
    print(ms,"ms, candidate tiles",total,"envelopes",len(spans))
    for row in spans:
        print("r left, d first/last, edges, new, missing",*row)
    print("same pairs forced by envelope",bool(spans) and all(q[-2:]==(0,0) for q in spans))


def free_inside(z,boat,file):
    """Upper bound with no outside constraints, even allowing unrestricted shift."""
    assert max(map(abs,z+boat))<1000*N and min(boat)>=0
    us=lambda times: np.array([round(F(t*10**6,N)) for t in times],dtype=np.int64)
    t=us(z)[:,None]*1000000
    b=us(boat)[None,:]
    pad=10002*1000000
    peak=0
    for r in range(-4000,4000,100):
        # Pair intervals again cover every rate in this 100 ppm slice.
        starts=np.sort((b*(1000000+r)-t-pad).ravel())
        ends=np.sort((b*(1000100+r)-t+pad).ravel())
        # At each start, count starts through this one minus earlier
        # ends. At duplicate starts the last index gives the full count.
        n=np.arange(1,len(starts)+1)-np.searchsorted(ends,starts,side="left")
        peak=max(peak,int(n.max()))
    if file!=MAIN:
        print(file,"inside only, 10 ms: upper",peak)
        return
    witness=sum(any(abs(y*999710-v*1000000-97171*N*1000)<=10000*N for y in boat) for v in z)
    print(file,"inside only, 10 ms: upper",peak,"achieved",witness)
    assert witness==peak


if __name__=="__main__":
    x,z,boat,pairs=data(*map(Path,sys.argv[1:]))
    for tol in (10,11):
        envelope(x,boat,pairs,tol)
    with redirect_stdout(StringIO()):
        files=boats(Path(sys.argv[1]))
    for file,b in files.items():
        free_inside(z,list(map(units,b)),file)
