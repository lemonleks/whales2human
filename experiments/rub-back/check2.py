"""Second reviewer's recount of T-2781, written from plan.md alone (standard library only).
Usage: python3 -I check2.py feb.xlsx
Own xlsx reader, own runs, exact p by listing every distinct order of givers in a run."""
import re, sys, zipfile, datetime
import xml.etree.ElementTree as ET
from collections import defaultdict, Counter
from fractions import Fraction
from itertools import combinations

N = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'


def table(path):
    z = zipfile.ZipFile(path)
    ss = [''.join(t.text or '' for t in si.iter(N + 't'))
          for si in ET.fromstring(z.read('xl/sharedStrings.xml'))]
    out = []
    for row in ET.fromstring(z.read('xl/worksheets/sheet1.xml')).iter(N + 'row'):
        d = {}
        for c in row.iter(N + 'c'):
            v = c.find(N + 'v')
            if v is not None:
                d[re.match('[A-Z]+', c.get('r')).group()] = ss[int(v.text)] if c.get('t') == 's' else v.text
        if d:
            out.append(d)
    return out[1:]


def name(x):
    x = (x or '').strip().upper()
    return x if x.startswith(('SF', 'WSR')) else None


def day(x):
    return datetime.date(1899, 12, 30) + datetime.timedelta(int(float(x)))


def load(path):
    ev = []
    for i, d in enumerate(table(path)):
        t = float(d['C']) if 'C' in d else None
        dt = day(d['B'])
        sec = None if t is None else (round(t * 1440) if dt.year <= 2016 else round(t))
        g, r = name(d.get('E')), name(d.get('K'))
        a, b = name(d.get('D')), name(d.get('J'))
        kind = pair = None
        if g and r and g != r:
            kind, pair = 'known', frozenset((g, r))
        elif a and b and a != b:
            kind, pair = 'unknown', frozenset((a, b))
        ev.append(dict(row=i + 2, clip=d['A'].strip(), date=dt, sec=sec, g=g, kind=kind, pair=pair,
                       touch=(d.get('S') or '').strip().upper(), raw=d))
    return ev


def make_runs(ev, unknown_ends=True):
    by = defaultdict(list)
    for e in ev:
        if e['kind']:
            by[(e['date'], e['clip'], e['pair'])].append(e)
    runs = []
    for k, L in by.items():
        times = sorted({e['sec'] for e in L})
        cur = []
        for t in times:
            here = [e for e in L if e['sec'] == t]
            known = [e for e in here if e['kind'] == 'known']
            if unknown_ends and len(known) < len(here) or len(known) > 1:
                # unknown giver at this second, or two known touches in one second: cut on both sides
                runs.append(cur)
                if len(known) > 1 and len(known) == len(here):
                    # cut only between the two of one second
                    runs[-1] = cur + [known[0]]
                    for e in known[1:-1]:
                        runs.append([e])
                    cur = [known[-1]]
                else:
                    cur = []
                continue
            if known:
                cur.append(known[0])
        runs.append(cur)
    return [r for r in runs if len(r) > 1]


def dist(run, ok):
    """exact distribution of changes over the scored steps, all distinct orders of the givers"""
    n = len(run); a = run[0]['g']; k = sum(e['g'] == a for e in run)
    c = Counter()
    for pos in combinations(range(n), k):
        s = [0] * n
        for p in pos: s[p] = 1
        c[sum(s[i] != s[i + 1] for i in range(n - 1) if ok(run[i + 1]['sec'] - run[i]['sec']))] += 1
    tot = sum(c.values())
    return {x: Fraction(v, tot) for x, v in c.items()}


def score(runs, ok):
    seen = steps = 0; exp = Fraction(0); d = {0: Fraction(1)}; bydate = defaultdict(Fraction)
    for r in runs:
        idx = [i for i in range(len(r) - 1) if ok(r[i + 1]['sec'] - r[i]['sec'])]
        s = sum(r[i]['g'] != r[i + 1]['g'] for i in idx)
        q = dist(r, ok); m = sum(x * p for x, p in q.items())
        seen += s; steps += len(idx); exp += m; bydate[r[0]['date']] += s - m
        new = defaultdict(Fraction)
        for x, p in d.items():
            for y, w in q.items(): new[x + y] += p * w
        d = new
    more = float(sum(p for x, p in d.items() if x >= seen))
    few = float(sum(p for x, p in d.items() if x <= seen))
    return seen, steps, float(exp), more, few, bydate


def line(label, runs, ok):
    s = score(runs, ok)
    print(f'{label} | {s[0]} of {s[1]} | {s[2]:.1f} | p more {s[3]:.4f} | p fewer {s[4]:.4f}')
    return s


if __name__ == '__main__':
    ev = load(sys.argv[1])
    kn = [e for e in ev if e['kind'] == 'known']
    print('touches', len(ev), 'clips', len({(e['clip']) for e in ev}), 'dates', len({e['date'] for e in ev}))
    print('known giver', len(kn), 'dates', len({e['date'] for e in kn}),
          'unknown giver', sum(e['kind'] == 'unknown' for e in ev))
    runs = make_runs(ev)
    print('runs', len(runs), 'pairs', len({r[0]['pair'] for r in runs}), 'dates', len({r[0]['date'] for r in runs}),
          'steps', sum(len(r) - 1 for r in runs), 'runs of 3 or more', sum(len(r) > 2 for r in runs))
    s = line('planned, up to 60 s', runs, lambda g: g <= 60)
    line('up to 10 s', runs, lambda g: g <= 10)
    line('10 to 60 s', runs, lambda g: 10 < g <= 60)
    line('over 60 s', runs, lambda g: g > 60)
    b = s[5]
    for lab, d in (('without date most for', max(b, key=b.get)), ('without date most against', min(b, key=b.get))):
        line(f'{lab} ({d})', [r for r in runs if r[0]['date'] != d], lambda g: g <= 60)
    print('dates more/fewer/equal', sum(v > 0 for v in b.values()), sum(v < 0 for v in b.values()), sum(v == 0 for v in b.values()))
    one = sum(len({e['g'] for e in r}) == 1 for r in runs)
    print('runs with one giver', one)
    inf = [r for r in runs if len(dist(r, lambda g: g <= 60)) > 1]
    print('runs whose count can differ between orders', len(inf), 'dates', len({r[0]['date'] for r in inf}),
          'pairs', len({r[0]['pair'] for r in inf}), 'scored steps in them',
          sum(b['sec'] - a['sec'] <= 60 for r in inf for a, b in zip(r, r[1:])))
    line('only those runs', inf, lambda g: g <= 60)
