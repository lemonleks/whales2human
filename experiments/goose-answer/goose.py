"""Does a goose's answer tell whether that goose goes along?  See plan.md.
python3 -I goose.py TABLE count          margins only, never answer against flight
python3 -I goose.py TABLE trial N        N made-up outcomes a row on the real lists
python3 -I goose.py TABLE score          the one planned score
"""
import csv, hashlib, re, sys
from collections import Counter, defaultdict
import numpy as np

SHA = 'b8349ffca7a9d29035c5d25e17f15128b11db4ed01769d3cb9e491220e0ba300'
FAMILY = {'Mate', 'Trio', 'Offspring', 'Parent', 'Family', 'Siblings'}
UNIT_NOTES = {'1 pair', 'one pair', '1 family', 'one family', 'family'}
SPELL = {'alegra': 'allegra', 'baker parker': 'beaker parker', 'peaker parker': 'beaker parker', 'balemanch': 'balmenach',
 'ballatine': 'ballantine', 'baptitste': 'baptiste', 'barbaods': 'barbados', 'batata': 'batate', 'btate': 'batate',
 'belmonts': 'belmont', 'besensteil': 'besenstiel', 'besenstil': 'besenstiel', 'bloosom': 'blossom', 'bobbles': 'bobble',
 'bonfiaz': 'bonifaz', 'bonjovi': 'bon jovi', 'bruce sp': 'bruce springsteen', 'buchengflug': 'buchenflug', 'burgalr': 'burglar',
 'dagbort': 'dagobert', 'dagorbert': 'dagobert', 'de lisa': 'die lisa', 'ldie lisa': 'die lisa', 'diamant': 'diamante',
 'diamnate': 'diamante', 'didgereridoo': 'didgeridoo', 'didgeriodoo': 'didgeridoo', 'digeridoo': 'didgeridoo', 'diseny': 'disney',
 'dunia': 'dunja', 'ernst': 'ernest', 'erdberee': 'erdbeere', 'ericosson': 'ericsson', 'fariytale': 'fairytale', 'frotuna': 'fortuna',
 'frtiz': 'fritz', 'hewidg': 'hedwig', 'hexe': 'kleine hexe', 'jess': 'jessica', 'joanosch': 'janosch', 'joshaua': 'joshua',
 'julien': 'julian', 'karoline': 'karolina', 'kenodsson': 'kendosson', 'kleine': 'kleine hexe', 'kline hexe': 'kleine hexe',
 'kokusnuss': 'kokosnuss', 'laurie': 'lauri', 'lausburch': 'lausbursch', 'leonidaas': 'leonidas', 'longshansk': 'longshanks',
 'lonshanks': 'longshanks', 'luka': 'lukka', 'lukk': 'lukka', 'orneall': 'ornella', 'rhubezhal': 'rubezahl', 'rubezhal': 'rubezahl',
 'skhmet': 'sekhmet', 'smoky': 'smokey', 'tisitika': 'tsitika', 'trars': 'taras', 'trever': 'trevor', 'trevero': 'trevor',
 'treveror': 'trevor', 'trition': 'triton', 'tummnus': 'tumnus'}


def one(x):
    x = re.sub(r'\s+', ' ', x.strip().lower().strip(' .,'))
    if x.startswith('lauffu'): x = 'lauffuss'
    if x.startswith('bj') and x.endswith('rn'): x = 'bjorn'
    return SPELL.get(x, x)


def names(s):
    if s.strip().lower() in ('', 'na', 'none', 'mone'): return []
    for a, b in (('Balmenach Batate', 'Balmenach, Batate'), ('Ben solo  Batata', 'Ben solo, Batata'), ('Romy Lindy Hop', 'Romy, Lindy Hop')):
        s = s.replace(a, b)
    s = re.sub(r'\.\s+(?=[A-Z])', ', ', s)
    return list(dict.fromkeys(one(x) for x in re.split(r'[,;/&]| and | - ', s) if x.strip(' .')))


def vague(x): return 'clan' in x or x in ('all her goslings', 'kids', 'one more', 'rub')


def load(path):
    raw = open(path, 'rb').read()
    assert hashlib.sha256(raw).hexdigest() == SHA, 'other version of the table'
    rows = []
    for i, r in enumerate(csv.DictReader(raw.decode('utf-8-sig', 'replace').splitlines())):
        r = {k.strip(): (v or '').strip() for k, v in r.items()}
        f, n1 = names(r['Focal']), names(r['FirstDepRes'])
        listed = names(r['Fliers'])
        size = int(r['GroupSize']) if r['GroupSize'].isdigit() else None
        rows.append(dict(id=i, date=r['Date'], session=r['Session'], focal=f[0] if f else None, near=names(r['NearestNeighbour']),
            loud=set(names(r['DepCallsRes'])), common=set(names(r['RecCallsRes'])),
            heard=r['DepCallsRes'] not in ('', 'NA') and r['RecCallsRes'] not in ('', 'NA'),
            flew=[x for x in listed if not vague(x)], ok=r['Success'] == 'Yes', focalflew=r['FocalFlight'] == 'Focal',
            full=bool(listed) and size is not None and size <= len(listed) and not any(map(vague, listed)),
            unit=r['Notes'].lower() in UNIT_NOTES, first=n1[0] if n1 else None, rel=r['FirstResRelation'], pos=r['Position']))
    return rows


class Ties:
    """Who belongs together: named relation on any date, or listed as one pair/family or mostly flying together on OTHER dates."""
    def __init__(s, rows):
        s.rows, s.memo, s.lk = rows, {}, {}
    def links(s, date):
        if date not in s.lk:
            l = defaultdict(set)
            for r in s.rows:
                if r['focal'] and r['first'] and r['first'] != r['focal'] and r['rel'] in FAMILY:
                    l[r['focal']].add(r['first']); l[r['first']].add(r['focal'])
                if r['date'] != date and r['unit'] and r['full']:
                    for a in r['flew']: l[a].update(x for x in r['flew'] if x != a)
            s.lk[date] = l
        return s.lk[date]
    def tie(s, a, b, date):
        k = (min(a, b), max(a, b), date)
        if k not in s.memo:
            both = either = 0
            for r in s.rows:
                if r['date'] != date and r['flew']:
                    x, y = a in r['flew'], b in r['flew']; both += x and y; either += x or y
            s.memo[k] = both / either if either >= 3 else None
        return s.memo[k]
    def close(s, a, b, date):
        l = s.links(date)
        if b in l[a] or l[a] & l[b]: return True
        t = s.tie(a, b, date)
        return t is not None and t >= .5


def records(rows, ties, kind, lists='full', near_one=False):
    """kind A: neighbours not close to the starter. B: birds, not close to the starter, that gave the common call."""
    out = []
    for r in rows:
        if not (r['focal'] and r['heard'] and r['ok'] and r['flew']): continue
        if lists == 'full' and not r['full']: continue
        if kind == 'A' and not r['focalflew']: continue
        if near_one and len(r['near']) != 1: continue
        for b in (r['near'] if kind == 'A' else sorted(r['common'])):
            if vague(b) or b == r['focal'] or ties.close(r['focal'], b, r['date']): continue
            callers = (r['loud'] | r['common']) - {b, r['focal']}
            t = ties.tie(r['focal'], b, r['date'])
            out.append(dict(dep=r['id'], date=r['date'], session=r['session'], bird=b, focal=r['focal'], pos=r['pos'],
                x=float(b in r['loud'] or (kind == 'A' and b in r['common'])), y=float(b in r['flew']),
                others=np.log1p(len(callers)), tie=0. if t is None else t))
    return out


def habit(rows, b, date, kind):
    """share of b's chances on OTHER dates on which it answered (A) or added the loud call (B)"""
    k = n = 0
    for r in rows:
        if r['date'] == date or not r['heard']: continue
        if kind == 'A' and b in r['near']: n += 1; k += b in r['loud'] or b in r['common']
        if kind == 'B' and b in r['common']: n += 1; k += b in r['loud']
    return (k, n)


def design(d, kind, extra=None):
    cols = [[r['tie'] for r in d]]
    if extra is not None: cols.append(extra)
    if kind == 'A': cols += [[1.] * len(d), [r['others'] for r in d]]
    else:
        for k in dict.fromkeys(r['dep'] for r in d): cols.append([float(r['dep'] == k) for r in d])
    return np.array(cols).T


def prep(d, kind, extra=None, x=None):
    Z = design(d, kind, extra)
    P = Z @ np.linalg.pinv(Z)
    x = np.array([r['x'] for r in d]) if x is None else x
    dates = {k: i for i, k in enumerate(dict.fromkeys(r['date'] for r in d))}
    G = np.zeros((len(dates), len(d)))
    for i, r in enumerate(d): G[dates[r['date']], i] = 1
    return P, x - P @ x, G


SIGNS = np.random.default_rng(1).choice([-1., 1.], (4000, 60))
def test(pre, y, boot=0, rng=None):
    P, xr, G = pre
    u = G @ (xr * (y - P @ y)); w = G @ (xr * xr)
    D = u.sum() / w.sum()
    s = SIGNS[:, :len(u)] @ u
    p = (1 + np.sum(np.abs(s) >= abs(u.sum()) - 1e-9)) / (len(s) + 1)
    if not boot: return D, p
    k = rng.integers(0, len(u), (boot, len(u)))
    b = u[k].sum(1) / np.maximum(w[k].sum(1), 1e-9)
    return D, p, np.percentile(b, 2.5), np.percentile(b, 97.5)


def gain(d, y, x, boot=0, rng=None):
    """squared error taken off by the answer, every date forecast from the others; base: other callers and tie"""
    Z = np.array([[1., r['others'], r['tie']] for r in d]); X = np.c_[Z, x]
    dt = np.array([r['date'] for r in d]); u = list(dict.fromkeys(dt)); e = np.zeros((len(u), 2)); 
    for i, k in enumerate(u):
        te = dt == k
        for j, M in enumerate((Z, X)):
            c = np.linalg.lstsq(M[~te], y[~te], rcond=None)[0]
            e[i, j] = np.sum((np.clip(M[te] @ c, 0, 1) - y[te]) ** 2)
    g = 1 - e[:, 1].sum() / e[:, 0].sum()
    if not boot: return g
    k = rng.integers(0, len(u), (boot, len(u)))
    b = 1 - e[k, 1].sum(1) / e[k, 0].sum(1)
    return g, np.percentile(b, 2.5), np.percentile(b, 97.5)


def verdict(D, p, lo, hi, g):
    if D > 0 and p < .025 and g > 0: return 'yes'
    return 'no' if hi < .15 else 'undecided'


# ---------------------------------------------------------------- made-up outcomes on the real lists
def made_up(rng, d, rows, ties, kind, add=0., rate=None, busy=0., bird=0., day=0., habits=0., missed=0., units=True):
    """Fly or stay drawn anew. No real link between an answer and a flight enters; for kind B the real NUMBER of fliers of each
    departure is kept. add: extra chance to go (log odds) after an answer. bird/day: lasting differences (sd, log odds).
    busy: pull of the other callers. habits: birds that answer often on other dates also fly more. missed: share of answers of
    birds that stayed which nobody noted (planted artefact)."""
    n = len(d); x = np.array([r['x'] for r in d])
    b = {k: rng.normal(0, bird) for k in {r['bird'] for r in d}} if bird else defaultdict(float)
    t = {k: rng.normal(0, day) for k in {r['date'] for r in d}} if day else defaultdict(float)
    e = np.array([b[r['bird']] + t[r['date']] + busy * (r['others'] - 1.3) for r in d]) + add * x
    if habits: e = e + habits * np.array([r['habit'] for r in d])
    y = np.zeros(n)
    if kind == 'A':
        lo, hi = -8., 8.
        for _ in range(40):
            m = (lo + hi) / 2
            if np.mean(1 / (1 + np.exp(-e - m))) < rate: lo = m
            else: hi = m
        y = (rng.random(n) < 1 / (1 + np.exp(-e - m))).astype(float)
    else:
        by = defaultdict(list)
        for i, r in enumerate(d): by[r['dep']].append(i)
        for k, ii in by.items():
            want = int(sum(d[i]['y'] for i in ii))
            left = list(ii); got = 0
            while got < want:                       # whole pairs and families go together
                w = np.exp(e[left]); i = left[rng.choice(len(left), p=w / w.sum())]
                g = [j for j in left if j == i or (units and ties.close(d[i]['bird'], d[j]['bird'], d[i]['date']))]
                for j in g[:want - got] if len(g) > want - got else g: y[j] = 1; got += 1; left.remove(j)
    if missed:
        x = np.where((y == 0) & (rng.random(n) < missed), 0., x)
    return y, x


def run(d, kind, y, x=None, extra=None, boot=0, rng=None, pre=None):
    xx = np.array([r['x'] for r in d]) if x is None else x
    pre = prep(d, kind, extra, xx) if pre is None else pre
    return test(pre, y, boot, rng), gain(d, y, xx)


def trial(rows, ties, N):
    for kind in 'AB':
        d = records(rows, ties, kind); rng = np.random.default_rng(7)
        for r in d:
            k, n = habit(rows, r['bird'], r['date'], kind); r['habit'] = (k + .5) / (n + 1)
        hb = np.array([r['habit'] for r in d]); rate = np.mean([r['y'] for r in d])
        print(kind, 'records', len(d), 'answers', int(sum(r['x'] for r in d)), 'share that flew %.2f' % rate)
        settings = [('no link', {}), ('no link, birds differ 1, days 1', dict(bird=1, day=1)), ('no link, pull of other callers', dict(busy=1.5, bird=1, day=1)),
                    ('ARTEFACT habit of the bird 4', dict(habits=4)), ('ARTEFACT 20% unnoted if stayed', dict(missed=.2)), ('ARTEFACT 40% unnoted if stayed', dict(missed=.4))]
        settings += [('true link, log odds %.1f' % a, dict(add=a, bird=.5, day=.5)) for a in (.5, 1., 1.5, 2., 3.)]
        base = prep(d, kind, None); withh = prep(d, kind, hb)
        for name, kw in settings:
            c = Counter(); Ds = []; gs = []
            for _ in range(N):
                y, x = made_up(rng, d, rows, ties, kind, rate=rate, **kw)
                same = not kw.get('missed')
                (D, p, lo, hi), g = run(d, kind, y, x, None, 400, rng, base if same else None)
                v = verdict(D, p, lo, hi, g); c[v] += 1; Ds.append(D); gs.append(g)
                (Dh, ph), _ = run(d, kind, y, x, hb, 0, None, withh if same else None)
                c['yes and holds with habit'] += v == 'yes' and Dh > 0 and ph < .05
                c['p<.025 up'] += p < .025 and D > 0
            print('  %-34s yes %3.0f%%  no %3.0f%%  undecided %3.0f%%  | also with habit %3.0f%% | mean difference %+.2f, gain %+.1f%%' % (name,
                *[100 * c[k] / N for k in ('yes', 'no', 'undecided', 'yes and holds with habit')], np.mean(Ds), 100 * np.mean(gs)), flush=True)


def count(rows, ties):
    c = Counter()
    for r in rows:
        if not r['focal']: c['starter not named'] += 1
        elif not r['heard']: c['call list missing'] += 1
        elif not r['ok']: c['nobody flew'] += 1
        elif not r['flew']: c['fliers not named'] += 1
        elif not r['full']: c['some fliers not named'] += 1
        elif not r['focalflew']: c['all named, starter stayed'] += 1
        else: c['all named, starter flew'] += 1
    print(dict(c), sum(c.values()))
    for kind in 'AB':
        for l in ('full', 'any'):
            d = records(rows, ties, kind, l); X = sum(r['x'] for r in d)
            s = defaultdict(list)
            for r in d: s[r['dep']].append(r)
            v = [q for q in s.values() if len({r['x'] for r in q}) == 2 and len({r['y'] for r in q}) == 2]
            print(kind, l, 'records', len(d), 'answered/loud', int(X), 'flew', int(sum(r['y'] for r in d)), 'departures', len(s), 'dates', len({r['date'] for r in d}),
                  'birds', len({r['bird'] for r in d}), 'starters', len({r['focal'] for r in d}), '| departures with both kinds and both outcomes', len(v), 'records', sum(map(len, v)), 'dates', len({q[0]['date'] for q in v}))

def next_leave(rows, ties, d):
    """birds that stayed: were they listed as flying in the next departure of the same session with a list?"""
    out = []
    for r in d:
        if r['y']: continue
        later = [q for q in rows if q['session'] == r['session'] and q['id'] > r['dep'] and q['ok'] and q['flew']]
        if later: out.append(dict(r, y=float(r['bird'] in later[0]['flew'])))
    return out


def every(rows, ties):
    """all named neighbours in all attempts, failed ones too: did it fly with the starter?"""
    out = []
    for r in rows:
        if not (r['focal'] and r['heard']) or (r['ok'] and not r['flew']): continue
        for b in r['near']:
            if vague(b) or b == r['focal']: continue
            t = ties.tie(r['focal'], b, r['date']); c = float(ties.close(r['focal'], b, r['date']))
            out.append(dict(dep=r['id'], date=r['date'], bird=b, focal=r['focal'], pos=r['pos'], x=float(b in r['loud'] or b in r['common']),
                y=float(r['focalflew'] and b in r['flew']), others=np.log1p(len((r['loud'] | r['common']) - {b, r['focal']})),
                tie=(0. if t is None else t) + c, close=c))
    return out


def table(d):
    c = Counter((r['x'], r['y']) for r in d)
    f = lambda k: '%d of %d (%.0f%%)' % (c[k, 1.], c[k, 1.] + c[k, 0.], 100 * c[k, 1.] / max(1, c[k, 1.] + c[k, 0.]))
    return 'flew: with the answer ' + f(1.) + ', without ' + f(0.)


def row(name, d, kind, rng, extra=None, x=None, vote=False):
    y = np.array([r['y'] for r in d]); xx = np.array([r['x'] for r in d]) if x is None else x
    if len(d) < 8 or np.ptp(y) == 0 or np.ptp(xx) == 0: print('  %-52s %4d records, nothing to compare; %s' % (name, len(d), table(d))); return
    D, p, lo, hi = test(prep(d, kind, extra, xx), y, 4000, rng); g = gain(d, y, xx, 4000, rng)
    print('  %-52s %4d records %2d dates | %+.3f (%+.3f to %+.3f) p %.4f | error taken off %+.1f%% (%+.1f to %+.1f) | %s%s' % (name, len(d), len({r['date'] for r in d}),
        D, lo, hi, p, 100 * g[0], 100 * g[1], 100 * g[2], table(d) if x is None else 'habit, not the answer', ' | VERDICT ' + verdict(D, p, lo, hi, g[0]) if vote else ''), flush=True)


def score(rows, ties):
    rng = np.random.default_rng(24)
    for kind, title in (('A', 'A. nearest neighbour, no companion of the starter: answered or silent'), ('B', 'B. birds that answered, no companions of the starter: loud call too, or common call only')):
        d = records(rows, ties, kind); print(title); row('MAIN', d, kind, rng, vote=True)
        h = [habit(rows, r['bird'], r['date'], kind) for r in d]; hb = np.array([(k + .5) / (n + 1) for k, n in h])
        row('with its habit on other dates held equal', d, kind, rng, extra=hb)
        row('mirror: habit on other dates in place of the answer', d, kind, rng, x=hb)
        row('unnamed fliers allowed, not named = stayed', records(rows, ties, kind, 'any'), kind, rng)
        if kind == 'A':
            row('one neighbour named only', records(rows, ties, kind, near_one=True), kind, rng)
            row('starter not "Alone"', [r for r in d if r['pos'] != 'Alone'], kind, rng)
        else:
            u = sorted({r['bird'] for r in d}); Z = np.array([[float(r['bird'] == k) for k in u] for r in d])
            y = np.array([r['y'] for r in d]); M = np.c_[design(d, kind), Z]; P = M @ np.linalg.pinv(M); x = np.array([r['x'] for r in d])
            D, p, lo, hi = test((P, x - P @ x, prep(d, kind)[2]), y, 4000, rng)
            print('  %-52s %+.3f (%+.3f to %+.3f) p %.4f' % ('same bird with and without, same departure', D, lo, hi, p))
            row('after: of those that stayed, gone at the next one', next_leave(rows, ties, d), kind, rng)
        full = prep(d, kind); y = np.array([r['y'] for r in d]); u = full[2] @ (full[1] * (y - full[0] @ y)); w = full[2] @ (full[1] ** 2)
        print('  each date left out: %+.3f to %+.3f; dates up %d, down %d, level %d' % (min((u.sum() - u) / (w.sum() - w)), max((u.sum() - u) / (w.sum() - w)), sum(u > 1e-9), sum(u < -1e-9), sum(abs(u) <= 1e-9)))
        L = []
        for b in sorted({r['bird'] for r in d}):
            q = [r for r in d if r['bird'] != b]; L.append((test(prep(q, kind), np.array([r['y'] for r in q]))[0], b))
        print('  each bird left out: %+.3f (%s) to %+.3f (%s)' % (*min(L), *max(L)))
        for k in (3, 5, 8, 10, 15, 20, 25):
            if k > len(u): break
            hit = n = 0
            for _ in range(400):
                i = rng.choice(len(u), k, replace=False); s = SIGNS[:, :k] @ u[i]
                hit += u[i].sum() > 0 and (1 + np.sum(np.abs(s) >= abs(u[i].sum()) - 1e-9)) / 4001 < .05; n += len([1 for r in d if r['date'] in {list(dict.fromkeys(q['date'] for q in d))[j] for j in i}]) if _ < 20 else 0
            print('  %2d dates drawn at random (about %d records): seen at p < .05 in %.0f%%' % (k, n / 20, hit / 4))
    e = every(rows, ties); print('C. every named neighbour in every attempt, companions too (the forecast that stands beside the whales; no vote)')
    row('all', e, 'A', rng); row('companions', [r for r in e if r['close']], 'A', rng); row('no companions', [r for r in e if not r['close']], 'A', rng)
    c = [r for r in records_close(rows, ties)]; print('  companions beside a starter that flew, all fliers named: ' + table(c))


def records_close(rows, ties):
    return [dict(x=float(b in r['loud'] or b in r['common']), y=float(b in r['flew'])) for r in rows
            if r['focal'] and r['heard'] and r['ok'] and r['full'] and r['focalflew'] for b in r['near'] if not vague(b) and b != r['focal'] and ties.close(r['focal'], b, r['date'])]


if __name__ == '__main__':
    rows = load(sys.argv[1]); ties = Ties(rows)
    if sys.argv[2] == 'count': count(rows, ties)
    if sys.argv[2] == 'trial': trial(rows, ties, int(sys.argv[3]))
    if sys.argv[2] == 'score': score(rows, ties)
    if sys.argv[2] == 'dry':           # the scorer on made-up outcomes only
        rng = np.random.default_rng(int(sys.argv[3]))
        for r in rows:
            if r['flew']:
                pool = sorted({b for q in rows if q['session'] == r['session'] for b in q['flew'] + q['near'] + sorted(q['common'])})
                r['flew'] = list(rng.choice(pool, min(len(pool), len(r['flew'])), replace=False))
        score(rows, Ties(rows))
