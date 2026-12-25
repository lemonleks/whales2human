#!/usr/bin/env python3
"""Second count of the planned score, written from plan.md with plain loops and dictionaries, sharing no code with boats.py. Standard library only.
Many hours lie exactly on a cut between classes, and the plan does not say where they go. Both readings are printed; boats.py puts them in the lower class.

  python3 -I check.py Hourly_sums.xlsx
"""
import random, re, sys, zipfile
x = zipfile.ZipFile(sys.argv[1]).read('xl/worksheets/sheet1.xml').decode(); T = {}
for row in re.findall(r'<row .*?</row>', x, re.S):
    c = {a: float(v) for a, attr, v in re.findall(r'<c r="([A-E])\d+"([^>]*)><v>([^<]*)</v>', row) if 't="s"' not in attr}
    if len(c) == 5: T[round(c['A'] * 24)] = (c['B'], c['C'] + c['D'], c['E'])
whale = {t: v[0] for t, v in T.items()}; pos = sorted(v for v in whale.values() if v > 0)
def pct(p): k = (len(pos) - 1) * p; i = int(k); return pos[i] + (k - i) * (pos[min(i + 1, len(pos) - 1)] - pos[i])
t1, t2, med = pct(1 / 3), pct(2 / 3), pct(.5)
def over(v, cut): return v >= cut if UPPER else v > cut
def cls(t, d):
    a, b = whale[t - d], whale[t - 2 * d]
    return None if a <= 0 else (over(a, t1) + over(a, t2), 0 if b <= 0 else 1 + over(b, med))
near = range(-4, 5); full = {t for t in T if all(t + j in T for j in near)}
clean = {t for t in full if all(T[t + j][2] == 0 for j in near)}; free = {t for t in clean if all(T[t + j][1] == 0 for j in near)}
start = sorted(t for t in clean if T[t][1] > 0 and all(T[t - j][1] == 0 for j in range(1, 5)))
def run(d, quiet=False):
    out = []
    for t in start:
        k = cls(t, d); lags = [j for j in range(1, 5) if not quiet or T[t + d * j][1] == 0]
        if k is None or not lags: continue
        pool = [(day, u) for day in range(-30, 31) if abs(day) > 1 for u in (t + 24 * day - 1, t + 24 * day, t + 24 * day + 1) if u in free and cls(u, d)]
        for same in (lambda q: q == k, lambda q: q[0] == k[0]):
            use = [(day, u) for day, u in pool if same(cls(u, d))]
            if len({day for day, u in use}) >= 5: out.append((t // 168, sum(whale[t + d * j] for j in lags), sum(whale[u + d * j] for day, u in use for j in lags) / len(use))); break
    return out
def share(r): return 1 - sum(a[1] for a in r) / sum(a[2] for a in r)
for UPPER in (False, True):
    random.seed(1); print('hours on a cut go to the', 'upper' if UPPER else 'lower', 'class')
    for name, r in (('planned', run(1)), ('quiet hours', run(1, True)), ('mirror', run(-1))):
        wk = {}
        for w, o, e in r: wk.setdefault(w, []).append((w, o, e))
        b = sorted(share([z for w in random.choices(list(wk), k=len(wk)) for z in wk[w]]) for _ in range(4000)); print(f'{name}: starts {len(r)} of {len(start)}, weeks {len(wk)}, heard {sum(a[1] for a in r):.0f}, expected {sum(a[2] for a in r):.0f}, missing {share(r):+.4f} ({b[100]:+.3f} to {b[3899]:+.3f})')
