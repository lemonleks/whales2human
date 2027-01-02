"""Synthetic controls and alternative recount of the published summaries."""
import csv
from collections import Counter
from itertools import combinations
from pathlib import Path
from statistics import median
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from tag_sync import S, regular, matches, estimate, compare, band


def controls():
    rng = random.Random(5533)
    trains = []
    for i in range(10):
        first = (60*i+20)*S
        marks = [first]
        for _ in range(7):
            marks.append(marks[-1]+rng.randint(300000,900000))
        trains.append(tuple(marks))

    def test(shifts, reverse=False):
        left = [t for row in trains for t in row]
        right = [t-d for row,d in zip(trains,shifts) for t in row]
        if reverse:
            right = [-t for t in right]
        pair = {"A":list(regular(left)), "B":list(regular(right))}
        return estimate(matches(pair).get(("A","B"),[]))

    pos = test([17*S]*10)
    assert pos["n"] == 10 and pos["delta_s"] == 17
    assert compare(pos,pos,17-3600) == "hour_error"
    assert compare(pos,pos,17) == "consistent"
    assert test([17*S]*5+[29*S]*5)["status"] == "competing"
    assert test([17*S]*10,True)["status"] == "no_match"
    assert not list(regular(trains[0],[(trains[0][3],trains[0][3])]))
    duplicate = [trains[0],tuple(t+60*S for t in trains[0])]
    assert not matches({"A":trains[:1],"B":duplicate})["A","B"]
    for _ in range(200):
        series = sorted((rng.randrange(10*S),i) for i in range(rng.randrange(1,80)))
        exhaustive = [[p for p in series if left <= p[0] <= left+S] for left,_ in series]
        assert band(series) == max(exhaustive,key=len)
    print("Synthetic controls passed, including jump, repeated motif and 200 lag-band trials.")


def tables():
    with (HERE/"results/pairs.csv").open() as f:
        rows = list(csv.DictReader(f))
    tags = sorted(set(r[t] for r in rows for t in ("A","B")))
    assert [(r["A"],r["B"]) for r in rows] == list(combinations(tags,2))
    print("Pairs",len(rows),Counter(r["status"] for r in rows))
    for r in rows:
        if r["A"][:-1] != r["B"][:-1]:
            assert r["status"] == "insufficient"
    for filename in ("audio","swap"):
        with (HERE/"results"/(filename+".csv")).open() as f:
            audio = list(csv.DictReader(f))
        assert len({(r["A"],r["B"],r["reversed"]) for r in audio}) == 128
        passed = [(r["A"],r["B"],r["reversed"]) for r in audio if r["status"]=="candidate"]
        assert passed == [("15","19","0"),("16","21","0")]
        print(filename,passed)


def recount(root):
    # Rebuild the 090a/b coda lag by exhaustive pair comparison, without the index.
    from replay import codas, HASHES
    from hashlib import file_digest
    with (root/"retag.csv").open("rb") as f:
        assert file_digest(f,"sha256").hexdigest() == HASHES["retag.csv"]
    c = codas(root/"retag.csv")[1]
    aa, bb = c["sw15_090a"],c["sw15_090b"]
    edges = {}
    for x in aa:
        for y in bb:
            if len(x)==len(y):
                diffs = [p-q for p,q in zip(x,y)]
                if max(diffs)-min(diffs)<=4000:
                    edges[x,y]=median(diffs)
    ac,bc = Counter(x for x,y in edges),Counter(y for x,y in edges)
    accepted = []
    for x,y in sorted(edges,key=lambda k:(k[0][0],k[1][0])):
        if ac[x]!=1 or bc[y]!=1:
            continue
        if all((x[-1]<p[0] or x[0]>p[-1]) and (y[-1]<q[0] or y[0]>q[-1]) for p,q in accepted):
            accepted.append((x,y))
    ds = sorted(edges[k] for k in accepted)
    best = max(([d for d in ds if start<=d<=start+S] for start in ds),key=len)
    assert len(best)==162 and median(best)/S==1449.752882
    print("Exhaustive coda recount",len(best),median(best)/S)

    import numpy as np
    from audio import peaks
    manifest = {n:h for h,n in (l.split() for l in (HERE/"audio.sha256").read_text().splitlines())}
    def load(stem):
        with (root/stem).open("rb") as f:
            assert file_digest(f,"sha256").hexdigest()==manifest[stem]
        return peaks(root/stem)[0]
    for i,j in ((15,19),(16,21)):
        a,b = load(f"sw140a_Coda_{i}.flac"),load(f"sw140b_Coda_{j}.flac")
        for parity,filename in enumerate(("audio","swap")):
            with (HERE/"results"/(filename+".csv")).open() as f:
                saved = next(r for r in csv.DictReader(f) if (r["A"],r["B"],r["reversed"])==(str(i),str(j),"0"))
            fit = (a//5000)%2==parity
            diffs = np.sort((a[fit,None]-b).ravel())
            counts = np.searchsorted(diffs,diffs+10,side="right")-np.arange(len(diffs))
            k = counts.argmax()
            # Earliest window ending on a mark and containing the maximum count.
            lag = int(diffs[k+counts[k]-1]-5)
            residual = np.min(abs(a[~fit,None]-b-lag),axis=1)
            assert lag==int(saved["lag_ms"]) and counts[k]==int(saved["fit"])
            assert (residual<=5).sum()==int(saved["test"])
            print("Sorted-lag scan",i,j,filename,lag,int(counts[k]),int((residual<=5).sum()))


if __name__=="__main__":
    if not __debug__:
        sys.exit("Run without -O to enable assertions")
    controls()
    tables()
    if len(sys.argv)>1:
        recount(Path(sys.argv[1]))
