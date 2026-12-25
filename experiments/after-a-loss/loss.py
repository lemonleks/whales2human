"""After a killer whale is lost, do the survivors of its family keep more company with other families?
Usage: python3 -I loss.py PHOTOS.xlsx REPORT.txt counts | drift ROUNDS | synthetic ROUNDS [WORLD ...] | score
REPORT.txt is `pdftotext -layout` of the 2021 catalogue. Standard library only. Rules: plan.md."""
import collections as C, datetime as D, math, random, re, sys, zipfile
import xml.etree.ElementTree as ET

W = 730            # days in each window
MIN_DAYS = 8       # days with a reference whale, in each window
MIN_CTRL = 3       # comparison families
GONE = 0.01        # chance to miss a living whale on all later family days
T90 = [0, 6.314, 2.920, 2.353, 2.132, 2.015, 1.943, 1.895, 1.860, 1.833, 1.812, 1.796, 1.782, 1.771,
       1.761, 1.753, 1.746, 1.740, 1.734, 1.729, 1.725]
NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
MOVED = {'CR116', 'CR154', 'CR207'}   # changed family, named in the report: never reference whales, never lost whales
TWICE = {'CR124'}                     # stands in two families of the list


def sheet(path):
    z = zipfile.ZipFile(path)
    ss = [''.join(t.text or '' for t in e.iter(NS + 't'))
          for _, e in ET.iterparse(z.open('xl/sharedStrings.xml')) if e.tag == NS + 'si']
    for _, e in ET.iterparse(z.open('xl/worksheets/sheet1.xml')):
        if e.tag == NS + 'row':
            o = {}
            for c in e:
                v = c.find(NS + 'v')
                if v is not None:
                    o[re.match('[A-Z]+', c.get('r')).group()] = ss[int(v.text)] if c.get('t') == 's' else v.text
            yield o
            e.clear()


def families(path):
    fam, on = {}, False
    for l in open(path, encoding='utf-8'):
        on = on or 'Summary table of the 23' in l
        m = on and re.match(r'\s*(CR\d+(?:/CR\d+)?)\s+20\d\d-20\d\d\s+\d+\s+(CR.*?)\s{3,}\d+\s+\d+\s*$', l)
        if m:
            fam[m[1]] = [i for i in re.findall(r'CR\d+', m[2]) if i not in TWICE]
        if on and 'CR002 unit' in l:
            break
    assert len(fam) == 23
    return fam


def load(photos, report):
    fam = families(report)
    enc = {}                                    # encounter -> [day, spot, whales, identifications]
    for n, o in enumerate(sheet(photos)):
        if n == 0:
            continue
        day = (D.date(1899, 12, 30) + D.timedelta(int(float(o['B'])))).toordinal()
        e = enc.setdefault((o['A'], day), [day, o['E'], set(), 0])
        e[2].add(o['C']); e[3] += 1
    return fam, sorted(enc.values(), key=lambda e: (e[0], e[1], sorted(e[2])))


class Data:
    def __init__(s, fam, enc):
        s.fam, s.enc = fam, enc
        s.spots, s.win, s.whole = ('Vessel', 'Shore'), W, False      # changed only by the planned checks
        s.of = {i: f for f, m in fam.items() for i in m}
        s.days = C.defaultdict(set)
        for d, _, ids, _ in enc:
            for i in ids:
                s.days[i].add(d)
        s.first = {i: min(v) for i, v in s.days.items()}
        s.last = {i: max(v) for i, v in s.days.items()}
        s.byfam = C.defaultdict(list)            # family -> encounters with any member
        for e in enc:
            for f in {s.of[i] for i in e[2] if i in s.of}:
                s.byfam[f].append(e)
        s.losses, s.screen = {}, []
        for f, m in fam.items():
            out = []
            for i in m:
                if i in MOVED or not s.days[i]:
                    s.screen.append((f, i, 'moved or never seen')); continue
                a, b = s.first[i], s.last[i]
                others = [j for j in m if j != i]
                fd = {d for j in others for d in s.days[j]}
                alive = [d for d in fd if a <= d <= b]
                later = [d for d in fd if d > b]
                if not later:
                    s.screen.append((f, i, 'no later family day')); continue
                p = len(s.days[i] & set(alive)) / len(alive) if alive else 0
                if len(later) < 5 or (1 - p) ** len(later) >= GONE:
                    s.screen.append((f, i, 'not surely gone, %d later days' % len(later))); continue
                if b - a < 365:
                    s.screen.append((f, i, 'known for less than a year')); continue
                s.screen.append((f, i, 'LOST ' + D.date.fromordinal(b).isoformat()))
                out.append(b)
            s.losses[f] = sorted(out)

    def episodes(s, f):
        """Losses at most W days apart make one episode (first, last, number)."""
        out = []
        for b in s.losses[f]:
            if out and b - out[-1][1] <= W:
                out[-1][1] = b; out[-1][2] += 1
            else:
                out.append([b, b, 1])
        return out

    def refs(s, f, t0, t1):
        """Whales of the family known before the first loss and seen again after the last window has begun."""
        if s.whole:
            return {i for i in s.fam[f] if s.days[i]}
        return {i for i in s.fam[f] if i not in MOVED and s.days[i]
                and any(t0 - W < d <= t0 for d in s.days[i]) and s.last[i] > t1}

    def window(s, f, refs, lo, hi, value):
        """Days in (lo, hi] with a reference whale: spot -> list of day scores."""
        by = C.defaultdict(list)
        for e in s.byfam[f]:
            if lo < e[0] <= hi and refs & e[2]:
                by[e[1], e[0]].append(value(s, f, e, refs))
        out = C.defaultdict(list)
        for (spot, _), v in by.items():
            out[spot].append(sum(v) / len(v))
        return out

    def case(s, f, t0, t1, value):
        """Change of the family minus change of the comparison families, spot by spot. None if too thin."""
        def two(g):
            r = s.refs(g, t0, t1)
            return (s.window(g, r, t0 - s.win, t0, value), s.window(g, r, t1, t1 + s.win, value)) if r else ({}, {})
        n = lambda w: sum(len(w.get(x, ())) for x in s.spots)
        b, a = two(f)
        if n(b) < MIN_DAYS or n(a) < MIN_DAYS:
            return None, 'days %d/%d' % (n(b), n(a))
        ctrl = []
        for g in s.fam:
            if g != f and not any(t0 - W < x <= t1 + W for x in s.losses[g]):
                cb, ca = two(g)
                if n(cb) >= MIN_DAYS and n(ca) >= MIN_DAYS:
                    ctrl.append((cb, ca))
        if len(ctrl) < MIN_CTRL:
            return None, 'comparison families %d' % len(ctrl)
        num = den = 0
        mean = lambda v: sum(v) / len(v)
        for spot in s.spots:
            if len(b.get(spot, ())) < 3 or len(a.get(spot, ())) < 3:
                continue
            c = [mean(x[1][spot]) - mean(x[0][spot]) for x in ctrl
                 if len(x[0].get(spot, ())) >= 3 and len(x[1].get(spot, ())) >= 3]
            if len(c) < MIN_CTRL:
                continue
            w = 1 / (1 / len(b[spot]) + 1 / len(a[spot]))
            num += w * (mean(a[spot]) - mean(b[spot]) - mean(c)); den += w
        if not den:
            return None, 'no spot with enough days'
        return num / den, 'days %d/%d, comparison families %d' % (n(b), n(a), len(ctrl))


def others(s, f, e, refs):
    """Main measure: how many other families of the list are in this encounter."""
    return float(len({s.of[i] for i in e[2] if i in s.of} - {f}))


def company(s, f, e, refs):
    """Is any other family there?"""
    return float(others(s, f, e, refs) > 0)


def vote(rows):
    """rows: family -> list of changes. One family, one vote. Mean, low, high, families."""
    v = [sum(x) / len(x) for x in rows.values() if x]
    k = len(v)
    if k < 3:
        return None
    m = sum(v) / k
    se = math.sqrt(sum((x - m) ** 2 for x in v) / (k - 1) / k)
    return m, m - T90[k - 1] * se, m + T90[k - 1] * se, k


def table(s, value, shift=0, show=None):
    rows = C.defaultdict(list)
    for f in s.fam:
        for t0, t1, n in s.episodes(f):
            x, why = s.case(f, t0 - shift, (t0 if shift else t1) - shift, value)
            if show:
                show(f, t0, t1, n, x, why)
            if x is not None:
                rows[f].append(x)
    return rows


def whales(s, f, e, refs):
    """How many whales of other families."""
    return float(sum(s.of.get(i, f) != f for i in e[2]))


def together(s, f, e, refs):
    """Share of the family's reference whales, known by then, that are in this encounter."""
    return len(refs & e[2]) / len([i for i in refs if s.first[i] <= e[0] <= s.last[i]])


def quiet(s, value, step=182):
    """The same change at dates with no loss in the family within two years on either side. family -> changes."""
    got = C.defaultdict(list)
    for f in s.fam:
        t = s.enc[0][0] + W
        while t <= s.enc[-1][0] - W:
            if not any(t - W < x <= t + W for x in s.losses[f]):
                x, _ = s.case(f, t, t, value)
                if x is not None:
                    got[f].append(x)
            t += step
    return got


def rms(got):
    fam = [sum(b * b for b in x) / len(x) for x in got.values()]
    return math.sqrt(sum(fam) / len(fam))


LIMIT = 0.63       # a quarter of the usual 2.5 other families
LEAN = 0.08        # what the measure gives on these days when nothing is linked (invented world, drift 1.0)
SPREAD = 0.22      # how far it strays there from run to run
WIDEN = 1.25       # that spread against the one read from the families alone, which share years and comparison families


def corrected(v):
    """Main measure only: lean taken off, range at least as wide as in the invented world without a link."""
    h = max(1.645 * SPREAD, WIDEN * (v[2] - v[1]) / 2)
    return v[0] - LEAN, v[0] - LEAN - h, v[0] - LEAN + h, v[3]


def verdict(v, mirror):
    if v is None:
        return 'UNDECIDED'
    m, lo, hi, _ = corrected(v)
    if lo > 0:
        return 'MORE' if mirror is not None and mirror[0] < m / 2 else 'MORE, REASON OPEN'
    if hi < 0:
        return 'LESS'
    return 'NO LARGE RISE' if hi < LIMIT else 'UNDECIDED'


# ---------- invented world: real days, spots, photo counts, family rates and life spans, invented company ----------
def world(s, rng, sd=0.0, effect=0.0, trend=0.0, photos=1.0, lead=W):
    """sd: how much a family's taste for crowded encounters drifts from year to year.
    effect: added to that taste after every loss episode. trend: the same, but growing steadily from `lead` days before the loss."""
    end = s.enc[-1][0]
    span = {}
    for f, m in s.fam.items():
        fl = max(s.last[i] for i in m if s.days[i])
        for i in m:
            if s.days[i]:
                span[i] = (s.first[i], s.last[i] if s.last[i] in s.losses[f] else (end if fl > end - 365 else fl))
    taste = {}
    for f in s.fam:
        x, node = rng.gauss(0, sd), {}
        for y in range(2003, 2024):
            node[y] = x
            x = 0.7 * x + math.sqrt(1 - 0.49) * rng.gauss(0, sd)
        taste[f] = node
    eps = {f: [a for a, _, _ in s.episodes(f)] for f in s.fam}
    rate = C.Counter()
    for d, spot, ids, _ in s.enc:
        y = D.date.fromordinal(d).year
        for f in {s.of[i] for i in ids if i in s.of}:
            for k in (-1, 0, 1):
                rate[f, spot, y + k] += 1
    out = []
    for d, spot, ids, n in s.enc:
        k = len({s.of[i] for i in ids if i in s.of})
        if not k:
            continue
        y = D.date.fromordinal(d).year
        z = (math.log(k) - 0.9) / 0.7
        key = []
        for f in s.fam:
            r = rate[f, spot, y]
            if r and any(span[i][0] <= d <= span[i][1] for i in s.fam[f] if i in span):
                u = taste[f][y] + effect * sum(d > a for a in eps[f]) + trend * sum(min((lead + W) / W, max(0.0, (d - a + lead) / W)) for a in eps[f])
                key.append((-math.log(1 - rng.random()) / (r * math.exp(max(-3, min(3, u * z)))), f))
        there = [i for _, f in sorted(key)[:k] for i in s.fam[f] if i in span and span[i][0] <= d <= span[i][1]]
        if there:
            c = max(1, round(n * photos))
            seen = set(there) if c > 60 * len(there) else {rng.choice(there) for _ in range(c)}
            out.append([d, spot, seen, n])
    return Data(s.fam, out)


if __name__ == '__main__':
    s = Data(*load(sys.argv[1], sys.argv[2]))
    iso = lambda d: D.date.fromordinal(d).isoformat()
    mode = sys.argv[3]
    if mode == 'counts':
        for r in s.screen:
            print(*r, sep=' | ')
        print('losses', sum(map(len, s.losses.values())), 'families', sum(map(bool, s.losses.values())))
        for sh in (0, W):
            print('\nmirror, two years earlier' if sh else '\nmain')
            r = table(s, lambda *a: 0.0, sh, lambda f, a, b, n, x, why:
                      print(f, iso(a), iso(b), 'losses', n, 'IN ' if x is not None else 'out', why, sep=' | '))
            print('episodes', sum(map(len, r.values())), 'families', len(r))
    if mode == 'drift':
        print('real, loss-free dates: %.2f' % rms(quiet(s, others)))
        for sd in (0, .3, .6, 1.0, 1.4):
            rng = random.Random(sd)
            v = [rms(quiet(world(s, rng, sd=sd), others)) for _ in range(int(sys.argv[4]))]
            print('invented, drift %.1f: %.2f (%.2f to %.2f)' % (sd, sum(v) / len(v), min(v), max(v)), flush=True)
    if mode == 'synthetic':
        rounds, names = int(sys.argv[4]), sys.argv[5:]
        base = dict(sd=1.0)                     # drift as in the real loss-free dates, see mode drift
        worlds = {'none': base, 'none, more drift': dict(sd=1.6), 'none, no drift': dict(),
                  'none, a tenth of the photos': dict(base, photos=.1)}
        worlds.update(('rise %.1f' % e, dict(base, effect=e)) for e in (.2, .4, .7, 1.1, 1.6))
        worlds.update({'steady rise from 2 years before': dict(base, trend=.8),
                       'steady rise from 4 years before': dict(base, trend=.8, lead=2 * W)})
        for name, kw in worlds.items():
            if names and name not in names:
                continue
            rng, got, m, w, mm = random.Random('second ' + name), C.Counter(), [], [], []
            for _ in range(rounds):
                x = world(s, rng, **kw)
                v, b = vote(table(x, others)), vote(table(x, others, W))
                got[verdict(v, b)] += 1
                if v:
                    m.append(v[0]); w.append((v[2] - v[1]) / 2)
                if b:
                    mm.append(b[0])
            a = sum(m) / len(m)
            print('%-32s mean %+.2f, spread %.2f, half range %.2f, mirror %+.2f |' % (
                name, a, math.sqrt(sum((q - a) ** 2 for q in m) / len(m)), sum(w) / len(w), sum(mm) / len(mm)),
                ', '.join('%s %.1f%%' % (k, 100 * q / rounds) for k, q in got.most_common()), flush=True)
    if mode == 'score':
        say = lambda v: 'too few families' if v is None else '%+.2f (%+.2f to %+.2f), %d families' % v
        main = table(s, others, 0, lambda f, a, b, n, x, why:
                     print(f, iso(a), iso(b), 'losses', n, 'out' if x is None else '%+.2f' % x, why, sep=' | '))
        for f, x in main.items():
            print('  ', f, '%+.2f' % (sum(x) / len(x)))
        mirror = vote(table(s, others, W))
        v = vote(main)
        print('plain mean    ', say(v))
        print('MAIN corrected', say(corrected(v)))
        print('mirror, plain ', say(mirror))
        print('VERDICT', verdict(v, mirror))
        print('\nplanned checks, plain ranges, no verdict')
        for f in main:
            print('  without', f, say(corrected(vote({g: x for g, x in main.items() if g != f}))))
        print('  any other family           ', say(vote(table(s, company))))
        print('  whales of other families   ', say(vote(table(s, whales))))
        print('  survivors photographed together', say(vote(table(s, together))))
        for sp in s.spots:
            s.spots = (sp,)
            print('  only', sp, say(vote(table(s, others))))
        s.spots, s.win = ('Vessel', 'Shore'), 365
        print('  one year on each side      ', say(vote(table(s, others))))
        s.win, s.whole = W, True
        print('  any member, not the same survivors', say(vote(table(s, others))))
        s.whole = False
        for name, ok in (('one loss', lambda n: n == 1), ('two losses or more', lambda n: n > 1)):
            rows = C.defaultdict(list)
            for f in s.fam:
                for a, b, n in s.episodes(f):
                    if ok(n):
                        x, _ = s.case(f, a, b, others)
                        if x is not None:
                            rows[f].append(x)
            print('  episodes with', name, say(vote(rows)))
