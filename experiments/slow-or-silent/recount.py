"""A reviewer's own count, written from the text of plan.md by an agent that did not write the study. Nothing is imported from silence.py, check.py or slow.py.

    python3 -I recount.py WORK > recount.txt

WORK holds the click times (WORK/*.npz) and the rows of slow clicks (WORK/rows). Part A takes those rows. Part B finds the rows again with another program,
from the sentence in the plan alone. Where the plan leaves a choice open, this program makes its own and says so with "own choice"."""
import bisect
import datetime
import math
import random
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE, WORK = Path(__file__).resolve().parent, Path(sys.argv[1])
LIMIT = 4 / 6.5


def apart(a, b):
    d = np.abs(np.asarray(a) - b) % 360
    return np.minimum(d, 360 - d)


def centre(x):
    """Middle of directions close together"""
    x = np.asarray(x)
    return float((x[-1] + np.median((x - x[-1] + 180) % 360 - 180) + 180) % 360 - 180)


def no_echo(t, wait):
    """Indices of clicks that come more than `wait` after the last one kept"""
    out = []
    for i, a in enumerate(t):
        if not out or a - t[out[-1]] > wait:
            out.append(i)
    return out


def hunt_clicks(t):
    """Indices of hunting clicks"""
    k = no_echo(t, .25)
    good = set()
    for a, b in zip(k, k[1:]):
        if .4 <= t[b] - t[a] <= 1.6:
            good |= {a, b}
    return sorted(good)


def hunt_steps(t):
    n = defaultdict(int)
    for i in hunt_clicks(t):
        n[int(t[i] // 5)] += 1
    return n


class Rec:
    def __init__(self, path):
        z = np.load(path)
        n = int(z["seconds"])
        t = z["t"].astype(float)
        m = (t >= 0) & (t < n)
        self.name, self.n, self.t, self.az, self.s, self.low = path.stem, n, t[m], z["az"].astype(float)[m], z["s"].astype(float)[m], z["low"].astype(float)[m]
        self.year = {"AMAR511": 2022, "AMAR700": 2023, "AMAR370": 2024}[self.name.split(".")[0]]
        d = self.name.split(".")[1]
        self.week = (datetime.date(int(d[:4]), int(d[4:6]), int(d[6:8])) - datetime.date(1970, 1, 1)).days // 7

    def past(self, az, now):
        """(silence, share, loudness), or the reason why this direction does not qualify"""
        m = (apart(self.az, az) < 6) & (self.t < now)
        t, s = self.t[m], self.s[m]
        h = hunt_clicks(t)
        n = hunt_steps(t)
        busy = [k for k, v in n.items() if v >= 2]
        if len(h) < 20 or not busy:
            return "fewer than 20 hunting clicks"
        silence = now - 5 * (max(busy) + 1)
        if silence < 20:
            return "hunted in the last 20 s"
        x = t[t >= now - silence]
        # own choice: only a click that follows another by 0.7 s or less is its echo
        x = [a for i, a in enumerate(x) if i == 0 or a - x[i - 1] > .7]
        crowded = sum(1 for i, a in enumerate(x) if (i and a - x[i - 1] <= 2.5) or (i + 1 < len(x) and x[i + 1] - a <= 2.5))
        if crowded > silence / 20:
            return "crowded"
        return silence, len(busy) / (now / 5), st.median(s[h[-20:]])

    def later(self, az, now, ahead=120):
        m = (apart(self.az, az) < 6) & (self.t >= now) & (self.t < now + ahead)
        t = self.t[m]
        n = hunt_steps(t)
        # what the returns are made of: hunting clicks in the window, and the share of them that sound like slow clicks
        h = hunt_clicks(t)
        return any(v >= 2 for v in n.values()), len(h), float(np.mean(self.low[m][h] > .55)) if h else 0.

    def whales(self, now, callers):
        """Directions with 20 clicks so far. Own choice: the click with most clicks within 6 degrees first, then the next one at least 13 degrees from it"""
        m = self.t < now
        for c in callers:
            m &= apart(self.az, c) > 15
        a, out = self.az[m], []
        if len(a) < 20:
            return out
        g = np.unique(np.round(a))
        n = np.array([(apart(a, x) < 6).sum() for x in g])
        while n.max() >= 20:
            x = g[n.argmax()]
            out.append(centre(a[apart(a, x) < 6][-20:]))
            n[apart(g, x) < 13] = 0
        return out


def own_rows(r):
    """Part B. Every step at which a row of slow clicks is known, from the clicks before it: (step, direction, first, last).
    Own choice: a slow click is the loudest of a group (gaps up to 0.7 s, 0.6 s long at most), alone for 2.5 s within 6 degrees of itself, low.
    A row links slow clicks within 6 degrees of its middle, gaps up to 20 s so that some may be missed. Half of the gaps or more are 3.5 to 9 s, their middle 4.3 to 8 s,
    and they scatter by less than 12% round the middle of five neighbours"""
    cand = []
    for i in np.flatnonzero(r.low > .55):
        near = (apart(r.az, r.az[i]) < 6) & (abs(r.t - r.t[i]) < 3.2)
        t, s = r.t[near], r.s[near]
        me = int(np.flatnonzero(np.flatnonzero(near) == i)[0])
        a = b = me
        while a and t[a] - t[a - 1] <= .7:
            a -= 1
        while b + 1 < len(t) and t[b + 1] - t[b] <= .7:
            b += 1
        if me != a + int(np.argmax(s[a:b + 1])) or t[b] - t[a] >= .6:
            continue
        before, after = a == 0 or t[a] - t[a - 1] > 2.5, b + 1 == len(t) or t[b + 1] - t[b] > 2.5
        if before and after:
            cand.append((t[a], r.az[i]))
    out = []
    times = [c[0] for c in cand]
    for step in range(5, r.n // 5 + 1):
        k = bisect.bisect_left(times, 5 * step)
        if k < 5:
            continue
        used, found = set(), []
        for j in range(k):
            if j in used:
                continue
            row = [j]
            for q in range(j + 1, k):
                if q not in used and apart(cand[q][1], centre([cand[x][1] for x in row])) < 6:
                    if cand[q][0] - cand[row[-1]][0] > 20:
                        break
                    row.append(q)
            d = np.diff([cand[x][0] for x in row])
            u = np.log(d[(d > 3.5) & (d < 9)]) if len(d) else d
            if len(row) < 5 or len(u) < 4 or len(u) < len(d) / 2 or not 4.3 < math.exp(np.median(u)) < 8:
                continue
            dev = [u[i] - np.median(u[max(0, i - 2):i + 3]) for i in range(len(u))]
            if math.sqrt(np.mean(np.minimum(np.abs(dev), .4) ** 2)) >= .12:
                continue
            used |= set(row)
            found.append((step, centre([cand[x][1] for x in row]), cand[row[0]][0], cand[row[-1]][0]))
        out += found
    return out


def study(recs, rows, why):
    callers, peers, taken = [], defaultdict(list), 0
    for r in recs:
        at, known, end = defaultdict(list), [], r.n // 5 * 5
        for q in rows[r.name]:
            at[int(q[0])].append(q[1:])
        for now in range(25, end + 1, 5):
            for az, first, last in at[now // 5]:
                for k in known:
                    if apart(k["az"], az) < 10 and first <= k["last"] + 20:
                        k["last"] = max(k["last"], last)
                        break
                else:
                    known.append(dict(az=float(az), first=first, last=last))
            for k in known:
                if "done" not in k and now - k["last"] >= 20:
                    k["done"] = True
                    if now + 120 > end:
                        why["recording ends too soon"] += 1
                        continue
                    b = r.az[(r.t < k["first"]) & (apart(r.az, k["az"]) < 6)][-20:]
                    c = centre(b) if len(b) else None
                    p = r.past(c, now) if len(b) else "fewer than 20 hunting clicks"
                    why[p if isinstance(p, str) else "qualifies"] += 1
                    if not isinstance(p, str):
                        callers.append((r, now, c, p))
            if now >= 40 and now + 120 <= end:
                for c in r.whales(now, [k["az"] for k in known]):
                    p = r.past(c, now)
                    if not isinstance(p, str):
                        peers[r.year, p[0]].append((r.name, p, r.later(c, now), r.week))
        why["rows still open at the end"] += sum("done" not in k for k in known)
    out = []
    for r, now, c, p in callers:
        q = [x for x in peers[r.year, p[0]] if x[0] != r.name and p[1] / 2 <= x[1][1] <= p[1] * 2 and abs(x[1][2] - p[2]) <= 5]
        if len({x[0] for x in q}) < 3:
            why["without peers"] += 1
            continue
        out.append(dict(name=r.name, year=r.year, week=r.week, silence=p[0], again=r.later(c, now), expected=sum(x[2][0] for x in q) / len(q), peers=q, now=now, az=c))
    return out, sum(map(len, peers.values()))


def ranges(x, peers_too=False, reps=4000):
    """95% ranges over whole weeks. peers_too: the other whales are drawn by weeks as well"""
    rnd, by = random.Random(11), defaultdict(list)
    for c in x:
        by[c["week"]].append(c)
    weeks = sorted(by)
    if peers_too:
        weeks = sorted(set(weeks) | {q[3] for c in x for q in c["peers"]})
        at = {w: i for i, w in enumerate(weeks)}
        H, N = np.zeros((len(x), len(weeks))), np.zeros((len(x), len(weeks)))
        for i, c in enumerate(x):
            for q in c["peers"]:
                N[i, at[q[3]]] += 1
                H[i, at[q[3]]] += q[2][0]
        own = np.array([at[c["week"]] for c in x])
        a = np.array([c["again"][0] for c in x], float)
        g, d, q_ = np.random.default_rng(3), [], []
        for _ in range(reps):
            w = np.bincount(g.integers(0, len(weeks), len(weeks)), minlength=len(weeks))
            n = N @ w
            k = w[own] * (n > 0)
            e = np.where(n > 0, (H @ w) / np.maximum(n, 1), 0)
            d.append((k * (a - e)).sum() / k.sum())
            q_.append((k * a).sum() / (k * e).sum())
    else:
        d, q_ = [], []
        for _ in range(reps):
            y = [c for w in rnd.choices(weeks, k=len(weeks)) for c in by[w]]
            a, e = sum(c["again"][0] for c in y), sum(c["expected"] for c in y)
            d.append((a - e) / len(y))
            q_.append(a / e)
    return np.percentile(d, [2.5, 97.5]), np.percentile(q_, [2.5, 97.5])


def tell(label, x, **k):
    a, e = sum(c["again"][0] for c in x), sum(c["expected"] for c in x)
    d, q = ranges(x, **k)
    print(f"{label}: {a} of {len(x)} hunt again, expected {e:.2f}, difference {100 * (a - e) / len(x):+.1f} points ({100 * d[0]:+.1f} to {100 * d[1]:+.1f}), ratio {a / e:.3f} ({q[0]:.3f} to {q[1]:.3f}), "
          f"{len({c['week'] for c in x})} weeks, {len({c['name'] for c in x})} recordings")
    return d, q


if __name__ == "__main__":
    names = [n.strip() for n in open(HERE / "recordings.txt") if n.strip()]
    recs = [Rec(WORK / (n + ".npz")) for n in names]
    print(len(recs), "recordings")
    for part in "AB":
        why = defaultdict(int)
        rows = {r.name: np.load(WORK / "rows" / (r.name + ".npz"))["forward"] if part == "A" else own_rows(r) for r in recs}
        x, n = study(recs, rows, why)
        print(f"\n{part}. Rows of slow clicks", "from the first program" if part == "A" else "found by this program")
        print("  what becomes of the rows:", dict(why), f"| {n} moments of other whales")
        d, q = tell("  both years", x)
        without = {w: (lambda y: sum(c["again"][0] - c["expected"] for c in y) / len(y))([c for c in x if c["week"] != w]) for w in {c["week"] for c in x}}
        years = [sum(c["again"][0] - c["expected"] for c in x if c["year"] == y) for y in (2022, 2024)]
        print("  verdict of the plan:", "YES" if d[1] < 0 and max(without.values()) < 0 and max(years) < 0 else "NO" if q[0] > LIMIT else "UNDECIDED", f"(limit {LIMIT:.3f})")
        tell("  other whales drawn by weeks too", x, peers_too=True)
        for y in 2022, 2024:
            tell(f"  {y}", [c for c in x if c["year"] == y])
        back = [c["again"] for c in x if c["again"][0]]
        print(f"  the {len(back)} returns: hunting clicks in the two minutes, sorted {sorted(b[1] for b in back)}")
        print(f"  returns in which most of these clicks are low, as slow clicks and their echoes are: {sum(b[2] > .5 for b in back)}")
        print("  chosen after the score: a return needs more hunting clicks in the two minutes, for callers and others alike")
        for least in 3, 4, 5, 8, 10, 20:
            yes = lambda o: o[0] and o[1] >= least
            tell(f"    {least} or more", [dict(c, again=(yes(c["again"]),), expected=sum(yes(q[2]) for q in c["peers"]) / len(c["peers"])) for c in x])
        if part == "A":
            print("  what the returns with two hunting clicks look like: seconds after the moment, L = most energy below 4 kHz, * = hunting click")
            at = {r.name: r for r in recs}
            for c in x:
                if c["again"][0] and c["again"][1] == 2:
                    r = at[c["name"]]
                    k = np.flatnonzero((apart(r.az, c["az"]) < 6) & (r.t >= c["now"]) & (r.t < c["now"] + 120))
                    h = set(hunt_clicks(r.t[k]))
                    print(f"    {c['name']} from {c['now']} s:", " ".join(f"{r.t[i] - c['now']:.1f}{'L' if r.low[i] > .55 else ''}{'*' if j in h else ''}" for j, i in enumerate(k)))
