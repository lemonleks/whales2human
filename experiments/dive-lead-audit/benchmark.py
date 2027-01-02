"""Reconstruct the original three flags before joining them to the published key."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import panel
from pressure import tracks, changes, depths


def away(profile):
    if len(profile) != 12050 or not (np.isfinite(profile).all() and profile[0] > 10):
        raise ValueError('ineligible depth or follow-up')
    # The last accepted run starts at 11999 and ends at 12048.
    blocked = np.r_[0, np.cumsum(profile > 10)]
    return bool(np.all(blocked[50:12050] > blocked[:12000]))


def target(p, fifth):
    return away(depths(p, fifth + np.arange(12050)))


def replay(folder, anchors):
    out = {}
    for calls, p in tracks(folder, anchors):
        for c in calls:
            out[c.anchor.row] = (c.fast, bool(changes(p, c.end, 0) >= 4.5),
                                 target(p, c.fifth))
    return out


def check(out):
    keys = ('fast', 'descending', 'away')
    published = {int(r['dialogue_row']): tuple(bool(int(r[k])) for k in keys)
                 for r in panel.read(panel.ROOT / 'dive-events.csv')}
    if set(out) != set(published):
        raise ValueError('changed membership')
    differences = [(n, k) for n in out for j, k in enumerate(keys)
                   if out[n][j] != published[n][j]]
    print('decision mismatches', len(differences), differences)
    for i, method in enumerate(('tempo', 'speed')):
        misses = sorted(n for n, flags in out.items() if flags[i] != flags[2])
        print(method, len(out) - len(misses), '/', len(out), 'misses', *misses)
    if differences:
        raise ValueError('benchmark disagrees, inspect differing rows before continuing')


if __name__ == '__main__':
    data = Path(sys.argv[1])
    check(replay(data, panel.inventory(data)))
