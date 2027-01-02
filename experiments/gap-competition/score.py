"""Paired sensitivity within file pair and target, balanced over UTC dates."""
from collections import Counter, defaultdict
from csv import DictReader
from pathlib import Path
from statistics import mean


def table(name, columns):
    with (Path(__file__).resolve().parents[1] / 'across-the-gap' / (name+'.csv')).open() as f:
        rows = list(DictReader(f))
    index = {tuple(r[c] for c in columns): r for r in rows}
    assert len(index) == len(rows)
    return index


key = ('pair', 'target')
counts = table('counts', key)
gaps = table('gaps', key + ('wM',))
gates = table('gates', key + ('wM',))
assert gaps.keys() == gates.keys() and len(gaps) == 1439
sizes = Counter(k[:2] for k in gaps)
assert sizes == Counter({k: int(r['gaps']) for k, r in counts.items()})
print('q, reverse', sorted(Counter((r['q'], r['reverse']) for r in gaps.values()).items()))
overlap = set()
for k, r in gaps.items():
    for other, s in gaps.items():
        if k < other and k[:2] == other[:2] and abs(int(r['at_q'])-int(s['at_q'])) <= 128:
            overlap.update((k, other))
print('overlapping brackets', len(overlap))


def audit(name, threshold=20, target=None):
    groups = defaultdict(lambda: defaultdict(list))
    for k, r in gaps.items():
        meta, gate = counts[k[:2]], gates[k]
        if int(r['q']) != int(name != 'miss') or int(r['reverse']):
            continue
        if target and k[1] != target:
            continue
        if name == 'fresh' and int(meta['old']) or name == 'post' and int(gate['pre']):
            continue
        if name == 'isolated' and k in overlap:
            continue
        a = float(gate['angle'] or -1)
        arm = 'blank' if a < 0 else 'far' if a >= threshold else 'mid'
        groups[k[:2]][arm].append(k)

    def totals(keys):
        return [len(keys)] + [sum(int(gaps[k][v]) for k in keys) for v in ('short', 'shift')]

    def gain(keys):
        n, short, shift = totals(keys)
        return (short-shift)/n

    left = 'mid' if name == 'mid' else 'far'
    right = 'mid' if name == 'direct' else 'blank'
    dates = defaultdict(list)
    arms = (left, right)
    used = {a: [] for a in arms}
    for j, group in groups.items():
        if all(group[a] for a in arms):
            dates[counts[j]['file384'][:8]].append([gain(group[a]) for a in arms])
            for a in arms:
                used[a].extend(group[a])
    if name == 'main':
        print('eligible', {a: totals([k for g in groups.values() for k in g[a]])
                           for a in ('far', 'mid', 'blank')})
        for k in used[left]:
            print('far', *k, gates[k]['angle'], gaps[k]['short'], gaps[k]['shift'])
    daily = []
    for day, pairs in sorted(dates.items()):
        f, b = map(mean, zip(*pairs))
        daily.append((f, b, f-b))
        if name == 'main':
            print(day, len(pairs), f'{f:.6f} {b:.6f} {f-b:.6f}')
    print(name, len(daily), sum(map(len, dates.values())), *(totals(used[a]) for a in arms))
    if len(daily) < 2:
        return
    for col in zip(*daily):
        omit = [mean(col[:i]+col[i+1:]) for i in range(len(col))]
        print(f'{mean(col):.8f} [{min(omit):.8f}, {max(omit):.8f}]')


for test in ('main', 'fresh', 'post', 'miss', 'mid', 'direct', 'isolated'):
    audit(test)
audit('wide', 40)
for recorder in ('384', '705'):
    audit(recorder, target=recorder)
