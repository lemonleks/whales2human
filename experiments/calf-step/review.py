"""Reviewer's own count for T-2791, written from the text of plan.md (commit 81833a20d) without code of calf.py, check.py or after.py.
python3 -I review.py FOLDER [WORLDS] [SETS]      (numpy, scipy.io; about a minute, 1.4 GB)
Part A recomputes the planned counts, the vote and the published figures. Part B was chosen by the reviewer after the result was known."""
import itertools
import re
import sys
from datetime import datetime
import numpy as np
from scipy.io import loadmat

F, N = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 4999
SHIFTS = [5 * k for k in range(-60, 61)]  # tenths of a second
R = np.random.default_rng(2791)


def record(tag, start0=None):
    m = loadmat(f"{F}/{tag}_lunges.mat", squeeze_me=True)
    depth = np.load(f"{F}/depth/{tag}.npz")["p"]
    worn = np.nonzero(loadmat(f"{F}/{tag}_tagon.mat", squeeze_me=True)["tagon"])[0]
    start = m["starttime"] * 864000
    off = 0 if start0 is None else int(round(start - start0))
    idx = m["LungeI"].astype(int) - 1  # MATLAB counts from 1
    err = np.abs(depth[idx] - m["LungeDepth"]).max()  # does the mark sit on this depth record?
    dives, k = [], worn[0]
    shallow = np.nonzero(depth < 2.0)[0]
    shallow = shallow[(shallow >= worn[0]) & (shallow <= worn[-1])]
    for u, v in zip(shallow[:-1], shallow[1:]):
        if v - u > 1 and depth[u + 1:v].max() >= 5.0:
            dives.append((2 * (u + 1) + off, 2 * v + off))
    return dict(t=np.sort(2 * idx + off), d=dives, span=(2 * worn[0] + off, 2 * worn[-1] + off), err=err, start=start, deep=m["LungeDepth"], conf=m["LungeC"], end=2 * int(m["progressIndex"]) + off)


M = record("mn10_139a")
K = record("mn10_139b", M["start"])
lo, hi = max(M["span"][0], K["span"][0]), min(M["span"][1], K["span"][1])
for w in (M, K):
    w["t"] = w["t"][(w["t"] >= lo) & (w["t"] <= hi)]
    w["d"] = [q for q in w["d"] if q[0] >= lo and q[1] <= hi]
inside = lambda w, q: w["t"][(w["t"] >= q[0]) & (w["t"] <= q[1])]


def common(limit=300, least=3):
    c = sorted((abs(a[0] - b[0]), i, j) for i, a in enumerate(M["d"]) for j, b in enumerate(K["d"]) if abs(a[0] - b[0]) <= limit)
    ui, uj, out = set(), set(), []
    for _, i, j in c:
        if i not in ui and j not in uj:
            ui.add(i), uj.add(j), out.append((i, j))
    out.sort()
    rows = [(inside(M, M["d"][i]), inside(K, K["d"][j])) for i, j in out]
    return out, rows, [r for r in rows if min(len(r[0]), len(r[1])) >= least]


pairs, rows, used = common()
size = np.array([len(a) + len(b) - 4 for a, b in used])
print("A. AS PLANNED")
print("largest difference between the depth stored with a lunge and the depth record: %.6f and %.6f m" % (M["err"], K["err"]))
print("both tags on %.2f h | lunges %d and %d | dives %d and %d | common %d, both lunge %d, both 3 or more %d" % ((hi - lo) / 36000, len(M["t"]), len(K["t"]), len(M["d"]), len(K["d"]), len(pairs), sum(len(a) > 0 < len(b) for a, b in rows), len(used)))
print("inner lunges", sum(len(a) - 2 for a, _ in used), "+", sum(len(b) - 2 for _, b in used), "=", size.sum(), "| by dive", size.tolist())


def table(a, b, width=20):
    """Hits of one dive for many versions (rows of a and b) and all shifts."""
    g = np.abs((a[:, :, None] - b[:, None, :])[..., None] - np.array(SHIFTS, dtype=np.int32)) <= width
    return (g[:, 1:-1].any(2).sum(1) + g[:, :, 1:-1].any(1).sum(1)).astype(np.int16)  # version, shift


def world_order(ts):
    out = []
    for t in ts:
        p = np.tile(np.diff(t), (N, 1))
        out.append(np.concatenate([np.full((N, 1), t[0]), t[0] + np.cumsum(R.permuted(p, axis=1), 1)], 1))
    return out


def world_shape(ts):
    out = []
    for k, t in enumerate(ts):
        o = sorted((q for q in range(len(ts)) if q != k), key=lambda q: (abs(len(ts[q]) - len(t)), R.random()))[:10]
        v = []
        for q in o:
            s = (ts[q] - ts[q][0]) / (ts[q][-1] - ts[q][0])
            v.append(np.rint(t[0] + np.interp(np.linspace(0, len(s) - 1, len(t)), np.arange(len(s)), s) * (t[-1] - t[0])).astype(int))
        out.append(np.array(v)[R.integers(len(o), size=N)])
    return out


def split_vote(T, first):
    """Shift learned on the dives outside `first`, used in `first`, and the other way round. T: dive, version, shift."""
    n = len(T)
    a = np.array(sorted(first))
    b = np.array([k for k in range(n) if k not in set(first)])
    out = np.zeros(T.shape[:2], int)
    for use, learn in ((a, b), (b, a)):
        k = T[learn].sum(0).argmax(1)
        out[use] = np.take_along_axis(T[use], k[None, :, None], 2)[..., 0]
    return out


def left_one(T):
    out = np.zeros(T.shape[:2], int)
    s = T.sum(0)
    for d in range(len(T)):
        k = (s - T[d]).argmax(1)
        out[d] = np.take_along_axis(T[d], k[:, None], 1)[:, 0]
    return out


def near(T):
    c = T[:, :, 50:71]
    k = c.sum(0).argmax(1)
    return np.take_along_axis(c, k[None, :, None], 2)[..., 0]


A, B = [r[0] for r in used], [r[1] for r in used]
real = np.array([table(a[None], b[None]) for a, b in used])
null = {k: np.array([table(a, b) for a, b in zip(f(A), f(B))]) for k, f in (("order", world_order), ("shape", world_shape))}


def report(name, pick, show=True):
    r = pick(real)[:, 0]
    res = []
    for k in null:
        w = pick(null[k])
        c = w.sum(0)
        ch = w.mean(1)
        draw = R.integers(len(size), size=(4000, len(size)))
        b = (r[draw].sum(1) - ch[draw].sum(1)) / (size[draw].sum(1) - ch[draw].sum(1))
        res.append((k, c.mean() / size.sum(), (r.sum() - c.mean()) / (size.sum() - c.mean()), *np.percentile(b, [2.5, 97.5]), (1 + (c >= r.sum()).sum()) / (N + 1)))
    if show:
        print("%s: %d of %d hits, by dive %s" % (name, r.sum(), size.sum(), r.tolist()))
        for q in res:
            print("   %s: chance %.3f, beyond chance %+.3f (%+.3f to %+.3f), p %.4f" % q)
    return r.sum(), res


even = tuple(range(0, len(used), 2))
report("the vote, shift learned on every second dive", lambda T: split_vote(T, even))
report("second reading, best shift up to 5 s", near)
for h in (0, 1):
    s = real[1 - h::2].sum(0)[0]
    print("   learned for half %d: %.1f s with %d hits; next best %s" % (h, SHIFTS[int(s.argmax())] / 10, s.max(), [(SHIFTS[k] / 10, int(s[k])) for k in np.argsort(-s, kind="stable")[1:5]]))

calf = [(q[0], inside(K, q)) for q in K["d"] if len(inside(K, q))]
allk = np.concatenate([t for _, t in calf])


def close(t, w):
    return np.array([np.abs(M["t"] - x).min() <= w for x in t]).mean()


pub = [close(allk, 200), close(allk, 50)]
print("published measure: %.3f within 20 s, %.3f within 5 s of %d lunges in %d dives" % (*pub, len(allk), len(calf)))
G = np.sort(M["t"])


def fast(t):
    k = np.clip(np.searchsorted(G, t), 1, len(G) - 1)
    g = np.minimum(np.abs(t - G[k - 1]), np.abs(G[k] - t))
    return (g <= 200).mean(), (g <= 50).mean()


def line(name, w):
    w = np.array(w)
    print("   %s: mean %.3f and %.3f, middle 95%% %.3f to %.3f and %.3f to %.3f, p %.4f and %.4f" % (name, *w.mean(0), *np.percentile(w[:, 0], [2.5, 97.5]), *np.percentile(w[:, 1], [2.5, 97.5]), *[(1 + (w[:, i] >= pub[i] - 1e-9).sum()) / (len(w) + 1) for i in (0, 1)]))


one, both, late = [], [], 0
while len(both) < N:
    t = allk + int(R.uniform(1800, 18000)) * int(R.choice([-1, 1]))
    if t[0] >= G[0]:
        if len(one) < N:
            one.append(fast(t))
            late += t[-1] > G[-1]
        if t[-1] <= G[-1]:
            both.append(fast(t))
line("moved, only the beginning kept inside her feeding time (as in the program)", one)
print("      of these, end after her last lunge: %d of %d; her lunges run %.2f h, his first to last %.2f h, room before %.2f h and after %.2f h" % (late, N, (G[-1] - G[0]) / 36000, (allk[-1] - allk[0]) / 36000, (allk[0] - G[0]) / 36000, (G[-1] - allk[-1]) / 36000))
line("moved, both ends kept inside (as the plan says)", both)
n = [len(t) for _, t in calf]
w = []
for _ in range(N):
    v = []
    for k, (d, _) in enumerate(calf):
        o = sorted((q for q in range(len(calf)) if q != k), key=lambda q: (abs(n[q] - n[k]), R.random()))[:10]
        q = o[R.integers(10)]
        v.append(calf[q][1] - calf[q][0] + d)
    w.append(fast(np.concatenate(v)))
line("only the start of each dive kept", w)

print("\nB. CHOSEN BY THE REVIEWER, RESULT ALREADY KNOWN")
report("shift learned on the other eleven dives", left_one)
s = real.sum(0)[0]
print("all shifts, all dives, hits: " + ", ".join("%g s %d" % (SHIFTS[k] / 10, s[k]) for k in np.argsort(-s, kind="stable")[:8]))
splits = [q for q in itertools.combinations(range(len(used)), len(used) // 2) if 0 in q]
r = np.array([split_vote(real, q).sum() for q in splits])
sub = {k: null[k][:, :300] for k in null}
c = {k: np.array([split_vote(sub[k], q).sum(0) for q in splits]) for k in null}  # split, world
print("all %d ways to halve the dives: hits %d to %d, median %g; the planned halves gave %d" % (len(splits), r.min(), r.max(), np.median(r), split_vote(real, even).sum()))
for k in null:
    e = (r - c[k].mean(1)) / (size.sum() - c[k].mean(1))
    print("   %s: beyond chance median %+.3f, middle 80%% %+.3f to %+.3f; mean hits over all halvings %.2f, chance %.2f, p %.4f (300 worlds)" % (k, np.median(e), *np.percentile(e, [10, 90]), r.mean(), c[k].mean(), (1 + (c[k].mean(0) >= r.mean()).sum()) / 301))

u = [(M["d"][i], K["d"][j]) for i, j in pairs if min(len(inside(M, M["d"][i])), len(inside(K, K["d"][j]))) >= 3]
clock = lambda t: (M["start"] / 864000 % 1 * 24 + t / 36000) % 24
print("the twelve dives run from %.2f to %.2f h local time; the marking of the calf goes on to %.2f h, the mother's tag to %.2f h" % (clock(u[0][0][0]), clock(max(u[-1][0][1], u[-1][1][1])), clock(K["end"]), clock(M["span"][1])))
q = np.concatenate([np.nonzero((M["t"] >= a[0]) & (M["t"] <= a[1]))[0] for a, _ in u])
print("lunges of the mother in these dives %d: marked with less than full confidence %d, shallower than 10 m %d" % (len(q), (M["conf"][q] < 3).sum(), (M["deep"][q] < 10).sum()))
print("published shares as whole numbers of lunges, 84.26 35.19 60.19 79.63 53.70 52.78%:", {n: [round(x * n / 100, 2) for x in (84.26, 35.19, 60.19, 79.63, 53.70, 52.78)] for n in (108, 118)})

h = np.array([clock(t) for t in K["t"]])
print("lunges of the calf from 17:00 to 19:30: %d of %d; first %.2f h, last %.2f h" % (((h >= 17) & (h <= 19.5)).sum(), len(h), clock(K["t"][0]), clock(K["t"][-1])))


def sides(a, b):
    g = b[:, 1:-1, None] - a[:, None, :]
    return np.stack([((g > 0) & (g <= 200)).any(2).sum(1), ((g < 0) & (g >= -200)).any(2).sum(1)])


v = sum(sides(a[None], b[None]) for a, b in used)[:, 0]
print("inner lunges of the calf in the 20 s after one of hers %d, in the 20 s before one of hers %d" % tuple(v))
for k, f in (("order", world_order), ("shape", world_shape)):
    w = sum(sides(a, b) for a, b in zip(f(A), f(B)))
    print("   %s: chance %.1f, p %.4f | chance %.1f, p for as few %.4f" % (k, w[0].mean(), (1 + (w[0] >= v[0]).sum()) / (N + 1), w[1].mean(), (1 + (w[1] <= v[1]).sum()) / (N + 1)))

# Clocks: a pause between two sound files of a tag would make its clock jump against the samples. Chunks of data per file stand in for the length of the file.
for n, tag in (("a", "mn10_139a"), ("b", "mn10_139b")):
    log = open(f"{F}/mn139{n}log.txt", errors="replace").read()
    st = [datetime.strptime(x.strip(), "%a %b %d %H:%M:%S %Y") for x in re.findall(r"source 0x0030 with time: ([^\r\n]*)", log)]
    ch = np.array([int(x) for x in re.findall(r"Read (\d+) chunks", log)])
    rate = ch.sum() / (len(np.load(f"{F}/depth/{tag}.npz")["p"]) / 5)
    ahead = np.array([(t - st[0]).total_seconds() for t in st[1:]]) - np.cumsum(ch)[:-1] / rate
    print("tag %s: clock minus samples at the seams between files, s: %s" % (n, ", ".join("%s %+.1f" % (t.strftime("%H:%M"), x) for t, x in zip(st[1:], ahead))))

# Does the upper 95% limit hold what it promises? Both whales get the pattern of another of their own dives, then a part of the calf's inner lunges is tied to hers.
N, SETS = 199, int(sys.argv[3]) if len(sys.argv) > 3 else 200
print("made-up pairs, %d a row, %d worlds: part tied | mean share found | yes | no | undecided | upper limit below the mean share (should be about 2.5%%) | upper limit as low as the real one" % (SETS, N))
for tied in (0, .2, .3, .4, .5, .6):
    got = []
    for _ in range(SETS):
        keep, N = N, 1
        a, b = [x[0].copy() for x in world_shape(A)], [x[0].astype(float) for x in world_shape(B)]
        N = keep
        for x, y in zip(a, b):
            for i in range(1, len(y) - 1):
                if R.random() < tied:
                    y[i] = x[np.abs(x + 30 - y[i]).argmin()] + 30 + R.normal(0, 10)
        b = [np.sort(np.rint(y)).astype(int) for y in b]
        T = np.array([table(x[None], y[None]) for x, y in zip(a, b)])
        r, out = split_vote(T, even)[:, 0], []
        for f in (world_order, world_shape):
            W = split_vote(np.array([table(x, y) for x, y in zip(f(a), f(b))]), even)
            c, ch = W.sum(0), W.mean(1)
            draw = R.integers(len(size), size=(1000, len(size)))
            z = (r[draw].sum(1) - ch[draw].sum(1)) / (size[draw].sum(1) - ch[draw].sum(1))
            out.append(((r.sum() - c.mean()) / (size.sum() - c.mean()), np.percentile(z, 97.5), (1 + (c >= r.sum()).sum()) / (N + 1)))
        o = np.array(out)
        got.append((o[:, 0].min(), o[:, 1].max(), o[:, 0].min() >= .1 and o[:, 2].max() <= .01))
    g = np.array(got, float)
    yes = g[:, 2] == 1
    no = ~yes & (g[:, 1] < .41)
    print("   %.1f | %+.3f | %.3f | %.3f | %.3f | %.3f | %.3f" % (tied, g[:, 0].mean(), yes.mean(), no.mean(), (~yes & ~no).mean(), (g[:, 1] < g[:, 0].mean()).mean(), (g[:, 1] <= .151).mean()), flush=True)
