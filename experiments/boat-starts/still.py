"""Added in the last pass, after the score and the review. The hours in which the boat was still heard, through the functions of boats.py:
is the loss there more than chance? Two ways to build made-up starts with nothing planted.   python3 -I still.py Hourly_sums.xlsx"""
import os, sys, numpy as np
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'boats.py'); exec(compile(open(P).read().rsplit('\nmain()', 1)[0], P, 'exec'))
g, t0 = load(sys.argv[1]); boat = np.nan_to_num(g[1] + g[2]) > 0; echo = np.nan_to_num(g[2]) > 0; ua = np.nan_to_num(g[3]) > 0
H = Hours(g[0], boat, echo, ua, t0); ev = events(H); rng = np.random.default_rng(5); N = 1000


def split(H, ev):
    """planned rows, minus the part without boat sound: week, month, heard, expected, start, hours with boat sound. And the part without"""
    A, Q = H.rows(ev)[0], H.rows(ev, quiet=True)[0]; q = {int(r[4]): r for r in Q}; S = []
    for r in A:
        n = sum(H.boat[int(r[4]) + j] for j in range(1, W + 1)); z = q.get(int(r[4]), np.zeros(5))
        if n: S.append((r[0], r[1], r[2] - z[2], r[3] - z[3], r[4], n))
    return np.array(S), Q


def moved(ev):
    """each scored start moves by whole days to a free hour that has whales before it too, so that the sets are as large as the real one"""
    new = np.zeros(H.n, bool); taken = np.zeros(H.n, bool); at = []
    for r in rng.permutation(ev):
        k = r + 24 * np.r_[-40:0, 1:41]; k = k[(k >= 0) & (k < H.n)]; k = k[H.free[k] & ~taken[k] & (H.st[1][k] > 0)]
        if not len(k): continue
        k = rng.choice(k); taken[max(0, k - 2 * W):k + 2 * W + 1] = True; new[k:k + W + 1] = H.boat[r:r + W + 1]; at.append(k)
    F = Hours(g[0], H.boat | new, H.echo, H.ua, t0); F.cut = H.cut; F.st = {d: F.state(d) for d in (1, -1)}; return F, np.array(sorted(at))


S, Q = split(H, ev); s, q = drawn((S, Q), rng); f = lambda x: '({:+.3f} to {:+.3f})'.format(*np.nanpercentile(x, [2.5, 97.5])); all4 = lambda S: S[S[:, 5] == W]
real = loss(S), loss(S) - loss(Q), loss(all4(S))
print(f'boat still heard: {len(S)} starts, {len(np.unique(S[:, 0]))} weeks, heard {S[:, 2].sum():.0f}, expected {S[:, 3].sum():.0f}, missing {real[0]:+.3f} {f(s)}')
print(f'boat no longer heard: {len(Q)} starts, missing {loss(Q):+.3f} {f(q)}; difference {real[1]:+.3f} {f(s - q)}')
print(f'boat heard in all four hours: {len(all4(S))} starts, missing {real[2]:+.3f} {f(drawn((all4(S),), rng)[0])}')
sc = H.rows(ev)[0][:, 4].astype(int)
for name, make in (('as in the plan, all 194 starts moved, with or without whales before', lambda: fake(g, t0, H, ev, rng)), ('the 106 scored starts moved to hours with whales before', lambda: moved(sc))):
    X, n = [], []
    for _ in range(N):
        a, b = split(*make()); X.append((loss(a), loss(a) - loss(b), loss(all4(a)))); n.append(len(a))
    X = np.array(X); print(f'{N} made-up sets with nothing planted, {name}: {np.mean(n):.0f} starts with the boat still heard')
    for j, k in enumerate(('still heard', 'still heard minus no longer heard', 'all four hours')): print(f'  {k}: {real[j]:+.3f} or more in {np.mean(X[:, j] >= real[j]):.3f} (mean {X[:, j].mean():+.3f}, sd {X[:, j].std():.3f})')
