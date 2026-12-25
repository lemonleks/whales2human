"""Second and third question. Rules in plan.md. Standard library only.

  python3 -I compare.py REPO list out.csv sheet.txt        matched studies in a mixed order, the order of plan and result not shown
  python3 -I compare.py REPO yes out.csv verdicts.csv      yes rates of late plans against matched early ones
  python3 -I compare.py REPO fetch out.csv DIR             GitHub's own list of pushes for the drawn branches (public, read only)
  python3 -I compare.py REPO public out.csv DIR            was the plan on GitHub in an earlier push than the result?
"""
import collections
import csv
import datetime
import hashlib
import json
import os
import random
import re
import statistics
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import order as O  # noqa: E402


def rank(salt, s):
    return hashlib.sha256((salt + s).encode()).hexdigest()


def matched(rows, h, most=150):
    """Late studies in hash order, each with the unused early study of the same contributor whose plan is nearest in time."""
    when = {r['study']: h.when[h.index_short[r['P']]] for r in rows if r.get('P')}
    late = sorted((r for r in rows if r['order'] in ('same', 'later')), key=lambda r: rank('late ', r['study']))
    early = collections.defaultdict(list)
    for r in rows:
        if r['order'] == 'first':
            early[r['owner'].lower()].append(r)
    got, alone = [], 0
    for r in late:
        if len(got) == most:
            break
        free = early[r['owner'].lower()]
        if not free:
            alone += 1
            continue
        m = min(free, key=lambda x: (abs(when[x['study']] - when[r['study']]), x['study']))
        free.remove(m)
        got.append((r, m))
    return got, alone, len(late)


def headline(h, table, s, text):
    own = sorted(table[s]['page'], key=lambda f: (f.startswith('experiments/'), len(f)))
    for f in own:
        t = text[h.now[f]]
        title = next((x for x in t.split('\n') if x.startswith('# ')), '')
        bold = re.findall(r'\*\*([^*]{12,}?)\*\*', t)[:3]
        return f"{f.split('/')[0]}/{f.split('/')[1] if f.count('/') > 1 else ''} | {title[:200]} | " + ' // '.join(re.sub(r'\s+', ' ', b)[:260] for b in bold)
    return '(no page)'


def yes_rates(pairs_, marks):
    rnd = random.Random(20261225)
    by, used, other, cells = collections.defaultdict(list), 0, 0, collections.Counter()
    for a, b in pairs_:
        x, y = marks[O.key(a['study'])], marks[O.key(b['study'])]
        cells['late', x] += 1
        cells['early', y] += 1
        if 'other' in (x, y):
            other += 1
            continue
        used += 1
        by[a['owner'].lower()].append((x == 'yes') - (y == 'yes'))
    print('marks', dict(cells))
    n = sum(map(len, by.values()))
    seen = sum(map(sum, by.values())) / n
    parts = [(sum(v), len(v)) for v in by.values()]
    hit = sum(abs(sum(p if rnd.random() < .5 else -p for p, _ in parts)) / n >= abs(seen) - 1e-12 for _ in range(20000))
    boot = []
    for _ in range(10000):
        d = rnd.choices(parts, k=len(parts))
        boot.append(sum(p for p, _ in d) / sum(m for _, m in d))
    boot.sort()
    low, high = boot[250], boot[9749]
    p = (hit + 1) / 20001
    print(f'pairs used {n}, left out as neither yes, no nor undecided {other}, contributors {len(by)}, largest {max(m for _, m in parts)}')
    print(f'yes, late minus early: {100 * seen:+.1f} points ({100 * low:+.1f} to {100 * high:+.1f}), p {p:.4f}')
    print('late plans say yes more often:', 'not scored, fewer than 60 pairs' if n < 60 else
          'yes' if seen > 0 and p < .05 else 'no' if high < .10 else 'undecided')


def drawn(rows):
    f = sorted((r for r in rows if r['order'] == 'first' and r['pr']), key=lambda r: rank('public ', r['study']))[:40]
    g = sorted((r for r in rows if r['order'] in ('same', 'later') and r['pr']), key=lambda r: rank('public ', r['study']))[:15]
    return f + g


def fetch(rows, folder):
    os.makedirs(folder, exist_ok=True)
    for r in drawn(rows):
        to = os.path.join(folder, O.key(r['study']) + '.json')
        if os.path.exists(to):
            continue
        url = f"https://api.github.com/repos/{r['owner']}/whales2human/activity?per_page=100&ref=refs/heads/{r['branch']}"
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'research-script'}), timeout=30).read()
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                print('limit reached, run again later')
                return
            data = json.dumps({'error': e.code}).encode()
        open(to, 'wb').write(data)
        time.sleep(1)


def public(rows, h, folder):
    tally, wait, gap = collections.Counter(), [], []
    for r in drawn(rows):
        f = os.path.join(folder, O.key(r['study']) + '.json')
        if not os.path.exists(f):
            tally[r['order'], 'not fetched'] += 1
            continue
        d = json.load(open(f))
        if not isinstance(d, list) or not d:
            tally[r['order'], 'branch or list gone'] += 1
            continue
        P, R = h.index_short[r['P']], h.index_short[r['R']]
        d = sorted(d, key=lambda x: x['timestamp'])
        has = lambda x, c: x['after'] in h.index and (h.index[x['after']] == c or h.is_before(c, h.index[x['after']]))
        p, q = next((x for x in d if has(x, P)), None), next((x for x in d if has(x, R)), None)
        lost = any(x['after'] not in h.index and set(x['after']) != {'0'} for x in d)
        if p is None or q is None:
            tally[r['order'], 'commits not in the list'] += 1
            continue
        t = lambda x: datetime.datetime.fromisoformat(x['timestamp'].replace('Z', '+00:00')).timestamp()
        kind = 'plan in an earlier push' if t(p) < t(q) else 'result in an earlier push' if t(q) < t(p) else 'one push'
        tally[r['order'], kind + (', branch was rewritten' if lost else '')] += 1
        gap.append((t(p) - h.when[P]) / 60)
        if r['order'] == 'first':
            wait.append((t(q) - t(p)) / 60)
            tally['first', 'plan public before the commit time of the result' if t(p) <= h.when[R] else 'plan public only after that time'] += 1
    for k in sorted(tally):
        print(k[0], '|', k[1], '|', tally[k])
    if gap:
        g = sorted(gap)
        print(f'minutes from the commit time of the plan to its push: middle {statistics.median(g):.1f}, longest {g[-1]:.0f}, under 0: {sum(x < 0 for x in g)}, of {len(g)}')
    if wait:
        print(f'minutes between the two pushes, plan first in the history: middle {statistics.median(wait):.1f}, of {len(wait)}')


if __name__ == '__main__':
    root, what, table = sys.argv[1:4]
    rows = list(csv.DictReader(open(table)))
    if what == 'fetch':
        fetch(rows, sys.argv[4])
        sys.exit()
    H = O.History(root, O.AT)
    H.index_short = {n[:12]: i for i, n in enumerate(H.names)}
    if what == 'public':
        public(rows, H, sys.argv[4])
        sys.exit()
    got, alone, late = matched(rows, H)
    print('late studies', late, 'pairs', len(got), 'late without an early one by the same contributor', alone)
    if what == 'list':
        T, _ = O.pairs(H)
        names = [r['study'] for p in got for r in p]
        text = H.blobs({H.now[f] for s in names for f in T[s]['page']})
        names.sort(key=lambda s: rank('mix ', s))
        with open(sys.argv[4], 'w') as f:
            for s in names:
                f.write(f'{O.key(s)} {headline(H, T, s, text)}\n')
    elif what == 'yes':
        yes_rates(got, {r['key']: r['verdict'] for r in csv.DictReader(open(sys.argv[4]))})
