"""Independent integer-clock reconstruction of the nine full-history replays."""
import math
import sys
from bisect import bisect_left
from collections import defaultdict
from decimal import Decimal
from itertools import product
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import match_latency_check as ref

SECOND = 10**9
POLICIES = tuple(product(('omit', 'listed', 'add'), ('omit', 'six', 'five')))


def ns(value):
    return round(Decimal(value)*SECOND)


def reconstruct(source, policy):
    march, april = policy
    records = defaultdict(list)
    for line, r in enumerate(source, 2):
        tag = r['REC'][2:6]
        if tag not in ref.DEV or line in (52, 129) and march == 'omit' or line == 3514 and april == 'omit':
            continue
        start = ns(r['TsTo'])
        stop = 30625*SECOND if tag == '106a' else math.inf
        if start > stop:
            continue
        gaps = [ns(r[f'ICI{j}']) for j in range(1, int(r['nClicks']))]
        if line == 52 and march == 'add':
            j = min(range(len(gaps)), key=lambda j: (abs(gaps[j]-205_000_000), j))
            gaps = gaps[:j]+[93_000_000, gaps[j]-93_000_000]+gaps[j+1:]
        elif line == 129 and march == 'add':
            gaps += [172_000_000]
        elif line == 3514 and april == 'five':
            gaps = gaps[:4]
        clock, clicks = start, [start]
        for gap in gaps:
            clock += gap
            if clock-clicks[-1] >= 1_000_000:
                clicks.append(clock)
        c = ref.Coda(line, r['Whale'], start, [b-a for a, b in zip(clicks, clicks[1:])], unit=SECOND)
        if clock > stop:
            c.ok, c.end = False, math.inf
        records[ref.DEV[tag], r['REC'], stop].append(c)
    ops, cutoffs = {}, 0
    for (day, rec, stop), calls in records.items():
        by_role = defaultdict(list)
        for c in sorted(calls, key=lambda c: (c.start, c.row)):
            by_role[c.role].append(c)
        cutoffs += sum(c.ok and c.end+SECOND//2 <= stop for c in calls)
        for role, own in by_role.items():
            starts = [c.start for c in own]
            for sender, other in by_role.items():
                if sender == role:
                    continue
                for pa, a in zip(other, other[1:]):
                    u, t = a.end, a.end+SECOND//2
                    j = bisect_left(starts, t)
                    if j == 0 or t > stop or not a.ok or not pa.ok or pa.end > a.start:
                        continue
                    p = own[j-1]
                    if not p.ok or p.end >= a.start or max(t-p.start, a.start-pa.start) > 30*SECOND:
                        continue
                    q = own[j-2] if j > 1 else None
                    known = q is not None and q.ok and q.end <= u and 0 < p.start-q.start <= 30*SECOND
                    delays = [(p.start-c.end)/SECOND for c in calls
                              if c.role != role and 0 <= p.start-c.end <= 10*SECOND]
                    recent = [c for c in calls if 0 <= u-c.end <= 120*SECOND]
                    types = [ref.shape(c) for c in recent if c.ok]
                    def share(c):
                        return (types.count(ref.shape(c))+.5)/(len(types)+1)
                    features = [
                        math.log((p.start-q.start)/SECOND if known else 30), int(not known),
                        math.log(max(.001, (u-p.end)/SECOND)), math.log(max(.001, min(delays, default=10))),
                        int(not delays), math.log1p(sum(c.role == role and u-c.end <= 30*SECOND for c in recent)),
                        math.log1p(sum(u-c.end <= 10*SECOND for c in recent)), a.n,
                        math.log(max(.001, (u-a.start)/SECOND)), math.log(max(.001, mean(a.gaps)/SECOND)),
                        share(a), share(p), int(ref.shape(q) != ref.shape(p)) if known else .5,
                        int(ref.shape(a) == (5, 'R')), int(ref.shape(p) == (5, 'R')),
                    ]
                    x = own[j] if j < len(own) and own[j].start <= u+10*SECOND else None
                    key = (rec, a.row, role)
                    assert key not in ops
                    ops[key] = dict(key=key, a=a.row, p=p.row, pa=pa.row, role=role, rec=rec, date=day,
                                    x=x.row if x else 0, match=int(ref.shape(a) == ref.shape(p)),
                                    u=u, decision=t, features=features,
                                    y=math.log((x.start-u)/SECOND) if x else None)
    return ops, dict(cutoffs=cutoffs, rows=sum(len(v) for v in records.values()),
                     clicks=sum(c.n for cs in records.values() for c in cs), recs=len(records))


def first_target(rows):
    grouped = defaultdict(list)
    for r in rows:
        grouped[r['rec'], r['x']].append(r)
    return [min(v, key=lambda r: (r['decision'], r['a'])) for v in grouped.values()]


def evaluate(rows):
    dated, predictions = {}, {}
    for day in sorted({r['date'] for r in rows}):
        test = [r for r in rows if r['date'] == day]
        train = [r for r in rows if r['date'] != day]
        baseline = ref.predict(ref.fit(train, None), test, None)
        added = ref.predict(ref.fit(train, 'match'), test, 'match')
        dated[day] = (sum((r['y']-p)**2 for r, p in zip(test, baseline))/len(test),
                      sum((r['y']-p)**2 for r, p in zip(test, added))/len(test))
        for row, b, f in zip(test, baseline, added):
            predictions[row['key']] = (b, f)
    return dict(n=len(rows), dates=dated,
                base=mean(v[0] for v in dated.values()), full=mean(v[1] for v in dated.values())), predictions


def calculate(path):
    source = ref.load(path)
    panels = {p: reconstruct(source, p) for p in POLICIES}
    shared = set.intersection(*({k for k, v in ops.items() if v['x']} for ops, _ in panels.values()))
    results = {}
    for policy, (ops, stats) in panels.items():
        rows = [r for r in ops.values() if r['x']]
        common = [r for k, r in ops.items() if k in shared]
        largest = max(sorted({r['date'] for r in rows}), key=lambda d: sum(r['date'] == d for r in rows))
        selections = {'all': rows, 'first': first_target(rows), 'common': common,
                      'all_without_largest': [r for r in rows if r['date'] != largest]}
        for d in sorted({r['date'] for r in common}):
            selections['common_omit_date/'+d] = [r for r in common if r['date'] != d]
        scores = {name: evaluate(selected) for name, selected in selections.items()}
        results[policy] = dict(ops=ops, stats=stats, scores=scores)
    return results, shared


def main():
    path = Path(sys.argv[1])
    results, common = calculate(path)
    # All independent opportunities, features, targets, fits and deletions exist now.
    sys.path.insert(0, str(HERE))
    import history_replay as primary
    report, other_panels = primary.calculate(path)
    assert len(common) == report['common_keys']
    max_feature, max_prediction = 0., 0.
    compared = 0
    for policy, result in results.items():
        other, fitted = other_panels[policy]
        ours = result['ops']
        assert ours.keys() == other.keys(), policy
        for key, r in ours.items():
            o = other[key]
            for name in ('a', 'p', 'pa', 'role', 'x', 'match', 'u', 'decision'):
                assert r[name] == o[name], (policy, key, name, r[name], o[name])
            error = max(abs(a-b) for a, b in zip(r['features'], o['features']))
            max_feature = max(max_feature, error)
            assert error < 1e-7, (policy, key, error)
            if r['x']:
                assert abs(r['y']-o['y']) < 1e-7
        rr = report['policies']['/'.join(policy)]
        assert result['stats'] == dict(cutoffs=rr['counts']['cutoffs checked'],
            rows=rr['counts']['source rows'], clicks=rr['counts']['retained clicks'], recs=rr['counts']['source REC groups'])
        for name, (stats, predictions) in result['scores'].items():
            if name.startswith('common_omit_date/'):
                d = name.split('/')[1]
                other_score = rr['scores']['common_omit_date'][d]
                other_predictions = fitted['common_omit_date'][d]
            else:
                other_score = rr['scores'][name]
                other_predictions = fitted[name]
            assert stats['n'] == other_score['n']
            assert predictions.keys() == other_predictions.keys()
            for key, bp in predictions.items():
                max_prediction = max(max_prediction, *(abs(a-b) for a, b in zip(bp, other_predictions[key])))
                assert max(abs(a-b) for a, b in zip(bp, other_predictions[key])) < 1e-7
                compared += 1
            for n in ('base', 'full'):
                assert abs(stats[n]-other_score[n]) < 1e-8, (policy, name, n)
            for row in other_score['dates']:
                for j, n in enumerate(('base', 'full')):
                    assert abs(stats['dates'][row['date']][j]-row[n]) < 1e-8
        scores = result['scores']
        gain = lambda label: scores[label][0]['base']-scores[label][0]['full']
        print('/'.join(policy), 'issued', len(ours), 'scored', scores['all'][0]['n'],
              'gains all/first/common', *(f'{gain(name):+.10f}' for name in ('all', 'first', 'common')))
    assert max_feature < 1e-7 and max_prediction < 1e-7
    assert report['verdict'] == 'REPRODUCED', report['reported_discrepancies']
    print('CHECK OK: nine complete ledgers, all targets/features, all/first/common fits, largest-date and all common-date refits')
    print('common keys', len(common), 'compared prediction pairs', compared,
          'maximum feature difference', f'{max_feature:.3g}', 'maximum prediction difference', f'{max_prediction:.3g}')


if __name__ == '__main__':
    main()
