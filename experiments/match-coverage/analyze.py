"""Fixed T-380 score under unknown earlier returns; standard library only."""
import argparse
import contextlib
import hashlib
import io
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import match_latency as parent
import match_latency_audit as audit

SECOND = 10**9


def ticks(t):
    return round(t * SECOND)


def loss_gain(base, full, y):
    return (base - y)**2 - (full - y)**2


def reconstruct(path):
    source = parent.read_s01(path)
    recs = parent.s01_groups(source, {t: ('dev', d) for t, d in parent.DEV.items()})
    log = io.StringIO()
    with contextlib.redirect_stdout(log):
        scored = audit.forward(recs)  # includes parent key digest and cutoff tests
        clean = list(audit.clean(recs))
    lookup, tracks = {}, defaultdict(list)
    for (_, day, rec), calls, _ in clean:
        for c in calls:
            lookup[c.row] = c
            tracks[rec, c.role].append((ticks(c.start), ticks(c.end) if math.isfinite(c.end) else math.inf))
    for o in scored:
        if len(o['features']) != 15:
            raise ValueError('Expected 13 history features plus two existing shape flags')
        a, p = lookup[o['rows'][3]], lookup[o['rows'][1]]
        o.update(a=a.row, p=p.row, x=o['rows'][-1], role=p.role,
                 u=ticks(a.end), decision=ticks(o['t']), target=ticks(lookup[o['rows'][-1]].start))
    if len(scored) != 598:
        raise ValueError('Parent scored denominator changed')
    return scored, tracks, log.getvalue()


def forecasts(ops):
    out = []
    for day in sorted({o['date'] for o in ops}):
        train = [o for o in ops if o['date'] != day]
        test = [o for o in ops if o['date'] == day]
        base = parent.predict(parent.fit(train), test)
        full = parent.predict(parent.fit(train, 'match'), test, 'match')
        out.extend(dict(o, base=b, full=f) for o, b, f in zip(test, base, full))
    b, f = (mean(mean((o[k]-o['y'])**2 for o in out if o['date'] == d)
                      for d in sorted({o['date'] for o in out})) for k in ('base', 'full'))
    if abs(b - .53126503) > 1e-8 or abs(f - .53285994) > 1e-8:
        raise ValueError(f'Parent scores changed: {b}, {f}')
    return out


def measure(rows):
    by_day = defaultdict(list)
    for o in rows:
        by_day[o['date']].append(o)
    table = []
    for d, items in sorted(by_day.items()):
        base, full = (mean((o[k]-o['y'])**2 for o in items) for k in ('base', 'full'))
        ends = [[loss_gain(o['base'], o['full'], z) for z in (math.log(.5), o['y'])]
                for o in items]
        table.append(dict(date=d, n=len(items), matched=sum(o['match'] for o in items),
                          base=base, full=full, gain=base-full,
                          lower=mean(min(e) for e in ends), upper=mean(max(e) for e in ends)))
    overall = {k: mean(r[k] for r in table) for k in ('base', 'full', 'gain', 'lower', 'upper')}
    overall['n'] = len(rows)
    overall['targets'] = len({(o['rec'], o['x']) for o in rows})
    overall['dates'] = table
    overall['delete_date'] = {d: mean(r['gain'] for r in table if r['date'] != d) for d in by_day}
    return overall


def candidates(rows, tracks):
    proposed = {(o['rec'], o['role'], o['decision'] + SECOND//1000) for o in rows}
    allowed = []
    rejected = Counter()
    for rec, role, start in sorted(proposed):
        if any(start <= end and start + 40_000_000 >= begin for begin, end in tracks[rec, role]):
            rejected['overlaps recorded same-role call'] += 1
        elif not any(o['rec'] == rec and o['role'] == role and
                     o['decision'] <= start < o['target'] for o in rows):
            rejected['no earlier target'] += 1
        else:
            allowed.append((rec, role, start))
    return allowed, dict(rejected)


def insertion(rows, candidate, original):
    rec, role, start = candidate
    counts = Counter(o['date'] for o in rows)
    dated_gain = {d: mean(loss_gain(o['base'], o['full'], o['y'])
                          for o in rows if o['date'] == d) for d in counts}
    change, affected = 0.0, []
    for o in rows:
        if (o['rec'], o['role']) != (rec, role) or not o['decision'] <= start < o['target']:
            continue
        new_y = math.log((start - o['u']) / SECOND)
        before = loss_gain(o['base'], o['full'], o['y'])
        after = loss_gain(o['base'], o['full'], new_y)
        change += (after-before) / counts[o['date']] / len(counts)
        dated_gain[o['date']] += (after-before) / counts[o['date']]
        affected.append(dict(a=o['a'], p=o['p'], x=o['x'], match=o['match'],
                             old_delay=math.exp(o['y']), new_delay=math.exp(new_y),
                             contribution=(after-before) / counts[o['date']] / len(counts)))
    return dict(rec=rec, role=role, start_ns=start, gain=original+change,
                changed=len(affected), affected=affected,
                positive_dates=sum(g > 0 for g in dated_gain.values()))


def analyze(rows, tracks):
    primary = measure(rows)
    selected = {}
    for o in sorted(rows, key=lambda v: (v['decision'], v['a'])):
        selected.setdefault((o['rec'], o['x']), o)
    unique = measure(list(selected.values()))
    grid, rejected = candidates(rows, tracks)
    trials = [insertion(rows, c, primary['gain']) for c in grid]
    lo = min(trials, key=lambda r: (r['gain'], r['rec'], r['role'], r['start_ns']))
    hi = max(trials, key=lambda r: (r['gain'], r['rec'], r['role'], r['start_ns']))
    wrong = [insertion(rows, (r['rec'], '__absent_role__', r['start_ns']), primary['gain'])['gain']
             for r in (lo, hi)]
    if wrong != [primary['gain'], primary['gain']]:
        raise ValueError('Wrong-role control changed score')
    fingerprint = hashlib.sha256(''.join(
        f"{o['a']},{o['p']},{o['x']},{o['base']:.7f},{o['full']:.7f}\n"
        for o in sorted(rows, key=lambda v: (v['a'], v['p'], v['x']))).encode()).hexdigest()
    return dict(primary=primary, distinct_target_fixed_fits=unique, proposed=len(grid)+sum(rejected.values()),
                candidates=len(grid), rejected=rejected, minimum=lo, maximum=hi,
                positive_candidates=[r for r in trials if r['gain'] > 0],
                positive=sum(r['gain'] > 0 for r in trials),
                negative=sum(r['gain'] < 0 for r in trials), wrong_role=wrong,
                verdict='SIGN NOT ROBUST' if lo['gain'] < 0 < hi['gain'] else 'NO ONE-START REVERSAL FOUND',
                prediction_fingerprint=fingerprint)


def synthetic():
    for b, f in ((1., 1.), (2., 1.)):
        ends = [loss_gain(b, f, z) for z in (math.log(.5), math.log(10))]
        for j in range(11):
            z = math.log(.5)+(math.log(10)-math.log(.5))*j/10
            assert min(ends)-1e-12 <= loss_gain(b, f, z) <= max(ends)+1e-12
        if b == f:
            assert ends == [0., 0.]
    assert loss_gain(2, 1, 1) > 0  # a planted prediction advantage is detectable
    toy = [dict(rec='r', role='B', decision=500_000_000, target=2*SECOND, u=0,
                y=math.log(2), base=1., full=0., date='d', a=i, p=1, x=3, match=1) for i in (4, 5)]
    assert insertion(toy, ('r', 'B', 501_000_000), 0)['changed'] == 2
    assert insertion(toy, ('r', 'C', 501_000_000), 0)['gain'] == 0
    print('synthetic: affine bounds, equal predictions, planted advantage, shared targets, wrong role OK')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('s01', type=Path)
    args = parser.parse_args()
    synthetic()
    ops, tracks, log = reconstruct(args.s01)
    print('S01 SHA256', parent.sha256(args.s01))
    print(log, end='')
    result = analyze(forecasts(ops), tracks)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
