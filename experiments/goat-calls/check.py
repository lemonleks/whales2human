"""A second program for measure 1 of plan.md, written from its text before the score. Shares no code with score.py.

    python3 -I experiments/goat-calls/check.py FILE

Prints cases, metres come and metres expected. It does not repeat the made-up studies.
"""
import math
import sys
from collections import defaultdict
from statistics import median

import numpy as np

KX, KY = 111320 * math.cos(math.radians(22.38)), 110574


def read(path):
    pos, call, cut = defaultdict(dict), set(), set()
    with open(path) as f:
        f.readline()
        for line in f:
            _, t, g, lon, lat, c, _, b = line.rstrip("\n").replace('"', "").split("\t")
            sec = int(t[11:13]) * 3600 + int(t[14:16]) * 60 + int(t[17:19])
            key = (t[8:10], sec)
            pos[key][int(g)] = None if lon == "NA" else ((float(lon) - 15.76) * KX, (float(lat) + 22.38) * KY)
            if c == "Y":
                call.add((t[8:10], sec, int(g)))
            if b == "Y":
                cut.add(key)
    return pos, call, cut


def main():
    pos, call, cut = read(sys.argv[1])
    dates = sorted({d for d, _ in pos})
    states = {}                                            # (date, goat) -> list of (step, numbers, metres come)
    cases = []
    for d in dates:
        secs = [s for e, s in pos if e == d]
        start, stop = min(secs) // 10 * 10, max(secs)
        steps = range(0, (stop - start) // 10 + 1)
        at = {}                                            # (goat, step) -> place
        for k in steps:
            for g in range(1, 17):
                v = [pos[(d, start + 10 * k + a)].get(g) for a in range(-2, 3)
                     if (d, start + 10 * k + a) in pos and (d, start + 10 * k + a) not in cut]
                v = [p for p in v if p]
                if len(v) >= 3:
                    at[g, k] = np.array([median(p[0] for p in v), median(p[1] for p in v)])
        mine = sorted((s - start, g) for e, s, g in call if e == d)
        times = [s for s, _ in mine]
        firsts = {}
        for n, (s, g) in enumerate(mine):
            if n == 0 or s - times[n - 1] > 120:
                firsts[g, max(k for k in steps if 10 * k <= s - 2)] = True
        # a call lies "in the 120 s before" step k if its own step is one of the twelve before k, and so on
        own_step = [max((k for k in steps if 10 * k <= s - 2), default=-1) for s in times]
        busy = {k for o in own_step for k in range(o - 12, o + 13)}
        for g in range(1, 17):
            for k in steps:
                if any((g, k - b) not in at for b in (0, 2, 6)):
                    continue
                mates = [h for h in range(1, 17) if h != g and all((h, k + b) in at for b in (-30, -12, -6, 0, 12))]
                if len(mates) < 8:
                    continue
                now = np.array([at[h, k] for h in mates])
                mid = now.mean(0)
                line = at[g, k] - mid
                gap = float(np.hypot(*line))
                if gap < 5:
                    continue
                u = line / gap
                went = lambda b: now - np.array([at[h, k - b] for h in mates])
                six = np.hypot(*went(6).T)
                numbers = [math.sqrt(np.hypot(*(at[g, k] - at[g, k - 6]))), math.sqrt(np.hypot(*(at[g, k] - at[g, k - 2]))),
                           -float((at[g, k] - at[g, k - 6]) @ u), gap, float(np.hypot(*(now - mid).T).max()),
                           float(went(6).mean(0) @ u), float(went(12).mean(0) @ u), float(went(30).mean(0) @ u),
                           math.sqrt(six.mean()), float((six > 5).mean()), k / 360]
                come = float((np.array([at[h, k + 12] for h in mates]) - now).mean(0) @ u)
                if (g, k) in firsts:
                    cases.append((d, g, k, numbers, come))
                if k not in busy:
                    states.setdefault((d, g), []).append((k, numbers, come))
    allz = np.array([n for rows in states.values() for _, n, _ in rows])
    mu, sd = allz.mean(0), allz.std(0)
    weight = np.array([1, 1, 1, 2, 1, 2, 2, 2, 1, 1, 1.0])
    design = lambda z: np.hstack([np.ones((len(z), 1)), z, z * z])
    total = []
    for d in dates:
        z = np.array([n for (e, _), rows in states.items() if e != d for _, n, _ in rows])
        y = np.array([c for (e, _), rows in states.items() if e != d for *_, c in rows])
        X = design((z - mu) / sd)
        beta = np.linalg.solve(X.T @ X + 10 * np.eye(X.shape[1]), X.T @ y)
        for e, g, k, n, come in cases:
            rows = states.get((e, g), [])
            if e != d or len(rows) < 50:
                continue
            Z = (np.array([r[1] for r in rows]) - mu) / sd
            own = (np.array(n) - mu) / sd
            near = np.argsort((((Z - own) * weight) ** 2).sum(1), kind="stable")[:10]
            fore = design(np.vstack([own, Z[near]])) @ beta
            total.append((e, come, np.mean([rows[x][2] for x in near]) + fore[0] - fore[1:].mean()))
    t = np.array([[a, b] for _, a, b in total])
    print(f"silent moments {len(allz)}, cases {len(total)}, metres come {t[:, 0].mean():.2f}, expected {t[:, 1].mean():.2f}, extra {(t[:, 0] - t[:, 1]).mean():.2f}")


if __name__ == "__main__":
    main()
