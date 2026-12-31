"""Frozen comparison for T-5286. Run from the repository root."""
import argparse
from collections import Counter, defaultdict
import csv
import datetime as dt
import gzip
import hashlib
import io
import math
from pathlib import Path
import random
import re
import subprocess

import numpy as np

SOURCE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d:experiments/day-pace-canada/recordings.csv.gz"
BLOB = "71ac286ecca6a6d4b8157a074400910e4e6cf945"
DIGEST = "fa9b1b830b848f366daf917d7dc74b89fd314d15a28ec38677b59ed805399e1a"
SITES = {"376": (14, -53.46022), "504": (14, -53.46050),
         "377": (15, -49.19638), "506": (15, -49.19592),
         "385": (19, -49.38087), "509": (19, -46.52543)}
STATIONS = (14, 15, 19)
CELLS = [(station, side) for station in STATIONS for side in (-1, 1)]
PERIOD = dt.timedelta(minutes=20)
NAMES = ("fixed", "solar", "reversed")


def read_input():
    blob = subprocess.check_output(["git", "rev-parse", SOURCE], text=True).strip()
    raw = subprocess.check_output(["git", "cat-file", "blob", blob])
    if blob != BLOB or hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Source pin mismatch")
    rows = list(csv.DictReader(io.StringIO(gzip.decompress(raw).decode("utf-8"))))
    if len(rows) != 104063:
        raise ValueError("Source row count mismatch")
    records = {}
    for r in rows:
        station = int(r["station"].removeprefix("stn"))
        if station not in STATIONS:
            continue
        dev = r["deployment"]
        match = re.fullmatch(r"AMAR(\d+)\.1\.(\d{8}T\d{6})Z\.flac", r["recording"])
        if not match or dev != match[1] or dev not in SITES or SITES[dev][0] != station:
            raise ValueError("Unexpected station, deployment, or filename")
        start = dt.datetime.strptime(match[2], "%Y%m%dT%H%M%S")
        key = (dev, start)
        flag = r["unreadable"]
        if key in records or flag not in {"0", "1"}:
            raise ValueError("Duplicate record or invalid readability")
        records[key] = None
        if flag == "0":
            counts = (int(r["whale_minutes"]), int(r["shots"]))
            if min(counts) < 0:
                raise ValueError("Negative mark count")
            records[key] = counts
    return records


def anchors(day, longitude, latitude):
    g = 2 * math.pi * (day.timetuple().tm_yday - 1) / 365
    equation = 229.18 * (
        .000075 + .001868 * math.cos(g) - .032077 * math.sin(g)
        - .014615 * math.cos(2*g) - .040849 * math.sin(2*g))
    declination = (
        .006918 - .399912 * math.cos(g) + .070257 * math.sin(g)
        - .006758 * math.cos(2*g) + .000907 * math.sin(2*g)
        - .002697 * math.cos(3*g) + .001480 * math.sin(3*g))
    phi = math.radians(latitude)
    horizon = math.sin(math.radians(-.833))

    def hour_angle(d):
        return math.degrees(math.acos(
            (horizon - math.sin(phi) * math.sin(d)) / (math.cos(phi) * math.cos(d))))

    return 720 - 4 * (longitude + hour_angle(0)), (
        720 - 4 * (longitude + hour_angle(declination)) - equation)


def form_roster(records, latitude):
    eligible_day = Counter((dev, start.date()) for (dev, start), counts in records.items()
                           if counts is not None)
    dates = Counter(SITES[dev][0] for (dev, day), n in eligible_day.items()
                    if n >= 65 and 2015 <= day.year <= 2017 and 5 <= day.month <= 11)
    roster, audit = [], []
    excluded = Counter()
    for (dev, start), counts in sorted(records.items()):
        if not 6 <= start.hour < 14:
            continue
        day = start.date()
        station, longitude = SITES[dev]
        side = ""
        if not (2015 <= day.year <= 2017 and 5 <= day.month <= 11):
            state = "outside_calendar"
        elif eligible_day[dev, day] < 65:
            state = "short_day"
        elif counts is None:
            state = "unreadable_target"
        else:
            earlier = tuple(start - i * PERIOD for i in (1, 2, 3))
            past = [records.get((dev, t)) for t in earlier]
            if earlier[-1].date() != day or any(c is None for c in past):
                state = "censored_history"
            elif any(w != 0 or a >= 8 for w, a in past):
                state = "recent_mark"
            else:
                fixed, sun = anchors(day, longitude, latitude)
                displacement = sun - fixed
                if abs(displacement) < 30:
                    state = "clocks_too_close"
                else:
                    state = "eligible"
                    side = -1 if displacement < 0 else 1
                    week = (day - dt.timedelta(days=day.weekday())).toordinal() // 7
                    midpoint = (start.hour * 60 + start.minute
                                + (start.second + 339) / 60)
                    phase = (midpoint - fixed, midpoint - sun, midpoint - (2*fixed - sun))
                    roster.append((dev, station, day, start, week, side, phase,
                                   counts[0] >= 3, counts[1] >= 8, counts[0]))
        excluded[state] += 1
        audit.append((dev, station, start.isoformat(), state, side))
    return roster, audit, excluded, dates


def make_design(rows, clock):
    x = np.zeros((len(rows), 17))
    for i, (dev, station, day, start, week, side, phases, whale, shot, minutes) in enumerate(rows):
        x[i, tuple(SITES).index(dev)] = 1
        x[i, 6 + day.month - 5] = 1
        x[i, 13:] = [math.exp(-.5*((phases[clock] - center)/90)**2)
                     for center in (-180, -60, 60, 180)]
    return x


def fit(x, y):
    beta = np.zeros(x.shape[1])
    eye = np.eye(beta.size)
    for _ in range(100):
        z = x @ beta
        p = np.exp(-np.logaddexp(0, -z))
        gradient = x.T @ (p - y) + beta
        if np.max(np.abs(gradient)) <= 1e-8:
            return beta
        step = np.linalg.solve(x.T @ (x * (p * (1-p))[:, None]) + eye, gradient)
        objective = (np.logaddexp(0, z) - y*z).sum() + beta @ beta / 2
        size = 1
        while size >= 2**-30:
            proposal = beta - size * step
            t = x @ proposal
            value = (np.logaddexp(0, t) - y*t).sum() + proposal @ proposal / 2
            if value <= objective + 1e-12:
                beta = proposal
                break
            size /= 2
    raise ValueError("Ridge fit did not reach the declared gradient tolerance")


def score_roster(rows):
    labels = np.array([[r[7], r[8]] for r in rows], dtype=float)
    weeks = np.array([r[4] for r in rows])
    side = np.array([r[5] for r in rows])
    outcomes = np.full((len(rows), 2, 3), np.nan)
    for clock in range(3):
        x = make_design(rows, clock)
        for fold in range(5):
            test = weeks % 5 == fold
            train = np.isin(weeks % 5, [(fold+2) % 5, (fold+3) % 5])
            if not test.any():
                continue
            if len(set(side[train])) != 2:
                raise ValueError("Training fold lacks both phase strata")
            for k in range(2):
                y = labels[:, k]
                z = x[test] @ fit(x[train], y[train])
                outcomes[test, k, clock] = np.logaddexp(0, z) - y[test]*z
    if not np.isfinite(outcomes).all():
        raise ValueError("Missing predictions")
    return outcomes


def day_means(rows, losses, keep=None):
    days = defaultdict(list)
    for i, (r, loss) in enumerate(zip(rows, losses)):
        if keep is None or keep[i]:
            days[(r[0], r[1], r[2], r[4], r[5])].append(loss)
    return {key: np.mean(v, axis=0) for key, v in days.items()}


def aggregate(days, stations=STATIONS, sides=(-1, 1), omit_week=None):
    cells = defaultdict(list)
    for (_, station, day, week, side), losses in days.items():
        if station in stations and side in sides and week != omit_week:
            cells[station, side].append(losses)
    if len(cells) != len(stations)*len(sides):
        raise ValueError("A required station–stratum cell is empty")
    return np.mean([np.mean(v, axis=0) for v in cells.values()], axis=0)


def gain(losses):
    return 100 * (losses[:, :1] - losses[:, 1:]) / losses[:, :1]


def bootstrap(days):
    weeks = sorted({key[3] for key in days})
    bag = {w: i for i, w in enumerate(weeks)}
    sums = np.zeros((len(weeks), 6, 2, 3))
    counts = np.zeros((len(weeks), 6))
    for (_, station, day, week, side), value in days.items():
        k, cell = bag[week], CELLS.index((station, side))
        sums[k, cell] += value
        counts[k, cell] += 1
    rng = random.Random(49)
    values = []
    for _ in range(4000):
        draw = rng.choices(range(len(weeks)), k=len(weeks))
        count = np.sum(counts[draw], axis=0)
        if np.min(count) == 0:
            continue
        averaged = (np.sum(sums[draw], axis=0) / count[:, None, None]).mean(axis=0)
        whale, shot = gain(averaged)[:, 0]
        values.append((whale, shot, whale-shot))
    return len(values), np.percentile(values, [2.5, 97.5], axis=0) if values else None


def write_private(folder, rows, audit, losses):
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "target-audit.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["deployment", "station", "utc_start", "eligibility", "stratum"])
        writer.writerows(audit)
    if losses is None:
        return
    by_day = Counter((r[0], r[2]) for r in rows)
    cells = Counter((station, side) for dev, station, day, week, side in day_means(rows, losses))
    with (folder / "scored-cases.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["deployment", "station", "utc_start", "week", "stratum",
                         "whale_event", "shot_event", "whale_marks", "weight",
                         *[f"{event}_{clock}_loss" for event in ("whale", "shot") for clock in NAMES]])
        for (dev, station, day, start, week, side, phases, whale, shot, marks), loss in zip(rows, losses):
            weight = 1/(6*cells[station, side]*by_day[dev, day])
            writer.writerow([dev, station, start.isoformat(), week, side, int(whale), int(shot),
                             marks, weight, *loss.ravel()])


def summarize(rows, losses, positive_support):
    days = day_means(rows, losses)
    main = aggregate(days)
    gains = gain(main)
    for i, event in enumerate(("Whale", "Shots")):
        print(f"{event}: fixed {main[i, 0]:.6f}, solar {main[i, 1]:.6f}, "
              f"reversed {main[i, 2]:.6f}, solar gain {gains[i, 0]:+.4f}%")
    sides = [gain(aggregate(days, sides=(s,)))[:, 0] for s in (-1, 1)]
    print(f"Earlier/later solar gains: whale {sides[0][0]:+.4f}% / {sides[1][0]:+.4f}%; "
          f"shots {sides[0][1]:+.4f}% / {sides[1][1]:+.4f}%")
    for station, side in CELLS:
        means = aggregate(days, stations=(station,), sides=(side,))
        print(f"Cell {station:2d} {side:+d}: days {sum(k[1] == station and k[4] == side for k in days)}, "
              + ", ".join(f"{i:.6f}" for i in means.ravel()))
    for fold in range(5):
        selected = [r for r in rows if r[4] % 5 == fold]
        support = len({(r[0], r[2]) for r in selected})
        print(f"Fold {fold}: {len(selected)} targets, {support} site-days, "
              f"{sum(r[7] for r in selected)} whale, {sum(r[8] for r in selected)} shot")
    w = Counter(r[4] for r in rows)
    busiest = min(w, key=lambda k: (-w[k], k))
    without = [gain(aggregate(days, stations=tuple(s for s in STATIONS if s != station)))[0, 0]
               for station in STATIONS]
    no_week = gain(aggregate(days, omit_week=busiest))[0, 0]
    print("Whale gains without stations 14, 15, 19: " + ", ".join(f"{x:+.4f}%" for x in without))
    print(f"Without week {busiest} ({w[busiest]} targets): {no_week:+.4f}%")
    without_shots = aggregate(day_means(rows, losses, keep=[not r[8] for r in rows]))
    print(f"Whale gain on the retrospective quiet target subset: {gain(without_shots)[0,0]:+.4f}%")
    n, ci = bootstrap(days)
    gap = gains[0, 0] - gains[1, 0]
    print(f"Whale minus shot gain: {gap:+.4f} points")
    print(f"Complete bootstrap draws: {n}/4000")
    if n < 3800:
        print("Verdict: INCONCLUSIVE bootstrap support")
        return
    for name, interval in zip(("Whale", "Shots", "Gap"), ci.T):
        print(f"{name} 95% interval: [{interval[0]:+.4f}, {interval[1]:+.4f}]")
    candidate = (gains[0, 0] >= 1 and ci[0, 0] > 0 and all(x[0] > 0 for x in sides)
                 and min(without) > 0 and no_week > 0 and gains[0, 0] > gains[0, 1]
                 and gap >= .5 and ci[0, 2] > 0)
    if not positive_support:
        verdict = "INCONCLUSIVE positive target support"
    elif candidate:
        verdict = "SUNRISE-TRACKING CANDIDATE"
    elif ci[1, 0] < 1:
        verdict = "AGAINST A USEFUL INCREMENT"
    else:
        verdict = "INCONCLUSIVE"
    print(f"Verdict: {verdict}")


def supported(rows):
    date_counts = {c: len({(r[0], r[2]) for r in rows if (r[1], r[5]) == c}) for c in CELLS}
    weeks = {s: len({r[4] for r in rows if r[5] == s}) for s in (-1, 1)}
    return min(date_counts.values()) >= 5 and min(weeks.values()) >= 8


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private", type=Path, help="write case data to the assigned private directory")
    args = parser.parse_args()
    records = read_input()
    rows, audit, exclusions, dates = form_roster(records, 47)
    print(f"Readable site-days: {sum(dates.values())} ({dict(sorted(dates.items()))})")
    print("Morning target audit: " + str(dict(sorted(exclusions.items()))))
    print(f"Scored roster: {len(rows)} targets on {len({(r[0], r[2]) for r in rows})} site-days "
          f"in {len({r[4] for r in rows})} weeks")
    for side in (-1, 1):
        r = [r for r in rows if r[5] == side]
        print(f"Stratum {side:+d}: {len(r)} targets, {sum(a[7] for a in r)} whale, "
              f"{sum(a[8] for a in r)} shot, {sum(0 < a[9] < 3 for a in r)} weak whale")
    if not supported(rows):
        if args.private:
            write_private(args.private, rows, audit, None)
        print("Verdict: COVERAGE ONLY")
        return
    losses = score_roster(rows)
    if args.private:
        write_private(args.private, rows, audit, losses)
    positive_support = min(sum(r[k] for r in rows if r[5] == side)
                           for k in (7, 8) for side in (-1, 1)) >= 20
    summarize(rows, losses, positive_support)
    for latitude in (44, 50):
        subset, _, _, _ = form_roster(records, latitude)
        if supported(subset):
            value = gain(aggregate(day_means(subset, score_roster(subset))))[:, 0]
            print(f"Latitude {latitude}: {len(subset)} targets, whale {value[0]:+.4f}%, shots {value[1]:+.4f}%")
        else:
            print(f"Latitude {latitude}: coverage only")


if __name__ == "__main__":
    main()
