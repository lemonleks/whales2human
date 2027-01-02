"""Independent integer recount and a second proof of the lower bound."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from fractions import Fraction
from math import lcm
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score

M = 10**6


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.reader(f))
    col = rows[0].index
    events = {}
    for text in score.RESULT.read_text().splitlines():
        if text.startswith('case '):
            _, day, index, _, _, base, _, _, step, _, recent = text.split()
            i = int(index)
            row = rows[i-1]
            gaps = [Decimal(row[col(f'ICI{k}')]) for k in range(1, int(Decimal(row[col('nClicks')])))]
            # Smaller final/initial ratio means stronger contraction.
            ratio = Fraction(gaps[-1]) / Fraction(gaps[0])
            loss = [int(Decimal(v)*M) for v in (base, step, recent)]
            events[i] = (day, ratio, *loss)
    return events


def recount(events, ids):
    counts = Counter(events[i][0] for i in ids)
    unit = lcm(*counts.values())
    weights = {i: unit//counts[events[i][0]] for i in ids}
    buckets = defaultdict(list)
    for i in ids:
        ratio = events[i][1]
        if ratio < 1:
            buckets[ratio].append(i)
    ordered = sorted(buckets)
    chosen = set()
    for date in counts:
        # Sweep from strongest to weakest. Only training rows can set the cutoff.
        total = best = 0
        stop = None
        for ratio in ordered:
            for i in buckets[ratio]:
                d, _, a, b, _ = events[i]
                if d != date:
                    total += weights[i]*(b-a)
            if total < best:
                best, stop = total, ratio
        if stop is not None:
            chosen.update(i for i in ids if events[i][0] == date and events[i][1] <= stop)

    # h is in half-micrometres. A row's slope changes from -1 to 0
    # when the first cone reaches zero, then to +1 when the second rises.
    # If they meet above zero the slope jumps directly from -1 to +1.
    ends = {0, 2*M}
    slopes = {}
    for i in ids:
        _, _, a, b, _ = events[i]
        cross = M+a-b
        lo, hi = min(2*a, cross), max(2*(M-b), cross)
        ends.update((lo, hi))
        slopes[i] = lo, hi
    edges = sorted(ends)
    area = 2*sum(weights[i]*events[i][2] for i in ids)
    for left, right in zip(edges, edges[1:]):
        # At each height only a prefix in ratio order can still be moving.
        # Allow its size to vary freely. This can only lower the minimum.
        slope = lowest = 0
        for ratio in ordered:
            for i in buckets[ratio]:
                lo, hi = slopes[i]
                slope += weights[i]*((left >= hi) - (left < lo))
            lowest = min(lowest, slope)
        area += lowest*(right-left)
    scale = unit*len(counts)*M
    gated = sum(weights[i]*events[i][3 if i in chosen else 2] for i in ids)
    recent = sum(weights[i]*events[i][4] for i in ids)
    return chosen, Fraction(gated, scale), Fraction(recent, scale), Fraction(area, 2*scale)


def synthetic():
    c = score.Case('a', 1, 'test', 1, Fraction(1, 2), 1, 0, 1, 0)
    d = score.replace(c, day='b', line=2)
    assert score.decisions([c,d])[1] == {1,2}
    assert score.bound([c,d]) == 0
    changed = score.replace(d, travel=0, toward=1, recent=0, tempo=1)
    assert score.decisions([c,changed])[1] == {2}
    assert score.bound([c,changed]) == Fraction(1,2)
    assert score.fit([c,changed])[0] == 1
    weak = score.replace(d, x=0)
    assert score.decisions([c,weak])[1] == set()
    print('Synthetic win, tied strengths, held-target change and no correction passed.')


if __name__ == '__main__':
    synthetic()
    path = Path(sys.argv[1])
    events = read(path)
    for name, cases in score.panels(path):
        ids = {c.line for c in cases}
        selected, gated, recent, lower = recount(events, ids)
        assert selected == score.decisions(cases)[1]
        assert lower == score.bound(cases)
        damages = [events[i][3]-events[i][2] for i in selected]
        print(name, 'selected', sorted(selected), 'worse', sum(x > 0 for x in damages),
              'extra micrometres', sum(damages))
        print('gate, recent, independent bound', score.fmt([gated, recent, lower]))
