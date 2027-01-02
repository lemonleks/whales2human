"""Additional replay of the 120-minute mask experiment on recorded attempts."""
from collections import Counter
import contextlib
import io
import itertools
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import field


def tiles(tags):
    # All pairs in a block share a UTC grid. Keep only complete 120-minute
    # tiles, anchored at the first whole UTC minute after common coverage starts.
    records, group = [], []
    for a, b in itertools.combinations(tags, 2):
        if field.GROUP[a] != field.GROUP[b]:
            continue
        x, y = tags[a], tags[b]
        M = field.M
        start = ((max(x.t[0], y.t[0])+M-1)//M)*M
        all_t = np.arange(start, min(x.t[-1], y.t[-1])+M, M)
        times = all_t[x.at(all_t, "base")[0] & y.at(all_t, "base")[0]]
        for run in np.split(times, np.flatnonzero(np.diff(times) != M)+1):
            for i in range(0, len(run)-119, 120):
                t = run[i:i+120]
                assert t[-1]-t[0] == 119*M
                records.append([x.buzz(t), y.buzz(t)])
                group.append(field.GROUP[a])
    return np.array(records), np.repeat(group, 2)


def masks(r, m, mode):
    if mode == "scattered":
        return np.argsort(np.argsort(r, axis=2), axis=2) >= m
    k = (r[:,:,0]*(121-m)).astype(int)
    if mode == "common":
        k[:,1] = k[:,0]
    v = np.arange(120) - k[:,:,None]
    return (v < 0) | (v >= m)


def windows(x):
    b = x.reshape(-1, 120)
    a = x[:,::-1].reshape(-1, 120)
    return b[:,:117], b[:,1:118], a[:,1:118], b[:,2:119]


def verify(data, keep, groups):
    """Literal nested loops at representative masks, independent of matrix scoring."""
    records = []
    for (a, b), (ok_a, ok_b) in zip(data, keep):
        for x,y,u,v in [(b,a,ok_b,ok_a), (a,b,ok_a,ok_b)]:
            records.append([(2*y[t-1]+y[t], x[t], y[t+1]) for t in range(1,118)
                            if u[t] and all(v[t-1:t+2])])
    scores = []
    for g in np.unique(groups):
        counts = Counter(t for i,rec in enumerate(records) if groups[i] != g for t in rec)
        means = []
        for i,rec in enumerate(records):
            if groups[i] != g or not rec:
                continue
            gain = []
            for h,x,y in rec:
                ns = [counts[h,j,0]+counts[h,j,1] for j in [0,1]]
                p = (1+counts[h,0,1]+counts[h,1,1])/(2+sum(ns))
                q = p if min(ns)<5 else (1+counts[h,x,1])/(2+ns[x])
                gain.append((p-y)**2 - (q-y)**2)
            means.append(np.mean(gain))
        if means:
            scores.append(np.mean(means))
    return np.mean(scores) if len(scores) >= 2 else np.nan


def replay(data, groups, mask, audit=False):
    prev, now, partner, target = windows(data)
    valid = np.logical_and.reduce(windows(mask))
    ix = 4*prev+2*now+partner
    out = []
    fallback = 0
    for g in np.unique(groups):
        train = (groups[:,None] != g) & valid
        test = (groups[:,None] == g) & valid
        if not test.any() or not train.any():
            continue
        cells = ix[train]
        n = np.bincount(cells, minlength=8).reshape(4,2)
        r = np.bincount(cells, weights=target[train], minlength=8).reshape(4,2)
        p = (1+r.sum(1))/(2+n.sum(1))
        q = (1+r)/(2+n)
        low = n.min(1)<5
        q[low] = p[low,None]
        rec = np.where(test)[0]
        cell = ix[test]
        y = target[test]
        fallback += low[cell//2].sum()
        change = (p[cell//2]-y)**2 - (q.ravel()[cell]-y)**2
        counts = np.bincount(rec)
        take = counts > 0
        out.append(np.mean(np.bincount(rec, weights=change)[take]/counts[take]))
    gain = np.mean(out) if out else np.nan
    if audit:
        np.testing.assert_allclose(gain, verify(data, mask, groups), atol=1e-14, rtol=0)
    return gain, valid.sum(), len(out), fallback


def run(tags):
    data, groups = tiles(tags)
    print("tiles by block", np.bincount(groups, minlength=7)//2)
    print("complete gain, rows, blocks, fallback",
          *replay(data, groups, np.ones_like(data, bool), True))
    print("lost mode scored mean_rows mean_blocks full_support fallback_fraction p05 p50 p95 positive")
    for m in [12,30,60,90]:
        for mode in ["scattered","separate","common"]:
            results = []
            for rep in range(200, 400):
                r = np.random.default_rng([5551,193,rep]).random(data.shape)
                keep = masks(r, m, mode)
                assert (keep.sum(2) == 120-m).all()
                results.append(replay(data, groups, keep, rep in (200,399)))
            g,n,k,f = np.asarray(results).T
            valid = np.isfinite(g)
            print(m, mode, valid.sum(), "%.2f" % n.mean(), "%.3f" % k.mean(),
                  int((k == len(set(groups))).sum()), "%.6f" % (f.sum()/n[valid].sum()),
                  *("%.9f" % v for v in np.percentile(g[valid], [5,50,95])), (g>0).sum())


if __name__ == "__main__":
    with contextlib.redirect_stdout(io.StringIO()):
        tags = field.inputs(Path(sys.argv[1]))
    run(tags)
