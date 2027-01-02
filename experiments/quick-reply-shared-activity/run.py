"""Frozen synthetic calibration of the production T-5104/#2649 pause scan."""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import math
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
from statistics import NormalDist
from types import SimpleNamespace
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXP = ROOT / "experiments"
N = 100
GROUPS = 14
BOUTS = 2
GATES = 8
STEP = 10.0
DUR = .18
PERIOD = 4.2
TOL = 1e-8
CUT = 2.5
BASE = 20270102
WIDEN = .35
WIDTHS = (1.4, 3.2)
SHARES = (.25, .50)
DELAYS = (.3, .6, 1., 1.5)
METHODS = ("global", "matched", "widened")

def verify_pins():
    for line in (HERE / "upstream.sha256").read_text().splitlines():
        want, path = line.split()
        got = hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
        if got != want:
            raise RuntimeError(f"source hash mismatch: {path}")

verify_pins()
sys.path.insert(0, str(EXP))
from switch_distribution import extreme as production_extreme
spec = importlib.util.spec_from_file_location("quick_reply_sight", EXP / "quick-reply-sight" / "sight.py")
sight = importlib.util.module_from_spec(spec)
assert spec.loader
spec.loader.exec_module(sight)

def rng(cell, world, stream):
    return np.random.default_rng(np.random.SeedSequence((BASE, cell, world, stream)))

def settings():
    yield (0, 3.2, 0., 0., 1000)
    for wi, width in enumerate(WIDTHS):
        yield (1 + wi, width, 0., 0., 1000)
        for qi, share in enumerate(SHARES):
            for di, delay in enumerate(DELAYS):
                yield (10 + 8 * wi + 4 * qi + di, width, share, delay, 400)

def make_bout(width, generator, group, bout):
    """Independent uniform waits with explicit within-gate non-overlap conditioning."""
    starts, roles, rejected = [], [], 0
    for gate in range(GATES):
        while True:
            x, y = generator.uniform(0., width, size=2)
            if abs(x-y) >= DUR:
                break
            rejected += 1
        if x < y:
            starts.extend([gate*PERIOD + x, gate*PERIOD + y])
            roles.extend([0, 1])
        else:
            starts.extend([gate*PERIOD + y, gate*PERIOD + x])
            roles.extend([1, 0])
    offset = starts[0]
    marks = [SimpleNamespace(start=x, duration=DUR, role=role, line=100*group+20*bout+i)
             for i, (x, role) in enumerate(zip(starts, roles))]
    run = sight.Run(group, group, marks)
    gate_lo = np.repeat(np.arange(GATES)*PERIOD - offset, 2)
    return run, gate_lo, run.start.copy(), rejected

def add_plant(run, t, gate_lo, width, delay, share, generator):
    t = t.copy()
    opportunities = chosen = accepted = accepted_scored = 0
    for j in range(len(t)-1):
        if (run.role[j] != 0 or run.role[j+1] != 1 or
                gate_lo[j] != gate_lo[j+1] or j+1 == len(t)-1):
            continue
        opportunities += 1
        if generator.random() >= share:
            continue
        chosen += 1
        new = t[j] + DUR + delay * np.exp(.1*generator.standard_normal())
        if (gate_lo[j+1] <= new <= gate_lo[j+1]+width and
            new >= t[j]+DUR and new+DUR <= t[j+2] and
            new-t[j] <= STEP and t[j+2]-new <= STEP):
            t[j+1] = new
            accepted += 1
            accepted_scored += int(j >= 2)
    return t, (opportunities, chosen, accepted, accepted_scored)

def scalar_bounds(run, t, gate_lo=None, width=None, widen=0.):
    """Independent interval derivation. At most one translating role."""
    fixed = int(run.role[0])
    free = 1-fixed
    if run.role[-1] != fixed:
        return free, 0., 0.
    lo, hi = -math.inf, math.inf
    for a, b, step in zip(run.role[:-1], run.role[1:], np.diff(t)):
        m = int(b==free)-int(a==free)
        gap = step-DUR
        if m==1:
            lo,hi=max(lo,-gap),min(hi,STEP-step)
        elif m==-1:
            lo,hi=max(lo,step-STEP),min(hi,gap)
    if gate_lo is not None:
        mask = run.role == free
        lo = max(lo, float(np.max(gate_lo[mask]-widen-t[mask])))
        hi = min(hi, float(np.min(gate_lo[mask]+width+widen-t[mask])))
    if not (math.isfinite(lo) and math.isfinite(hi) and lo<=TOL and hi>=-TOL):
        raise AssertionError((lo,hi))
    return free, min(lo,0.), max(hi,0.)

def matched_draw(run, t, gate_lo, width, widen, generator):
    free, lo, hi = scalar_bounds(run,t,gate_lo,width,widen)
    if hi-lo <= 1e-9:
        return np.repeat(t[None,:], N-1, axis=0)
    shifts = generator.uniform(lo,hi,N-1)
    return t[None,:] + shifts[:,None]*(run.role[None,:]==free)

def validate(run,t,table,gate_lo=None,width=None,widen=0.):
    step=np.diff(table,axis=1)
    assert np.min(step) >= DUR-TOL and np.max(step)<=STEP+TOL
    assert np.max(np.abs(table[:,[0,-1]]-t[None,[0,-1]])) <= TOL
    for role in (0,1):
        assert np.max(np.abs(np.diff(table[:,run.role==role],axis=1) -
                            np.diff(t[run.role==role])[None,:])) <= TOL
    if gate_lo is not None:
        assert np.min(table-gate_lo[None,:]+widen)>=-TOL
        assert np.max(table-gate_lo[None,:]-width-widen)<=TOL

def read_bounds(run,t,gate_lo,width,widen,method):
    free,lo,hi=scalar_bounds(run,t)
    plo,phi=run.bounds(t)
    assert abs(lo-plo[free])<TOL and abs(hi-phi[free])<TOL
    assert abs(plo[1-free])<TOL and abs(phi[1-free])<TOL
    # Analytic extremal pause of each scored switch, independent of actual slides.
    idx=np.flatnonzero(run.change & (np.arange(len(run.change))>=2))
    base=np.diff(t)[idx]-DUR
    sign=(run.role[idx+1]==free).astype(int)-(run.role[idx]==free).astype(int)
    low=base+np.minimum(sign*lo,sign*hi)
    high=base+np.maximum(sign*lo,sign*hi)
    cross=bool(np.any((low<CUT)&(high>=CUT)))
    if method=="matched":
        _,lo,hi=scalar_bounds(run,t,gate_lo,width,0.)
    elif method=="widened":
        _,lo,hi=scalar_bounds(run,t,gate_lo,width,WIDEN)
    vari=bool(len(idx) and hi-lo>1e-9)
    return idx, cross, vari

def score(rows, first):
    peaks=sight.largest(rows)
    short=(rows<CUT).sum(axis=1)
    deficit=float(short.mean()-short[0])
    scan_hits=int((peaks[1:]>=peaks[0]-1e-9).sum())
    short_hits=int((peaks[1:]>=deficit-1e-9).sum())
    r=int(scan_hits<=4); s=int(deficit>0 and short_hits<=4)
    if first:
        xs=[sorted(row) for row in rows.tolist()]
        pool=sorted(x for row in xs for x in row)
        ep=np.array([production_extreme(row,pool,N)[0] for row in xs])
        sd=int(short.sum()-N*short[0])
        assert np.max(np.abs(ep-N*peaks)) <= 1e-8
        assert abs(sd-N*deficit)<1e-8
        assert scan_hits==int((ep[1:]>=ep[0]).sum())
        assert short_hits==int((ep[1:]>=sd).sum())
    return r,s,scan_hits,short_hits,float(peaks[0]),deficit,int(short[0]),float(short.mean())

def world(job):
    cell,width,share,delay,w=job
    streams=[rng(cell,w,i) for i in range(6)]
    rejected=0
    totals=np.zeros(4,dtype=int)
    raw=[]
    for group in range(GROUPS):
        for bout in range(BOUTS):
            run,gate,t,rr=make_bout(width,streams[0],group,bout)
            rejected+=rr
            if share:
                t,c=add_plant(run,t,gate,width,delay,share,streams[1])
                totals+=np.asarray(c,dtype=int)
            if cell==0:
                t=run.slide(t,1,streams[2])[0]
            raw.append((group,run,gate,t))
    results=[]
    for method,stream in zip(METHODS,streams[3:]):
        if cell==0 and method!="global":
            continue
        blocks=[]
        cross_groups=set()
        vari_groups=set()
        for group,run,gate,t in raw:
            idx,cross,vari=read_bounds(run,t,gate,width,WIDEN,method)
            if cross: cross_groups.add(group)
            if vari: vari_groups.add(group)
            if method=="global":
                draws=run.slide(t,N-1,stream)
                validate(run,t,draws)
            else:
                widen=0. if method=="matched" else WIDEN
                draws=matched_draw(run,t,gate,width,widen,stream)
                validate(run,t,draws,gate,width,widen)
            all_t=np.vstack([t,draws])
            gaps=np.maximum(np.diff(all_t,axis=1)-run.dur[:-1],0.)
            blocks.append(gaps[:,idx])
        rows=np.concatenate(blocks,axis=1)
        if rows.shape[1]==0:
            raise AssertionError("world has no scored switches")
        r,s,nh,sh,peak,deficit,short,expected=score(rows,w==0)
        result=dict(cell=cell,width=width,share=share,delay=delay,world=w,method=method,
                    scan=r,short=s,short_guarded=int(s and len(cross_groups)>=6),
                    scan_hits=nh,short_hits=sh,peak=peak,deficit=deficit,observed_short=short,
                    mean_short=expected,scored_switches=rows.shape[1],
                    informative_groups=len(cross_groups),varying_groups=len(vari_groups),
                    overlap_redraws=rejected,opportunities=int(totals[0]),chosen=int(totals[1]),
                    accepted=int(totals[2]),accepted_scored=int(totals[3]),
                    integer_first_world_check=int(w==0))
        results.append(result)
    return results

def wilson(k,n):
    z=NormalDist().inv_cdf(.995)
    p=k/n
    den=1+z*z/n
    cen=(p+z*z/(2*n))/den
    rad=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return max(0.,cen-rad),min(1.,cen+rad)

def binom_two(a,b):
    n=a+b
    if n==0: return 1.
    return min(1.,2*sum(math.comb(n,k) for k in range(min(a,b)+1))/(2**n))

def summarise(records):
    out=[]
    for cell,width,share,delay,n in settings():
        rows=[r for r in records if r["cell"]==cell]
        glob={r["world"]:r for r in rows if r["method"]=="global"}
        if len(glob)!=n: raise AssertionError((cell,len(glob),n))
        for method in METHODS[:1] if cell==0 else METHODS:
            z=[r for r in rows if r["method"]==method]
            assert len(z)==n and len({r["world"] for r in z})==n
            op=sum(r["opportunities"] for r in z); ch=sum(r["chosen"] for r in z)
            ac=sum(r["accepted"] for r in z); asc=sum(r["accepted_scored"] for r in z)
            sw=sum(r["scored_switches"] for r in z)
            gonly=sum(glob[r["world"]]["scan"] and not r["scan"] for r in z)
            monly=sum(r["scan"] and not glob[r["world"]]["scan"] for r in z)
            rr=dict(cell=cell,width=width,share=share,delay=delay,method=method,worlds=n,
                    scan=sum(r["scan"] for r in z),short=sum(r["short"] for r in z),
                    short_guarded=sum(r["short_guarded"] for r in z),
                    less6_informative=sum(r["informative_groups"]<6 for r in z),
                    less6_varying=sum(r["varying_groups"]<6 for r in z),
                    mean_informative=sum(r["informative_groups"] for r in z)/n,
                    mean_varying=sum(r["varying_groups"] for r in z)/n,
                    mean_switches=sw/n,mean_peak=sum(r["peak"] for r in z)/n,
                    mean_deficit=sum(r["deficit"] for r in z)/n,
                    overlap_redraws=sum(r["overlap_redraws"] for r in z),
                    opportunities=op,chosen=ch,accepted=ac,accepted_scored=asc,
                    moved_chosen=ac/ch if ch else "",
                    moved_all_scored=asc/sw if sw else "",
                    global_only=gonly,method_only=monly,paired_p=binom_two(gonly,monly))
            for k in ("scan","short","short_guarded"):
                rr[k+"_rate"]=rr[k]/n
                rr[k+"_lo99"],rr[k+"_hi99"]=wilson(rr[k],n)
            out.append(rr)
    return out

def output(path,rows):
    with path.open("w",newline="") as f:
        writer=csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=4)
    parser.add_argument("--out",type=Path,default=HERE)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    records=[]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        for cell,width,share,delay,n in settings():
            work=((cell,width,share,delay,w) for w in range(n))
            batch=[r for rs in pool.map(world,work,chunksize=8) for r in rs]
            records.extend(batch)
            # Save completed cells to allow transparent reporting after interruptions.
            output(args.out/"worlds-partial.csv",records)
            print("cell",cell,width,share,delay,"completed",n,flush=True)
    output(args.out/"worlds.csv",records)
    output(args.out/"summary.csv",summarise(records))
    (args.out/"worlds-partial.csv").unlink()
    print("COMPLETE",len(records),"world-method rows")

if __name__=="__main__":
    main()
