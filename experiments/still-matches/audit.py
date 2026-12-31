"""Independent raw recount, certificate checks, and a bound without an MILP solver."""
import csv
import hashlib
import itertools as it
import re
import sys
from collections import defaultdict, namedtuple
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path
from statistics import fmean

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
Row = namedtuple('Row', 'line tag day t flag z b r')


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        header, *rows = csv.reader(f)
    return [dict(zip(header, fields, strict=True)) for fields in rows]


def recount(folder):
    for name, directory in [('inputs', folder), ('repo', ROOT)]:
        for entry in (HERE / (name+'.sha256')).read_text().splitlines():
            digest, rel = entry.split()
            with (directory / rel).open('rb') as f:
                assert hashlib.file_digest(f, 'sha256').hexdigest() == digest
    # Find the original files from #5072 separately from the manifest under test.
    raw = (HERE.parent / 'still-listener-coda/plan.md').read_text()
    entries = re.findall(r'`([^`]+\.(?:mat|csv))` \| `([a-f0-9]{64})`', raw)
    assert len(entries) == 23
    paths = []
    for name, pin in entries:
        path = folder / ('S19A' if name.endswith('.csv') else '') / name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == pin
        paths.append(path)
    table, = (p for p in paths if p.suffix == '.csv')
    codas = read(table)
    spans = {row['tag']: row for row in read(HERE.parent / 'behaviour-labels/deployments.csv')}
    faults = read(HERE.parent / 'pressure-faults/faults.csv')
    segment = (ROOT / 'tools/s06.py').read_text().split('\nEND = {')[1].split('}')[0]
    ends = dict(re.findall(r'"(sw\d+_\d+\w)": (\d+)', segment))
    assert len(ends) == 25
    rows = {}
    for path in paths:
        if path == table:
            continue
        key = path.stem.split('prh')[0]
        tag = 'sw'+key.split('_')[1]
        day = date(2000+int(key[2:4]), 1, 1)+timedelta(days=int(tag[2:5])-1)
        m = loadmat(path, squeeze_me=True, variable_names=['p', 'fs'])
        f, z = m['fs'], m['p'].astype('float64')
        if key in ends:
            z = z[:int(int(ends[key])*f)]
        valid = np.isfinite(z)
        for fault in faults:
            if fault['tag'] == key:
                i, j = [round(float(fault[k])*f) for k in ('start_s', 'end_s')]
                valid[max(0, i-round(f)):j+round(f)+1] = False
        on, off = [float(spans[key][k]) for k in ('on_whale_s', 'off_whale_s')]
        for i, mark in enumerate(codas, 2):
            if mark['Tag'] != tag or float(mark['nClicks']) < 3 or not mark['Focal']:
                continue
            t = float(mark['TsTo']) + float(mark['Duration'])
            low, high = t-30, t+30
            if low < on or high >= off or low < 0 or high*f >= len(valid):
                continue
            if tag == 'sw078c' and high >= 16346 or tag == 'sw091a' and low <= 6432 <= high:
                continue
            if not valid[int(low*f):int(high*f)+1].all():
                continue
            times = np.r_[low, np.arange(np.ceil(low), np.floor(t)+1), t]
            prior = z[(times*f).astype(int)]
            if np.ptp(prior) > 2 or (prior < 10).any() or (prior > 400).any():
                continue
            a, b, c = map(float, z[(np.array([low, t, high])*f).astype(int)])
            rows[i] = Row(i, tag, str(day), t, int(float(mark['Focal'])), b, b-a, c+a-2*b)
    return rows


def limits(pairs):
    return tuple(sum(round(abs(getattr(x, f)-getattr(y, f))*s) for x, y in pairs)
                 for f, s in [('b', 10**6), ('z', 10**6), ('t', 1000)])


def effects(pairs):
    return (fmean(x.r-y.r for x, y in pairs), fmean(abs(y.r)-abs(x.r) for x, y in pairs))


def check(pairs, bound=None):
    t = sorted(x.t for x in it.chain.from_iterable(pairs))
    return (all(a.tag == b.tag and a.flag == 0 and b.flag == 1 and abs(a.z-b.z) <= 20
                for a, b in pairs)
            and all(y-x >= 60 for x, y in it.pairwise(t))
            and (bound is None or all(v <= u for v, u in zip(limits(pairs), bound))))


def mean_dates(pairs):
    by = defaultdict(lambda: defaultdict(list))
    for a, b in pairs:
        by[a.day][a.tag].append((a, b))
    return tuple(fmean(fmean(effects(v)[k] for v in tags.values()) for tags in by.values())
                 for k in (0, 1))


def relax(rows, count, stat, sign):
    # Retain only the two quotas and global separation. Take or leave the next
    # end. Even unmatched schedules are allowed, so minima can only get lower.
    timeline = sorted(rows, key=lambda x: x.t)
    n = len(rows)
    after = [next((j for j in range(i+1, n) if timeline[j].t-x.t >= 60), n)
             for i, x in enumerate(timeline)]

    @lru_cache(None)
    def best(i, a, b):
        if a == b == 0:
            return 0
        if i == n or min(a, b) < 0:
            return float('inf')
        x = timeline[i]
        contribution = (1-2*x.flag)*(x.r if stat == 0 else -abs(x.r))
        take = sign*contribution+best(after[i], a-(x.flag == 0), b-x.flag)
        return min(take, best(i+1, a, b))

    return sign*best(0, count, count)/count


def main(folder):
    rows = recount(folder)
    print('raw eligible', len(rows), '0', sum(e.flag == 0 for e in rows.values()))
    text = (HERE / 'results.txt').read_text().splitlines()
    by = defaultdict(dict)
    original = []
    for line in text:
        if not line.startswith('witness ') or line.startswith('witness schedule'):
            continue
        _, name, tag, r, h, d, u, b, z, lag, *keys = line.split()
        pairs = [tuple(rows[int(x)] for x in s.split('/')) for s in keys]
        assert all(x.tag == tag for x, y in pairs)
        assert check(pairs)
        rc, hc = effects(pairs)
        vals = [rc, hc, (rc-hc)/2, (rc+hc)/2]
        assert np.allclose(vals, list(map(float, [r, h, d, u])), rtol=0, atol=5.1e-7)
        for f, val in [('b', b), ('z', z), ('t', lag)]:
            assert abs(sum(abs(getattr(x, f)-getattr(y, f)) for x, y in pairs)-float(val)) < 5.1e-7
        by[tag][name] = pairs
        if name == 'parent':
            original.extend(pairs)
    expected = (HERE.parent / 'still-bouts/verify.txt').read_text().splitlines()
    assert sorted(f'{a.line}-{b.line}' for a, b in original) == sorted(
        w for line in expected if ' pairs ' in line for w in line.split()[2:])
    assert len(by) == 6 and len(original) == 15
    # Recount the claim about deletions without replacing any end (#5277).
    dates = sorted(set(x.day for x, _ in original))
    choices = [[p for p in original if p[0].day == day] for day in dates]
    subsets = [list(it.chain.from_iterable(it.combinations(v, k) for k in range(1, len(v)+1)))
               for v in choices]
    scores = [mean_dates(list(it.chain.from_iterable(combo))) for combo in it.product(*subsets)]
    print('fixed subsets', len(scores), 'min R H', *(f'{min(s):.6f}' for s in zip(*scores)))
    assert len(scores) == 6885 and all(min(t) > 0 for t in scores)

    lower = defaultdict(list)
    print('tag feasible guarded forced_lines relaxed_R_min relaxed_R_max')
    for tag, schedules in sorted(by.items()):
        base = schedules['parent']
        cap = limits(base)
        k = len(base)
        candidates = [e for e in rows.values() if e.tag == tag]
        assert len(schedules) == 10
        for name, pairs in schedules.items():
            assert len(pairs) == k and check(pairs, None if name.startswith('free') else cap)
        free = [(a, b) for a, b in it.product(candidates, repeat=2) if check([(a, b)])]
        assert f'edges {tag} {len(free)}' in text
        for j, metric in enumerate('RH'):
            for direction, sign in [('min', 1), ('max', -1)]:
                value = effects(schedules['free-'+metric+direction])[j]
                bound = relax(candidates, k, j, sign)
                assert sign*(value-bound) >= -1e-8
        lo, hi = [relax(candidates, k, 0, sign) for sign in (1, -1)]
        if k <= 2:
            allsets = [p for p in it.combinations(free, k) if check(p)]
            guarded = [p for p in allsets if check(p, cap)]
            for prefix, sets in [('guard', guarded), ('free', allsets)]:
                for j, metric in enumerate('RH'):
                    for fun in [min, max]:
                        best = fun(effects(p)[j] for p in sets)
                        val = effects(schedules[prefix+'-'+metric+fun.__name__])[j]
                        assert abs(val-best) <= .0000021
            assert min(limits(p)[0] for p in guarded) == limits(schedules['trend'])[0]
            forced = set.intersection(*[{x.line for x in it.chain.from_iterable(p)} for p in guarded])
            label = f'{len(allsets)} {len(guarded)} '+(','.join(map(str, sorted(forced))) or '-')
            lo_guard = min(effects(p)[0] for p in guarded)
        else:
            label = 'not-enumerated'
            lo_guard = lo
        print(tag, label, f'{lo:.6f} {hi:.6f}')
        lower[base[0][0].day].append(lo_guard)
    print('lower R, relaxed large tag only', f'{fmean(map(fmean, lower.values())):.6f}')
    for name in sorted(by[original[0][0].tag]):
        pairs = [p for block in by.values() for p in block[name]]
        r, h = mean_dates(pairs)
        assert any(s.startswith(f'overall {name} {r:.6f} {h:.6f} ') for s in text)
        print('checked', name, f'{r:.6f} {h:.6f}')
    # Only after the independent pass compare every eligible line with the main reader.
    sys.path.insert(0, str(HERE))
    import pool
    candidates, _ = pool.load(folder, verbose=False)
    assert len(rows) == len(candidates) and rows.keys() == {c.line for c in candidates}
    for c in candidates:
        a = rows[c.line]
        assert (a.tag, a.day, a.t, a.flag) == (c.tag, c.day, c.t, c.role)
        assert max(abs(a.r-c.r), abs(a.b-c.b), abs(a.z-c.z)) < 1e-9
    print('all keys, labels, depths, trends and residuals agree')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
