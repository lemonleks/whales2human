"""Try a direct reversal of labeled versus pooled absolute error on certain targets."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from random import Random
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from exchange import assign, cycles
from swapcheck import fold
from targets import repair, inputs, losses, groups, NANO


def optimize(rows, starts, targets, limit):
    dates = sorted({rows[i].day for i in targets})
    pairs = [p for g in repair.sample.groups(rows, True) for p in combinations(g, 2)]
    rng = Random(5216)
    best = None
    for start, names in enumerate(starts):
        names = names.copy()

        def refit():
            keys = [(r.kind, s) for r, s in zip(rows, names)]
            return [fold(rows, keys, d, targets) for d in dates]

        fits = refit()
        current = mean(f() for f in fits)
        for step in range(1, 11):
            tried = moved = 0
            rng.shuffle(pairs)
            for i, j in pairs:
                if names[i] == names[j]:
                    continue
                tried += 1
                after = mean(f(i, j) for f in fits)
                if after > current + F(1, 10**12):
                    names[i], names[j] = names[j], names[i]
                    current = after
                    fits = refit()
                    assert current == mean(f() for f in fits)
                    moved += 1
                    if current >= limit:
                        break
            print("search", start, step, tried, moved, current*NANO//1, flush=True)
            if best is None or current > best[0]:
                best = current, names.copy()
            if not moved or current >= limit:
                break
        if current >= limit:
            break
    return best


def run(rows):
    targets = {i for _, ids, sure, *_ in groups(rows) if sure for i in ids}
    dates = sorted({rows[i].day for i in targets})
    assert len(targets) == 283 and len(dates) == 6

    def daily(names):
        out = losses(rows, names)
        return [mean(pair[1] for i, pair in out[d].items() if i in targets) for d in dates]

    listed = [r.name for r in rows]
    earlier = assign(rows, (HERE/"cycles.txt").read_text(encoding="ascii"))
    pooled = daily([0]*len(rows))
    score, names = optimize(rows, [listed, earlier], targets, mean(pooled))
    assert assign(rows, cycles(rows, names)) == names
    assert all(listed[i] == names[i] for i in targets)
    initial, final = daily(listed), daily(names)
    assert mean(final) == score
    print("changed labels, changed labels on targets", sum(a != b for a, b in zip(listed, names)),
          sum(listed[i] != names[i] for i in targets))
    print("date listed pooled reassigned (absolute error with tempo, billionths down)")
    for d, values in zip(dates, zip(initial, pooled, final)):
        print(d, *(z*NANO//1 for z in values))
    print("all", *(mean(col)*NANO//1 for col in (initial, pooled, final)))
    print("reversal" if score > mean(pooled) else "tie" if score == mean(pooled) else "open")
    results = losses(rows, names)
    base = mean(mean(results[d][i][0] for i in results[d] if i in targets) for d in dates)
    print("gain over own baseline after reassignment", (base-score)*NANO//1)
    # Post hoc sensitivity of the same fitted predictions to evaluation weights.
    weights = [sum(rows[i].day == d for i in targets) for d in dates]
    print("target weighting, pooled and reassigned errors",
          *(sum(w*v for w, v in zip(weights, col))*NANO//sum(weights) for col in (pooled, final)))
    print("left-out test date, pooled minus reassigned without refit")
    for d in dates:
        print(d, mean(u-v for t, u, v in zip(dates, pooled, final) if d != t)*NANO//1)
    print("cycles")
    print(cycles(rows, names))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    raw, links = inputs(sys.argv[1:])
    a, b = (repair.panel(s, links) for s in raw)
    assert a == b
    run(a)
