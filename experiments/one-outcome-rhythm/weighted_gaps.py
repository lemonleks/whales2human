"""T-5115. Exact synthetic audit. Python 3.11+, no inputs or dependencies."""
from fractions import Fraction as F
from itertools import product

GROUPS = ("H", "L")
SIGNS = ("+", "-")
SETTINGS = range(4)
WEIGHTS = (F(1, 2), F(2, 3), F(3, 4), F(4, 5), F(9, 10))
MARGINS = (0, F(1, 20))
A = (None, 0, 0, None)
B = (0, None, None, 0)


def make(first):
    """Emit one outcome per assigned encounter. Setting numbers here start at 0."""
    rows = []
    for s, g, arm in product(SETTINGS, GROUPS, SIGNS):
        y = int(g == "L" and s in (1, 2) and arm == "+")
        if s == 0:
            y = first[len(rows)]
        rows.append((len(rows), g, s, arm, y))
    return rows


def check(rows, w):
    if not w or not set(w) <= set(GROUPS) or sum(w.values()) != 1 or min(w.values()) <= 0:
        raise ValueError("weights")
    keys = {(g, s, arm) for _, g, s, arm, _ in rows}
    if keys != set(product(w, SETTINGS, SIGNS)) or len(rows) != len(keys):
        raise ValueError("incomplete or invalid assignment")
    if len({r[0] for r in rows}) != len(rows):
        raise ValueError("reused encounter")
    if any(r[-1] not in (0, 1, None) for r in rows):
        raise ValueError("invalid outcome")


def totals(rows, w):
    """Exact known contribution, with a separate missing mass per arm."""
    check(rows, w)
    known = F(0)
    missing = dict.fromkeys(SIGNS, F(0))
    counts = {(s, a, y): 0 for s, a, y in product(SETTINGS, SIGNS, (0, 1, None))}
    by_group = dict.fromkeys(w, 0)
    by_setting = dict.fromkeys(SETTINGS, F(0))
    for _, g, s, arm, y in rows:
        unit = w[g] / 4
        counts[s, arm, y] += 1
        if y is None:
            missing[arm] += unit
            by_setting[s] += unit
            by_group[g] += 1
        else:
            known += unit * y * (1 if arm == "+" else -1)
    summary = (tuple(counts.values()), tuple(by_group.values()), tuple(by_setting.values()),
               sum(v*v for v in w.values()), known)
    return summary, (missing["+"], missing["-"]), (known-missing["-"], known+missing["+"])


def enumerate_bounds(rows, w):
    """Separate calculation. Complete the table, then take paired differences."""
    cells = {(g, s, arm): y for _, g, s, arm, y in rows}
    gaps = [k for k, v in cells.items() if v is None]
    scores = []
    for bits in product((0, 1), repeat=len(gaps)):
        complete = cells | dict(zip(gaps, bits))
        scores.append(sum(weight * sum(complete[g, s, "+"] - complete[g, s, "-"]
                                       for s in SETTINGS) for g, weight in w.items()) / 4)
    return (min(scores), max(scores)), len(scores)


def compare(first, h):
    w = {"H": h, "L": 1-h} if h else {"L": F(1)}
    rows = [r for r in make(first) if r[1] in w]
    summary, masses, limits = totals(rows, w)
    counted, n = enumerate_bounds(rows, w)
    if counted != limits:
        raise AssertionError((first, h, limits, counted))
    return summary, masses, limits, n


def summarize(buckets):
    return (len(buckets), sum(len(v) > 1 for v in buckets.values()),
            *(sum(len({lo > m for lo, _ in v}) == 2 for v in buckets.values())
              for m in MARGINS))


def grid(h):
    original, augmented = {}, {}
    tables = completions = 0
    for first in product((0, 1, None), repeat=4):
        summary, masses, limits, n = compare(first, h)
        original.setdefault(summary, set()).add(limits)
        augmented.setdefault((summary, masses), set()).add(limits)
        tables += 1
        completions += n
    extra = summarize(augmented)
    if any(extra[1:]) or tables != 81 or completions != 256:
        raise AssertionError((h, extra, tables, completions))
    return tables, completions, *summarize(original), *extra


def guards():
    rows = make(A)
    w = {"H": F(3, 4), "L": F(1, 4)}
    for changed, weights in ((rows[2:], w),
                             ([(0, "H", 0, "?", None)] + rows[1:], w),
                             ([(1, "H", 0, "+", None)] + rows[1:], w),
                             (rows, {"H": F(3, 4), "L": F(1, 2)})):
        try:
            totals(changed, weights)
        except ValueError:
            continue
        raise AssertionError("invalid input accepted")
    all_missing = [(i, g, s, a, None) for i, g, s, a, _ in rows]
    if totals(all_missing, w)[2] != (-1, 1):
        raise AssertionError("double failure dropped")


def main():
    guards()
    print("h | A lower upper >0 >1/20 | B lower upper >0 >1/20")
    for h in (*WEIGHTS, F(0)):
        a, b = compare(A, h), compare(B, h)
        if h and a[0] != b[0]:
            raise AssertionError("unmatched summaries")
        if h == F(3, 4) and not a[2][0] > 0 > b[2][0]:
            raise AssertionError("primary prediction failed")
        if h == F(1, 2) and a[2] != b[2]:
            raise AssertionError("equal weights failed")
        def show(bounds):
            return " ".join(map(str, (*bounds, *(int(bounds[0] > m) for m in MARGINS))))
        print(h if h else "drop-H", show(a[2]), show(b[2]), sep=" | ")
    print("h tables completions | buckets ambiguous cross0 cross1/20 | same with masses")
    for h in WEIGHTS:
        print(h, *grid(h))
    print("OK: exact agreement, four invalid inputs rejected, all unknown retained")


if __name__ == "__main__":
    main()
