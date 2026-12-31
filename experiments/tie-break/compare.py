"""Hold a visible mark (or a waveform peak) fixed before searching either rival pool."""
from fractions import Fraction
from pathlib import Path
import sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rebuild import VIEWS, digest, folder, links, manifest, pulse, save, track

FLOW = "t w trains candidates unique duplicate crowded visible gaps"
LINK = "id t w P A M B N p a b n m q sample hit max_excess_m"
PAIR = ("id pool offers timed exact choice rival P A M B N q "
        "t_before t_after s_before s_after d_before d_after")


def project(s, f):
    _, A, M, B, _ = s
    _, a, b, _ = f
    return round(a+Fraction((b-a)*(M-A), B-A))


def outside(d, f):
    p, a, b, n = f
    i = d.t.searchsorted(a)
    assert d.t[i] == a
    earlier = d.near(i, p-38400, p-2400)
    later = d.near(i, n+2400, n+38400)
    return (p-int(d.t[earlier[-1]]) if len(earlier) else 0,
            int(d.t[later[0]])-n if len(later) else 0)


def excess(x, y, s, f, m):
    def loc(x, t):
        i, j = divmod(t, 16000)
        assert 0 <= i < 239
        return x[:,i]+(x[:,i+1]-x[:,i])*(j/16000)
    p,a,b,n = f
    return max(1468*abs(i-j)/16000 - np.linalg.norm(loc(x,i)-loc(y,j))
               for i,j in zip(s,(p,a,m,b,n),strict=True))


def offsets(s):
    P,A,_,B,N = s
    return P-A, B-A, N-A


class Index:
    def __init__(self, keys, trains):
        self.rows = [(k,s) for k in keys for s in trains[k]]
        pts = np.array([offsets(s) for _,s in self.rows], dtype=int).reshape(-1,3)
        self.tree = cKDTree(pts)

    def rivals(self, target, marks, f):
        p,a,b,n = f
        ix = marks.t.searchsorted(a)
        for i in self.tree.query_ball_point([p-a,b-a,n-a], r=96, p=np.inf):
            k,s = self.rows[i]
            if VIEWS[k]["date"] == VIEWS[target]["date"]:
                continue
            centers = [a+z for z in offsets(s)]
            # The index guarantees that each fixed target mark is in range.
            if all(len(marks.near(ix,t-96,t+96))==1 for t in centers):
                yield k, s, sum(abs(j-i) for i,j in zip((p,b,n),centers,strict=True))


def find(row, pool, bank, data, inspect):
    idx,t,w,*_ = row
    s, f = row[3:8], row[8:12]
    m, _, sample = row[12:15]
    offers = timed = 0
    hits = []
    for k, other, distance in bank.rivals(t, data[t], f):
        offers += 1
        q = project(other, f)
        if abs(q-sample) > 64:
            continue
        timed += 1
        if m==0 and inspect(q) != (1,sample):
            continue
        hits.append((distance,k,other,q))
    head = idx,pool,offers,timed,len(hits)
    if not hits:
        yield head+("none",)+("",)*13
        return
    first = min(hits, key=lambda x:(x[1],x[2][1]))
    closest = min(hits, key=lambda x:(x[0],x[1],x[2][1]))
    choices = [("both",first)] if first==closest else [("first",first),("closest",closest)]
    t_out = outside(data[t], f)
    s_out = outside(data[w], s[:2]+s[3:])
    for choice, (_,k,other,q) in choices:
        d_out = outside(data[k], other[:2]+other[3:])
        yield head+(choice,k)+other+(q,)+t_out+s_out+d_out


def waveform(probe, d, f, q):
    i,j = d.t.searchsorted(f[1:3])
    ok, off = probe.score(q,(d.v[i]+d.v[j])/2)[:2]
    return ok, q+off


def run(out):
    traces, receipts = manifest("tracks.csv"), manifest("audio.csv")
    data, tracks, trains = {}, {}, {}
    for k in VIEWS:
        with np.load(out/(k+".npz"),allow_pickle=False) as f:
            assert str(f["wave"]) == receipts[k]["wave"]
            d = pulse.Marks(f["t"],f["u"],f["v"])
        data[k] = d
        if k[0]=="T":
            tracks[k] = track(out,k,traces[k])
        seq = pulse.trains if k[0]=="T" else links.trains
        trains[k] = [tuple(map(int,s)) for s in seq(d)]
    banks = {dev:Index([k for k,r in VIEWS.items() if r["device"]==dev],trains)
             for dev in ("705","A","B","C","D")}
    flows, table, pairs = [], [], []
    for t,xyz in tracks.items():
        d = data[t]
        probe, seen, seeds = None, set(), {}
        for w in sorted(k for k in tracks if k[:3]==t[:3] and k!=t):
            dup = crowd = vis = gaps = 0
            count, unique, _ = pulse.link([np.array(s) for s in trains[w]],d)
            for s, f, i, j in unique:
                s, f = tuple(map(int,s)), tuple(map(int,f))
                if f[1:3] in seen:
                    dup += 1
                    continue
                seen.add(f[1:3])
                mid = pulse.classify(d,i,j)
                if len(mid)>1:
                    crowd += 1
                    continue
                q = project(s,f)
                if len(mid):
                    vis += 1
                    m = sample = int(mid[0])
                    hit = int(abs(m-q)<=64)
                else:
                    gaps += 1
                    m = 0
                    if probe is None:
                        wave = np.load(out/(t+".npy"),allow_pickle=False)
                        assert digest(wave)==receipts[t]["wave"]
                        probe = pulse.Probe(wave)
                    hit, sample = waveform(probe,d,f,q)
                x = excess(tracks[w], xyz, s, f, sample)
                row = (len(table)+1,t,w)+s+f+(m,q,sample,hit,round(float(x),6))
                table.append(row)
                token = (bool(m),sample)
                if hit and (token not in seeds or f[1:3] < seeds[token][9:11]):
                    seeds[token] = row
            flows.append((t,w,len(trains[w]),count,len(unique),dup,crowd,vis,gaps))
        for row in sorted(seeds.values()):
            w = row[2]
            def inspect(q):
                return waveform(probe,d,row[8:12],q)
            for pool,bank in (("ocean",banks["705"]),("buoy",banks[w[-1]])):
                pairs.extend(find(row,pool,bank,data,inspect))
    assert all(len(r)==len(PAIR.split()) for r in pairs)
    for name,fields,rows in (("flow",FLOW,flows),("links",LINK,table),("pairs",PAIR,pairs)):
        save(out/(name+".csv"),fields,rows)
        print(name,len(rows))


if __name__=="__main__":
    run(folder())
