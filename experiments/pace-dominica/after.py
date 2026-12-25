"""Chosen after the score: can this measure see a likeness at all, and what about whales a few hours apart?

python3 -I experiments/pace-dominica/after.py IPI_dataset.xlsx
"""
import collections, importlib.util, re, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("pace_day", HERE / "pace_day.py")
p = sys.modules["pace_day"] = importlib.util.module_from_spec(spec)      # by name, so that worker processes find it
spec.loader.exec_module(p)


def table(rows):
    """Train pairs inside a stratum: values of recordings, size gap in ms, product of standard paces."""
    group = collections.defaultdict(list)
    for r in rows:
        group[r[0], r[1], r[2][:4]].append(r)
    for g, v in sorted(group.items()):
        y = np.array([r[5] for r in v])
        if len(v) < 3 or len({r[2] for r in v}) < 2:
            continue
        z = (y - y.mean()) / y.std()
        for i in range(len(v)):
            for j in range(i):
                yield g, v[i], v[j], abs(v[i][4] - v[j][4]) / 400, z[i] * z[j]


def votes(pairs):
    """Mean of the values, one vote for each recording or pair of recordings, and a range from dates drawn again."""
    cell = collections.defaultdict(list)
    for a, b, v in pairs:
        cell[tuple(sorted((a[3], b[3]))), a[2]].append(v)
    if not cell:
        return "none"
    m, d = np.array([np.mean(v) for v in cell.values()]), np.array([k[1] for k in cell])
    days, at = np.unique(d, return_inverse=True)
    w = np.random.default_rng(1).multinomial(len(days), np.ones(len(days)) / len(days), 4000)[:, at]
    lo, hi = np.percentile((w @ m) / np.maximum(w.sum(1), 1), [2.5, 97.5])
    return f"{m.mean():+.2f} ({lo:+.2f} to {hi:+.2f}), {len(m)} votes, {len(days)} dates"


def hours(rec):
    m = re.search(r"(?:_20\d{6}_|_\d{6})(\d\d)(\d\d)(\d\d)", rec)
    return int(m[1]) + int(m[2]) / 60 + int(m[3]) / 3600 if m else None


def low(a):
    """Share of 8,000 made-up studies with likeness r that score as low as the real one."""
    S, seen, r, again = a
    rng, hit = np.random.default_rng([5, int(r * 100), again]), 0
    for _ in range(8000):
        Q, days = p.planted(S, r, rng) if again else once(S, r, rng)
        hit += p.likeness(S, Q, days) <= seen
    return hit / 8000


def once(S, r, rng):
    """As planted(), but the paces are not made standard again after the common pace of a date is added."""
    days, Q = p.deal(S, rng), []
    for s, d in zip(S, days):
        z = (s.pace - s.pace.mean()) / s.pace.std()
        z = (1 - r) ** 0.5 * z + r ** 0.5 * rng.normal(size=len(s.days))[d][s.rec]
        Q.append(np.bincount(s.pid, z[s.a] * z[s.b], len(s.i)) / s.n)
    return Q, days


def main():
    rows = p.read(sys.argv[1])
    T = list(table(rows))
    apart = lambda a, b: a[3] != b[3]
    print("mean product of standard paces, 0 = strangers, 1 = the same pace; range from dates drawn again")
    for label, test in (("one recording, pulse interval within 0.05 ms (mostly one whale)", lambda a, b, g: not apart(a, b) and g < .05),
                        ("one recording, 0.15 ms or more apart", lambda a, b, g: not apart(a, b) and g >= .15 - 1e-9),
                        ("one recording, 0.30 ms or more apart", lambda a, b, g: not apart(a, b) and g >= .30 - 1e-9),
                        ("one date, two recordings, within 0.05 ms", lambda a, b, g: apart(a, b) and a[2] == b[2] and g < .05),
                        ("one date, two recordings, 0.15 ms or more apart (the vote)", lambda a, b, g: apart(a, b) and a[2] == b[2] and g >= .15 - 1e-9)):
        print(f"  {label}: {votes((a, b, v) for _, a, b, g, v in T if test(a, b, g))}")
    # the same dates drawn again for both sides, so the difference has a range of its own
    def by_date(test):
        cell = collections.defaultdict(lambda: collections.defaultdict(list))
        for _, a, b, g, v in T:
            if a[2] == b[2] and test(a, b, g):
                cell[a[2]][tuple(sorted((a[3], b[3])))].append(v)
        return {d: [np.mean(v) for v in c.values()] for d, c in cell.items()}
    for name, least in (("0.15", .15), ("0.30", .30)):
        one, two = by_date(lambda a, b, g: not apart(a, b) and g >= least - 1e-9), by_date(lambda a, b, g: apart(a, b) and g >= least - 1e-9)
        days = sorted(set(one) | set(two))
        A, B = (np.array([[sum(c.get(d, [])), len(c.get(d, []))] for d in days]) for c in (one, two))
        w = np.random.default_rng(2).multinomial(len(days), np.ones(len(days)) / len(days), 4000)
        diff = (w @ A[:, 0]) / (w @ A[:, 1]) - (w @ B[:, 0]) / (w @ B[:, 1])
        print(f"  one recording less two recordings of a date, {name} ms or more apart: {A[:, 0].sum() / A[:, 1].sum() - B[:, 0].sum() / B[:, 1].sum():+.2f} "
              f"({np.percentile(diff, 2.5):+.2f} to {np.percentile(diff, 97.5):+.2f})")
    other = [v for _, a, b, g, v in T if a[2] != b[2] and g >= .15 - 1e-9]
    print(f"  two dates, 0.15 ms or more apart: {np.mean(other):+.2f}, {len(other)} pairs of trains")
    print("2015 and 2016, where file names give the hour, 0.15 ms or more apart, by hours between the starts")
    for lo, hi in ((0, .5), (.5, 3.1), (3.1, 12)):
        sel = [(a, b, v) for _, a, b, g, v in T if apart(a, b) and a[2] == b[2] and g >= .15 - 1e-9 and hours(a[3]) is not None
               and hours(b[3]) is not None and lo <= abs(hours(a[3]) - hours(b[3])) < hi]
        print(f"  {lo} to {hi}: {votes(sel)}")
    print("how steady is a train?")
    raw = [t for kind in ("sys", "1st") for t in p.size_pace.trains(p.size_pace.load(sys.argv[1]), kind)]
    long = np.array([t[6] * np.exp(t[4]) for t in raw])
    print(f"  middle length {np.median([t[6] for t in raw]):.0f} clicks, {np.median(long):.0f} s")
    for kind, g in (("within a unit and year", lambda r: r[:2] + (r[2][:4],)), ("within a recording", lambda r: r[:2] + (r[3],))):
        c = collections.defaultdict(list)
        for r in rows:
            c[g(r)].append(r[5])
        ss, df = sum(np.var(v) * len(v) for v in c.values()), sum(len(v) - 1 for v in c.values())
        print(f"  scatter of log pace {kind}: {(ss / df) ** .5:.3f}")
    print("the upper end near 0.15: share of 8,000 made-up studies that score as low as the real one, limit 2.5%")
    S = p.strata(rows)
    seen = p.likeness(S, [s.products(s.pace) for s in S], [s.day for s in S])
    grid = (0.13, 0.15, 0.17, 0.19)
    with ProcessPoolExecutor(6) as pool:
        for again, label in ((True, "paces made standard again, as scored"), (False, "not made standard again")):
            print(f"  {label}: " + ", ".join(f"{r:.2f} {100 * v:.1f}%" for r, v in zip(grid, pool.map(low, [(S, seen, r, again) for r in grid]))))


if __name__ == "__main__":
    main()
