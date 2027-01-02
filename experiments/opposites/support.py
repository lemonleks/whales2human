"""Trace the frozen selections on the original inputs. See support.md."""

import csv
import gzip
import runpy
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import numpy as np

s = SimpleNamespace(**runpy.run_path(str(Path(__file__).with_name("score.py"))))


def day_names(dirs, tags):
    dates = {}
    for folder in dirs:
        for p in Path(folder).glob("sw*prh*.mat"):
            prefix = p.name.split("prh")[0]
            tag = prefix[5:]
            if tag in tags:
                date = datetime.strptime(prefix[2:8], "%y_%j").date().isoformat()
                assert dates.setdefault(tag[:3], date) == date
    assert set(dates) == {tag[:3] for tag in tags}
    return dates


def screen(w, calls, depth, tag):
    a, b = w["t"], w["end"]
    if any(x["own"] == "" and x["t"] < b + 10 and x["end"] > a - 3 for x in calls):
        return "unknown"
    if not s.under(depth, tag, a, b + 10):
        return "depth"
    other = [x for x in calls if x["own"] == "0.0"]
    if any(x["t"] <= a < x["end"] for x in other):
        return "already"
    overlap = [x for x in other if a < x["t"] < b]
    for x in overlap:
        errors = abs(x["clicks"][:, None] - w["clicks"])
        if (errors.min(axis=1) < 0.001).sum() >= 2:
            return "shared"
    if overlap:
        return "overlap"
    return "clean" if any(b <= x["t"] <= b + 2 for x in other) else "neither"


def supported(a):
    return set(a[a[:, 0] == 1, 2]) & set(a[a[:, 0] == 0, 2])


def tag_support(path, dirs):
    calls, z = s.calls(path), s.depths(dirs)
    dates = day_names(dirs, calls)
    gaps = s.kinetics_cases(calls, z)
    returns = s.repair_cases(calls, z)
    dives = s.icon_cases(calls, z)
    count = defaultdict(Counter)
    for tag, rows in calls.items():
        c = count[tag[:3]]
        own = [w for w in rows if w["own"] == "1.0"]
        c["own"] += len(own)
        c.update(screen(w, rows, z, tag) for w in own)
        fs, depth = z[tag]
        edges = np.diff((depth > 30).astype(int))
        ends = np.flatnonzero(edges == -1)
        for start in np.flatnonzero(edges == 1) + 1:
            c["cross"] += 1
            stop = ends[ends >= start]
            if not len(stop):
                c["open"] += 1
            elif depth[start : stop[0] + 1].max() < 300:
                c["shallow"] += 1
            elif not any(start / fs - 300 <= w["t"] < start / fs for w in own):
                c["no_row"] += 1
            else:
                c["dive"] += 1
    days = sorted(dates, key=dates.get)
    print("1 date own fail_depth used last risk2 starts2 risk6 starts6 log_ratio")
    for day in days:
        g = np.array(gaps.get(day, []), float).reshape(-1)
        with np.errstate(all="ignore"):
            value = s.kinetics(g[:, None])
        counts = [
            (int((g >= a).sum()), int(((g >= a) & (g < b)).sum()))
            for a, b in [(2, 4), (6, 10)]
        ]
        n = count[day]["own"]
        print(
            1,
            dates[day],
            n,
            n - len(g),
            len(g),
            np.isinf(g).sum(),
            *counts[0],
            *counts[1],
            f"{value:+.6f}" if np.isfinite(value) else "undefined_rate",
        )
    pooled = np.array([r for rows in returns.values() for r in rows], float)
    print(
        "2 date own unknown depth already shared neither eligible overlap clean over_returns clean_returns pooled_used day_used strata_O/C difference"
    )
    for day in days:
        c = count[day]
        a = np.array(returns.get(day, []), float).reshape(-1, 4)
        excluded = [c[k] for k in ("unknown", "depth", "already", "shared", "neither")]
        assert c["own"] == sum(excluded) + len(a)
        assert c["overlap"] == a[:, 0].sum() and c["clean"] == len(a) - c["overlap"]
        strata = Counter((k, g) for g, _, k, _ in a)
        groups = ",".join(f"{strata[k, 1]}/{strata[k, 0]}" for k in range(4))
        value = s.repair(a)
        print(
            2,
            dates[day],
            c["own"],
            *excluded,
            len(a),
            c["overlap"],
            c["clean"],
            *(int(a[a[:, 0] == g, 1].sum()) for g in (1, 0)),
            np.isin(a[:, 2], list(supported(pooled))).sum(),
            np.isin(a[:, 2], list(supported(a))).sum(),
            groups,
            f"{value:+.6f}" if np.isfinite(value) else "no_shared_stratum",
        )
    print("4 date crossings open shallow no_row used rank")
    for day in days:
        c = count[day]
        assert c["dive"] == len(dives.get(day, []))
        assert c["cross"] == c["open"] + c["shallow"] + c["no_row"] + c["dive"]
        assert c["dive"] < 15
        print(
            4,
            dates[day],
            c["cross"],
            c["open"],
            c["shallow"],
            c["no_row"],
            c["dive"],
            "below_minimum",
        )


def gulf_support(folder):
    count = defaultdict(Counter)
    for key in s.TABLES:
        readings = defaultdict(list)
        with gzip.open(folder / f"minutes-{key}.csv.gz", "rt") as f:
            for r in csv.DictReader(f):
                if float(r["interval"]) > 0:
                    readings[r["whale"]].append(float(r["time"]))
        times = {k: np.array(sorted(t))[:, None] for k, t in readings.items()}
        with (folder / f"pairs-{key}.csv").open() as f:
            for r in csv.DictReader(f):
                a, b = times.get(r["whale"]), times.get(r["other"])
                start = s.common(a, b) if a is not None and b is not None else None
                date = (
                    datetime.fromtimestamp(start, timezone.utc).date().isoformat()
                    if start is not None
                    else "undated"
                )
                c = count[date]
                c["rows"] += 1
                if not float(r["seconds"]) >= 300:
                    c["short"] += 1
                elif not float(r["apart"]) >= 0.04:
                    c["angle"] += 1
                elif start is None:
                    c["no_match"] += 1
                elif not float(r["repeats"]) <= 0.2:
                    c["repeats"] += 1
                elif float(r["twin"]) > 0.25:
                    c["twin"] += 1
    pairs = s.pace_cases(folder)
    print(
        "5 UTC_date pairs short angle no_match all repeats twin screened all_now all_shift all_diff screen_now screen_shift screen_diff"
    )
    for date in sorted(count):
        c = count[date]
        a = np.array(pairs.get(date, []), float).reshape(-1, 11)
        kept = a[a[:, 0] == 1]
        assert c["rows"] == c["short"] + c["angle"] + c["no_match"] + len(a)
        assert len(a) == c["repeats"] + c["twin"] + len(kept)
        stats = []
        for rows in (a, kept):
            n, m = map(int, rows[:, [5, 10]].sum(0))
            value = f"{s.pace(rows, False):+.6f}" if n and m else "zero_denominator"
            stats.extend([n, m, value])
        print(
            5,
            date,
            c["rows"],
            c["short"],
            c["angle"],
            c["no_match"],
            len(a),
            c["repeats"],
            c["twin"],
            len(kept),
            *stats,
        )


if __name__ == "__main__":
    tag_support(sys.argv[1], sys.argv[2:4])
    gulf_support(Path(sys.argv[4]))
