#!/usr/bin/env python3
"""Do two committed rules of this project see that harbour porpoises react to ships, and when are the porpoises back? Needs numpy.

  python3 -I porpoises.py DATA RULES YEARS count             coverage, ships and piling. Nothing about porpoises near a ship
  python3 -I porpoises.py DATA RULES YEARS trials N SEED [rules|curve]     made-up arrivals at times without ships, with and without a planted loss
  python3 -I porpoises.py DATA RULES YEARS score             the planned score
  python3 -I porpoises.py DATA RULES YEARS thin N SEED       after the score: real arrivals mixed with arrivals of nobody, and fewer arrivals

DATA is a folder with the files of Zenodo 5107505 named in inputs.sha256. RULES holds ships.py and boats.py, fetched as plan.md says.
YEARS is 2017 or 2018,2019. The two rules run as committed, apart from the replacements in PATCH.
"""
import csv, datetime as dt, hashlib, os, sys, types, warnings
import numpy as np

warnings.simplefilter('ignore', RuntimeWarning)
PRE = 'Benhemma-Le_Gall_2021_MMMP_'
PILING = {'2017': 'Piling_summary_by_piling_bout_2017.txt', '2018': None, '2019': 'Piling_summary_by_piling_bout_2019-20.txt'}
LAT, LONG, COAST = 58.25, -2.86, 57.9    # cut the recorders at sea into four areas; those south of 57.9 N stand along the coast
AREAS = 'SW SE NW NE coast'.split()
HOLE = 24                                # hours without a ship at any recorder: the ship reports are missing, not the ships
PAD = 24 * 42                            # empty hours between two recorders in one long row: no comparison and no move reaches the next recorder
W, AFTER, LONGEST = 4, 12, 12            # own curve: hours without a ship before a visit, hours followed after it, longest visit
BLOCKS = [('+1', 1, 1), ('+2', 2, 2), ('+3', 3, 3), ('+4 to +6', 4, 6), ('+7 to +12', 7, 12)]
SMALL = .08                              # smallest loss that counts, from T-2706
RULE_SHA = {'ships.py': '4032ed682c85cbb82f364897f339c4dd00f287aa6313d21c7e86af49226e9e59', 'boats.py': '4a3d0d3854022fcf240ff9e0c726a95e833aec617c24757674c7c7a2e0268160'}
# T-2706 works in pieces of 5 minutes. Here a piece is an hour: every time constant is divided by 12 and rounded to a whole hour, at least 1. T-2757 works in hours: nothing changes
PATCH = {'ships.py': [('ALONE = 24 ', 'ALONE = 2 ', 1), ('A, B, C = 9, 21, 33', 'A, B, C = 1, 2, 3', 1), ('DAYS, SHIFT, STEP, MINC = 30, 12, 2, 5', 'DAYS, SHIFT, STEP, MINC = 30, 1, 1, 5', 1),
                      ('j * 288 + ', 'j * 24 + ', 1), ('(j - r + 144) // 288', '(j - r + 12) // 24', 1), ('r + 288 * int(', 'r + 24 * int(', 1), ('(K0 + r) // 2016', '(K0 + r) // 168', 1)],
         'boats.py': [('\n\nmain()\n', '\n', 1)]}


def rules(folder):
    out = []
    for f, pp in PATCH.items():
        t = open(os.path.join(folder, f), encoding='utf-8').read(); assert hashlib.sha256(t.encode()).hexdigest() == RULE_SHA[f], f
        for a, b, n in pp: assert t.count(a) == n, (f, a, t.count(a)); t = t.replace(a, b)
        m = types.ModuleType('rule_' + f[:-3]); sys.modules[m.__name__] = m; exec(compile(t, f, 'exec'), m.__dict__); out.append(m)
    return out


def rows(folder, name): return csv.DictReader(open(os.path.join(folder, PRE + name), encoding='latin-1'), delimiter='\t')


def load(folder, years):
    """per recorder with a ship table: porpoise minutes, number of ships within 5 km and nearest distance for every hour of the years, and the piling hours"""
    y0 = dt.datetime(int(years[0]), 1, 1); n = int((dt.datetime(int(years[-1]) + 1, 1, 1) - y0).total_seconds()) // 3600; hour = lambda s: int((dt.datetime.strptime(s, '%d/%m/%Y %H:%M') - y0).total_seconds() // 3600)
    ships, km, por, dep, info = {}, {}, {}, {}, dict(no_stamp=0, short=0, doubled=0, no_table=[], holes=[]); pile = np.zeros(n, bool)
    for y in years:
        o = int((dt.datetime(int(y), 1, 1) - y0).total_seconds()) // 3600
        seen = set()
        for r in rows(folder, f'Hourly_summary_Buffer_5km_POD_location_{y}.txt'):
            if r['n_boat'] in ('0', 'NA'): continue
            h = o + (int(r['julday']) - 1) * 24 + int(r['hour']) - 1; s = r['Location.ID']; seen.add(s); info['no_stamp'] += r['Posix'] == 'NA'      # rows without a time stamp still carry day and hour
            if not 0 <= h < n: continue
            ships.setdefault(s, np.zeros(n, int))[h] = max(ships[s][h] if s in ships else 0, int(r['n_boat'])); d = km.setdefault(s, np.full(n, np.inf)); d[h] = min(d[h], float(r['min_dist']))
        for r in rows(folder, f'DPM_per_hour_{y}.txt'):
            if not r['Date']: continue
            h = hour(r['Date'])
            if r['tot_min'] != '60': info['short'] += 1; continue
            if not 0 <= h < n or r['Location.ID'] not in seen: continue
            s, d = r['Location.ID'], int(r['Deployment.no']); p = por.setdefault(s, np.full(n, np.nan)); g = dep.setdefault(s, np.zeros(n, int)); info['doubled'] += g[h] > 0
            if g[h] == 0 or d < g[h]: p[h] = float(r['porposmin']); g[h] = d                        # two recorders at one place: the lower deployment number
        if PILING[y]:
            for r in rows(folder, PILING[y]):
                a, b = (r.get(k) or r.get(j) for k, j in (('start_time', 'sttime'), ('end_time', 'endtime')))
                if a and b and a != 'NA' and b != 'NA': pile[max(hour(a), 0):max(hour(b) + 1, 0)] = True
    for s, g in dep.items():
        for d in np.unique(g[g > 0]):
            if not ships[s][g == d].any(): por[s][g == d] = np.nan; info['no_table'].append((s, int(d), int((g == d).sum())))      # a deployment without a single ship has no ship table
    any_ship = np.any(list(ships.values()), 0); first = {}; k = np.flatnonzero(any_ship)
    for a, b in zip(k, k[1:]):
        if b - a > HOLE:
            info['holes'].append((str(y0 + dt.timedelta(hours=int(a) + 1)), int(b - a - 1)))
            for p in por.values(): p[a + 1:b] = np.nan
    for y in years:                                                                       # ship tables begin in the middle of February 2017: earlier hours are not "without ships"
        o = int((dt.datetime(int(y), 1, 1) - y0).total_seconds()) // 3600; k = np.flatnonzero(any_ship[o:o + 8760]); first[y] = o + int(k[0]); info['ships ' + y] = [str(y0 + dt.timedelta(hours=o + int(k[i]))) for i in (0, -1)]
        for p in por.values(): p[o:o + int(k[0])] = np.nan; p[o + int(k[-1]) + 1:o + 8760] = np.nan
    where = {r['Location.ID']: (float(r['Latitude']), float(r['Longitude'])) for r in rows(folder, 'POD_Deployments_PAM_Database_20200218.txt') if r['Latitude'] != 'NA'}; where.update({r['Location.ID']: (float(r['Lat']), float(r['Long'])) for r in rows(folder, 'POD_Locations.txt') if r['Lat'] != 'NA'}); S = {}
    for s in sorted(ships, key=int):
        if s not in por or np.isnan(por[s]).all(): continue
        S[s] = dict(p=por[s], ships=ships[s], km=km[s], area='coast' if where[s][0] < COAST else ('N' if where[s][0] >= LAT else 'S') + ('E' if where[s][1] >= LONG else 'W'))
    return dict(S=S, pile=pile, n=n, y0=y0, hours0=int((y0 - dt.datetime(1970, 1, 1)).total_seconds()) // 3600, info=info)


# ---------- T-2706: one ship that passes ----------
def passing(D, m):
    """a passage: the only ship hour within 2 h either way, with one ship. Piling counts like another ship"""
    m.K0 = D['hours0']; m.REC = {s: None for s in D['S']}; out = {}
    for s, q in D['S'].items():
        c = np.minimum(q['p'], np.nanpercentile(q['p'][q['p'] > 0], 95)) if np.nansum(q['p']) > 0 else q['p'].copy()
        k = np.flatnonzero((q['ships'] > 0) | D['pile']); one = (m.near(k, len(c), m.ALONE)[k] == 1) & (q['ships'][k] == 1) & ~D['pile'][k]; out[s] = dict(c=c, all=k, mids=k[one])
    return out


def ship_line(m, T, rng, n=4000): v = m.verdict(T, rng, n); return dict(answer=v[0], n=int((T[:, 2] == 1).sum()), weeks=len(np.unique(T[T[:, 2] == 1, 1])), loss=v[1], lo=v[2], hi=v[3], mirror=v[4], over=v[5], less=v[6])


# ---------- T-2757: a ship that arrives, however long it stays ----------
class Row:
    """all recorders in one long row, with empty stretches between them"""
    def __init__(self, D, m):
        S = list(D['S'].values()); n = D['n']; gap = np.full(PAD, np.nan); long = lambda f, pad: np.concatenate([np.r_[f(q), pad] for q in S]); no = gap > 0
        self.m = m; self.g = [long(lambda q: q['p'], gap)]; self.boat = long(lambda q: q['ships'] > 0, no); self.pile = long(lambda q: D['pile'], no); self.km = long(lambda q: q['km'], gap); self.count = long(lambda q: q['ships'], np.zeros(PAD, int))
        t = np.arange(n) + D['hours0']; date = np.datetime64(D['y0'], 'h') + np.arange(n); z = np.zeros(PAD, int); self.week = np.concatenate([np.r_[t // 168, z]] * len(S)); self.month = np.concatenate([np.r_[date.astype('datetime64[M]').astype(int), z]] * len(S))
        self.area = np.concatenate([np.full(n + PAD, AREAS.index(q['area'])) for q in S]); self.rec = np.repeat(np.arange(len(S)), n + PAD); self.hour = np.concatenate([np.r_[np.arange(n), z]] * len(S))
        self.echo = np.zeros(len(self.boat), bool); self.H = self.dress(m.Hours(self.g[0], self.boat, self.echo, self.pile, 0)); self.ev = m.events(self.H)

    def dress(self, H): H.week, H.month = self.week, self.month; return H

    def fake(self, ev, rng, plant='', size=0., mode=''): F, at = self.m.fake(self.g, 0, self.H, ev, rng, plant, size, mode); return self.dress(F), at


# ---------- own curve: visits that end ----------
def visits(boat, m, bad):
    """first and last ship hour of every visit of at most 12 h with 4 h without a ship before it, and the number of hours after it without a ship, piling or a gap (at most 12)"""
    k = np.flatnonzero(boat); cut = np.flatnonzero(np.diff(k) > W); a = k[np.r_[0, cut + 1]]; b = k[np.r_[cut, len(k) - 1]]; ok = (b - a < LONGEST) & (a >= W) & (b + AFTER + 1 < len(boat)); a, b = a[ok], b[ok]; c = np.r_[0, np.cumsum(bad)]; ok = c[b + 1] - c[a - W] == 0; a, b = a[ok], b[ok]
    x = np.r_[np.flatnonzero(boat | bad), 10 ** 9]; free = np.minimum(x[np.searchsorted(x, b, 'right')] - b - 1, AFTER); return a, b, free


def curve(R, H, A, B, free):
    """for each visit: observed and expected porpoise minutes in the ship hours and in each block after the last one, nan if a ship or piling comes back before the end of the block. Comparison as in T-2757,
    with no ship and no piling from 4 h before to the end of the same block"""
    bad = H.boat | H.ua | np.isnan(H.b); c = np.r_[0, np.cumsum(bad)]; y = np.nan_to_num(H.b); s = np.r_[0, np.cumsum(y)]; st = H.st[1]; m = R.m; off = np.concatenate([24 * k + np.arange(-1, 2) for k in range(-m.DAYS, m.DAYS + 1) if abs(k) >= 2]); out = []; why = dict(no_porpoises=0, few_days=0)
    for a, b, e in zip(A, B, free):
        if st[a] <= 0: why['no_porpoises'] += 1; continue
        L = b - a; i0 = a + off; i0 = i0[(i0 >= W) & (i0 + L + AFTER + 1 < H.n)]; v = []
        for x, z in [(0, L)] + [(L + x, L + z) for _, x, z in BLOCKS]:
            o = q = np.nan
            if z - L <= e:
                i = i0[c[i0 + z + 1] - c[i0 - W] == 0]
                for f in (lambda u: u, lambda u: u // 3):
                    j = i[f(st[i]) == f(st[a])]
                    if len(np.unique((j - a + 12) // 24)) >= m.MINC: o, q = s[a + z + 1] - s[a + x], (s[j + z + 1] - s[j + x]).mean(); break
            v += [o, q]
        if np.isnan(v).all(): why['few_days'] += 1
        else: out.append([R.week[a], R.area[a], a, b] + v)
    return np.array(out, float).reshape(-1, 4 + 2 * (len(BLOCKS) + 1)), why


def curve_ranges(T, rng, n=4000):
    key = np.unique(T[:, 0], return_inverse=True)[1]; g = np.zeros((key.max() + 1, T.shape[1] - 4)); np.add.at(g, key, np.nan_to_num(T[:, 4:])); w = rng.multinomial(len(g), np.full(len(g), 1 / len(g)), n) @ g; x = 1 - w[:, ::2] / w[:, 1::2]; t = np.nansum(T[:, 4:], 0); return 1 - t[::2] / t[1::2], np.nanpercentile(x, [2.5, 97.5], 0), x


def back(rg, x):
    """two answers. Half back: from the first block on where the loss is below half of the loss beside the ship, in this and every later block, in 97.5% of the draws.
    Back: from the first block on whose range, and that of every later block, stays below the smallest loss that counts. 'not shown' if there is no such block"""
    names = [b[0] for b in BLOCKS]; out = []
    for ok in (np.nanpercentile(x[:, 1:] - x[:, :1] / 2, 97.5, 0) < 0, rg[1][1:] < SMALL): out.append(next((n for i, n in enumerate(names) if ok[i:].all()), 'not shown'))
    return out


def fake_visits(R, A, B, free, rng, size=0., gone=0):
    """each visit moves by whole days to a time without ships, piling or gaps for its own window. Planted: porpoise minutes lost by the share size while the ship is there and for gone hours after"""
    H = R.H; bad = H.boat | H.ua | np.isnan(H.b); c = np.r_[0, np.cumsum(bad)]; w = R.g[0].copy(); new = np.zeros(H.n, bool); taken = np.zeros(H.n, bool); P, Q, G = [], [], []
    for a, b, f in zip(A, B, free):
        for _ in range(200):
            k = a + 24 * int(rng.integers(1, 41)) * (1 if rng.random() < .5 else -1); e = k + b - a
            if k < W or e + AFTER + 1 >= H.n or c[e + f + 1] - c[k - W] or taken[k - W:e + f + 1].any(): continue
            taken[k - W:e + f + 1] = True; new[k:e + 1] = R.boat[a:b + 1]; P.append(k); Q.append(e); G.append(f); w[k:e + 1 + min(gone, f)] *= 1 - size; break
    F = R.m.Hours(w, H.boat | new, H.echo, H.ua, 0); F.cut = H.cut; F.st = {d: F.state(d) for d in (1, -1)}; return R.dress(F), np.array(P, int), np.array(Q, int), np.array(G, int)


# ---------- output ----------
def say(name, v): return f'{name}: {v["answer"]}. scored {v["n"]}, weeks {v["weeks"]}. missing {v["loss"]:+.3f} ({v["lo"]:+.3f} to {v["hi"]:+.3f}); ' + (f'quiet hours {v["quiet"]:+.3f} ({v["qlo"]:+.3f} to {v["qhi"]:+.3f}), {v["nq"]} starts; ' if 'quiet' in v else '') + f'mirror {v["mirror"]:+.3f}; difference, 5% point {v["over"]:+.3f}; smallest without one {"month" if "quiet" in v else "recorder"} {v["less"]:+.3f}'


def count(D, ships, boats):
    S = D['S']; print('holes in the ship reports (start, hours)', D['info']['holes'], '| deployments without a ship table (recorder, deployment, hours)', D['info']['no_table'], '| hours with two recorders at one place', int(D['info']['doubled'])); print('ship rows without a time stamp', D['info']['no_stamp'], '| hours with fewer than 60 minutes', D['info']['short'], '| ship tables', {k: v for k, v in D['info'].items() if k.startswith('ships')}, '| piling hours', int(D['pile'].sum()))
    P = np.concatenate([q['p'] for q in S.values()]); B = np.concatenate([q['ships'] for q in S.values()]) > 0; rec = ~np.isnan(P); print(f'recorders {len(S)}, areas', {a: sum(q['area'] == a for q in S.values()) for a in AREAS}, f'| recorded hours {rec.sum()}, with a ship within 5 km {np.mean(B[rec]):.2f}')
    gone = {k: [0, 0] for k in ('no ship', 'under 1 km', '1 to 3 km', '3 to 5 km')}
    for q in S.values():                                                                  # is the recorder full or deaf beside ships? hours missing inside a stretch with records at most 6 h before and after
        r = ~np.isnan(q['p']); i = np.flatnonzero(r); inside = np.zeros(len(r), bool)
        for a, b in zip(i, i[1:]):
            if b - a <= 7: inside[a:b + 1] = True
        for k, x in (('no ship', np.isinf(q['km'])), ('under 1 km', q['km'] < 1), ('1 to 3 km', (q['km'] >= 1) & (q['km'] < 3)), ('3 to 5 km', (q['km'] >= 3) & (q['km'] <= 5))): z = x & inside; gone[k][0] += int((z & ~r).sum()); gone[k][1] += int(z.sum())
    print('hours missing in short holes of the record', gone)
    d = passing(D, ships); print(f'T-2706: lone ship hours {sum(len(q["mids"]) for q in d.values())}', end='; '); n = [0, 0, 0]
    for q in d.values(): st = ships.View(q['c']).state(q['mids'], 1) if len(q['mids']) else np.zeros(0); n = [n[0] + int((st < 0).sum()), n[1] + int((st == 0).sum()), n[2] + int((st > 0).sum())]
    print('not recorded before %d, no porpoises in the hour before %d, porpoises %d' % tuple(n))
    R = Row(D, boats); H = R.H; b0 = R.boat & ~np.r_[False, R.boat[:-1]]; allst = np.flatnonzero(H.start); k = H.st[1][R.ev] > 0; e = R.ev[k]; print(f'T-2757: a ship comes {b0.sum()} times; after 4 h without, all recorded {len(allst)}; piling within 4 h {len(allst) - len(R.ev)}; left {len(R.ev)}; porpoises in the hour before {k.sum()}, '
          f'recorders {len(np.unique(R.rec[e]))}, dates {len(np.unique(R.hour[e] // 24))}, weeks {len(np.unique(R.week[e]))}, different hours {len(np.unique(R.hour[e]))}; comparison hours {H.free.sum()}, porpoises in {np.mean(H.b[H.free] > 0):.2f} of them, {np.mean(H.b[H.free]):.2f} minutes an hour')
    print('  nearest in the first hour: under 1 km %d, 1 to 3 km %d, 3 to 5 km %d' % tuple(((R.km[e] >= a) & (R.km[e] < b)).sum() for a, b in ((0, 1), (1, 3), (3, 5.01))), '| areas', {a: int((R.area[e] == i).sum()) for i, a in enumerate(AREAS)}, '| ship still there at +1, +2, +3, +4:', [round(float(R.boat[e + j].mean()), 2) for j in range(1, 5)])
    for nme, kw in (('planned', {}), ('quiet hours', dict(quiet=True))): x, y = H.rows(R.ev, **kw); print(f'  {nme}: scored {len(x)}, left out {y}')
    V0 = visits(R.boat, boats, H.ua | np.isnan(H.b)); T, why = curve(R, H, *V0); print(f'own curve: visits {len(V0[0])}, scored {len(T)}, left out {why}, with the ship and in each block {(~np.isnan(T[:, 4::2])).sum(0).tolist()}, weeks {len(np.unique(T[:, 0]))}, hours the ship stays', {f'{a} to {b}': int(((T[:, 3] - T[:, 2] + 1 >= a) & (T[:, 3] - T[:, 2] + 1 <= b)).sum()) for a, b in ((1, 1), (2, 3), (4, 6), (7, 12))})


def trials(D, ships, boats, N, seed, part=''):
    d = passing(D, ships); R = Row(D, boats); V0 = visits(R.boat, boats, R.H.ua | np.isnan(R.H.b)); print(f'{N} made-up sets a row, seed {seed}. Share of sets: yes / no / undecided (T-2757: yes / perhaps hidden / no / undecided)')
    for i, (name, p, s, mode) in enumerate(() if part == 'curve' else (('nothing', '', 0, ''), ('ships come where porpoises are few', '', 0, 'few'), ('half of the minutes hidden while the ship is there', 'hide', .5, ''), ('8% gone', 'thin', .08, ''), ('12% gone', 'thin', .12, ''), ('23% gone', 'thin', .23, ''), ('35% gone', 'thin', .35, ''))):
        rng = np.random.default_rng([seed, i]); V, U = [], []
        for _ in range(N): V.append(ship_line(ships, ships.table(ships.fake(d, rng, p, s, mode))[0], rng, 400)); F, at = R.fake(R.ev, rng, p, s, mode); U.append(boats.verdict(F, at, rng, 400))
        f = lambda Z, a: np.mean([v['answer'] == a for v in Z]); g = lambda Z, k: np.mean([v[k] for v in Z])
        print(f'{name}: T-2706 {f(V, "yes"):.2f} / {f(V, "no"):.2f} / {f(V, "undecided"):.2f}, scored {g(V, "n"):.0f}, missing {g(V, "loss"):+.3f} sd {np.std([v["loss"] for v in V]):.3f}, range above 0 {np.mean([v["lo"] > 0 for v in V]):.2f}, mirror {g(V, "mirror"):+.3f} | '
              f'T-2757 {f(U, "yes"):.2f} / {f(U, "fewer, perhaps hidden"):.2f} / {f(U, "no"):.2f} / {f(U, "undecided"):.2f}, scored {g(U, "n"):.0f}, missing {g(U, "loss"):+.3f} sd {np.std([v["loss"] for v in U]):.3f}, range above 0 {np.mean([v["lo"] > 0 for v in U]):.2f}, quiet hours {g(U, "quiet"):+.3f}, mirror {g(U, "mirror"):+.3f}', flush=True)
    for i, (name, s, h) in enumerate(() if part == 'rules' else (('nothing', 0, 0), ('30% gone while the ship is there', .3, 0), ('30% gone, and for 2 h after', .3, 2), ('30% gone, and for 6 h after', .3, 6), ('30% gone, and for 12 h after', .3, 12))):
        rng = np.random.default_rng([seed, 100 + i]); X, Y = [], []
        for _ in range(N): T, _w = curve(R, *fake_visits(R, *V0, rng, s, h)); p, r, x = curve_ranges(T, rng, 400); X.append(p); Y.append(back(r, x))
        print(f'own curve, {name}: scored {len(T)}, missing with the ship and in the blocks after', np.round(np.mean(X, 0), 3).tolist(), 'sd', np.round(np.std(X, 0), 3).tolist(), *(f'| {w} from ' + ', '.join(f'{k} {[y[q] for y in Y].count(k) / N:.2f}' for k in [b[0] for b in BLOCKS] + ['not shown']) for q, w in enumerate(('half back', 'back'))), flush=True)


def by(R, X): return R.area[X[:, 4].astype(int)], R.km[X[:, 4].astype(int)]


def score(D, ships, boats):
    rng = np.random.default_rng(1); d = passing(D, ships); T, _ = ships.table(d); v = ship_line(ships, T, rng); print(say('PLANNED T-2706, one passing ship, the hour after', v)); names = list(D['S']); ar = np.array([D['S'][names[int(i)]]['area'] for i in T[:, 0]]); print('  without one area', {str(a): round(float(ships.loss(T[ar != a], 1)), 3) for a in np.unique(ar)})
    R = Row(D, boats); H = R.H; print(say('PLANNED T-2757, a ship comes, hours +1 to +4', boats.verdict(H, R.ev, rng))); X = H.rows(R.ev)[0]; a, km = by(R, X); L = boats.loss; print('  without one area', {n: round(float(L(X[a != i])), 3) for i, n in enumerate(AREAS)})
    C, why = curve(R, H, *visits(R.boat, boats, H.ua | np.isnan(H.b))); p, r, x = curve_ranges(C, rng); print('PLANNED curve: visits %d, weeks %d, half back from: %s, back from: %s' % (len(C), len(np.unique(C[:, 0])), *back(r, x)), '| visits in each block', (~np.isnan(C[:, 4::2])).sum(0).tolist())
    for n, x, lo, hi in zip(['ship there'] + [b[0] for b in BLOCKS], p, *r): print(f'  {n}: missing {x:+.3f} ({lo:+.3f} to {hi:+.3f})')
    print('  without one area, ship there and each block', {n: np.round(1 - np.nansum(C[C[:, 1] != i, 4::2], 0) / np.nansum(C[C[:, 1] != i, 5::2], 0), 3).tolist() for i, n in enumerate(AREAS)})
    print('Reported only')
    for j in range(5): boats.show(f'  T-2757 hour +{j}', H.rows(R.ev, lags=[j])[0], rng)
    for j in range(1, 5): boats.show(f'  T-2757 mirror, hour -{j}', H.rows(R.ev, d=-1, lags=[j])[0], rng)
    Q = H.rows(R.ev, quiet=True)[0]; q = {int(x[4]): x for x in Q}; Z = X.copy()                                                          # hours in which a ship is still there: all four hours less the quiet ones
    for z in Z: z[2:4] -= q[int(z[4])][2:4] if int(z[4]) in q else 0
    boats.show('  hours +1 to +4 with a ship there', Z[Z[:, 3] > 1e-9], rng); boats.show('  hours +1 to +4 without one', Q, rng)
    for lo, hi in ((0, 1), (1, 3), (3, 5.01)): boats.show(f'  ship at {lo} to {min(hi, 5)} km in the first hour', X[(km >= lo) & (km < hi)], rng)
    e = X[:, 4].astype(int); near = np.min([R.km[e + j] for j in range(5)], 0); boats.show('  never nearer than 3 km in hours 0 to +4', X[near >= 3], rng)
    boats.show('  share of hours with any porpoise', H.rows(R.ev, any_=True)[0], rng); boats.show('  no porpoises in the hour before', H.rows(R.ev, begin=True)[0], rng)
    long = np.array([not R.boat[max(0, x - 12):x].any() for x in e]); boats.show('  12 h without a ship before', X[long], rng)
    u, n = np.unique(R.hour[e], return_counts=True); one = np.zeros(len(e), bool); one[np.unique(R.hour[e], return_index=True)[1]] = True; print(f'  arrivals in the same hour at several recorders: {len(e)} arrivals, {len(u)} different hours'); boats.show('  one recorder an hour', X[one], rng)


def thin(D, ships, boats, N, seed):
    d = passing(D, ships); R = Row(D, boats); f = lambda Z, a: np.mean([v['answer'] == a for v in Z]); g = lambda Z, k: np.mean([v[k] for v in Z]); rng = np.random.default_rng(seed); print(f'{N} draws a row, seed {seed}. T-2706 yes / no / undecided; T-2757 yes / perhaps hidden / no / undecided')
    n6 = np.concatenate([[(s, k) for k in q['mids']] for s, q in d.items() if len(q['mids'])]); S6 = int((ships.table(d)[0][:, 2] == 1).sum()); S7 = len(R.H.rows(R.ev)[0]); print(f'scored with all arrivals: {S6} and {S7}')
    for keep in (1, .5, .25, 0):
        for size6, size7 in ((None, None), (757, 106)):
            V, U = [], []
            for _ in range(N if keep < 1 or size6 else 1):
                real = rng.random(len(n6)) < keep; use = np.ones(len(n6), bool) if size6 is None else rng.random(len(n6)) < size6 / S6; E = {}
                for s, q in d.items():
                    z = n6[:, 0] == s; E[s] = dict(q, mids=n6[z & ~real & use, 1].astype(int))
                E = ships.fake(E, rng)
                for s in E: E[s]['mids'] = np.sort(np.r_[E[s]['mids'], n6[(n6[:, 0] == s) & real & use, 1].astype(int)])
                V.append(ship_line(ships, ships.table(E)[0], rng, 1000))
                real = rng.random(len(R.ev)) < keep; use = np.ones(len(R.ev), bool) if size7 is None else rng.random(len(R.ev)) < size7 / S7; F, at = R.fake(R.ev[~real & use], rng); U.append(boats.verdict(F, np.sort(np.r_[at, R.ev[real & use]]).astype(int), rng, 1000))
            print(f'{keep:.2f} of the arrivals real, {"all arrivals" if size6 is None else "about 757 and 106 scored, as in T-2706 and T-2757"}: T-2706 {f(V, "yes"):.2f} / {f(V, "no"):.2f} / {f(V, "undecided"):.2f}, scored {g(V, "n"):.0f}, missing {g(V, "loss"):+.3f} | T-2757 {f(U, "yes"):.2f} / {f(U, "fewer, perhaps hidden"):.2f} / {f(U, "no"):.2f} / {f(U, "undecided"):.2f}, scored {g(U, "n"):.0f}, missing {g(U, "loss"):+.3f}, quiet {g(U, "quiet"):+.3f}', flush=True)


def main():
    D = load(sys.argv[1], sys.argv[3].split(',')); m = rules(sys.argv[2]); c = sys.argv[4]
    if c == 'count': count(D, *m)
    elif c == 'score': score(D, *m)
    else: dict(trials=trials, thin=thin)[c](D, *m, int(sys.argv[5]), int(sys.argv[6]), *sys.argv[7:])


if __name__ == '__main__': main()
