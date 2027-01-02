from collections import Counter, defaultdict
import argparse
import csv
from datetime import datetime, timedelta
from fractions import Fraction
import gzip
import hashlib
import json
import math
from pathlib import Path
import random
from statistics import mean
import subprocess


SOURCE = 'experiments/tagged-course/norway/headings.csv.gz'
PIN = '39df4cc25ff3271bc66df2bb73a8aa34e459c36d'
SHA256 = '40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b'
MIN = timedelta(minutes=1)
ACTIVE = set('CAS CAS2 HPAS HPAS_ds HPASF-C HPASS-C HPASS-D MPAS MPASS-C PAS_mf XHPAS-C XHPAS-D'.split())
SILENT = {'NSF', 'NSS'}
SKIP = {'sw19_255d', 'sw05_199a', 'sw05_199b', 'sw05_199c'}
SIMULTANEOUS = ('05_199a 05_199b 05_199c', '16_134a 16_134b 16_135a 16_136a',
                '17_182a 17_182b', '17_186a 17_186b', '19_241a 19_241b',
                '19_244a 19_245a', '19_248a 19_248b', '19_250a 19_250b',
                '19_253b 19_253c', '19_255b 19_255c 19_255d', '19_259a 19_259b')


def source():
    path = Path(SOURCE)
    raw = path.read_bytes() if path.is_file() else subprocess.check_output(['git', 'show', f'{PIN}:{SOURCE}'])
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError('Source checksum mismatch')
    rows_by_tag = defaultdict(dict)
    for row in csv.DictReader(gzip.decompress(raw).decode('utf-8').splitlines()):
        stamp = datetime.fromisoformat(row['start_utc'].replace('Z', '+00:00'))
        tag_rows = rows_by_tag[row['tag']]
        if stamp in tag_rows:
            tag_rows[stamp] = None
            continue
        try:
            depth = float(row['least_depth_m'])
        except ValueError:
            depth = math.nan
        tag_rows[stamp] = (max(depth, 0) if math.isfinite(depth) else None, row['sonar'], row['session'])
    return rows_by_tag


def components(by_tag):
    order = {tag: (min(rows), tag) for tag, rows in by_tag.items()}
    clusters = {tag: {tag} for tag in by_tag}

    def join(a, b):
        union = clusters[a] | clusters[b]
        for tag in union:
            clusters[tag] = union

    date_owner = {}
    for tag, rows in by_tag.items():
        day, end = min(rows).date(), (max(rows) + MIN - timedelta(microseconds=1)).date()
        while day <= end:
            join(tag, date_owner.setdefault(day, tag))
            day += timedelta(days=1)
    for names in SIMULTANEOUS:
        tags = [f'sw{name}' for name in names.split() if f'sw{name}' in by_tag]
        for tag in tags[1:]:
            join(tags[0], tag)
    return {tag: min(cluster, key=order.__getitem__) for tag, cluster in clusters.items()}, order


def exposure(row):
    if row is None:
        return None
    _, sonar, session = row
    if sonar == 'yes' and session in ACTIVE:
        return 'active', session
    if sonar == 'no' and session in SILENT:
        return 'silent', session
    if sonar == 'no' and session == 'Baseline':
        return 'quiet', session
    if sonar in {'yes', 'no'} and session:
        return 'other', session
    return None


def history(rows):
    previous_stamp = run_start = previous_exposure = None
    seen_exposure = False
    states = {}
    for stamp, row in sorted(rows.items()):
        label = exposure(row)
        if previous_stamp is None or stamp - previous_stamp != MIN or previous_exposure is None:
            run_start = None
        elif label != previous_exposure:
            run_start = stamp
        if row is not None:
            _, sonar, session = row
            seen_exposure |= sonar == 'yes' or session not in {'Baseline', 'Post Tagging', ''}
        states[stamp] = label, run_start, seen_exposure
        previous_stamp, previous_exposure = stamp, label
    return states


def anchors(tag, rows, audit, refusals=None):
    def refuse(reason, stamp):
        audit[reason] += 1
        if refusals is not None:
            refusals.append([tag, stamp, reason])

    states = history(rows)
    previous_stamp = previous_depth = None
    shallow_length = 0
    shallow_left = False
    shallow_boundary = excursion = None
    for stamp, row in sorted(rows.items()):
        depth = row[0] if row is not None else None
        contiguous = previous_stamp is not None and stamp - previous_stamp == MIN and previous_depth is not None
        if not contiguous or depth is None:
            if excursion is not None:
                refuse('unfinished_excursions', stamp)
            shallow_boundary = excursion = None
            shallow_length = 0
            shallow_left = False
            previous_depth = None
        if depth is not None and depth <= 10:
            if not shallow_length:
                shallow_left = previous_depth is None
            shallow_length += 1
            if shallow_length >= 2:
                if excursion is not None:
                    start, highest, before_length, before_left = excursion
                    excursion = None
                    audit['pressure_anchors'] += 1
                    label, run_start, exposed = states[stamp]
                    if label is None or label[0] == 'other' or states[stamp - MIN][0] != label:
                        refuse('unclassified_anchors', stamp)
                    elif label[0] == 'quiet' and exposed:
                        refuse('quiet_history_exclusions', stamp)
                    elif label[0] in {'active', 'silent'} and run_start is None:
                        refuse('unknown_pass_start', stamp)
                    else:
                        decision = stamp + MIN
                        yield (tag, decision, label, run_start, ((stamp - MIN - start) // MIN, highest,
                                                                before_length, before_left))
                shallow_boundary = shallow_length, shallow_left
        else:
            shallow_length = 0
        if depth is not None and excursion is not None:
            start, highest, before_length, before_left = excursion
            excursion = start, max(highest, depth), before_length, before_left
        if (excursion is None and shallow_boundary is not None and depth is not None and depth >= 40
                and previous_depth is not None and previous_depth >= 40):
            excursion = stamp - MIN, max(depth, previous_depth), *shallow_boundary
            shallow_boundary = None
        previous_stamp, previous_depth = stamp, depth
    if excursion is not None:
        refuse('unfinished_excursions', stamp)


def key(anchor):
    return anchor[:2]


def distance(first, second, age=False):
    a, b = first[4], second[4]
    if a[3] != b[3]:
        return None
    gaps = [(abs(Fraction(str(x)) - Fraction(str(y)))) / scale for x, y, scale in zip(a[:3], b[:3], (10, 150, 3))]
    if age:
        gaps.append(Fraction(abs(((first[1] - first[3]) - (second[1] - second[3])) // MIN), 20))
    return None if max(gaps) > 1 else sum(gap * gap for gap in gaps)


def match(all_anchors):
    quiet = defaultdict(list)
    matched = {'active': [], 'silent': []}
    for anchor in all_anchors:
        tag, decision, label, _, _ = anchor
        arm = label[0]
        if arm == 'quiet':
            quiet[tag].append(anchor)
            continue
        ranked = []
        for reference in quiet[tag]:
            if decision - reference[1] < 8 * MIN:
                continue
            separation = distance(anchor, reference)
            if separation is not None:
                ranked.append((separation, reference))
        if ranked:
            separation, reference = min(ranked, key=lambda item: (item[0], decision - item[1][1]))
            matched[arm].append((anchor, reference))
    return matched


def pair_passes(matched):
    edges = []
    for active in matched['active']:
        for silent in matched['silent']:
            a, s = active[0], silent[0]
            if a[0] != s[0]:
                continue
            separation = distance(a, s, age=True)
            if separation is not None:
                edges.append((separation, a[1], s[1], a[0], active, silent))
    used = set()
    pairs = []
    for _, _, _, _, active, silent in sorted(edges):
        ids = {key(active[0]), key(silent[0])}
        if used.isdisjoint(ids):
            used.update(ids)
            pairs.append((*active, *silent))
    return pairs


def classify(depths):
    pairs = list(zip(depths, depths[1:]))
    if any(a is not None and b is not None and min(a, b) >= 40 for a, b in pairs):
        return 1
    if all(any(value is not None and value < 40 for value in pair) for pair in pairs):
        return 0
    return None


def outcome(rows, anchor):
    window = [rows.get(anchor[1] + offset * MIN) for offset in range(6)]
    depths = [row[0] if row is not None else None for row in window]
    labels = [exposure(row) for row in window]
    changed = next((i for i, label in enumerate(labels) if label is not None and label != anchor[2]), None)
    phase = 'changed' if changed is not None else 'unknown' if None in labels else 'continuing'
    return {'y': classify(depths), 'full': None not in depths, 'phase': phase,
            'change_min': changed, 'depth_m': depths}


def hierarchy(cases, group):
    nested = defaultdict(lambda: defaultdict(list))
    for case in cases:
        tag = case[0][0]
        nested[group[tag]][tag].append(case)
    return nested


def weighted_cases(h):
    for tags in h.values():
        for cases in tags.values():
            weight = Fraction(1, len(h) * len(tags) * len(cases))
            yield from ((case, weight) for case in cases)


def bound(h, signs, values, phase_only=False):
    if not h:
        return None
    coefficients = defaultdict(Fraction)
    for case, weight in weighted_cases(h):
        for anchor, sign in zip(case, signs):
            coefficients[key(anchor)] += sign * weight
    low = high = Fraction()
    for k, coeff in coefficients.items():
        row = values[k]
        if row['y'] is None or (phase_only and row['phase'] != 'continuing'):
            low += min(coeff, 0)
            high += max(coeff, 0)
        else:
            low += coeff * row['y']
            high += coeff * row['y']
    return [float(low), float(high)]


def contrasts(h, signs, values):
    by_group = {}
    arms = [0.0] * len(signs)
    for case, weight in weighted_cases(h):
        for i, anchor in enumerate(case):
            arms[i] += weight * values[key(anchor)]['y']
    for group, tags in h.items():
        by_group[group] = mean(mean(sum(coef * values[key(anchor)]['y'] for anchor, coef in zip(case, signs))
                                    for case in cases) for cases in tags.values())
    return by_group, arms if h else None


def bootstrap(groups):
    if not groups:
        return None
    rng = random.Random(69)
    size = len(groups)
    estimates = sorted(mean(groups[rng.randrange(size)] for _ in groups) for _ in range(10000))
    answer = []
    for q in (0.025, 0.975):
        x = q * (len(estimates) - 1)
        i = int(x)
        answer.append(estimates[i] + (x - i) * (estimates[i + 1] - estimates[i]))
    return answer


def summarize(cases, signs, values, groups, order):
    h = hierarchy(cases, groups)
    complete_cases = [case for case in cases if all(values[key(anchor)]['y'] is not None for anchor in case)]
    full_cases = [case for case in cases if all(values[key(anchor)]['full'] for anchor in case)]
    complete = hierarchy(complete_cases, groups)
    complete_means, arms = contrasts(complete, signs, values)
    full_means, _ = contrasts(hierarchy(full_cases, groups), signs, values)
    scores = [complete_means[group] for group in sorted(complete_means, key=order.__getitem__)]
    largest = min(h, key=lambda group: (-sum(map(len, h[group].values())), order[group])) if h else None
    omitted = {group: mean(score for other, score in complete_means.items() if group != other)
               for group in complete_means} if len(complete_means) > 1 else {}
    return {'matched': len(cases), 'groups': len(h), 'complete': len(complete_cases),
            'complete_groups': len(complete), 'complete_arms': arms, 'mean': mean(scores) if scores else None,
            'ci': bootstrap(scores), 'by_group': complete_means, 'omissions': omitted,
            'largest_case_group': largest, 'largest_omission': omitted.get(largest, mean(scores) if scores else None),
            'bounds': bound(h, signs, values), 'phase_bounds': bound(h, signs, values, True),
            'arm_bounds': [bound(h, tuple(int(i == j) for j in range(len(signs))), values) for i in range(len(signs))],
            'all_depth_cases': len(full_cases), 'all_depth_mean': mean(full_means.values()) if full_means else None}


def analyze(by_tag):
    groups, order = components(by_tag)
    audit = Counter()
    refusals = [[tag, None, 'excluded_tag'] for tag in sorted(SKIP & by_tag.keys())]
    candidates = [anchor for tag in sorted(by_tag) if tag not in SKIP
                  for anchor in anchors(tag, by_tag[tag], audit, refusals)]
    matches = match(candidates)
    paired = pair_passes(matches)
    values = {key(anchor): outcome(by_tag[anchor[0]], anchor) for anchor in candidates}
    active = summarize(matches['active'], (1, -1), values, groups, order)
    silent = summarize(matches['silent'], (1, -1), values, groups, order)
    specificity = summarize(paired, (1, -1, -1, 1), values, groups, order)
    orders = defaultdict(set)
    samples_by_order = defaultdict(list)
    for case in paired:
        a, _, s, _ = case
        pass_order = 'active_first' if a[3] < s[3] else 'silent_first'
        orders[pass_order].add(groups[a[0]])
        samples_by_order[pass_order].append(case)
    specificity['order_breakdown'] = {name: summarize(cases, (1, -1, -1, 1), values, groups, order)
                                      for name, cases in samples_by_order.items()}
    if active['complete_groups'] < 6:
        verdict = 'INCONCLUSIVE_COVERAGE'
    elif (active['mean'] > -0.10 or active['ci'][1] >= 0 or max(active['omissions'].values()) >= 0):
        verdict = 'UNSUPPORTED'
    elif active['bounds'][1] >= 0:
        verdict = 'INCONCLUSIVE_MISSING_DEPTH'
    else:
        verdict = 'SUPPORTED_EXPLORATORY'
    distinct_orders = any(a != s for a in orders['active_first'] for s in orders['silent_first'])
    specific = (specificity['complete_groups'] >= 4 and specificity['mean'] < 0 and specificity['bounds'][1] < 0
                and max(specificity['omissions'].values()) < 0 and distinct_orders)
    for arm in ('active', 'silent', 'quiet'):
        opportunities = [a for a in candidates if a[2][0] == arm]
        print(f'{arm.upper()} anchors={len(opportunities)} phases={dict(sorted(Counter(values[key(a)]["phase"] for a in opportunities).items()))}')
    for name, summary in [('ACTIVE', active), ('SILENT', silent), ('SPECIFICITY', specificity)]:
        print(f'{name} matched={summary["matched"]} complete={summary["complete"]} groups={summary["complete_groups"]} '
              f'mean={rounded(summary["mean"])} bounds={formatted_bounds(summary["bounds"])}')
        print(f'{name} phase_bounds={formatted_bounds(summary["phase_bounds"])} ci={formatted_bounds(summary["ci"])}')
    print(f'VERDICT {verdict}; specificity={"SUPPORTED" if specific else "UNRESOLVED"}')
    print(f'PRESSURE AUDIT {dict(sorted(audit.items()))}')
    return candidates, matches, paired, values, groups, (active, silent, specificity), verdict, orders, audit, refusals


def rounded(number):
    return 'NA' if number is None else f'{number:+.6f}'


def formatted_bounds(bounds):
    return 'NA' if bounds is None else '[' + ','.join(map(rounded, bounds)) + ']'


def private_cases(path, result):
    candidates, matches, paired, values, groups, summaries, verdict, orders, audit, refusals = result
    matched_keys = {key(a) for cases in matches.values() for a, _ in cases}
    cases = []
    for arm, case_list in [*matches.items(), ('specificity', paired)]:
        for case, weight in weighted_cases(hierarchy(case_list, groups)):
            cases.append({'arm': arm, 'component': groups[case[0][0]], 'weight': str(weight), 'anchors': [key(a) for a in case]})
    record = {'field_order_anchor': ['tag', 'decision_utc', 'arm_and_session', 'pass_start_utc',
                                     ['excursion_minutes', 'max_min_depth_m', 'prior_shallow_minutes', 'left_censored']],
              'cases': cases, 'anchors': [{'anchor': a, 'outcome': values[key(a)],
                                           'unmatched': a[2][0] != 'quiet' and key(a) not in matched_keys} for a in candidates],
              'summaries': dict(zip(('active', 'silent', 'specificity'), summaries)), 'verdict': verdict,
              'pass_order_components': {name: sorted(group) for name, group in orders.items()}, 'audit': dict(audit), 'refusals': refusals}
    path.write_text(json.dumps(record, indent=2, default=str) + '\n', encoding='utf-8')


def self_test():
    stamp = datetime.fromisoformat('2026-12-31T00:00:00+00:00')
    depths = [0, 0, 45, 60, 30, 0, 0, 0, 0, 45, 70, 80, 90]
    rows = {stamp + i * MIN: (depth, 'yes' if i >= 4 else 'no', 'CAS' if i >= 4 else 'Baseline')
            for i, depth in enumerate(depths)}
    active = next(anchors('tag', rows, Counter()))
    assert active[1] == stamp + 7 * MIN and active[4] == (3, 60, 2, True)
    reference = ('tag', stamp - 20 * MIN, ('quiet', 'Baseline'), None, active[4])
    assert match([reference, active])['active'] == [(active, reference)]
    modified = {t: row if t < active[1] else (0, 'no', 'NSS') for t, row in rows.items()}
    alternate = next(anchors('tag', modified, Counter()))
    assert alternate == active and match([reference, alternate]) == match([reference, active])
    assert outcome(rows, active)['y'] == 1 and outcome(modified, active)['y'] == 0
    assert outcome(modified, active)['change_min'] == 0
    assert classify([None, 0, None, 40, 40, None]) == 1
    assert classify([None, 0, None, 0, None, 0]) == 0
    assert classify([None, 40, 0, 0, 0, 0]) is None
    h = {'tag': {'tag': [(active, reference, alternate, reference)]}}
    y = {key(reference): {'y': None, 'phase': 'unknown'}, key(active): outcome(rows, active)}
    assert bound(h, (1, -1, -1, 1), y) == [0.0, 0.0]
    h = {'tag': {'tag': [(active, reference)]}}
    y[key(reference)] = {'y': 1, 'phase': 'continuing'}
    assert bound(h, (1, -1), y) == [0.0, 0.0]
    y[key(active)] = outcome(modified, active)
    assert bound(h, (1, -1), y) == [-1.0, -1.0]
    assert bound(h, (1, -1), y, True) == [-1.0, 0.0]
    print('SELF_TEST pressure, cutoff, pass end, bounds OK')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--self-test', action='store_true')
    parser.add_argument('--cases', type=Path)
    args = parser.parse_args()
    if args.self_test:
        self_test()
    else:
        result = analyze(source())
        if args.cases:
            private_cases(args.cases, result)


if __name__ == '__main__':
    main()
