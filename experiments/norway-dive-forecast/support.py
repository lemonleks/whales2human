"""Additional diagnostics and the prewritten secondary check for equal past support."""
from collections import defaultdict, Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s


def paired(model, twice):
    r = model.r
    controls, cycles = Counter(), set()
    groups = defaultdict(list)
    for i in model.targets:
        day = model.group[i]
        offset, _ = model.fold(day, frozenset())
        prev = model.previous(i, frozenset(), twice)
        if offset is None or model.baseline(i, frozenset()) is None or not prev:
            continue

        def loss(h, shift):
            p = min(1., max(0., model.baseline(h, frozenset()) + shift))
            return (r.y[h]-p)**2

        for seq in prev:
            controls.update(seq)
            cycles.add((r.tag[seq[0]], r.cycle[seq[0]]))
        values = []
        for u, v in [(0, 0), (offset, 0), (0, offset)]:
            control = s.average([s.average([loss(h, v) for h in seq]) for seq in prev])
            values.append((loss(i, u) + control)/2)
        groups[day].append(values)
    print('level', 2 if twice else 1, 'target minutes', sum(map(len, groups.values())),
          'blocks', len(groups), 'control minutes', len(controls), 'cycles', len(cycles),
          'reused minutes', sum(count > 1 for count in controls.values()))
    if groups:
        a, b, c = [s.average([s.average([v[j] for v in obs]) for obs in groups.values()])
                   for j in range(3)]
        contrast = s.summary(model.evaluate(twice=twice))[-1]
        assert abs(2*(c-b)-contrast) < 1e-12
        print('balanced Brier: no change, mark only, placebo only, swap loss minus mark loss',
              *map(s.number, [a, b, c, c-b]))


def report(model, label, twice):
    rows = model.evaluate(twice=twice)
    supported = Counter(x[0] for x in rows)
    print(label, 'unsupported marked minutes by group',
          dict(Counter(map(str, model.group[model.targets]))-supported))
    print('omit n blocks min_train paired pair_blocks all_gain policy_gain G-C')
    for day in model.keys:
        v = s.summary(model.evaluate(frozenset({day}), twice=twice))
        print(day, *v[:5], *map(s.number, (v[5]-v[6], v[5]-v[7], v[-1])))


if __name__ == '__main__':
    m, c = s.read(sys.argv[1])
    mapping = s.blocks(m)
    for entry in (False, True):
        sample = s.roster(m, c, entry)
        model = s.Forecast(sample, mapping, entry)
        for twice in (False, True):
            if entry:
                if twice:
                    s.run('entry-symmetric', model, twice=True)
                paired(model, twice)
            report(model, ('entry' if entry else 'movement')+('-symmetric' if twice else ''), twice)
        model.clear()
