"""Reviewer's planted faults for part 2. Uses cross.py for the tracks, the made-up worlds and the rule; the faults are new.
usage: python3 -I review_attack.py BRYDES_CSV BOINGS_CSV RUNS"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import cross as c


def nearest_fault(P, l, n, rng, shape, share, km, heard, need=8, first=0, slow=True):
    """A call is caught only by the `heard` recorders nearest to the caller, and is lost if fewer than `need` of them still have it.
    Each recorder misses a listener's call by the time since the neighbour's call reached THAT recorder (from `first` s on, 5 s steps)."""
    X = 5 * len(shape)
    call, row, s = c.couples(P, l, n, -60, X + 60, km, slow)
    f, g = l.f, n.f
    own = np.hypot(f.x[:, None] - c.GRID[:, 0], f.y[:, None] - c.GRID[:, 1])
    ok = own <= np.sort(own, 1)[:, heard - 1][:, None]
    for z in np.array_split(np.arange(len(call)), max(1, len(call) // 50000)):
        k = P[2][row[z]]
        oth = np.hypot(g.x[k, None] - c.GRID[:, 0], g.y[k, None] - c.GRID[:, 1])
        lag = s[z, None] + (own[call[z]] - oth) / c.C - first
        lost = (lag >= 0) & (lag < X)
        lost &= rng.random(len(z))[:, None] < share * shape[np.clip(lag // 5, 0, len(shape) - 1).astype(int)]
        np.logical_and.at(ok, call[z], ~lost)
    keep = ok.sum(1) >= need
    return c.Now(f, None, l.keep & keep, l.t), 1 - keep.mean()


if __name__ == "__main__":
    M = c.Flat(c.load(sys.argv[2], c.SHA_M))
    runs = int(sys.argv[3])
    Q = c.pairs(M, M, True, recorders=True, km=c.KM)
    m = c.Now(M)
    q = c.rows(Q, m, m, lead=20)
    call_far = np.sort(np.hypot(M.x[:, None] - c.GRID[:, 0], M.y[:, None] - c.GRID[:, 1]), 1)
    print(f"all calls: median distance to the 8th nearest recorder {np.median(call_far[:, 7]):.0f} km, to the 20th {np.median(call_far[:, 19]):.0f} km")
    flat = np.ones(4)
    for name, heard, shape, share, first in (
            ("nearest 8 recorders, loss shaped as the real dip, one recorder failing is enough", 8, c.SHAPE, .10, 0),
            ("nearest 10 recorders, loss shaped as the real dip", 10, c.SHAPE, .30, 0),
            ("nearest 16 recorders, loss shaped as the real dip", 16, c.SHAPE, .55, 0),
            ("all 47 recorders, loss only within 10 s either side at each recorder", 47, flat, .9, -10),
            ("nearest 10 recorders, loss only within 10 s either side at each recorder", 10, flat, .3, -10)):
        rng = np.random.default_rng([5, heard, first + 10])
        words, v = {}, []
        for _ in range(runs):
            w = c.Now(M, c.shifts(M, rng))
            w, lost = nearest_fault(Q, w, w, rng, shape, share, c.KM, heard, first=first)
            z = c.two(Q, w, w, rng)
            near = c.rows(Q, w, w, lead=20, win=(-10, 10))
            v.append((z["w"], z["e"], c.ratio(c.rows(Q, w, w)), c.ratio(near, 10, 1), lost))
            words[z["word"]] = words.get(z["word"], 0) + 1
        a = np.mean(v, 0)
        print(f"{name}: {runs} runs, {words}; whale's window {a[0]:.2f}, recorders' {a[1]:.2f}, all arrivals {a[2]:.2f}, within 10 s at the recorders {a[3]:.2f}, calls lost {a[4]:.2f}", flush=True)
    print("real table: whale's window 0.77, recorders' 0.91, all arrivals 0.65, within 10 s at the recorders 0.70")
