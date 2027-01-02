"""T-3652. All screen distances use integer milliseconds times plot width."""
from pathlib import Path
import sys

import numpy as np

E = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(E), str(E / "slow-depth-controls")]
import slow_clock
import audit
from check import exact

ANCHORS = [*range(14, 29), *range(50, 66), *range(75, 83)]


def intersect(a, b):
    return [(max(l, x), min(r, y)) for l, r in a for x, y in b if max(l, x) <= min(r, y)]


def windows(centres, pad, t):
    out = []
    for c in centres:
        lo, hi = c-pad-t, c+pad-t
        if out and out[-1][1] >= lo:
            out[-1] = out[-1][0], hi
        else:
            out.append((lo, hi))
    return out


def verify_offsets(times, centres, size, width):
    support = [windows(centres, 6*size, times[k-1]) for k in ANCHORS]
    shared = support[0]
    for ranges in support[1:]:
        shared = intersect(shared, ranges)
    assert any(lo <= 0 <= hi for lo, hi in shared)
    print("all 39 offsets seconds", [(round(l/width/1000, 3), round(r/width/1000, 3))
                                     for l, r in shared])
    for k in (8, 9, 83):
        viable = intersect(shared, windows(centres, 6*size, times[k-1]))
        print("joint", k, bool(viable))
        # Independent endpoint sweep: any nonempty intersection starts
        # at a left endpoint from one of the closed sets.
        all_sets = support+[windows(centres, 6*size, times[k-1])]
        possible = any(all(any(l <= p <= r for l, r in group) for group in all_sets)
                       for group in all_sets for p, _ in group)
        assert possible == bool(viable)


def limits(edges):
    ans = exact(edges)
    assert ans == (*audit.solve(edges, -1)[:2], audit.solve(edges, 1)[1])
    return ans


def main(folder, archive):
    rgb, series = slow_clock.read(Path(folder))
    slow_clock.locate(rgb, series)
    data, depths = audit.read(archive)
    group = audit.GROUPS[0]
    raw = audit.graph(data, depths, group)
    graph = {k: v for k, v in dict(audit.panels(group, raw))["both"].items() if v}
    print("cases age, motion, marks", len(raw), len(graph), len({(k[0], k[2]) for k in graph}))
    red = rgb[:, :, 0]-rgb[:, :, 1:].max(axis=2) > 60
    tags = group.split()
    supported = {}
    for tag in tags:
        left, right, hours, top, bottom = slow_clock.AXES[tag[-1]]
        width, size = right-left, hours*3600000
        crop = np.s_[top-5:top+round(.2*(bottom-top)), left:right]
        centres = [int(x)*size for x in np.flatnonzero(red[crop].any(axis=0))]
        r, g, b = rgb[crop].transpose(2, 0, 1)
        cols = np.where((r > g+60) & (r > b+60))[1]
        assert centres == sorted({int(x)*size for x in cols})
        times = [(t-depths[tag][2])*width for t in data[tag][2]]
        print("listed", tag, len(times))
        if tag == "199c":
            verify_offsets(times, centres, size, width)
        for rank in sorted({k[2] for k in graph if k[0] == tag}):
            dist = min(abs(c-times[rank-1]) for c in centres)
            print("distance", tag, rank, "pixels %.3f seconds %.3f" %
                  (dist/size, dist/width/1000))
        for pad, shift in [(1, 0), (6, 0), (7, 0), (6, -1800), (6, 1800),
                           (6, -1730), (6, 1730)]:
            offset = 0 if abs(shift) == 1730 and tag != "199c" else shift
            hits = set()
            for k, t in enumerate(times, 1):
                x = t+offset*1000*width
                passed = min(abs(c-x) for c in centres) <= pad*size
                assert passed == bool(np.any(abs(cols-x/size) <= pad))
                if passed:
                    hits.add(k)
            print("screen", tag, pad, shift, len(hits),
                  len(hits.intersection(ANCHORS)) if tag == "199c" else "-")
            supported.setdefault((pad, shift), {})[tag] = hits

    for setting, hits in supported.items():
        sub = {k: v for k, v in graph.items() if k[2] in hits[k[0]]}
        cues = sorted({(k[0], k[2]) for k in sub})
        print("panel", *setting, cues, "all", limits(sub))
        for b in tags:
            print("omit", b, limits({k: v for k, v in sub.items() if k[1] != b}))


if __name__ == "__main__":
    main(*sys.argv[1:])
