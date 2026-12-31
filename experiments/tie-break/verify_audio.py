"""Independent recount from 16 kHz waveforms and locations, using the earlier audit tools."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np
from scipy.signal import sosfilt

sys.path.insert(0,str(Path(__file__).resolve().parent))
from rebuild import VIEWS, E, CAL, flac, folder, links, pulse, manifest, track, digest, blake

sys.path.insert(0,str(E/"wrong-day"))
import verify
# Use only the independently written time-line routines from T-4968.
verify.MANIFEST = {k:dict(v,window=k[:3]) for k,v in VIEWS.items()}


def load(out, key, receipts):
    if key.startswith("T"):
        raw = np.load(out/(key+".npy"), allow_pickle=False)
    else:
        raw, h, pcm = blake(out/(key+".clip"), VIEWS[key]["file"])
        assert h==receipts[key]["header"] and pcm==receipts[key]["raw"]
    assert digest(raw) == receipts[key]["wave"]
    return raw


def redetect(out, receipts):
    result, trains = {}, {}
    for k in VIEWS:
        raw = load(out,k,receipts)
        m = links.detect(raw, pulse.CAL if k[0]=="T" else CAL, 0)
        with np.load(out/(k+".npz"),allow_pickle=False) as f:
            assert all(np.array_equal(f[a],v) for a,v in zip("tuv",m))
        result[k] = m
        end = 232 if k.startswith("T") else 172
        trains[k] = list(verify.trains(m.t,m.u,end*16000))
    return result, trains


def local(marks, anchor):
    i = np.flatnonzero(marks.t==anchor).item()
    lo,hi = marks.t.searchsorted([anchor-60000,anchor+97000])
    same = (marks.u[lo:hi]*marks.u[i]).sum(axis=1)>=verify.CUTOFF
    return marks.t[lo:hi][same]


def outside(marks, f):
    p,a,_,n = f
    times = local(marks,a)
    return tuple(min((int(d) for d in delays if 2400 <= d <= 38400),default=0)
                 for delays in (p-times,times-n))


def bank(seq):
    return (np.array([s for w,s in seq]),[w for w,s in seq]) if seq else ()


def rivals(rows,src,t,s,f,m,sample,probe,marks):
    values = verify.other_times(src, f, local(marks[t],f[1]))
    timed = [r for r in values if abs(round(r[4])-sample)<=64]
    good = []
    for dist,k,A,seq,pred in timed:
        q = round(pred)
        if m==0 and probe(q)!=(1,sample-q):
            continue
        good.append((dist,k,A,seq,q))
    assert rows
    for r in rows:
        assert [int(r[j]) for j in ("offers","timed","exact")]==list(map(len,(values,timed,good)))
    if not good:
        assert len(rows)==1 and rows[0]["choice"]=="none" and not rows[0]["rival"]
        return
    first = min(good,key=lambda x:x[1:3])
    closest = min(good)
    assert len(rows)==1+int(first!=closest)
    expected = {"both":first} if first==closest else {"first":first,"closest":closest}
    for r in rows:
        dist,k,A,seq,q = expected.pop(r["choice"])
        assert (k,q,seq)==(r["rival"],int(r["q"]),tuple(int(r[j]) for j in "PAMBN"))
        for letter, dev, flank in (("t",t,f),("s",s[0],s[1][:2]+s[1][3:]),("d",k,seq[:2]+seq[3:])):
            assert outside(marks[dev],flank)==tuple(int(r[letter+"_"+edge]) for edge in ("before","after"))
    assert not expected


def check(out,base):
    receipts = manifest("audio.csv")
    marks,trains = redetect(out,receipts)
    xyz = {k:track(out,k,r) for k,r in manifest("tracks.csv").items()}
    flows = {(r["t"],r["w"]):r for r in flac.rows(base/"flow.csv")}
    links0 = flac.rows(base/"links.csv")
    saved = {(r["t"],r["w"],int(r["a"]),int(r["b"])):r for r in links0}
    assert len(saved)==len(links0)
    saved_pairs = defaultdict(list)
    for r in flac.rows(base/"pairs.csv"):
        saved_pairs[r["id"],r["pool"]].append(r)
    ocean = bank([(w,s) for w in VIEWS if w[0]=="F" for s in trains[w]])

    def point(k,s):
        return np.array([np.interp(s, np.arange(240)*16000, dim) for dim in xyz[k]])

    for t in xyz:
        m = marks[t]
        peers = {k:trains[k] for k in xyz if k[:3]==t[:3] and k!=t}
        offers,_ = verify.candidates(t,peers,m)
        repeated, kept = set(), {}
        y = None
        for w in sorted(peers):
            rows = offers[w]
            cnt = Counter(trains=len(peers[w]), candidates=len(rows))
            by_m = Counter(s[2] for s,f,mid in rows)
            by_ab = Counter(f[1:3] for s,f,mid in rows)
            for s, f, mid in rows:
                if by_m[s[2]]!=1 or by_ab[f[1:3]]!=1:
                    continue
                cnt["unique"]+=1
                if f[1:3] in repeated:
                    cnt["duplicate"]+=1
                    continue
                repeated.add(f[1:3])
                if len(mid)>1:
                    cnt["crowded"]+=1
                    continue
                cnt["visible" if len(mid) else "gaps"]+=1
                r = saved.pop((t,w,*f[1:3]))
                assert tuple(int(r[j]) for j in "PAMBNpabn")==s+f
                q = verify.controls(s,f)[0][0]
                probe = None
                if len(mid):
                    middle = sample = int(mid[0])
                    hit = int(abs(sample-q)<=64)
                else:
                    if y is None:
                        raw = load(out,t,receipts)
                        y = sosfilt(links.lander.SOS,raw,axis=1).astype("f4").astype(float)
                    probe,_ = verify.waveform(raw,y,m,f,0)
                    middle = 0
                    hit,off = probe(q)
                    sample = q+off
                assert tuple(int(r[j]) for j in ("m","q","sample","hit"))==(middle,q,sample,hit)
                err = max(abs(a-b)*1468/16000 - np.linalg.norm(point(w,a)-point(t,b))
                          for a,b in zip(s,(*f[:2],sample,*f[2:])))
                assert abs(err-float(r["max_excess_m"]))<=0.00000051
                if hit:
                    key = bool(middle),sample
                    if key not in kept or f[1:3]<kept[key][0][1:3]:
                        kept[key]=(f,r["id"],(w,s),middle,sample,probe)
            flow = flows.pop((t,w))
            assert all(cnt[k]==int(flow[k]) for k in list(flow)[2:])
        for f,idx,s,middle,sample,probe in kept.values():
            alt = bank([(w,z) for w in xyz if w[-1]==s[0][-1] and
                        VIEWS[w]["date"]!=VIEWS[t]["date"] for z in trains[w]])
            for pool,src in (("ocean",ocean),("buoy",alt)):
                rivals(saved_pairs.pop((idx,pool)),src,t,s,f,middle,sample,probe,marks)
    assert not saved and not flows and not saved_pairs
    print("Verified every detection table, link, peak, track bound and rival choice.")


if __name__ == "__main__":
    check(folder(),Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).resolve().parent)
