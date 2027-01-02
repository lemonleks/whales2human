"""T-5354. From T-2986 marks to paired timing residuals. Run from repo root."""

import csv
import gzip
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import pyarrow.parquet as pq

TABLES = Path("experiments/whale-minutes")
SITES = ("WIL2018-504", "HAT2019-378")


def verify(folder):
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        path = folder / name if name.endswith(".parquet") else Path(name)
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Input changed: {name}")


def rows(site, kind):
    with gzip.open(TABLES / kind / f"{site}.csv.gz", "rt") as f:
        yield from csv.DictReader(f)


def select(site, count):
    with (TABLES / "days.csv").open() as f:
        days = {
            r["day"]
            for r in csv.DictReader(f)
            if r["recorder"] == site and r["kind"] == "sperm"
        }
    slow = {r["recording"] for r in rows(site, "slow")}
    files = set()
    for r in rows(site, "recordings"):
        rec = r["recording"]
        time = datetime.strptime(rec, "%Y%m%dT%H%M%SZ")
        count["listed"] += 1
        if (
            time.hour * 3600 + time.minute * 60 + time.second + float(r["seconds"])
            >= 86400
        ):
            count["midnight"] += 1
        elif rec[:8] not in days:
            count["day"] += 1
        elif float(r["fit"] or 0) < 70:
            count["fit"] += 1
        elif rec in slow:
            count["slow"] += 1
        else:
            files.add(rec)
    tracks = {}
    for r in rows(site, "whales"):
        if r["recording"] not in files:
            continue
        if int(r["steady"] or 0) < 60 or not 0.5 <= float(r["uneven"] or 0) < 10:
            count["rejected_tracks"] += 1
            continue
        tracks[r["recording"], int(r["whale"])] = float(r["loud"] or 0) >= 20
    count["files_without_track"] = len(files) - len({r for r, w in tracks})
    return tracks


def triples(clicks, count):
    dips, controls = [], []
    count["marks"] += len(clicks)
    for i in range(1, len(clicks) - 1):
        a, left = clicks[i - 1]
        b, centre = clicks[i]
        c, right = clicks[i + 1]
        if not (5600 <= b - a <= 16000 and 5600 <= c - b <= 16000):
            count["gap"] += 1
            continue
        # Residual in half samples. Keep integer arithmetic through aggregation.
        triple = (i, b, c - a, left + right, 2 * b - a - c)
        if min(left, right) - centre >= 30:
            dips.append(triple)
        elif max(abs(left - centre), abs(right - centre)) <= 20:
            controls.append(triple)
        else:
            count["other_level"] += 1
    count["controls"] += len(controls)
    for i, t, span, level, error in dips:
        choices = [
            (abs(t - u), u, e)
            for j, u, length, power, e in controls
            if abs(i - j) >= 3
            and abs(t - u) <= 320000
            and 10 * abs(span - length) <= span
            and abs(level - power) <= 80
        ]
        if choices:
            _, u, e = min(choices)
            count["pairs"] += 1
            yield t, error, u, e
        else:
            count["unmatched"] += 1
            yield t, error, None, None


def clip(x):
    return min(800, max(-800, x))


def score(folder, site, cases, daily):
    cuts = Counter()
    tracks = select(site, cuts)
    groups = defaultdict(list)
    table = pq.read_table(
        folder / f"{site}.parquet",
        columns=["recording", "whale", "second", "loud"],
        filters=[("echo", "=", False), ("whale", ">=", 0)],
    )
    for rec, whale, t, level in zip(*(col.to_pylist() for col in table.columns)):
        if (rec, whale) in tracks:
            groups[rec, whale].append((round(t * 16000), round(level * 10)))
    print(site, dict(cuts))
    for screen in ("all", "loud"):
        count = Counter()
        files = set()
        for (rec, whale), loud in sorted(tracks.items()):
            if screen == "loud" and not loud:
                continue
            files.add(rec)
            count["tracks"] += 1
            for t, x, u, y in triples(sorted(groups[rec, whale]), count):
                cases.writerow([site, screen, rec, whale, t, x, u, y])
                sums = daily[site, screen, rec[:8]]
                if u is None:
                    sums["unmatched"] += 1
                    continue
                sums.update(
                    pairs=1,
                    dip=clip(x),
                    control=clip(y),
                    raw_dip=x,
                    raw_control=y,
                    abs_dip=abs(clip(x)),
                    abs_control=abs(clip(y)),
                    later=int(clip(x) > clip(y)),
                    tied=int(clip(x) == clip(y)),
                )
        print(screen, len(files), "files", dict(count))


def main(folder):
    verify(folder)
    daily = defaultdict(Counter)
    with (folder / "cases.csv").open("w", newline="") as f:
        cases = csv.writer(f, lineterminator="\n")
        cases.writerow(["site", "screen", "recording", "whale", "t", "x", "u", "y"])
        for site in SITES:
            score(folder, site, cases, daily)
    with (folder / "daily.csv").open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        fields = [
            "pairs",
            "unmatched",
            "dip",
            "control",
            "raw_dip",
            "raw_control",
            "abs_dip",
            "abs_control",
            "later",
            "tied",
        ]
        out.writerow(["site", "screen", "day", *fields])
        for key, sums in sorted(daily.items()):
            out.writerow([*key, *(sums[k] for k in fields)])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
