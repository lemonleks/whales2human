"""Check what the 150 ms tag filter discarded in the file 27 comparison."""

from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "boat-2015"))
import check

START = 14180
EPS = 1e-10
EARLY = (-38, -21)
LATE = (21, 38)
BANDS = ((-13, -7), (-3, 3), (7, 13))
# Published endpoints from #5081. Reconstruct at full precision on kept marks only.
FITS = ((211.983194208165, 211.983210421909),
        (211.983411976916, 211.983754137534))


def boat_skips(root, boat):
    times = []
    for _, row in check.match.rows(root / "S120/IPI_dataset.xlsx"):
        if (row.get("A") == "2015" and row.get("B", "").startswith("1")
                and row["D"].strip() == "D15_20150331_170946"):
            t = float(row.get("E", "nan"))
            if np.isfinite(t) and t >= 0:
                times.append(t)
    raw = np.unique(times)
    capped = raw[raw <= raw[0] + 180]
    if len(raw) != 109 or not np.array_equal(check.match.train(capped)[1], boat):
        raise ValueError("file name and file 27 disagree")
    skipped = np.setdiff1d(capped, boat, assume_unique=True)
    print("boat: unique, within cap, kept, skipped", len(raw), len(capped), len(boat), len(skipped))
    return skipped - boat[0]


def inputs(root):
    starts, trains, flags = check.boats(root)
    boat = trains[27][1]
    if starts[27].date() != check.MARCH31 or flags[27] or len(boat) != 101:
        raise ValueError("different boat file or selection")
    # #4620 verifies both releases and the dive and wear tables. Its retained
    # indices refer to unique absolute times in this particular window.
    groups, ends, _ = check.windows(root, [1200])
    key = ("090c", START)
    _, tag, keep = groups[1200][key]
    if ends[key] != START + 600:
        raise ValueError("different tag window")
    times = []
    with (root / "S429C/clall.txt").open() as f:
        for line in f:
            if "sw15_090c" in line:
                _, t, name, _ = line.split()
                if name.strip('"') == "sw15_090c" and START <= float(t) < ends[key]:
                    times.append(float(t))
    raw = np.unique(times)
    if not np.array_equal(raw[keep], tag):
        raise ValueError("tag times do not reproduce the original selection")
    print("tag window: listed, unique, kept, skipped",
          len(times), len(raw), len(keep), len(raw) - len(keep))
    return boat - boat[0], raw - START, keep, boat_skips(root, boat)


def bounds(d, band):
    """Closed shift intervals that put the given offsets in a residual band."""
    low, high = band
    return d - (high / 1000 + EPS), d - (low / 1000 - EPS)


def inside(d, shift, band):
    left, right = bounds(d, band)
    return (left <= shift) & (shift <= right)


def recover(d, published):
    left, right = bounds(d, BANDS[1])
    core = inside(d, sum(published) / 2, BANDS[1])
    if core.sum() != 46:
        raise ValueError("different core")
    interval = left[core].max(), right[core].min()
    if not np.allclose(interval, published, rtol=0, atol=1e-9):
        raise ValueError("different optimal interval")
    return interval


def probes(interval, kept, skipped, extra):
    """Check boundaries separately, as a closed band may include a single point."""
    a, b = interval
    cuts = [a, b]
    for d, bands in ((kept, (EARLY, BANDS[1], LATE)), (skipped, BANDS), (extra, BANDS)):
        for band in bands:
            for edge in bounds(d, band):
                cuts.extend(edge[(a < edge) & (edge < b)])
    cuts = np.unique(cuts)
    return np.sort(np.r_[cuts, (cuts[1:] + cuts[:-1]) / 2])


def skipped_rows(d, keep):
    """Index each skip by its preceding retained mark, even if several were skipped."""
    skipped = np.ones(len(d), dtype=bool)
    skipped[keep] = False
    owners = np.cumsum(~skipped)[skipped] - 1
    return d[skipped], owners


def audit(kept, skipped, owners, shift):
    tag, boat = np.nonzero(inside(kept, shift, EARLY))
    rows = []
    for i, j in zip(tag, boat):
        times = skipped[owners == i, j]
        rows.append([bool(len(times)), *(inside(times, shift, band).any() for band in BANDS)])
    return boat, np.asarray(rows, dtype=bool).reshape(-1, 4)


def counts(rows):
    any_skip, left, center, right = rows.T
    c = center.sum()
    return tuple(map(int, (
        len(rows), any_skip.sum(), left.sum(), c, right.sum(), len(rows) - c,
        c - max(left.sum(), right.sum()), (center & ~left).sum(),
        (left & ~center).sum(), (center & ~right).sum(), (right & ~center).sum()
    )))


def boat_counts(kept, extra, shift):
    # Rows are kept tag times. Columns of extra are the skipped boat times.
    tag, _ = np.nonzero(inside(kept, shift, EARLY))
    hits = [inside(extra[tag], shift, band).any(axis=1).sum() for band in BANDS]
    any_core = inside(extra, shift, BANDS[1]).any(axis=0).sum()
    return tuple(map(int, (len(tag), *hits, any_core)))


def verdict(outcomes):
    if all(2*c <= n for n, _, left, c, right, *_ in outcomes):
        return "rejected"
    if all(2*c > n and c > max(left, right) for n, _, left, c, right, *_ in outcomes):
        return "possible"
    return "unresolved"


def main(root):
    boat, raw, keep, boat_drops = inputs(root)
    d = raw[:, None] - .99985 * boat
    kept = d[keep]
    extra = raw[keep, None] - .99985 * boat_drops
    skipped, owners = skipped_rows(d, keep)
    print("N any_skip L C R misses excess C_only_vs_L L_only_vs_C C_only_vs_R R_only_vs_C")
    outcomes = set()
    boat_results = set()
    for i, published in enumerate(FITS):
        interval = recover(kept, published)
        midpoint = sum(interval) / 2
        if i == 0:
            indices, rows = audit(kept, skipped, owners, midpoint)
            if len(rows) != 24:
                raise ValueError("different primary early count")
            print("primary", *counts(rows))
            quarters = np.minimum((4 * boat[indices] / boat[-1]).astype(int), 3)
            for q in range(4):
                print("quarter", q + 1, *counts(rows[quarters == q]))
        results = set()
        points = probes(interval, kept, skipped, extra)
        print("interval", i + 1, "points checked", len(points))
        for shift in points:
            _, rows = audit(kept, skipped, owners, shift)
            if (len(rows) not in (24, 25) or inside(kept, shift, BANDS[1]).sum() != 46
                    or inside(kept, shift, LATE).sum() != 2):
                raise ValueError("different parent counts")
            results.add(counts(rows))
            boat_results.add((i + 1, *boat_counts(kept, extra, shift)))
        for result in sorted(results):
            print("interval", i + 1, *result)
        outcomes.update(results)
    print("majority explanation:", verdict(outcomes))
    print("boat check: interval N L C R skipped_boat_times_with_any_core")
    for result in sorted(boat_results):
        print(*result)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
