"""Paired neighbors and a third witness. Python 3.11+ standard library."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D, getcontext
from functools import lru_cache
from hashlib import sha256
from itertools import accumulate, combinations
from pathlib import Path
from runpy import run_path
as_published = run_path(str(Path(__file__).resolve().parents[2] / 'tools/as_published.py'))['as_published']
import csv
import io
import sys

getcontext().prec = 80
TOL = D('0.005')
GUARD = D('0.400')
FILES = {
    'S19A': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'coda-pairs.csv': '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b',
    'encounters.csv': '16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21',
    'known-faults.csv': '54864a47240eaf80df818539d0e5b7bc33b62a68853243b73a6e3b44582fd1fb',
}


def data(path, key):
    raw = as_published(path, FILES[key]).read_bytes()
    if key != 'S19A':
        raw = raw.replace(b'\r\n', b'\n')
    if sha256(raw).hexdigest() != FILES[key]:
        raise ValueError(f'Check version of {key}')
    return list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))


@dataclass(frozen=True)
class Mark:
    start: D
    run: int
    clicks: tuple

    @property
    def ok(self):
        return bool(self.clicks)


def rows(path):
    tags = defaultdict(list)
    for line, r in enumerate(data(path, 'S19A'), 2):
        tags[r['Tag']].append((D(r['TsTo']), line, r))
    # Identify the affected view only. Neither roles nor caller IDs are scores.
    def bit(row):
        return D(row['Focal']) if row['Focal'] else None

    (cut,) = [t for t, seq in tags.items() if sum(bit(r) == 1 for _, _, r in seq) == 50
              and Counter(bit(r) for s, _, r in seq if s >= 30625) == {0: 34, 1: 25}]
    views, index = {}, {}
    for tag, seq in tags.items():
        marks = views[tag] = []
        counts = Counter(s for s, _, _ in seq)
        last, run = None, 0
        for s, line, r in sorted(seq):
            if last != r['REC']:
                run += 1
            last = r['REC']
            n = D(r['nClicks'] or '0')
            clicks = ()
            if (n == int(n) and 3 <= n <= 41 and counts[s] == 1
                    and (tag != cut or s < 30625)):
                gaps = [D(r[f'ICI{i}'] or '0') for i in range(1, int(n))]
                if min(gaps) >= D('0.015'):
                    clicks = tuple(accumulate(gaps, initial=D(0)))
            index[line] = tag, len(marks)
            marks.append(Mark(s, run, clicks))
    return views, index


def inputs(path, tools):
    views, index = rows(path)
    files = {k: data(Path(tools) / k, k) for k in FILES if k != 'S19A'}
    panels = {}
    seen = []
    for r in files['encounters.csv']:
        tags = []
        for v in r['views'].split():
            if v.startswith('S19A:'):
                (tag,) = [t for t in views if t.endswith(v.split(':')[1])]
                tags.append(tag)
        if tags:
            assert r['date'] not in panels and len(tags) <= 3
            panels[r['date']] = r['encounter'], sorted(tags)
            seen.extend(tags)
    assert sorted(seen) == sorted(views)
    links = defaultdict(list)
    for r in files['coda-pairs.csv']:
        if r['table'] != 'S19A':
            continue
        a, i = index[int(r['line'])]
        b, j = index[int(r['other_line'])]
        assert (a, b) == (r['tag'], r['other_tag']) and a != b
        if b < a:
            a, b, i, j = b, a, j, i
        links[a, b].append((i, j, int(r['part'])))
    assert sum(map(len, links.values())) == 461
    return views, panels, links


@lru_cache(maxsize=None)
def aligned(x, y, first):
    """Within a lag band narrower than one ICI, order and uniqueness are automatic."""
    if not x or not y:
        return False
    need = max(3, (3 * min(len(x), len(y)) + 4) // 5)
    d = sorted(t - u for t in x for u in y)
    lo = 0
    for hi, z in enumerate(d):
        while z - d[lo] > TOL:
            lo += 1
        if hi - lo + 1 >= need and (not first or d[lo] <= 0 <= z):
            return True
    return False


def spread(nums):
    return max(nums) - min(nums)


def candidates(a, b, paired, first, match):
    """A and B only. Never pass the middle to the placement rule."""
    inc_a = Counter(i for i, _, _ in paired)
    inc_b = Counter(j for _, j, _ in paired)
    clean = {(i, j) for i, j, part in paired
             if not part and inc_a[i] == inc_b[j] == 1}
    good = {(i, j) for i, j in clean if a[i].ok and b[j].ok}
    anchors = {(i, j) for i, j in good if match(a[i].clicks, b[j].clicks, first)}
    totals = Counter(links=len(paired), unique=len(clean),
                     usable=len(good), matched=len(anchors))
    targets = []
    for k in (1, 2):
        for i, j in sorted(anchors):
            if any((i + u, j + u) not in anchors for u in range(1, k + 1)):
                continue
            totals[f'consecutive{k}'] += 1
            left, right = (a[i], b[j]), (a[i+k], b[j+k])
            if any(x.run != y.run for x, y in zip(left, right)):
                continue
            spans = tuple(y.start - x.start for x, y in zip(left, right))
            if min(spans) <= 0 or max(spans) > 10 or spread(spans) > GUARD:
                continue
            targets.append((left, right, None if k == 1 else (a[i+1], b[j+1])))
    return totals, targets


def placements(left, right, third, first, match):
    """All candidates for the same two endpoints. No hidden event or C links."""
    def find(ab):
        return [i for i, c in enumerate(third)
                if c.ok and all(match(c.clicks, x.clicks, first) for x in ab)]

    spans = tuple(y.start - x.start for x, y in zip(left, right))
    end = find(right)
    places = []
    for i in find(left):
        for j in end:
            x, y = third[i], third[j]
            if j <= i or x.run != y.run or spread((*spans, y.start - x.start)) > GUARD:
                continue
            places.append((x, y, tuple(c for c in third[i+1:j] if c.ok)))
    return places


def interval(places, guard):
    """A binary presence decision at each placement, blind to the middle."""
    return [tuple(c for c in inside if min(c.start-x.start, y.start-c.start) > guard)
            for x, y, inside in places]


def same_middle(left, right, mid, x, y, c, first, match):
    def spans(lo, hi):
        return [v.start - u.start for u, v in zip(lo, hi)]
    return (all(match(c.clicks, m.clicks, first) for m in mid)
            and spread(spans((*left, x), (*mid, c))) <= GUARD
            and spread(spans((*mid, c), (*right, y))) <= GUARD)


def classify(left, right, mid, third, first, match=aligned):
    result = Counter(questions=1)
    if third is None:
        return result
    result['third'] = 1
    places = placements(left, right, third, first, match)
    if not places:
        return result
    result.update(placed=1, unique=int(len(places) == 1), placements=len(places))
    for label, guard in [('guard', GUARD), ('open', 0)]:
        items = interval(places, guard)
        result[label + '_forced'] = int(all(items))
        result[label + '_possible'] = int(any(items))
        if mid:
            hits = [any(same_middle(left, right, mid, x, y, c, first, match)
                        for c in interior) for (x, y, _), interior in zip(places, items)]
            result[label + '_recovered'] = int(all(hits))
            result[label + '_maybe'] = int(any(hits))
    return result


def census(panel, first, match=aligned):
    views, days, links = panel
    totals = Counter()
    groups = sorted({group for group, _ in days.values()})
    by_group = {g: [Counter(), Counter()] for g in groups}
    totals.update(days=len(days), groups=len(groups), views=len(views))
    for group, tags in days.values():
        for a, b in combinations(tags, 2):
            totals.update(pairs=1, triples=int(len(tags) == 3))
            ab, tasks = candidates(views[a], views[b], links[a, b], first, match)
            totals.update(ab)
            third = next((views[c] for c in tags if c not in (a, b)), None)
            for left, right, mid in tasks:
                by_group[group][int(bool(mid))].update(
                    classify(left, right, mid, third, first, match))
    return totals, by_group


def summary(counts):
    totals, groups = counts
    print(' '.join(f'{k}={totals[k]}' for k in
                   ('days', 'groups', 'views', 'pairs', 'triples', 'links',
                    'unique', 'usable', 'matched', 'consecutive1', 'consecutive2')))
    for kind in (0, 1):
        cs = [g[kind] for g in groups.values()]
        total = sum(cs, Counter())
        print(('natural', 'erased')[kind], 'all [leave-one-encounter range]')
        fields = ['questions', 'third', 'placed', 'unique', 'placements']
        for variant in ('guard', 'open'):
            fields.extend(variant + '_' + k for k in ['forced', 'possible'])
            if kind:
                fields.extend(variant + '_' + k for k in ['recovered', 'maybe'])
        for key in fields:
            keep = [total[key] - c[key] for c in cs]
            print(f'  {key}: {total[key]} [{min(keep)},{max(keep)}]')


if __name__ == '__main__':
    source = sys.argv[1]
    tools = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parents[2] / 'tools'
    panel = inputs(source, tools)
    for rule in (True, False):
        print('require first click', rule)
        summary(census(panel, rule))
