"""After the count of towards.py: is a neighbour that turns lost to the recorder, and so to the count? Of the neighbours that could be followed for a minute and a half before, how many could be followed as long after,
after a quick run of clicks and in calm minutes? Looks at the way of no whale

    python3 towards_lost.py OUT FOLDER     as for towards.py"""

import pathlib
import sys

import numpy as np

import towards as T

out, folder = sys.argv[1:]
known, any_ = T.rows()
got = []
for path in sorted(pathlib.Path(folder).glob("*/*.npz")):
    rec, stamp = path.parent.name, path.name.split(".")[1]
    if not rec.startswith(T.PLACES): continue
    whales = T.followed(folder, out, rec, stamp); busy = any_.get((rec, stamp), []); day = f"{rec} {stamp[:8]}"
    calm_at = lambda t: not any(s - T.QUIET[0] < t < e + T.QUIET[1] for s, e in busy)
    end = max((w[1][-1] for w in whales if len(w[1])), default=0)
    def ask(what, a, b, t, first=None):
        side = T.apart(a, b, t)
        if not T.APART[0] <= abs(side) <= T.APART[1] or t + T.AWAY[1] > end: return
        k = [(b[1] >= t - T.AWAY[1]) & (b[1] <= t - T.AWAY[0]), (b[1] >= t + T.AWAY[0]) & (b[1] <= t + T.AWAY[1])]
        ok = [x.sum() >= T.LEAST and np.ptp(b[1][x]) >= T.LONG for x in k]
        if ok[0]: got.append((what, day, ok[1], int(k[1].sum()), 2 * (t >= T.EARLY) + (abs(side) > T.CLOSE)))
    for a in whales:
        for b in whales:
            if a is b or not len(a[1]) or not len(b[1]): continue
            for t in np.arange(a[1][0] + 60, a[1][-1] - 5, 30):
                if calm_at(t) and np.sum(np.abs(a[1] - t) < 20) >= 5: ask("calm", a, b, t)
            for t, w, stops, certain in known.get((rec, stamp), []):
                if w == a[0]: ask("run", a, b, t)
draw = np.random.default_rng(7)
for what in ("run", "calm"):
    r = [g for g in got if g[0] == what]; days = sorted({g[1] for g in r}); by = {d: [g[2] for g in r if g[1] == d] for d in days}
    boot = [np.mean(np.concatenate([by[days[i]] for i in draw.integers(len(days), size=len(days))])) for _ in range(4000)]
    print(f"{what}: followed before {len(r)}, also after {sum(g[2] for g in r)} = {np.mean([g[2] for g in r]):.1%} ({np.percentile(boot, 2.5):.1%} to {np.percentile(boot, 97.5):.1%}), no click at all after {np.mean([g[3] == 0 for g in r]):.1%}")
    print("   by kind:", {k: f"{np.mean([g[2] for g in r if g[4] == k]):.0%} of {sum(g[4] == k for g in r)}" for k in range(4)})
