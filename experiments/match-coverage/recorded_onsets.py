"""Recount excluded recorded onsets on every frozen T-380 opportunity."""
import argparse
import contextlib
import csv
import hashlib
import io
import json
import math
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analyze

SECOND = 10**9
LIMIT = 2_000_000
EXCLUDED = (52, 129, 3514)
DIGEST = 'ff448825d7f8a1becfbc53b8f15a1e0e86cfb145fd70f72e6dc5366585770bbb'
S19_SHA = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
S01_SHA = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'


def ns(value):
    return round(Decimal(str(value)) * SECOND)


def read(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError('Input checksum mismatch')
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return {i: r for i, r in enumerate(csv.DictReader(stream), 2)}


def catalog(rows, retag=False):
    return {i: dict(line=i, tag=(r['Tag'] if retag else r['REC'][:6]).lower(),
                    role=str(Decimal(r['Whale']).normalize()), start=ns(r['TsTo']),
                    gaps=[ns(r[f'ICI{j}']) if r[f'ICI{j}'].strip() else None for j in (1, 2)],
                    rec=r['REC'], bout=r['Bout'].strip() if retag else '')
            for i, r in rows.items()}


def links(source, other, gaps):
    by_tag = defaultdict(list)
    for r in other.values():
        by_tag[r['tag']].append(r)
    return {i: [r['line'] for r in by_tag[s['tag']]
                if s['role'] == r['role'] and abs(s['start']-r['start']) <= LIMIT
                and (not gaps or all(a is not None and b is not None and abs(a-b) <= LIMIT
                                     for a, b in zip(s['gaps'], r['gaps'])))]
            for i, s in source.items()}


def reconstruct(path):
    m, audit = analyze.parent, analyze.audit
    source = m.read_s01(path)
    recs = m.s01_groups(source, {t: ('dev', d) for t, d in m.DEV.items()})
    log, counts, offers, timelines, keys = io.StringIO(), Counter(), [], defaultdict(list), []
    with contextlib.redirect_stdout(log):
        cleaned = list(audit.clean(recs))
    for (_, day, rec), calls, stop in cleaned:
        for c in calls:
            timelines[rec, c.role].append((analyze.ticks(c.start), c.row))
        for a in calls:
            t = a.end + .5
            if not a.ok or t > stop:
                continue
            issued = audit.issue(calls, a, t, counts)
            audit.cutoff_check(calls, a, t, issued)
            counts['cutoffs checked'] += 1
            for role in sorted(issued):
                o = issued[role]
                x = audit.next_mark(calls, role, a.end)
                key = (a.row, o['rows'][1], o['rows'][2], x.row if x else 0, o['match'])
                keys.append(key)
                offers.append(dict(o, a=a.row, p=o['rows'][1], date=day, rec=rec, role=role,
                                   original_x=x.row if x else 0, u=analyze.ticks(a.end),
                                   decision=analyze.ticks(t), t=t,
                                   rows=o['rows']+((x.row,) if x else ()),
                                   y=math.log(x.start-a.end) if x else None))
    digest = hashlib.sha256(''.join('%d,%d,%d,%d,%d\n' % k for k in sorted(keys)).encode()).hexdigest()
    assert digest == DIGEST
    assert (len(offers), sum(o['original_x'] != 0 for o in offers),
            len({o['original_x'] for o in offers if o['original_x']})) == (1256, 598, 397)
    assert counts['cutoffs checked'] == 2290
    fitted = analyze.forecasts([o for o in offers if o['original_x']])
    predictions = {(o['a'], o['p']): o for o in fitted}
    for o in offers:
        if o['original_x']:
            o.update({k: predictions[o['a'], o['p']][k] for k in ('base', 'full')})
    return offers, timelines, log.getvalue(), digest


def next_start(timeline, decision, end):
    k = bisect_left(timeline, (decision, -1))
    return timeline[k] if k < len(timeline) and timeline[k][0] <= end else (None, 0)


def restore(offers, timelines, starts):
    tracks = {k: sorted(set(v)) for k, v in timelines.items()}
    for rec, role, t, line in starts:
        tracks.setdefault((rec, role), []).append((t, line))
        tracks[rec, role] = sorted(set(tracks[rec, role]))
    targets = {}
    for o in offers:
        targets[o['a'], o['p']] = next_start(tracks.get((o['rec'], o['role']), []),
                                           o['decision'], o['u']+10*SECOND)
    return targets


def scores(offers, targets):
    dates = defaultdict(list)
    for o in offers:
        if not o['original_x']:
            continue
        start, line = targets[o['a'], o['p']]
        assert line
        y = o['y'] if line == o['original_x'] else math.log((start-o['u'])/SECOND)
        dates[o['date']].append(((o['base']-y)**2, (o['full']-y)**2))
    table = [dict(date=d, n=len(v), base=mean(x[0] for x in v), full=mean(x[1] for x in v))
             for d, v in sorted(dates.items())]
    for r in table:
        r['gain'] = r['base']-r['full']
    return dict(n=sum(r['n'] for r in table), dates=table,
                **{k: mean(r[k] for r in table) for k in ('base', 'full', 'gain')},
                delete_date={d: mean(r['gain'] for r in table if r['date'] != d) for d in dates})


def run(s01, s19):
    raw = read(s01, S01_SHA)
    source = catalog(raw)
    retag = catalog(read(s19, S19_SHA), True)
    onset = links(source, retag, False)
    forward, backward = links(source, retag, True), links(retag, source, True)
    offers, timelines, log, digest = reconstruct(s01)
    original = restore(offers, timelines, [])
    assert all(original[o['a'], o['p']][1] == o['original_x'] for o in offers)
    candidates = [(source[i]['rec'], source[i]['role'], source[i]['start'], i) for i in EXCLUDED]
    candidate_report = []
    for i in EXCLUDED:
        s, hits = source[i], onset[i]
        candidate_report.append(dict(s01=i, rec=s['rec'], role=s['role'], start_ns=s['start'],
            status='unique' if len(hits) == 1 else 'ambiguous' if hits else 'unmatched',
            s19=[dict(line=j, onset_delta_ns=retag[j]['start']-s['start'],
                      first_two_gap_deltas_ns=[b-a for a, b in zip(s['gaps'], retag[j]['gaps'])],
                      bout=retag[j]['bout']) for j in hits]))
    def anchor(o, target):
        mapped = []
        for label, i in (('A', o['a']), ('P', o['p'])):
            hits = forward[i]
            if len(hits) != 1:
                return label+' nonunique link'
            j = hits[0]
            if backward[j] != [i]:
                return label+' nonreciprocal link'
            mapped.append(retag[j]['bout'])
        if not all(mapped) or mapped[0] != mapped[1]:
            return 'A/P empty or different bouts'
        if target[1] != o['original_x']:
            hits = onset[target[1]]
            if len(hits) != 1 or retag[hits[0]]['bout'] != mapped[0]:
                return 'restored target nonunique or different bout'
        return 'eligible'
    scenarios = {}
    for label, chosen in [(str(i), [c]) for i, c in zip(EXCLUDED, candidates)]+[('all', candidates)]:
        targets = restore(offers, timelines, chosen)
        changed, cells, failures, anchor_counts = [], Counter(), [], Counter()
        for o in offers:
            t, x = targets[o['a'], o['p']]
            status = 'scored' if o['original_x'] else 'unresolved'
            diff = x != o['original_x']
            cells[o['date'], o['match'], o['rec'], status, 'changed' if diff else 'unchanged'] += 1
            reason = anchor(o, (t, x))
            anchor_counts[status, reason] += 1
            if reason != 'eligible':
                failures.append(dict(a=o['a'], p=o['p'], original=status, reason=reason))
            if diff:
                old = original[o['a'], o['p']][0]
                changed.append(dict(a=o['a'], p=o['p'], old_x=o['original_x'], new_x=x,
                    date=o['date'], rec=o['rec'], role=o['role'], match=o['match'], original=status,
                    decision_ns=o['decision'], onset_ns=t,
                    old_delay=(old-o['u'])/SECOND if old is not None else None,
                    new_delay=(t-o['u'])/SECOND, anchor=reason))
        scenarios[label] = dict(changed=changed, unchanged=len(offers)-len(changed),
            breakdown=[dict(date=d, match=m, rec=r, original=s, change=c, n=n)
                       for (d, m, r, s, c), n in sorted(cells.items())],
            anchors=[dict(original=s, reason=r, n=n) for (s, r), n in sorted(anchor_counts.items())],
            anchor_failures=failures, score=scores(offers, targets))
    controls = {}
    for label, starts in (('absent_role', [(r, '__absent__', t, i) for r, _, t, i in candidates]),
                          ('shift_30s', [(r, role, t+30*SECOND, i) for r, role, t, i in candidates])):
        targets = restore(offers, timelines, starts)
        controls[label] = dict(changed=sum(targets[o['a'], o['p']][1] != o['original_x'] for o in offers),
                               score=scores(offers, targets))
    assert controls['absent_role']['changed'] == 0
    assert abs(scenarios['all']['score']['gain'] - (-.00375730)) < 1e-8
    assert all(r['status'] == 'unique' for r in candidate_report)
    return dict(s01_sha256=analyze.parent.sha256(s01), s19_sha256=S19_SHA, ledger_digest=digest,
                offered=len(offers), scored=598, unresolved=658, distinct_targets=397,
                cleanup=log.strip(), candidates=candidate_report,
                cross_tag_check=dict(s01=[3514, 3419],
                    first_four_gap_deltas_ns=[ns(raw[3419][f'ICI{j}'])-ns(raw[3514][f'ICI{j}'])
                                               for j in range(1, 5)]),
                baseline=scores(offers, original), scenarios=scenarios, controls=controls,
                verdict='EXCLUDED ONSET REPRODUCED')


def synthetic():
    toy = [dict(a=1, p=2, rec='r', role='1', decision=SECOND, u=SECOND//2)]
    tracks = {('r', '1'): [(2*SECOND, 3)]}
    original = restore(toy, tracks, [])
    assert restore(toy, tracks, [('r', '1', 2*SECOND, 3)]) == original
    assert restore(toy, tracks, [('r', '1', 3*SECOND//2, 4)])[1, 2][1] == 4
    assert restore(toy, tracks, [('r', '1', SECOND-1, 4)]) == original


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('s01', type=Path)
    parser.add_argument('s19', type=Path)
    args = parser.parse_args()
    synthetic()
    print(json.dumps(run(args.s01, args.s19), indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
