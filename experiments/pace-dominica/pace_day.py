"""Do sperm whales recorded on one day off Dominica click at a more similar pace than on other days?

python3 -I experiments/pace-dominica/pace_day.py IPI_dataset.xlsx           counts and power, dates dealt at random
python3 -I experiments/pace-dominica/pace_day.py IPI_dataset.xlsx --score   the frozen score, run once after the plan is public
python3 -I experiments/pace-dominica/pace_day.py IPI_dataset.xlsx --rehearse   the same path with dates dealt at random
Needs numpy and openpyxl. Trains come from experiments/size-pace/size_pace.py (T-1646), unchanged.
"""
import collections, importlib.util, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("size_pace", HERE.parent / "size-pace/size_pace.py")
size_pace = importlib.util.module_from_spec(spec)
spec.loader.exec_module(size_pace)
APART = 60                                    # sizes in 0.0025 ms, so 60 is 0.15 ms


def read(path):
    """(sample, unit, date, recording, size, log pace, order in the recording) of every train."""
    clicks, out = size_pace.load(path), []
    names = {k[3] for k in clicks if k[2] == "sys"}
    for kind in ("sys", "1st"):
        for unit, date, rec, size, pace, start, n in size_pace.trains(clicks, kind):
            if kind == "sys" or rec not in names:           # a first-click file that is also a systematic one is left out
                out.append((kind, unit, date, rec, size, pace, start))
    return out


class Stratum:
    """Recordings of one sample, unit and year, and the pairs of recordings that hold whales of different size."""

    def __init__(self, key, rows, apart=APART, top=None):
        self.key, recs = key, sorted({r[3] for r in rows})
        self.recs = recs
        self.rec = np.array([recs.index(r[3]) for r in rows])
        self.pace = np.array([r[5] for r in rows])
        when = {r[3]: r[2] for r in rows}
        self.days = sorted(set(when.values()))
        self.day = np.array([self.days.index(when[r]) for r in recs])
        size = np.array([r[4] for r in rows])
        a, b = np.nonzero(np.triu(np.ones((len(rows),) * 2), 1))
        gap = abs(size[a] - size[b])
        keep = (self.rec[a] != self.rec[b]) & (gap >= apart) & (gap < (top or np.inf))
        self.a, self.b = a[keep], b[keep]
        lo, hi = np.minimum(self.rec[self.a], self.rec[self.b]), np.maximum(self.rec[self.a], self.rec[self.b])
        pair, self.pid = np.unique(lo * len(recs) + hi, return_inverse=True)
        self.i, self.j = pair // len(recs), pair % len(recs)
        self.n = np.bincount(self.pid, minlength=len(pair))

    def usable(self):
        same = self.day[self.i] == self.day[self.j]
        return same.any() and not same.all()

    def products(self, pace):
        """One number for each pair of recordings: the mean product of the standard paces of their trains."""
        z = (pace - pace.mean()) / pace.std()
        return np.bincount(self.pid, z[self.a] * z[self.b], len(self.i)) / self.n


def strata(rows, **k):
    group = collections.defaultdict(list)
    for r in rows:
        group[r[0], r[1], r[2][:4]].append(r)
    return [s for s in (Stratum(g, v, **k) for g, v in sorted(group.items()) if len(v) > 1) if len(s.i) and s.usable()]


def likeness(S, Q, days):
    """Mean product in pairs of one date less that in pairs of two dates; a stratum weighs by its pairs of one date."""
    top = low = 0
    for s, q, d in zip(S, Q, days):
        same = d[s.i] == d[s.j]
        if same.any() and not same.all():
            top += same.sum() * (q[same].mean() - q[~same].mean())
            low += same.sum()
    return top / low if low else 0.0


def deal(S, rng):
    return [rng.permutation(s.day) for s in S]


def chance(S, Q, seen, rng, n):
    return (1 + sum(likeness(S, Q, deal(S, rng)) >= seen - 1e-12 for _ in range(n))) / (n + 1)


def planted(S, r, rng):
    """Dates dealt at random, then a share r of the variance of pace made common to each date."""
    days, Q = deal(S, rng), []
    for s, d in zip(S, days):
        y = s.pace - s.pace.mean()
        Q.append(s.products((1 - r) ** 0.5 * y + r ** 0.5 * y.std() * rng.normal(size=len(s.days))[d][s.rec]))
    return Q, days


GRID = np.round(np.arange(0, 0.81, 0.05), 2)


def scale(S, rng, n=1000):
    """The score that each planted likeness gives, n runs each."""
    return np.array([[likeness(S, *planted(S, r, rng)) for _ in range(n)] for r in GRID])


def limits(table, seen):
    """Best planted likeness and its 95% limits: those under which a score as low, or as high, is not rarer than 2.5%."""
    fine = np.linspace(GRID[0], GRID[-1], 801)
    at = lambda v: np.interp(fine, GRID, v)
    low, high = at((table >= seen).mean(1)) >= 0.025, at((table <= seen).mean(1)) >= 0.025
    return fine[abs(at(np.median(table, 1)) - seen).argmin()], fine[low][0] if low.any() else 0.8, fine[high][-1] if high.any() else 0.0


def verdict(p, top):
    return "YES" if p <= 0.05 else "NO" if top < 0.15 else "OPEN"


def power(S, table, r, studies=400):
    rng, said = np.random.default_rng([2026, int(100 * r)]), collections.Counter()
    for _ in range(studies):
        Q, days = planted(S, r, rng)
        seen = likeness(S, Q, days)
        null = [likeness(S, Q, [rng.permutation(d) for d in days]) for _ in range(199)]
        said[verdict((1 + sum(v >= seen for v in null)) / 200, limits(table, seen)[2])] += 1
    return f"  {r:.2f}: " + ", ".join(f"{k} {said[k] / studies:.2f}" for k in ("YES", "NO", "OPEN"))


def tell(label, rows, rng, deals=1999, table=None, **k):
    S = strata(rows, **k)
    if not S:
        return print(f"{label}: no pairs")
    Q, days = [s.products(s.pace) for s in S], [s.day for s in S]
    seen = likeness(S, Q, days)
    pairs = sum(int((s.day[s.i] == s.day[s.j]).sum()) for s in S)
    dates = {(d) for s in S for d in np.array(s.days)[np.unique(s.day[s.i][s.day[s.i] == s.day[s.j]])]}
    p = chance(S, Q, seen, rng, deals)
    best, lo, hi = limits(table if table is not None else scale(S, rng, 300), seen)
    print(f"{label}: score {seen:+.3f}, likeness {best:.2f} ({lo:.2f} to {hi:.2f}), p {p:.4f}, {pairs} pairs of recordings, {len(dates)} dates")
    return p, hi


def main():
    rows, rng = read(sys.argv[1]), np.random.default_rng(2026)
    S = strata(rows)
    print(f"{len(rows)} trains, {len({r[3] for r in rows})} recordings, {len({r[2] for r in rows})} dates")
    for s in S:
        same = s.day[s.i] == s.day[s.j]
        print(f"  {s.key[0]} {s.key[1]:4}{s.key[2]}: {len(s.recs):3} recordings, {len(s.days):2} dates, {len(s.pace):3} trains, pairs of recordings {same.sum():3} on one date, {(~same).sum():3} on two")
    print(f"  all: {sum(int((s.day[s.i] == s.day[s.j]).sum()) for s in S)} pairs on one date")
    table = scale(S, rng)
    if "--rehearse" in sys.argv:
        group, new = collections.defaultdict(dict), {}
        for r in rows:
            group[r[0], r[1], r[2][:4]][r[3]] = r[2]
        for g, v in group.items():
            new.update({(g[0], rec): str(d) for rec, d in zip(v, rng.permutation(list(v.values())))})
        rows = [r[:2] + (new[r[0], r[3]],) + r[3:] for r in rows]
        print("REHEARSAL, dates dealt at random. Not a result.")
    elif "--score" not in sys.argv:
        print("dates dealt at random, then a likeness planted: share of 400 studies")
        with ProcessPoolExecutor(5) as pool:
            for line in pool.map(power, [S] * 5, [table] * 5, (0, 0.08, 0.15, 0.25, 0.44)):
                print(line)
        return
    print("VERDICT", verdict(*tell("main", rows, rng, 9999, table)))
    tell("systematic only", [r for r in rows if r[0] == "sys"], rng)
    tell("first clicks only", [r for r in rows if r[0] == "1st"], rng)
    for a, b in ((60, 120), (120, 240), (240, None)):
        tell(f"sizes {a / 400:.2f} ms apart" + (f" to {b / 400:.2f}" if b else " or more"), rows, rng, apart=a, top=b)
    for y in ("2015", "2016", "2022", "2023"):
        tell(y, [r for r in rows if r[2][:4] == y], rng)
    for u in sorted({r[1] for r in rows}):
        tell(f"without unit {u}", [r for r in rows if r[1] != u], rng, 999)
    drop = []
    for d in sorted({r[2] for r in rows}):
        T = strata([r for r in rows if r[2] != d])
        drop.append((likeness(T, [s.products(s.pace) for s in T], [s.day for s in T]), d))
    print(f"without one date: score {min(drop)[0]:+.3f} (without {min(drop)[1]}) to {max(drop)[0]:+.3f} (without {max(drop)[1]})")
    rank = []
    for g in sorted({(r[0], r[1], r[2][:4]) for r in rows}):
        v = [r for r in rows if (r[0], r[1], r[2][:4]) == g]
        o = np.argsort(np.argsort([r[5] for r in v], kind="stable"))
        rank += [r[:5] + (float(k),) + r[6:] for r, k in zip(v, o)]
    tell("ranks of pace", rank, rng)


if __name__ == "__main__":
    main()
