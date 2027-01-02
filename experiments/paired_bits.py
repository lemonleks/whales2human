"""Held-date cross entropy in bits. Run with retagged.csv and S06 folder."""
import sys
import math
from collections import Counter, defaultdict
from functools import lru_cache
from statistics import mean
from pathlib import Path
import numpy as np
from scipy.io import loadmat
from two_listeners import load, inventory, offset, ALIGN, check


def candidates(table):
    pairs, _, _ = inventory(load(table), False)
    groups = defaultdict(list)
    for x, y in pairs:
        groups[x.rec, y.rec].append((x, y))
    last = {}
    for x, y in sorted(pairs, key=lambda p: (p[0].day, p[0].onset)):
        delta = offset(x, y, groups[x.rec, y.rec])
        if delta is None or abs(x.onset - y.onset - delta) > ALIGN:
            continue
        if all(r.onset - last.get(r.tag, -8) >= 8 for r in (x, y)):
            last[x.tag], last[y.tag] = x.onset, y.onset
            yield x, y


@lru_cache(None)
def sensor(path):
    pins = Path(__file__).with_name('paired-bits.sha256')
    hashes = {line.split()[1]: line.split()[0] for line in pins.read_text().splitlines()}
    check(path, hashes[path.name])
    mat = loadmat(path, variable_names=['p', 'fs'], squeeze_me=True)
    assert mat['fs'] == 10
    return mat['p'].astype(float)


def states(mark, folder):
    tag = mark.tag[2:]
    trace = sensor(folder / f'sw{mark.day[2:4]}_{tag}prh10.mat')
    stop = min(len(trace), 10*{'119a':33470,'119b':31620,'090b':32485}.get(tag, 999999))
    gap = 10*{'091a':6432, '078c':16346}.get(tag, -1)
    t = math.ceil(10*mark.onset)
    if t<160 or t+160>stop-300 or t-160 <= gap < t+160:
        return None
    if not np.isfinite(trace[t-160:t+160]).all():
        return None
    def bit(i):
        return int(math.fsum(trace[i+10:i+20]) > math.fsum(trace[i:i+10]))
    return [[bit(t+10*(shift+start)) for start in [-4,-2,2]] for shift in (-12,0,12)]


def rows(table, folder):
    for x,y in candidates(table):
        left,right = states(x,folder),states(y,folder)
        if left is None or right is None:
            print('excluded',x.line,y.line)
            continue
        for j,(a,b) in enumerate(zip(left,right)):
            yield x.day,x.line,y.line,j==1,tuple(2*i+k for i,k in zip(a,b))


def evaluate(data, run, verbose=False):
    gains=[]
    for d in sorted({r[0] for r in data}):
        counts = defaultdict(Counter)
        for day,_,_,cue,seq in data:
            if day != d:
                x,y = seq[run:run+2]
                for group in (None,cue):
                    counts[x,group][y] += 1
        values = {True:[],False:[]}
        misses = []
        for day,i,j,cue,seq in data:
            if day != d:
                continue
            x,y = seq[run:run+2]
            base,extra = counts[x,None],counts[x,cue]
            def bits(c):
                return math.log2((c.total()+2)/(c[y]+.5))
            values[cue].append((bits(base),bits(extra),1 if x==y else math.log2(6),
                                int(not extra),int(not base)))
            if cue:
                misses.append((bits(extra)-bits(base),i,j,x,y,dict(base),dict(extra)))
        a,b = (np.array(values[c]) for c in (True,False))
        v = (a.mean(axis=0)+b.mean(axis=0))/2
        gains.append([*v[:3],v[0]-v[1],a[:,1].mean(),b[:,1].mean()])
        if verbose:
            print(d,len(a),np.round(gains[-1],6),'unseen aug/base',
                  (a.sum(axis=0)+b.sum(axis=0))[3:],'largest cue cost',max(misses))
    return np.mean(gains,axis=0)


if __name__ == '__main__':
    data = list(rows(Path(sys.argv[1]),Path(sys.argv[2])))
    days = sorted({r[0] for r in data})
    assert len(days)>=3
    for run in (1,0):
        print('post' if run else 'pre', 'base, augmented, persistence, gain, cue, reference')
        print('all',evaluate(data,run,True))
        for d in days:
            print('omit',d,evaluate([r for r in data if r[0]!=d],run))
    # Post hoc: do measured blocks share any samples with a cue's blocks?
    stamps = defaultdict(list)
    for a,b in candidates(Path(sys.argv[1])):
        stamps[a.day].append((math.ceil(a.onset*10),math.ceil(b.onset*10)))
    def overlap(x, y, lag):
        return all(min(abs(a+lag-b+k) for k in (-40,0,40)) < 20 for a,b in zip(x,y))
    for day, samples in stamps.items():
        print('shared controls',day,sum(any(overlap(x,y,j) for y in samples)
              for x in samples for j in (-120,120)))
