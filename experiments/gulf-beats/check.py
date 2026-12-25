#!/usr/bin/env python3
"""Works out the marks and every count of the page again, from the three tables. Standard library only: python3 -I check.py"""
import csv, os
H = os.path.dirname(os.path.abspath(__file__)); read = lambda n: list(csv.DictReader(open(os.path.join(H, n))))


def top(v, q=.99):
    """the 99% point, with straight lines between the sorted scores"""
    v = sorted(v); i = q * (len(v) - 1); k = int(i); return v[k] + (i - k) * (v[min(k + 1, len(v) - 1)] - v[k])


R, C, W = read('beats.csv'), read('chance.csv'), read('halves.csv'); mark = {}
assert {(r['file'], r['band']) for r in R} == {(r['file'], r['band']) for r in C}
for b in ('high', 'low'):
    v = [float(r[k]) for r in C if r['band'] == b for k in ('first_copy', 'second_copy')]; mark[b] = top(v)
    print(f"{b}: {len(v)} stretched copies, mark {mark[b]:.2f}, {sum(x > mark[b] for x in v)} of them above it; expected in 240 recordings by chance {240 * .01:.1f}")
for r in R:
    s, p = float(r['score']), float(r['period_s'])
    assert r['verdict'] == ('no' if s <= mark[r['band']] else 'open' if r['band'] == 'high' and .4 <= p <= 1.3 and s < 20 else 'beat'), r
over = [r for r in R if r['verdict'] != 'no']; sure = [r for r in over if r['verdict'] == 'beat']; few = [r for r in over if .4 <= float(r['period_s']) <= .8]
print('recordings', len({r['file'] for r in R}), '| deployments', len({r['deployment'] for r in R}))
print('beats over the mark', len(over), {b: sum(r['band'] == b for r in over) for b in mark}, '| in recordings', len({r['file'] for r in over}))
print('without the open ones', len(sure), {b: sum(r['band'] == b for r in sure) for b in mark}, '| in recordings', len({r['file'] for r in sure}))
hi = [r for r in over if r['band'] == 'high' and .4 <= float(r['period_s']) <= 1.3]
print('high beats of .4 to 1.3 s', len(hi), 'open', sum(r['verdict'] == 'open' for r in hi), '| beats of .4 to .8 s', len(few), 'open', sum(r['verdict'] == 'open' for r in few))
print('every ten seconds', sum(abs(float(r['period_s']) - 10) < .05 for r in over), '| halves given for', len(W), 'beats')
assert {(r['file'], r['band'], r['verdict']) for r in W} == {(r['file'], r['band'], r['verdict']) for r in over}
