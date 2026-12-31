"""Explore link exclusion and clock boundary sensitivity. See assignment-plan.md."""
from collections import defaultdict
from csv import DictReader
from itertools import combinations
from pathlib import Path
import sys
from decimal import Decimal as D

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_optimum import optimum
from link_bound import END, VIEWS
from verify_links import recount, digest

EXPECTED = (97, 122, 147)
COUNTS = ((0, 0, 4), (0, 0, 4), (0, 1, 5))
DATES = ('119', '078', '090')


def maximum(links, t, fast):
    """Choose compatible edges by exhaustive search. Verify with a second method."""
    def compatible(p, q):
        x, y = sorted((p[1], q[1]), key=lambda r: (t[r][0], r))
        return set(p).isdisjoint(q) and t[y][4] - t[x][4] > 35

    options = [(p, q) for p in links for q in links
               if fast[p[1]] and not fast[q[1]] and compatible(p, q)
               and abs(t[p[1]][4] - t[q[1]][4]) <= 900]
    # Each bit denotes one later comparison that can coexist with this one.
    after = [0] * len(options)
    for i, j in combinations(range(len(options)), 2):
        if all(compatible(p, q) for p in options[i] for q in options[j]):
            after[i] |= 1 << j

    best = []
    def visit(selected, left):
        nonlocal best
        if len(selected) > len(best):
            best = selected
        while len(selected) + left.bit_count() > len(best):
            bit = left & -left
            left ^= bit
            i = bit.bit_length() - 1
            visit(selected + [options[i]], left & after[i])
    visit([], (1 << len(options)) - 1)
    if len(best) != optimum(links, t, fast):
        raise ValueError('Combinatorial and integer solutions disagree')
    return best


def exclusions(original, path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        links = original | {(int(r['line']), int(r['other_line']))
                            for r in DictReader(f) if r['table'] == 'dialogues'}
    return [{n} | {i for p in links if n in p for i in p} for n in (2100, 2152)]


def boundaries(panel, tag, t):
    start, stop, step = [], [], []
    losses = 0
    for a, b in panel:
        left = min(t[a][0], t[b][0]) - D('15.4')
        start.append(left)
        right = []
        for n, end in ((a, t[a][0]), (b, t[b][4] + 35)):
            if tag[n] == '078c':
                step.append(16346 - end)
            right.append((16346 if tag[n] == '078c' else END[tag[n]]) - end)
        stop.append(min(right))
        losses += int(left < 5 or min(right) <= 5)
    assert min(start) >= 0 and min(stop) > 0
    print('min seconds: start', min(start), 'end/step', min(stop),
          '078c step', min(step), 'at risk at +/-5s', losses)


def key(p):
    return '/'.join(map(str, p))


def run(s01, path):
    panels, tag, t, fast = recount(s01, path)
    first, second = exclusions(panels[0], path)
    print('S01 views', sorted(first), sorted(second))
    for idx, panel in enumerate(panels):
        print(('14', '3074', 'union')[idx], digest(panel))
        assert len(panel) == EXPECTED[idx] and VIEWS <= panel
        assert {p[0] for p in panel}.isdisjoint({p[1] for p in panel})
        boundaries(panel, tag, t)
        for label, drop in [('none', set()), ('2100', first),
                            ('2152', second), ('both', first | second)]:
            group = defaultdict(list)
            kept = {p for p in panel if drop.isdisjoint(p)}
            for a, b in sorted(kept):
                assert tag[a][:3] == tag[b][:3] and fast[a] == fast[b]
                group[tag[a],tag[b]].append((a, b))
            totals, necessary, examples = dict.fromkeys(DATES, 0), [], []
            for direction, links in sorted(group.items()):
                best = maximum(links, t, fast)
                totals[direction[0][:3]] += len(best)
                if label != 'both':
                    continue
                for edge in best:
                    examples.append(':'.join(map(key, edge)))
                    for p in edge:
                        alt = maximum([q for q in links if q != p], t, fast)
                        if len(alt) < len(best):
                            necessary.append(key(p))
            if label == 'none':
                assert tuple(totals.values()) == COUNTS[idx]
            print('omit', label, 'links', len(kept), 'forecast links', len(VIEWS & kept),
                  '119/078/090', *totals.values(), 'sum', sum(totals.values()))
            if label == 'both':
                print('example', *examples)
                print('necessary', *(sorted(necessary) or ['none']))


if __name__ == '__main__':
    run(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2
        else Path(__file__).resolve().parents[2] / 'tools/coda-pairs.csv')
