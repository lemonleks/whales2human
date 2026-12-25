"""A second count of the test, written from the text of plan.md without silence.py. It takes the click times and the rows from WORK and nothing else.

    python3 -I check.py WORK count      who qualifies and how many recordings each caller is compared with
    python3 -I check.py WORK score      the test again

By the same agent as silence.py, so it guards against slips in the program and not against a wrong idea."""
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

import numpy as np

work, what = Path(sys.argv[1]), sys.argv[2]
wanted = [r.strip() for r in open(Path(__file__).with_name("recordings.txt")) if r.strip()]


def off(a, b):
    d = abs(a - b) % 360
    return np.minimum(d, 360 - d)


def middle(angles):
    """Median of directions that lie close together"""
    ref = angles[0]
    return ref + np.median((angles - ref + 180) % 360 - 180)


def state(t, az, snr, centre, now):
    """The past of one direction at second `now`: (silence, share, loudness) or None"""
    past = (off(az, centre) < 6) & (t < now)
    x, s = t[past], snr[past]
    kept, level = [], []
    for a, b in zip(x, s):
        if not kept or a - kept[-1] > .25:
            kept.append(a); level.append(b)
    kept, level = np.array(kept), np.array(level)
    good = [k for k in range(len(kept)) if (k and .4 <= kept[k] - kept[k - 1] <= 1.6) or (k + 1 < len(kept) and .4 <= kept[k + 1] - kept[k] <= 1.6)]
    if len(good) < 20:
        return None
    per = defaultdict(int)
    for k in good:
        per[int(kept[k] // 5)] += 1
    busy = [k for k, n in per.items() if n >= 2]
    if not busy:
        return None
    began = 5 * (max(busy) + 1)
    if now - began < 20:
        return None
    lone = []
    for k, a in enumerate(x[x >= began]):
        if k == 0 or a - x[x >= began][k - 1] > .7:
            lone.append(a)
    crowded = sum(any(0 < abs(a - b) <= 2.5 for b in lone[max(0, k - 1):k + 2]) for k, a in enumerate(lone))
    if crowded * 20 / (now - began) > 1:
        return None
    return now - began, len(busy) / (now // 5), np.median(level[good][-20:])


def returns(t, az, centre, now):
    x = t[(off(az, centre) < 6) & (t >= now) & (t < now + 120)]
    kept = []
    for a in x:
        if not kept or a - kept[-1] > .25:
            kept.append(a)
    per = defaultdict(int)
    for k, a in enumerate(kept):
        if (k and .4 <= a - kept[k - 1] <= 1.6) or (k + 1 < len(kept) and .4 <= kept[k + 1] - a <= 1.6):
            per[int(a // 5)] += 1
    return any(n >= 2 for n in per.values())


callers, peers = [], defaultdict(list)
for name in wanted:
    z, rows = np.load(work / f"{name}.npz"), np.load(work / "rows" / f"{name}.npz")["forward"]
    t, az, snr, length = z["t"].astype(float), z["az"].astype(float), z["s"].astype(float), int(z["seconds"])
    keep = (t >= 0) & (t < length)
    t, az, snr = t[keep], az[keep], snr[keep]
    year, stamp, known = name.split(".")[0], name.split(".")[1], []
    for now in range(25, length + 1, 5):
        for step, bearing, first, last in rows[rows[:, 0] == now // 5]:
            for k in known:
                if off(k["az"], bearing) < 10 and first <= k["last"] + 20:
                    k["last"] = max(k["last"], last)
                    break
            else:
                known.append(dict(az=bearing, first=first, last=last, done=False))
        if now + 120 > length // 5 * 5:
            continue
        for k in known:
            if not k["done"] and now - k["last"] >= 20:
                k["done"] = True
                before = az[(t < k["first"]) & (off(az, k["az"]) < 6)][-20:]
                if len(before):
                    c = middle(before)
                    if s := state(t, az, snr, c, now):
                        callers.append((name, year, stamp, *s, returns(t, az, c, now) if what == "score" else 0))
        if now >= 40:
            free = t < now
            for k in known:
                free &= off(az, k["az"]) > 15
            a = az[free]
            grid = np.arange(-180, 180, 2.)
            n = np.array([(off(a, g) < 6).sum() for g in grid])
            while n.max(initial=0) >= 20:
                g = grid[n.argmax()]
                c = middle(a[off(a, g) < 6][-20:])
                if s := state(t, az, snr, c, now):
                    peers[year, s[0]].append((name, *s[1:], returns(t, az, c, now) if what == "score" else 0))
                n[off(grid, g) < 13] = 0

seen, expected, lost, number, weeks = defaultdict(float), defaultdict(float), 0, defaultdict(int), []
for name, year, stamp, silence, share, loud, again in callers:
    by = defaultdict(list)
    for other, sh, lo, a in peers[year, silence]:
        if other != name and share / 2 <= sh <= share * 2 and abs(lo - loud) <= 5:
            by[other].append(a)
    if len(by) < 3:
        lost += 1
        continue
    w = date(int(stamp[:4]), int(stamp[4:6]), int(stamp[6:8])).toordinal()
    w = (w - date(1970, 1, 1).toordinal()) // 7
    seen[w] += again
    expected[w] += np.mean([a for v in by.values() for a in v])
    number[w] += 1
    weeks.append(len(by))
print(f"{len(callers)} callers with uncrowded silence, {sum(number.values())} with peers in {len(number)} weeks, {lost} without, peers in a median of {np.median(weeks):.0f} recordings")
if what == "score":
    W = list(number)
    A, E, N = (np.array([d[w] for w in W]) for d in (seen, expected, number))
    pick = np.random.default_rng(7).integers(0, len(W), (10000, len(W)))
    d, r = (A[pick].sum(1) - E[pick].sum(1)) / N[pick].sum(1), A[pick].sum(1) / E[pick].sum(1)
    print(f"hunt again {A.sum():.0f}, expected {E.sum():.2f}, difference {100 * (A.sum() - E.sum()) / N.sum():+.1f} points ({100 * np.percentile(d, 2.5):+.1f} to {100 * np.percentile(d, 97.5):+.1f}), "
          f"ratio {A.sum() / E.sum():.2f} ({np.percentile(r, 2.5):.2f} to {np.percentile(r, 97.5):.2f})")
