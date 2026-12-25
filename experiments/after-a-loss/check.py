"""Second reader's check of plan.md, written from its text before opening loss.py or any score.
python3 -I check.py PHOTOS.xlsx report.txt        (standard library only)"""
import re, sys, math, zipfile, itertools, datetime as D, xml.etree.ElementTree as ET
from collections import defaultdict as dd

NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
MOVERS = {'CR116', 'CR154', 'CR207'}
T95 = {1: 6.314, 2: 2.920, 3: 2.353, 4: 2.132, 5: 2.015, 6: 1.943, 7: 1.895, 8: 1.860, 9: 1.833, 10: 1.812,
       11: 1.796, 12: 1.782, 13: 1.771, 14: 1.761, 15: 1.753, 16: 1.746}
date = lambda n: str(D.date(1899, 12, 30) + D.timedelta(n))
mean = lambda v: sum(v) / len(v)

def photos(path):
    z = zipfile.ZipFile(path)
    words = [''.join(t.text or '' for t in si.iter(NS + 't')) for _, si in ET.iterparse(z.open('xl/sharedStrings.xml')) if si.tag == NS + 'si']
    n = 0
    for _, row in ET.iterparse(z.open('xl/worksheets/sheet1.xml')):
        if row.tag != NS + 'row': continue
        cell = {}
        for c in row:
            v = c.find(NS + 'v')
            if v is not None: cell[c.get('r')[0]] = words[int(v.text)] if c.get('t') == 's' else v.text
        row.clear(); n += 1
        if n > 1: yield cell['A'], int(float(cell['B'])), cell['C'], cell['E']

def families(path):
    out, on = {}, False
    for line in open(path, encoding='utf8'):
        if line.startswith('Summary table of the 23') or 'Summary table of the 23 killer' in line: on = True
        if not on: continue
        m = re.match(r'\s*(CR\d{3}(?:/CR\d{3})?)\s+20\d\d-20\d\d\s+\d+\s+(CR\d{3}(?:, CR\d{3})*)\s+\d+\s+\d+\s*$', line)
        if m: out[m[1]] = set(m[2].split(', '))
        if len(out) == 23: break
    return out

fam = families(sys.argv[2])
assert len(fam) == 23
listed = set().union(*fam.values())
enc = dd(set); place = {}; rows = 0
for code, day, whale, spot in photos(sys.argv[1]):
    rows += 1; enc[code, day].add(whale); place[code, day] = spot
print(rows, 'rows,', len(enc), 'encounters,', len({w for s in enc.values() for w in s}), 'whales,',
      date(min(k[1] for k in enc)), 'to', date(max(k[1] for k in enc)), '|', len(fam), 'families,', len(listed), 'listed whales')
lists = dd(set)
for f, m in fam.items():
    for w in m: lists[w].add(f)
print('in two lists:', [w for w in lists if len(lists[w]) > 1])
home = {w: next(iter(s)) for w, s in lists.items() if len(s) == 1}
core = {f: {w for w in m if w in home and w not in MOVERS} for f, m in fam.items()}
present = {e: {home[w] for w in s if w in home} for e, s in enc.items()}
days = dd(set)
for (c, d), s in enc.items():
    for w in s: days[w].add(d)

def find_losses(limit=0.01, known=365, later_days=5, others_only=False):  # rule 3 does not say whose days count as family days
    out = {}
    for f, m in core.items():
        got = []
        for w in sorted(m):
            if not days[w]: continue
            a, b = min(days[w]), max(days[w])
            others = set().union(*[days[x] for x in m if x != w]) if len(m) > 1 else set()
            k = sum(d > b for d in others)
            alldays = [d for d in others | days[w] if a <= d <= b]
            p = len(days[w]) / len(alldays)
            if others_only:
                alive = [d for d in others if a <= d <= b]; p = len(days[w] & set(alive)) / len(alive) if alive else 0
            if k >= later_days and (1 - p) ** k < limit and b - a >= known: got.append((b, w))
        out[f] = sorted(got)
    return out

def episodes(loss, gap=730):
    for f, l in loss.items():
        run = []
        for b, w in l:
            if run and b - run[-1][0] > gap: yield f, run; run = []
            run.append((b, w))
        if run: yield f, run

def window(f, who, lo, hi, measure):                       # lo < day <= hi
    by = dd(list)
    for e, s in enc.items():
        if lo < e[1] <= hi and s & who: by[place[e], e[1]].append(measure(e, f, who))
    out = dd(list)
    for (pl, d), v in by.items(): out[pl].append(mean(v))
    return out

others = lambda e, f, who: len(present[e] - {f})
size = lambda w: sum(map(len, w.values()))

def sides(f, t0, t1, W=730, measure=others, same=True, look=0):
    who = {w for w in core[f] if any(t0 - W < d <= t0 for d in days[w]) and any(d > t1 for d in days[w])} if same else core[f]
    return window(f, who, t0 - W, t0, measure), window(f, who, t1, t1 + W, measure)

def score(loss, eps, W=730, measure=others, same=True, shift=0, places=('Vessel', 'Shore'), mind=8, spotmin=3, pool=False):
    votes, detail = dd(list), []
    for f, run in eps:
        t0, t1 = run[0][0], run[-1][0]
        if shift: t0 = t1 = t0 - shift
        mine = sides(f, t0, t1, W, measure, same)
        if min(map(size, mine)) < mind: detail.append((f, run, None, 'days', mine)); continue
        refs = {}
        for g in fam:
            if g == f or any(t0 - W < b <= t1 + W for b, _ in loss[g]): continue
            r = sides(g, t0, t1, W, measure, same)
            if min(map(size, r)) >= mind: refs[g] = r
        num = den = 0
        for s in places:
            ok = [r for r in refs.values() if min(len(r[0][s]), len(r[1][s])) >= spotmin]
            nb, na = len(mine[0][s]), len(mine[1][s])
            if min(nb, na) < spotmin or len(ok) < 3 or len(refs) < 3: continue
            w = 1 / (1 / nb + 1 / na)
            num += w * (mean(mine[1][s]) - mean(mine[0][s]) - mean([mean(r[1][s]) - mean(r[0][s]) for r in ok])); den += w
        if not den: detail.append((f, run, None, 'place', mine)); continue
        votes[f].append(num / den); detail.append((f, run, num / den, len(refs), mine))
    return votes, detail

def summary(votes):
    v = [mean(x) for x in votes.values()]; n = len(v); m = mean(v)
    h = T95[n - 1] * math.sqrt(sum((x - m) ** 2 for x in v) / (n - 1) / n)
    return m, h, n
def show(name, votes):
    m, h, n = summary(votes)
    print(f'{name:44s} {m:+.2f} ({m-h:+.2f} to {m+h:+.2f}), {n} families, {sum(map(len, votes.values()))} episodes, up {sum(mean(x) > 0 for x in votes.values())}')
    return m, h

if __name__ == '__main__':
    loss = find_losses(); eps = list(episodes(loss))
    print('losses', sum(map(len, loss.values())), 'in', sum(bool(l) for l in loss.values()), 'families; episodes', len(eps))
    alt = find_losses(others_only=True)
    print('the same with days of the OTHER members only:', sum(map(len, alt.values())), '| differs in', [(f, [w for _, w in loss[f]], [w for _, w in alt[f]]) for f in fam if loss[f] != alt[f]])
    votes, detail = score(loss, eps)
    for f, run, v, why, mine in detail:
        print(f'{f:12s} {date(run[0][0])[:4]}  lost {len(run)}  days {size(mine[0]):3d} {size(mine[1]):3d} ', f'{v:+.3f}  comparison families {why}' if v is not None else f'left out ({why})')
    print('\nfamily votes'); [print('  ', f, f'{mean(v):+.2f}') for f, v in votes.items()]
    print('qualify', sum(map(len, votes.values())), 'episodes,', sum(d[2] is not None and len(d[1]) for d in detail), 'whales')
    m, h = show('\nmain, no correction', votes)
    c, r = m - 0.08, max(0.36, 1.25 * h)
    lo, hi = c - r, c + r
    print(f'corrected {c:+.2f} ({lo:+.2f} to {hi:+.2f}) ->', 'MORE' if lo > 0 else 'LESS' if hi < 0 else 'NO LARGE RISE' if hi < .63 else 'UNDECIDED')
    show('mirror two years earlier', score(loss, eps, shift=730)[0])
    show('one lost whale', score(loss, [e for e in eps if len(e[1]) == 1])[0])
    show('more than one', score(loss, [e for e in eps if len(e[1]) > 1])[0])
    show('ships only', score(loss, eps, places=('Vessel',))[0])
    show('any member', score(loss, eps, same=False)[0])
    show('one year each side', score(loss, eps, W=365)[0])
    show('any other family, yes or no', score(loss, eps, measure=lambda e, f, w: float(len(present[e] - {f}) > 0))[0])
    for f in list(votes):
        show('without ' + f, {g: v for g, v in votes.items() if g != f})

    # ---- second reader's own questions, chosen AFTER seeing the score. Exploratory, plain ranges. ----
    print('\nNOT IN THE PLAN, chosen after the score, plain ranges')
    drop = lambda v: {f: x for f, x in v.items() if f != 'CR024'}
    show('main without CR024 (one survivor, 11 later days)', drop(votes))
    show('mirror without CR024', drop(score(loss, eps, shift=730)[0]))
    first = {}
    for f, run, v, _, _ in detail:
        if v is not None: first.setdefault(f, [v])
    show('first qualifying loss of each family only', first)

    def raw(g, t0, t1, W=730):
        who = {w for w in core[g] if any(t0 - W < d <= t0 for d in days[w]) and any(d > t1 for d in days[w])}
        out = []
        for lo, hi in ((t0 - W, t0), (t1, t1 + W)):
            met, n = dd(set), dd(list)
            for e, s in enc.items():
                if lo < e[1] <= hi and s & who: met[e[1]] |= present[e] - {g}; n[e[1]].append(len(present[e] - {g}))
            out.append((met, n))
        return out
    def pooled(w): return mean([mean(v) for v in w[1].values()])
    def different(w, m=5):                                 # expected number of different families in m days drawn at random
        n, c = len(w[0]), dd(int)
        for s in w[0].values():
            for f in s: c[f] += 1
        return sum(1 - math.comb(n - k, m) / math.comb(n, m) for k in c.values())
    def did(stat, shift=0, against=True):
        out, level = dd(list), []
        for f, run in eps:
            t0, t1 = run[0][0], run[-1][0]
            if shift: t0 = t1 = t0 - shift
            b, a = raw(f, t0, t1)
            if min(len(b[0]), len(a[0])) < 8: continue
            c = []
            for g in fam:
                if g == f or any(t0 - 730 < x <= t1 + 730 for x, _ in loss[g]): continue
                p, q = raw(g, t0, t1)
                if min(len(p[0]), len(q[0])) >= 8: c.append(stat(q) - stat(p))
            if len(c) < 3: continue
            out[f].append(stat(a) - stat(b) - (mean(c) if against else 0)); level.append((stat(b), stat(a)))
        print(f'  [levels before {mean([x for x, _ in level]):.2f}, after {mean([y for _, y in level]):.2f}]')
        return out
    for name, stat in (('ships and shore pooled', pooled), ('different families in 5 random days', different)):
        v = did(stat); show(name, v); show(name + ', no CR024', drop(v))
        v = did(stat, 730); show(name + ', mirror', v); show(name + ', mirror, no CR024', drop(v))
    early = [r for f, r, v, _, _ in detail if v is not None and date(r[0][0])[:4] <= '2014']
    print('episodes in the test whose first loss is 2003-2014, the years Busson et al. call after illegal fishing:', len(early), 'of 24')
    print('encounters 2003-2014:', sum(date(k[1])[:4] <= '2014' for k in enc), 'of', len(enc))
