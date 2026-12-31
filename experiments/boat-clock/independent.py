"""Separate count of C optima and the two required marks on tags A and B."""
import csv
import sys
from bisect import bisect_left, bisect_right
from fractions import Fraction as F
from hashlib import file_digest
from itertools import combinations
from pathlib import Path

import openpyxl

S19A = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
S120 = '8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e'
S429C = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'


def verify(path, digest):
    with path.open('rb') as f:
        if file_digest(f, 'sha256').hexdigest() != digest:
            raise ValueError(path.name)
    return path


def read(book, table, external):
    with verify(table, S19A).open(encoding='utf-8-sig', newline='') as f:
        rows = dict(enumerate(csv.DictReader(f), 2))
    marks, camera = {}, {}
    for label, early, late, clock in [('A', 2163, 2166, 8*3600+54*60+11),
                                       ('B', 2451, 2453, 9*3600+18*60+20)]:
        ts = []
        for i, n in [(early, 14), (late, 15)]:
            row = rows[i]
            assert row['Tag'] == 'sw090'+label.lower() and int(row['nClicks']) == n
            ts.append(F(row['TsTo']))
            for j in range(1, n):
                dt = F(row['ICI'+str(j)])
                assert dt > 0
                ts.append(ts[-1]+dt)
        marks[label] = [x-ts[12] for x in ts]
        camera[label] = ts[12]+clock
    base = camera['A']-(10*3600+14*60)
    with verify(external, S429C).open('rb') as f:
        near = sorted(F(s.split()[1].decode('ascii'))-base for s in f if b'"sw15_090c"' in s)
    outside, hidden = [], []
    for x in near:
        if abs(x) <= 120:
            seq = hidden if -20 <= x <= 30 else outside
            t = round(1000*x)
            if not seq or t >= seq[-1]+40:
                seq.append(t)
    wb = openpyxl.load_workbook(verify(book, S120), read_only=True, data_only=True)
    boats = {k: set() for k in ['195623', '165950']}
    for _, mode, _, name, t, *_ in wb['F&U'].iter_rows(min_row=2, values_only=True):
        name = str(name).strip()
        if (str(mode).strip().upper().startswith('S') and name.startswith('D15_20150331_')
                and name[-6:] in boats and t is not None and t >= 0):
            boats[name[-6:]].add(F(str(t)))
    wb.close()
    return marks, camera, outside, hidden, {k: sorted(x) for k, x in boats.items()}


def bit_score(tag, boat, stop, eps=10):
    """Count hits for every d in [0, stop] at once using bits of Python integers."""
    pad = max(eps, -min(tag))
    cover = 0
    for x in boat:
        cover |= ((1 << (2*eps+1))-1) << (x+pad-eps)
    # Bit d is set if at least one boat detection covers this tag mark.
    # Add these binary values, carrying into the next plane independently at each d.
    planes = []
    domain = (1 << (stop+1))-1
    for t in tag:
        carry = (cover >> (pad+t)) & domain
        i = 0
        while carry:
            if i == len(planes):
                planes.append(carry)
                break
            planes[i], carry = planes[i] ^ carry, planes[i] & carry
            i += 1
    # Keep all ties, inspecting the most significant bit first.
    win, score = domain, 0
    for plane in reversed(planes):
        score *= 2
        if plane & win:
            win &= plane
            score += 1
    return score, win


def direct(t, b, d):
    return [bisect_right(b, x+d+10) > bisect_left(b, x+d-10) for x in t]


def scale(xs, r):
    return [round(x*F(10**6+r, 1000)) for x in xs]


def search(tag, xs):
    stop = round(1000*xs[-1])
    best = -1
    for r in range(-4000, 4001, 100):
        b = scale(xs, r)
        n, mask = bit_score(tag, b, stop)
        if r == 0:
            fixed = n
        for d in [(mask & -mask).bit_length()-1, mask.bit_length()-1]:
            assert sum(direct(tag, b, d)) == n
        if n > best:
            ties, best = [], n
        if n == best:
            while mask:
                ties.append((r, (mask & -mask).bit_length()-1))
                mask &= mask-1
    r, d = min(ties, key=lambda p: (abs(p[0]), p))
    lo, hi = zip(*ties)
    print('hits zero-rate winner-r-d extrema-r extrema-d ties',
          best, fixed, r, d, min(lo), max(lo), min(hi), max(hi), len(ties))
    return ties


def required(tag, boat, indices, eps):
    """Longest ordered match with no skip at either required tag position."""
    prev = [0]*(len(boat)+1)
    for i, t in enumerate(tag):
        row = [-len(tag)-1] if i in indices else [prev[0]]
        for j, b in enumerate(boat, 1):
            val = row[-1]
            if i not in indices:
                val = max(val, prev[j])
            if abs(t-b) <= eps:
                val = max(val, 1+prev[j-1])
            row.append(val)
        prev = row
    return max(0, prev[-1])


def forced(times, xs, limit=None):
    # 0.1 microsecond grid. A pair works if its closed offset intervals overlap.
    u, eps = 10**7, 50000
    t, b = ([round(x*u) for x in seq] for seq in (times, xs))
    intervals = set()
    n = 0
    for x, y in combinations(b, 2):
        lo, hi = max(x-t[12], y-t[14])-eps, min(x-t[12], y-t[14])+eps
        if limit is not None:
            lo, hi = max(lo, (limit-5000)*10000), min(hi, (limit+5000)*10000)
        if lo <= hi:
            intervals.add((lo, hi))
            n += 1
    # Only a contact onset can raise the optimum. Include clipped left boundaries.
    starts = {lo for lo, _ in intervals}
    for lo, hi in intervals:
        for z in t:
            for j in range(bisect_left(b, lo+z+eps), bisect_right(b, hi+z+eps)):
                starts.add(b[j]-z-eps)
    best = 0
    for d in starts:
        window = b[bisect_left(b, d+t[0]-eps):bisect_right(b, d+t[-1]+eps)]
        best = max(best, required([x+d for x in t], window, {12, 14}, eps))
    assert bool(n) == (best >= 2)
    return n, best


def test():
    total = 0
    for k in range(1, 5):
        for b in combinations(range(7), k):
            for t in ([-2, -1, 0, 2], [0, 1, 2], [-3, 2], [3, 4]):
                for e in range(3):
                    for start, stop in ((0, 8), (1, 5), (0, 0), (8, 8)):
                        scores = [sum(any(abs(x-y-d) <= e for x in b) for y in t)
                                  for d in range(start, stop+1)]
                        shifted = [q+start for q in t]
                        value, mask = bit_score(shifted, b, stop-start, e)
                        assert value == max(scores)
                        assert mask == sum(1 << i for i, v in enumerate(scores) if v == value)
                        total += 1
                    # Exhaust ordered subsequences on each side, including ties.
                    req = {0, len(t)-1}
                    want = max((m for m in range(2, min(len(t), k)+1)
                                for ix in combinations(range(len(t)), m) if req <= set(ix)
                                for ys in combinations(b, m)
                                if all(abs(t[i]-y) <= e for i, y in zip(ix, ys))), default=0)
                    assert required(t, b, req, e) == want
    print('small shift tests, required-match tests', total, total//4)


def main(book, table, external):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    test()
    marks, camera, outside, hidden, boats = read(book, table, external)
    split = bisect_left(outside, 0)
    print('C outside, before, after, hidden', len(outside), split, len(outside)-split, len(hidden))
    for name, xs in boats.items():
        for sign in (1, -1):
            print('file', name, 'orientation', sign, 'boat times', len(xs))
            optima = search([sign*t for t in outside], xs)
            if name == '195623' and sign == 1:
                for r, d in optima:
                    b = scale(xs, r)
                    hits = direct(outside, b, d)
                    print('r d earlier later hidden', r, d, sum(hits[:split]), sum(hits[split:]),
                          sum(direct(hidden, b, d)))
        for tag in ('A', 'B'):
            print('forced', tag, 'pairs best', *forced(marks[tag], xs))
            if name == '195623':
                start = 97170+round(1000*(camera[tag]-camera['A']))
                shifted = [x*F(9998, 10000) for x in xs]
                print('within 5 s', tag, 'pairs best', *forced(marks[tag], shifted, start))


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
