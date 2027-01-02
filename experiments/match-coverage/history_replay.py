"""Reissue and refit T-380 under nine documented complete-call readings."""
import contextlib
import hashlib
import io
import json
import math
import sys
from collections import Counter
from itertools import product
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analyze

m, audit = analyze.parent, analyze.audit
POLICIES = tuple(product(('omit', 'listed', 'add'), ('omit', 'six', 'five')))
EXPECTED = (
    (1256, 598, 658, 397, -.0015949086, -.0009843249, .0031470149),
    (1254, 596, 658, 397, -.0030460755, -.0017294607, -.0030460755),
    (1256, 598, 658, 399, -.0022502886, -.0018456160, -.0030460755),
    (1250, 599, 651, 398, -.0016020928, -.0010530399, .0031470149),
    (1248, 597, 651, 398, -.0030216714, -.0016594008, -.0030460755),
    (1250, 599, 651, 400, -.0022457454, -.0018314441, -.0030460755),
    (1250, 599, 651, 398, -.0016020928, -.0010530399, .0031470149),
    (1248, 597, 651, 398, -.0030216714, -.0016594008, -.0030460755),
    (1250, 599, 651, 400, -.0022457454, -.0018314441, -.0030460755),
)


def edited(c, march, april):
    if c.row in (52, 129) and march == 'omit' or c.row == 3514 and april == 'omit':
        return None
    gaps = list(c.gaps)
    if march == 'add' and c.row == 52:
        j = min(range(len(gaps)), key=lambda k: (abs(gaps[k]-.205), k))
        assert gaps[j] > .093
        gaps[j:j+1] = [.093, gaps[j]-.093]
        assert abs(sum(gaps)-sum(c.gaps)) <= 1e-6
    if march == 'add' and c.row == 129:
        gaps.append(.172)
    if c.row == 3514 and april == 'five':
        gaps = gaps[:4]
        assert tuple(map(analyze.ticks, gaps)) == tuple(map(analyze.ticks, c.gaps[:4]))
    return m.Coda(c.row, c.role, c.start, gaps)


def collapse(c):
    gaps, elapsed = [], 0.
    for g in c.gaps:
        elapsed += g
        if elapsed >= .001:
            gaps.append(elapsed)
            elapsed = 0.
    return m.Coda(c.row, c.role, c.start, gaps)


def panel(source, policy):
    recs = m.s01_groups(source, {t: ('dev', d) for t, d in m.DEV.items()})
    ops, stats, all_keys = {}, Counter(), []
    for (_, day, rec), raw in sorted(recs.items()):
        stop = 30625 if day == '20140416' else math.inf
        calls = []
        for c in raw:
            if c.start > stop:
                stats['after cutoff'] += 1
                continue
            changed = edited(c, *policy)
            if changed is None:
                stats['omitted rows'] += 1
                continue
            clean = collapse(changed)
            stats['removed duplicate marks'] += changed.n-clean.n
            if c.end > stop:
                clean.ok, clean.end = False, math.inf
            calls.append(clean)
            stats['source rows'] += 1
            stats['retained clicks'] += clean.n
        calls.sort(key=lambda c: (c.start, c.row))
        if calls:
            stats['source REC groups'] += 1
        for a in calls:
            t = a.end+.5
            if not a.ok or t > stop:
                continue
            offered = audit.issue(calls, a, t, stats)
            audit.cutoff_check(calls, a, t, offered)
            stats['cutoffs checked'] += 1
            for role, o in offered.items():
                # Histories are already frozen; now inspect the future target.
                x = audit.next_mark(calls, role, a.end)
                assert x is min((c for c in calls if c.role == role and t <= c.start <= a.end+10),
                                key=lambda c: (c.start, c.row), default=None)
                k = (rec, a.row, role)
                assert k not in ops
                ops[k] = dict(o, key=k, date=day, rec=rec, a=a.row, p=o['rows'][1],
                              pa=o['rows'][2], role=role, x=x.row if x else 0,
                              u=analyze.ticks(a.end), decision=analyze.ticks(t), t=t,
                              y=math.log(x.start-a.end) if x else None)
                all_keys.append((a.row, o['rows'][1], o['rows'][2], x.row if x else 0, o['match']))
    digest = hashlib.sha256(''.join('%d,%d,%d,%d,%d\n' % k for k in sorted(all_keys)).encode()).hexdigest()
    return ops, dict(stats), digest


def first(rows):
    selected = {}
    for o in sorted(rows, key=lambda o: (o['decision'], o['a'])):
        selected.setdefault((o['rec'], o['x']), o)
    return list(selected.values())


def fit_score(rows):
    predictions, dated = {}, []
    dates = sorted({o['date'] for o in rows})
    assert len(dates) >= 2
    for d in dates:
        train, test = [o for o in rows if o['date'] != d], [o for o in rows if o['date'] == d]
        base = m.predict(m.fit(train), test)
        full = m.predict(m.fit(train, 'match'), test, 'match')
        for o, b, f in zip(test, base, full):
            predictions[o['key']] = (b, f)
        b, f = mean((v-o['y'])**2 for o, v in zip(test, base)), mean((v-o['y'])**2 for o, v in zip(test, full))
        dated.append(dict(date=d, n=len(test), match=sum(o['match'] for o in test),
                          base=b, full=f, gain=b-f))
    b, f = mean(r['base'] for r in dated), mean(r['full'] for r in dated)
    slope = m.fit(rows, 'match')[0][-1]
    count = sum(r['gain'] > 0 for r in dated)
    return dict(n=len(rows), targets=len({(o['rec'], o['x']) for o in rows}),
                cues=len({o['a'] for o in rows}), recs=len({o['rec'] for o in rows}),
                base=b, full=f, gain=b-f, dates=dated, slope=slope, positive_dates=count,
                pooled_gain=sum(r['gain']*r['n'] for r in dated)/len(rows),
                original_criterion=(len(dates) >= 5 and sum(o['match'] for o in rows) >= 20
                                    and b > f and slope < 0 and count >= 5)), predictions


def differences(original, current):
    old, new = set(original), set(current)
    def loc(o):
        return dict(rec=o['rec'], date=o['date'], a=o['a'], p=o['p'], x=o['x'], role=o['role'])
    def pair(k):
        return dict(before=loc(original[k]), after=loc(current[k]))
    return dict(new_issues=[loc(current[k]) for k in sorted(new-old)],
        lost_issues=[loc(original[k]) for k in sorted(old-new)],
        new_scored=[loc(current[k]) for k in sorted(new) if current[k]['x'] and (k not in old or not original[k]['x'])],
        lost_scored=[loc(original[k]) for k in sorted(old) if original[k]['x'] and (k not in new or not current[k]['x'])],
        unresolved_to_scored=[pair(k) for k in sorted(old & new) if not original[k]['x'] and current[k]['x']],
        scored_to_unresolved=[pair(k) for k in sorted(old & new) if original[k]['x'] and not current[k]['x']],
        changed_targets=[pair(k) for k in sorted(old & new) if original[k]['x'] and current[k]['x']
                         and (original[k]['x'], original[k]['y']) != (current[k]['x'], current[k]['y'])],
        changed_inputs=[pair(k) for k in sorted(old & new)
                        if (original[k]['features'], original[k]['match']) != (current[k]['features'], current[k]['match'])])


def calculate(path):
    source = m.read_s01(path)
    panels = {p: panel(source, p) for p in POLICIES}
    original = panels['omit', 'omit'][0]
    assert panels['omit', 'omit'][2] == 'ff448825d7f8a1becfbc53b8f15a1e0e86cfb145fd70f72e6dc5366585770bbb'
    original_score, _ = fit_score([o for o in original.values() if o['x']])
    assert (len(original), original_score['n'], original_score['targets']) == (1256, 598, 397)
    assert abs(original_score['base']-.53126503) < 1e-8 and abs(original_score['full']-.53285994) < 1e-8
    common = set.intersection(*({k for k, o in v[0].items() if o['x']} for v in panels.values()))
    results, calculated = {}, {}
    for policy, (ops, counts, digest) in panels.items():
        scored = [o for o in ops.values() if o['x']]
        shared = [o for k, o in ops.items() if k in common]
        comparisons, predictions = {}, {}
        for label, rows in (('all', scored), ('first', first(scored)), ('common', shared)):
            comparisons[label], predictions[label] = fit_score(rows)
        largest = max(comparisons['all']['dates'], key=lambda r: r['n'])['date']
        comparisons['all_without_largest'], predictions['all_without_largest'] = fit_score(
            [o for o in scored if o['date'] != largest])
        comparisons['common_omit_date'] = {}
        predictions['common_omit_date'] = {}
        for d in sorted({o['date'] for o in shared}):
            comparisons['common_omit_date'][d], predictions['common_omit_date'][d] = fit_score(
                [o for o in shared if o['date'] != d])
        name = '/'.join(policy)
        results[name] = dict(policy=policy, issued=len(ops), unresolved=len(ops)-len(scored),
            counts=counts, ledger_digest=digest, scores=comparisons,
            issued_by_date=[dict(date=d, match=flag, n=sum(o['date'] == d and o['match'] == flag for o in ops.values()),
                unresolved=sum(o['date'] == d and o['match'] == flag and not o['x'] for o in ops.values()))
                for d in sorted(m.DEV.values()) for flag in (0, 1)],
            differences=differences(original, ops))
        calculated[policy] = (ops, predictions)
    discrepancies = []
    for p, expected in zip(POLICIES, EXPECTED):
        r = results['/'.join(p)]
        actual = (r['issued'], r['scores']['all']['n'], r['unresolved'], r['scores']['all']['targets'],
                  r['scores']['all']['gain'], r['scores']['first']['gain'], r['scores']['common']['gain'])
        if actual[:4] != expected[:4] or any(abs(a-b) > 1e-8 for a, b in zip(actual[4:], expected[4:])):
            discrepancies.append(dict(policy=p, observed=actual, reported=expected))
    return dict(input_sha256=m.sha256(path), common_keys=len(common), policies=results,
                reported_discrepancies=discrepancies,
                verdict='REPRODUCED' if not discrepancies else 'NOT REPRODUCED'), calculated


def synthetic():
    with contextlib.redirect_stdout(io.StringIO()):
        audit.synthetic()
    toy = m.Coda(1, 'B', 0, [.2, .0002, .1998])
    assert collapse(toy).gaps == [.2, .2]
    old = [m.Coda(i, r, s, [.1, .1]) for i, r, s in ((1, 'B', 0), (2, 'A', 1), (3, 'A', 2), (4, 'B', 4))]
    new = sorted(old+[m.Coda(5, 'B', 3, [.1, .1])], key=lambda c: (c.start, c.row))
    assert audit.next_mark(old, 'B', 2.2).row == 4 and audit.next_mark(new, 'B', 2.2).row == 5
    cue = m.Coda(6, 'A', 5, [.1, .1])
    before = audit.issue(old+[cue], cue, 5.7, Counter())['B']
    after = audit.issue(sorted(new+[cue], key=lambda c: (c.start, c.row)), cue, 5.7, Counter())['B']
    assert before['features'] != after['features']
    assert audit.next_mark(old+[m.Coda(7, 'absent', 3, [.1, .1])], 'B', 2.2).row == 4


def main():
    synthetic()
    result, _ = calculate(Path(sys.argv[1]))
    base = result['policies']['omit/omit']['scores']['all']
    assert abs(base['base']-.53126503) < 1e-8 and abs(base['full']-.53285994) < 1e-8
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
