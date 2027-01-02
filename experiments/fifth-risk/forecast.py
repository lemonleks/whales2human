"""Two fixed probability forecasts trained on earlier Dominica tags."""
from collections import defaultdict
from statistics import mean


def by(rows, key=lambda x: x.group):
    groups = defaultdict(list)
    for r in rows:
        groups[key(r)].append(r)
    return dict(groups)


def train(rows):
    def frequency(sharp, quick=None):
        outcomes = [r.seven for r in rows if r.sharp == sharp and
                    (quick is None or r.quick == quick)]
        return (sum(outcomes) + 1) / (len(outcomes) + 2)

    return {(a, b): (frequency(a), frequency(a, b))
            for a in (True, False) for b in (True, False)}


def errors(fit, case):
    a, b = fit[case.sharp, case.quick]
    return (a - case.seven)**2, (b - case.seven)**2


def score(fit, rows, pooled=False):
    if not rows:
        raise ValueError("No test cases")
    units = [rows] if pooled else by(rows).values()
    pairs = [tuple(map(mean, zip(*(errors(fit, r) for r in unit)))) for unit in units]
    a, b = map(mean, zip(*pairs))
    return a, b, a - b


def print_scores(fit, name, rows):
    print(name, "n", len(rows), "groups", len(by(rows)))
    for mode in ("group", "row"):
        print(mode, "baseline %.8f expanded %.8f gain %+.8f" %
              score(fit, rows, mode == "row"))
