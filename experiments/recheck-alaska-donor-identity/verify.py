"""Independently rebuild the Alaska forecast panel and recount held-week losses."""
import argparse
from collections import Counter
import csv
from datetime import datetime, timedelta
import hashlib
import io
import math
from pathlib import Path
import re
import subprocess

import numpy as np

BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
PERIODS = (
    ("PT", "2013-09-12", "2014-03-20"),
    ("AB", "2017-04-30", "2017-09-14"),
)


def complete_hours():
    records = {}
    all_stamps = Counter()
    plan = Path(__file__).with_name("plan.md").read_text(encoding="utf-8")
    inputs = re.findall(r"\| (CB-1|CB-2|PT|AB|QN)\.csv \| .([a-f0-9]{64}). \|", plan)
    if len(inputs) != 5:
        raise ValueError("Five expected input digests in the plan")
    for file, digest in inputs:
        output = subprocess.check_output(
            ["git", "show", f"{BASE}:experiments/killer-whale-visits/hourly/{file}.csv"])
        assert hashlib.sha256(output).hexdigest() == digest
        station = file[:2]
        reader = csv.reader(io.StringIO(output.decode("utf-8")))
        assert next(reader) == ["tbin", "Count_Click", "Count_Bin", "Effort_Bin", "Effort_Sec"]
        for stamp, _, count, bins, seconds in reader:
            date, time = stamp.split()
            month, day, year = map(int, date.split("/"))
            hour, minute = map(int, time.split(":"))
            if minute != 0:
                continue
            integer_hour = datetime(year, month, day).toordinal() * 24 + hour
            key = (station, integer_hour)
            all_stamps[key] += 1
            if int(bins) == 12 and int(seconds) == 3600:
                records[key] = int(count)
    return {key: count for key, count in records.items() if all_stamps[key] == 1}


def panel(table, stations, first, last):
    complete = {station: {hour for (name, hour) in table if name == station}
                for station in stations}
    joint = complete["QN"] & complete["CB"] & complete[stations[2]]
    issue_hours = sorted(
        complete["QN"] & {hour + 1 for hour in joint} & {hour + 2 for hour in joint}
        & {hour + 3 for hour in joint} & set(range(first + 3, last))
    )
    result = []
    for hour in issue_hours:
        raw = [table["QN", hour], *(table[site, hour - lag] for site in stations for lag in (1, 2, 3))]
        assert all(0 <= count <= 12 for count in raw)
        marks = [int(count > 0) for count in raw]
        if marks[1] == 0:
            result.append((hour, *marks))
    return np.array(result, dtype=int).reshape((-1, 11))


def rates_and_columns(train, trial):
    by_clock = []
    for start in (5, 8):
        keyed = {
            int(row[0] - lag): int(row[start + lag - 1])
            for row in train for lag in (1, 2, 3)
        }
        sums = [0.5] * 4
        counts = [1] * 4
        for hour, positive in keyed.items():
            index = (hour % 24) // 6
            sums[index] += positive
            counts[index] += 1
        by_clock.append(np.clip(np.array(sums) / counts, 0.05, 0.95))

    def matrix(rows):
        stamps = rows[:, 0]
        calendar = np.array([datetime.fromordinal(int(stamp // 24)).timetuple().tm_yday - 1
                             for stamp in stamps])
        theta = (stamps % 24) / 24 * (2 * math.pi)
        phi = calendar / 365.2425 * (2 * math.pi)
        local = [np.ones(len(rows)), np.sin(theta), np.cos(theta), np.sin(phi), np.cos(phi),
                 rows[:, 3], rows[:, 4]]
        periods = ((stamps[:, None] - np.array([1, 2, 3])) % 24) // 6
        expected = np.array(by_clock)[:, periods]
        local.extend(expected[:, :, 0] * 2 - 1)
        observed = np.stack([rows[:, 5:8], rows[:, 8:11]])
        deviation = (observed - expected) / np.sqrt(expected - expected**2) * 0.2
        return np.column_stack([*local, (deviation[0] + deviation[1]) * 0.5,
                                np.diff(deviation, axis=0)[0] * -0.5])

    return matrix(train), matrix(trial)


def estimate(design, label, query):
    n, dimensions = design.shape
    coefficient = np.zeros(dimensions)
    coefficient[0] = math.log((sum(label) + 0.5) / (n - sum(label) + 0.5))
    shrink = np.array([0.0, *([0.004] * (dimensions - 1))])
    for _ in range(300):
        fitted = 1 / (1 + np.exp(-np.sum(design * coefficient, axis=1)))
        coefficient = (1 - shrink) * coefficient + 0.2 * ((label - fitted)[:, None] * design).mean(axis=0)
    return 1 / (1 + np.exp(-np.sum(query * coefficient, axis=1)))


def campaign_predictions(table, other, start, end):
    first = datetime.fromisoformat(start).toordinal() * 24
    last = (datetime.fromisoformat(end).toordinal() + 1) * 24
    rows = panel(table, ("QN", "CB", other), first, last)
    weeks = (rows[:, 0] - first) // 168
    result = []
    for week in range(4, (last - first - 1) // 168 + 1):
        train = rows[weeks < week]
        trial = rows[weeks == week]
        if not len(trial) or len(set(train[:, 1])) != 2:
            continue
        design, query = rates_and_columns(train, trial)
        probabilities = np.column_stack([
            estimate(design[:, :width], train[:, 1], query[:, :width]) for width in (9, 12, 15)
        ])
        for row, probabilities_for_hour in zip(trial, probabilities):
            hour, outcome = map(int, row[:2])
            stamp = datetime.fromordinal(hour // 24) + timedelta(hours=hour % 24)
            result.append((stamp, outcome, int(row[5]), int(row[8]), probabilities_for_hour))
    return result


def compare_file(file, made):
    with file.open(encoding="utf-8", newline="") as stream:
        published = csv.DictReader(stream)
        checked = 0
        for row in published:
            key = (row["campaign"], datetime.fromisoformat(row["issue"]))
            actual = made.pop(key)
            assert tuple(map(int, [row["target"], row["CB1"], row["other1"]])) == actual[:3], key
            expected = [float(row[name]) for name in ("local", "pooled", "identity")]
            np.testing.assert_allclose(expected, actual[3], rtol=0, atol=2e-12, err_msg=str(key))
            checked += 1
    assert not made, sorted(made)[:5]
    print(f"verified {checked} archived forecast rows and all model probabilities")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--against", type=Path)
    args = parser.parse_args()
    table = complete_hours()
    campaign_losses = []
    forecasts = {}
    for campaign in PERIODS:
        other, _, _ = campaign
        rows = campaign_predictions(table, *campaign)
        forecasts.update({(other, stamp): (outcome, cb, alternative, probabilities)
                          for stamp, outcome, cb, alternative, probabilities in rows})
        primary = [(outcome, probabilities) for _, outcome, cb, alternative, probabilities
                   in rows if cb != alternative]
        loss = np.mean([
            [-math.log(float(np.clip(p if outcome else 1 - p, 1e-12, 1 - 1e-12)))
             for p in probabilities] for outcome, probabilities in primary
        ], axis=0) if primary else np.full(3, np.nan)
        campaign_losses.append(loss)
        print(f"verified {other} scored={len(rows)} primary={len(primary)} "
              f"positives={sum(outcome for outcome, _ in primary)} "
              f"local={loss[0]:.6f} pooled={loss[1]:.6f} identity={loss[2]:.6f} gain={loss[1] - loss[2]:+.6f}")
    local, pooled, identity = np.mean(campaign_losses, axis=0)
    print(f"verified equal campaign local={local:.6f} pooled={pooled:.6f} "
          f"identity={identity:.6f} gain={pooled - identity:+.6f}")
    if args.against:
        compare_file(args.against, forecasts)


if __name__ == "__main__":
    main()
