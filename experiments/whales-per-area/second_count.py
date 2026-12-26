"""The count a second time, by an agent (GPT-6.2 Sol) that had only plan.md and the tables, not count.py, its output or anything published. python3 second_count.py > second-count.txt"""

import argparse
import math
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
KEY = ['recorder', 'recording']
TRACK = KEY + ['whale']
ENT, IN, JB = 'entrance', '85 km inside', 'Jordan Basin'
SITE = dict.fromkeys(('2022', '2023', '2024'), ENT) | dict.fromkeys(('AEON2-507', 'AEON2ECS-507', 'AE22023-705'), IN) | dict.fromkeys(('AEON4-504', 'AEON4JOB-929'), JB)
PAIRS = ((ENT, ENT), (IN, IN), (JB, IN), (IN, ENT))
AREA = math.pi / 4  # 5 km circle, in hundreds of square kilometres
Q = (.00625, .99375)
N = 4000


def load(name):
    p = next(p for folder in (ROOT, ROOT / 'counted') for p in (folder / (name + '.csv'), folder / (name + '.csv.gz')) if p.exists())
    return pd.read_csv(p, dtype={'recorder': str})


def dates(frame):
    t = pd.to_datetime(frame.recording, format='%Y%m%dT%H%M%SZ', utc=True)
    day = t.dt.floor('D')
    return frame.assign(day=day, month=t.dt.month, year=t.dt.year,
                        winter=~t.dt.month.between(6, 11), place=frame.recorder.map(SITE),
                        week=day - pd.to_timedelta(day.dt.day_of_week, unit='D'))


def dist_angle(a, b):
    return abs((a - b + 180) % 360 - 180)


def union(intervals):
    last = -np.inf
    total = 0.
    for start, stop in sorted(intervals):
        total += max(0., stop - max(start, last))
        last = max(last, stop)
    return total


def ratio(a, b):
    with np.errstate(divide='ignore', invalid='ignore'):
        return np.asarray(a, float) / b


def bounds(draws):
    # 0/0 is unidentified: allow it at either end. Keep infinite draws.
    return tuple(np.quantile(np.where(np.isnan(draws), fill, draws), q, method='inverted_cdf')
                 for q, fill in zip(Q, (0, np.inf)))


def track_values(w, radius=5000):
    return {col: (w.span.where(test, 0).groupby([w[k] for k in KEY]).sum()) for col, test in {
        'base': w.distance.lt(radius), 'pulse': w.distance.lt(radius) & w.pulse,
        'high': w.high.lt(radius), 'low': w.low.lt(radius),
        'unknown_low': w.low.lt(radius) | w.distance.isna(),
        'min3': w.distance.lt(radius) & w.span.ge(3),
        'win3': w.distance.lt(radius) & w.minutes.ge(3),
        }.items()}


def collapse(w, angle, overlap):
    def duration(g):
        tracks = sorted(g[['from', 'to', 'bearing']].itertuples(index=False, name=None))
        edges = sorted({t for a, b, _ in tracks for t in (a, b)})
        elapsed = 0.
        for a, b in zip(edges, edges[1:]):
            active = [r for l, h, r in tracks if l <= a and h >= b]
            groups = [{i} for i in range(len(active))]
            if overlap:
                for i, x in enumerate(active):
                    for j, y in enumerate(active[:i]):
                        if dist_angle(x, y) <= angle:
                            g1 = next(g for g in groups if i in g)
                            g2 = next(g for g in groups if j in g)
                            if g1 is not g2:
                                groups.remove(g2)
                                g1.update(g2)
            elapsed += (b-a) * (len(groups) if overlap else bool(active))
        return elapsed

    return w.groupby(KEY, sort=False)[['from', 'to', 'bearing']].apply(duration)


def mixed_matches(mix, tracks, angle=10, cap=False, pulse=False):
    recovered = {}
    for x in tracks.itertuples(index=False, name=None):
        r, host, a, b, bearing, dist, clear = x
        if dist < 5000 and (clear or not pulse):
            recovered.setdefault((r, host), []).append((a, b, bearing))
    credited, offered = [], []
    for r, host, a, b, bearing, seconds in mix[KEY + ['from', 'to', 'bearing', 'seconds']].itertuples(index=False, name=None):
        if cap:
            b = max(a, min(b, seconds/60))
        intervals = [(max(a, c), min(b, d)) for c, d, x in recovered.get((r, host), [])
                     if dist_angle(bearing, x) <= angle and min(b, d) > max(a, c)]
        credited.append(union(intervals))
        offered.append(b-a)
    return mix.assign(found=credited, offered=offered)


def paired(frame, pair):
    a, b = pair
    if a == b:
        f = frame[frame.place.eq(a)]
        return f.assign(side=(~f.winter).astype(int))
    f = frame[frame.place.isin(pair)]
    dates_both = f.groupby('day').place.nunique().loc[lambda x: x.eq(2)].index
    return f[f.day.isin(dates_both)].assign(side=lambda x: x.place.eq(b).astype(int))


def maps(f, mode='exposure'):
    if mode == 'day':
        f = f.drop_duplicates(['side', 'day']).assign(exposure=1.)
    elif mode == 'month':
        f = f.drop_duplicates(['side', 'month']).assign(exposure=1.)
    vals = ['density', 'lower', 'upper']
    sums = f[vals].mul(f.exposure, axis=0).groupby(f.side).sum()
    v = sums.div(f.groupby('side').exposure.sum(), axis=0).reindex([0, 1]).to_numpy()
    return v[0,0]/v[1,0], v[0,1]/v[1,2], v[0,2]/v[1,1]


def point(f, columns=('base', 'base'), correction=None):
    y = f[columns[0]].where(f.side.eq(0), f[columns[1]]) * f.weight
    if correction is not None:
        y = y / pd.MultiIndex.from_frame(f[['place','winter']]).map(correction).to_numpy()
    return y.groupby(f.side).sum().reindex([0, 1]).to_numpy() / f.groupby('side').exposure.sum().reindex([0, 1]).to_numpy() / AREA


def counts(rng, n):
    return rng.multinomial(n, np.full(n, 1/n), size=N).astype(float)


def uncertainty(f, columns, mixed=None, gamma='joint', paired_weeks=False):
    rng = np.random.default_rng(20261226)
    f = f.assign(y=f[columns[0]].where(f.side.eq(0), f[columns[1]]))
    week_counts = {}
    num = np.zeros((N, 2))
    den = np.zeros((N, 2))
    mixed_groups = {}
    if mixed is not None:
        # Resample the same donor together across seasons, including unrecovered donors.
        for rec, g in mixed.groupby('recorder', sort=False):
            donors = pd.MultiIndex.from_frame(g[['giver','whale']].drop_duplicates())
            boot = counts(rng, len(donors))
            for season, h in g.groupby('winter', sort=False):
                values = h.set_index(['giver','whale'])[['found','offered']].reindex(donors, fill_value=0)
                mixed_groups.setdefault((SITE[rec], season), []).append(boot @ values.to_numpy())
        recovery = {k: ratio(t[:, 0], t[:, 1]) for k, v in mixed_groups.items() if len(v) for t in [sum(v)]}
    common = np.sort(f.week.unique()) if paired_weeks else None
    if paired_weeks:
        shared = counts(rng, len(common))
    for rec, g in f.groupby('recorder', sort=True):
        weeks = common if paired_weeks else np.sort(g.week.unique())
        week_counts[rec] = (weeks, shared if paired_weeks else counts(rng, len(weeks)))
    pooled = {}
    for (rec, side, winter), g in f.groupby(['recorder','side','winter'], sort=True):
        weeks, boot = week_counts[rec]
        key = (SITE[rec], winter)
        z = g.assign(wy=g.weight * g.y)
        den[:, side] += boot @ z.groupby('week').exposure.sum().reindex(weeks, fill_value=0).to_numpy()
        by = [z[z.why.ne('before')]] if gamma != 'separate' else [u for _, u in z[z.why.ne('before')].groupby('why')]
        raw = boot @ z[z.why.eq('before')].groupby('week').wy.sum().reindex(weeks, fill_value=0).to_numpy()
        for d in by:
            if d.empty:
                continue
            agg = d.assign(hit=d.y.gt(0), n=1).groupby('week')[['wy','hit','weight','n']].sum()
            u = boot @ agg.reindex(weeks, fill_value=0).to_numpy()
            if gamma == 'pooled':
                pooled.setdefault((side, key), []).append(u)
            else:
                raw += gamma_minutes(rng, f, u, key, rec, gamma)
        if mixed is not None:
            with np.errstate(invalid='ignore'):
                raw = ratio(raw, recovery.get(key, np.full(N, np.nan)))
        num[:, side] += raw
    for (side, key), chunks in pooled.items():
        raw = gamma_minutes(rng, f, sum(chunks), key, None, gamma)
        num[:, side] += ratio(raw, recovery[key]) if mixed is not None else raw
    return bounds(ratio(ratio(num[:, 0], den[:, 0]), ratio(num[:, 1], den[:, 1])))


def gamma_minutes(rng, frame, stats, key, rec, gamma):
    y, hit, weight, n = stats.T
    if gamma == 'none':
        return y
    pool = frame[frame.why.ne('before') & frame.y.gt(0)]
    local = pool[pool.place.eq(key[0]) & pool.winter.eq(key[1])]
    exemplar = local[local.recorder.eq(rec)] if rec is not None else local
    if exemplar.empty:
        exemplar = local if len(local) else pool[pool.place.eq(key[0])]
    if exemplar.empty:
        exemplar = pool
    span = exemplar.y.mean() if len(exemplar) else frame.y[frame.y.gt(0)].mean()
    span = span if np.isfinite(span) else 3.
    scale = np.divide(y, hit, out=span*np.divide(weight, n, out=np.zeros_like(n), where=n>0), where=hit>0)
    return rng.gamma(hit+.5) * scale


def check(case, direction):
    _, ci, ref = case
    return bool(ci[0] > ref[2] if direction > 0 else ci[1] < ref[1])


def estimate(f, cols=('base','base'), mixed=None, gamma='joint', together=False, map_mode='exposure'):
    rec = (mixed.groupby(['place','winter'])[['found','offered']].sum().eval('found/offered').to_dict()
           if mixed is not None else None)
    ref = maps(f, map_mode)
    if rec is not None and not set(zip(f.place,f.winter)).issubset(rec):
        return (np.nan,np.nan), (0,np.inf), ref
    return point(f, cols, rec), uncertainty(f, cols, mixed, gamma, together), ref


def strongest(f, side):
    z = f[f.side.eq(side)]
    return (z.base*z.weight).groupby(z.week).sum().idxmax()


def near_minutes(z, col='base'):
    return (z[col]*z.weight).groupby(z.side).sum().reindex([0, 1], fill_value=0).to_numpy()


def loo(f, by, direction):
    # Subtract each group from side totals; avoids re-scanning the recordings for every week.
    z = f.assign(y=f.base*f.weight, **{v: f[v]*f.exposure for v in ['density','lower','upper']})
    fields = ['y','exposure','density','lower','upper']
    tot = z.groupby('side')[fields].sum().to_numpy()
    arr = z.groupby([by,'side'])[fields].sum().unstack('side', fill_value=0)
    remain = tot[None,:,:] - arr.to_numpy().reshape(len(arr), len(fields), 2).transpose(0,2,1)
    with np.errstate(divide='ignore', invalid='ignore'):
        q = remain[:,:,0:1]/remain[:,:,1:2]
        mm = remain[:,:,2:]/remain[:,:,1:2]
        rates = q[:,0,0]/q[:,1,0]
        center = mm[:,0,0]/mm[:,1,0]
        edge = mm[:,0,2]/mm[:,1,1] if direction>0 else mm[:,0,1]/mm[:,1,2]
        margin = rates/edge
    order = np.argsort(np.where(np.isfinite(margin), margin if direction>0 else -margin, np.inf))
    return [(arr.index[i], rates[i], center[i], edge[i]) for i in order if np.isfinite(margin[i])]


def attacks(f, source, whales, mixes, base, mixed_est):
    p, ci, m = base
    r = p[0]/p[1]
    print(f'  bias required (point/map center, point/map upper, lower/map upper): {r/m[0]:.4g}, {r/m[2]:.4g}, {ci[0]/m[2]:.4g}; JB minutes removed to reach upper={1-m[2]/r:.2%}')
    probes = []
    for col in ['month','ym','week','day']:
        ranked = loo(f, col, 1)
        least_point = ranked[0][0]
        worst = (np.inf, None, None)
        for omitted, _, _, _ in ranked[:1] if col == 'day' else ranked:
            s = estimate(f[f[col].ne(omitted)])
            candidate = s[1][0]/s[2][2]
            if omitted == least_point:
                probes.append((f'omit {col} {omitted} (weakest point relative to map)', s))
            if candidate < worst[0]:
                worst = candidate, omitted, s
        if worst[1] != least_point:
            probes.append((f'omit {col} {worst[1]} (weakest lower limit relative to map)', worst[2]))
    for rec in sorted(f.recorder.unique()):
        g = paired(source[source.recorder.ne(rec)], (JB,IN))
        if g.side.nunique() == 2:
            probes.append((f'omit recorder {rec}', estimate(g)))
    for name in ['collapse15','collapse45','collapseall','longest']:
        probes.append((f'JB {name}', estimate(f, (name,'base'))))
    for label, cols in [('distance missing + limits', ('high','unknown_low')), ('JB sure upper limits, IN nominal', ('high','base')),
                        ('JB confirmed pulses and guaranteed near', ('pulse_high','base')),
                        ('both sides clear pulses plus adverse limits', ('pulse_high','pulse_low'))]:
        probes.append((label, estimate(f, cols)))
    for limit in [1, 2, 4, 8, 12]:
        g = f.assign(weight=f.weight.clip(upper=limit)).assign(exposure=lambda x:x.weight*x.seconds/60)
        probes.append((f'cap weights {limit:g}', estimate(g)))
    for side in [0,1]:
        for factor in [.25,.5,2,4]:
            g = f.assign(weight=f.weight.where(f.side.ne(side) | f.why.eq('before'), f.weight*factor)).assign(exposure=lambda x:x.weight*x.seconds/60)
            probes.append((f'{[JB,IN][side]} drawn weights ×{factor:g}', estimate(g)))
    for reason in ['before','drawn','drawn again']:
        g = f[f.why.ne(reason)]
        probes.append((f'omit {reason}', estimate(g)))
    probes.append(('first random draw only (original full stratum weights)', estimate(first_draw(f))))
    # Counterfactual: dial down inside random-sample weights towards dropping those rows.
    inside_draw = f.side.eq(1) & f.why.ne('before')
    def reweight(factor):
        scale = np.where(inside_draw, factor, 1)
        return f.assign(weight=f.weight*scale, exposure=f.exposure*scale)
    if ratio(*point(reweight(0))) <= maps(reweight(0))[2]:
        lo, hi = 0., 1.
        for _ in range(24):
            mid = (lo+hi)/2
            g = reweight(mid)
            if ratio(*point(g)) <= maps(g)[2]:
                lo = mid
            else:
                hi = mid
        probes.append((f'inside drawn weights ×{lo:.5g} takes point down to map edge', estimate(reweight(lo))))
    else:
        probes.append(('inside first and second draws given zero weight', estimate(reweight(0),gamma='none')))
    lo, hi = 0., 1.
    for _ in range(10):
        mid = (lo+hi)/2
        if check(estimate(reweight(mid)),1):
            hi = mid
        else:
            lo = mid
    probes.append((f'inside drawn weights ×{lo:.4g} loses interval separation', estimate(reweight(lo))))
    j = f[f.side.eq(0)].assign(contrib=lambda d:d.base*d.weight).sort_values('contrib', ascending=False)
    top = j.head(1).iloc[0]
    g = f.assign(base=f.base.where(f.index != top.name, 0))
    probes.append((f'zero largest weighted recording {top.recorder}/{top.recording} ({top.contrib:g} min)', estimate(g)))
    h = f.groupby('side').noise.quantile([.1,.25,.5,.75,.9]).unstack()
    for q in h.columns:
        for quiet in [True,False]:
            cutoff = float(f.noise.quantile(q))
            z = f[f.noise.le(cutoff) if quiet else f.noise.ge(cutoff)]
            probes.append((f'noise {"≤" if quiet else "≥"}{cutoff:g} dB', estimate(z)))
    for band in [(-78,-73),(-73,-68),(-68,-63),(-63,-58)]:
        z = f[f.noise.between(*band)]
        probes.append((f'noise {band[0]} to {band[1]} dB', estimate(z)))
    noise_bin = pd.cut(f.noise,[-np.inf,-81.3,-75,-67.4,-62.4,-59.4,np.inf])
    groups = f.groupby([f.side,noise_bin], observed=True).exposure.sum()
    common = groups.groupby(level=1,observed=True).sum()
    factors = common.div(common.sum()) / groups
    scale = pd.MultiIndex.from_arrays([f.side,noise_bin]).map(factors) * f.side.map(f.groupby('side').exposure.sum())
    probes.append(('each site reweighted to common pooled noise distribution',
                   estimate(f.assign(weight=f.weight*scale,exposure=f.exposure*scale))))
    for gamma in ['none','pooled','separate']:
        probes.append((f'adverse bounds, {gamma} gamma', estimate(f, ('high','low'), gamma=gamma)))
    probes.append(('adverse bounds, paired weeks', estimate(f, ('high','low'), together=True)))
    for col in ['min3','win3']:
        probes.append((col, estimate(f, (col,col))))
    for scale in np.arange(1., 5.01, .1):
        j = whales[whales.recorder.map(SITE).eq(JB)]
        z = j.span.where(j.distance < 5000/scale, 0).groupby([j[k] for k in KEY]).sum()
        g = f.assign(perturb=pd.MultiIndex.from_frame(f[KEY]).map(z).fillna(0))
        rr = ratio(*point(g, ('perturb','base')))
        if rr < m[2]:
            print(f'  all JB distance estimates ×{scale:.1f} (IN unchanged) puts point at {rr:.4g} vs map upper {m[2]:.4g}'); break
    for scale in [1.1,1.25,1.5,2,3]:
        rj = 5000/scale
        ri = 5000*scale
        limits = np.where(whales.recorder.map(SITE).eq(JB), rj, ri)
        z = whales.span.where(whales.distance < limits, 0).groupby([whales[k] for k in KEY]).sum()
        g = f.assign(perturb=pd.MultiIndex.from_frame(f[KEY]).map(z).fillna(0))
        probes.append((f'adverse systematic distance ×{scale:g} JB / ÷{scale:g} IN', estimate(g, ('perturb','perturb'))))
    # Treat overlapping recordings as duplicates even where the tracks or their bearings differ.
    candidates = f[f.base.gt(0)].assign(start=pd.to_datetime(f.recording,format='%Y%m%dT%H%M%SZ',utc=True))
    inside = candidates[candidates.side.eq(1)].sort_values('start')
    times = inside.start.dt.as_unit('s').astype('int64').to_numpy()
    ends = times + inside.seconds.to_numpy()
    jb = candidates[candidates.side.eq(0)]
    start = jb.start.dt.as_unit('s').astype('int64').to_numpy()
    lo = np.searchsorted(times,start-540)
    hi = np.searchsorted(times,start+jb.seconds.to_numpy())
    overlap = [np.any(ends[a:b]>t) for a,b,t in zip(lo,hi,start)]
    coincident = jb.index[overlap]
    probes.append((f'zero all {len(coincident)} JB near recordings that overlap any IN near recording',
                   estimate(f.assign(base=f.base.where(~f.index.isin(coincident),0)))))
    g = f[f.side.eq(0)].groupby('recorder').day.agg(['min','max'])
    print('  JB recorder dates in common period: '+', '.join(f'{r.Index}: {r.min:%F}–{r.max:%F}' for r in g.itertuples()))
    for label, x in probes:
        print('  ATTACK', label, fmt(x), 'breaks' if not check(x,1) else 'still above')
    for mt, mix in mixes.items():
        g = mix[mix.place.isin((JB,IN))]
        s = g.groupby(['place','winter'])[['found','offered']].sum().assign(p=lambda x:x.found/x.offered)
        print(f'  MIX {mt}:', '; '.join(f'{k[0]} {"Dec–May" if k[1] else "Jun–Nov"} {row.p:.2%} ({row.found:g}/{row.offered:g} min)' for k,row in s.iterrows()), fmt(mixed_est[mt]))
    mg = mixes['base']
    for desc, g in [('only overlapping recorders',mg[mg.recorder.isin(f.recorder)]),
                    ('only overlapping days and recorders',mg[mg.recorder.isin(f.recorder)&mg.day.isin(f.day)]),
                    ('host design-weighted',mg.assign(found=mg.found*mg.host_weight,offered=mg.offered*mg.host_weight))]:
        print(f'  MIX {desc}:', fmt(estimate(f,mixed=g[g.place.isin((JB,IN))])))
    for mode, g in [('both sides common host noise', mixes['base'].query('-72 <= noise <= -64')),
                    ('donor ≤3 km',mixes['base'].query('distance <= 3000')), ('donor 3–5 km',mixes['base'].query('distance > 3000'))]:
        s = g[g.place.isin((JB,IN))].groupby('place')[['found','offered']].sum().eval('found/offered')
        print(f'  MIX {mode}: JB {s[JB]:.2%}, IN {s[IN]:.2%}, ratio {s[JB]/s[IN]:.3g}')


def first_draw(f):
    b = f.assign(block=f.recording.str[:8]+(f.recording.str[9:11].astype(int)//6).astype(str))
    all_drawn = b[b.why.ne('before')].groupby(['recorder','block']).weight.sum()
    b = b[b.why.ne('drawn again')].copy()
    w = pd.MultiIndex.from_frame(b[['recorder','block']]).map(all_drawn)
    return b.assign(weight=b.weight.where(b.why.eq('before'), w), exposure=lambda x:x.weight*x.seconds/60)


def fmt(result):
    (a,b), (lo,hi), (m,ml,mh) = result
    return f'{a:.5g}/{b:.5g} = {ratio(a,b):.5g} [{lo:.5g}, {hi:.5g}]; map {m:.5g} [{ml:.5g}, {mh:.5g}]'


def self_check():
    assert union([(1,4),(2,5),(7,8)]) == 5
    assert dist_angle(179,-179) == 2
    assert bounds(np.array([np.nan]*N)) == (0,np.inf)
    assert bounds(np.array([1.]*(N-40)+[np.inf]*40)) == (1,np.inf)
    sample = pd.DataFrame({'recorder':['x'],'recording':['a'],'from':[1.],'to':[4.],'bearing':[179.],'seconds':[240]})
    hit = pd.DataFrame([['x','a',0.,3.,-179.,3500.,True],['x','a',2.,3.5,178.,4500.,True],
                        ['x','a',1.,4.,0.,3100.,True]], columns=KEY+['from','to','bearing','distance','pulse'])
    assert mixed_matches(sample,hit).found.item() == 2.5


def main():
    parser = argparse.ArgumentParser(description='Independent calculation using only the supplied tables.')
    parser.add_argument('--readings', action='store_true', help='also print non-voting monthly/radial readings')
    args = parser.parse_args()
    self_check()
    s, h, w, pulses, m, mh, mw, mp, mapdata, again = map(load, ['sample','heard','whales','pulses','mixed','mixed-heard','mixed-whales','mixed-pulses','map','again'])
    f = dates(s.merge(h, on=KEY, how='left', validate='one_to_one'))
    assert f.seconds.notna().all() and f.place.notna().all()
    tally = w.groupby(KEY).size()
    mismatch = f.whales.ne(f.set_index(KEY).index.map(tally).fillna(0))
    bad_days = f.loc[mismatch & f.recorder.eq('AE22023-705'),'day'].unique()
    omitted = f[f.recorder.eq('AE22023-705') & f.day.isin(bad_days)]
    assert (len(bad_days),len(omitted),omitted.weight.sum(),omitted.loc[omitted.winter,'weight'].sum()) == (9,267,648,504)
    assert not (mismatch & ~f.index.isin(omitted.index)).any()
    f = f.merge(mapdata, on=['place','month'], validate='many_to_one').assign(exposure=lambda x:x.weight*x.seconds/60)
    w = w.assign(span=w['to']-w['from'], pulse=w.set_index(TRACK).index.isin(pulses.set_index(TRACK).index))
    near = w[w.distance.lt(5000)]
    vals = track_values(w) | {f'collapse{n}': collapse(near, n, True) for n in [15,45]}
    vals |= {'collapseall': collapse(near, 0, False), 'longest': near.groupby(KEY).span.max(),
             'pulse_high': w.span.where(w.pulse & w.high.lt(5000),0).groupby([w[k] for k in KEY]).sum()}
    vals['pulse_low'] = w.span.where(w.pulse & w.low.lt(5000),0).groupby([w[k] for k in KEY]).sum()
    f = f.join(pd.DataFrame(vals).fillna(0), on=KEY).fillna({k:0 for k in vals})
    f['ym'] = f.recording.str[:6]
    clean = f[~f.day.isin(bad_days)]
    mw = mw.assign(pulse=mw.set_index(TRACK).index.isin(mp.set_index(TRACK).index))
    m = dates(m.rename(columns={'host':'recording'}).merge(mh[KEY+['seconds','noise']], on=KEY, validate='one_to_one')
              .merge(s[KEY+['weight']].rename(columns={'weight':'host_weight'}), on=KEY, validate='one_to_one'))
    assert (m.winter == m.season.eq('December to May')).all()
    mt = mw[KEY+['from','to','bearing','distance','pulse']]
    mixes = {'base':mixed_matches(m,mt),'strict 2°':mixed_matches(m,mt,2), 'loose 20°':mixed_matches(m,mt,20),
             'host-capped':mixed_matches(m,mt,cap=True), 'clear pulses':mixed_matches(m,mt,pulse=True)}
    mix_clean = {k:g[~g.day.isin(bad_days)] for k,g in mixes.items()}
    donors = m.merge(s[KEY+['weight']].rename(columns={'recording':'giver'}),on=['recorder','giver'],how='left')
    hh = h.set_index(KEY)
    donor_secs = pd.MultiIndex.from_frame(m[['recorder','giver']]).map(hh.seconds)
    hosts_original = pd.MultiIndex.from_frame(m[KEY]).map(hh.whales)
    print(f'DATA: {len(s)} sample rows / {s.weight.sum():g} recordings represented; {len(h)-len(s)} extra heard rows, {len(w)-w.set_index(KEY).index.isin(s.set_index(KEY).index).sum()} extra tracks; {mismatch.sum()} sampled count mismatches; omitted dates '+', '.join(f'{d:%F}' for d in sorted(bad_days)))
    print(f'DATA: blank distance {w.distance.isna().sum()} (of which clear pulses {(w.distance.isna() & w.pulse).sum()}); estimated but blank upper {(w.distance.notna() & w.high.isna()).sum()}; orphan pulses {(~pulses.set_index(TRACK).index.isin(w.set_index(TRACK).index)).sum()}; nominal-near spans <3 min {(near.span<3).sum()}/{len(near)}; 5,000 m exactly {(w.distance==5000).sum()}')
    host_secs = pd.MultiIndex.from_frame(m[KEY]).map(hh.seconds)
    print(f'DATA: mixed nominal length differs from original host in {((m.seconds>400)!=(host_secs>400)).sum()} trials; host-giver original lengths differ in {((host_secs>400)!=(donor_secs>400)).sum()}')
    print(f'DATA: mixed hosts {len(m)}; nonempty before mixing {(hosts_original>0).sum()}; mixed/ donor durations differ in nominal-length class {((m.seconds>400)!=(donor_secs>400)).sum()}; offered ends after mixed host audio {(m["to"]*60>m.seconds).sum()}; {m.day.isin(bad_days).sum()} excluded; donors outside sample {donors.weight.isna().sum()}')
    mixes['host empty'] = mixes['base'][hosts_original == 0]
    mix_clean['host empty'] = mixes['host empty'][~mixes['host empty'].day.isin(bad_days)]
    print('AGAIN (not a correction):', '; '.join(f'{lag:g} min {g.heard.sum()}/{len(g)}' for lag,g in again.groupby(again.lag.abs())))
    for i, pair in enumerate(PAIRS,1):
        print(f'COMPARISON {i}: {pair[0]} / {pair[1]}'+ (' (Dec–May / Jun–Nov)' if pair[0]==pair[1] else ''))
        z = paired(f if i==1 else clean,pair)
        zkeep = paired(f,pair)
        nominal = estimate(z)
        d = 1 if ratio(*nominal[0]) > nominal[2][0] else -1
        wk = strongest(z, int(d<0))
        nw = estimate(z[z.week.ne(wk)])
        alt = loo(z,'week',d)[0][0]
        strongest_alt = estimate(z[z.week.ne(alt)])
        pulse = estimate(z, ('pulse','pulse'))
        worst = ('high','low') if d>0 else ('low','high')
        dist = estimate(z, worst)
        mixed_est = {k:estimate(z,mixed=g[g.place.isin(pair)]) for k,g in (mixes if i==1 else mix_clean).items()}
        condition = [('BASE',nominal), (f'WITHOUT {wk:%F}',nw), (f'WORST OMIT {alt:%F}',strongest_alt),('PULSES',pulse),('DISTANCE',dist)]
        condition += [(f'CORRECT {k}',x) for k,x in mixed_est.items()]
        condition += [('RETAIN NOISY DAYS',estimate(zkeep)), ('PAIRED WEEKS',estimate(z,together=True)),
                      ('GAMMA POOLED',estimate(z,gamma='pooled')),('GAMMA SEPARATE',estimate(z,gamma='separate')),
                      ('NO GAMMA',estimate(z,gamma='none')),('DAY-WEIGHT MAP',estimate(z,map_mode='day')),
                      ('EQUAL MONTHS MAP',estimate(z,map_mode='month')),
                      ('NOMINAL 5/9 MIN',estimate(z.assign(exposure=z.weight*np.where(z.seconds>400,9,5)))),
                      ('SPAN ≥3',estimate(z,('min3','min3'))),('MINUTES FIELD ≥3',estimate(z,('win3','win3')))]
        for name,result in condition:
            print(f'  {name}: {fmt(result)}; {"outside" if check(result,d) else "overlaps"}')
        subunit = 'recorder' if pair[0]==pair[1] else 'year'
        subgroup_ok = subgroup_raw = subgroup_each = subgroup_span = True
        for key,g in z.groupby(subunit):
            n = near_minutes(g)
            raw = near_minutes(g.assign(weight=1))
            if g.side.nunique()<2:
                print(f'  {key}: not comparable, only one side'); continue
            x = estimate(g)
            rr = ratio(*x[0]); center, low, high = x[2]
            eligible = n.sum()>=60
            ok = rr>center if d>0 else rr<center
            subgroup_ok &= ok or not eligible
            subgroup_raw &= ok or raw.sum()<60
            subgroup_each &= ok or n.min()<60
            subgroup_span &= (rr>high if d>0 else rr<low) or not eligible
            print(f'  {key}: {fmt(x)}; {n[0]:g}/{n[1]:g} weighted min ({raw[0]:g}/{raw[1]:g} raw), '+
                  (f'{"pass" if ok else "fail"} vs center; point outside span {rr>high if d>0 else rr<low}' if eligible else 'no vote'))
        required = [nominal,nw,pulse,mixed_est['base']] + ([dist] if pair[0]!=pair[1] else [])
        missing = any(np.isnan(ratio(*x[0])) or np.isnan(x[2]).any() for x in required)
        passed = subgroup_ok and all(check(x,d) for x in required)
        verdict = 'not judged' if missing else 'map does not fit' if passed else 'no contradiction shown'
        print('  VERDICT:', verdict, '; tests limits/subgroups/week/pulses/distance/correction:',
              [check(nominal,d),bool(subgroup_ok),check(nw,d),check(pulse,d),check(dist,d),check(mixed_est['base'],d)])
        point_gate = lambda x: ratio(*x[0]) > x[2][2] if d>0 else ratio(*x[0]) < x[2][1]
        point_dist = pair[0]==pair[1] or point_gate(dist)
        print('  ALTERNATE VERDICT (distance point only; then both distance and pulses point-only):',
              bool(subgroup_ok and check(nominal,d) and check(nw,d) and check(mixed_est['base'],d) and point_dist and check(pulse,d)),
              bool(subgroup_ok and check(nominal,d) and check(nw,d) and check(mixed_est['base'],d) and point_dist and point_gate(pulse)),
              '; alternate subgroup votes (raw minutes, 60 in each side, point outside whole span):',
              [bool(subgroup_raw),bool(subgroup_each),bool(subgroup_span)])
        if i==3:
            attacks(z,clean,w,mix_clean,nominal,mixed_est)
    if args.readings:
        q = f[~(f.recorder.eq('AE22023-705') & f.day.isin(bad_days))].copy()
        radii = [3,4,5,6,8]
        for radius in radii:
            selected = w.span.where(w.distance.lt(1000*radius),0).groupby([w[k] for k in KEY]).sum()
            q[radius] = q.weight*pd.MultiIndex.from_frame(q[KEY]).map(selected).fillna(0)
        idx = ['place','month']
        grouped = q.groupby(idx)[radii+['exposure']].sum()
        print('READINGS: columns are cumulative 3/4/5/6/8 km; then rings 0–3/3–4/4–5/5–6/6–8 km (monthly numbers use all days).')
        for name,g in [('POOLED', grouped.groupby('place').sum()), ('MONTHLY', grouped)]:
            area = np.pi/100 * np.square(radii)
            cumulative = g[radii].div(g.exposure,axis=0).div(area,axis=1)
            rings = np.diff(np.column_stack([np.zeros(len(g)),g[radii].to_numpy()]),axis=1) / g.exposure.to_numpy()[:,None] / np.diff(np.r_[0,area])
            for k, c, r in zip(g.index,cumulative.to_numpy(),rings):
                print(name,k,','.join(f'{x:.5g}' for x in c),','.join(f'{x:.5g}' for x in r))


if __name__ == '__main__':
    main()
