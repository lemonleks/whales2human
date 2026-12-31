"""Bound date support without fitting any scores or imputing any outcomes."""
from collections import Counter
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s
import check


def recount(path, names):
    # Directly scan the minute grid. Check only for existence, so tie-breaking
    # within a cycle and the baseline value cannot alter this bound.
    tracks = list(check.old.load(path))
    assert len(tracks) == len(names)
    seen = {}
    for tag, x in zip(names, tracks):
        assert tag[:8] == 'sw'+check.IDS[x.day]
        f = x.feature
        past = []
        for t in range(32, len(x.p)-15):
            if f.phase[t] != check.old.SURFACE or not f.phase[t-2]:
                continue
            if not np.all(np.isfinite(x.p[t-32:t+16])):
                continue
            if any(start < t-1 and end >= t-32 for start, end in x.events):
                continue
            if not any(t-1 <= start < t for start, _ in x.events):
                past.append(t)
                continue
            ok = False
            for b in past:
                if b+54 > t or f.cycle[b] == f.cycle[t]:
                    continue
                if f.trend[b] != f.trend[t] or f.exposed[b] != f.exposed[t]:
                    continue
                u, v = f.age[b], f.age[t]
                if min(u, v) >= 20 or (max(u, v) < 20 and abs(u-v) <= 1):
                    ok = True
                    break
            seen[tag, t] = ok
    return seen


def main(path):
    m, c = s.read(path)
    groups = s.blocks(m)
    tags = set(m['Deploy'])
    mask = c['label'] == 'CODA'
    retain = mask & ~np.isin(c['label_orig'], ('clang', 'trumpet'))
    missing = Counter(map(str, c['ind'][retain & ~np.isin(c['ind'], list(tags))]))
    assert missing == {'sw19_241b': 17, 'sw19_250a': 5}
    print('CODA rows', int(mask.sum()), 'after label screen', int(retain.sum()),
          'missing same-ID minute record', sorted(missing.items()))
    rows = s.roster(m, c, True)
    model = s.Forecast(rows, groups, True)
    possible = {(str(rows.tag[i]), int(rows.a[i]+2)): bool(model.matches(i, True))
                for i in model.targets}
    assert len(possible) == 19
    assert possible == recount(path, sorted(tags-{'sw19_255d'}))
    by = Counter(groups[k[:8]] for k, _ in possible)
    pairs = Counter(groups[k[:8]] for (k, _), v in possible.items() if v)
    print('UTC block, eligible, structurally pairable with unlimited training support')
    for day in sorted(by):
        print(day, by[day], pairs[day])
    extra = {groups[k[:8]] for k in missing}
    union = set(pairs) | extra
    print('Both counts agree on', len(possible), 'eligible minutes')
    print('Potential pairs on observed recorders', sum(pairs.values()), 'minutes in',
          len(pairs), 'groups')
    print('Grant one pair per missing recorder in', *sorted(extra))
    print('Combined group ceiling', len(union), 'required', 8,
          'cannot reach floor' if len(union) < 8 else 'coverage unresolved')
    model.clear()


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    main(sys.argv[1])
