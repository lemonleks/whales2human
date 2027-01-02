"""Leave one whole recording block out on either side of the forecast."""
from forecast import by, train, score
from periods import DAYS


def assess(train_rows, rows):
    fit = train(train_rows)
    gain = score(fit, rows)[2]
    print("test group, hits/cases, gain, gain without group")
    without = []
    groups = by(rows)
    for day, sample in sorted(groups.items()):
        g = score(fit, sample)[2]
        rest = [r for r in rows if r.group != day]
        dropped = score(fit, rest)[2] if rest else None
        if dropped is not None:
            without.append(dropped)
        print(day, f"{sum(x.seven for x in sample)}/{len(sample)}", "%+.8f" % g,
              "%+.8f" % dropped if rest else "NA")
    print("refit without training date, gain")
    refits = []
    for day in sorted(DAYS.values()):
        reduced = train([r for r in train_rows if r.group != day])
        refits.append(score(reduced, rows)[2])
        print(day, "%+.8f" % refits[-1])
    if gain <= 0:
        return "failed"
    if len(groups) < 4 or min(without + refits) <= 0:
        return "inconclusive"
    return "positive"
