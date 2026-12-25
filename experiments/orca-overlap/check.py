"""Second count for plan.md, by a reviewer. The part "Planned" was written from the plan's text before overlap.py was read.
The parts after it were written later, to attack the result. Standard library only.

python3 -I check.py MOESM1.csv DCLDE_FOLDER [runs]
"""
import collections, csv, glob, os, random, re, sys

LABEL = re.compile(r'^(S\d\d(?:iv|iii|ii|i)?)\??$')
NOTE = re.compile(r'\b(two|2|three|3|several|multiple)\b[^.]*\b(consecutive|s\d\d|same)', re.I)   # as in after.py


def number(x):
    try: return float(x)
    except (TypeError, ValueError): return None


def iceland(path):
    """Rules 1 and 2: unit = rows up to an empty pause; a new file where time falls back or the pause does not fit."""
    out, unit, file, last = [], 0, 0, None
    for r in csv.DictReader(open(path, encoding='utf-8-sig')):
        a, b, p = number(r['start_time']), number(r['end_time']), number(r['pause'])
        if a is None or b is None: continue
        if last and (last[2] is None or a < last[1] - 5 or last[2] - (a - last[1]) > .02): file += 1
        out.append(dict(s=a, e=b, t=r['calltype'].strip(), file=file, unit='ice%02d' % unit, pod='', snr=number(r['SNR'])))
        last = (a, b, p)
        if p is None: unit += 1
    return out


def residents(folder):
    out = []
    def add(prov, name, a, b, label, pod, note, conf):
        m = LABEL.match((label or '').strip()); a, b = number(a), number(b)
        if not m or a is None or b is None: return
        day = re.search(r'(20\d{6})[T_]\d{6}', name)[1]
        out.append(dict(s=a, e=b, t=m[1], file=prov + name, unit=prov + day, pod=(pod or '').strip(), note=note or '', conf=conf or ''))
    for prov, part in (('smru', 'smru/annotations/annot_LimeKiln-Encounters_man_det.csv'),
                       ('bp', 'vfpa/annotations/annot_BP_man_det.csv'), ('rb', 'vfpa/annotations/annot_RB_man_det.csv')):
        for r in csv.DictReader(open(os.path.join(folder, part), encoding='utf-8-sig', errors='replace')):
            add(prov, r['filename'], r['start'], r['end'], r['call_type'], r['pod'], r['comments'], r['confidence'])
    for f in sorted(glob.glob(os.path.join(folder, 'simres/annotations/*.txt'))):
        for r in csv.DictReader(open(f, encoding='utf-8-sig', errors='replace'), delimiter='\t'):
            add('simres', r['Begin File'], r['Begin Time (s)'], r['End Time (s)'], r['Call Type'], r['Pod'], r['Comments'], r['Confidence'])
    return out


def by_file(calls):
    d = collections.defaultdict(list)
    for c in calls: d[c['file']].append(c)
    twice = 0
    for k in d:
        keep = []
        for c in sorted(d[k], key=lambda c: (c['s'], c['e'])):
            if any(c['t'] == q['t'] and abs(c['s'] - q['s']) <= .2 and abs(c['e'] - q['e']) <= .2 for q in keep[-20:]): twice += 1
            else: keep.append(c)
        d[k] = keep
    return d, twice


def around(L, x, y, lo, hi): return [c for c in L if lo <= abs(c['s'] - y['s']) <= hi and not any(c['s'] < q['e'] and q['s'] < c['e'] for q in (x, y))]


def share(L, x, y, lo, hi, least=5):
    """Rule 5 and 6: mean share of the two types among the calls around, or None under five calls."""
    near = around(L, x, y, lo, hi)
    if len(near) < least: return None
    return sum((c['t'] == x['t']) + (c['t'] == y['t']) for c in near) / 2 / len(near)


def pairs(d, overlapping=True, eps=1e-9):
    out = []
    for L in d.values():
        for i, x in enumerate(L):
            later = L[i + 1:] if overlapping else L[i + 1:i + 2]
            for y in later:
                if y['s'] > x['e'] + 5: break
                if overlapping: ok = y['s'] - x['s'] >= .2 - eps and min(x['e'], y['e']) - y['s'] >= .1 - eps
                else: ok = 0 <= y['s'] - x['e'] <= 5
                if ok: out.append(dict(x=x, y=y, unit=x['unit'], same=x['t'] == y['t'], far=share(L, x, y, 10, 120), near=share(L, x, y, 1.5, 10)))
    return out


def ratio(groups, key='far', draws=4000, seed=7):
    """Ratio with a range from whole units drawn again within each table."""
    cells = []
    for P in groups:
        c = collections.defaultdict(lambda: [0, 0., 0])
        for p in P:
            if p[key] is not None: u = c[p['unit']]; u[0] += p['same']; u[1] += p[key]; u[2] += 1
        cells.append(list(c.values()))
    tot = [sum(u[k] for c in cells for u in c) for k in range(3)]
    rng, r = random.Random(seed), []
    for _ in range(draws):
        a = b = 0
        for c in cells:
            for u in rng.choices(c, k=len(c)) if c else []: a += u[0]; b += u[1]
        if b: r.append(a / b)
    r.sort()
    return '%4d of %4d, expected %7.1f, ratio %.2f (%.3f to %.3f)' % (tot[0], tot[2], tot[1], tot[0] / tot[1], r[int(.025 * len(r))], r[int(.975 * len(r)) - 1])


def main():
    tables = [('Iceland', iceland(sys.argv[1])), ('Residents', residents(sys.argv[2]))]
    over, nxt = [], []
    for name, calls in tables:
        d, twice = by_file(calls); O, N = pairs(d), pairs(d, False); over.append(O); nxt.append(N)
        used = [p for p in O if p['far'] is not None]
        print('%s: %d calls (%d listed twice), %d files, %d units; pairs %d in %d units, %d left out' % (
            name, sum(map(len, d.values())), twice, len(d), len({c['unit'] for c in calls}), len(used), len({p['unit'] for p in used}), len(O) - len(used)))
    def row(n, g, **k): print('  %-52s %s' % (n, ratio(g, **k)))
    print('Planned'); row('both, far', over); row('both, near', over, key='near')
    row('Iceland, far', over[:1]); row('Residents, far', over[1:])
    row('next call, Iceland', nxt[:1]); row('next call, Residents', nxt[1:])
    row('without rb20150929', [over[0], [p for p in over[1] if p['unit'] != 'rb20150929']])
    return tables, over, nxt, row


def attack(tables, over, nxt, row, runs):
    ds = [by_file(c)[0] for _, c in tables]
    print('Pairs whose .2 s or .1 s sits exactly on the edge: with plain floating-point comparison %d and %d pairs, with exact edges %d and %d' % (
        *[sum(p['far'] is not None for p in pairs(d, eps=0)) for d in ds], *[sum(p['far'] is not None for p in P) for P in over]))
    for d, P in zip(ds, over):
        for p in P: p['near1'] = share(d[p['x']['file']], p['x'], p['y'], 1.5, 10, 1) if p['far'] is not None else None
    row('both, near, one near call is enough', over, key='near1')

    print('The date rb20150929')
    L = [c for f in ds[1].values() for c in f if c['unit'] == 'rb20150929']; c = collections.Counter(q['unit'] for f in ds[1].values() for q in f if NOTE.search(q['note']))
    print('  %d sound file, %.0f s from first to last call, %d typed calls, %d with any note of calls overlapped' % (
        len({q['file'] for q in L}), max(q['e'] for q in L) - min(q['s'] for q in L), len(L), sum('overlap' in q['note'].lower() for q in L)))
    print('  boxes with a note of several calls of one type:', dict(c.most_common(5)), 'of', sum(c.values()))
    P = [p for p in over[1] if p['unit'] == 'rb20150929' and p['far'] is not None]
    print('  types in its pairs:', collections.Counter(t for p in P for t in (p['x']['t'], p['y']['t'])).most_common(6))
    add = []
    for f in ds[1].values():
        for q in f:
            if NOTE.search(q['note']): add.append(dict(unit=q['unit'], same=True, far=share(f, q, q, 10, 120)))
    row('its noted boxes added as same-type pairs', [over[0], over[1] + [a for a in add if a['unit'] == 'rb20150929']])
    row('all noted boxes added (single-type only)', [over[0], over[1] + add])

    print('Long calls overlap more often: calls around weighted by their length')
    for d, P in zip(ds, over):
        for p in P:
            near = around(d[p['x']['file']], p['x'], p['y'], 10, 120); w = sum(q['e'] - q['s'] for q in near)
            p['long'] = sum((q['e'] - q['s']) * ((q['t'] == p['x']['t']) + (q['t'] == p['y']['t'])) for q in near) / 2 / w if len(near) >= 5 else None
    row('both', over, key='long'); row('Iceland', over[:1], key='long'); row('Residents', over[1:], key='long')

    print('Made-up types, own program, %d tables a row: "no" in %%; middle ratio of overlapping calls; middle ratio of next calls in Iceland and Residents (real: 0.82 and 1.34); share of calls within 3 s of another whale that really copied' % runs)
    rng = random.Random(11)
    work, tally = [], [0, 0]   # tally: calls that copied, calls within 3 s of another whale's start
    for d, P, N in zip(ds, over, nxt):
        calls = [c for f in d.values() for c in f]; no = {id(c): i for i, c in enumerate(calls)}; mix = collections.defaultdict(list)
        for c in calls: mix[c['unit']].append(c['t'])
        idx = lambda Q: [(p['unit'], no[id(p['x'])], no[id(p['y'])], [no[id(q)] for q in around(d[p['x']['file']], p['x'], p['y'], 10, 120)]) for p in Q if p['far'] is not None]
        work.append((calls, mix, idx(P), idx(N)))
    def invent(calls, mix, habit, copy, own, lost):
        """Four whales. own: each draws only from its own random half of the list, and copies only a type it has."""
        t, w, file = [], [], None; have = [{} for _ in range(4)]
        def has(k, x): return not own or have[k].setdefault(x, rng.random() < .5)
        for i, c in enumerate(calls):
            if c['file'] != file: file, busy, last, first = c['file'], [-1.] * 4, {}, i
            free = [k for k in range(4) if busy[k] <= c['s']]; k = rng.choice(free) if free else busy.index(min(busy)); busy[k] = c['e']
            j = i - 1
            while j >= first and w[j] == k: j -= 1
            tally[1] += j >= first and c['s'] - calls[j]['s'] < 3
            if j >= first and c['s'] - calls[j]['s'] < 3 and has(k, t[j]) and rng.random() < copy: x = t[j]; tally[0] += 1
            elif k in last and c['s'] - last[k][1] < 30 and rng.random() < habit: x = last[k][0]
            else:
                for _ in range(30):
                    x = rng.choice(mix[c['unit']])
                    if has(k, x): break
            t.append(x); w.append(k); last[k] = (x, c['s'])
        return t
    def measure(Q, t, lost=0):
        return [dict(unit=u, same=t[a] == t[b], far=sum((t[c] == t[a]) + (t[c] == t[b]) for c in near) / 2 / len(near)) for u, a, b, near in Q if not (lost and t[a] == t[b] and rng.random() < lost)]
    mid = lambda v: sorted(v)[len(v) // 2]; plain = lambda P: sum(p['same'] for p in P) / sum(p['far'] for p in P)
    for label, habit, copy, own, lost in (('no link', .6, 0, 0, 0), ('no link, no habit', 0, 0, 0, 0), ('10% copied', .6, .1, 0, 0), ('20% copied', .6, .2, 0, 0), ('20% copied, strong habit', .85, .2, 0, 0),
            ('20% copied, own lists, only own types copied', .6, .2, 1, 0), ('the same, strong habit', .85, .2, 1, 0), ('the same, 40% tried', .6, .4, 1, 0), ('the same, 40% tried, strong habit', .85, .4, 1, 0), ('20% copied, no habit', 0, .2, 0, 0), ('the same, own lists, only own types copied', 0, .2, 1, 0),
            ('20% copied, strong habit, 30% of Resident matches lost', .85, .2, 0, .3), ('20% copied, own lists, 30% of Resident matches lost', .6, .2, 1, .3)):
        no, r, n = 0, [], [[], []]; tally[:] = [0, 0]
        for _ in range(runs):
            T = [invent(c, m, habit, copy, own, lost) for c, m, _, _ in work]
            S = [measure(q[2], t, lost * i) for i, (q, t) in enumerate(zip(work, T))]
            x = re.search(r'ratio (\S+) \((\S+) to (\S+)\)', ratio(S, draws=600, seed=rng.random())); no += float(x[3]) < 1.2; r.append(plain(S[0] + S[1]))
            for i in (0, 1): n[i].append(plain(measure(work[i][3], T[i])))
        print('  %-56s %4.0f   %.2f   %.2f %.2f   %2.0f%%' % (label, 100 * no / runs, mid(r), mid(n[0]), mid(n[1]), 100 * tally[0] / tally[1]), flush=True)


if __name__ == '__main__': attack(*main(), int(sys.argv[3]) if len(sys.argv) > 3 else 200)
