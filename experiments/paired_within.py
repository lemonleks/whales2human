"""Within-tag ranking replay for paired-within-plan.md."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
from statistics import mean
from typing import NamedTuple
import runpy
import sys

ctx = runpy.run_path(str(Path(__file__).with_name('paired_context.py')))
q, D, window = ctx['q'], ctx['D'], ctx['window']
MODELS = ('previous', 'current', 'magnitude', 'slowdown', 'earlier')


def sign(x):
    return (x > 0) - (x < 0)


def stretch(mark):
    return mark.gaps[3] > mark.gaps[2]


def proximity(old, new, limit):
    if old is None:
        return 'wrap'
    if any(a.start >= b.start or a.end > b.start for a, b in zip(old, new)):
        return 'overlap'
    if any(b.start-a.start > limit for a, b in zip(old, new)):
        return 'distant'
    return 'local'


class Case(NamedTuple):
    line: int
    t: int
    previous: bool
    current: bool
    b: float
    c: float
    y: float

    @property
    def forecasts(self):
        return self.previous, self.current, abs(self.c), sign(self.c)*(self.b-self.c)

    @property
    def loss(self):
        return sign(self.c)*(self.c-self.y)

    @property
    def earlier(self):
        return sign(self.b)*(self.b-self.c)


def cohort(tag, links, depth, means=False, dt=0, limit=10):
    old = None
    counts = Counter()
    for a, bmark in sorted(links, key=lambda p: (p[1].start, p[1].line)):
        t = ctx['tick'](bmark)+dt
        h = tuple(window(depth, t-lag, means) for lag in (100, 50, 0))
        assert h == tuple(window(depth[:t+1], t-lag, means) for lag in (100, 50, 0))
        w, b, c = h
        y = window(depth, t+50, means)
        prev = stretch(old[1]) if old else None
        print('link B A_line B_line A_start A_end B_start B_end flags_A_B t w b c y',
              tag, a.line, bmark.line, a.start, a.end, bmark.start, bmark.end,
              stretch(a), stretch(bmark), t, w, b, c, y,
              'prior_A_B', *(m.line for m in old or ()), 'prior_flag', prev)
        if stretch(a) != stretch(bmark):
            status = 'disagree'
        elif None in h:
            status = 'missing_history'
        elif y is None:
            status = 'missing_target'
        elif not b or not c:
            status = 'zero'
        else:
            status = proximity(old, (a, bmark), limit)
            old = a, bmark
        print('status', tag, bmark.line, status)
        counts[status] += 1
        if status == 'local':
            case = Case(bmark.line, t, prev, stretch(bmark), b, c, y)
            print('case', tag, case, 'w', w, 'forecasts', *case.forecasts,
                  'loss', case.loss, 'earlier', case.earlier)
            yield case
    print('cohort', tag, len(links), dict(counts))


def accuracy(delta, outcome):
    return Fraction(1 + sign(delta)*sign(outcome), 2)


def comparisons(tag, cases, separation=50, match=False):
    excluded = Counter()
    for a, b in combinations(cases, 2):
        if sign(a.c) != sign(b.c):
            excluded['direction'] += 1
        elif a.previous == b.previous:
            excluded['flag'] += 1
        elif abs(a.t-b.t) < separation:
            excluded['ticks'] += 1
        elif match and abs(abs(a.c)-abs(b.c)) > .5:
            excluded['magnitude'] += 1
        else:
            x, y = (a, b) if a.previous else (b, a)
            key = tag, x.line, y.line
            delta = x.loss-y.loss
            scores = tuple(accuracy(u-v, delta) for u, v in zip(x.forecasts, y.forecasts))
            scores += (accuracy(1, x.earlier-y.earlier),)
            print('pair B stretched other', *key, 'delta', delta, 'scores', *scores,
                  'errors', *(1-s for s in scores))
            yield key, scores + (delta,)
    print('pair_exclusions', tag, dict(excluded))


def average(rows):
    return tuple(map(mean, zip(*rows)))


def summary(label, rows):
    counts = [Counter(k[i] for k in rows) for i in (1, 2)]
    scores = average(rows.values())
    print(label, 'pairs', len(rows), 'distinct_true_false', *map(len, counts),
          'reuse', *(dict(c) for c in counts), 'mean', *map(float, scores))
    return scores


def report(rows):
    groups = defaultdict(dict)
    for key, values in rows.items():
        groups[key[0][:3]][key] = values
    dates = {d: summary('date '+d, g) for d, g in groups.items()}
    overall = average(dates.values())
    print('overall', *map(float, overall))
    for date in dates:
        print('omit', date, *map(float, average(v for d, v in dates.items() if d != date)))
    gains = [v[0]-Fraction(1, 2) for v in dates.values()]
    if gains:
        hits = sum(sum(g*s for g, s in zip(gains, signs)) >= sum(gains)
                   for signs in product((-1, 1), repeat=len(gains)))
        print('date_flips_at_least_observed', hits, 'of', 2**len(gains))
    return overall, dates


def verdict(rows, overall, dates, checks):
    balanced = sum(all(len({k[i] for k in rows if k[0][:3] == d}) >= 2
                       for i in (1, 2)) for d in dates)
    if balanced < 2 or len(rows) < 20:
        return 'insufficient'
    previous, current, magnitude, slowdown, earlier, _ = overall
    if previous <= max(.5, magnitude, slowdown):
        return 'retire'
    if (previous >= Fraction(3, 5) and previous > max(current, earlier)
            and all(v[0] > .5 for v in dates.values())
            and all(len(ds) >= 2 and scores[0] > .5 for scores, ds in checks)):
        return 'candidate'
    return 'inconclusive'


def replay(calls, data, clock=.5, separation=50, match=False, **options):
    rows, local = {}, {}
    for x, y, offset in q['PAIRS']:
        print('tags', x, y)
        links = q['links'](calls[x], calls[y], D(offset), D(clock))
        for tag in (x, y):
            directed = [(b, a) if tag == x else (a, b) for a, b in links
                        if (a if tag == x else b).role == 'B']
            cases = list(cohort(tag, directed, data[tag], **options))
            local.update(((tag, c.line), c) for c in cases)
            group = dict(comparisons(tag, cases, separation, match))
            summary('tag '+tag, group)
            rows.update(group)
    scores, dates = report(rows)
    used = {line for _, a, b in rows for line in (a, b)}
    later = Counter()
    for (tag, line), c in local.items():
        starts = [m.line for m in calls[tag] if c.t < 10*m.start <= c.t+50]
        print('later B line used count lines', tag, line, line in used, len(starts), *starts)
        later[line in used, c.previous, len(starts)] += 1
    print('local', len(local), 'used', len(used), 'later_histogram_used_flag_count', dict(later))
    return rows, local, scores, dates


def main(root):
    calls = ctx['markers'](root)
    data = {tag: ctx['sensors'](root, tag) for tag in calls}
    print('verified ticks', {tag: len(v) for tag, v in data.items()})
    print('score order', *MODELS, 'then mean delta')
    print('scenario main')
    rows, local, scores, dates = replay(calls, data)
    checks = []
    for opts in (dict(means=True), dict(dt=-5), dict(dt=5), dict(clock=.1),
                 dict(limit=5), dict(limit=20), dict(separation=100), dict(match=True)):
        print('scenario', opts)
        pairs, cases, result, groups = replay(calls, data, **opts)
        checks.append((result, groups))
        for label, old, new in [('local', local, cases), ('pairs', rows, pairs)]:
            print(label, 'lost', sorted(old.keys()-new.keys()), 'added', sorted(new.keys()-old.keys()))
        print('changed previous', sorted(k for k in local.keys() & cases.keys()
                                         if local[k].previous != cases[k].previous))
    print('verdict', verdict(rows, scores, dates, checks))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
