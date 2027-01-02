"""T-3580. Count competing directions at apparent missing beats."""

import csv
import gzip
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import date
from itertools import groupby
from pathlib import Path

import duckdb
import numpy as np

HERE = Path(__file__).resolve().parent
TABLES = HERE.parent / "whale-minutes"


def rows(folder, recorder):
    with gzip.open(TABLES / folder / f"{recorder}.csv.gz", "rt") as f:
        yield from csv.DictReader(f)


def screen(recorder, counts):
    with (TABLES / "days.csv").open() as f:
        days = {
            r["day"]
            for r in csv.DictReader(f)
            if r["recorder"] == recorder and r["kind"] == "sperm"
        }
    slow = {r["recording"] for r in rows("slow", recorder)}
    paced = defaultdict(set)
    for r in rows("whales", recorder):
        if int(r["steady"]) >= 60 and 0.5 <= float(r["uneven"] or "nan") < 10:
            paced[r["recording"]].add(int(r["whale"]))
    keep = {}
    for r in rows("recordings", recorder):
        name = r["recording"]
        counts["files"] += 1
        if name[:8] not in days:
            counts["day"] += 1
        elif not float(r["fit"] or "nan") >= 70:
            counts["fit"] += 1
        elif name in slow:
            counts["slow"] += 1
        elif len(paced[name]) < 2:
            counts["company"] += 1
        else:
            keep[name] = paced[name]
            counts["kept"] += 1
            counts["tracks"] += len(paced[name])
    return keep


def gaps(marks, counts):
    # All arithmetic in samples. Compare 10 times the gap to multiples
    # of x+y so that equality at either limit is exact.
    for b_id, train in marks.items():
        counts["marks"] += len(train)
        for (a, _), (b, angle), (c, _), (d, _) in zip(
            train, train[1:], train[2:], train[3:]
        ):
            x, y = sorted((b - a, d - c))
            counts["quartets"] += 1
            if x < 5600 or y > 16000 or 10 * y > 11 * x:
                counts["flanks"] += 1
                continue
            if 9 * (x + y) <= 10 * (c - b) <= 11 * (x + y):
                kind = "double"
            elif 9 * (x + y) <= 20 * (c - b) <= 11 * (x + y):
                kind = "ordinary"
            else:
                counts["ratio"] += 1
                continue
            yield b_id, b, c, angle, kind


def compare(marks, counts):
    times = {i: np.array([t for t, _ in train]) for i, train in marks.items()}
    for focal, b, c, angle, kind in gaps(marks, counts):
        centre = b + c  # twice the midpoint in samples
        hits = {200: set(), 400: set()}
        active = set()
        for i, train in marks.items():
            if i == focal:
                continue
            lo, hi = times[i].searchsorted(
                [(centre + 1) // 2 - 32000, centre // 2 + 32001]
            )
            before = after = 0
            windows = []
            for t, az in train[lo:hi]:
                delta = 2 * t - centre
                sep = abs((az - angle + 1800) % 3600 - 1800)
                if delta <= -4800:
                    before = max(before, sep)
                elif delta >= 4800:
                    after = max(after, sep)
                elif sep >= 200:
                    windows.append((delta, sep))
            for limit, found in hits.items():
                if min(before, after) >= limit:
                    active.add(limit)
                    for delta, sep in windows:
                        if sep >= limit:
                            found.update(
                                j for j in (-1, 0, 1) if abs(delta - j * 3200) <= 640
                            )
        for limit, found in hits.items():
            if limit not in active:
                counts[f"{kind}_unbracketed_{limit // 10}"] += 1
                continue
            yield (
                focal,
                b,
                c,
                kind,
                limit // 10,
                *(int(j in found) for j in (-1, 0, 1)),
            )


def summarize(site, daily):
    for angle in (20, 40):
        weeks = defaultdict(lambda: np.zeros((2, 4), dtype=int))
        for (name, day, deg, kind), row in daily.items():
            if deg == angle:
                weeks[date.fromisoformat(day).isocalendar()[:2]][
                    int(kind == "ordinary")
                ] += row
        print(site, angle, "degrees")
        for idx, kind in enumerate(("double", "ordinary")):
            data = np.array([weeks[w][idx] for w in sorted(weeks)])
            total = data.sum(axis=0)
            dates = sum(k[2:] == (angle, kind) for k in daily)
            print(
                kind,
                "dates",
                dates,
                "weeks",
                np.count_nonzero(data[:, 0]),
                "n left centre right",
                *total,
            )

            # Additive hit counts give a pooled percentage point contrast.
            def excess(v):
                n, left, mid, right = v.T
                return 50 * (2 * mid - left - right) / n

            print(f"excess {excess(total):.4f} pp")
            if idx == 0:
                draws = np.random.default_rng(672).integers(
                    len(data), size=(10000, len(data))
                )
                boot = data[draws].sum(axis=1)
                valid = boot[:, 0] > 0
                low, high = np.percentile(excess(boot[valid]), [2.5, 97.5])
                omit = excess(total - data)
                print(
                    f"95% [{low:.4f}, {high:.4f}] invalid {sum(~valid)} "
                    f"omit [{omit.min():.4f}, {omit.max():.4f}]"
                )


def held_starts(path, site):
    with path.open() as f:
        return {
            Path(r["path"]).name.split(".")[1]
            for r in csv.DictReader(f)
            if r["split"] == "held" and (site == "NEC" or "/AMAR384." in r["path"])
        }


def main(out):
    manifests = {
        "adeon-coupling-files.csv": HERE.parent / "adeon-coupling-files.csv",
        "aeon-coupling-files.csv": out / "aeon-coupling-files.csv",
    }
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        path = (out if name.endswith(".parquet") else TABLES) / name
        path = manifests.get(name, path)
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"wrong version of {name}")
    held = {
        "BLE": held_starts(manifests["adeon-coupling-files.csv"], "BLE"),
        "NEC": held_starts(manifests["aeon-coupling-files.csv"], "NEC"),
    }
    excluded = {site: {t[:8] for t in starts} for site, starts in held.items()}
    with (out / "cases.csv").open("w") as cases, (out / "days.csv").open("w") as days:
        writer = csv.writer(cases, lineterminator="\n")
        writer.writerow(
            [
                "site",
                "recorder",
                "recording",
                "focal",
                "b",
                "c",
                "kind",
                "degrees",
                "l",
                "mid",
                "r",
            ]
        )
        dates = csv.writer(days, lineterminator="\n")
        dates.writerow(
            ["site", "recorder", "day", "degrees", "kind", "n", "l", "mid", "r"]
        )
        for site, names in [
            ("BLE", ["BLE2018-384"]),
            ("NEC", ["2022", "2023", "2024"]),
        ]:
            daily = defaultdict(lambda: np.zeros(4, dtype=int))
            screened = set()
            for name in names:
                counts = Counter()
                keep = screen(name, counts)
                screened.update(keep)
                keep = {
                    t: tracks
                    for t, tracks in keep.items()
                    if t[:8] not in excluded[site]
                }
                counts["retained_files"] = len(keep)
                counts["retained_tracks"] = sum(map(len, keep.values()))
                clicks = duckdb.execute(
                    """
                    SELECT recording, whale, second, bearing FROM read_parquet(?)
                    WHERE recording IN (SELECT unnest(?))
                      AND whale >= 0 AND NOT echo AND bearing IS NOT NULL AND second IS NOT NULL
                    ORDER BY recording, second
                """,
                    [str(out / (name + ".parquet")), sorted(keep)],
                ).fetchall()
                for rec, group in groupby(clicks, key=lambda x: x[0]):
                    if rec not in keep:
                        continue
                    marks = defaultdict(list)
                    for _, i, t, az in group:
                        if i in keep[rec]:
                            marks[i].append((round(t * 16000), round(az * 10)))
                    for row in compare(marks, counts):
                        writer.writerow((site, name, rec, *row))
                        _, _, _, kind, deg, *hits = row
                        daily[name, rec[:8], deg, kind] += [1, *hits]
                del clicks
                print(name, dict(counts))
            matched = screened & held[site]
            print(
                site,
                "held matches",
                len(matched),
                "dates",
                len({t[:8] for t in matched}),
                "excluded files",
                sum(t[:8] in excluded[site] for t in screened),
            )
            for key in sorted(daily):
                dates.writerow((site, *key, *daily[key]))
            summarize(site, daily)

    # No gap spans two recordings. Removing whole dates must leave every
    # other daily total unchanged, including misses and both angles.
    with (HERE / "days.csv").open() as archive, (out / "days.csv").open() as replay:
        original = list(csv.DictReader(archive))
        expected = [r for r in original if r["day"] not in excluded[r["site"]]]
        if list(csv.DictReader(replay)) != expected:
            raise ValueError("retained counts differ from the exploratory daily table")
    for site in held:
        removed = [
            r for r in original if r["site"] == site and r["day"] in excluded[site]
        ]
        doubles = sum(
            int(r["n"])
            for r in removed
            if r["degrees"] == "20" and r["kind"] == "double"
        )
        print(
            site,
            "excluded scoring dates",
            len({r["day"] for r in removed}),
            "doubles",
            doubles,
        )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
