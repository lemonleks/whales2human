"""Independent check from #5159's membership list. No imports from score.py."""
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "still-bouts"
report = [s.split() for s in (HERE / "result.txt").read_text().splitlines()]
values = {}
for line in (PARENT / "result.txt").read_text().splitlines():
    if line.startswith("case sw"):
        _, _, i, _, clear, start, prior, after, *_ = line.split()
        if int(clear) and int(start):
            values[i] = (Decimal(prior), Decimal(after))

# Membership, date and role come from the second manifest.
tag, role, error = {}, {}, {}
for line in (PARENT / "verify.txt").read_text().splitlines():
    view, label, *ids = line.split()
    if view.startswith("sw") and label in ("0", "1"):
        for i in ids:
            if i in values:
                tag[i], role[i] = view, int(label)
                b, y = values[i]
                error[i] = int((y - b) * 10**9)  # nanometres, exactly
assert tag.keys() == values.keys()
days = sorted({v[:-1] for v in tag.values()})
assert len(days) == 5 and len(tag) == 40 and list(role.values()).count(0) == 23


def check_numbers(expected, printed):
    assert len(expected) == len(printed)
    for value, text in zip(expected, printed):
        assert abs(value / 1e9 - float(text)) < 5.01e-10, (value, text)


def minimize(train, key):
    weights = {}
    for i in train:
        peers = [j for j in train if key(i) == key(j)]
        weights[i] = Fraction(sum(role[j] == 0 for j in peers), len(peers))
    costs = {x: sum(weights[i] * abs(error[i] - x) for i in train)
             for x in set(error[i] for i in train)}
    low = min(costs.values())
    best = [x for x in costs if costs[x] == low]
    return Fraction(min(best) + max(best), 2)


def cell(i):
    return tag[i], values[i][0].compare(Decimal(0))


def brute_force(train, test, true_loss):
    # Visit each allocation, sorting the chosen residuals directly.
    groups = defaultdict(list)
    for i in train:
        groups[cell(i)].append(i)
    choices = [combinations([error[i] for i in ids], sum(role[i] == 0 for i in ids))
               for ids in groups.values()]
    hist = Counter()
    n = sum(role[i] == 0 for i in train)
    for draw in product(*choices):
        ordered = sorted(sum(draw, ()))
        hist[ordered[(n - 1) // 2] + ordered[n // 2]] += 1
    losses = {x: sum(abs(2 * error[i] - x) for i in test) for x in hist}
    denominator = 2 * len(test)
    good = sum(hist[x] for x in hist if losses[x] <= denominator * true_loss)
    total = sum(hist.values())
    mean = Fraction(sum(hist[x] * losses[x] for x in hist), denominator * total)
    return good, total, len(hist), mean


def check(drop=None):
    scores = []
    active = [i for i in tag if tag[i][:-1] != drop]
    for index, day in enumerate(days):
        if day == drop:
            continue
        test = [i for i in active if tag[i][:-1] == day and role[i] == 0]
        assert len({tag[i] for i in test}) == 1  # one screened target tag per day
        train = [i for i in active if tag[i][:-1] != day]
        shifts = [0] + [minimize(train, key) for key in (lambda i: 0, tag.get, cell, role.get)]
        losses = [Fraction(sum(abs(error[i] - x) for i in test), len(test)) for x in shifts]
        if drop is None:
            good, total, unique, expected = brute_force(train, test, losses[-1])
            alloc = [s for s in report if s[0] == "allocations"][index]
            assert list(map(int, alloc[2::2])) == [good, total, unique]
            losses.append(expected)
            check_numbers(shifts, [s for s in report if s[0] == "shift"][index][3:])
            check_numbers(losses, [s for s in report if s[0] == "loss"][index][3:])
            for i in test:
                row = next(s for s in report if s[0] == "miss" and s[3] == i)
                check_numbers([error[i]] + [abs(error[i] - x) for x in shifts], row[4:])
            print(day, good, "of", total, flush=True)
        scores.append(losses)
    averages = [sum(col) / len(scores) for col in zip(*scores)]
    if drop is None:
        check_numbers(averages, next(s for s in report if s[0] == "screen")[4:10])
    else:
        omit = [s for s in report if s[0] == "omit"][1 + days.index(drop)]
        check_numbers(averages, omit[5:10])


check()
for day in days:
    check(day)
print("Verified 23 cases, five scored dates, their deletions and all allocations.")
