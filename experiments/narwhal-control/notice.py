#!/usr/bin/env python3
"""Do five committed rules of this project notice narwhals that are known to stop hunting near a ship? Needs numpy.

  python3 -I notice.py DATA RULES count                    approaches, ship periods, buzzing far from ships. Nothing about buzzes near a ship
  python3 -I notice.py DATA RULES trials N SEED [ROW]      made-up records: no link, or a planted loss
  python3 -I notice.py DATA RULES score                    the planned score

DATA is data_BiolLet_Tervo_etal_2021.txt. RULES is a folder with the five programs, fetched by the commands in plan.md. They run as committed,
apart from the replacements in PATCH, each of which must fit exactly once.

Corrected after the review, 25 December 2026 (this text only, no line of the program): PATCH is not the full list of changes. The functions below also leave out the control half of
T-478 and T-89 and add a lower limit on events ("nothing scored"). See the end of plan.md, and corrections.py for the rules without that limit.
"""
import hashlib, os, sys, types, warnings
import numpy as np

warnings.simplefilter('ignore', RuntimeWarning)
SHA = '1d2de3ea174d92a67ec01676f521eb52fe497444fda0b473f6b8eb6ad3580541'
WHALES = 'Asgeir Frederik Helge18 Kyrri Nemo Siggi'.split()
NEAR = 12000                             # m. A ship counts from here on: the distance at which the authors' model halves the buzzing
KM, CURVE = [7.5, 10, 12, 16, 40], [1, .75, .5, .25, 0]      # published loss by distance (table 2). The zero at 40 km is ours
TIRED = 24 * 3600                        # first day after release: not used, as in the authors' companion paper
CLEAR = 2 * 3600                         # far from ships: no line of sight within 2 h
APART = 4 * 3600                         # near times of any whale less than 4 h apart are one ship period
BASE = 2 * 3600                          # s. The common clock begins 2 h before the record of Asgeir, so that no record begins below 0
SPAN = 204 * 3600                        # s. End of the common clock
RULE_SHA = {'ships.py': '4032ed682c85cbb82f364897f339c4dd00f287aa6313d21c7e86af49226e9e59', 'arrivals.py': '39dd2b5f4c98fa52a5f4348ee7d7e811ecf3e0a7da9ef5981b644ec763f9c275', 'boats.py': '4a3d0d3854022fcf240ff9e0c726a95e833aec617c24757674c7c7a2e0268160', 'rate.py': '6d8831d2aff84b91fcb0fbfb85dd149399f93b9630e7a82f3d6107c00b7389c5', 'positive_control.py': '6fd645e383df94be0d900d2a26e0a61d51d55935084a5ad9bc7f808889c744d8'}
PATCH = {'ships.py': [('DAYS, SHIFT, STEP, MINC = 30, 12, 2, 5', 'DAYS, SHIFT, STEP, MINC = 8, 12, 2, 2'), ('if abs(j) >= 2])', 'if abs(j) >= 1])'), ('(K0 + r) // 2016', 'WEEK[s][int(r)]')],
         'arrivals.py': [('DAYS, SHIFT, STEP, MIND = 30, 12, 2, 5', 'DAYS, SHIFT, STEP, MIND = 8, 12, 2, 2'), ('if abs(j) >= 2])', 'if abs(j) >= 1])'), ('(K0 + a) // 2016', 'WEEK[site][int(a)]')],
         'boats.py': [('DAYS, MINC = 30, 5', 'DAYS, MINC = 8, 2'), ('if abs(k) >= 2])', 'if abs(k) >= 1])'), ('\n\nmain()\n', '\n')],
         'rate.py': [('FLOOR_EPISODES, FLOOR_CLUSTERS = 18, 6', 'FLOOR_EPISODES, FLOOR_CLUSTERS = None, 6'), ('for _ in range(10000)', 'for _ in range(DRAWS)'),
                     ('for signs in product((-1, 1), repeat=len(z))]\n    p = sum(t <= sum(z) + 1e-12 for t in sums) / len(sums) if z', 'for signs in FLIPS(len(z))]\n    p = sum(t <= sum(z) + 1e-12 for t in sums) / len(sums) if z')], 'positive_control.py': []}


def rules(folder):
    out = {}
    for f, pp in PATCH.items():
        t = open(os.path.join(folder, f), encoding='utf-8').read(); assert hashlib.sha256(t.encode()).hexdigest() == RULE_SHA[f], f
        for a, b in pp: assert t.count(a) == 1, (f, a); t = t.replace(a, b)
        m = types.ModuleType('rule_' + f[:-3]); sys.modules[m.__name__] = m; exec(compile(t, f, 'exec'), m.__dict__); out[f[:-3]] = m
    return out


def runs(x):
    e = np.flatnonzero(np.diff(np.r_[0, np.asarray(x).astype(int), 0])); return list(zip(e[::2].tolist(), e[1::2].tolist()))


def load(path):
    """per whale: buzz starts, airgun, distance, line of sight for every second, and where second 0 lies on the common clock. The airguns fired for all whales at once,
    so the start of the long run of 13.7 h is the same moment in all records"""
    t = open(path, 'rb').read(); assert hashlib.sha256(t).hexdigest() == SHA; W = {}
    for l in t.decode().splitlines()[1:]:
        a, b, s, d, o = l.split(); q = W.setdefault(a, ([], [], [], [])); q[0].append(b == '1'); q[1].append(s == '1'); q[2].append(float(d) if d != 'NA' else np.nan); q[3].append(o == '1')
    W = {k: dict(zip(('buzz', 'air', 'dist', 'los'), map(np.array, W[k]))) for k in WHALES}
    for k, q in W.items():
        q['mark'] = next(a for a, b in runs(q['air']) if abs((b - a) / 3600 - 13.7) < .1); i = np.flatnonzero(q['los'] & np.isnan(q['dist'])); q['holes'] = len(i)
        for j in i: q['dist'][j] = q['dist'][j - 1]
    for q in W.values():
        q['at'] = W['Asgeir']['mark'] - q['mark'] + BASE; n = len(q['los']); d = np.where(q['los'], q['dist'], np.inf); q['near'] = d <= NEAR; q['loss'] = np.interp(d / 1e3, KM, CURVE)
        c = np.r_[0, np.cumsum(q['los'])]; r = np.arange(n); q['far'] = (c[np.clip(r + CLEAR + 1, 0, n)] - c[np.clip(r - CLEAR, 0, n)] == 0) & (r >= TIRED)
        q['cpa'] = [a + int(np.argmin(d[a:b])) for a, b in runs(q['los']) if d[a:b].min() <= NEAR]
    return W


def periods(W):
    """ship periods on the common clock and, for every second of it, the nearest period"""
    x = np.zeros(SPAN, bool)
    for q in W.values(): i = np.flatnonzero(q['near']) + q['at']; x[i] = True
    r = runs(x); p = [list(r[0])]
    for a, b in r[1:]:
        if a - p[-1][1] < APART: p[-1][1] = b
        else: p.append([a, b])
    edge = [(a[1] + b[0]) // 2 for a, b in zip(p, p[1:])]; return p, np.searchsorted(edge, np.arange(SPAN), 'right')


# ---------- one record for the rules: a list of these is one data set ----------
def record(name, q, buzz, per, group, tag=0):
    """buzz: buzz starts per second (a whale, or several whales added). Cut into pieces of 1 min, 5 min and 1 h of the common clock"""
    n = len(buzz); full = np.full(SPAN, np.nan); full[q['at'] + TIRED:q['at'] + n] = buzz[TIRED:]; R = dict(name=name, whale=q, group=group, tag=tag)
    ship = np.zeros(SPAN, bool); ship[q['at']:q['at'] + n] = q['near']; los = np.zeros(SPAN, bool); los[q['at']:q['at'] + n] = q['los']
    for k, s in (('m', 60), ('b', 300)): R[k] = full.reshape(-1, s).sum(1); R[k + 'near'] = ship.reshape(-1, s).any(1); R[k + 'los'] = los.reshape(-1, s).any(1); R[k + 'per'] = per[::s] + 100 * group
    m = R['m'].reshape(-1, 60); R['h'] = np.where(np.isnan(m).any(1), np.nan, (m > 0).sum(1)); R['hnear'] = ship.reshape(-1, 3600).any(1); R['hper'] = per[::3600] + 100 * group
    R['mids'] = np.array([(c + q['at']) // 300 for c in q['cpa']]); return R


def ship_rule(M, S, rng, draws):
    m = M['ships']; m.REC = {r['name']: None for r in S}; m.K0 = 0; m.K1 = SPAN // 300; m.WEEK = {r['name']: r['bper'] for r in S}
    D = {r['name']: dict(c=np.minimum(r['b'], np.nanpercentile(r['b'][r['b'] > 0], 95)), all=r['mids'], mids=r['mids']) for r in S}; T, W = m.table(D)
    n, k = (T[:, 2] == 1).sum(), sum(len(r['mids']) for r in S)
    if n < 2 or not (T[:, 2] == -1).any(): return 'nothing scored', n, k, np.nan, np.nan, np.nan, np.nan, False
    v = m.verdict(T, rng, draws); return v[0], n, k, *v[1:5], v[2] > 0 and v[1] >= .08 and v[6] >= .04 and not v[5] > 0


def visit_rule(M, S, rng, draws):
    m = M['arrivals']; m.K0 = 0; m.N = SPAN // 300; m.SITES = {'pilot whales': [r['name'] for r in S]}; m.WEEK = {r['name']: r['bper'] for r in S}
    D = {r['name']: dict(c=r['b'], dep=(~np.isnan(r['b'])).astype(int), v={'pilot whales': r['bnear'].astype(float)}) for r in S}; T, W = m.table(D, 'pilot whales')
    n, k = (T[:, 2] == 1).sum(), sum(len(m.visits(r['bnear'].astype(float))[0]) for r in S)
    if n < 2 or not (T[:, 2] == -1).any(): return 'nothing scored', n, k, np.nan, np.nan, np.nan, np.nan, False
    v = m.verdict(T, rng, draws); return v[0], n, k, *v[1:5], v[2] > 0 and v[1] >= .10 and v[7] >= .05 and not v[5] > 0


def start_rule(M, S, rng, draws):
    m = M['boats']; pad = np.full(24 * (m.DAYS + 2), np.nan); L = len(S[0]['h']) + len(pad); g = np.concatenate([np.r_[r['h'], pad] for r in S]); boat = np.concatenate([np.r_[r['hnear'], pad > 0] for r in S]); no = np.zeros(len(g), bool)
    H = m.Hours(g, boat, no, no, 0); H.week = np.concatenate([np.r_[r['hper'], np.zeros(len(pad), int)] for r in S]); H.month = np.arange(len(g)) // L; ev = m.events(H); k = int((boat & ~np.r_[False, boat[:-1]]).sum()); A = [H.rows(ev)[0], H.rows(ev, quiet=True)[0], H.rows(ev, d=-1)[0]]
    if min(map(len, A)) < 2 or len(np.unique(A[0][:, 1])) < 2: return 'nothing scored', len(A[0]), k, np.nan, np.nan, np.nan, np.nan, False
    v = m.verdict(H, ev, rng, draws); return v['answer'], v['n'], k, v['loss'], v['lo'], v['hi'], v['mirror'], v['lo'] > 0 and v['loss'] >= .08 and v['less'] >= .04 and not v['over'] > 0


def rate_rule(M, S, rng, draws):
    m = M['rate']; m.DRAWS = draws; m.FLIPS = lambda n: m.product((-1, 1), repeat=n) if n <= 12 else rng.choice([-1, 1], (1000, n)).tolist()      # all flips for the real seven groups, drawn ones for the enlarged trials
    tags = {}; per = {}
    for r in S:
        first = int(np.argmax(r['mlos'])); ok = np.flatnonzero(~np.isnan(r['m'])); per[r['name']] = r['mper']
        tags[r['name']] = [m.Row(int(i), int(i) * 60, int(r['m'][i] > 0), '', 'SON' if r['mnear'][i] else 'Baseline' if i < first else 'Other', False, 0.) for i in ok]
    E = [e for e in m.build(tags) if e.label == 'SON']; k = sum(e.exclusion != 'unobservable_start' for e in E); m.FLOOR_EPISODES = -(-2 * k // 3); s = m.score(E, 'SON', cluster=lambda e: int(per[e.tag][e.rows[0].row]))
    if not s['periods']: return 'nothing scored', 0, k, np.nan, np.nan, np.nan, np.nan, False
    v = m.verdict(s, dict(periods=0, ratio=np.nan, p=1)); return {'PASS': 'yes', 'NOT_SENSITIVE_ENOUGH': 'not seen', 'INCONCLUSIVE_FOR_COVERAGE': 'too few'}[v], s['periods'], k, 1 - s['ratio'], 1 - s['interval'][1], 1 - s['interval'][0], np.nan, False


def stop_rule(M, S, rng, draws):
    m = M['positive_control']; tags = {}
    for r in S: tags[r['name']] = {int(i): dict(buzz=bool(r['m'][i] > 0), state='', exp='SON 05' if r['mnear'][i] else 'Other' if r['mlos'][i] else 'Baseline') for i in np.flatnonzero(~np.isnan(r['m']))}
    cues, recs, ab = m.analyse(tags, 'stop'); return 'yes' if m.passes(recs) else 'not seen' if recs else 'nothing scored', len(recs), len(cues), np.nan, np.nan, np.nan, np.nan, False


RULES = {'T-2706 ship': ship_rule, 'T-2752 visit': visit_rule, 'T-2757 start': start_rule, 'T-478 rate': rate_rule, 'T-89 stop': stop_rule}
YES = ('yes', 'fewer', 'fewer, perhaps hidden')


# ---------- buzzing without ships ----------
def quiet(q, rng):
    """the whale's buzzing with everything within 2 h of a ship in sight, and the first day, replaced by pieces of up to 3 h of its own time far from ships, then turned round by a random time"""
    b = q['buzz'].copy(); ok = [r for r in runs(q['far']) if r[1] - r[0] >= 3 * 3600]; w = np.array([y - x - 3 * 3600 + 1 for x, y in ok], float)
    for x, y in runs(~q['far']):
        while x < y: n = min(3 * 3600, y - x); s, e = ok[rng.choice(len(ok), p=w / w.sum())]; j = int(rng.integers(s, e - 3 * 3600 + 1)); b[x:x + n] = q['buzz'][j:j + n]; x += n
    b[TIRED:] = np.roll(b[TIRED:], int(rng.integers(len(b) - TIRED))); return b


def plant(q, b, rng, size=0., mode=''):
    """take buzzes away with the published chance for the distance of the ship, times size. after: only from the closest approach on. bouts: whole bouts (no gap of 5 min) go or stay, by the distance at their start"""
    p = q['loss'] * size
    if mode == 'after':
        p = p.copy()
        for x, y in runs(q['los']): p[x:x + int(np.argmin(q['dist'][x:y]))] = 0
    t = np.flatnonzero(b); u = rng.random(len(t))
    if mode == 'bouts' and len(t): k = np.r_[True, np.diff(t) > 300]; f = np.maximum.accumulate(np.where(k, np.arange(len(t)), 0)); gone = u[f] < p[t[f]]
    else: gone = u < p[t]
    b = b.copy(); b[t[gone]] = False; return b


def world(W, per, rng, size=0., mode='', copies=1, others=0):
    S = []
    for g in range(copies):
        for k, q in W.items():
            tries = [quiet(q, rng) for _ in range(5 if mode == 'few' else 1)]; b = min(tries, key=lambda z: z[q['near']].sum()) if mode == 'few' else tries[0]; b = plant(q, b, rng, size, mode).astype(int)
            S.append(record(f'{k}{g}', q, mix(W, k, b, others, rng), per, g))
    return S


def mix(W, k, b, others, rng):
    """add whales that have no ship near: other narwhals' buzzing without ships, laid over the same hours"""
    b = b.astype(int)
    for j in rng.choice([x for x in W if x != k], others, replace=False): z = quiet(W[j], rng)[TIRED:]; b = b + np.resize(z, len(b))
    return b


WORLDS = [('nothing', 0, '', 1), ('nothing, 8 times as many', 0, '', 8), ('ships come when little is hunted', 0, 'few', 1), ('published loss', 1, '', 1), ('published loss, whole bouts', 1, 'bouts', 1), ('half of it', .5, '', 1), ('a quarter of it', .25, '', 1),
          ('published loss, only from the closest point on', 1, 'after', 1), ('published loss, 8 times as many', 1, '', 8), ('published loss, 2 times as many', 1, '', 2), ('published loss, 4 times as many', 1, '', 4), ('half of it, 8 times as many', .5, '', 8), ('a quarter of it, 8 times as many', .25, '', 8), ('only from the closest point on, 8 times as many', 1, 'after', 8)]


# ---------- is the loss there? ----------
def plain(W, B, whales=None, per=None, only=None):
    """buzzes with a ship within 12 km against the whale's own rate far from ships"""
    o = e = 0.
    for k in whales or W:
        q = W[k]; use = q['near'] & (np.arange(len(q['near'])) >= TIRED)
        if only is not None: use = use & (per[q['at']:q['at'] + len(use)] == only)
        o += B[k][use].sum(); e += use.sum() * B[k][q['far']].mean()
    return float(1 - o / e) if e else np.nan


def fair(W, how):
    """the same in 5-minute pieces against like times far from ships. clock: the whale's own, within 1 h of the time of day. age: its own usual rate times how the other
    whales' rate at the same time since release (3 h either way) compares with their own usual rate"""
    T = {}
    for k, q in W.items():
        n = len(q['buzz']) // 300; c = lambda x: x[:n * 300].reshape(-1, 300); T[k] = c(q['buzz']).sum(1), c(q['near']).any(1) & (np.arange(n) >= TIRED // 300), c(q['far']).all(1), np.arange(n)
    o = e = 0.; lost = 0
    for k, (b, near, far, r) in T.items():
        for i in np.flatnonzero(near):
            if how == 'clock': f = far & (abs((r - i + 144) % 288 - 144) <= 12); x = b[f].mean() if f.any() else np.nan
            else: x = b[far].mean() * np.mean([y for y in (T[j][0][z].mean() / T[j][0][T[j][2]].mean() for j in T if j != k for z in [T[j][2] & (abs(T[j][3] - i) <= 36)] if z.any())] or [np.nan])
            if np.isnan(x): lost += 1
            else: o += b[i]; e += x
    return f'{1 - o / e:+.3f} ({lost} of {sum(int(x[1].sum()) for x in T.values())} pieces without a like time)'


def around(W, a, b):
    """buzzes missing from a to b seconds after the closest approach, against the whale's own rate far from ships"""
    o = sum(q['buzz'][max(c + a, 0):c + b].sum() for q in W.values() for c in q['cpa']); return float(1 - o / sum((b - a) * q['buzz'][q['far']].mean() for q in W.values() for c in q['cpa']))


def line(name, v): return f'{name:14s} {v[0]:22s} scored {v[1]:3d} of {v[2]:3d}  missing {v[3]:+.3f} ({v[4]:+.3f} to {v[5]:+.3f}), mirror {v[6]:+.3f}{"; only the mirror condition stops a yes" if v[7] else ""}'


def main():
    W = load(sys.argv[1]); M = rules(sys.argv[2]); P, per = periods(W); cmd = sys.argv[3]
    if cmd == 'count':
        for k, q in W.items():
            f = q['far']; m = q['buzz'][:len(f) // 300 * 300].reshape(-1, 300).any(1); g = f[:len(f) // 300 * 300].reshape(-1, 300).all(1)
            print(f'{k}: record {len(f) / 3600:.1f} h, begins at hour {(q["at"] - BASE) / 3600:+.2f} of the common clock, seconds in sight of the ship without a distance {q["holes"]}; approaches in sight {len(runs(q["los"]))}, within 12 km {len(q["cpa"])}, hours within 12 km {q["near"].sum() / 3600:.1f}, in sight {q["los"].sum() / 3600:.1f}, '
                  f'far from ships after the first day {f.sum() / 3600:.1f}; there {q["buzz"][f].mean() * 3600:.1f} buzzes an hour, 5-minute pieces with one {m[g].mean():.2f}')
        print('ship periods, hours of the common clock:', [f'{(a - BASE) / 3600:.1f} to {(b - BASE) / 3600:.1f}' for a, b in P])
        cov = lambda a, b: np.mean([q['loss'][max(c + a, 0):c + b].mean() for q in W.values() for c in q['cpa']])
        print(f'published loss at the ship\'s distance, mean over approaches: T-2706 window 45 to 105 min after the closest point {cov(2700, 6300):.2f}, its mirror {cov(-6300, -2700):.2f}')
        x = [(q['loss'][b + 900:b + 8100].mean(), q['loss'][max(a - 8100, 0):a - 900].mean()) for q in W.values() for a, b in joined(q['near'], 3 * 3600) if b - a < 6 * 3600]; print('T-2752 window 15 to 135 min after the last piece within 12 km %.2f, its mirror %.2f' % tuple(np.mean(x, 0)))
        x = [(q['loss'][a + 3600:a + 18000].mean(), q['loss'][max(a - 14400, 0):a].mean()) for q in W.values() for a, b in joined(q['near'], 4 * 3600)]; print('T-2757 window, about 1 to 5 h after the start %.2f, its mirror %.2f' % tuple(np.mean(x, 0)))
        x = np.concatenate([q['loss'][q['near']] for q in W.values()]); print(f'T-478 window, all time within 12 km {x.mean():.2f}'); x = [q['loss'][a:a + 600].mean() for q in W.values() for a, b in runs(q['near'])]; print(f'T-89 window, first 10 min {np.mean(x):.2f}')
    elif cmd == 'trials':
        n, seed = int(sys.argv[4]), int(sys.argv[5]); print(f'{n} made-up data sets a row (half or a quarter of that for enlarged ones), seed {seed}. Share of sets in which the rule says that there is a loss / says no; share in which only its mirror condition stops a yes; scored events; mean missing share')
        for i, (name, size, mode, copies) in enumerate(WORLDS):
            if len(sys.argv) > 6 and sys.argv[6] != str(i): continue
            for others in (0, 2, 5) if copies == 1 or name.startswith('published loss, 8') else (0, 2):
                rng = np.random.default_rng([seed, i, others]); N = max(n // min(copies, 4), 1); V = {k: [] for k in RULES}
                for _ in range(N):
                    S = world(W, per, rng, size, mode, copies, others)
                    for k, f in RULES.items():
                        if others and k in ('T-478 rate', 'T-89 stop'): continue
                        V[k].append(f(M, S, rng, 400))
                print(f'{name}, {others + 1} whale{"s" if others else ""} heard: ' + ' | '.join(f'{k} {np.mean([v[0] in YES for v in x]):.2f} / {np.mean([v[0] in ("no", "not seen") for v in x]):.2f}; {np.mean([v[7] for v in x]):.2f}; {np.mean([v[1] for v in x]):.1f}; {np.nanmean([v[3] for v in x]):+.2f}, mirror {np.nanmean([v[6] for v in x]):+.2f}' for k, x in V.items() if x), flush=True)
    else:
        score(W, M, P, per)


def joined(x, gap):
    r = runs(x); p = [list(r[0])]
    for a, b in r[1:]:
        if a - p[-1][1] <= gap: p[-1][1] = b
        else: p.append([a, b])
    return p


def score(W, M, P, per):
    B = {k: q['buzz'] for k, q in W.items()}; rng = np.random.default_rng(1); real = plain(W, B); null = np.array([plain(W, {k: quiet(q, rng) for k, q in W.items()}) for _ in range(1000)])
    print(f'STEP 1, is the loss there? Buzzes missing within 12 km {real:+.3f}. In 1,000 records without a link {null.mean():+.3f} sd {null.std():.3f}, as large in {np.mean(null >= real):.3f}')
    print('  by whale', {k: round(plain(W, B, [k]), 2) for k in W}, '\n  without one whale', {k: round(plain(W, B, [x for x in W if x != k]), 2) for k in W}, '\n  by ship period', [round(plain(W, B, None, per, i), 2) for i in range(len(P))])
    print('  by distance', {f'{a} to {b} km': round(1 - float(sum(q['buzz'][z].sum() for q, z in Z) / max(sum(z.sum() * q['buzz'][q['far']].mean() for q, z in Z), 1e-9)), 2) for a, b in ((0, 8), (8, 12), (12, 16), (16, 40), (40, 70)) for Z in [[(q, q['los'] & (q['dist'] >= a * 1e3) & (q['dist'] < b * 1e3)) for q in W.values()]]})
    print('  against the same time of day', fair(W, 'clock'), '\n  against the same time since release', fair(W, 'age'))
    print('  by minutes from the closest approach', {f'{a} to {a + 60}': round(around(W, a * 60, a * 60 + 3600), 2) for a in (-225, -165, -105, 45, 105, 165)})
    print('STEP 2, the rules on one table a whale'); S = [record(k + '0', q, q['buzz'].astype(int), per, 0) for k, q in W.items()]
    for k, f in RULES.items(): print(line(k, f(M, S, np.random.default_rng(1), 4000)))
    print('  without one whale');
    for w in W: print(f'  {w:9s}', {k: f(M, [r for r in S if r['whale'] is not W[w]], np.random.default_rng(1), 4000)[0] for k, f in RULES.items()})
    print('STEP 3, a table with more whales, none of the added ones near a ship, 200 draws')
    for others in (2, 5):
        rng = np.random.default_rng([1, others]); V = {k: [] for k in list(RULES)[:3]}
        for _ in range(200):
            S = [record(k + '0', q, mix(W, k, q['buzz'], others, rng), per, 0) for k, q in W.items()]
            for k in V: V[k].append(RULES[k](M, S, rng, 1000))
        for k, x in V.items(): a = [v[0] for v in x]; print(f'  {others + 1} whales, {k}: ' + ', '.join(f'{w} {a.count(w)}' for w in sorted(set(a))) + f'; only the mirror stops a yes {sum(v[7] for v in x)}; scored {np.mean([v[1] for v in x]):.1f}, missing {np.nanmean([v[3] for v in x]):+.3f}, mirror {np.nanmean([v[6] for v in x]):+.3f}')


if __name__ == '__main__': main()
