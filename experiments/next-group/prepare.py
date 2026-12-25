"""Turn the two sources into one simple shape: 1-km pieces of searched track and sightings.
usage: prepare.py LTABUNDR.rda GBIF_ROWS.jsonl OUT_FOLDER      (counts nothing about distances between meetings)"""
import sys, json, os, collections as C, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, rread

R = 6371.0
def xyz(a, b):
    a, b = np.radians(a), np.radians(b); return np.stack([np.cos(a) * np.cos(b), np.cos(a) * np.sin(b), np.sin(a)], -1)
def chord(p, q): return 2 * R * np.arcsin(np.clip(np.sqrt(((p - q) ** 2).sum(-1)) / 2, 0, 1))
def move(p, brg, km):
    """from unit vectors p go km along compass bearing brg (degrees)"""
    e = np.stack([-p[..., 1], p[..., 0], 0 * p[..., 0]], -1); e /= np.linalg.norm(e, axis=-1, keepdims=True)
    n = np.cross(p, e); b = np.radians(brg)[..., None]; k = (np.asarray(km) / R)[..., None]
    return p * np.cos(k) + (e * np.sin(b) + n * np.cos(b)) * np.sin(k)
def heading(p, q):
    e = np.stack([-p[:, 1], p[:, 0], 0 * p[:, 0]], -1); e /= np.linalg.norm(e, axis=1, keepdims=True); n = np.cross(p, e); d = q - p
    return np.degrees(np.arctan2((d * e).sum(1), (d * n).sum(1))) % 360

def pieces(X, t, seg, km):
    """cut the steps seg -> seg+1 into pieces of at most 1 km"""
    n = np.maximum(1, np.ceil(km[seg])).astype(int); r = np.repeat(seg, n)
    u = (np.concatenate([np.arange(k) for k in n]) + .5) / np.repeat(n, n)
    P = X[r] * (1 - u)[:, None] + X[r + 1] * u[:, None]; P /= np.linalg.norm(P, axis=1)[:, None]
    return r, P, km[r] / np.repeat(n, n), t[r] * (1 - u) + t[r + 1] * u

def seaclass(b): return np.where(np.isnan(b), 5, np.clip(np.nan_to_num(b).round() - 2, 0, 4)).astype(int)   # 0-2, 3, 4, 5, 6+, unknown

def pacific(path, rng):
    d = rread.load(path)['noaa_10km_1986_2020']['cohorts']['all']
    def g(tab, k):
        v = d[tab][k]; return np.array(['' if q is None else q for q in v[2]])[v[1]] if isinstance(v, tuple) else v
    D = lambda k: g('das', k); S = lambda k: g('sightings', k)
    cru = D('Cruise') * 10000 + D('year'); t = D('DateTime'); on = D('OnEffort') == 1; X = xyz(D('Lat'), D('Lon'))
    km = chord(X[:-1], X[1:]); s = np.diff(t)
    ok = (np.diff(cru) == 0) & on[:-1] & on[1:] & (s <= 3600) & (km > 0) & (km <= 40) & (km <= np.maximum(s, 60) / 3600 * 40)
    seg = np.flatnonzero(ok); r, P, w, T = pieces(X, t, seg, km); H = heading(X[r], X[r + 1])
    sp = S('species'); n = len(sp); key = list(zip(S('Cruise'), S('DateTime'), S('SightNo'))); has = {}
    for k, q in zip(key, sp): has.setdefault(k, set()).add(q)
    unsure = {'079', '096', '098'}                      # unidentified large whale, cetacean, whale: may be sperm whales
    first = {}; [first.setdefault(k, j) for j, k in enumerate(key)]
    j = np.array(sorted(first.values())); sets = [has[key[q]] for q in j]
    kind = np.array([1 if '046' in q else 2 if any(c.isdigit() and c not in unsure for c in q) else 0 for q in sets])
    j, kind = j[kind > 0], kind[kind > 0]
    ship = xyz(S('Lat')[j], S('Lon')[j]); brg, dist = (S('Bearing') + S('Course'))[j], S('DistNm')[j] * 1.852
    know = ~np.isnan(brg) & ~np.isnan(dist); pos = ship.copy(); pos[know] = move(ship[know], brg[know] % 360, dist[know])
    son = S('OnEffort')[j] == 1; a = know & (kind == 1) & son; o = know & (kind == 2) & son
    # every piece of track gets one made-up sighting, at the angle and distance of a real one drawn at random
    rel = S('Bearing')[j]; k1 = rng.choice(np.flatnonzero(a), len(P)); k2 = rng.choice(np.flatnonzero(o), len(P))
    return dict(P=P, w=w, T=T, H=H, day=T // 86400, year=D('year')[r], cru=cru[r], sea=seaclass(D('Bft')[r]),
                Q=move(P, (H + rel[k1]) % 360, dist[k1]), Q2=move(P, (H + rel[k2]) % 360, dist[k2]),
                sX=pos, sP=ship, sT=S('DateTime')[j], sday=S('DateTime')[j] // 86400, syear=S('year')[j], scru=(S('Cruise') * 10000 + S('year'))[j],
                ssea=seaclass(S('Bft')[j]), kind=kind, son=son.astype(int), rel=np.where(know, rel, 0), dist=np.where(know, dist, 0))

def atlantic(path):
    rows = [json.loads(l) for l in open(path)]
    rows = [q for q in rows if q['t'] and len(q['t']) >= 16 and q['lat'] is not None]
    for q in rows: q['s'] = (dt.datetime.fromisoformat(q['t']) - dt.datetime(1970, 1, 1)).total_seconds()
    rows.sort(key=lambda q: (q['ds'], q['s'], q['id'])); ids = {k: i for i, k in enumerate(sorted({q['ds'] for q in rows}))}
    X = xyz(np.array([q['lat'] for q in rows]), np.array([q['lon'] for q in rows])); t = np.array([q['s'] for q in rows]); day = t // 86400
    cru = np.array([ids[q['ds']] for q in rows]); year = np.array([int(q['t'][:4]) for q in rows]); km = chord(X[:-1], X[1:]); s = np.diff(t)
    ok = (np.diff(cru) == 0) & (np.diff(day) == 0) & (s <= 7200) & (km > 0) & (km <= np.maximum(s, 60) / 3600 * 30)
    seg = np.flatnonzero(ok); r, P, w, T = pieces(X, t, seg, km)
    unsure = {'Cetacea', 'Chordata', 'Animalia', None}
    kind = np.array([1 if q['sp'] == 'Physeter macrocephalus' else 2 if q['order'] == 'Cetacea' and q['sp'] not in unsure else 0 for q in rows])
    j = np.flatnonzero(kind > 0)
    return dict(P=P, w=w, T=T, H=heading(X[r], X[r + 1]), day=day[r], year=year[r], cru=cru[r], sea=np.zeros(len(P), int), Q=P, Q2=P, sX=X[j], sP=X[j], sT=t[j], sday=day[j],
                syear=year[j], scru=cru[j], ssea=np.zeros(len(j), int), kind=kind[j], son=np.ones(len(j), int), rel=np.zeros(len(j)), dist=np.zeros(len(j)))

def merge(d, km=2.0):
    """Rows of one kind on one day whose place is within 2 km of the last kept row of that kind count as one meeting."""
    keep = np.ones(len(d['sT']), bool); o = np.lexsort((d['sT'], d['kind'], d['sday'], d['scru'])); last = None
    for i in o:
        if last is not None and all(d[k][i] == d[k][last] for k in ('kind', 'sday', 'scru', 'son')) and chord(d['sX'][i], d['sX'][last]) < km: keep[i] = False
        else: last = i
    for k in ('sX', 'sP', 'sT', 'sday', 'syear', 'scru', 'ssea', 'kind', 'son', 'rel', 'dist'): d[k] = d[k][keep]
    return d, int((~keep).sum())

if __name__ == '__main__':
    rda, gb, out = sys.argv[1:4]
    for name, d in (('pacific', pacific(rda, np.random.default_rng(1))), ('atlantic', atlantic(gb))):
        raw = [int((d['kind'] == k).sum()) for k in (1, 2)]; d, m = merge(d); np.savez(os.path.join(out, name + '.npz'), **d)
        a = (d['kind'] == 1) & (d['son'] == 1); D = C.Counter(zip(d['scru'][a], d['sday'][a]))
        print(name, '| searched km %d, days %d, surveys %d' % (d['w'].sum(), len(set(zip(d['cru'], d['day']))), len(set(d['cru']))),
              '| rows sperm, other', raw, '| merged away', m, '| sperm whale meetings while searching', int(a.sum()), 'days', len(D), 'with 2+', sum(v > 1 for v in D.values()),
              '| off search', int(((d['kind'] == 1) & (d['son'] == 0)).sum()), '| other whales and dolphins, searching', int(((d['kind'] == 2) & (d['son'] == 1)).sum()))
