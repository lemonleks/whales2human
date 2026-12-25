"""Do Bryde's whales off Kauai fall quiet just after a neighbour's call reaches them, as slow minke whales seemed to (T-2687)?

usage (Python 3.11+, numpy):
  python3 -I bryde.py fetch   CALLS_CSV             # download the open table through the OBIS interface
  python3 -I bryde.py counts  CALLS_CSV             # supply and chance level, never the real count after an arrival
  python3 -I bryde.py made-up CALLS_CSV RUNS SEED [CASE ...]   # the rule on whales with the link cut, spoiled or planted
  python3 -I bryde.py score   CALLS_CSV             # the one score
"""
import csv, hashlib, json, sys, time, urllib.request
from datetime import datetime, timezone
import numpy as np

SHA = "b9b2b29bb8954b8be2e4ff8b182e9e65e684127d02fdd2824f6a90c9be906845"
DATASET = "b267a13a-f251-4bc8-90cc-5ddbdca96ba8"
C = 1.5                      # km/s, speed of sound
WIN = (10, 30)               # s after arrival
BASE = (120, 300)            # s either side of the arrival: the listener's own pace there gives the calls due
EDGE = 320                   # s, the listener must be on record this long before and after the arrival
KM = (10, 45)
LIMIT = .80
SMALL = .68                  # the minke figure with the wider "usual" (T-2687)
PMAX = .02                   # share of link-cut worlds that may be as low
SLACK = .20                  # the first 10 s after arrival may lie this much below the ratio, no more
MOVE = 900                   # s, each track is moved by its own random amount up to this, to cut the link
WORLDS, BOOT = 999, 2000


def fetch(path):
    rows, after = {}, None
    while True:
        u = (f"https://api.obis.org/v3/occurrence?datasetid={DATASET}&size=10000"
             "&fields=id,catalogNumber,eventDate,decimalLatitude,decimalLongitude")
        if after:
            u += "&after=" + after
        for _ in range(5):
            try:
                r = json.load(urllib.request.urlopen(u, timeout=120))["results"]
                break
            except OSError as e:
                print(e)
                time.sleep(5)
        if not r:
            break
        for q in r:
            rows[int(q["catalogNumber"].split("_")[-1])] = (q["eventDate"], q["decimalLatitude"], q["decimalLongitude"])
        after = r[-1]["id"]
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["oid", "time_utc", "lat", "lon"])
        w.writerows([k, *rows[k]] for k in sorted(rows))
    print(len(rows), hashlib.sha256(open(path, "rb").read()).hexdigest())


def load(path):
    raw = open(path, "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA:
        print("WARNING: this is not the version scored in the plan")
    r = list(csv.DictReader(raw.decode().splitlines()))
    t = np.array([datetime.fromisoformat(q["time_utc"][:19]).replace(tzinfo=timezone.utc).timestamp() for q in r])
    x = (np.array([float(q["lon"]) for q in r]) + 159.95) * 102.75
    y = (np.array([float(q["lat"]) for q in r]) - 22.55) * 110.75
    d = np.diff(t)
    cut = np.flatnonzero((d < 0) | (d > 2400)) + 1      # rows are kept track by track; 40 minutes is the authors' limit
    return [(t[q], x[q], y[q]) for q in np.split(np.arange(len(t)), cut)]


def overlapping(tr):
    st, en = np.array([q[0][0] for q in tr]), np.array([q[0][-1] for q in tr])
    return [(i, int(j)) for i in range(len(tr)) for j in np.flatnonzero((st < en[i]) & (en > st[i])) if i != j]


def rows(tr, km=KM, win=WIN, speed=C, base=BASE):
    """One row per call of a neighbour that reaches a slow listener:
    observed, due, day, pair, distance, observed and due while neither whale has heard the other, listener,
    observed and due in the first 10 s after arrival"""
    out = []
    for i, j in overlapping(tr):
        ta, xa, ya = tr[i]
        tb, xb, yb = tr[j]
        d = np.hypot(np.interp(tb, ta, xa) - xb, np.interp(tb, ta, ya) - yb)
        real = tb + d / C                       # who qualifies never depends on the speed tried
        F, G = (lambda z: np.searchsorted(ta, z)), (lambda z: np.searchsorted(tb, z))
        k = ((real - EDGE >= ta[0]) & (real + EDGE <= ta[-1]) & (d >= km[0]) & (d < km[1])
             & (F(real + EDGE) - F(real - EDGE) < 8) & (G(tb + EDGE) - G(tb - EDGE) < 9))
        if not k.any():
            continue
        r, dd = real[k], d[k]
        a = tb[k] + dd / speed
        pace = (F(r + BASE[1]) - F(r + BASE[0]) + F(r - BASE[0]) - F(r - BASE[1])) / (2 * (BASE[1] - BASE[0]))
        if base != BASE:
            pace = (F(r + base[1]) - F(r + base[0]) + F(r - base[0]) - F(r - base[1])) / (2 * (base[1] - base[0]))
        trip = 2 * dd / C
        out.append(np.c_[F(a + win[1]) - F(a + win[0]), pace * (win[1] - win[0]), r // 86400,
                         np.full(len(r), min(i, j) * 1000 + max(i, j)), dd,
                         F(r) - F(r - trip), pace * trip, np.full(len(r), i),
                         F(r + 10) - F(r), pace * 10])
    return np.concatenate(out) if out else np.zeros((0, 10))


def ratio(q, o=0, e=1):
    return q[:, o].sum() / max(q[:, e].sum(), 1e-9)


def spread(q, unit, rng, o=0, e=1, n=BOOT):
    """95% range from drawing whole units again"""
    u, k = np.unique(q[:, unit], return_inverse=True)
    a, b = np.bincount(k, q[:, o]), np.bincount(k, q[:, e])
    M = rng.multinomial(len(u), np.full(len(u), 1 / len(u)), n).astype(float)
    return np.percentile((M @ a) / np.maximum(M @ b, 1e-9), [2.5, 97.5])


def moved(tr, rng):
    return [(t + rng.integers(-MOVE, MOVE + 1), x, y) for t, x, y in tr]


def verdict(tr, rng, worlds=WORLDS):
    q = rows(tr)
    r = ratio(q)
    c = [spread(q, k, rng) for k in (2, 3)]
    c = max(c, key=lambda z: z[1] - z[0])                    # day or pair, whichever is wider
    u, k = np.unique(q[:, 3], return_inverse=True)
    miss = np.bincount(k, q[:, 1] - q[:, 0])
    rest = ratio(q[q[:, 3] != u[np.argmax(miss)]])           # without the pair that carries most of the lack
    null = np.array([ratio(rows(moved(tr, rng))) for _ in range(worlds)])
    p = (1 + (null <= r).sum()) / (1 + worlds)
    un = ratio(q, 5, 6)                                      # neither whale has heard the other
    first = ratio(q, 8, 9)                                   # first 10 s after arrival: a dulled finder loses most here
    word = "undecided"
    if r <= LIMIT and c[1] < 1 and p <= PMAX and rest <= .85 and r < un and first >= r - SLACK:
        word = "wait"
    elif c[0] > SMALL:
        word = "no wait of the minke size"
    return dict(word=word, r=r, lo=c[0], hi=c[1], p=p, rest=rest, un=un, first=first, q=q, null=null)


# ---------- made-up whales. Every case starts from the real tracks moved in time, which cuts any link ----------

GRID = np.array([(a, b) for a in np.linspace(-10, 10, 4) for b in np.linspace(-29, 29, 12)])   # 48 recorders on 20 by 58 km
CALL = 1.7                   # s, length of the call (Helble et al. 2024)
TAU = 10.7                   # s, memory of the finder's background: 1000 steps of 1024 samples at 96 kHz


def finder(tr, rng, kind, reach=20., need=6):
    """Calls lost at the recorders, with the real geometry. A call is kept if `need` recorders still catch it.
    overlap: a recorder misses a call that arrives within 5 s of another whale's call, whichever is louder.
    deaf:    each arrival raises the recorder's background, which fades with TAU; a call must stand 20 dB above it.
             The loudness falls by 20 log r and a lone call is just caught at `reach` km."""
    A = [np.hypot(x[:, None] - GRID[:, 0], y[:, None] - GRID[:, 1]) for _, x, y in tr]
    keep = [np.ones(len(t), bool) for t, _, _ in tr]
    near = {}
    for i, j in overlapping(tr):
        near.setdefault(i, []).append(j)
    for i, js in near.items():
        t = tr[i][0]
        arr = t[:, None] + A[i] / C
        ok, back = A[i] <= reach, np.ones(arr.shape)
        for j in js:
            u = tr[j][0]
            for k in range(len(t)):
                m = np.flatnonzero(np.abs(u - t[k]) < 90)
                if not len(m):
                    continue
                lag = arr[k] - (u[m, None] + A[j][m] / C)
                if kind == "overlap":
                    ok[k] &= ~((np.abs(lag) < 5) & (A[j][m] <= 45)).any(0)
                else:
                    snr = 100 * (reach / np.maximum(A[j][m], 1)) ** 2
                    back[k] += (np.where(lag > 0, np.exp(-np.maximum(lag, 0) / TAU), 0) * snr * CALL / TAU).sum(0)
        if kind == "deaf":
            ok = 100 * (reach / np.maximum(A[i], 1)) ** 2 / back >= 100
        alone = (A[i] <= reach).sum(1)
        keep[i] = (ok.sum(1) >= need) | (alone < need)        # calls that were too far even alone are in the table: leave them
        keep[i][[0, -1]] = True
    return [(t[k], x[k], y[k]) for (t, x, y), k in zip(tr, keep)], 1 - np.mean(np.concatenate(keep))


def noisy(tr, rng):
    """spells of 3 to 20 minutes, a third of all time, in which half of everybody's calls are missed"""
    out, done = [None] * len(tr), {}
    for i, (t, x, y) in enumerate(tr):
        day = int(t[0] // 432000)
        for z in (day, day + 1):
            if z not in done:
                a = z * 432000 + np.cumsum(rng.uniform(6, 40, 400) * 60 + np.r_[0, rng.uniform(3, 20, 399) * 60])
                done[z] = (a, rng.uniform(3, 20, 400) * 60)
        hit = np.zeros(len(t), bool)
        for z in (day, day + 1):
            a, l = done[z]
            k = np.maximum(np.searchsorted(a, t, side="right") - 1, 0)
            hit |= (t >= a[k]) & (t < a[k] + l[k]) & (t // 432000 == z)
        keep = ~(hit & (rng.random(len(t)) < .5))
        keep[[0, -1]] = True
        out[i] = (t[keep], x[keep], y[keep])
    return out


def groups(tr):
    """tracks joined by overlap in time"""
    lab = list(range(len(tr)))
    def root(a):
        while lab[a] != a:
            a = lab[a]
        return a
    for i, j in overlapping(tr):
        lab[root(i)] = root(j)
    g = {}
    for i in range(len(tr)):
        g.setdefault(root(i), []).append(i)
    return [v for v in g.values() if len(v) > 1]


def in_step(tr, rng, turn=False):
    """All whales of a group keep one shared rhythm for hours, each with its own constant random offset (Helble et al. 2016
    saw such spells). The offset has nothing to do with sound.
    With turn=True the offset is always near half the usual gap: the whales alternate, by whatever means."""
    new = list(tr)
    for g in groups(tr):
        lead = max(g, key=lambda i: len(tr[i][0]))
        gap = np.diff(tr[lead][0])
        a, b = min(tr[i][0][0] for i in g), max(tr[i][0][-1] for i in g)
        beat = a - 3000 + np.cumsum(np.tile(gap, int((b - a + 6000) / gap.sum()) + 2))
        for i in g:
            t, x, y = tr[i]
            z = beat + (0 if i == lead else rng.uniform(*((.4, .6) if turn else (-.5, .5))) * np.median(gap)) + rng.normal(0, 20, len(beat))
            z = np.sort(z[(rng.random(len(z)) > .14) & (z > t[0]) & (z < t[-1])])
            z = np.r_[t[0], z, t[-1]]
            new[i] = (z, np.interp(z, t, x), np.interp(z, t, y))
    return new


SHAPE = np.array([.3, .65, .8, 1, 1, 1, .9, .85, .55, .45, .35, .25])    # 5 s steps from arrival: the lack in minke whales at 10 to 20 km, largest = 1


def waiting(tr, rng, share, speed=C):
    """A listener due to call within 60 s after a call reached it puts the call off by 10 to 60 s. The chance follows the
    time course of the minke whales, `share` at its deepest. Its later calls keep their own gaps from there on.
    With speed = 1e9 it waits by the moment the neighbour called, not by the arrival."""
    new = list(tr)
    for g in groups(tr):
        made = {i: [] for i in g}                 # (time, x, y) of the calls so far
        due = {i: (tr[i][0][0], 0) for i in g}
        while due:
            i = min(due, key=lambda z: due[z][0])
            now, k = due[i]
            t, x, y = tr[i]
            px, py = np.interp(now, t, x), np.interp(now, t, y)
            stay = 1.
            for j in g:
                if j == i:
                    continue
                for s, u, v in made[j][-3:]:
                    d = np.hypot(px - u, py - v)
                    lag = now - s - (d / speed if speed < 100 else 0)
                    if 5 <= d < 45 and 0 <= lag < 60:
                        stay *= 1 - share * SHAPE[int(lag // 5)]
            if rng.random() > stay:
                due[i] = (now + rng.uniform(10, 60), k)
                continue
            made[i].append((now, px, py))
            if k + 1 < len(t):
                due[i] = (now + t[k + 1] - t[k], k + 1)
            else:
                del due[i]
        for i in g:
            new[i] = tuple(np.array(z) for z in zip(*made[i]))
    return new


CASES = ["no link", "noisy minutes", "in step", "overlap", "deaf 20 km", "deaf 14 km", "deaf 11 km",
         "in step, deaf 14 km", "wait 40%", "wait 50%", "wait 60%", "wait 50% without travel time", "alternate", "wait 30%", "wait 35%"]


def make(name, tr0, rng):
    tr, lost = moved(tr0, rng), 0
    if name == "noisy minutes":
        tr = noisy(tr, rng)
    elif name.startswith("in step"):
        tr = in_step(tr, rng)
        if "deaf" in name:
            tr, lost = finder(tr, rng, "deaf", 14)
    elif name == "alternate":
        tr = in_step(tr, rng, True)
    elif name == "overlap":
        tr, lost = finder(tr, rng, "overlap", 12)
    elif name.startswith("deaf"):
        tr, lost = finder(tr, rng, "deaf", int(name.split()[1]))
    elif name.startswith("wait"):
        tr = waiting(tr, rng, int(name.split()[1][:-1]) / 100, 1e9 if "without" in name else C)
    return tr, lost


def made_up(path, runs, seed, cases):
    tr0 = load(path)
    for name in cases or CASES:
        rng = np.random.default_rng([seed, CASES.index(name)])
        words, v = {}, []
        for _ in range(runs):
            tr, lost = make(name, tr0, rng)
            z = verdict(tr, rng, 199)
            words[z["word"]] = words.get(z["word"], 0) + 1
            v.append((z["r"], z["lo"], z["hi"], z["p"] <= PMAX, z["un"], lost, z["r"] <= LIMIT, z["hi"] < 1, z["first"],
                      ratio(rows(tr, speed=1e9)), z["first"] >= z["r"] - SLACK))
        v = np.array(v, float)
        m = v.mean(0)
        print(f"{name}: {runs} runs, {words}; ratio mean {m[0]:.2f}, sd {v[:, 0].std():.2f}, mean range {m[1]:.2f} to {m[2]:.2f}, "
              f"p<=.02 in {m[3]:.2f}, ratio<=.80 in {m[6]:.2f}, range below 1 in {m[7]:.2f}; "
              f"first 10 s {m[8]:.2f}, not far below the ratio in {m[10]:.2f}; not yet heard {m[4]:.2f}; without travel time {m[9]:.2f}, "
              f"above the ratio in {np.mean(v[:, 9] > v[:, 0]):.2f}; calls lost {m[5]:.3f}", flush=True)


def effective(w):
    return w.sum() ** 2 / (w ** 2).sum()


def counts(path):
    """Supply and calls due. The due level comes from 2 to 5 minutes away; nothing here looks at the time just after an arrival."""
    tr = load(path)
    g = np.concatenate([np.diff(t) for t, _, _ in tr])
    print(f"calls {sum(len(t) for t, _, _ in tr)}, tracks {len(tr)}, shortest {min(len(t) for t, _, _ in tr)}, "
          f"gap between a whale's calls: quarter {np.percentile(g, 25):.0f}, middle {np.median(g):.0f}, three quarters {np.percentile(g, 75):.0f} s; "
          f"groups of whales calling at the same time {len(groups(tr))}")
    for km in ((3, 5), (5, 10), KM, (10, 15), (15, 20), (20, 45), (5, 45)):
        q = rows(tr, km)
        w = [np.bincount(np.unique(q[:, k], return_inverse=True)[1], q[:, 1]) for k in (3, 2)]
        print(f"{km[0]}-{km[1]} km: calls heard {len(q)}, pairs {len(w[0])}, days {len(w[1])}, listeners {len(np.unique(q[:, 7]))}, calls due in 20 s {q[:, 1].sum():.1f}, "
              f"fullest pair {w[0].max() / w[0].sum():.2f}, fullest day {w[1].max() / w[1].sum():.2f}, "
              f"worth {effective(w[0]):.0f} equal pairs and {effective(w[1]):.0f} equal days, mean distance {q[:, 4].mean():.1f} km")
    q = rows(tr)
    y = np.array([datetime.fromtimestamp(z * 86400, timezone.utc).year for z in q[:, 2]])
    print("calls due by year, 10-45 km:", ", ".join(f"{k}: {q[y == k, 1].sum():.1f}" for k in np.unique(y)))


def score(path):
    tr = load(path)
    rng = np.random.default_rng(20261224)
    v = verdict(tr, rng)
    q = v["q"]
    f = lambda z, o=0, e=1: f"{z[:, o].sum():.0f} / {z[:, e].sum():.1f} = {ratio(z, o, e):.2f}"
    def wide(z, o=0, e=1):
        if len(np.unique(z[:, 3])) < 2:
            return f(z, o, e)
        a = max((spread(z, k, rng, o, e) for k in (2, 3)), key=lambda c: c[1] - c[0])
        return f"{f(z, o, e)} ({a[0]:.2f} to {a[1]:.2f}), {len(np.unique(z[:, 3]))} pairs, {len(np.unique(z[:, 2]))} days"
    print("VERDICT:", v["word"])
    print(f"10 to 30 s after arrival, 10-45 km: {f(q)}, range {v['lo']:.2f} to {v['hi']:.2f}")
    print(f"share of {WORLDS} worlds with the link cut that are as low: p = {v['p']:.3f}; their middle {np.median(v['null']):.2f}, 5th percentile {np.percentile(v['null'], 5):.2f}")
    print(f"without the pair that carries most of the lack: {v['rest']:.2f}")
    print(f"neither whale has heard the other: {wide(q, 5, 6)}")
    print(f"first 10 s after arrival: {wide(q, 8, 9)}")
    print("planned rows that do not decide")
    for km in ((3, 5), (5, 10), (10, 15), (15, 20), (20, 45), (5, 45)):
        print(f"  {km[0]}-{km[1]} km: {wide(rows(tr, km))}")
    print(f"  usual level from the whole 300 s either side: {wide(rows(tr, base=(0, 300)))}")
    print("  arrival worked out with other speeds of sound:", ", ".join(
        f"{'at once' if c > 100 else c}: {ratio(rows(tr, speed=c)):.2f}" for c in (.75, 1, 1.25, 1.5, 2, 3, 1e9)))
    print("  10 s steps from arrival:", ", ".join(f"{a}: {ratio(rows(tr, win=(a, a + 10))):.2f}" for a in range(-60, 120, 10)))
    print("  30 s steps from arrival:", ", ".join(f"{a}: {ratio(rows(tr, win=(a, a + 30))):.2f}" for a in range(-300, 300, 30)))
    y = np.array([datetime.fromtimestamp(z * 86400, timezone.utc).year for z in q[:, 2]])
    print(f"  without 2014 (17 tracks of that year were described in 2016): {wide(q[y != 2014])}")
    late = q[:, 2] >= datetime(2017, 8, 1, tzinfo=timezone.utc).timestamp() // 86400
    print(f"  up to July 2017: {wide(q[~late])}; from August 2017: {wide(q[late])}")
    u, k = np.unique(q[:, 3], return_inverse=True)
    o, e = np.bincount(k, q[:, 0]), np.bincount(k, q[:, 1])
    print(f"  pairs with fewer calls than due {(o < e).sum()}, with more {(o > e).sum()}")
    print("  every pair (day, observed/due):", "; ".join(
        f"{datetime.fromtimestamp(q[k == i, 2][0] * 86400, timezone.utc).date()} {o[i]:.0f}/{e[i]:.1f}" for i in range(len(u))))
    late_two(tr)


def late_two(tr):
    """a call due 10 to 30 s after an arrival (last call + usual gap): was the gap doubled (lost call) or a little longer (wait)?"""
    out = {True: [], False: []}
    for i, j in overlapping(tr):
        ta, xa, ya = tr[i]
        tb, xb, yb = tr[j]
        d = np.hypot(np.interp(tb, ta, xa) - xb, np.interp(tb, ta, ya) - yb)
        a = np.sort((tb + d / C)[(d >= KM[0]) & (d < KM[1])])
        g = np.diff(ta)
        usual = np.array([np.median(np.r_[g[max(k - 2, 0):k], g[k + 1:k + 3]]) for k in range(len(g))])
        due = ta[:-1] + usual
        for s in (0, -300, -240, -180, 180, 240, 300):
            z = a + s
            z = z[(z > ta[0]) & (z + 30 < ta[-1])]
            hit = np.searchsorted(z + 10, due, side="right") > np.searchsorted(z + 30, due, side="right")
            out[s == 0].append((g / usual)[hit])
    for name, m in (("after an arrival", True), ("elsewhere", False)):
        z = np.concatenate(out[m])
        print(f"  gaps of calls due 10 to 30 s {name}: {len(z)}; 1.05 to 1.5 usual gaps {np.mean((z > 1.05) & (z < 1.5)):.2f}, "
              f"1.6 to 2.4 usual gaps {np.mean((z >= 1.6) & (z < 2.4)):.2f}")


if __name__ == "__main__":
    a = sys.argv
    if len(a) < 3:
        sys.exit(__doc__)
    if a[1] == "fetch":
        fetch(a[2])
    elif a[1] == "counts":
        counts(a[2])
    elif a[1] == "score":
        score(a[2])
    elif a[1] == "made-up":
        made_up(a[2], int(a[3]), int(a[4]), a[5:])
