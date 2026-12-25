"""Checks chosen after the count. Standard library only.

  python3 -I after.py REPO late out.csv late-marks.csv   the count again with the hand reading of every study outside "first"
  python3 -I after.py REPO fetch out.csv DIR             pushes of the next 58 studies with the plan first, same hash order
  python3 -I after.py REPO public out.csv DIR            all fetched studies together
"""
import collections
import csv
import json
import math
import os
import random
import re
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compare as C  # noqa: E402
import order as O  # noqa: E402


def wilson(k, n):
    z, p = 1.96, k / n
    m, w = (p + z * z / (2 * n)) / (1 + z * z / n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return f'{k} of {n}, {100 * p:.0f}% ({100 * (m - w):.0f} to {100 * (m + w):.0f})'


def redrawn(name, by):
    """Share with every contributor alike, and its range when whole contributors are redrawn."""
    m, rnd = [statistics.mean(v) for v in by.values()], random.Random(1)
    b = sorted(statistics.fmean(rnd.choices(m, k=len(m))) for _ in range(10000))
    print(f'every contributor alike, {name}: {100 * statistics.mean(m):.2f}% of {len(m)}, contributors redrawn {100 * b[250]:.1f} to {100 * b[9749]:.1f}%,',
          f'under 90% in {sum(x < .9 for x in b) / 100:.0f}% of draws')


def late(rows, marks):
    m = {r['key']: r for r in csv.DictReader(open(marks))}
    got = [r for r in rows if r['order'] != 'no result found']
    cross, now = collections.Counter(), []
    for r in got:
        k = O.key(r['study'])
        hand = m[k]['by_hand'] if r['order'] != 'first' else 'first'
        if r['order'] != 'first':
            cross[r['order'], hand] += 1
        now.append((r['owner'].lower(), hand))
    for k in sorted(cross):
        print(f'program {k[0]:12s} by hand {k[1]:24s} {cross[k]}')
    print('reasons', dict(collections.Counter(x['why'] for x in m.values())))
    now = [x for x in now if x[1] != 'no result yet']
    c = collections.Counter(h for _, h in now)
    n = sum(c.values())
    print('corrected', dict(c), f"first {100 * c['first'] / n:.1f}% of {n}")
    by = collections.defaultdict(list)
    for o, h in now:
        by[o].append(h == 'first')
    raw = collections.defaultdict(list)
    for r in got:
        raw[r['owner'].lower()].append(r['order'] == 'first')
    redrawn('program', raw)
    redrawn('after the hand reading', by)
    print('contributors with any study outside first, by hand', sum(not all(v) for v in by.values()))
    lead = [int(r['lead']) for r in rows if r['order'] == 'first']
    print('first in the history, seconds to the result: under 10 s', sum(x < 10 for x in lead), 'under 60 s', sum(x < 60 for x in lead),
          'an hour or more', sum(x >= 3600 for x in lead), 'of', len(lead))
    text = collections.Counter(r['text'] for r in rows if r['order'] == 'first')
    print('plans touched after the result', wilson(sum(text.values()) - text['none'], sum(text.values())), dict(text))


def more(rows):
    f = sorted((r for r in rows if r['order'] == 'first' and r['pr']), key=lambda r: C.rank('public ', r['study']))
    return f[40:98]


CLAIM = re.compile(r'(?:plan|rule|program)[^.\n]{0,80}\b(?:public|pushed|published)\b[^.\n]{0,40}\bbefore\b|\bbefore\b[^.\n]{0,40}\bpublic\b', re.I)


def said(rows, h, folder):
    """Pushes by contributor, and what plans and pages say about being public."""
    table, _ = O.pairs(h)
    by, claim = collections.defaultdict(list), collections.Counter()
    for r in C.drawn(rows):
        if r['order'] != 'first':
            continue
        d = sorted(json.load(open(os.path.join(folder, O.key(r['study']) + '.json'))), key=lambda x: x['timestamp'])
        P, R = h.index_short[r['P']], h.index_short[r['R']]
        t = [next(x['timestamp'] for x in d if x['after'] in h.index and (h.index[x['after']] == c or h.is_before(c, h.index[x['after']])))
             for c in (P, R)]
        early = t[0] < t[1]
        by[r['owner'].lower()].append(early)
        x = table[r['study']]
        text = h.blobs(h.now[f] for f in [x['plan']] + x['page'])
        words = ' '.join(text.values())
        claim['not public' if O.LATE.search(words) else 'public before' if CLAIM.search(words) else 'nothing', early] += 1
    n = sum(map(len, by.values()))
    print('earlier push', wilson(sum(map(sum, by.values())), n), '| contributors', len(by), 'largest', max(map(len, by.values())),
          f'| every contributor alike {100 * statistics.mean(statistics.mean(v) for v in by.values()):.0f}%')
    rnd = random.Random(1)
    b = sorted((lambda d: sum(map(sum, d)) / sum(map(len, d)))(rnd.choices(list(by.values()), k=len(by))) for _ in range(5000))
    print(f'range when whole contributors are redrawn {100 * b[125]:.0f} to {100 * b[4874]:.0f}%')
    print('contributors all earlier', sum(all(v) for v in by.values()), 'none earlier', sum(not any(v) for v in by.values()))
    for k in sorted(claim):
        print('plan or page says:', k[0], '| plan in an earlier push', k[1], '|', claim[k])


if __name__ == '__main__':
    root, what, table = sys.argv[1:4]
    rows = list(csv.DictReader(open(table)))
    if what == 'late':
        late(rows, sys.argv[4])
    else:
        old = C.drawn(rows)
        C.drawn = lambda rows: more(rows) if what == 'fetch' else old + more(rows)
        if what == 'fetch':
            C.fetch(rows, sys.argv[4])
        else:
            H = O.History(root, O.AT)
            H.index_short = {n[:12]: i for i, n in enumerate(H.names)}
            C.public(rows, H, sys.argv[4])
            said(rows, H, sys.argv[4])
