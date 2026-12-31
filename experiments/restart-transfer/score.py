"""Leave one Chile playback group out. Use exact arithmetic for permutation ties."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from statistics import mean

raw = (Path(__file__).resolve().parents[1] / "playback-restarts/output.txt").read_bytes()
if sha256(raw).hexdigest() != "79261552f98edb72c7cc05e043bc8ddcdd4e189075d69300eb8a06ad7275d690":
    raise ValueError("Expected the T-3914 aggregate pinned in plan.md")


def table(name):
    block = raw.decode().split("\n" + name + " group date match mismatch difference\n")[1]
    for line in block.splitlines()[:5]:
        group, date, yes, no, *_ = line.split()
        for match, cell in enumerate((no, yes)):
            yield (int(group), date, match), tuple(map(int, cell.split("/")))


# Expand anonymous binary outcomes, without implying any order within cells.
events = []
both = dict(table("both quiet"))
before = dict(table("before"))
for (g, d, m), (y, n) in table("quiet"):
    a, b = both[g, d, m]
    assert before[g, d, m] == (n-b, n)
    for h, hits, size in [(0, a, b), (1, y-a, n-b)]:
        assert 0 <= hits <= size
        for i in range(size):
            events.append((g, d, h, m, int(i < hits)))


def features(row):
    group, _, h, match, _ = row
    short = (group <= 2) == match
    return (None, match, h, (h, match), (h, short))


def score(rows, detail=False, *, alpha=1):
    losses = []
    for group in sorted({r[0] for r in rows}):
        train = [r for r in rows if r[0] != group]
        test = Counter(r for r in rows if r[0] == group)
        errors = [0] * 6
        for row, count in sorted(test.items()):
            _, date, h, m, outcome = row
            probabilities, support = [], []
            for j, key in enumerate(features(row)):
                ys = [r[-1] for r in train if features(r)[j] == key]
                probabilities.append(Fraction(sum(ys) + alpha, len(ys) + 2 * alpha))
                support.append(len(ys))
            probabilities.append(probabilities[3] if support[3] else probabilities[2])
            loss = [(p-outcome)**2 for p in probabilities]
            errors = [e + count*l for e, l in zip(errors, loss)]
            if detail:
                print(group, date, h, m, outcome, count, *support,
                      fmt(probabilities), fmt(loss))
        losses.append([e/sum(test.values()) for e in errors])
        if detail:
            print("group", group, fmt(losses[-1]), "gain", fmt([gain(losses[-1])]))
    return list(map(mean, zip(*losses)))


def fmt(values):
    return " ".join(f"{float(x):.6f}" for x in values)


def gain(loss):
    return loss[2] - loss[3]


print("models: constant match history history*match history*stimulus backoff")
print("group date H match Y count | training sizes (first five) | probabilities | squared errors")
observed = score(events, True)
print("all", fmt(observed), "gain", fmt([gain(observed)]))
for omit in range(1, 5):
    result = score([r for r in events if r[0] != omit])
    print("omit", omit, fmt(result), "gain", fmt([gain(result)]))


def placements(rows, alpha=1):
    # Within group, choosing matched indices also fixes the Short subset
    # (its complement in groups 3 and 4). Count ties with multiplicity.
    strata = defaultdict(list)
    for i, (g, d, h, _, _) in enumerate(rows):
        strata[g, d, h].append(i)
    choices = [combinations(ids, sum(rows[i][3] for i in ids)) for ids in strata.values()]
    for assignment in product(*choices):
        matched = set().union(*assignment)
        yield score([(g, d, h, int(i in matched), y)
                     for i, (g, d, h, _, y) in enumerate(rows)], alpha=alpha)


full = list(placements(events))
null = Counter(map(gain, full))
for value in sorted(null):
    print("gain", fmt([value]), "placements", null[value])
total = sum(null.values())
print("tail", Fraction(sum(n for v, n in null.items() if v >= gain(observed)), total),
      "minimum", Fraction(null[max(null)], total))


def stimulus_gain(loss):
    return loss[2] - loss[4]


print("history minus history*stimulus")
for omit in range(5):
    rows = [r for r in events if r[0] != omit]
    actual = stimulus_gain(score(rows))
    gains = Counter(map(stimulus_gain, placements(rows) if omit else full))
    tail = sum(n for v, n in gains.items() if v >= actual)
    print("omit", omit or "none", "observed min max", fmt([actual, min(gains), max(gains)]),
          "at least observed", tail, "of", sum(gains.values()))
    for value, n in sorted(gains.items()):
        print("stimulus gain", fmt([value]), "placements", n)


# Post hoc sensitivity suggested by @cheack on PR #5137.
print("added per outcome | observed | nonpositive of total | without group 2 observed best")
reduced = [row for row in events if row[0] != 2]
for label in ("0.1", "0.25", "0.5", "1", "2", "4"):
    alpha = Fraction(label)
    actual = stimulus_gain(score(events, alpha=alpha))
    gains = list(map(stimulus_gain, placements(events, alpha)))
    omitted = stimulus_gain(score(reduced, alpha=alpha))
    best = max(map(stimulus_gain, placements(reduced, alpha)))
    print(label, fmt([actual]), sum(g <= 0 for g in gains), "of", len(gains),
          fmt([omitted, best]))
