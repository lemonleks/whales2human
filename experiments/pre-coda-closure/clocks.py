"""Sweep a common offset for a deployment. Never choose a different lag per call."""
from collections import defaultdict
import csv
from decimal import Decimal as D
from math import ceil, floor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import panel
import forecast


def knots(event, center, edge):
    cue, c, r, sign = event
    low, high = D(center-edge), D(center+edge)
    points = {low, D(center), high}
    def add(shift):
        if low <= shift <= high:
            points.add(shift)
    # Mapped onset coverage, post-window record limit and two wear edges.
    add(-cue.s*sign)
    for x in (len(r.p)-1, len(r.p)-601, r.start+900, r.off-600):
        add((x-cue.t)*sign)
    # Strictly earlier sample j and nearest-even target sample k.
    for anchor, half in ((cue.s, D(0)), (cue.t, D('.5'))):
        first = floor(anchor+sign*center-edge)-1
        last = ceil(anchor+sign*center+edge)+1
        for n in range(first, last+1):
            add((n+half-anchor)*sign)
    return sorted(points)


def atoms(points):
    for i, x in enumerate(points):
        yield (x, 0), x
        if i+1 < len(points):
            yield (x, 1), (x+points[i+1])/2


def ranges(v):
    start = None
    for i, active in enumerate([*v, False]):
        if active and start is None:
            start = i
        elif not active and start is not None:
            yield f'{start/10:.1f}..{(i-1)/10:.1f}'
            start = None


def sweep(pair, inputs):
    day, _, _, off, spread = pair
    center, edge = int(10*off), int(10*spread)
    points = {D(center-edge), D(center), D(center+edge)}
    events = list(panel.events(pair, *inputs[:2]))
    updates = defaultdict(list)
    for i, ev in enumerate(events):
        cue, c, r, sign = ev
        if cue.line in panel.cfg.FLAGS or not c.covers(cue.t):
            continue
        limits = knots(ev, center, edge)
        points.update(limits)
        old = None
        for key, test in atoms(limits):
            new = panel.screen(ev, test)
            if new != old:
                updates[key].append((i, new))
                old = new
    # Between consecutive global knots the individual state of every row is fixed.
    current, at, errors = {}, {}, {}
    total = np.zeros((301, 5), dtype=int)
    smallest, largest = np.full((301, 8), 10**6), np.full((301, 8), -1)
    union, common = set(), None
    shortest, longest, segments = 301, -1, 0
    worst = {}
    repair = 0
    for key, offset in atoms(sorted(points)):
        if key not in updates and key not in ((center-edge, 0), (center, 0), (center+edge, 0)):
            continue
        segments += 1
        for i, state in updates[key]:
            if i in current:
                total -= current.pop(i)
            if state is not None:
                cue, c, r, sign = events[i]
                result = forecast.forecast(c, r, state)
                repair += int(result['leaks'].sum())
                current[i] = forecast.confusion(result)
                total += current[i]
                bad = current[i][:, [1, 3, 4]].sum(axis=1)
                if bad.any():
                    errors.setdefault(cue.line, np.zeros(301, dtype=bool))
                    errors[cue.line] |= bad.astype(bool)
        union.update(current)
        common = set(current) if common is None else common.intersection(current)
        n = len(current)
        assert n and np.all(total.sum(axis=1) == n) and total.min() >= 0
        positives = sum(bool(v[0, 0]+v[0, 1]) for v in current.values())
        assert not total[:, 4].any(), 'Nonempty abstentions need separate truth counts'
        bad = total[:, 1]+total[:, 3]+total[:, 4]
        values = np.column_stack((np.full(301, n), np.full(301, positives), total, bad))
        smallest = np.minimum(smallest, values)
        largest = np.maximum(largest, values)
        initial = next(iter(np.flatnonzero(bad)), 301)-1
        shortest, longest = min(shortest, initial), max(longest, initial)
        for k in (0, 300):
            if k not in worst or bad[k] > worst[k][0]:
                ids = sorted(events[i][0].line for i, v in current.items() if v[k, [1, 3, 4]].sum())
                worst[k] = (int(bad[k]), offset, total[k].copy(), ids)
        if key[1] == 0 and offset in (center-edge, center, center+edge):
            at[int(offset)] = total.copy()
    for shift in (-1, 0, 1):
        gates, rows = panel.panel(pair, *inputs, direction=shift)
        for r in rows:
            r['result'] = forecast.forecast(r['c'], r['r'], r['state'])
        assert np.array_equal(forecast.profile(rows)[0], at[center+edge*shift])
    print('date', day, 'knots evaluated-states common union', len(points), segments, len(common), len(union))
    print('through range s', shortest/10 if shortest >= 0 else 'none',
          longest/10 if longest >= 0 else 'none', 'repair exclusions', repair)
    print('all-offset perfect leads', *ranges(largest[:, -1] == 0))
    for k in (0, 300):
        _, offset, row, ids = worst[k]
        print('min', k, *smallest[k], 'max', *largest[k])
        print('witness lead_ticks offset_s TP FN TN FP missing lines', k, offset/10, *row, *ids)
        recalc = np.zeros(5, dtype=int)
        for event in events:
            state = panel.screen(event, offset)
            if state is not None:
                recalc += forecast.confusion(forecast.forecast(*event[1:3], state))[k]
        assert np.array_equal(row, recalc)
    for i, bad in sorted(errors.items()):
        print('possible error', i, 'leads s', *ranges(bad))
    return smallest, largest


def run(csv_path, folder, path):
    inputs = panel.load(csv_path, folder)
    print('columns | N positive TP FN TN FP missing wrong-or-missing')
    result = {pair[0]: sweep(pair, inputs) for pair in panel.cfg.PAIRS}
    result['all'] = tuple(sum(v[i] for v in result.values()) for i in (0, 1))
    low, high = result['all']
    print('joint perfect through / last / total', *forecast.runs(high[:, -1] == 0))
    for k in (0, 300):
        print('joint min', k, *low[k], 'max', *high[k])
    with path.open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        names = ['total', 'positive', *forecast.LABELS, 'errors']
        out.writerow(['group', 'lead_ticks'] + [s+'_'+a for s in ('min','max') for a in names])
        for name, (m, n) in result.items():
            for k in forecast.LEADS:
                out.writerow([name, k, *m[k], *n[k]])


if __name__ == '__main__':
    run(*map(Path, sys.argv[1:]))
