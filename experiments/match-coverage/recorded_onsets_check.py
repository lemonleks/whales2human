"""Independent integer-clock, raw-timeline and Cholesky onset replay."""
import csv
import hashlib
import math
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import match_latency_check as separate

SECOND = 10**9
EXCLUDED = (52, 129, 3514)


def ticks(value):
    return round(Decimal(value)*SECOND)


def calculate(path):
    source = separate.load(path)
    keys, observations = separate.forward(source)
    lookup, by_rec = {}, defaultdict(list)
    for line, row in enumerate(source, 2):
        if row['REC'][2:6] not in separate.DEV:
            continue
        start = ticks(row['TsTo'])
        clock = start
        retained = [clock]
        for j in range(1, int(row['nClicks'])):
            clock += ticks(row[f'ICI{j}'])
            if clock-retained[-1] >= 1_000_000:
                retained.append(clock)
        lookup[line] = dict(rec=row['REC'], role=row['Whale'], start=start, end=retained[-1])
        if line not in EXCLUDED and (row['REC'][2:6] != '106a' or start <= 30625*SECOND):
            by_rec[row['REC']].append((row['Whale'], start, line))
    observed_keys = [k for k in keys if k[3]]
    assert len(observed_keys) == len(observations) == 598
    for k, o in zip(observed_keys, observations):
        assert k[3] == o['x']
        o['key'] = k[:2]
    predictions = {}
    for d in sorted({o['date'] for o in observations}):
        train = [o for o in observations if o['date'] != d]
        test = [o for o in observations if o['date'] == d]
        base = separate.predict(separate.fit(train, None), test, None)
        cue = separate.predict(separate.fit(train, 'match'), test, 'match')
        for o, b, c in zip(test, base, cue):
            predictions[o['key']] = (b, c, o['y'])
    offers = {}
    for a, p, pa, x, match in keys:
        cue = lookup[a]
        offers[a, p] = dict(a=a, p=p, old=x, match=match, rec=cue['rec'],
                            role=lookup[p]['role'], u=cue['end'], decision=cue['end']+SECOND//2,
                            date=separate.DEV[cue['rec'][2:6]])

    def replay(extra):
        targets, changed, errors = {}, [], defaultdict(list)
        for key, o in offers.items():
            timeline = by_rec[o['rec']]+[(role, t, i) for rec, role, t, i in extra if rec == o['rec']]
            options = [(t, i) for role, t, i in timeline
                       if role == o['role'] and o['decision'] <= t <= o['u']+10*SECOND]
            stamp, x = min(options) if options else (None, 0)
            targets[key] = stamp, x
            if x != o['old']:
                changed.append((o['a'], o['p'], o['old'], x))
            if o['old']:
                b, c, old_y = predictions[key]
                y = old_y if x == o['old'] else math.log((stamp-o['u'])/SECOND)
                errors[o['date']].append(((b-y)**2, (c-y)**2))
        dated = {d: (mean(v[0] for v in values), mean(v[1] for v in values))
                 for d, values in errors.items()}
        overall = tuple(mean(v[j] for v in dated.values()) for j in (0, 1))
        return dict(targets=targets, changed=sorted(changed), dates=dated, overall=overall,
                    gain=overall[0]-overall[1])

    candidates = [(lookup[i]['rec'], lookup[i]['role'], lookup[i]['start'], i) for i in EXCLUDED]
    results = {'baseline': replay([])}
    for i, item in zip(EXCLUDED, candidates):
        results[str(i)] = replay([item])
    results['all'] = replay(candidates)
    results['absent_role'] = replay([(r, '__absent__', t, i) for r, _, t, i in candidates])
    results['shift_30s'] = replay([(r, role, t+30*SECOND, i) for r, role, t, i in candidates])
    assert not results['baseline']['changed']
    assert not results['absent_role']['changed']
    return results, source, offers, predictions


def direct_links(source, path):
    # Directly reread source rows; no primary matching helper.
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    with path.open(encoding='utf-8-sig', newline='') as stream:
        retag = list(enumerate(csv.DictReader(stream), 2))
    result = {}
    for line in EXCLUDED:
        s = source[line-2]
        matches = [(j, r) for j, r in retag if r['Tag'].lower() == s['REC'][:6].lower()
                   and Decimal(r['Whale']) == Decimal(s['Whale'])
                   and abs(ticks(r['TsTo'])-ticks(s['TsTo'])) <= 2_000_000]
        result[line] = [j for j, _ in matches]
        assert len(matches) == 1
        j, r = matches[0]
        differences = [ticks(r[f'ICI{k}'])-ticks(s[f'ICI{k}']) for k in (1, 2)]
        print('source onset', line, 'S19A', j, 'role', s['Whale'],
              'onset_delta_ns', ticks(r['TsTo'])-ticks(s['TsTo']),
              'gap_deltas_ns', differences)
    return result


def main():
    s01, s19 = map(Path, sys.argv[1:])
    results, source, offers, predictions = calculate(s01)
    matched = direct_links(source, s19)
    # The independent calculation and raw source checks finish before this import.
    sys.path.insert(0, str(HERE))
    import recorded_onsets as primary
    report = primary.run(s01, s19)
    original, tracks, _, _ = primary.reconstruct(s01)
    max_prediction_error = max(abs(predictions[o['a'], o['p']][j]-o[k])
                               for o in original if o['original_x']
                               for j, k in enumerate(('base', 'full')))
    assert max_prediction_error < 1e-8
    for label, result in results.items():
        if label == 'baseline':
            other = report['baseline']
        elif label in ('absent_role', 'shift_30s'):
            other = report['controls'][label]['score']
        else:
            scenario = report['scenarios'][label]
            other = scenario['score']
            changed = sorted((r['a'], r['p'], r['old_x'], r['new_x']) for r in scenario['changed'])
            assert changed == result['changed'], label
        for k, j in (('base', 0), ('full', 1)):
            assert abs(result['overall'][j]-other[k]) < 1e-8, (label, k)
        for row in other['dates']:
            for k, j in (('base', 0), ('full', 1)):
                assert abs(result['dates'][row['date']][j]-row[k]) < 1e-8
        assert abs(result['gain']-other['gain']) < 1e-8
        # Compare every target, including unchanged and unresolved opportunities.
        extras = []
        if label != 'baseline':
            for i in EXCLUDED:
                if label not in ('all', 'absent_role', 'shift_30s') and str(i) != label:
                    continue
                s = source[i-2]
                extras.append((s['REC'], '__absent__' if label == 'absent_role' else s['Whale'],
                               ticks(s['TsTo'])+(30*SECOND if label == 'shift_30s' else 0), i))
        primary_targets = primary.restore(original, tracks, extras)
        assert primary_targets == result['targets'], label
        assert len(result['targets']) == len(offers) == 1256
        print(label, 'changed', len(result['changed']), 'locators', result['changed'],
              'gain=%+.10f' % result['gain'])
    assert {r['s01']: [v['line'] for v in r['s19']] for r in report['candidates']} == matched
    cross = [ticks(source[3419-2][f'ICI{j}'])-ticks(source[3514-2][f'ICI{j}']) for j in range(1, 5)]
    assert cross == report['cross_tag_check']['first_four_gap_deltas_ns']
    print('CHECK OK: every target in all seven scenarios; seven-date losses; max prediction difference',
          f'{max_prediction_error:.3g}', '; all three source matches and cross-tag gap check agree')


if __name__ == '__main__':
    main()
