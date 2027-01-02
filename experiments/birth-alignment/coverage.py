"""Audit hypothetical coverage only. No movie or track files are needed."""

import hashlib
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from fractions import Fraction as F
from itertools import pairwise
from math import lcm
from pathlib import Path
from zipfile import ZipFile

D = F(70, 3)
AFTER = F(95, 3)
ORIGIN = dict(
    zip(
        [277, 278, 279, 280, 281, 282, 283, 285, 292],
        [-3070, -1758, -320, 485, 818, 1185, 1618, 2332, 9800],
        strict=True,
    )
)
BOOK = "b186685bc3d0eee0c188c21e47a23f57044bf6b973e6759e2e2777db8ddf4625"
META = "845a4874148688a606ff8575d47db1b37e07956a2950793cd0b69972a6920db9"
KEYS = "02cb704197fe2b8831eec1ba2b9e00d23821f9f540220cde39c621ea4c1e1d67"


def inputs(root):
    # Same S05 and S3694E checksums as #3694. Read the stored decimal cells.
    xlsx = root / "birth.xlsx"
    if hashlib.sha256(xlsx.read_bytes()).hexdigest() != BOOK:
        raise ValueError("S05 supplement changed")
    byfile = defaultdict(list)
    with ZipFile(xlsx) as z:
        names = [
            s.findtext("{*}t") for s in ET.fromstring(z.read("xl/sharedStrings.xml"))
        ]
        with z.open("xl/worksheets/sheet1.xml") as f:
            for _, r in ET.iterparse(f):
                if not r.tag.endswith("}row") or int(r.get("r")) <= 2:
                    continue
                cols = {c.get("r").rstrip("0123456789"): c.findtext("{*}v") for c in r}
                rec = int(names[int(cols["A"])].split("-")[1])
                byfile[rec].append(F(cols["D"]))
                r.clear()
    triples = re.findall(
        r'ci-explorer-data-1-filename-key">(\d+)</div><div class="ci-explorer-data-2-duration">(\d+:\d+)</div><div class="ci-explorer-data-3-minutes-since">(-?[\d.]+) to ',
        (root / "web").read_text(encoding="utf-8"),
    )
    for n, sha in ((2, KEYS), (3, META)):
        data = "".join(" ".join(t[:n]) + "\n" for t in triples)
        if hashlib.sha256(data.encode()).hexdigest() != sha:
            raise ValueError("Explorer metadata changed")
    clocks = [[], []]
    for key, duration, minute in triples:
        m, s = map(int, duration.split(":"))
        for clips, start in zip(clocks, [F(key) / 1000 - 1688831145, F(minute) * 60]):
            clips.append((start, start + 60 * m + s))
    if len(triples) != 17 or len(byfile) != 17:
        raise ValueError("file inventory")
    return byfile, clocks


def windows(t, clips, after):
    out = []
    for a, b in sorted(clips):
        lo = max(-60, a + D - t)
        hi = min(60, b - after - t)
        if lo > hi:
            continue
        if out and lo <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
        else:
            out.append((lo, hi))
    return out


def bounds(rows):
    # Closed intervals. Add starts before measuring exact endpoints,
    # remove endings only for the open gap to the next endpoint.
    cuts = defaultdict(lambda: [0, 0])
    cuts[-60]
    cuts[60]
    for allowed in rows:
        for lo, hi in allowed:
            cuts[lo][0] += 1
            cuts[hi][1] += 1
    v = 0
    counts = []
    for e, (left, right) in sorted(cuts.items()):
        v += left
        counts.append(v)
        v -= right
        if e < 60:
            counts.append(v)
    return (
        sum(any(a <= 0 <= b for a, b in intervals) for intervals in rows),
        min(counts),
        max(counts),
        sum(intervals == [(-60, 60)] for intervals in rows),
        sum(map(bool, rows)),
    )


def direct(times, clips, after):
    # No interval union or sweep. Enumerate every raw endpoint and every
    # midpoint on a doubled integer lattice, then place film directly.
    den = 2 * lcm(
        *(v.denominator for v in [D, after, *times, *(v for ab in clips for v in ab)])
    )
    starts = [int(t * den) for t in times]
    film = [(int(a * den), int(b * den)) for a, b in clips]
    before, post = int(D * den), int(after * den)
    m = 60 * den
    edges = {-m, 0, m}
    for t in starts:
        for a, b in film:
            for x in (a + before - t, b - post - t):
                if -m <= x <= m:
                    edges.add(x)
    offsets = sorted(edges) + [(a + b) // 2 for a, b in pairwise(sorted(edges))]
    hits = [
        {
            i
            for i, t in enumerate(starts)
            if any(t + s - a >= before and b - t - s >= post for a, b in film)
        }
        for s in offsets
    ]
    return (
        len(hits[offsets.index(0)]),
        min(map(len, hits)),
        max(map(len, hits)),
        len(set.intersection(*hits)),
        len(set.union(*hits)),
    )


def scenario(events, clips, after=AFTER, verbose=False):
    totals = [0] * 5
    all_times = []
    for k, times in events.items():
        v = bounds([windows(t, clips, after) for t in times])
        assert v == direct(times, clips, after)
        if verbose:
            print(k, len(times), *v)
        totals = [u + w for u, w in zip(totals, v)]
        all_times.extend(times)
    shared = bounds([windows(t, clips, after) for t in all_times])
    assert shared == direct(all_times, clips, after)
    n, lo, hi, always, possible = totals
    assert always <= lo <= shared[1] <= n <= shared[2] <= hi <= possible
    return n, lo, hi, shared[1], shared[2], always, possible


def main(root):
    rows, clocks = inputs(root)
    starts = {
        k: [b for a, b in pairwise(sorted(ts)) if b - a >= 10]
        for k, ts in sorted(rows.items())
    }
    print(
        "marks starts placed unplaced",
        sum(map(len, rows.values())),
        sum(map(len, starts.values())),
        sum(len(starts[k]) for k in ORIGIN),
        sum(len(t) for k, t in starts.items() if k not in ORIGIN),
    )
    print(
        "unplaced file:count",
        [(k, len(t)) for k, t in starts.items() if k not in ORIGIN],
    )
    events = {
        k: [
            t + o
            for i, t in enumerate(starts[k])
            if all(i == j or abs(t - u) >= D for j, u in enumerate(starts[k]))
        ]
        for k, o in ORIGIN.items()
    }
    print("before spacing", [(k, len(starts[k])) for k in ORIGIN])
    baseline = scenario(events, clocks[0], D)
    assert baseline[0] == 14 and baseline[2] == 18
    print(
        "symmetric, nominal/file-min/file-max/common-min/common-max/always/possible",
        *baseline,
    )
    for name, clips in zip(["key", "display"], clocks):
        print(name, "file isolated nominal min max always possible")
        ans = scenario(events, clips, verbose=True)
        print(
            name,
            "nominal/file-min/file-max/common-min/common-max/always/possible",
            *ans,
        )
        if name == "key":
            flips = []
            print("omit clip (Explorer order, 1-based), same columns as total")
            for j in range(len(clips)):
                reduced = scenario(events, clips[:j] + clips[j + 1 :])
                assert all(a <= b for a, b in zip(reduced, ans))
                print(j + 1, *reduced)
                if (reduced[2] >= 15) != (ans[2] >= 15):
                    flips.append(j + 1)
            print("file maximum reaches 15", ans[2] >= 15, "flips", flips)
    assert bounds([[(-60, 0)], [(0, 60)]]) == (2, 1, 2, 0, 2)
    assert bounds([[(0, 0)]]) == (1, 0, 1, 0, 1)
    assert windows(F(0), [(-D, AFTER)], AFTER) == [(0, 0)]
    print("direct recounts and boundary tests passed")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
