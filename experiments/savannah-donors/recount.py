"""A second count of the decisive numbers of plan.md. Standard library only, no code shared with score.py.

    python3 -I experiments/savannah-donors/recount.py [RESULTS]"""
import csv, datetime, gzip, sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path


def is_odd(stamp):
    day = datetime.datetime.strptime(stamp[:8], "%Y%m%d").date()
    return ((day - datetime.date(1970, 1, 1)).days // 7) % 2 == 1


def mean(values):
    values = list(values)
    return sum(values) / Fraction(len(values))


def tally(cells, unit, other):
    """For each unit: [odd finds, odd pairs, even finds, even pairs]."""
    t = defaultdict(lambda: [0, 0, 0, 0])
    for c in cells:
        k = 0 if is_odd(c[other]) else 2
        t[c[unit]][k] += c[2]
        t[c[unit]][k + 1] += 1
    return t


def contrast(t):
    return mean(Fraction(a, b) - Fraction(c, d) for a, b, c, d in t.values() if b and d)


def per_donor(cells):
    return {d: Fraction(a + c, b + e) for d, (a, b, c, e) in tally(cells, 1, 0).items()}


def show(x):
    return f"{float(x) * 100:.1f}"


def main(folder):
    with gzip.open(Path(folder) / "pairs.csv.gz", "rt") as f:
        cells = [(r["recording"], r["donor"], int(float(r["score"]) >= 3.6 and float(r["off"]) <= 5), r["original"])
                 for r in csv.DictReader(f) if r["excluded"] == ""]
    print(f"kept {len(cells)}, found {sum(c[2] for c in cells)}, original found {sum(c[2] for c in cells if c[3] == '1')}")
    d, h = contrast(tally(cells, 0, 1)), contrast(tally(cells, 1, 0))
    print(f"D {show(d)} H {show(h)} source " + ("unsettled" if d == h or max(d, h) <= 0 else "donors" if d > h else "hosts"))
    rates = per_donor(cells)
    days = defaultdict(list)
    for name, r in rates.items():
        days[name[:8]].append(r)
    print(f"each donor once {show(mean(rates.values()))}, each donor day once {show(mean(mean(v) for v in days.values()))}")
    checks = [mean(rates.values())]
    for day in sorted(days):
        rest = [c for c in cells if c[1][:8] != day]
        checks.append(mean(per_donor(rest).values()))
        print(f"without {day}: {show(checks[-1])}, D {show(contrast(tally(rest, 0, 1)))}, H {show(contrast(tally(rest, 1, 0)))}")
    print("verdict: " + ("fragile" if min(checks) < Fraction(80, 100) else "holds up"))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent / "results")
