"""Travel through the reported extrema, sharing each physical minute."""
from collections import Counter, defaultdict, namedtuple
from itertools import permutations
from pathlib import Path
import gzip
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import transfer as tr

Match = namedtuple('Match', 'group tag high low before')


def matches(tracks):
    for group in tr.GROUPS:
        tags = [group[:8]+s for s in group[8:]]
        if not all(k in tracks for k in tags):
            continue
        stop = min(tracks[k].flag for k in tags)
        for ka, kb in permutations(tags, 2):
            b = tracks[kb]
            stream = tr.issues(tracks[ka], b, Counter(), 0, False, 2.5)
            for h, l in tr.pairs(stream, 3):
                end = max(h.i, l.i)+3
                # No missing follow-up on the original 30 pairs.
                assert end < len(b.z) and all(np.isfinite(b.z[x.i+1:x.i+4]).all()
                                               for x in (h, l))
                yield Match(group[:8], kb, h.i, l.i, b.time[end] < stop)


def travel(path, tracks, rows):
    columns = ('depth_first', 'depth_last', 'depth_min', 'depth_max')
    with gzip.open(path) as f:
        data = tr.table.frame(f.read(235000000), tr.table.AT, ('Deploy',)+columns)
    result = {}
    for tag in sorted({r.tag for r in rows}):
        ix = np.asarray(data['Deploy']) == tag
        x, y, lo, hi = (data[k][ix] for k in columns)
        z = tracks[tag].z
        assert np.array_equal(x[np.isfinite(z)], z[np.isfinite(z)])
        used = {i for r in rows if r.tag == tag for j in (r.high, r.low)
                for i in range(j-6, j+3)}
        for i in sorted(used):
            if not (np.isfinite([lo[i], hi[i], x[i], y[i], x[i+1]]).all()
                    and lo[i] <= min(x[i], y[i]) <= max(x[i], y[i]) <= hi[i]):
                raise ValueError(f'invalid {tag} minute {i}, abstain')
            bridge = abs(x[i+1]-y[i])
            shortest = 2*(hi[i]-lo[i])-abs(y[i]-x[i])+bridge
            extra = 2*abs(y[i]-x[i])
            result[tag, i] = shortest, extra, lo[i] < min(x[i], y[i]) and max(x[i], y[i]) < hi[i]
        print(tag, 'minutes checked', len(used))
    return result


def summarize(label, rows, tracks, lengths, periods):
    # A score is a constant plus signed multiples of travel.
    counts = Counter(r.group for r in rows)
    coef = defaultdict(float)
    original = constant = 0.
    for r in rows:
        weight = 1/(len(counts)*counts[r.group])
        z = tracks[r.tag].z
        for j, direction in ((r.high, 1), (r.low, -1)):
            for offset, sign in periods:
                a = j+offset
                factor = direction*sign*weight/2
                net = abs(z[a+3]-z[a])
                original += factor*(abs(np.diff(z[a:a+4])).sum()-net)
                constant -= factor*net
                for i in range(a, a+3):
                    coef[r.tag, i] += factor
    short = constant+sum(c*lengths[k][0] for k, c in coef.items())
    low = short+sum(c*lengths[k][1] for k, c in coef.items() if c < 0)
    high = short+sum(c*lengths[k][1] for k, c in coef.items() if c > 0)
    # Allow up to X more metres per minute. To reduce a positive
    # contrast, spend X on every negatively weighted minute only.
    mass = sum(max(0., c) for c in coef.values())
    assert abs(sum(coef.values())) < 1e-10
    erase = max(0., low, -high)/mass if mass else 0.
    print(label, len(rows), tr.fmt([original, short, low, high, mass, erase]))
    if label in ('all', 'before'):
        # After seeing the wide order bounds, exclude repeated extrema
        # and cap travel at the largest minimum already needed here.
        cap = max(lengths[k][0] for k in coef)
        changes = [c*lengths[k][1] for k, c in coef.items()
                   if lengths[k][2] and sum(lengths[k][:2]) <= cap and abs(c) > 1e-12]
        smallest = short+sum(v for v in changes if v < 0)
        largest = short+sum(v for v in changes if v > 0)
        print('restricted minutes, alternatives, cap and bounds', len(coef),
              len(changes), tr.fmt([cap, smallest, largest]))
        effect = sorted((v if short < 0 else -v for v in changes), reverse=True)
        print('fewest switches', next((i for i in range(1, len(effect)+1)
                                       if sum(effect[:i]) >= abs(short)), 'none'))


def main(clicks, archive):
    tracks = tr.load(clicks, archive)
    rows = list(matches(tracks))
    before = [r for r in rows if r.before]
    assert (len(rows), len(before)) == (30, 27)
    lengths = travel(archive, tracks, rows)
    print('panel pairs tick shortest lower upper positive_mass erase_m')
    special, = [r for r in rows if r.tag == 'sw05_199c']
    for name, sample in [('all', rows), ('before', before), ('shared', [special]),
                         ('without_shared', [r for r in rows if r != special])]:
        for start in (-6, -3, 0):
            summarize(f'{name} start {start}', sample, tracks, lengths, [(start, 1)])
    panels = [('all', rows), ('before', before), ('shared', [special]),
              ('without_shared', [r for r in rows if r != special])]
    for g in sorted({r.group for r in rows}):
        panels.extend([(g, [r for r in rows if r.group == g]),
                       ('omit '+g, [r for r in rows if r.group != g])])
    for label, sample in panels:
        summarize(label, sample, tracks, lengths, [(0, 1), (-3, -1)])


if __name__ == '__main__':
    main(*sys.argv[1:])
