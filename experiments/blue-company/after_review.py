"""The damaged clock and the readings of the plan. Written after the review, chosen after the score.   python3 -I after_review.py BLUE SPERM   (numpy, uses blue.py)

Before 2004 no sighting ends in minute 10, 20, 30, 40 or 50, and minutes 01 to 05 are about five times too common: 10:30 seems to stand as 10:03.
tens: these rows are read as minute 10 to 50.   drop: these rows make no neighbours, but stay for own sightings and far whales.
review_check.py gives shares and differences for both. This file gives the verdict of T-2799, the readings and the test of company."""
import sys, os, json, importlib.util, collections as C
import numpy as np
s = importlib.util.spec_from_file_location('blue', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'blue.py')); b = importlib.util.module_from_spec(s); s.loader.exec_module(b); y, c = b.y, b.c
D4 = c.D.date(2004, 1, 1).toordinal()
S = set()
for l in open(sys.argv[1]):
    r = json.loads(l); t = r['eventDate']
    if t[11:16] != '00:00': S.add((t, r['decimalLatitude'], r['decimalLongitude']))
for lab, q in (('before 2004', [t for t, *_ in S if t < '2004']), ('2004', [t for t, *_ in S if t >= '2004'])):
    n = C.Counter(int(t[14:16]) for t in q); print(f'{lab}: {len(q)} sightings with a time | minutes 10, 20, 30, 40, 50:', [n[k] for k in (10, 20, 30, 40, 50)], '| minutes 01 to 05:', [n[k] for k in range(1, 6)],
        '| mean of the other minutes that are no multiple of five: %.0f' % np.mean([n[k] for k in range(6, 60) if k % 5]))
minute = lambda h: round(h*60) % 60
shaky = lambda d, h: d < D4 and 1 <= minute(h) <= 5
tens = lambda d, h: h if h is None or not shaky(d, h) else int(h+1e-9)+minute(h)/6
T0 = b.table('blue', sys.argv[1]); SP = b.table('sperm', sys.argv[2]); b.use('sperm'); XS = c.Data(SP); fs = c.families(XS); RS = {w: y.cases(XS, *b.WINS[w]) for w in b.WINS}
KIND = c.Data.kind
def dropped(self, u, v, cross=False, strict=False):
    """as in comeback.py, but a pair is near by minute and place only if both sightings have a sound clock or are one sighting"""
    if KIND(self, u, v, cross, strict) != 'near': return KIND(self, u, v, cross, strict)
    ok = any((i[0] == j[0] and i[1] == j[1]) or (i[4] and j[4] and abs(i[0]-j[0]) <= c.NEAR_H and c.km(i[1], j[1]) <= c.NEAR_KM) for i in u for j in v)
    return 'near' if ok else None
placed = lambda a, d, e: (a, e) in X.pos; one = lambda x, u, e: u in X.day[e] and b.same(X.day[e][x], X.day[e][u])
for clock in ('as it stands', 'tens', 'drop'):
    b.use('blue'); rng = np.random.default_rng(31); T = T0 if clock != 'tens' else [(w, d, tens(d, h), p, q) for w, d, h, p, q in T0]
    X = c.Data(T); c.Data.kind = KIND
    if clock == 'drop':
        for d, v in X.day.items():
            for w in v: v[w] = [(*i, not shaky(d, i[0])) for i in v[w]]
        c.Data.kind = dropped
    f = c.families(X); o = c.rule(X, 10000, 999, 1); print(f'\n===== clock {clock}')
    c.show(o); print('     largest family of whales A, cases within days', C.Counter(f(x[1]) for x in y.cases(X, 1, 14)).most_common(1)[0][1])
    print('     within days the condition "beyond own rate" with five other seeds, lower end:', ' '.join('%+.3f' % c.rule(X, 10000, 99, k)['days']['lift_ci'][0] for k in range(2, 7)))
    for w in b.WINS:
        r = y.cases(X, *b.WINS[w]); y.line(f'{w}, 97.5%', r, f, rng, 10000, .025); v, most, half = b.reading(r, f, RS[w], fs, 10000, rng)
        print(f"     rule of T-2799: {o[w]['verdict']} | less three quarters of the sperm whale points {100*most[0]:+.1f} to {100*most[1]:+.1f} | READING {v}")
        q = y.cases(X, *b.WINS[w], kind=b.mates(X)); y.line(f'{w}, own sighting against neighbours, 99%', q, f, rng, 10000, b.LEVEL); print('     TEST OF COMPANY', b.company(q, f, 10000, rng))
    y.line('days, in one sighting again, own sighting against neighbours, 99%', y.cases(X, 1, 14, kind=b.mates(X), keep=placed, seen=one), f, rng, 10000, .01)
    y.line('days, in one sighting again, own sighting against far, 95%', y.cases(X, 1, 14, kind=b.pick(X, True), keep=placed, seen=one), f, rng, 10000)
