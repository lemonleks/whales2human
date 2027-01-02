"""Recheck clock phase, calendar separation and resampling noise."""
from math import floor, ceil
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from archive import check, dates
from panels import load
from windows import profile, full
from weeks import pass_at, frontier, resample


def diagnose(cases, mode=round, repeat=False):
    net = profile(cases, mode)[2]
    ids = [c.block for c in cases]
    n, m = len(cases), len(set(ids))
    print(mode.__name__, 'cases / files / weeks', n, len({c.file for c in cases}), m)
    seq = []
    for seed in range(10 if repeat else 1):
        intervals, _ = resample(ids, net, seed)
        flags = [pass_at(row, n, m) for row in intervals]
        seq.append(flags)
        if seed == 0:
            for k in (6, 7, 8, 12):
                low, high = intervals[k-1]
                x = net[:, k-1].mean() * 100 / k
                print(f'{5*k}s {x:+.4f} [{low:+.4f},{high:+.4f}] meets={flags[k-1]}')
    if repeat:
        print('frontiers seeds 0 through 9', *(frontier(s) for s in seq))
        print('changed vs seed 0 at 30/35/40/60 s of 9',
              *(sum(s[i] != seq[0][i] for s in seq[1:]) for i in [5, 6, 7, 11]))


if __name__ == '__main__':
    check()
    panels, used = load()
    for name, cases in panels.items():
        print(name, 'published panel')
        diagnose(cases, repeat=True)
        common = list(filter(full, cases))
        print('same complete windows for three alignments')
        for f in (round, floor, ceil):
            diagnose(common, f)
    separated = [c for c in panels['interior'] if dates(c.file, c.seconds).isdisjoint(used)]
    print('interior outside', len(used), 'entrance bout dates')
    diagnose(separated, repeat=True)
