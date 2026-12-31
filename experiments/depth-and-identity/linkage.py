"""Recover candidate correspondences by click timing, before opening depth outcomes."""

from collections import defaultdict, Counter
from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from datetime import timedelta
import duckdb

from minute import FIRST, LAST, R38, R70, stamp

US = 1_000_000
WIDTH = 12_000


def thin(t):
    out = []
    for at in sorted(t):
        if not out or at - out[-1] >= 20_000:
            out.append(at)
    return out


def clocks(folder):
    result = {}
    # No network installation of extensions. Use the two pinned local files.
    with duckdb.connect(
        ":memory:",
        config={
            "threads": 2,
            "autoinstall_known_extensions": False,
            "autoload_known_extensions": False,
        },
    ) as db:
        for station, end in ((R38, 85), (R70, 420)):
            found = defaultdict(lambda: defaultdict(list))
            data = db.execute(
                """SELECT recording, whale, second FROM read_parquet(?)
                         WHERE recording>=? AND recording<? AND whale>=0 AND NOT echo
                         AND second>=0 AND second<? ORDER BY recording,whale,second""",
                [str(folder / (station + ".parquet")), FIRST, LAST, end],
            ).fetchall()
            for f, k, s in data:
                time = round(s * US)
                if time < end * US:
                    found[f][k].append(time)
            for f, tracks in found.items():
                result[station, f] = {k: thin(x) for k, x in tracks.items()}
    return result


def pair_files(files):
    """Require the observed UTC start offset, independent of either track inventory."""
    for rec, f in sorted(files):
        if rec != R70 or not FIRST <= f < LAST:
            continue
        near = []
        for g in range(380, 383):
            h = (stamp(f) + timedelta(seconds=g)).strftime("%Y%m%dT%H%M%SZ")
            if (R38, h) in files and FIRST <= h < LAST:
                near.append((h, g))
        assert len(near) <= 1
        if near:
            h, g = near[0]
            yield f, h, g


@dataclass(frozen=True)
class Peak:
    n: int
    mid2: int
    span: int
    runner: int

    def acceptable(self, minimum):
        return self.n >= minimum and self.span >= 20 * US and self.n >= 2 * self.runner


def best(values):
    """Return size of a densest closed 12 ms interval and its first index."""
    winner = 0
    start = 0
    j = 0
    for i, v in enumerate(values):
        while j < len(values) and values[j] <= v + WIDTH:
            j += 1
        if j - i > winner:
            winner, start = j - i, i
    return winner, start


def peak(x, y, g, center):
    """x: 384 marks. y: 705 marks. Both lists sorted and thinned first."""
    values = []
    for a in x:
        if a >= 60 * US:
            break
        t = g * US + a
        left = bisect_left(y, t - (center + 2) * US)
        right = bisect_right(y, min(t - (center - 2) * US, 420 * US - 1))
        values.extend((t - b, a) for b in y[left:right])
    if not values:
        return Peak(0, 0, 0, 0)
    values.sort()
    lags = [s for s, _ in values]
    n, i = best(lags)
    mid2 = 2 * lags[i] + WIDTH
    points = [q for _, q in values[i : i + n]]
    runner, _ = best([s for s in lags if abs(s * 2 - mid2) > 100_000])
    return Peak(n, mid2, max(points) - min(points), runner)


def holdout(x, y, g, mid2):
    j = n = 0
    for t in x:
        if not 60 * US <= t < 85 * US:
            continue
        delta = 2 * (t + g * US) - mid2
        while j < len(y) and 2 * y[j] < delta - 40_000:
            j += 1
        if j < len(y) and y[j] < 420 * US and 2 * y[j] <= delta + 40_000:
            n += 1
            j += 1
    return n


def reciprocal(matrix, minimum=12):
    out = {}
    for (b, i), p in matrix.items():
        if not p.acceptable(minimum):
            continue
        if any(
            v.n >= p.n and (u, j) != (b, i) and (b == u or i == j) for (u, j), v in matrix.items()
        ):
            continue
        out[b] = i, p
    return out


def link(files, issues, clicks):
    byfile = defaultdict(list)
    for r in issues:
        if r["file"][0] == R70 and r["m"] == 6:
            byfile[r["file"][1]].append(r)
    counts = Counter()
    links = []
    for f, h, g in pair_files(files):
        counts["schedules"] += 1
        if not (files[R70, f].usable and files[R38, h].usable and files[R38, h].length >= 180):
            continue
        counts["paired_files"] += 1
        if not byfile[f]:
            continue
        counts["files_with_issue"] += 1
        counts["candidate_issues"] += len(byfile[f])
        xs = clicks.get((R38, h), {})
        ys = clicks.get((R70, f), {})
        for center in (31, 71, 51):
            matrix = {(b, i): peak(x, y, g, center) for i, x in xs.items() for b, y in ys.items()}
            selected = reciprocal(matrix)
            for r in byfile[f]:
                b = r["track"]
                if b not in selected:
                    continue
                counts[f"at_{center}"] += 1
                if center != 51:
                    continue
                i, p = selected[b]
                later = holdout(xs[i], ys[b], g, p.mid2)
                assert 87 * US * 2 <= 2 * (420 - g) * US + p.mid2 <= 93 * US * 2
                links.append(
                    dict(
                        row=r,
                        second=(R38, h),
                        local=i,
                        shift2=p.mid2,
                        coincidences=p.n,
                        validation=later,
                    )
                )
    assert len({(z["second"], z["local"]) for z in links}) == len(links)
    counts["held_out_ge3"] = sum(z["validation"] >= 3 for z in links)
    counts["at_least20"] = sum(z["coincidences"] >= 20 for z in links)
    counts["files_linked"] = len({z["second"] for z in links})
    counts["days_linked"] = len({z["row"]["day"] for z in links})
    return dict(counts), links
