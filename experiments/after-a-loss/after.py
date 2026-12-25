"""Checks chosen AFTER the score. Usage: python3 -I after.py PHOTOS.xlsx report.txt"""
import collections as C, datetime as D, importlib.util, os, random, statistics as S, sys
sp = importlib.util.spec_from_file_location('loss', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'loss.py'))
L = importlib.util.module_from_spec(sp); sp.loader.exec_module(L)
s = L.Data(*L.load(sys.argv[1], sys.argv[2]))
iso = lambda d: D.date.fromordinal(d).isoformat()
say = lambda v: 'too few families' if v is None else '%+.2f (%+.2f to %+.2f), %d families' % v
mean = lambda v: sum(v) / len(v)
W = L.W
main = L.table(s, L.others)
fam = [mean(x) for x in main.values()]
print('families up', sum(x > 0 for x in fam), 'of', len(fam), ', median %+.2f' % S.median(fam))
print('episodes up', sum(x > 0 for v in main.values() for x in v), 'of', sum(map(len, main.values())), ', median %+.2f' % S.median([x for v in main.values() for x in v]))

print('\nbefore and after without comparison families (ships and shore as they come)')
own, ctl, lev = C.defaultdict(list), C.defaultdict(list), []
flat = lambda w: [x for v in w.values() for x in v]
size = []
for f in s.fam:
    for a, b, n in s.episodes(f):
        if s.case(f, a, b, L.others)[0] is None:
            continue
        r = s.refs(f, a, b)
        x, y = flat(s.window(f, r, a - W, a, L.others)), flat(s.window(f, r, b, b + W, L.others))
        own[f].append(mean(y) - mean(x)); lev.append((mean(x), mean(y)))
        size.append((f, a, n, len(r), s.case(f, a, b, L.others)[0]))
        for g in s.fam:
            if g != f and not any(a - W < t <= b + W for t in s.losses[g]):
                q = s.refs(g, a, b)
                x, y = flat(s.window(g, q, a - W, a, L.others)), flat(s.window(g, q, b, b + W, L.others))
                if len(x) >= 8 and len(y) >= 8:
                    ctl[f].append(mean(y) - mean(x))
print('  with a loss   ', say(L.vote(own)), '| level %.2f -> %.2f' % (mean([x for x, _ in lev]), mean([y for _, y in lev])))
print('  without a loss', say(L.vote(ctl)))

print('\nhow many of the family were lost: lost, survivors in the test, change')
for f, a, n, r, x in sorted(size, key=lambda q: -q[2] / (q[2] + q[3])):
    print('  ', f, iso(a), n, r, '%+.2f' % x)
for name, ok in (('half or more', lambda n, r: n >= r), ('less than half', lambda n, r: n < r)):
    rows = C.defaultdict(list)
    for f, a, n, r, x in size:
        if ok(n, r):
            rows[f].append(x)
    print('  lost', name, say(L.vote(rows)))

print('\nall other families as comparison, with or without a loss of their own')
keep = s.losses; s.losses = {f: [] for f in s.fam}
rows = C.defaultdict(list)
for f in s.fam:
    s.losses = keep; e = s.episodes(f); s.losses = {g: [] for g in s.fam}
    for a, b, _ in e:
        x, _w = s.case(f, a, b, L.others)
        if x is not None:
            rows[f].append(x)
s.losses = keep
print('  ', say(L.vote(rows)))

print('\none steady partner instead of many? share of days with the most frequent other family')
def top(f, r, lo, hi):
    d = C.defaultdict(set)
    for e in s.byfam[f]:
        if lo < e[0] <= hi and r & e[2]:
            d[e[0]] |= {s.of[i] for i in e[2] if i in s.of} - {f}
    c = C.Counter(g for v in d.values() for g in v)
    return (c.most_common(1)[0][1] / len(d) if c else 0.0, c.most_common(1)[0][0] if c else '-', len(d)) if len(d) >= 8 else None
rows = C.defaultdict(list)
for f, a, n, r, _ in size:
    b = next(y for x, y, _ in s.episodes(f) if x == a)
    p, q = top(f, s.refs(f, a, b), a - W, a), top(f, s.refs(f, a, b), b, b + W)
    c = []
    for g in s.fam:
        if g != f and not any(a - W < t <= b + W for t in s.losses[g]):
            x, y = top(g, s.refs(g, a, b), a - W, a), top(g, s.refs(g, a, b), b, b + W)
            if x and y:
                c.append(y[0] - x[0])
    if p and q and len(c) >= 3:
        rows[f].append(q[0] - p[0] - mean(c))
print('  ', say(L.vote(rows)))

print('\nwhales left alone: all days by year, share with their most frequent other family (whale taken out of its listed family)')
for i, old, since in (('CR116', 'CR037', None), ('CR154', 'CR081', None), ('CR023', 'CR016', None), ('CR032', 'CR024', None)):
    kin = [j for j in s.fam[old] if j != i]
    gone = max(s.last[j] for j in kin if s.days[j])
    for name, lo, hi in (('two years before', gone - W, gone), ('two years after', gone, gone + W)):
        d = C.defaultdict(set)
        for t, spot, ids, _ in s.enc:
            if i in ids and lo < t <= hi:
                d[t] |= {s.of[j] for j in ids if j in s.of and j != i} - {old}
        c = sorted(C.Counter(g for v in d.values() for g in v).items(), key=lambda q: (-q[1], q[0]))[:2]   # ties by name, so that every run prints the same
        print('  ', i, 'last kin', iso(gone), name, 'days', len(d), c)

print('\nafter the maintainer\'s review of 24 December 2026')
print('mirror episodes whose family had an earlier loss inside the mirror windows')
eps = {f: s.episodes(f) for f in s.fam}
old = lambda f, a, back: [b for b in s.losses[f] if a - back - W < b <= a - back + W and b < a]
clean = C.defaultdict(list)
for f in s.fam:
    for a, b, n in eps[f]:
        x, _ = s.case(f, a - W, a - W, L.others)
        if x is None:
            continue
        if old(f, a, W):
            print('   mirror', f, D.date.fromordinal(a).year, 'change %+.2f' % x)
        else:
            clean[f].append(x)
print('   mirror without them', say(L.vote(clean)), sum(map(len, clean.values())), 'episodes')

print('main without CR024, three decimals: %+.3f (%+.3f to %+.3f)' % L.vote({f: x for f, x in main.items() if f != 'CR024'})[:3])
print('comparison families that also lost no whale our rule was unsure of')
unsure = C.defaultdict(list)
for f, i, why in s.screen:
    if why.startswith('not surely gone') or why.startswith('known for less'):
        unsure[f].append(s.last[i])
print('   unsure whales', sum(map(len, unsure.values())), 'in', len(unsure), 'families')
first = {0: {(f, a) for f in s.fam for a, b, _ in eps[f] if s.case(f, a, b, L.others)[0] is not None},
         W: {(f, a) for f in s.fam for a, b, _ in eps[f] if s.case(f, a - W, a - W, L.others)[0] is not None}}
def strict(shift=0):
    keep, rows, left = s.losses, C.defaultdict(list), []
    s.losses = {g: sorted(keep[g] + unsure[g]) for g in s.fam}
    for f in s.fam:
        for a, b, _ in eps[f]:
            x, why = s.case(f, a - shift, (a if shift else b) - shift, L.others)
            if x is not None:
                rows[f].append(x)
            elif (f, a) in first[shift]:
                left.append((f, D.date.fromordinal(a).year, why))
    s.losses = keep
    return rows, left
for name, sh in (('main', 0), ('mirror', W)):
    rows, left = strict(sh)
    print('  ', name, say(L.vote(rows)), sum(map(len, rows.values())), 'episodes', '| newly left out:', left)
    if not sh:
        print('   main, corrected as planned', say(L.corrected(L.vote(rows))))
        print('   main without CR024', say(L.vote({f: x for f, x in rows.items() if f != 'CR024'})))
