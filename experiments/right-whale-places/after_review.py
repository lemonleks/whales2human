"""Checks made after the review of T-2831 (25 December 2026).  python3 -I after_review.py IN WORK VERIFICATION.csv RUNS
IN, WORK as in places.py; VERIFICATION.csv is CCB_2007_to_2018_Verification.csv of the same archive (inside Full_Dataset.zip).
1 gaps between calls in the archive's own table   2 the archive's check by hand   3 which clock 2012 and 2013 keep
4 how many real answers would enter our table     5 made-up seasons in which answers are lost at that rate"""
import csv, datetime as D, gzip, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import places as p
IN, W, CSV, RUNS = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); YEARS = range(2007, 2014); HELD = [2007, 2008, 2011, 2013]; rng = np.random.default_rng(2831)
stamp = lambda s: D.datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp()

print('--- 1. gaps between one call and the next in the archive table, 2009, 2010 and 2012 together')
n = np.zeros(6, int); B = [1, 8, 20, 30, 40, 50, 60]
for y in (2009, 2010, 2012):
    s = gzip.open(os.path.join(IN, p.name(y) + '_all_Group_3D_Localiser_Group_3D_Localiser_Localisations_L_1.xml.gz'), 'rt', errors='replace').read(); n += np.histogram(np.diff(np.sort([stamp(v) for v in re.findall('<Event>([^<]+)', s)])), B)[0]
for a, b, k in zip(B, B[1:], n): print(f'   {a} to {b} s: {k} gaps, {k / (b - a):.1f} for each second')

print('--- 2. the archive\'s check by hand; clock of that list = clock of the sounds minus so many hours')
rows = [(int(r['Year']), D.datetime.strptime(r['Date'] + ' ' + r['Time'], '%m/%d/%Y %H:%M:%S').replace(tzinfo=D.timezone.utc).timestamp(), int(r['Channel']), r['Verification'].strip()) for r in csv.DictReader(open(CSV))]
for y in YEARS:
    a = np.load(f'{W}/arrivals_{y}.npy'); at = {k: np.sort(a[a[:, 1] == k, 0]) for k in np.unique(a[:, 1])}; R = [r for r in rows if r[0] == y]; c = {v: sum(r[3] == v for r in R) for v in ('TP', 'FP', 'FN')}
    near = lambda v, h: np.mean([((q := np.searchsorted(at[r[2]], r[1] + 3600 * h - 1)) < len(at[r[2]])) and at[r[2]][q] < r[1] + 3600 * h + 9 for r in R if r[3] == v and r[2] in at])
    h = max(range(-12, 13), key=lambda h: near('TP', h))
    print(f'   {y}: {len({r[1] // 86400 for r in R})} days, right {c["TP"]} wrong {c["FP"]} missed {c["FN"]}: {c["TP"] / (c["TP"] + c["FP"]):.0%} of finds right, {c["FN"] / (c["TP"] + c["FN"]):.0%} of calls missed; {h} h; {near("TP", h):.0%} of the right finds are among the sounds we used')

print('--- 3. calls by hour of the day, each day by the root of its counts: by how many hours must a year be moved to fit 2008 to 2011?')
H = {}
for y in range(2008, 2014):
    o = np.load(f'{W}/calls_{y}.npy'); o = o[(o[:, 3] >= 5) & (o[:, 5] < 6), 0]; u, k = np.unique(o // 86400, return_inverse=True); M = np.zeros((len(u), 24)); np.add.at(M, (k, (o % 86400 // 3600).astype(int)), 1); H[y] = M ** .5
def fit(a, b): return np.array([np.corrcoef(a.sum(0), np.roll(b.sum(0), s))[0, 1] for s in range(-12, 12)])
for y in H:
    R = np.vstack([H[z] for z in (2008, 2009, 2010, 2011) if z != y]); r = fit(R, H[y]); z = [np.argmax(fit(R[rng.integers(0, len(R), len(R))], H[y][rng.integers(0, len(H[y]), len(H[y]))])) - 12 for _ in range(2000)]
    print(f'   {y}: best {np.argmax(r) - 12:+d} h (95% {np.percentile(z, 2.5):+.0f} to {np.percentile(z, 97.5):+.0f}); likeness {r[12]:.2f} as marked, {r[17]:.2f} if 5 hours were missing')

print('--- 4. share of calls, made where the used calls were made, that 4 or more recorders catch')
edge = np.r_[np.arange(0, 17, 2), 20, 25, 99.]; share = {}
for y in HELD[1:]:
    R = p.recorders(IN, y); w = p.load(W, [y]); g = np.flatnonzero(w.base()); o = w.o[g]; d = np.hypot(o[:, 1:2] - R[:, 0], o[:, 2:3] - R[:, 1]); b = np.digitize(d, edge) - 1
    own = np.zeros((len(w.o), len(R)), bool); own[w.ca[w.ca >= 0], w.ra[w.ca >= 0].astype(int)] = True; own = own[g]; any_ = np.zeros(d.shape, bool)
    for k in range(len(R)): t = np.sort(w.ta[w.ra == k]); due = o[:, 0] + d[:, k] / p.C; j = np.clip(np.searchsorted(t, due), 1, len(t) - 1); any_[:, k] = np.minimum(abs(t[j] - due), abs(t[j - 1] - due)) < .35
    out = []
    for hit in (own, own | any_):                                           # sounds joined to this call; or any sound at the right moment
        q = own.sum(1)[:, None] - own >= 5; rate = np.array([hit[q & (b == e)].mean() if (q & (b == e)).any() else 0 for e in range(len(edge) - 1)])      # a recorder is judged by calls that 5 others placed
        f = np.zeros((len(o), len(R) + 1)); f[:, 0] = 1
        for k in range(len(R)): c = rate[b[:, k]][:, None]; f[:, 1:] = f[:, 1:] * (1 - c) + f[:, :-1] * c; f[:, :1] *= 1 - c
        out.append(f[:, 4:].sum(1).mean())
    share[y] = out[0]; print(f'   {y}: {out[0]:.0%} (used below); {out[1]:.0%} if any sound at the right moment counts')
share[2007] = share[2008]

print(f'--- 5. made-up seasons in which so many of 100 heard calls get an answer, and answers are lost at the rate of their year ({RUNS} each)', flush=True)
w = p.load(W, HELD)
def tidy(q, s=False): o = np.argsort(q.o[:, 0]); back = np.empty(len(o), int); back[o] = np.arange(len(o)); return p.World(q.o[o], q.ta, q.ra, np.where(q.ca >= 0, back[q.ca], -1), q.s[o] if s else None)
for v in (5, 10, 15, 20):
    T = []; S = []; g = np.random.default_rng([2831, v])
    for _ in range(RUNS):
        q = tidy(w.moved(g), True); t = q.o[:, 0]; i, j, d, L = p.couples(*q.o[:, :3].T); h = np.flatnonzero((d >= p.NEAR) & (d < p.FAR) & (np.abs(L) < 300)); h = h[np.argsort(g.random(len(h)))]; h = h[np.unique(i[h], return_index=True)[1]]
        year = np.array([D.date.fromordinal(719163 + e).year for e in p.day(t[i[h]])]); h = h[g.random(len(h)) < v / 100 * np.array([share[e] for e in year])]
        z, _ = p.run(tidy(p.more(q, j[h], t[i[h]] + d[h] / p.C + g.uniform(*p.WIN, len(h)))), g, 49, 500); T.append(z['R']); S.append(p.decide(**z))
    T = np.array(T); print(f'   {v} of 100: ratio {T.mean():.2f} ({np.percentile(T, 5):.2f} to {np.percentile(T, 95):.2f}); as low as the real 1.108 in {np.mean(T <= 1.108):.1%}; rule says "sooner" in {np.mean([s == "sooner" for s in S]):.0%}, "no change that matters" in {np.mean([s == "no change that matters" for s in S]):.0%}', flush=True)
