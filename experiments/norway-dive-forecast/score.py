"""Forward states and nested forecasts for S2648R v1. Print aggregates only."""
from collections import Counter, defaultdict
from functools import lru_cache
import gzip
import hashlib
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
READER = HERE.parents[0] / 'tagged-course/norway/table.py'
PARENT = '1708c7856cad17d700caf01c696113001b7771ca0150d9721c6efee3732c612e'
SOURCE = '22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9'


def read(path):
    if hashlib.sha256(READER.read_bytes().replace(b'\r\n', b'\n')).hexdigest() != PARENT:
        raise ValueError('Check the S2648R primitive reader')
    with open(path, 'rb') as raw:
        if hashlib.file_digest(raw, 'sha256').hexdigest() != SOURCE:
            raise ValueError('Expected S2648R v1')
    sys.path.insert(0, str(READER.parent))
    import table
    with gzip.open(path) as src:
        data = src.read()
    m = table.frame(data, 177151528, ('Deploy', 'sfromtot', 'datetime', 'depth_first',
                                     'depth_min', 'depth_max', 'Session', 'UPAS', 'SON'))
    c = table.frame(data, 527381899, ('ind', 'sfromtot', 'duration', 'label', 'label_orig'))
    return m, c


def blocks(m):
    # Join whole deployments before selecting any events.
    groups, stamps = {}, {}
    for tag in sorted(set(m['Deploy'])):
        ts = m['datetime'][m['Deploy'] == tag]
        stamps[tag] = (ts.min(), ts.max())
        groups.setdefault(tag[:8], set()).update((ts // 86400).astype(int))
    where = {k: k for k in groups}
    for a in groups:
        for b in groups:
            if a < b and groups[a] & groups[b]:
                u, v = where[a], where[b]
                where = {k: min(u, v) if w in (u, v) else w for k, w in where.items()}
    for key in sorted(set(where.values())):
        labels = sorted(k for k in groups if where[k] == key)
        if len(labels) > 1:
            print('UTC block', *labels)
    for a, (s, e) in stamps.items():
        for b, (x, y) in stamps.items():
            overlap = min(e, y) - max(s, x)
            if a[:8] < b[:8] and overlap > 0:
                print('Intersecting recorder spans', a, b, round(overlap/60, 2), 'min')
    return where


def states(z, low, high, ship):
    phase, age, cycle, exposure, trend = np.zeros((5, len(z)), int)
    delta = np.diff(z, prepend=z[0])
    step = (delta >= 13.5).astype(int) - (delta <= -13.5).astype(int)
    returning = None
    diving = False
    top = index = 0
    for k, d in enumerate(z):
        if not np.isfinite(d):
            returning, diving, top, index = None, False, k, index+1
        else:
            if k and high[k-1] >= 200 and d > 22.5:
                diving = True
            if d <= 22.5 or (k and low[k-1] <= 22.5):
                if diving:
                    returning, index = k, index+1
                diving, top = False, k
            elif d >= 200:
                diving = True
            if diving:
                phase[k], age[k] = 4+step[k], k-top
            elif returning is not None:
                phase[k], age[k] = (1 if d <= 22.5 else 2), k-returning
        cycle[k] = index
        exposure[k] = ship[max(0, k-60):k].any()
        trend[k] = np.sign(step[max(0, k-2):k+1].sum())
    return phase, age, cycle, exposure, trend, step


def roster(m, c, entry, split=False):
    rows, counts = [], Counter()
    end = 15 if entry else 18
    labels = (c['label'] == 'CODA') & ~np.isin(c['label_orig'], ['clang', 'trumpet'])
    for tag in sorted(set(m['Deploy']) - {'sw19_255d'}):
        pick = np.flatnonzero(m['Deploy'] == tag)
        origin = m['sfromtot'][pick[0]]
        i = np.rint((m['sfromtot'][pick]-origin)/60).astype(int)
        assert np.all(np.diff(i) > 0)
        n = i[-1]+1
        ship = np.zeros(n, bool)
        for j, k in zip(i, pick):
            session = m['Session'][k]
            ship[j] = ((session != 'Baseline' and not session.startswith('Post'))
                       or m['UPAS'][k] not in ('', 'None') or m['SON'][k] > 0)
        first = next(iter(np.flatnonzero(ship)), n)
        z, low, high = np.full((3, n), np.nan)
        for x, name in zip((z, low, high), ('depth_first', 'depth_min', 'depth_max')):
            x[i] = m[name][pick]
        phase, age, cyc, exposed, trend, step = states(z, low, high, ship)
        a = np.arange(30, n-2)
        t = a+2
        k = t if entry else a
        gaps = np.r_[0, np.cumsum(~np.isfinite(z))]
        ok = (gaps[t+1] == gaps[a-30]) & (phase[a] != 0)
        clean = np.ones(len(a), bool)
        starts = np.zeros(len(a), int)
        for idx in np.flatnonzero(labels & (c['ind'] == tag)):
            begin = (c['sfromtot'][idx]-origin)/60
            duration = np.nan_to_num(c['duration'][idx])
            finish = (begin + duration/60 if split else
                      (c['sfromtot'][idx] + duration - origin)/60)
            clean &= ~((begin < a+1) & (finish >= a-30))
            starts += (begin >= a+1) & (begin < t)
            counts['marks'] += 1
        counts['candidate_minutes'] += sum(starts > 0)
        counts['known_history'] += sum((starts > 0) & ok)
        ok &= clean
        counts['after_prior_screen'] += sum((starts > 0) & ok)
        if entry:
            ok &= (phase[t] == 1) & (z[t] <= 22.5)
        counts['at_issue'] += sum((starts > 0) & ok)
        complete = (t+end < n) & (gaps[np.minimum(n, t+end+1)] == gaps[t+1])
        counts['missing_future_marked'] += sum((starts > 0) & ok & ~complete)
        counts['missing_future_control'] += sum((starts == 0) & ok & ~complete)
        for j in np.flatnonzero(ok & complete):
            u, v = t[j], k[j]
            y = int(np.max(z[u+1:u+16]) >= 200) if entry else step[u+7:u+19].sum()/12
            rows.append((tag, a[j], phase[v], age[v], cyc[v], z[v], exposed[v],
                         trend[v], bool(starts[j]), u+end < first, y))
    print('entry' if entry else 'movement', ' '.join(f'{k}={v}' for k, v in counts.items()))
    return np.rec.fromrecords(rows, names='tag,a,phase,age,cycle,z,ship,trend,marked,pre,y')


def average(xs):
    return sum(xs)/len(xs) if xs else None


def number(x):
    return 'NA' if x is None else f'{x:+.9f}'


class Forecast:
    def __init__(self, rows, mapping, entry):
        self.r = r = rows
        self.entry = entry
        self.group = np.array([mapping[x[:8]] for x in r.tag])
        self.keys = sorted(set(mapping.values()))
        self.targets = np.flatnonzero(r.marked)
        self.controls = defaultdict(list)
        for j in np.flatnonzero(~r.marked):
            self.controls[(r.phase[j], r.ship[j], r.trend[j])].append(j)
        self.controls = {k: np.array(v) for k, v in self.controls.items()}

    @lru_cache(None)
    def matches(self, i, past):
        r = self.r
        p, age = r.phase[i], r.age[i]
        j = self.controls.get((p, r.ship[i], r.trend[i]), np.array([], int))
        if past:
            j = j[(r.tag[j] == r.tag[i]) & (r.cycle[j] != r.cycle[i]) & (r.a[j] <= r.a[i]-54)]
        else:
            j = j[self.group[j] != self.group[i]]
        if p != 1:
            j = j[abs(r.z[j]-r.z[i]) <= max(25., .15*r.z[i])]
        rest = p <= 2 and age >= 20
        if p <= 2:
            j = j[(r.age[j] >= 20) == rest]
        if not rest:
            j = j[abs(r.age[j]-age) <= (0, 1, 5, 10, 10, 10)[p]]
        cycles = defaultdict(list)
        for h in j:
            cycles[r.tag[h], r.cycle[h]].append(h)
        if not rest:
            return [[min(seq, key=lambda h: (abs(r.age[h]-age), r.a[h]))]
                    for seq in cycles.values()]
        return list(cycles.values())

    @lru_cache(None)
    def profile(self, i):
        z = defaultdict(list)
        for seq in self.matches(i, False):
            z[self.group[seq[0]]].append(self.r.y[seq].mean())
        return {day: (len(y), average(y)) for day, y in z.items()}

    @lru_cache(None)
    def baseline(self, i, omit):
        x = [v for k, v in self.profile(i).items() if k not in omit]
        if len(x) >= 3 and sum(n for n, _ in x) >= 10:
            return average([mu for _, mu in x])

    @lru_cache(None)
    def previous(self, i, omit, twice=False):
        result = []
        for cycle in self.matches(i, True):
            keep = [h for h in cycle if self.baseline(h, omit) is not None and
                    (not twice or self.previous(h, omit))]
            if keep:
                result.append(keep)
        return result

    def fold(self, held, omit):
        train = defaultdict(list)
        for i in self.targets:
            d = self.group[i]
            if d == held or d in omit:
                continue
            mu = self.baseline(i, omit | {held})
            if mu is not None:
                train[d].append(self.r.y[i]-mu)
        return average([average(y) for y in train.values()]), len(train)

    def evaluate(self, omit=frozenset(), calendar=False, twice=False):
        out = []
        for held in sorted(set(self.group[self.targets]) - set(omit)):
            if calendar and not held.startswith('sw19'):
                continue
            skip = frozenset(k for k in self.keys if k.startswith('sw19')) if calendar else omit
            b, train = self.fold(held, skip)
            if train < (1 if self.entry else 8):
                continue

            def loss(j, shift):
                value = self.baseline(j, skip) + shift
                if self.entry:
                    value = min(1., max(0., value))
                return (self.r.y[j]-value)**2

            for i in self.targets[self.group[self.targets] == held]:
                if self.baseline(i, skip) is None:
                    continue
                prev = self.previous(i, skip, twice)
                c = average([average([loss(j, 0)-loss(j, b) for j in seq]) for seq in prev])
                base, adjust = loss(i, 0), loss(i, b)
                out.append((held, train, self.r.y[i], b, base, adjust,
                            adjust if prev else base, c))
        return out

    def clear(self):
        for f in (self.matches, self.profile, self.baseline, self.previous):
            f.cache_clear()


def summary(rows):
    by = defaultdict(list)
    for row in rows:
        by[row[0]].append(row)
    paired = [r for r in rows if r[7] is not None]
    pairs = sorted(set(r[0] for r in paired))

    def mean(fn, keys):
        return average([average([fn(x) for x in by[k] if keys is by or x[7] is not None])
                        for k in keys])
    a, b, c = [mean(lambda x: x[j], by) for j in (4, 5, 6)]
    g = mean(lambda x: x[4]-x[5], pairs)
    control = mean(lambda x: x[7], pairs)
    return (len(rows), len(by), min((x[1] for x in rows), default=0), len(paired), len(pairs),
            a, b, c, g, control, None if g is None else g-control)


def run(label, model, twice=False, calendar=False, drops=True):
    rows = model.evaluate(calendar=calendar, twice=twice)
    result = summary(rows)
    print(label, 'eligible', len(model.targets), 'controls', len(model.r)-len(model.targets),
          'scored groups mintrain paired pairgroups base adjusted policy G C G-C')
    print('overall', *result[:5], *map(number, result[5:]))
    if label == 'parent':
        assert (len(model.targets), len(model.r), result[:2], result[3:5]) == (
            29, 32882, (28, 14), (15, 11))
        assert [round(v, 6) for v in result[5:8]] == [.206137, .207247, .187999]
    if calendar:
        print('eligible in 2019', sum(model.group[i].startswith('sw19') for i in model.targets))
    if not rows:
        print('no scores')
        return
    print('gain all, gain policy', number(result[5]-result[6]), number(result[5]-result[7]))
    if not drops:
        return
    print('group n n_paired observed_mean offset base adjusted policy G-C')
    for day in sorted(set(x[0] for x in rows)):
        group = [x for x in rows if x[0] == day]
        s = summary(group)
        print(day, len(group), s[3], number(average([x[2] for x in group])),
              number(group[0][3]), *map(number, s[5:8]), number(s[-1]))
    if model.entry:
        print('crossings', int(sum(r[2] for r in rows)), 'of', len(rows))
    changes = [summary(model.evaluate(frozenset({k}), twice=twice)) for k in model.keys]
    for name, left, right in [('all', 5, 6), ('policy', 5, 7), ('G-C', 8, 9)]:
        gains = [r[left]-r[right] for r in changes if r[left] is not None]
        print('refit', name, len(gains), 'of', len(changes),
              number(min(gains, default=None)), number(max(gains, default=None)),
              'positive', sum(x > 0 for x in gains))
    if model.entry:
        adequate = min(result[1], result[2], result[4]) >= 8
        robust = result[5] > result[6] and result[-1] is not None and result[-1] > 0 and all(
            r[-1] is not None and r[-1] > 0 and r[5] > r[6] for r in changes)
        print('decision', 'inconclusive' if not adequate else 'pass' if robust else 'failed')


def main(path):
    m, c = read(path)
    mapping = blocks(m)
    assert len(mapping) == 33 and len(set(mapping.values())) == 27
    for entry in (False, True):
        raw = roster(m, c, entry)
        if not entry:
            parent = Forecast(raw, {k: k for k in mapping}, False)
            run('parent', parent, drops=False)
            parent.clear()
        name = 'entry' if entry else 'movement'
        test = Forecast(raw, mapping, entry)
        run(name, test)
        if not entry:
            run(name+'-symmetric', test, twice=True)
        run(name+'-earlier-years', test, calendar=True, drops=False)
        test.clear()
        restricted = Forecast(raw[raw.pre], mapping, entry)
        run(name+'-before-ship', restricted, drops=False)
        restricted.clear()
        alt = Forecast(roster(m, c, entry, True), mapping, entry)
        run(name+'-split-arithmetic', alt)
        alt.clear()


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    main(sys.argv[1])
