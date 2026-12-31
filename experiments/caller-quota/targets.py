"""Check all quotas when scored calls are held fixed, or only sure targets count."""
from collections import Counter, defaultdict
from csv import DictReader
from fractions import Fraction as F
from io import StringIO
from itertools import permutations, product
from pathlib import Path
from random import Random
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"caller-repairs")]
import repair
from direct import fit

NANO = 10**9
SHARED = "6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2"


def inputs(paths):
    repair.pinned(Path(repair.cp.__file__),
                  "035eefd4eb9d22699957376f16b18397bf36d0d5a08e6cc4f4ae45c5d610122b", True)
    data = [repair.pinned(Path(s), pin) for s, pin in zip(paths, repair.PINS[2:4], strict=True)]
    links = [repair.links(s) for s in data]
    assert links[0] == links[1] and len(links[0]) == 462
    return data, links[0]


def exclude():
    text = repair.pinned(HERE.parents[1]/"tools"/"shared-clicks.csv", SHARED, True)
    flagged = {int(row[key]) for row in DictReader(StringIO(text)) if row["table"] == "S19A"
               for key in ("line", "other_line")}
    # T-4592 kept each first part in place, then appended new parts in source order.
    raw = repair.pinned(HERE.parent/"s19a-rows"/"rows.csv", repair.PINS[4], True)
    parents = [int(r["line"]) for r in DictReader(StringIO(raw)) for _ in r["clicks"].split()[1:]]
    assert len(parents) == 27 and max(flagged) <= 3934
    extra = {i for i, line in enumerate(parents, 3935) if line in flagged}
    print("shared mark lines and additional parts", len(flagged), len(extra))
    return flagged | extra


def groups(rows):
    cells = defaultdict(lambda: defaultdict(list))
    count = Counter()
    for i, r in enumerate(rows):
        cells[r.kind][r.day].append(i)
        count[r.kind, r.name] += 1
    for kind, days in cells.items():
        quota = {d: Counter(rows[i].name for i in g) for d, g in days.items()}
        eligible = {d: {s for s, k in q.items() if count[kind, s]-k >= 2} for d, q in quota.items()}
        for d, g in days.items():
            if eligible[d]:
                name, = eligible[d]  # verify uniqueness, do not assume it on new data
                test = [i for i in g if rows[i].name == name]
                yield d, test, len(test) == len(g), name, days, quota, eligible


def worst_error(train, held, n, b):
    """Absolute error is convex on the whole polygon. Its vertices suffice."""
    def total(x, y):
        p, q = x.numerator, x.denominator
        numer = sum(abs((n*r.y-y)*q*10**6-b*(q*n*r.x-p)) for r in held)
        return F(numer, n*q*10**18)
    return max(total(x, y) for x, y in repair.hull_gain.vertices(train, [], n))


def bound(rows, ends, fixed):
    """Return per-date bounds and the same fixed scoring indices for every assignment."""
    result = defaultdict(lambda: [0, 0])
    errors = defaultdict(lambda: [F(), F()])
    ids = defaultdict(list)
    variable = 0
    for day, test, certain, name, days, quota, eligible in groups(rows):
        if not fixed and not certain:
            continue
        train = []
        for d, g in days.items():
            k = quota[d][name]
            if d == day or k == 0:
                continue
            choices = [rows[i] for i in g if not fixed or
                       ((rows[i].name in eligible[d]) == (name in eligible[d]))]
            assert len(choices) >= k
            train.append((choices, k))
        n = sum(k for candidates, k in train)
        assert n >= 2
        if any(len(v) > k for v, k in train):
            variable += len(test)
        ids[day].extend(test)
        for j, b in enumerate(ends[day]):
            held = [rows[i] for i in test]
            costs = repair.hull_gain.costs(train, held, n, b)
            result[day][j] += min(map(sum, costs))
            errors[day][j] += worst_error(train, held, n, b)
    lower = {d: F(min(v), len(ids[d])*NANO) for d, v in result.items()}
    upper = {d: max(v)/len(ids[d]) for d, v in errors.items()}
    return lower, ids, variable, upper


def losses(rows, labels):
    by_day = defaultdict(dict)
    for d in sorted({r.day for r in rows}):
        slope, centers = fit(rows, labels, d)
        for i, r in enumerate(rows):
            key = r.kind, labels[i]
            if r.day == d and key in centers:
                x, y = centers[key]
                error = r.y-y
                by_day[d][i] = (abs(error)/10**12, abs(error-slope*(r.x-x))/10**12)
    gain, _ = repair.check(rows, labels)
    assert {i: a-b for v in by_day.values() for i, (a, b) in v.items()} == gain
    return by_day


def compare(rows):
    orig, slopes = repair.check(rows, [r.name for r in rows])
    pooled, _ = repair.check(rows, [0]*len(rows))
    pooled_errors = losses(rows, [0]*len(rows))
    adverse = {}
    if len(rows) == 1318:
        from exchange import assign
        adverse = losses(rows, assign(rows, (HERE/"cycles.txt").read_text(encoding="ascii")))
    ranges = repair.components.slopes(rows)
    assert all(lo <= slopes[d] <= hi for d, (lo, hi) in ranges.items())
    ends = {d: repair.bounds.outward(v) for d, v in ranges.items()}
    print("dates, screened, distinct types", len(ends)-1, len(rows), len({r.kind for r in rows}))
    for fixed in (True, False):
        lo, ids, variable, upper = bound(rows, ends, fixed)
        chosen = {i for group in ids.values() for i in group}
        if fixed:
            assert chosen == orig.keys()
        assert chosen <= orig.keys() and chosen <= pooled.keys()
        print("unchanged eligibility" if fixed else "always eligible")
        print("date targets listed_gain pooled_gain lower_gain error_upper benefit_lower (billionths)")
        table = []
        benefits, witness = [], []
        for day in sorted(ids):
            values = (mean(orig[i] for i in ids[day]), mean(pooled[i] for i in ids[day]), lo[day])
            assert values[2] <= values[0]
            table.append(values)
            baseline = mean(pooled_errors[day][i][1] for i in ids[day])
            benefits.append(baseline-upper[day])
            if not fixed and adverse:
                loss = mean(adverse[day][i][1] for i in ids[day])
                assert loss <= upper[day]
                witness.append(baseline-loss)
            print(day, len(ids[day]), *(v*NANO//1 for v in values),
                  -((-upper[day]*NANO)//1), benefits[-1]*NANO//1)
        assert table
        print("all", len(chosen), *(mean(z)*NANO//1 for z in zip(*table)),
              -((-mean(upper.values())*NANO)//1), mean(benefits)*NANO//1)
        print("dates guaranteed lower error than pooling", sum(v > 0 for v in benefits))
        if witness:
            print("benefit at the known reassignment", mean(witness)*NANO//1)
        print("dates, target types, targets with potentially variable training means",
              len(ids), len({rows[i].kind for i in chosen}), variable)


def check():
    """Tiny exact T-4410 fits at every assignment, including the changing eligibility case."""
    from direct import replay
    rng = Random(4910)
    problems = total = kept = 0
    # Only label 0 of type a occurs on multiple dates. In the last layout
    # it can move on a day with zero targets, changing a training mean.
    for sizes in ((1, 1, 2), (1, 2, 2), (0, 1, 2), (2, 1, 2), (2, 1, 0)):
        for rep in range(12):
            rows = [repair.sample.Row(str(d), "a", 0 if i < k else d+1,
                                      rng.randint(-4, 4)*10**11, rng.randint(-4, 4)*10**11)
                    for d, k in enumerate(sizes) for i in range(3 if d == 0 else 2)]
            # Fixed second type ensures positive variance and at least one guaranteed target.
            rows.extend(repair.sample.Row(str(d), "b", 7, i*10**11, (i+d)*10**11)
                        for d in range(3) for i in (0, 1))
            options = [set(permutations([rows[i].name for i in ids]))
                       for ids in repair.sample.groups(rows, True)]
            original = replay(rows, [r.name for r in rows])[1]
            labels = [[i for g in assignment for i in g] for assignment in product(*options)]
            trials = [replay(rows, z)[1] for z in labels]
            ends = {}
            for d in {r.day for r in rows}:
                values = [fit(rows, z, d)[0] for z in labels]
                ends[d] = repair.bounds.outward((min(values), max(values)))
            for fixed in (True, False):
                lower, ids, _, upper = bound(rows, ends, fixed)
                selected = [z for z in trials if not fixed or z.keys() == original.keys()]
                assert {i for group in ids.values() for i in group} == set.intersection(*map(set, selected))
                for score in selected:
                    assert all(lower[d] <= mean(score[i] for i in group) for d, group in ids.items())
                for names, trial in zip(labels, trials):
                    if fixed and trial.keys() != original.keys():
                        continue
                    for d, group in ids.items():
                        beta, centers = fit(rows, names, d)
                        def error(i):
                            r = rows[i]
                            x, y = centers[r.kind, names[i]]
                            return abs(r.y-y-beta*(r.x-x))/10**12
                        assert mean(error(i) for i in group) <= upper[d]
                if fixed:
                    kept += len(selected)
            problems += 1
            total += len(trials)
    print("synthetic problems, assignments, same eligibility", problems, total, kept)


def main(paths):
    check()
    data, pairs = inputs(paths)
    for skip in (set(), exclude()):
        panels = [repair.panel(text, pairs, skip) for text in data]
        assert panels[0] == panels[1]
        rows = panels[0]
        print("excluding shared marks" if skip else "full repair")
        compare(rows)
        if not skip:
            print("omitting 2015-03-26 before fitting and scoring")
            compare([r for r in rows if r.day != "2015-03-26"])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    if len(sys.argv) != 3:
        raise SystemExit("targets.py split.csv s01.csv")
    main(sys.argv[1:])
