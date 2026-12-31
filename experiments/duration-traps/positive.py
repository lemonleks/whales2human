"""Post hoc known-date transfer. Run beside independent.py, with openpyxl."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import accumulate
from math import ceil, floor
from pathlib import Path
import runpy
import sys
import wave

import numpy as np
import openpyxl

A = runpy.run_path(str(Path(__file__).with_name("independent.py")))
BOOK = "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"
CLOCKS = [(120000, "nearest"), (48000, "nearest"), (44100, "nearest"),
          (48000, "floor"), (48000, "ceil"), (44100, "floor"), (44100, "ceil"),
          (120000, "round catalogue")]


def catalogue(path):
    A["verify"](path, BOOK)
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    rows = iter(wb["FULL"].values)
    assert next(rows)[12:15] == ("NumClicks", "TotalDur", "ICI1")
    durations, good, groups = [], {}, defaultdict(list)
    for i, row in enumerate(rows, 2):
        n, d = row[12], F(str(row[13]))
        durations.append((d, i))
        if not 5 <= n <= 40:
            continue
        g = [F(str(v)) for v in row[14:13+n]]
        if min(g) < F(3, 100) or any(x and x > 0 for x in row[13+n:]):
            continue
        if abs(sum(g)-d) > F(1, 5000):
            continue
        good[i] = (row[6:9], g)
        groups[n].append([x/sum(g) for x in accumulate(g[:-1])])
    wb.close()
    pool = {n: (q, np.array(q, dtype=float)) for n, q in groups.items()}
    print("Catalogue rows and eligible", len(durations), len(good))
    return sorted(durations), good, pool


def candidates(entries, durations, frames, rate, mode):
    size = {"floor": floor, "ceil": ceil}.get(mode, round)(F(frames*rate, 120000))
    # Include one extra sample on either side before the exact comparison.
    lo = bisect_left(durations, F(size-3, rate)-1)
    hi = bisect_right(durations, F(size+3, rate)-1)
    predicted = [(i, (d+1)*rate) for d, i in entries[lo:hi]]
    return [i for i, x in predicted if abs(size-(round(x) if mode == "round catalogue" else x)) <= 2]


def competitors(g, pool, target):
    """Two 1 ms screens, one on the rounded grid and one before rounding."""
    n = len(g)+1
    if n not in pool:
        empty = np.empty((0, n), dtype=int)
        return empty, np.zeros(0, bool), np.zeros(0, bool)
    exact, relative = pool[n]
    total = sum(g)*48000
    actual = [x*48000 for x in accumulate(g[:-1])]
    position = relative*float(total)
    rounded = np.rint(position).astype(int)
    for i, j in np.argwhere(abs(abs(position-rounded)-.5) < 1e-7):
        rounded[i, j] = round(exact[i][j]*total)
    centers = rounded+24000
    grid = (abs(centers-target[1:-1]) > 48).any(axis=1)
    distance = abs(position-np.array(actual, float)).max(axis=1)
    before = distance > 48
    for i in np.flatnonzero(abs(distance-48) < 1e-7):
        before[i] = max(abs(x*total-y) for x, y in zip(exact[i], actual)) > 48
    cues = np.column_stack((np.full(len(centers), target[0]), centers,
                            np.full(len(centers), target[-1])))
    return cues, grid, before


def evaluate(path, g, pool):
    two = np.array([A["cues"](g), A["cues"](reversed(g))])
    six = np.vstack((two, two-1440, two+1440))
    x = A["ranks"](path, six)
    forward, early, late, reverse = [
        int(A["report_tests"](x[:, [u, v]])[2].all()) for u, v in ((0, 1), (2, 3), (4, 5), (1, 0))]
    clean = int(forward and not (early or late or reverse))
    status = [1, forward, early, late, reverse, clean]
    if not clean:
        return np.array([*status, 0, 0, 0, 0]), ()
    cues, grid, before = competitors(g, pool, two[0])
    ranks = A["ranks"](path, cues) if len(cues) else x[:, :0]
    score = x[:, 0, 1:-1].sum(axis=1)
    above = ranks[:, :, 1:-1].sum(axis=2) >= score[:, None]
    def decision(mask):
        return int(mask.sum() >= 100 and np.all(100*above[:, mask].sum(axis=1) <= mask.sum()))
    stats = [*status, int(grid.sum() >= 100), decision(grid), decision(before), int((grid != before).sum())]
    assert stats[7] == stats[8], "A row decision depends on rounding the 1 ms comparison"
    return np.array(stats), (*score, *(x[:, 0] >= 76).sum(axis=1),
                             grid.sum(), *above[:, grid].sum(axis=1))


def run(source, fixes, manifest, folder, book):
    selected, _ = A["roster"](A["table"](source, A["S19"]), A["table"](fixes, A["FIX"]), folder, manifest)
    entries, good, pool = catalogue(book)
    durations = [d for d, i in entries]
    results = defaultdict(list)
    baseline, losses, accepted = [], Counter(), defaultdict(list)
    for line, path, focal, g in selected:
        origin, _ = evaluate(path, g, pool)
        baseline.append(origin)
        reference = A["cues"](g)
        with wave.open(str(path), "rb") as w:
            frames = w.getnframes()
        cache = {}
        for clock in CLOCKS:
            ids = candidates(entries, durations, frames, *clock)
            losses[clock, "raw"] += len(ids)
            losses[clock, "clips"] += bool(ids)
            for i in ids:
                if i not in good:
                    continue
                when, other = good[i]
                if i not in cache:
                    cache[i] = evaluate(path, other, pool)
                stats, detail = cache[i]
                offset = None
                if len(g) == len(other):
                    offset = max(abs(u-v) for u, v in zip(A["cues"](other), reference))
                    exact = max(abs(u-v) for u, v in zip(accumulate(g), accumulate(other)))
                    assert (offset <= 48) == (exact <= F(1, 1000))
                label = ("different date" if when != (2015, 3, 2) else
                         "concordant" if offset is not None and offset <= 48 else "same date, discordant")
                results[clock].append((path.stem, label, stats))
                if stats[7]:
                    accepted[clock, path.stem].append((i, label, when[0], len(other)+1, offset, *detail))
    print("Columns n forward early late reverse clean supported final exact-cutoff-final changed-donors")
    print("Originals", *np.sum(baseline, axis=0))
    printed = set()
    for clock in CLOCKS:
        raw = results[clock]
        clips = {f for f, _, _ in raw}
        counts = Counter()
        print("Length", *clock, "raw clips, rows", losses[clock, "clips"], losses[clock, "raw"])
        for label in ("all", "concordant", "different date", "same date, discordant"):
            rows = [(f, v) for f, k, v in raw if k == label or label == "all"]
            print(label, "clips", len({f for f, v in rows}), "rows", *np.sum([v for _, v in rows], axis=0))
        for f in sorted(clips):
            candidates_ok = accepted[clock, f]
            if len(candidates_ok) == 1:
                counts[candidates_ok[0][1]] += 1
            elif candidates_ok:
                counts["multiple"] += 1
                for row in candidates_ok:
                    if (f, row) not in printed:
                        print("Conflict", f, *row)
                        printed.add((f, row))
        print("After withholding multiples", sorted(counts.items()))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    if len(sys.argv) != 6:
        sys.exit("positive.py S19A.csv rows.csv stereo-caller-label.sha256 S07 vachon.xlsx")
    run(*map(Path, sys.argv[1:]))
