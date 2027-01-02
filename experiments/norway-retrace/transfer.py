"""T-1774 Norwegian transfer. Absolute times in integer microseconds."""
from collections import Counter, namedtuple
import gzip
from itertools import permutations, product
from pathlib import Path
import sys

import numpy as np

E = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(E/'transit-dive-boundaries'), str(E/'tagged-course/norway')]
import score as source
import table

U = 1_000_000
M = 60*U
GROUPS = ['sw05_199abc', 'sw17_182ab', 'sw17_186ab', 'sw19_241ab',
          'sw19_255bc', 'sw19_259ab']
Track = namedtuple('Track', 'time z marks bout flag aligned')
Issue = namedtuple('Issue', 'i bouts depths changes a b')


def load(clicks, archive):
    source.verify(archive, source.ARCHIVE)
    with gzip.open(archive) as f:
        d = table.frame(f.read(235000000), table.AT,
                        ('Deploy', 'datetime', 'sfromtot', 'Session', 'UPAS',
                         'SON', 'depth_first'))
    tags = [g[:8]+s for g in GROUPS for s in g[8:]]
    tracks = {}
    print('Outside sonar list', sorted(set(tags)-source.SONAR))
    print('tag rows unique minutes valid depth-check-n median p90(m)')
    for tag, rows in source.clicks(clicks, tags):
        ix = np.asarray(d['Deploy']) == tag
        if not ix.any():
            print(tag, len(rows), 'no minutes')
            continue
        t, u, z, session, upas, son = [np.asarray(d[k])[ix] for k in
            ('datetime', 'sfromtot', 'depth_first', 'Session', 'UPAS', 'SON')]
        assert np.ptp(t-u) == 0 and np.all(np.diff(t) == 60)
        origin = round(np.median(t-u)*1000)*1000
        utc = np.rint(t*1000).astype(np.int64)*1000
        m = origin+np.unique(np.rint(rows[:, 0]*U).astype(np.int64))
        bout = np.cumsum(np.r_[False, np.diff(m) >= 480*U])
        flag = (~np.isin(upas, ['', 'None']) | (son > 0)
                | np.array([s not in ('Baseline', 'NSF', 'NSS')
                            and not s.startswith('Post') for s in session]))
        valid = (session == 'Baseline') & ~flag & np.isfinite(z)
        n, med, p90 = source.clock(*rows.T, np.c_[u, z])
        print(tag, len(rows), len(m), len(t), valid.sum(), n, f'{med:.3f} {p90:.3f}')
        tracks[tag] = Track(utc, np.where(valid, z, np.nan), m, bout,
                            utc[flag].min(initial=np.iinfo(np.int64).max),
                            n >= 100 and med <= 1 and p90 <= 3)
    return tracks


# Count and copy screens from #5437.
def regular_count(marks, left, right):
    # Only five earlier gaps can matter beyond the left edge.
    start = max(left-5, 0)
    quick = np.diff(marks[start:right]) < 200_000
    if len(quick) < 5:
        return right-left
    starts = np.flatnonzero(np.convolve(quick.astype(int), np.ones(5), 'valid') == 5)
    keep = np.ones(right-start, dtype=bool)
    for i in starts:
        keep[i:i+6] = False
    return int(keep[left-start:].sum())


def duplicate(a, b, width):
    if min(len(a), len(b)) < 5:
        return False
    x, y = [np.lib.stride_tricks.sliding_window_view(np.diff(m), 4) for m in (a, b)]
    i, j = np.nonzero(abs(a[:-4, None]-b[None, :-4]) <= width*U)
    return np.any((abs(x[i]-y[j]) <= 2000).all(axis=1))

def window(x, t, raw):
    l, r = x.marks.searchsorted([t-M, t], 'right')
    if not l or t-M-x.marks[l-1] > 5*U or t-x.marks[r-1] > 5*U:
        return
    count = r-l if raw else regular_count(x.marks, l, r)
    return x.bout[r-1], count, x.marks[l:r]


def issues(a, b, counts, shift, raw, width):
    for i, t in enumerate(b.time):
        j = a.time.searchsorted(t-shift, 'right')-1
        if (i < 6 or j < 1 or t-shift-a.time[j] >= M
                or not np.isfinite(b.z[i-6:i+1]).all()
                or not np.isfinite(a.z[j-1:j+1]).all()):
            counts['history'] += 1
            continue
        z, prev = (a.z[j], b.z[i]), (a.z[j-1], b.z[i-1])
        if min(*z, *prev) < 100:
            counts['shallow'] += 1
            continue
        x, y = window(a, t-shift, raw), window(b, t, raw)
        if not x or not y:
            counts['marks'] += 1
            continue
        if duplicate(x[2]+shift, y[2], width):
            counts['copy'] += 1
            continue
        counts['eligible'] += 1
        yield Issue(i, (x[0], y[0]), z, np.subtract(z, prev), x[1], y[1])


def pairs(stream, separation):
    pool = []
    for x in stream:
        pool = [y for y in pool if x.i-y.i <= 15]
        for k in reversed(range(len(pool))):
            y = pool[k]
            if (x.i-y.i >= separation and x.bouts == y.bouts
                    and abs(x.a-y.a) >= 10 and abs(x.b-y.b) <= 20
                    and max(abs(np.subtract(x.depths, y.depths))) <= 100
                    and max(abs(x.changes-y.changes)) <= 30):
                pool.pop(k)
                yield (x, y) if x.a > y.a else (y, x)
                break
        else:
            pool.append(x)


def grade(z, i):
    step = np.diff(z[i-6:i+4]).reshape(3, 3)
    return (abs(step).sum(axis=1)-abs(step.sum(axis=1)))/2


def fmt(row):
    return ' '.join(f'{x:.3f}' for x in row)


def run(name, tracks, shift=0, raw=False, width=2.5, before=False, strict=False, late=False, separation=3):
    blocks = []
    total = Counter()
    detail = name == 'primary'
    print(name)
    if detail:
        print('A>B ticks history shallow marks copy eligible matched lost complete mean')
    for g in GROUPS:
        tags = [g[:8]+s for s in g[8:]]
        if not all(k in tracks for k in tags):
            continue
        stop = min(tracks[k].flag for k in tags) if before else np.inf
        rows = []
        for ka, kb in permutations(tags, 2):
            a, b = tracks[ka], tracks[kb]
            if strict and not (a.aligned and b.aligned):
                continue
            delta = 150*((ka == "sw19_259a")-(kb == "sw19_259a")) if late else shift
            c = Counter(ticks=len(b.time))
            direction = []
            for h, l in pairs(issues(a, b, c, delta*U, raw, width), separation):
                c['matched'] += 1
                end = max(h.i, l.i)+3
                if (end >= len(b.z) or b.time[end] >= stop or
                        any(not np.isfinite(b.z[x.i+1:x.i+4]).all() for x in (h, l))):
                    c['lost'] += 1
                    continue
                diff = grade(b.z, h.i)-grade(b.z, l.i)
                score = diff[2]-diff[1]
                rows.append((*diff, score))
                direction.append(score)
                c['complete'] += 1
                if detail and (g.startswith('sw05') or score < 0 and min(direction[:-1], default=0) >= 0):
                    print('case', ka, kb, 'high/low B indices, A B counts, three grades',
                          *[(int(x.i), int(x.a), int(x.b), fmt(grade(b.z, x.i))) for x in (h, l)])
            total.update(c)
            if detail:
                print(ka+'>'+kb, *(c[k] for k in
                      'ticks history shallow marks copy eligible matched lost complete'.split()),
                      fmt([np.mean(direction)]) if direction else '-')
        if rows:
            avg = np.mean(rows, axis=0)
            blocks.append(avg)
            scores = np.array(rows)[:, -1]
            print(g[:8], len(rows), 'positive negative', sum(scores > 0), sum(scores < 0),
                  'past current future net', fmt(avg))
        else:
            print(g[:8], 'empty')
    print('total', *sorted(total.items()))
    if blocks:
        v = np.array(blocks)[:, -1]
        print('equal groups', fmt(np.mean(blocks, axis=0)))
        if detail:
            print('omit in order', fmt((v.sum()-v)/(len(v)-1)))
            null = [abs(np.dot(v, sign)) for sign in product([-1, 1], repeat=len(v))]
            print('two-sided', sum(np.array(null) >= abs(v.sum())-1e-9), '/', len(null))


if __name__ == '__main__':
    data = load(*sys.argv[1:])
    run('primary', data)
    for lag in (-60, 60, -300, 300):
        run(f'shift {lag}', data, shift=lag)
    run('raw', data, raw=True)
    run('wide', data, width=10)
    run('before', data, before=True)
    run('depth agreement', data, strict=True)
    run('259a later by 150 s', data, late=True)
    for lag in (-15, 15):
        run(f'shift {lag}', data, shift=lag)
    for gap in (6, 9):
        run(f'spacing {gap}', data, separation=gap)
