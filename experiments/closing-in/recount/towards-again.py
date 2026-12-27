"""Independent reading of plan-towards.md, written by another model from its words. Only the paths were changed since

    python3 towards-again.py OUT FOLDER     click lists of ../../whale-minutes/listen.py, outputs of ../hear.py
"""
import csv
import gzip
import sys
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EXP = HERE.parents[1]
OUT, FOLDER = map(Path, sys.argv[1:3])
sys.path.insert(0, str(EXP / 'whale-minutes'))
import listen
from tables import compass

STATIONS = ('BLE', 'SAV', 'HAT', 'JAX', 'VAC', 'WIL')
DEVICES = dict(AMAR384='BLE2018-384', AMAR705='BLE2019-705',
               AMAR509='SAV2018-509', AMAR679='SAV2019-679')
SEED = 271626
DRAWS = 20000


def inputs():
    found, other, read = defaultdict(list), defaultdict(list), defaultdict(list)
    with (EXP / 'closing-in/buzz-sides.csv').open() as f:
        for r in csv.DictReader(f):
            if r['recorder'].startswith(STATIONS):
                found[r['recorder'], r['recording']].append(r)
    for filename in ('series.csv', 'second/series.csv'):
        with (EXP / 'buzz-ends-in-sound' / filename).open() as f:
            for r in csv.DictReader(f):
                device, stamp = r['recording'].split('.')
                other[DEVICES[device], stamp].append((float(r['start_s']), float(r['end_s'])))
    with (EXP / 'closing-in/look-south.csv').open() as f:
        for r in csv.DictReader(f):
            if r['kind'] == 'found':
                read[r['recorder'], r['recording'], r['bearing']].append(
                    (float(r['second']), r['one'] + r['two']))
    return found, other, read


def ranges(station):
    result = {}
    with gzip.open(EXP / 'whale-minutes/whales' / (station + '.csv.gz'), 'rt') as f:
        for r in csv.DictReader(f):
            if r['range']:
                result[r['recording'], r['bearing']] = float(r['range'])
    return result


def wrap(a):
    return (a + 180) % 360 - 180


@dataclass(eq=False)
class Track:
    name: str
    distance: float
    seconds: np.ndarray
    bearings: np.ndarray
    t: np.ndarray
    y: np.ndarray

    def angle(self, when, local):
        if local:
            near = self.y[abs(self.t-when) <= 30]
            if len(near):
                return float(self.name) + np.median(near)
        return np.interp(when, self.seconds, self.bearings)

    def windows(self, when, limit):
        i, k = self.t.searchsorted([when - limit, when + 5])
        j, m = self.t.searchsorted([when - 5, when + limit], side='right')
        if j-i >= 12 and m-k >= 12 and self.t[j-1]-self.t[i] >= 50 and self.t[m-1]-self.t[k] >= 50:
            return slice(i, j), slice(k, m)


def tracks(path, stamp, distances):
    station = path.parent.name
    cal = listen.array(station, stamp)
    with np.load(path) as z:
        where, clicks = z['where'], z['clicks']
    with np.load(OUT / station / path.name) as z:
        d, u = listen.lander.directions(z['d'], cal, 11.8)
    order = d[:, 0].argsort()
    t = d[order, 0].astype(float)
    az = compass(listen.lander.azel(u[order], cal['up'])[0])
    for number in np.unique(where[:, 0]):
        rows = where[where[:, 0] == number]
        a = np.unwrap(listen.lander.azel(rows[:, 2:], cal['up'])[0], period=360)
        name = f'{compass(a.mean()):.1f}'
        times = np.sort(clicks[clicks[:, 0] == number, 1])
        idx = np.clip(t.searchsorted(times), 1, len(t)-1)
        idx -= abs(t[idx-1]-times) < abs(t[idx]-times)
        assert np.all(abs(t[idx]-times) <= .002), (path, name)
        # One turn of the compass centred on this track; no accumulating wrap errors.
        yield Track(name, distances.get((stamp, name), np.nan), rows[:, 1], a + 90,
                    times, wrap(az[idx]-float(name)))


@dataclass
class Pair:
    station: str
    stamp: str
    s: float
    a: Track
    b: Track
    delta: float
    windows: tuple
    flags: frozenset

    @property
    def day(self):
        return self.station, self.stamp[:8]

    @property
    def buzz(self):
        return self.station, self.stamp, self.s, self.a.name

    def target(self, missing=np.nan):
        # Local horizontal coordinates, origin at B, x outward from the recorder.
        theta = np.deg2rad(abs(self.delta))
        ra = self.a.distance if np.isfinite(self.a.distance) else missing
        rb = self.b.distance if np.isfinite(self.b.distance) else missing
        return ra*np.cos(theta)-rb, ra*np.sin(theta), rb


def samples(limit, local=False):
    found, other, read = inputs()
    cases, calm = [], []
    for folder in sorted(FOLDER.iterdir()):
        station = folder.name
        if not station.startswith(STATIONS):
            continue
        distances = ranges(station)
        for path in sorted(folder.glob('*.npz')):
            stamp = path.stem.split('.')[1]
            key = station, stamp
            group = list(tracks(path, stamp, distances))
            if len(group) < 2:
                continue
            rows = sorted(found[key], key=lambda r: float(r['second']))
            events = [(float(r['second']), float(r['second']) + float(r['lasts'])) for r in rows]
            all_events = events + other[key]
            last_owner, last_any = {}, -np.inf
            for r, (s, _) in zip(rows, events):
                owner = r['owner']
                if not owner:
                    continue
                flags = set()
                if s - last_owner.get(owner, -np.inf) >= 15:
                    flags.add('owner')
                    last_owner[owner] = s
                if s - last_any >= 15:
                    flags.add('any')
                    last_any = s
                if not flags:
                    continue
                a, = [tr for tr in group if tr.name == owner]
                marks = [m for t, m in read[station, stamp, r['bearing']] if abs(t-s) <= .01]
                if marks:
                    flags.add('read')
                if marks == ['BB']:
                    flags.add('certain')
                    if r['goes_on'] and float(r['goes_on']) <= .25:
                        flags.add('stops')
                if not any(s-95 <= t < s for t, _ in events):
                    flags.add('prior-main')
                    if not any(s-95 <= t < s for t, _ in other[key]):
                        flags.add('prior')
                    if not any(s-95 <= t < s and u < s for t, u in other[key]):
                        flags.add('prior-merged')
                for b in group:
                    if b is a:
                        continue
                    w = b.windows(s, limit)
                    delta = wrap(a.angle(s, local)-b.angle(s, local))
                    if w and 15 <= abs(delta) <= 120:
                        cases.append(Pair(station, stamp, s, a, b, delta, w, frozenset(flags)))
            # A 50 s span on both sides makes earlier and later grid points impossible.
            end = max(t.t[-1] for t in group)
            for s in range(60, int(end-55)+1, 30):
                if any(t <= s+100 and u >= s-190 for t, u in all_events):
                    continue
                eligible = [(b, w) for b in group if (w := b.windows(s, limit))]
                for a in group:
                    if not np.any(abs(a.t-s) <= 5):
                        continue
                    flags = frozenset(['both'] if any(a is tr for tr, _ in eligible) else [])
                    for b, w in eligible:
                        delta = wrap(a.angle(s, local)-b.angle(s, local))
                        if 15 <= abs(delta) <= 120:
                            calm.append(Pair(station, stamp, s, a, b, delta, w, flags))
    return cases, calm


def slope(t, y, median):
    if median:
        i, j = np.triu_indices(len(t), 1)
        ok = t[i] != t[j]
        return 60*np.median((y[j]-y[i])[ok] / (t[j]-t[i])[ok])
    x = t - t.mean()
    return 60*(x @ y)/(x @ x)


def plant(p, median, missing):
    x, y, radius = p.target(missing)
    distance = np.hypot(x, y)
    if not np.isfinite(distance):
        return np.nan
    t = p.b.t[p.windows[1]] - p.s
    fraction = np.clip(1.4*(t-10)/distance, 0, 1)
    angle = np.degrees(np.arctan2(y*fraction, radius+x*fraction))
    return slope(t, angle, median)


def calibration(calm, median, baseline, method):
    tracks = {tr for p in calm for tr in (p.a, p.b)}
    missing = np.nanmedian([tr.distance for tr in tracks])
    complete = sum(np.isfinite(p.a.distance + p.b.distance) for p in calm)
    if method == 'published':
        return 1.63, 'scale supplied by plan, not estimated'
    if method == 'complete':
        missing = np.nan
    adds = np.array([plant(p, median, missing) for p in calm])
    if method == 'replace':
        adds -= baseline[:, 1]
    note = f'{complete} fully ranged'
    if np.isfinite(missing):
        note += f'; missing radii set to {missing:.0f} m'
    return np.nanmean(adds), note


def measure(pairs, median=False):
    cache = {}
    values = []
    for p in pairs:
        key = p.b, p.s
        if key not in cache:
            cache[key] = np.array([slope(p.b.t[w], p.b.y[w], median) for w in p.windows])
        values.append(np.sign(p.delta)*cache[key])
    return np.array(values)


def cell(p, inclusive):
    return 2*int(p.s > 210 if inclusive else p.s >= 210) + int(abs(p.delta) > 45)


def by_day(pairs, measures, index, inclusive):
    sums = np.zeros((len(index), 4, 3))
    for p, (before, after) in zip(pairs, measures):
        sums[index[p.day], cell(p, inclusive)] += (1, after-before, after-before/3)
    return sums


def estimate(case, control, full):
    # Average within each control cell, then give one vote to each case.
    count = case[..., :1]
    difference = case[..., 1:] - count*control[..., 1:]/control[..., :1]
    return difference.sum(axis=-2)/count.sum(axis=-2) * (100/full)


def bootstrap(cases, calm, full, fixed=False):
    if fixed:
        cases = cases[cases[:, :, 0].sum(axis=1) > 0]
    n = len(cases)
    draws = np.random.default_rng(SEED).multinomial(n, np.full(n, 1/n), DRAWS)
    def totals(data):
        return (draws @ data.reshape(n, -1)).reshape(DRAWS, 4, 3)
    c = totals(cases)
    k = calm.sum(0) if fixed else totals(calm)
    assert np.all(k[..., 0] > 0) and np.all(c[..., 0].sum(axis=1) > 0)
    samples = estimate(c, k, full)
    return np.percentile(samples, [2.5, 97.5], axis=0)


def verdict(results, widen):
    point, interval = results[0]
    low, high = point + widen*(interval-point)
    sub = np.array([v for v, _ in results[1:]])
    if (low > 0).all() and (sub > 0).all():
        return 'on balance they turn towards it'
    if (high < 0).all() and (sub < 0).all():
        return 'on balance they turn away from it'
    if (high < 20).all():
        return 'no prompt turning towards it on balance'
    return 'it cannot be told'


def fmt(v):
    return ' / '.join(f'{x:+.2f}' for x in v)


def analyse(write, label, cases, calm, *, median=False, prior='prior', inclusive=False,
            fixed=False, detail=False, method='add'):
    before_after = measure(cases, median)
    baseline = measure(calm, median)
    full, note = calibration(calm, median, baseline, method)
    days = sorted({p.day for p in cases + calm})
    index = {day: i for i, day in enumerate(days)}
    control = by_day(calm, baseline, index, inclusive)
    pooled = control.sum(axis=0)
    write(f'\n{label}')
    write(f'{len(cases)} cases, {len({p.buzz for p in cases})} buzzes, {len({p.day for p in cases})} days; '
          f'{len(calm)} calm pair-minutes on {len({p.day for p in calm})} days; '
          f'full turn +{full:.4f} deg/min ({note}).')
    results = []
    for flag, title in [(None, 'All'), (prior, 'No prior buzz'), ('stops', 'Both certain + A stops')]:
        mask = np.array([not flag or flag in p.flags for p in cases])
        subset = [p for p, keep in zip(cases, mask) if keep]
        table = by_day(subset, before_after[mask], index, inclusive)
        point = estimate(table.sum(0), pooled, full)
        interval = bootstrap(table, control, full, fixed)
        results.append((point, interval))
        def line(width):
            lo, hi = point + width*(interval-point)
            return ' / '.join(f'{v:+.2f} [{l:+.2f}, {h:+.2f}]' for v, l, h in zip(point, lo, hi))
        write(f'  {title} ({len(subset)} cases, {len({p.buzz for p in subset})} buzzes, '
              f'{len({p.day for p in subset})} days): {line(1.28)}')
        if detail:
            write(f'    Without widening: {line(1)}')
    write('  Verdict: ' + verdict(results, 1.28) + '. Without widening: ' + verdict(results, 1) + '.')
    if detail:
        describe(write, cases, before_after, pooled, index, full, baseline)
    return results[0][0], full, pooled


def describe(write, cases, measures, pooled, index, full, baseline):
    def score(keep):
        pairs = [p for p, k in zip(cases, keep) if k]
        table = by_day(pairs, measures[keep], index, False)
        return estimate(table.sum(0), pooled, full)
    separation = np.array([np.hypot(*p.target()[:2]) for p in cases])
    known = np.isfinite(separation)
    certain = np.array(['certain' in p.flags for p in cases])
    blake = np.array([p.station.startswith('BLE') for p in cases])
    near = np.array([abs(p.delta) <= 45 for p in cases])
    write(f'  Cases by cell (early near, early far, late near, late far): {np.bincount([cell(p,False) for p in cases])}.')
    write(f'  Calm by cell: {pooled[:, 0].astype(int)}. Mean calm readings, deg/min, by cell:')
    for n, x, y in pooled:
        write(f'    {fmt([x/n,y/n])}')
    write(f'  Raw case mean before / after, deg/min: {fmt(measures.mean(0))}; calm: {fmt(baseline.mean(0))}.')
    write(f'  Raw case SD before / after: {fmt(measures.std(0, ddof=1))}; calm: {fmt(baseline.std(0, ddof=1))}.')
    write(f'  Matched blind ratings: {len({p.buzz for p in cases if "read" in p.flags})} buzzes; both B: '
          f'{len({p.buzz for p in cases if "certain" in p.flags})}.')
    write(f'  Known A–B distances: {known.sum()}, median {np.nanmedian(separation):.0f} m; '
          f'{(separation < 800).sum()} under 800 m. Descriptive only (%):')
    for name, mask in [('Both B', certain), ('<=45°', near), ('>45°', ~near),
                       ('<=1000 m', separation <= 1000), ('>1000 m', separation > 1000),
                       ('Blake', blake), ('Elsewhere', ~blake)]:
        write(f'    {name} ({mask.sum()}): {fmt(score(mask))}')
    visits = {}
    previous, visit = None, 0
    for station, stamp in sorted({p.day for p in cases}):
        day = date.fromisoformat(stamp)
        if previous is None or station != previous[0] or (day-previous[1]).days > 1:
            visit += 1
        visits[station, stamp] = visit
        previous = station, day
    which = np.array([visits[p.day] for p in cases])
    without = np.array([score(which != v) for v in range(1, visit+1)])
    write(f'  Drop one of {visit} visits (adjacent case days per recorder, controls fixed): '
          f'min {fmt(without.min(0))}, max {fmt(without.max(0))}.')


def main():
    assert wrap(179 - (-179)) == -2
    for median in (False, True):
        assert np.isclose(slope(np.arange(5.), np.arange(5.)*.1, median), 6.)
    rows = []
    write = rows.append
    write('Independent count from plan-towards.md | percent of planted turn | 95% intervals')
    write('Order throughout: after minus before / after minus one third before. Positive is towards A.')
    write('The same four-cell calm comparison is made separately for each group. Only the two all-case')
    write('intervals vote; both subgroup point estimates must have the right sign for a directional verdict.')
    candidates, controls = samples(95)
    cases = [p for p in candidates if 'owner' in p.flags]
    calm = [p for p in controls if 'both' in p.flags]
    point, full, pooled = analyse(write, 'Main reading, 5–95 s', cases, calm, detail=True)
    write('''
What I counted and where the words leave choices
  I did not recover the exact membership from the prose. The public plan gives 808 cases,
  387 buzzes on 48 days, 4,782 controls on 58 days, pure groups 273 and 304, plant +1.63.
  The matching buzz total is not an identity check: my set misses three blind-list starts
  and includes four without a matching blind rating. The ratings did not select the cases.
  Keep the first known start per owner in a recording, then starts >=15 s from the last kept.
  Interpolate unwrapped 30 s track azimuths at start; accept wrapped gaps 15° through 120°.
  Match each tracked click to the nearest calibrated loud click within 2 ms. Use ordinary
  least squares on each click's azimuth relative to its track name (wrapped to ±180°).
  In each closed window require >=12 clicks spanning >=50 s. No extra outlier rejection.
  Prior = no start in [−95,0) from either list, including unknown owners. Match blind calls
  by recorder, recording, beam name and start within 0.01 s. Require both B and goes_on <=0.25
  for the second subgroup; blank is not a stop.
  Calm: ordered pairs at multiples of 30 s from recording start, both whales pass the windows,
  A clicks at least once within ±5 s. Reject any buzz interval touching [−190,+100] in that
  recording, including T-3287. Match on start <210 s and separation <=45°. Give every case
  equal weight and subtract its cell's calm mean, not the mean over the four cells.
  Plant in the horizontal plane with A fixed. B starts after 10 s, swims at 1.4 m/s towards
  A, stops on arrival. Measure the extra angular trajectory at B's actual post-click times.
  To plant in every control I fill missing radii with the median known radius over distinct
  control tracks, never for the observed distance subgroups. The plan does not specify how
  to handle missing distances or whether the plant replaces or adds to prior movement.
  Day = recorder × UTC date at recording start. Resample whole days with replacement from
  the union of case and calm days, jointly recompute the four control means and case mix,
  keep plant scale fixed. 20,000 draws (seed 271626); take 2.5/97.5 percentiles and multiply
  each endpoint's distance from the observed estimate by 1.28. No claim about slower turns,
  hearing a buzz, or how often opposite responses cancel.''')
    write('\nAmbiguities and one-at-a-time alternatives (change from main in percentage points):')
    def variant(name, a=cases, b=calm, **options):
        value, _, _ = analyse(write, name, a, b, **options)
        write('  Change in all: ' + fmt(value-point))
    variant('Medians: Theil–Sen slope (median of all within-window click-pair slopes), including plant.', median=True)
    short, short_calm = samples(65)
    variant('5–65 s: reselect both samples with the same 12 clicks and 50 s span; replant.',
            [p for p in short if 'owner' in p.flags], [p for p in short_calm if 'both' in p.flags])
    variant('Calm only at Blake Escarpment (including the plant); all case sites retained.',
            b=[p for p in calm if p.station.startswith('BLE')])
    variant('Resample case days alone, not the calm pool.', fixed=True)
    variant('Plant only in calm pairs with both measured ranges; no imputation.', method='complete')
    variant('Replace observed calm post-motion by planted motion instead of adding it.', method='replace')
    variant('Use the published plan’s 1.63 deg/min scale rather than my independent plant.', method='published')
    local, local_calm = samples(95, local=True)
    variant('Angle by median click bearing within ±30 s (interpolate only if no such clicks).',
            [p for p in local if 'owner' in p.flags], [p for p in local_calm if 'both' in p.flags])
    variant('A clicks within 5 s in calm, but need not pass the two windows itself.', b=controls)
    variant('Merge known starts across all owners within 15 s, not per owner.',
            a=[p for p in candidates if 'any' in p.flags])
    variant('Count T-3287 entries overlapping the current start as the same event for prior exclusion.', prior='prior-merged')
    variant('Prior exclusion from buzz-sides only (T-3287 still vetoes calm).', prior='prior-main')
    variant('Assign exactly 210 s to early rather than late.', inclusive=True)
    write('\nTen main cases drawn without replacement, seed ' + str(SEED) + '.')
    write('A/B are track names (deg). Gap=A−B at start, wrapped. n/span in s; slopes and raw readings in deg/min;')
    write('net % subtracts the matching calm means. Flags: prior = no prior start; stops = both B and A stops.')
    write('recorder recording start_s A B gap before_n/span after_n/span before after raw1 raw2 net1% net2% prior stops')
    chosen = [cases[i] for i in np.random.default_rng(SEED).choice(len(cases), 10, replace=False)]
    for p, (x, y) in zip(chosen, measure(chosen)):
        raw = np.array([y-x, y-x/3])
        n, v, w = pooled[cell(p, False)]
        net = (raw - np.array([v,w])/n)*100/full
        coverage = ' '.join(f'{len(p.b.t[q])}/{np.ptp(p.b.t[q]):.2f}' for q in p.windows)
        write(f'{p.station} {p.stamp} {p.s:.3f} {p.a.name} {p.b.name} {p.delta:+.2f} {coverage} '
              f'{x:+.4f} {y:+.4f} {raw[0]:+.4f} {raw[1]:+.4f} {net[0]:+.2f} {net[1]:+.2f} '
              f'{int("prior" in p.flags)} {int("stops" in p.flags)}')
    (HERE / 'towards-again.txt').write_text('\n'.join(rows)+'\n')
    print('\n'.join(rows))


if __name__ == '__main__':
    main()
