"""Are small sperm whales heard more before a large one, or more after it? See plan.md.

    python3 first.py count          hours with large and with small whales, not their order
    python3 first.py power          each week turned round in time at random, then large whales planted that come later
    python3 first.py development | score | summer
    python3 first.py score first    the first score, with the files of S9 that repeat recordings of 2018, hour by hour backwards"""
import csv
import gzip
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TRAINS = HERE.parent / "deep-gulf" / "trains.csv.gz"
TEST = tuple(f"{d}_{s}" for d, l in (("dep02", ("s1", "s3", "s6", "s7", "s9_2")), ("dep03", ("s1", "s3", "s6", "s7", "s9")), ("dep04", ("s3", "s6", "s7", "s9"))) for s in l)
DEVELOPMENT = ("dep01_s6",)
SUMMER = "dep01_s1", "dep01_s3", "dep01_s7"                  # no vote
REPEATS = "dep04_s9", 19728.0                               # from 2 April 2020, 00:00, hours since 2018. ../../SOURCES.md, SRHGOM
LARGE, SMALL, LAGS = 4.0, 3.4, (1, 12)                      # ms between the pulses of a click; hours


def ours(r):
    return "first" in sys.argv or r["recorder"] != REPEATS[0] or float(r["hour"]) < REPEATS[1]


def load(recorders, large=(LARGE, 7.0), small=(2.2, SMALL), slow=0.0):
    """for each recorder: which hours hold a large whale, which a small one, and the noise"""
    out = {}
    hours = {}
    for r in csv.DictReader(gzip.open(HERE / "hours.csv.gz", "rt")):
        if r["recorder"] in recorders and ours(r):
            hours.setdefault(r["recorder"], []).append((float(r["hour"]), float(r["noise"])))
    for k, v in hours.items():
        h = np.array(v)
        i = np.rint(h[:, 0] - h[0, 0]).astype(int)
        n = i.max() + 1
        read, noise = np.zeros(n, bool), np.full(n, np.nan)
        read[i], noise[i] = True, h[:, 1]
        out[k] = dict(start=h[0, 0], read=read, noise=noise, L=np.zeros(n, bool), S=np.zeros(n, bool))
    for r in csv.DictReader(gzip.open(TRAINS, "rt")):
        if r["recorder"] in out and ours(r) and float(r["jitter"]) < 0.045 and float(r["pace"]) < 1.2 and float(r["peak"]) > max(5, 1.3 * float(r["second"])):
            q, s = out[r["recorder"]], float(r["spacing"])
            i = int(np.rint(float(r["hour"]) - q["start"]))
            if large[0] <= s < large[1] and float(r["pace"]) >= slow:
                q["L"][i] = True
            if small[0] < s < small[1]:
                q["S"][i] = True
    return out


def around(q, L, lags=LAGS):
    """share of the hours before and after each hour of L that hold a small whale. Both sides must be recorded"""
    a, b = lags
    c, r = np.r_[0, np.cumsum(q["S"])], np.r_[0, np.cumsum(q["read"])]
    h = np.flatnonzero(L)
    h = h[(h >= b) & (h + b < len(q["S"]))]
    before, nb = c[h - a + 1] - c[h - b], r[h - a + 1] - r[h - b]
    after, na = c[h + b + 1] - c[h + a], r[h + b + 1] - r[h + a]
    ok = (nb > 0) & (na > 0)
    return h[ok], (before / np.maximum(nb, 1))[ok], (after / np.maximum(na, 1))[ok]


def sums(data, lags=LAGS, L=None):
    """by week of a recorder: small whales before, after, and the number of hours with a large whale"""
    out = []
    for k, q in data.items():
        h, b, a = around(q, q["L"] if L is None else L[k], lags)
        w = h // 168
        m = len(q["S"]) // 168 + 1
        out.append(np.array([np.bincount(w, b, m), np.bincount(w, a, m), np.bincount(w, minlength=m)]))
    s = np.concatenate(out, 1)
    return s[:, s[2] > 0]


def draws(m, reps, seed=0):
    r = np.random.default_rng(seed)
    return np.array([np.bincount(r.integers(m, size=m), minlength=m) for _ in range(reps)], float)


def lead(s, reps=4000):
    """(before - after) / (before + after), with whole weeks of a recorder drawn anew"""
    f = lambda b, a: (b - a) / (b + a)
    D = draws(s.shape[1], reps)
    with np.errstate(invalid="ignore"):                     # draws without any small whale have no lead and are left out
        return f(s[0].sum(), s[1].sum()), *np.nanpercentile(f(D @ s[0], D @ s[1]), [2.5, 97.5])


def together(data, lags=LAGS, far=(72, 240), reps=4000):
    """small whales within the lags on both sides of a large one, against three to ten days away"""
    n, f = sums(data, lags), sums(data, far)
    g = lambda s: (s[0].sum() + s[1].sum()) / s[2].sum() / 2
    D, E = draws(n.shape[1], reps), draws(f.shape[1], reps, 0)
    r = lambda D, s: (D @ (s[0] + s[1])) / (D @ s[2]) / 2
    return g(n), g(f), g(n) / g(f), *np.nanpercentile(r(D, n) / r(E, f) if n.shape[1] != f.shape[1] else r(D, n) / r(D, f), [2.5, 97.5])


def say(name, data, lags=LAGS):
    s = sums(data, lags)
    v = lead(s)
    print(f"{name:62s} {v[0]:+.2f} ({v[1]:+.2f} to {v[2]:+.2f}), {int(s[2].sum())} hours with a large whale, {s.shape[1]} weeks, small ones in {s[0].sum() / s[2].sum():.1%} of the hours before and {s[1].sum() / s[2].sum():.1%} after")
    return v


def count(recorders):
    d = load(recorders)
    print(f"{sum(q['read'].sum() for q in d.values())} hours, {sum(q['L'].sum() for q in d.values())} with a large whale, {sum(q['S'].sum() for q in d.values())} with a small one, {sum((q['L'] & q['S']).sum() for q in d.values())} with both")
    for k, q in d.items():
        print(f"  {k:11s} {q['read'].sum()} hours, large {q['L'].sum()}, small {q['S'].sum()}")


def power(recorders, reps=300):
    """Before and after are swapped at random for each week, so the real order stays unseen. A share of the large whales is then moved to 2 to 8 hours after a small one."""
    d = load(recorders)
    for share in (0, 0.1, 0.2, 0.3, 0.4, 0.5):
        hit, v = [0, 0], []
        for n in range(reps):
            r = np.random.default_rng(n)
            turned = {k: dict(q) for k, q in d.items()}
            for q in turned.values():                                       # weeks of a recorder turned round, large and small together
                for w in range(0, len(q["S"]), 168):
                    if r.random() < 0.5:
                        for x in ("S", "L", "read"):
                            q[x] = q[x].copy()
                            q[x][w:w + 168] = q[x][w:w + 168][::-1]
                move = np.flatnonzero(q["L"])
                move = move[r.random(len(move)) < share]
                if len(move) and q["S"].any():
                    L = q["L"].copy()
                    L[move] = False
                    t = r.choice(np.flatnonzero(q["S"]), len(move)) + r.integers(2, 9, len(move))
                    L[t[t < len(L)]] = True
                    q["L"] = L
            x = lead(sums(turned), 400)
            hit[0] += x[1] > 0
            hit[1] += x[2] < 0
            v.append(x[0])
        print(f"{share:.0%} of the large whales come 2 to 8 h after a small one: lead {np.mean(v):+.2f}, seen in {hit[0] / reps:.0%}, the wrong way round in {hit[1] / reps:.0%}", flush=True)


def score(recorders):
    d = load(recorders)
    v = say("Small whales 1 to 12 h before a large one less after", d)
    print("   " + ("LARGE ONES COME LATER" if v[1] > 0 else "SMALL ONES COME LATER" if v[2] < 0 else "NEITHER SHOWN"))
    g = together(d)
    print(f"Small whales within 12 h of a large one {g[0]:.1%} of the hours, 3 to 10 days away {g[1]:.1%}: ratio {g[2]:.2f} ({g[3]:.2f} to {g[4]:.2f})")
    print("Without a vote")
    for a, b in ((1, 3), (1, 6), (1, 24), (13, 24), (25, 72)):
        say(f"  {a} to {b} h", d, (a, b))
    say("  large ones of 4.4 ms or more", load(recorders, large=(4.4, 7.0)))
    say("  large ones that click every 0.6 s or slower", load(recorders, slow=0.6))
    say("  small ones up to 3.0 ms", load(recorders, small=(2.2, 3.0)))
    say("  up to 3.8 ms", load(recorders, small=(2.2, 3.8)))
    for s in ("s1", "s3", "s6", "s7", "s9"):
        x = {k: q for k, q in d.items() if k.split("_")[1] == s and q["L"].any()}
        if x and sum(around(q, q["L"])[i].sum() for q in x.values() for i in (1, 2)):
            say(f"  {s.upper()}", x)
        elif x:
            print(f"  {s.upper()}: large whales, but no small one within 12 h of them")


if __name__ == "__main__":
    c = sys.argv[1]
    {"count": count, "power": power, "score": score, "development": score, "summer": score}[c]({"development": DEVELOPMENT, "summer": SUMMER}.get(c, TEST))
