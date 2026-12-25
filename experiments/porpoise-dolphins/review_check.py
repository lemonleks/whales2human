#!/usr/bin/env python3
"""Reviewing agent's own count for T-2822. Shares no code with visitors.py, after.py, mix.py or check.py. The rules are written again from plan.md and, where the plan
gives no number (width of the time of day, classes, how much must be recorded), from the texts and constants of the four rules. Needs numpy.

  python3 -I review_check.py DATA
"""
import csv, datetime as dt, math, os, sys
import numpy as np

START = dt.datetime(2013, 7, 1); DAYS = 488; T = DAYS * 288; TIDE = 12.4206012; HRS = DAYS * 24; HALF = HRS // 2


def rows(f): return csv.DictReader(open(os.path.join(sys.argv[1], f), encoding='latin-1'))


def load(leave='impact'):
    days, bad, raw = {}, set(), {}
    for sp in ('dolphin', 'porpoise'):
        for r in rows(sp + '_presence_&_DPH12_CPOD_data_2013-2014.txt'):
            k = (dt.datetime.strptime(r['Date'], '%d/%m/%Y') - START).days; days.setdefault(r['Location'], {}).setdefault(sp, set()).add(k)
            if r['Year'] == '2014' and (leave != 'none' and r['Impact'] == '1' or leave == 'all' and r['Vibration'] == '1'): bad.add(k)
        for r in rows(sp + '_encounter_durations_CPOD_data_2013-2014.txt'):
            s = (dt.datetime.strptime(r['Date & Time'], '%d/%m/%Y %H:%M') - START).total_seconds(); raw.setdefault((sp, r['Location']), []).append((s, s + float(r['Durations'])))
    A = {}
    for l, z in days.items():
        rec = np.zeros(T, bool); p, d = np.zeros(T, bool), np.zeros(T, bool)
        for k in (z['dolphin'] & z['porpoise']) - bad: rec[k * 288 + 72:k * 288 + 216] = True
        for x, sp in ((p, 'porpoise'), (d, 'dolphin')):
            for s, e in raw.get((sp, l), []): x[int(s // 300):int(e // 300) + 1] = True
        A[l] = (rec, p & rec, d & rec)
    return A, raw


def groups(d, gap):
    out = []
    for i in np.flatnonzero(d).tolist():
        if out and i - out[-1][1] <= gap: out[-1][1] = i; out[-1][2] += 1
        else: out.append([i, i, 1])
    return out


def total(x): return np.concatenate([[0], np.cumsum(x)])


# every rule returns lists of (week, recorder, part, heard, expected) forward and mirror
def five_minutes(A, gap, end, wide, clean):
    """T-2752: gap 36, end 27, wide 12. T-2769: gap 15, end 15, wide 24, pieces with dolphins not scored"""
    F, B = [], []
    shifts = np.array([288 * j + s for j in range(-30, 31) if abs(j) >= 2 for s in range(-wide, wide + 1, 2)])
    for l, (rec, p, d) in A.items():
        v = [(a, b) for a, b, n in groups(d, gap) if n >= 2 and b - a < 72]
        for out, flip in ((F, False), (B, True)):
            R, P, D = (x[::-1] if flip else x for x in (rec, p, d)); r, h, q = total(R), total(P & R), total(D); g = R & ~D if clean else R; gn, gh = total(g), total(P & g)
            def cls(k, lo, hi):
                n = r[k + hi] - r[k + lo]; s = (h[k + hi] - h[k + lo]) / max(n, 1); return None if n < 9 else 0 if s <= 0 else 1 if s <= .5 else 2
            def st(k): return cls(k, -12, 0), cls(k, -24, -12)
            def share(k): n = gn[k + 1 + end] - gn[k + 4]; return None if n < (.5 if clean else .75) * (end - 3) else (gh[k + 1 + end] - gh[k + 4]) / n
            for a, b in v:
                if flip: a, b = T - 1 - b, T - 1 - a
                s, o = st(a), share(b)
                if None in s or o is None or s == (0, 0): continue
                C = []
                for k in shifts:
                    i, j = a + k, b + k
                    if i < 60 or j > T - 60 or r[j + gap + 1] - r[i - gap] < j - i + 2 * gap + 1 or q[j + gap + 1] - q[i - gap]: continue
                    u, e = st(i), share(j)
                    if None in u or e is None or u == (0, 0): continue
                    C.append(((k + 144) // 288, u, e))
                for same in (lambda u: u == s, lambda u: u[0] == s[0]):
                    z = [c for c in C if same(c[1])]
                    if len({c[0] for c in z}) >= 5: x = T - 1 - b if flip else a; out.append((x // 2016, l, x > T // 2, o, sum(c[2] for c in z) / len(z))); break
    return F, B


def hours(A):
    return {l: (np.where(rec.reshape(-1, 12).all(1), p.reshape(-1, 12).mean(1), np.nan), d.reshape(-1, 12).any(1)) for l, (rec, p, d) in A.items()}


def t2672(A, strict=False):
    """strict: comparison hours as plan.md says it for all rules (2 to 30 days away, on at least 5 days). Else as the committed program does it (more than 24 h away, 5 hours, then 60 days)"""
    F, B = [], []
    for l, (s, dol) in hours(A).items():
        near = total(dol); c3 = lambda x: 0 if x <= 0 else 1 if x <= .5 else 2
        for a, b, _ in groups(A[l][2], 36):
            for out, r, d in ((F, a // 12, 1), (B, b // 12, -1)):
                def st(h):
                    x = [s[h - d * k] for k in (1, 2, 3)]; return None if np.isnan(x).any() else (c3(x[0]), c3((x[1] + x[2]) / 2))
                u = st(r)
                if u is None or u == (0, 0): continue
                L = [k for k in range(1, 7) if not dol[r + d * k]][:3]; L = [k for k in L if not np.isnan(s[r + d * k])]
                if not L: continue
                for span in ((30,) if strict else (30, 60)):
                    C = []
                    for h in range(max(10, r - 24 * span - 2), min(HRS - 10, r + 24 * span + 3)):
                        if min((h - r) % 24, (r - h) % 24) > 2 or abs(h - r) <= 24 or strict and (abs(h - r) < 46 or abs(h - r) > 24 * 30 + 2): continue
                        lo, hi = (h - 3, h + 6) if d > 0 else (h - 6, h + 3)
                        if near[hi + 1] - near[lo] or st(h) != u: continue
                        e = np.mean([s[h + d * k] for k in L])
                        if e == e: C.append(((h - r + 12) // 24, e))
                    if (len({c[0] for c in C}) if strict else len(C)) >= 5: out.append((a // 12 // 168, l, a // 12 > HALF, np.mean([s[r + d * k] for k in L]), np.mean([c[1] for c in C]))); break
    return F, B


def t2757(A):
    """first hour with dolphins after 2 recorded hours without; the 2 clock hours after it, dolphins there or not. Third list: only those of the 2 hours without dolphins"""
    H = hours(A); x = np.concatenate([s for s, _ in H.values()]); x = x[x > 0]; c1, c2 = np.percentile(x, [100 / 3, 200 / 3]), np.percentile(x, 50); F, B, Q = [], [], []
    for l, (s, dol) in H.items():
        def st(h, d):
            a, b = s[h - d], s[h - 2 * d]
            if np.isnan(a + b): return None
            return (0, 0) if a <= 0 else (1 + int(a > c1[0]) + int(a > c1[1]), 0 if b <= 0 else 1 + int(b > c2))
        full = lambda h: not np.isnan(s[h - 2:h + 3]).any()
        for r in range(3, HRS - 3):
            if not dol[r] or not full(r) or dol[r - 2:r].any(): continue
            for d in (1, -1):
                u = st(r, d)
                if u is None or u[0] == 0: continue
                C = [(j, st(h, d), s[h + d], s[h + 2 * d]) for j in range(-30, 31) if abs(j) >= 2 for h in (r + 24 * j - 1, r + 24 * j, r + 24 * j + 1) if 3 <= h < HRS - 3 and full(h) and not dol[h - 2:h + 3].any()]
                for same in (lambda z: z == u, lambda z: z[0] == u[0]):
                    z = [c for c in C if same(c[1])]
                    if len({c[0] for c in z}) >= 5:
                        e1, e2 = (np.mean([c[i] for c in z]) * 60 for i in (2, 3)); o1, o2 = s[r + d] * 60, s[r + 2 * d] * 60; key = (r // 168, l, r // 24 // 31); (F if d > 0 else B).append(key + (o1 + o2, e1 + e2, r))
                        k = [not dol[r + 1], not dol[r + 2]]
                        if d > 0 and any(k): Q.append(key + (o1 * k[0] + o2 * k[1], e1 * k[0] + e2 * k[1]))
                        break
    return F, B, Q


def miss(R): e = sum(x[4] for x in R); return 1 - sum(x[3] for x in R) / e if e > 0 else float('nan')


PART = {'T-2752': lambda x: (x[1], x[2]), 'T-2769': lambda x: (x[1], x[2]), 'T-2672': lambda x: (x[1], x[2]), 'T-2757': lambda x: x[2]}
NEED = {'T-2752': (.10, .05, 1), 'T-2769': (.10, .05, 1.25), 'T-2672': (.15, .10, 1), 'T-2757': (.08, .04, 1)}


def weekly(F, B, keys):
    g = np.zeros((len(keys), 4)); at = {k: i for i, k in enumerate(keys)}
    for R, c in ((F, 0), (B, 2)):
        for x in R: g[at[x[0]], c] += x[3]; g[at[x[0]], c + 1] += x[4]
    return g


def judge(name, F, B, rng, n=4000):
    keys = sorted({x[0] for x in F + B}); g = weekly(F, B, keys); w = rng.multinomial(len(g), np.full(len(g), 1 / len(g)), n) @ g; size, rest, wide = NEED[name]; L, M = miss(F), miss(B)
    with np.errstate(all='ignore'): f, b = L + wide * (1 - w[:, 0] / w[:, 1] - L), M + wide * (1 - w[:, 2] / w[:, 3] - M)
    lo, hi = np.nanpercentile(f, [2.5, 97.5]); over = np.nanpercentile(f - b, 5); parts = {PART[name](x) for x in F}; less = min(miss([x for x in F if PART[name](x) != k]) for k in parts); base = lo > 0 and L >= size and less >= rest
    return dict(loss=base and over > 0, mirror_only=base and over <= 0, L=L, lo=lo, hi=hi, M=M, over=over, less=less)


def tell(name, F, B): v = judge(name, F, B, np.random.default_rng(77)); return f'{"LOSS" if v["loss"] else "not a loss" + (", stopped by the mirror alone" if v["mirror_only"] else "")}. scored {len(F)}, mirror {len(B)}, missing {v["L"]:+.3f} ({v["lo"]:+.3f} to {v["hi"]:+.3f}), mirror {v["M"]:+.3f}, 5% point of the difference {v["over"]:+.3f}, smallest without one part {v["less"]:+.3f}'


def allrules(A): return {'T-2752': five_minutes(A, 36, 27, 12, False), 'T-2769': five_minutes(A, 15, 15, 24, True), 'T-2672': t2672(A), 'T-2757': t2757(A)[:2]}


def curve(A):
    """every arrival. Returns per arrival: week, then heard and expected for: 3 h before, last hour before, 2 h after, and at the days earlier and later the same 3 h and the same last hour"""
    k0 = np.array([288 * j + s for j in range(-60, 61) if abs(j) >= 2 for s in range(-12, 13, 2) if min(x := (24 * j + s / 12) % TIDE, TIDE - x) <= 1]); out = []
    for l, (rec, p, d) in A.items():
        bad = total(~rec | d); P = total(p)
        for a, b, _ in groups(d, 36):
            if a < 80 or bad[a] - bad[a - 36]: continue
            w = b - a; i = a + k0; i = i[(i > 80) & (i + w + 90 < T)]; row = [a // 2016]; pre = i[bad[i + w + 1] - bad[i - 36] == 0]; ok = len({(z - a + 144) // 288 for z in pre.tolist()}) >= 5
            m = lambda j, x, y: (P[j + y] - P[j + x]).mean()
            for x in (36, 12): row += [P[a] - P[a - x], m(pre, -x, 0)] if ok else [0, 0]
            for x in (0, 12):
                e = b + 1 + x + 12; j = i[bad[i + w + 1 + x + 12] - bad[i - 36] == 0]; good = bad[e] - bad[b + 1] == 0 and len({(z - a + 144) // 288 for z in j.tolist()}) >= 5; row += [P[e] - P[e - 12], m(j, w + 1 + x, w + 13 + x)] if good else [0, 0]
            for x in (36, 12):
                o = [0, 0]
                for z in (a - 288, a + 288):
                    if ok and 300 < z < T - 300 and bad[z] - bad[z - 36] == 0: o[0] += P[z] - P[z - x]; o[1] += m(pre, -x, 0)
                row += o
            if ok or any(row[1:]): out.append(row)
    G = np.array(out, float); keys = np.unique(G[:, 0]); g = np.array([G[G[:, 0] == k, 1:].sum(0) for k in keys]); w = np.random.default_rng(77).multinomial(len(g), np.full(len(g), 1 / len(g)), 4000) @ g; f = lambda z, c: 1 - z[..., [2 * i for i in c]].sum(-1) / z[..., [2 * i + 1 for i in c]].sum(-1); s = g.sum(0); print('own curve, arrivals', len(G))
    for n, a, b in (('3 h before', (0,), None), ('last hour before', (1,), None), ('2 h after', (2, 3), None), ('same 3 h a day away', (4,), None), ('same last hour a day away', (5,), None), ('3 h before minus same 3 h a day away', (0,), (4,)), ('last hour minus the 3 h a day away (as on the page)', (1,), (4,)), ('last hour minus the same last hour a day away', (1,), (5,))):
        x, y = f(s, a) - (f(s, b) if b else 0), f(w, a) - (f(w, b) if b else 0); q = np.percentile(y, [2.5, 97.5]); print(f'  {n}: {x:+.3f} ({q[0]:+.3f} to {q[1]:+.3f})')


if __name__ == '__main__':
    A, raw = load(); print('recorders', len(A), 'recorder days', sum(int(r.sum()) for r, _, _ in A.values()) // 144); print('1. The four rules, counted again'); R = allrules(A)
    for n, (F, B) in R.items(): print(f'  {n}: {tell(n, F, B)}', flush=True)
    print('  T-2672 with the comparison hours of the plan text (2 to 30 days, 5 days):', tell('T-2672', *t2672(A, True)))
    F, B, Q = t2757(A); print('  T-2757, only the scored hours WITHOUT dolphins:', tell('T-2757', Q, B)); H = hours(A)
    again = lambda x: H[x[1]][1][x[5] + 1] or H[x[1]][1][x[5] + 2]
    for n, z in (('dolphins heard in at least one of the two scored hours', [x for x in F if again(x)]), ('no dolphins in either scored hour', [x for x in F if not again(x)])):
        keys = sorted({x[0] for x in z}); g = weekly(z, [], keys); w = np.random.default_rng(77).multinomial(len(g), np.full(len(g), 1 / len(g)), 4000) @ g; q = np.percentile(1 - w[:, 0] / w[:, 1], [2.5, 97.5]); print(f'    T-2757, {n}: visits {len(z)}, missing {miss(z):+.3f} ({q[0]:+.3f} to {q[1]:+.3f})')
    print('2. Own curve'); curve(A)
    print('3. How often would a sea like this one give "loss"? Weeks drawn with return from the real table (1000 times), then the whole rule')
    for n, (F, B) in R.items():
        rng = np.random.default_rng(5); keys = sorted({x[0] for x in F + B}); byF = {k: [x for x in F if x[0] == k] for k in keys}; byB = {k: [x for x in B if x[0] == k] for k in keys}; o = []
        for _ in range(1000):
            pick = rng.integers(0, len(keys), len(keys)); f = [(i,) + x[1:] for i, j in enumerate(pick) for x in byF[keys[j]]]; b = [(i,) + x[1:] for i, j in enumerate(pick) for x in byB[keys[j]]]; o.append(judge(n, f, b, rng, 400))
        print(f'  {n}: loss {np.mean([v["loss"] for v in o]):.2f}, stopped by the mirror alone {np.mean([v["mirror_only"] for v in o]):.2f}', flush=True)
    print('4. The same rules with other days left out')
    for lv, t in (('none', 'all days'), ('all', 'without all days with pile driving in 2014')):
        for n, (F, B) in allrules(load(lv)[0]).items(): print(f'  {t}, {n}: {tell(n, F, B)}', flush=True)
    print('5. Without recorders 1, 117 and 124, whose encounters overlap')
    for n, (F, B) in allrules({l: v for l, v in A.items() if l not in ('1', '117', '124')}).items(): print(f'  {n}: {tell(n, F, B)}', flush=True)
    print('6. Porpoise pieces within 15 min BEFORE a dolphin piece struck out, those after left (after.py strikes both sides, so it sets porpoises to "none" inside the scored hours of T-2672 and T-2757)')
    for side in ('before', 'both'):
        A2 = {}
        for l, (rec, p, d) in A.items():
            z = d.copy()
            for k in (1, 2, 3):
                z[:-k] |= d[k:]
                if side == 'both': z[k:] |= d[:-k]
            A2[l] = (rec, p & ~z if side == 'both' else p & ~(z & ~d), d)
        for n, x in (('T-2672', t2672(A2)), ('T-2757', t2757(A2)[:2])): print(f'  struck {side}, {n}: {tell(n, *x)}', flush=True)
    print('7. Do the two species ever overlap in time in the table? Porpoise encounters that overlap a dolphin encounter of the same recorder, and the same with the porpoise table moved by 2 to 30 days')
    hit = {}
    for l in A:
        D = np.array(sorted(raw.get(('dolphin', l), []))); P_ = np.array(raw.get(('porpoise', l), [])); rec = A[l][0]
        if not len(D) or not len(P_): continue
        for j in [0] + [k for k in range(-30, 31) if abs(k) >= 2]:
            s = P_ + 86400 * j; g = np.array([0 <= x < T * 300 and rec[int(x // 300)] for x in s[:, 0]]); s = s[g]; h = sum(bool(((D[:, 0] <= e) & (D[:, 1] >= x)).any()) for x, e in s); y = hit.setdefault(j, [0, 0]); y[0] += h; y[1] += len(s)
    m = [hit[j][0] / hit[j][1] for j in hit if j]; print(f'  real {hit[0][0]} of {hit[0][1]} ({hit[0][0] / hit[0][1]:.3f}); moved {np.mean(m):.3f} ({min(m):.3f} to {max(m):.3f})')
