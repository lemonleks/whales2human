"""Reviewer's attacks on T-2757, chosen after reading the result. Uses second_check.py only. python3 -I second_attack.py Hourly_sums.xlsx"""
import os, random, sys
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'second_check.py')
exec(compile(open(P).read().rsplit("\nif __name__", 1)[0], P, 'exec'))
A = [x for t in starts if (x := rowof(t))]; M = [x for t in starts if (x := rowof(t, -1))]
keep = week
print('1. Does the way of drawing matter? Starts share comparison hours over 30 days, so weeks are not fully apart')
for n, f in (('single starts', lambda t: t), ('weeks', keep), ('two weeks', lambda t: t // 336), ('30 days', lambda t: t // 720), ('calendar months', month)):
    week = f; b = boot(A); print(f'  {n}: {len({f(r[0]) for r in A})} blocks, {q(b, .025):+.3f} to {q(b, .975):+.3f}')
week = keep
print('2. Does one date carry it? Missing share without any one')
for n, f in (('start', lambda t: t), ('week', week), ('month', month)):
    v = sorted((share([r for r in A if f(r[0]) != k]), str(k)) for k in {f(r[0]) for r in A}); print(f'  {n}: {v[0][0]:+.3f} to {v[-1][0]:+.3f}')
print('3. Each start weighs the same: mean of heard minus expected over mean expected is the planned score; median heard and expected minutes per start', q([r[1] for r in A], .5), round(q([r[2] for r in A], .5), 1), '; starts with no whale minute in +1 to +4:', sum(r[1] == 0 for r in A))
print('4. Expected share of silent four-hour windows, from the comparison hours of each start')
def silent(t):
    p = [u for d in range(2, 31) for g in (-1, 1) for o in (-1, 0, 1) if (u := t + g * 24 * d + o) in free and thirds(whale[u - 1]) == thirds(whale[t - 1]) and halves(whale[u - 2]) == halves(whale[t - 2])]
    return sum(all(whale[u + k] == 0 for k in (1, 2, 3, 4)) for u in p) / len(p) if p else None
s = [x for r in A if (x := silent(r[0])) is not None]; print(f'  expected {sum(s):.1f} of {len(s)}')
print('5. First half and second half, and the two seasons')
for n, f in (('deployment 1', lambda t: date(t) < datetime(2019, 10, 23)), ('deployment 2', lambda t: date(t) >= datetime(2019, 10, 23)), ('July to December', lambda t: date(t).month >= 7), ('January to June', lambda t: date(t).month < 7)): line('  ' + n, [r for r in A if f(r[0])])
print('6. Boats that pass and boats that stay (hours +1 to +4 with boat sound)')
for n, f in (('none of the four hours', lambda k: k == 0), ('1 to 3', lambda k: 0 < k < 4), ('all four', lambda k: k == 4)): line('  ' + n, [r for r in A if f(sum(boat[r[0] + j] for j in (1, 2, 3, 4)))])
print('7. The rest of the planned table: hours +1 to +4 in which the boat IS still heard (planned minus quiet hours)')
def rowp(t, pat, pick):
    u = [k for k in (1, 2, 3, 4) if pat[k] == pick]; return rowof(t, use=u) if u else None
pats = {t: [boat[t + k] for k in range(5)] for t in starts}
L = [x for t in starts if (x := rowp(t, pats[t], True))]; G = [x for t in starts if (x := rowp(t, pats[t], False))]
line('  boat still heard', L); line('  boat no longer heard', G)
d = boot(L, other=G); print(f'  difference {share(L) - share(G):+.3f} ({q(d, .025):+.3f} to {q(d, .975):+.3f})')
allf = [r for r in A if all(pats[r[0]])]
rng = random.Random(3); N = 400; sl, sd, sa, big = [], [], [], []
for _ in range(N):
    B = []
    for t in starts:
        for _ in range(200):
            k = t + 24 * rng.randint(1, 40) * rng.choice((-1, 1))
            if k in free: B.append((k, pats[t])); break
    l = [x for k, p in B if (x := rowp(k, p, True))]; g = [x for k, p in B if (x := rowp(k, p, False))]
    a = [x for k, p in B if all(p) and (x := rowof(k))]
    sl.append(share(l)); sd.append(share(l) - share(g)); sa.append(share(a))
r = lambda v, x: f'{x:+.3f} or more in {sum(y >= x for y in v) / N:.3f} of {N} (mean {sum(v) / N:+.3f})'
print('  made-up starts with nothing planted, same patterns of boat sound:')
print('   still heard:', r(sl, share(L))); print('   still heard minus no longer heard:', r(sd, share(L) - share(G))); print('   all four hours with boat sound:', r(sa, share(allf)))
print('8. The same split with only echosounder, only engine, in the hours still heard')
for n, f in (('echosounder in the hour', lambda j: echo[j]), ('engine only in the hour', lambda j: boat[j] and not echo[j])):
    line('  ' + n, [x for t in starts if (u := [k for k in (1, 2, 3, 4) if f(t + k)]) and (x := rowof(t, use=u))])
print('9. The plan does not say whether each comparison hour or each comparison day counts the same. Each day the same:')
def byday(t):
    a, b = whale[t - 1], whale[t - 2]
    if a == 0: return None
    pool = [(g * d, u) for d in range(2, 31) for g in (-1, 1) for o in (-1, 0, 1) if (u := t + g * 24 * d + o) in free and thirds(whale[u - 1]) == thirds(a)]
    both = [x for x in pool if halves(whale[x[1] - 2]) == halves(b)]; p = both if len({x[0] for x in both}) >= 5 else pool; D = {}
    for k, u in p: D.setdefault(k, []).append(sum(whale[u + j] for j in (1, 2, 3, 4)))
    return (t, sum(whale[t + j] for j in (1, 2, 3, 4)), sum(sum(v) / len(v) for v in D.values()) / len(D)) if len(D) >= 5 else None
line('  planned', [x for t in starts if (x := byday(t))])
