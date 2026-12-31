"""T-5118. Independent scalar audit of the P5 anchor intervention.

Use the local synthetic decision archive as argument one. CSV counts go to
stdout. An optional second path receives paired estimates and 95% limits in
percentage points, in order 4 ms, 8 ms, and their difference.
"""
from collections import Counter
import csv
import io
from itertools import combinations
from pathlib import Path
import sys

import numpy as np


HEADER = ("lag,drop,arm,omit_f,omit_r,swap_f,swap_r,background,edges,both,"
          "forward,reverse,wrong,refused,abstain,loss,gain,swap_clear,swap_add,"
          "omit_clear,omit_add,s12,s13,s14,s23,s24,s34").split(",")
ARMS = ("full", "third", "free", "start", "span", "both")
FREE = ARMS.index("free")
SWITCH = ARMS.index("both")


def relations(t):
    gaps = [int(b)-int(a) for a, b in zip(t, t[1:])]
    return tuple((a > b)-(a < b) for a, b in combinations(gaps, 2))


def classify(labels, times, true_signs, tally):
    good = []
    bad = False
    for side in range(2):
        k = side+2
        if labels[k] == -1:
            tally["abstain"] += 1
            continue
        signs = relations(times[k])
        for name, actual, wanted in zip(HEADER[-6:], signs, true_signs[side]):
            if actual != wanted:
                tally[name] += 1
        if labels[k] != k or signs != true_signs[side]:
            bad = True
        else:
            good.append(side)
    if bad:
        category = "wrong"
    elif len(good) == 2:
        category = "both"
    elif good:
        category = ("forward", "reverse")[good[0]]
    else:
        category = "refused"
    tally[category] += 1
    return category == "both"


def recount(y, t, truth):
    n = len(y)
    changes = np.zeros((n, 2), dtype=np.int64)
    expected = [[relations(form) for form in pair] for pair in truth]
    rows = []
    for l, lag in enumerate((4, 8)):
        for d, drop in enumerate((4, 5)):
            counters = [Counter() for _ in ARMS]
            for i in range(n):
                read = y[i, l, d].tolist()
                valid_pairs = []
                for a, counts in enumerate(counters):
                    labels = read[a]
                    valid_pairs.append(classify(labels, t[i, l, d, a], expected[i], counts))
                    for k, field in enumerate(("background", "edges", None, None,
                                               "omit_f", "omit_r", "swap_f", "swap_r")):
                        if field is None:
                            continue
                        report = labels[k] >= 0
                        counts[field] += int(report)
                        if k >= 4 and report != (read[FREE][k] >= 0):
                            counts[field[:-2]+("_add" if report else "_clear")] += 1
                for a, result in enumerate(valid_pairs):
                    if result != valid_pairs[FREE]:
                        counters[a]["gain" if result else "loss"] += 1
                if drop == 5:
                    for side in (6, 7):
                        changes[i, l] += int(read[FREE][side] >= 0)-int(read[SWITCH][side] >= 0)
            for name, counts in zip(ARMS, counters):
                assert sum(counts[field] for field in HEADER[9:14]) == n
                assert counts["both"] == counters[FREE]["both"]-counts["loss"]+counts["gain"]
                for key in ("swap", "omit"):
                    old = counters[FREE][key+"_f"]+counters[FREE][key+"_r"]
                    new = counts[key+"_f"]+counts[key+"_r"]
                    assert old-new == counts[key+"_clear"]-counts[key+"_add"]
                rows.append([lag, drop, name]+[counts[field] for field in HEADER[3:]])
    return rows, changes


def bounds(changes):
    n = len(changes)
    assert n > 0 and n % 2 == 0
    rng = np.random.Generator(np.random.PCG64(70531891))
    weights = np.zeros((10000, 2), dtype=np.int64)
    for parity in (0, 1):
        ids = rng.integers(0, n//2, size=(10000, n//2))
        for j, draw in enumerate(ids):
            multiplicity = np.bincount(draw, minlength=n//2)
            weights[j] += multiplicity @ changes[parity::2]
    totals = [int(sum(col)) for col in changes.T]
    totals.append(totals[0]-totals[1])
    four, eight = weights.T
    for observed, boot in zip(totals, (four, eight, four-eight)):
        ordered = sorted(boot.tolist())

        def quantile(per_thousand):
            left, frac = divmod((len(ordered)-1)*per_thousand, 1000)
            return ((1000-frac)*ordered[left]+frac*ordered[left+1])/(20*n)

        yield 50*observed/n, quantile(25), quantile(975)


def main():
    if not __debug__ or len(sys.argv) not in (2, 3):
        raise SystemExit("Supply a decision archive and optionally an interval output path")
    with np.load(sys.argv[1], allow_pickle=False) as archive:
        y, t, truth = (archive[field] for field in ("label", "time", "truth"))
    assert y.shape == (len(y), 2, 2, 6, 8)
    assert t.shape == y.shape+(5,) and truth.shape == (len(y), 2, 5)
    assert np.isin(y, (-1, 0, 1, 2, 3)).all()
    rows, changes = recount(y, t, truth)
    if len(sys.argv) == 3:
        dest = Path(sys.argv[2])
        assert dest.resolve() != Path(sys.argv[1]).resolve()
        lines = [" ".join(format(u, ".15g") for u in row) for row in bounds(changes)]
        dest.write_bytes(("\n".join(lines)+"\n").encode("ascii"))
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(HEADER)
    writer.writerows(rows)
    sys.stdout.buffer.write(output.getvalue().encode("ascii"))


if __name__ == "__main__":
    main()
