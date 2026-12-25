#!/usr/bin/env python3
"""A second count that shares no code with notice.py or the five rules. Standard library only.  python3 -I check.py DATA
Written from plan.md and the plans of T-478 and T-2706: the loss within 12 km, the common clock, T-478's sum, and T-2706's scored approaches in both directions."""
import sys
from collections import defaultdict

D = defaultdict(list)
with open(sys.argv[1]) as f:
    next(f)
    for line in f: w, b, a, d, l = line.split(); D[w].append((int(b), int(a), None if d == 'NA' else float(d), int(l)))
DAY = 86400; O = E = 0; near_h = 0; rate_o = rate_e = 0.; episodes = 0; clock = {}
for w, R in D.items():
    size = len(R); last = None; km = []; nxt = [10 ** 9] * size; prv = [10 ** 9] * size
    for b, a, d, l in R: last = d if d is not None else last if l else None; km.append(last / 1000 if l else None)
    c = 10 ** 9
    for i in range(size): c = 0 if R[i][3] else c + 1; prv[i] = c
    c = 10 ** 9
    for i in range(size - 1, -1, -1): c = 0 if R[i][3] else c + 1; nxt[i] = c
    far = [i for i in range(DAY, size) if prv[i] > 7200 and nxt[i] > 7200]; base = sum(R[i][0] for i in far) / len(far)
    near = [i for i in range(DAY, size) if km[i] is not None and km[i] <= 12]; o = sum(R[i][0] for i in near); O += o; E += base * len(near); near_h += len(near) / 3600
    guns = [i for i in range(1, size) if R[i][1] and not R[i - 1][1]]; ends = [next((j for j in range(i, size) if not R[j][1]), size) for i in guns]
    clock[w] = next(i for i, e in zip(guns, ends) if abs(e - i - 13.7 * 3600) < 600); clock[w, 'all'] = [i - clock[w] for i in guns]
    # T-478, on minutes of the common clock (7,200 s before the record of Asgeir begins is minute 0)
    shift = clock['Asgeir'] - clock[w] + 7200; first = (shift + DAY + 59) // 60; stop = (shift + size) // 60; M = {}
    for m in range(first, stop):
        r = range(m * 60 - shift, m * 60 - shift + 60); M[m] = (any(R[i][0] for i in r), any(km[i] is not None and km[i] <= 12 for i in r), any(R[i][3] for i in r))
    seen = next(m for m in M if M[m][2]); ref = {0: [0, 0], 1: [0, 0], 2: [0, 0]}; cls = lambda m: min(2, sum(M[j][0] for j in range(m - 5, m)))
    for m in range(first + 5, seen): z = ref[cls(m)]; z[0] += 1; z[1] += M[m][0]
    m = first
    while m < stop:
        if not M[m][1]: m += 1; continue
        e = m
        while e < stop and M[e][1]: e += 1
        q = ref[cls(m)] if m >= first + 5 else [0, 0]; episodes += 1
        if q[0] >= 20: rate_o += sum(M[j][0] for j in range(m, e)); rate_e += (e - m) * (q[1] + 1) / (q[0] + 2)
        else: print('  T-478 leaves out an event of', w)
        m = e


def quantile(v, p): v = sorted(v); x = (len(v) - 1) * p; i = int(x); return v[i] + (v[min(i + 1, len(v) - 1)] - v[i]) * (x - i)


sums = {1: [0., 0., 0], -1: [0., 0., 0]}
for w, R in D.items():
    shift = clock['Asgeir'] - clock[w] + 7200; B = {}
    for k in range(-(-(shift + DAY) // 300), (shift + len(R)) // 300): B[k] = sum(R[i][0] for i in range(k * 300 - shift, k * 300 - shift + 300))
    top = quantile([v for v in B.values() if v], .95); B = {k: min(v, top) for k, v in B.items()}; mids = []; i = 0
    while i < len(R):
        if not R[i][3]: i += 1; continue
        j = i
        while j < len(R) and R[j][3]: j += 1
        d, c = min((R[x][2], x) for x in range(i, j) if R[x][2] is not None)
        if d <= 12000: mids.append((c + shift) // 300)
        i = j
    def mean(r, d, a, b): v = [B[r + d * j] for j in range(a, b) if r + d * j in B]; return sum(v) / len(v) if len(v) >= .75 * (b - a) else None
    every = range(0, 204 * 12); hours = [h for h in (mean(r, 1, 0, 12) for r in every) if h]; third = [quantile(hours, 1 / 3), quantile(hours, 2 / 3)]; half = quantile(hours, .5)
    def state(r, d):
        p, q = mean(r, -d, 9, 21), mean(r, -d, 21, 33)
        if p is None or q is None: return None
        return (0, 0) if p == 0 else (1 + sum(p > x for x in third), 0 if q == 0 else 1 + (q > half))
    for d in (1, -1):
        for r in mids:
            s, o = state(r, d), mean(r, d, 9, 21)
            if s is None or o is None or s[0] == 0: continue
            like = [r + 288 * day + e for day in range(-8, 9) if day for e in range(-12, 13, 2)]; like = [k for k in like if all(abs(k - m) > 24 for m in mids) and state(k, d) and mean(k, d, 9, 21) is not None]
            for same in (lambda k: state(k, d) == s, lambda k: state(k, d)[0] == s[0]):
                z = [k for k in like if same(k)]
                if len({(k - r + 144) // 288 for k in z}) >= 2: sums[d][0] += o; sums[d][1] += sum(mean(k, d, 9, 21) for k in z) / len(z); sums[d][2] += 1; break
for d, (o, e, k) in sums.items(): print(f'T-2706 {"after the closest point" if d > 0 else "mirror"}: {k} approaches scored, missing {1 - o / e:.3f}')
print(f'within 12 km: {O} buzzes in {near_h:.1f} h, {E:.0f} expected, missing {1 - O / E:.3f}')
print(f'T-478: {episodes} events, {rate_o:.0f} buzz minutes, {rate_e:.1f} expected, missing {1 - rate_o / rate_e:.3f}')
for w in D: print(w, 'starts of firing shared with Asgeir to the second:', len(set(clock[w, 'all']) & set(clock['Asgeir', 'all'])), 'with Nemo:', len(set(clock[w, 'all']) & set(clock['Nemo', 'all'])), 'of', len(clock[w, 'all']))
