"""Post-score tests on 199c, with a separate exact offset sweep."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plot import ANCHORS, audit, slow_clock


def sweep(cols, times, ranks):
    # Each column allows a closed interval in ms * 928. Track the
    # active column count separately for each rank, including ties.
    events = []
    for rank in ranks:
        for x in cols:
            c = int(x)*50400000-times[rank-1]*928
            events.append((c-6*50400000, 0, rank))
            events.append((c+6*50400000, 1, rank))
    admitted, active = [], Counter()
    for t, end, rank in sorted(events):
        if not end:
            active[rank] += 1
        if len(active) == len(ranks):
            admitted.append(t)
        if end:
            active[rank] -= 1
            if not active[rank]:
                del active[rank]
    if admitted:
        return round(min(admitted)/928000, 3), round(max(admitted)/928000, 3)


def main(folder, archive):
    rgb, series = slow_clock.read(Path(folder))
    audio, depths = audit.read(archive)
    clock, z, zero = depths["199c"]
    times = [t-zero for t in audio["199c"][2]]
    panel = rgb[629:1091, 1161:2089]
    red = np.minimum(panel[:, :, 0]-panel[:, :, 1], panel[:, :, 0]-panel[:, :, 2])
    base = np.flatnonzero(np.max(red[:96], axis=0) > 60)
    print("all 39", sweep(base, times, ANCHORS))
    targets = (8, 9, 83)
    for rank in targets:
        t = times[rank-1]
        print("joint", rank, sweep(base, times, ANCHORS+[rank]))
        k = min(series["c"], key=lambda m: (abs(m*60000-t), m))
        i = np.argmin(abs(clock-zero-t))
        print("rank", rank, "S23 then S2648R nearest minus mark s, depth m",
              (k*60000-t)/1000, round(series["c"][k][0], 1),
              (clock[i]-zero-t)/1000, round(z[i], 1))
    y, x = np.indices(red.shape)
    legend = (x > .8*928) & ((y-5)*2000 > 1550*456)
    for limit in (30, 60, 90):
        for mask in (False, True):
            cols = np.flatnonzero(np.any((red > limit) & ~(mask & legend), axis=0))
            print("full", limit, "mask", mask, "nearest s",
                  *[round(min(abs(cols*50400/928-times[k-1]/1000)), 2) for k in targets])


if __name__ == "__main__":
    main(*sys.argv[1:])
