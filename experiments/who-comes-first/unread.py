"""After the score: how large a share of followers is excluded if two sizes in three stay unread? first.py power planted followers
only behind small whales whose size was read, and all of them were read rightly.

    python3 unread.py > unread.txt      half a minute

Every train of clicks without a clear size gets the size of one of the 20 clear trains nearest in time at the same recorder.
A share of all large whales, clear or not, is then moved to 2 to 8 hours after any small one, clear or not. 15% of the clear large
ones are taken for misread and never follow (sure.py). The lead is taken from the clear trains alone, as in the score.
Weeks are turned round at random as in first.py power."""
import csv
import gzip

import numpy as np

import first as F

MISREAD, NEAR, REPS = 0.15, 20, 300
hours = F.load(F.TEST)
trains = {k: [] for k in hours}
for r in csv.DictReader(gzip.open(F.TRAINS, "rt")):
    if r["recorder"] in trains and F.ours(r):
        clear = float(r["jitter"]) < 0.045 and float(r["pace"]) < 1.2 and float(r["peak"]) > max(5, 1.3 * float(r["second"]))
        trains[r["recorder"]].append((int(np.rint(float(r["hour"]) - hours[r["recorder"]]["start"])), clear, float(r["spacing"])))
trains = {k: (np.array([x[0] for x in v]), np.array([x[1] for x in v]), np.array([x[2] for x in v])) for k, v in trains.items() if v}
near = {k: np.array([np.flatnonzero(c)[np.argsort(abs(h[c] - x), kind="stable")[:NEAR]] for x in h]) for k, (h, c, s) in trains.items()}
print(f"{sum(len(h) for h, c, s in trains.values())} trains, {sum(c.sum() for h, c, s in trains.values())} with a clear size")


def world(seed, share):
    r = np.random.default_rng(seed)
    out, true = {}, [0, 0, 0]
    for k, q in hours.items():
        n = len(q["S"])
        turn = np.arange(n)
        for w in range(0, n, 168):
            if r.random() < 0.5:
                turn[w:w + 168] = turn[w:w + 168][::-1]
        x = dict(q, read=q["read"][turn], S=np.zeros(n, bool), L=np.zeros(n, bool))
        out[k] = x
        if k not in trains:
            continue
        h, clear, size = trains[k]
        h = turn[h]                                                          # turning is its own inverse
        size = np.where(clear, size, size[near[k][np.arange(len(h)), r.integers(near[k].shape[1], size=len(h))]])
        large, small = (size >= F.LARGE) & (size < 7), (size > 2.2) & (size < F.SMALL)
        S = np.unique(h[small])
        true[0] += len(S)
        true[1] += len(np.unique(h[large]))
        true[2] += x["read"].sum()
        x["S"][h[small & clear]] = True
        for t in np.unique(h[large]):
            m = large & (h == t)
            c = clear[m].any()
            if r.random() < share and len(S) and not (c and r.random() < MISREAD):
                t = r.choice(S) + r.integers(2, 9)
            if c and t < n:
                x["L"][t] = True
    return out, true


if __name__ == "__main__":
    for share in (0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.7, 1.0):
        v, hit, t = [], 0, []
        for n in range(REPS):
            d, true = world(n, share)
            x = F.lead(F.sums(d), 400)
            v.append(x[0])
            hit += x[1] > 0
            t.append(true)
        t = np.mean(t, 0)
        if not share:
            print(f"Small whales in {t[0] / t[2]:.1%} of the hours and large ones in {t[1] / t[2]:.1%} with the sizes filled in")
        print(f"{share:.0%} of the large whales come 2 to 8 h after a small one: lead {np.mean(v):+.2f}, seen in {hit / REPS:.0%}", flush=True)
