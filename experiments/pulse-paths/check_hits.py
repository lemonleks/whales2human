"""Cross-check nominal pairing and second-peak successes with other arithmetic."""
from itertools import combinations
from math import hypot, sqrt
from pathlib import Path
import sys

import numpy as np
from scipy.signal import hilbert

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tracks import verify, positions, tracks, load, FILES

# Same side tracks as replay, with a new path recursion and separate matching.
def relink(left, right, nav):
    paths = []
    for a in left:
        for b in right:
            nodes = [(u, v) for u in a for v in b
                     if (abs(u-v)-200)*.0145 <= 30 + hypot(
                         *(nav[round(u/100000), :2] - nav[round(v/100000), 3:5]))]
            def best(order):
                length = {}
                for u, v in order:
                    length[u, v] = 1 + max((n for (x, y), n in length.items()
                        if (u-x)*(v-y) > 0 and 15000 <= abs(u-x) <= 250000 and
                        15000 <= abs(v-y) <= 250000 and
                        200*abs((u-x)-(v-y)) <= 60000 + 3*max(abs(u-x),abs(v-y))),
                        default=0)
                return length
            front, back = best(nodes), best(reversed(nodes))
            paths.append([p for p in nodes if front[p] + back[p] > 8])
    pairs = [p for g in paths for p in g]
    unique = {p for p in pairs if sum(a == p[0] or b == p[1] for a, b in pairs) == 1}
    groups = [sorted(set(g) & unique, key=lambda t:t[1]) for g in paths]
    return [g for g in groups if len(g) >= 8]


def local(y, env, mark, lag):
    anchor = max(range(mark-40,mark+41), key=env.__getitem__)
    noise = np.median(env[anchor-1500:anchor-500])
    if env[anchor] < 8 * noise:
        return
    candidates = [i for i in range(anchor+lag-12,anchor+lag+13)
                  if env[i-1] <= env[i] > env[i+1] and
                  env[i] >= max(4*noise, env[anchor]/10)]
    if not candidates:
        return
    peak = max(candidates, key=env.__getitem__)
    possibilities = []
    for center in (anchor, peak):
        chosen = {}
        options = []
        for i,j in combinations(range(4),2):
            a = y[i][center-50:center+51]
            def rho(k):
                b = y[j][center+k-50:center+k+51]
                return (a @ b) / sqrt((a @ a)*(b @ b))
            scores = {k:rho(k) for k in range(-28,29)}
            k = max(scores,key=scores.get)
            if scores[k] < .55:
                return
            chosen[i,j] = k
            options.append([l for l,r in scores.items() if r >= .55 and scores[k]-r <= .05])
        if any(abs(chosen[i,k]-chosen[j,k]-chosen[i,j]) > 2
               for i,j,k in combinations(range(4),3)):
            return
        possibilities.append(options)
    w = max(abs(x-y) for aa,bb in zip(*possibilities) for x in aa for y in bb)
    if w <= 2:
        return anchor, peak-anchor, w


def recalculate(folder):
    verify(folder)
    # Group estimates from repeat.txt, held fixed to check the scoring step.
    lags = [[484,604], [], [729,695,721]]
    for day, (name, start, _) in enumerate(FILES):
        nav = positions(folder, name, start)
        series, signals = [], []
        for letter in "AB":
            x, y = load(folder / name[:10], letter)
            series.append(tracks(x, y)[0])
            signals.append((y, abs(hilbert(y[0]))))
            del x,y
        groups = relink(*series, nav)
        assert len(groups) == len(lags[day])
        assert sum(map(len, groups)) == (33,0,44)[day]
        margins = []
        for g, lag in zip(groups, lags[day]):
            for pair in g[1::2]:
                obs = [local(*arr, t, lag) for arr,t in zip(signals,pair)]
                if None in obs:
                    continue
                d = hypot(*(nav[round(obs[0][0]/100000), :2] -
                            nav[round(obs[1][0]/100000), 3:5]))
                vals = []
                for q, pad, rot in ((1,2,.02),(2,5,.05)):
                    r = (d - 2*pad)/2
                    tests = []
                    for h, (_,dt,w) in zip((10.2,19.1), obs):
                        rate = sqrt(((r/(h+pad))**2-1)/2) / r
                        excess = (dt-10*q)*rate - ((.385/(r-.385) + rot)*100000/1450)
                        tests.append((.385*excess-w-2*q)*10)
                    vals.append(round(min(tests), 4))
                margins.append(tuple(vals))
        expected = [[(29.473, -9.0081),(30.3746,-8.2193)],[],
                    [(46.4029,5.7604),(54.7308,14.298)]]
        assert margins == expected[day], margins
        print(name[:10], "groups", len(groups), "hits", len(margins), "margins_us", margins)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable checks")
    recalculate(Path(sys.argv[1]))
