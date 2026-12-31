"""Direct replay. No import of run.py, its interval index or its probe."""
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
import sys

import numpy as np
from scipy.signal import sosfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import panel
from panel import VIEWS
import check
import links
sys.path.insert(0, str(HERE.parent/"wrong-day"))
import verify as previous


def numbers(row, names):
    return tuple(int(row[x]) for x in names)


def outside(marks, times):
    p, a, b, n = times
    i = np.flatnonzero(marks.t==a).item()
    same = (marks.u * marks.u[i]).sum(1) >= np.cos(np.pi/30)
    t = marks.t[same]
    return tuple(min((int(x) for x in offsets if 2400<=x<=38400), default=0)
                 for offsets in (p-t, t-n))


def replay_marks(out, dirs):
    cal = panel.calibrations()
    data = {}
    for j,(k,r) in enumerate(VIEWS.items(),1):
        x = panel.sound(k,dirs)[0]
        obs = links.detect(x,cal[k[-3:]],int(r["origin"]))
        cached, trains = panel.marks(out,k)
        assert all(np.array_equal(a,b) for a,b in zip(obs,cached))
        rebuilt = list(previous.trains(obs.t,obs.u,172*16000))
        assert rebuilt == list(map(tuple,trains))
        data[k] = obs, trains
        if j%64==0:
            print("recomputed",j,"views",flush=True)
    return data


def detect_pulse(x, y, d, origin, f, q):
    a, b = [int(np.flatnonzero(d.t==v).item()) for v in f[1:3]]
    lag = -(d.v[a]+d.v[b])*16000/3000
    ok, offset = check.inspect(x, y, q-origin, np.array([sum(lag*t) for t in links.lander.VERT]))
    return ok,q+offset


def confirm_options(t, seeds, data, rows, inspect):
    date = VIEWS[t]["date"]
    d = data[t][0]
    for group in "CB":
        bank = [(w,s) for w,(d2,seqs) in data.items() if w[0]==group and w[-3:]!=t[-3:]
                and VIEWS[w]["date"]!=date for s in seqs]
        pool = (np.array([s for _,s in bank]), [w for w,_ in bank]) if bank else ()
        for (visible,peak),choices in seeds.items():
            _,idx,real,seq,f = min(choices)
            p,a,b,n = f
            axis = d.u[d.t==a][0]
            local = d.t[(d.u*axis).sum(1) >= np.cos(np.pi/30)]
            hits = previous.other_times(pool, f, local)
            timed = [v for v in hits if abs(round(v[-1])-peak)<=64]
            found = [v for v in timed if visible or inspect(f,round(v[-1]))==(1,peak)]
            queries = rows.pop((idx,group))
            assert all(numbers(r,["offers","timed","exact"])==(len(hits),len(timed),len(found))
                       for r in queries)
            if not found:
                assert len(queries)==1 and queries[0]["choice"]=="none"
                continue
            chosen = min(found, key=lambda v:(v[1],v[2]))
            best = min(found)
            expected = {"both":best} if best==chosen else {"first":chosen,"nearest":best}
            assert len(queries) == len(expected)
            for row in queries:
                _, w, _, train, center = expected.pop(row["choice"])
                assert row["w"]==w and numbers(row,"PAMBN")==train and int(row["q"])==round(center)
                for k,dev,s in (("t",t,f),("s",real,seq),("d",w,train)):
                    flanks = s if k=="t" else s[:2]+s[3:]
                    assert outside(data[dev][0],flanks)==numbers(row,[k+"_left",k+"_right"])


def confirm_target(t, dirs, data, flow, records, rows):
    date = VIEWS[t]["date"]
    d = data[t][0]
    totals = defaultdict(Counter)
    seen = set()
    seeds = defaultdict(list)
    origin = int(VIEWS[t]["origin"])
    raw = y = None

    def inspect(f,q):
        nonlocal raw, y
        if y is None:
            raw = panel.sound(t,dirs)[0]
            y = sosfilt(links.lander.SOS,raw,axis=1).astype("f4").astype(float)
        return detect_pulse(raw,y,d,origin,f,q)

    for w in sorted(data):
        other = VIEWS[w]["date"]
        same = other==date
        if w[0]!="C" or w[-3:]==t[-3:] or (same and w[:-3]!=t[:-3]):
            continue
        seqs = data[w][1]
        candidates, kept = links.link(seqs,d)
        count = totals[other]
        count.update(files=1,trains=len(seqs),trials=candidates,unique=len(kept))
        for s, edges, i, j in kept:
            f = tuple(map(int,edges))
            P,A,M,B,N = seq = tuple(map(int,s))
            p,a,b,n = f
            key = same,a,b
            if key in seen:
                count["repeat"]+=1
                continue
            seen.add(key)
            interior = links.classify(d,i,j)
            if len(interior)>1:
                count["crowded"]+=1
                continue
            count["visible" if len(interior) else "gaps"]+=1
            m = int(interior[0]) if len(interior) else 0
            q = round(Fraction(a*(B-M)+b*(M-A),B-A))
            hit, peak = (int(abs(q-m)<=64),m) if m else inspect(f,q)
            row = records.pop((t,w,a,b))
            assert numbers(row,"PAMBNpabn")==seq+f
            assert numbers(row,["m","q","sample","hit"])==(m,q,peak,hit)
            if same and hit:
                seeds[bool(m),peak].append(((a,b),row["id"],w,seq,f))
    for date, counts in totals.items():
        row = flow.pop((t,date))
        assert all(int(row[k])==counts[k] for k in row if k not in ("t","wday"))
    confirm_options(t,seeds,data,rows,inspect)


def main(out,dirs):
    def keyed(file,key):
        lines = panel.rows(out/(file+".csv"))
        values = {key(r):r for r in lines}
        assert len(lines)==len(values)
        return values
    flow = keyed("flow",lambda r:(r["t"],r["wday"]))
    records = keyed("links",lambda r:(r["t"],r["w"],int(r["a"]),int(r["b"])))
    assert len(set(r["id"] for r in records.values()))==len(records)
    rows = defaultdict(list)
    for r in panel.rows(out/"pairs.csv"):
        rows[r["id"],r["bank"]].append(r)
    data = replay_marks(out,dirs)
    for i,t in enumerate([t for t in data if t[0]=="C"],1):
        confirm_target(t,dirs,data,flow,records,rows)
        if i%16==0:
            print("verified",i,"targets",flush=True)
    assert not (flow or records or rows)
    print("All marks, clocks, pulse decisions, alternatives and outside intervals agree.")


if __name__=="__main__":
    main(*panel.options(sys.argv))
