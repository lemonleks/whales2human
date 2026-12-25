#!/usr/bin/env python3
"""Second count, without the functions of visitors.py: sets of pieces instead of running sums. Written from plan.md, constants it lacks taken from the rule programs (notes in plan.md). Needs numpy only for the ranges.

  python3 -I check.py DATA
"""
import collections, csv, datetime as dt, os, sys
import numpy as np

DAY0 = dt.date(2013, 7, 1); H = 12


def table(f): return csv.DictReader(open(os.path.join(sys.argv[1], f), encoding='latin-1'))
def dayno(s): d, m, y = s.split('/'); return (dt.date(int(y), int(m), int(d)) - DAY0).days


days = {}
loud = set()
for sp in ('dolphin', 'porpoise'):
    for r in table(sp + '_presence_&_DPH12_CPOD_data_2013-2014.txt'):
        days.setdefault((sp, r['Location']), set()).add(dayno(r['Date']))
        if r['Year'] == '2014' and r['Impact'] == '1': loud.add(dayno(r['Date']))
recs = sorted({l for _, l in days}); on = {l: (days['dolphin', l] & days['porpoise', l]) - loud for l in recs}
heard = {(sp, l): set() for sp in ('dolphin', 'porpoise') for l in recs}
for sp in ('dolphin', 'porpoise'):
    for r in table(sp + '_encounter_durations_CPOD_data_2013-2014.txt'):
        d, hm = r['Date & Time'].split(); h, m = map(int, hm.split(':')); s = dayno(d) * 86400 + h * 3600 + m * 60; e = s + float(r['Durations'])
        for i in range(s // 300, int(e // 300) + 1):
            if i // 288 in on[r['Location']] and 72 <= i % 288 < 216: heard[sp, r['Location']].add(i)

ok = lambda l, a, b: a // 288 in on[l] and a % 288 >= 72 and (b - 1) // 288 == a // 288 and (b - 1) % 288 < 216
none = lambda l, a, b: not any(i in heard['dolphin', l] for i in range(a, b))
por = lambda l, a, b: sum(i in heard['porpoise', l] for i in range(a, b))


def groups(l, gap):
    out = []
    for i in sorted(heard['dolphin', l]):
        if out and i - out[-1][1] <= gap: out[-1][1] = i; out[-1][2] += 1
        else: out.append([i, i, 1])
    return out


def loss(rows, weeks=None):
    o = sum(r[1] for r in rows); e = sum(r[2] for r in rows); return 1 - o / e


def rng(rows):
    w = collections.defaultdict(lambda: [0, 0])
    for r in rows: w[r[0]][0] += r[1]; w[r[0]][1] += r[2]
    g = np.array(list(w.values())); x = np.random.default_rng(5).multinomial(len(g), np.full(len(g), 1 / len(g)), 4000) @ g; return np.percentile(1 - x[:, 0] / x[:, 1], [2.5, 97.5])


def tide(k): r = (k / 12) % 12.4206012; return min(r, 12.4206012 - r)


shifts = [288 * j + s for j in range(-60, 61) if abs(j) > 1 for s in range(-12, 13, 2) if tide(288 * j + s) <= 1]
R = collections.defaultdict(list)
for l in recs:
    for a, b, _ in groups(l, 36):
        if not (ok(l, a - 36, a + 1) and none(l, a - 36, a)): continue
        w = b - a
        for name, x, y in (('3 h before', -36, 0), ('1 h before', -12, 0), ('+1 h', 0, 12), ('+2 h', 12, 24)):
            t0, t1 = (a + x, a + y) if y <= 0 else (b + 1 + x, b + 1 + y); end = 0 if y <= 0 else w + 1 + y
            if y > 0 and not (ok(l, b, b + 1 + y) and none(l, b + 1, b + 1 + y)): continue
            v = []; ds = set()
            for k in shifts:
                c = a + k; stop = c + max(end, w + 1)
                if c - 36 < 0 or not ok(l, c - 36, stop) or not none(l, c - 36, stop): continue
                v.append(por(l, t0 + k, t1 + k)); ds.add((c - a + 144) // 288)
            if len(ds) >= 5: R[name].append((a // 2016, por(l, t0, t1), sum(v) / len(v)))
for n, r in R.items(): q = rng(r); print(f'own curve, {n}: arrivals {len(r)}, heard {sum(x[1] for x in r)}, expected {sum(x[2] for x in r):.1f}, missing {loss(r):+.3f} ({q[0]:+.3f} to {q[1]:+.3f})')


def share(l, a, b):
    """share of the pieces a..b-1 with porpoises; None if fewer than 3/4 are recorded"""
    n = sum(1 for i in range(a, b) if i // 288 in on[l] and 72 <= i % 288 < 216); return None if n < .75 * (b - a) else por(l, a, b) / n


def cls(x): return 0 if x <= 0 else 1 if x <= .5 else 2


def state(l, a, back):
    p, q = (share(l, a - 12, a), share(l, a - 24, a - 12)) if not back else (share(l, a + 1, a + 13), share(l, a + 13, a + 25)); return None if p is None or q is None else (cls(p), cls(q))


def rule(gap, end, near, back=False):
    """T-2752 (gap 36, end 27, near 12) and T-2769 (gap 15, end 15, near 24). back: the mirror"""
    out = []; why = collections.Counter()
    for l in recs:
        for a, b, n in groups(l, gap):
            if n < 2 or b - a >= 72: continue
            w = b - a; first, last = (a, b) if not back else (b, a); st = state(l, first, back); s0, s1 = (last + 4, last + 1 + end) if not back else (last - end, last - 3)
            def y(k):
                n_ = [i for i in range(s0 + k, s1 + k) if i // 288 in on[l] and 72 <= i % 288 < 216 and (gap == 36 or i not in heard['dolphin', l])]
                return None if len(n_) < (.75 if gap == 36 else .5) * (s1 - s0) else sum(i in heard['porpoise', l] for i in n_) / len(n_)
            o = y(0)
            if st is None or o is None: why['not recorded'] += 1; continue
            if st == (0, 0): why['none before'] += 1; continue
            c = []
            for j in range(-30, 31):
                if abs(j) < 2: continue
                for s in range(-near, near + 1, 2):
                    k = 288 * j + s
                    if a + k < 30 or not ok(l, a + k - gap, b + k + gap + 1) or not none(l, a + k - gap, b + k + gap + 1): continue
                    t = state(l, first + k, back); e = y(k)
                    if t is None or e is None or t == (0, 0): continue
                    c.append((j, t, e))
            for same in (lambda t: t == st, lambda t: t[0] == st[0]):
                z = [x for x in c if same(x[1])]
                if len({x[0] for x in z}) >= 5: out.append((a // 2016, o, sum(x[2] for x in z) / len(z))); break
            else: why['few days'] += 1
    return out, why


for name, arg in (('T-2752', (36, 27, 12)), ('T-2769', (15, 15, 24))):
    for back in (False, True):
        r, why = rule(*arg, back); q = rng(r); print(f'{name}{", mirror" if back else ""}: scored {len(r)}, missing {loss(r):+.3f} ({q[0]:+.3f} to {q[1]:+.3f}, not widened), left out {dict(why)}')
