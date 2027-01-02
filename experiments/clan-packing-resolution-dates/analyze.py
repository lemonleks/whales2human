"""Audit T-4561 from the pinned Pacific catalogue (CPython 3.11+, stdlib)."""
import csv
import json
import math
import os
import random
import re
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from itertools import permutations
from pathlib import Path
from runpy import run_path
as_published = run_path(str(Path(__file__).resolve().parents[2] / 'tools/as_published.py'))['as_published']
from statistics import fmean
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PLAN = '97cdc42ec4024faee5832ac8194743b0bb9dcab9446c1df641348bf0ded675e0'
SEED = 20261228
CLANS = ('FP', 'PALI', 'PO', 'REG', 'RI', 'SH', 'SI')
KEYS = ('K', 'mean_Spread', 'mean_NND')


def require(ok, reason):
    if not ok:
        raise SystemExit('INCONCLUSIVE ' + reason)


def verify():
    require((HERE / 'plan.md').is_file(), 'plan')
    plan = (HERE / 'plan.md').read_bytes()
    require(sha256(plan).hexdigest() == PLAN, 'plan')
    data = Path(os.getenv('WHALES_DATA_DIR', Path.home() / 'whales2human-inputs')).expanduser()
    pins = re.findall(r'^([a-f0-9]{64})  (\S+)$', plan.decode(), re.M)
    require(len(pins) == 9, 'manifest')
    paths = {}
    for expected, name in pins:
        path = as_published((data if name.startswith('S02/') else ROOT) / name, expected)
        require(path.is_file() and sha256(path.read_bytes()).hexdigest() == expected, name)
        paths[path.name] = path
    with paths['known-faults.csv'].open() as source:
        faults = sorted(r['id'] for r in csv.DictReader(source) if 'S02' in r['sources'].split())
    require(faults == ['coda-odd-rows', 'pacific-coarse-days', 'pacific-coda-number',
                       'pacific-dates'], 'faults')
    print('verified plan+9 inputs | S02', *faults)
    return paths['pacific_coda_data.csv'], json.loads(paths['results.json'].read_text())


class Call(NamedTuple):
    clan: str
    day: str
    certified: bool
    coarse: bool
    passes: bool
    kind: tuple
    point: tuple


def load(path):
    tally = Counter()
    seen, flagged = set(), set()
    groups = defaultdict(list)
    counts = defaultdict(Counter)
    leaks = Counter()
    uncertain = Counter()

    def register(stage, clan, coarse, passes):
        for label in (clan, 'ALL'):
            counts[stage, label]['flag'] += coarse
            counts[stage, label]['pass'] += coarse and passes
            counts[stage, label]['other'] += not (coarse or passes)

    with path.open(encoding='utf-8-sig', newline='') as source:
        for row in csv.DictReader(source):
            tally['raw_rows'] += 1
            c, t, group, place, d = (row[k].strip() for k in
                                     ('clan_name', 'coda_type', 'grpvar', 'loc', 'date'))
            certified = len(d) == 10 and str(date.fromisoformat(d).year) == row['year']
            uncertain['raw'] += not certified
            gaps = tuple(float(row[f'ICI{i}'] or 0) for i in range(1, 31))
            positive = [x*1000 for x in gaps if x > 0]
            coarse = ('1992-06-01' <= d <= '1993-04-30' and bool(positive)
                      and all(abs(x-5*round(x/5)) < .051 for x in positive))
            passes = any(round(x) % 10 for x in positive)
            register('raw', c, coarse, passes)
            if coarse:
                flagged.add(d)
                leaks[d] += passes
            if any(x.upper() in ('', 'NA', '#N/A', 'UNK') for x in (c, t, group, place)):
                tally['dropped_missing_meta'] += 1
                continue
            k = int(row['nclicks'])
            if not 3 <= k <= 31:
                tally['dropped_nclicks'] += 1
                continue
            if not 1900 <= int(row['year']) <= 2100:
                tally['dropped_year'] += 1
                continue
            g = gaps[:k-1]
            if not all(.02 < x <= 3 for x in g) or any(gaps[k-1:]):
                tally['dropped_ici'] += 1
                continue
            key = d, group, c, place, t, k, tuple(round(x, 6) for x in g)
            if key in seen:
                tally['dropped_exact_dup'] += 1
                continue
            seen.add(key)
            tally['kept_rows'] += 1
            uncertain['kept'] += not certified
            register('kept', c, coarse, passes)
            total = math.fsum(g)
            point = (math.log(total), *(x/total for x in g))
            groups[c].append(Call(c, d, certified, coarse, passes, (k, t), point))
    require(len(flagged) == 21 and counts['raw', 'ALL']['flag'] == 2276, 'coarse rows')
    require(tuple(sorted(groups)) == CLANS, 'clans')
    print('hygiene raw metadata clicks year gaps duplicates kept | uncertain raw kept')
    print(*(tally[key] for key in ('raw_rows', 'dropped_missing_meta', 'dropped_nclicks',
                                  'dropped_year', 'dropped_ici', 'dropped_exact_dup',
                                  'kept_rows')), '|', uncertain['raw'], uncertain['kept'])
    print('old screen | clan passed/flagged percent unflagged_rejected')
    for stage in ('raw', 'kept'):
        for label in ('#N/A', *CLANS, 'ALL'):
            a = counts[stage, label]
            n, m = a['pass'], a['flag']
            print(stage, label, f'{n}/{m}', f'{100*n/m:.3f}' if m else '-', a['other'])
    worst = min(leaks, key=lambda d: (-leaks[d], d))
    print('coarse days', len(flagged), 'largest raw leak', worst, leaks[worst])
    return {c: groups[c] for c in CLANS}, tally


def measure(sample):
    by_type = defaultdict(list)
    for r in sample:
        by_type[r.kind].append(r.point)
    strata = defaultdict(list)
    for (k, _), vectors in by_type.items():
        if len(vectors) >= 5:
            strata[k].append(tuple(map(fmean, zip(*vectors))))
    spread, nearest = [], []
    for points in strata.values():
        if len(points) < 2:
            continue
        center = tuple(map(fmean, zip(*points)))
        for i, point in enumerate(points):
            spread.append(math.dist(point, center))
            nearest.append(min(math.dist(point, q) for j, q in enumerate(points) if j != i))
    require(spread, 'no paired types')
    return sum(map(len, strata.values())), fmean(spread), fmean(nearest)


def pooled(groups, size):
    rng = random.Random(SEED)
    out = {c: [] for c in CLANS}
    for _ in range(200 if size else 1):
        for c in CLANS:
            rows = groups[c]
            require(len(rows) >= 500, c + ' too small')
            out[c].append(measure(rng.sample(rows, size) if size else rows))
    return out


def matched(c, days, n=10):
    rng = random.Random(SEED + CLANS.index(c))
    options = sorted(days)
    require(len(options) >= n, c + ' dates')
    return [measure(row for d in rng.sample(options, n) for row in rng.sample(days[d], 50))
            for _ in range(200)]


def ranks(xs):
    return [sum((y < x) - (y > x) for y in xs) for x in xs]


def test(values, metric=1, exact=False, draw=False):
    a, b = ranks([v[0] for v in values]), ranks([v[metric] for v in values])
    # Twice the centered midranks are integers, so permutation ties are exact.
    norm = math.sqrt(sum(x*x for x in a) * sum(y*y for y in b))
    if not norm and draw:
        return 0
    require(norm, 'constant ranks')

    def dot(y):
        return sum(i*j for i, j in zip(a, y))

    observed = dot(b)
    if exact:
        hits = sum(abs(dot(p)) >= abs(observed) for p in permutations(b))
        return observed/norm, hits
    return observed/norm


def means(samples):
    return [tuple(map(fmean, zip(*samples[c]))) for c in CLANS]


def deletions(rows):
    return [[test(rows[:i]+rows[i+1:], j) for j in (1, 2)] for i in range(7)]


def replay(groups, counts, saved):
    require(counts == Counter(saved['hygiene']), 'hygiene')
    old = {c: [r for r in rows if r.passes] for c, rows in groups.items()}
    sens = saved['sensitivities']
    checks = [('original', groups, 500, saved['primary_n500_min5']),
              ('n300', groups, 300, sens['rarefaction_n300_min5']),
              ('full', groups, None, sens['full_sample_min5']),
              ('old10', old, 500, sens['fine_grid_min5'])]
    output, scores = {}, []

    def check(x, y):
        require(abs(x-y) <= 1e-10, 'replay mismatch')

    drops = None
    for label, arm, n, block in checks:
        require({c: len(arm[c]) for c in CLANS} == block['clan_counts'], 'sizes')
        output[label] = pooled(arm, n)
        avg = means(output[label])
        if label == 'original':
            drops = deletions(avg)
        for c, row in zip(CLANS, avg):
            for key, value in zip(KEYS, row):
                check(value, block['per_clan'][c][key])
        scores.append([])
        for j in (1, 2):
            rho, hits = test(avg, j, True)
            scores[-1].append((rho, hits))
            ref = block['correlations'][KEYS[j]]
            check(rho, ref['rho'])
            check(hits/5040, ref['p_two_sided'])
            if label == 'original':
                for c, pair, item in zip(CLANS, drops, block['loco'][KEYS[j]]['subsets']):
                    require(item['dropped_clan'] == c, 'deletion label')
                    check(pair[j-1], item['rho'])

    def holds(j, sign):
        rho, hits = scores[0][j]
        return (sign*rho >= .75 and hits <= 252
                and all(sign*s[j][0] > 0 for s in scores[1:3])
                and sum(sign*p[j] > 0 for p in drops) >= 6)

    require(holds(0, 1) and not holds(1, -1)
            and saved['decision']['verdict'] == 'EXPANSION', 'decision')
    print('replay PASS EXPANSION')
    return output


def describe(name, draws):
    avg = means(draws)
    stats = [test(avg, j, True) for j in (1, 2)]
    rs = sorted(test(rows, draw=True) for rows in zip(*draws.values()))

    def quantile(p):
        x = (len(rs)-1)*p
        i = int(x)
        return rs[i]+(x-i)*(rs[math.ceil(x)]-rs[i])

    print(name, *(f'{r:+.4f} {h}/5040 {h/5040:.4f}' for r, h in stats),
          f'{quantile(.025):+.4f} {quantile(.975):+.4f}')
    return stats


def main():
    source, parent = verify()
    groups, counts = load(source)
    arms = replay(groups, counts, parent)
    clean = {c: [r for r in groups[c] if not r.coarse] for c in CLANS}
    arms['resolution'] = pooled(clean, 500)
    print('support arm clan codas dates valid_date_codas eligible_days eligible_codas')
    calendars = {}
    for name, base in [('dates', groups), ('joint', clean)]:
        calendar, pools = {}, {}
        for c, rows in base.items():
            by_day = defaultdict(list)
            for r in rows:
                if r.certified:
                    by_day[r.day].append(r)
            calendar[c] = {d: v for d, v in by_day.items() if len(v) >= 50}
            pools[c] = [r for r in rows if r.certified and r.day in calendar[c]]
            print(name, c, len(rows), len({r.day for r in rows}), sum(map(len, by_day.values())),
                  len(calendar[c]), len(pools[c]))
        calendars[name] = calendar
        arms[name+'Pool'] = pooled(pools, 500)
        arms[name] = {c: matched(c, calendar[c]) for c in CLANS}
    print('arm Spread_rho tail p NND_rho tail p Spread_draw_2.5% 97.5%')
    stats = {name: describe(name, draws) for name, draws in arms.items()}
    (s, ns), (n, nn) = stats['joint']
    expansion, crowding = s >= .75 and ns <= 252, n <= -.75+1e-12 and nn <= 252
    if expansion:
        screen = 'BOTH_OR_MIXED' if crowding else 'EXPANSION'
    else:
        screen = 'CROWDING' if crowding else 'NULL_OR_UNDERPOWERED'
    print('joint screen', 'PASS' if expansion else 'FAIL', screen)
    print('arm clan K Spread NND')
    for name, draws in arms.items():
        for c, row in zip(CLANS, means(draws)):
            print(name, c, *(f'{x:.6f}' for x in row))
    print('joint omit_clan Spread NND')
    for c, (s, n) in zip(CLANS, deletions(means(arms['joint']))):
        print(c, f'{s:+.4f}', f'{n:+.4f}')

    calendar = calendars['joint']
    ref = {c: matched(c, calendar[c], 9) for c in CLANS}
    outcomes = []
    print('nine days omit_date Spread tail p')
    for omit in ['reference', *sorted(set().union(*calendar.values()))]:
        sample = ref.copy()
        for c in CLANS:
            if omit in calendar[c]:
                subset = calendar[c].copy()
                del subset[omit]
                sample[c] = matched(c, subset, 9)
        rho, hits = test(means(sample), exact=True)
        print(omit, f'{rho:+.4f} {hits}/5040 {hits/5040:.4f}')
        if omit != 'reference':
            outcomes.append((rho, hits))
    print('omissions', len(outcomes), f'{min(outcomes)[0]:+.4f} {max(outcomes)[0]:+.4f}',
          'passing', sum(r >= .75 and h <= 252 for r, h in outcomes))


if __name__ == '__main__':
    main()
