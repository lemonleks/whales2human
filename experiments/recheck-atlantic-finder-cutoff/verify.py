"""Independent primary-count check using exact ratios and minute best scores."""
import csv
import gzip
import io
import subprocess
from collections import Counter
from datetime import datetime, timedelta
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
SCREEN = "dfb6265327f568eb399cbf8bfa17026538b8e67e"
ATLANTIC = "experiments/echo-version-4/new/"
TRACKS = "experiments/whale-minutes/"
RECORDERS = ("BLE2018-384", "BLE2019-705", "SAV2018-509", "WIL2018-504",
             "HAT2018-501", "HAT2019-378", "VAC2018-510", "VAC2019-510")


def csv_at(revision, file):
    source = subprocess.check_output(["git", "show", f"{revision}:{file}"], cwd=ROOT)
    return list(csv.DictReader(io.StringIO(gzip.decompress(source).decode("utf-8"))))


def screen():
    beats = {(r["recorder"], r["recording"], r["whale"]) for r in csv_at(SCREEN, TRACKS + "beats.csv.gz")
             if float(r["power"]) >= 6}
    excluded = set()
    for station in RECORDERS:
        for whale in csv_at(SCREEN, TRACKS + f"whales/{station}.csv.gz"):
            time = whale["recording"]
            if (station, time, whale["whale"]) in beats and float(whale["uneven"]) >= 8:
                excluded.add(f"{station}_{time}")
    return excluded


def group_dates(manifest):
    overlaps = []
    starts = {}
    for row in manifest:
        key = row["recording"]
        start = datetime.strptime(key.split("_")[1], "%Y%m%dT%H%M%SZ")
        duration = float(row["seconds"])
        if duration <= 0:
            raise ValueError(f"Invalid duration: {key}")
        starts[key] = start.strftime("%Y%m%d")
        date = start.date()
        occupied = {starts[key]}
        last = start + timedelta(seconds=duration)
        while (date + timedelta(days=1)) <= last.date():
            date += timedelta(days=1)
            if datetime.combine(date, datetime.min.time()) < last:
                occupied.add(date.strftime("%Y%m%d"))
        if len(occupied) > 1:
            joined = set().union(*(group for group in overlaps if group & occupied))
            overlaps = [group for group in overlaps if not group & occupied]
            overlaps.append(occupied | joined)
    earliest = {date: min(group) for group in overlaps for date in group}
    return {key: earliest.get(date, date) for key, date in starts.items()}


def find_cutoff(train):
    old = [backed for _, finder, _, backed in train if finder == "old" and backed is not None]
    new = [(score, backed) for _, finder, score, backed in train if finder == "new" and backed is not None]
    if len(old) < 20:
        return None
    old_rate = Fraction(sum(old), len(old))
    for cutoff in sorted({score for score, _ in new}):
        surviving = [backed for score, backed in new if score >= cutoff]
        if len(surviving) >= 20 and Fraction(sum(surviving), len(surviving)) >= old_rate:
            return cutoff
    return None


def scores_at(lines, minute):
    min_mid, min_ms = float(minute["mid"]), float(minute["ms"])
    maxima = {}
    for line in lines:
        elapsed = min_mid - float(line["mid"])
        delay = float(line["ms"]) + float(line["way"]) * elapsed - 1
        if -20 <= elapsed <= 20 and -4 < delay - min_ms < 4:
            finder = line["finder"]
            value = float(line["score"])
            maxima[finder] = max(value, maxima.get(finder, float("-inf")))
    return maxima


def run():
    excluded = screen()
    manifest = [row for row in csv_at(ARCHIVE, ATLANTIC + "atlantic-recordings.csv.gz")
                if not row["error"] and row["recording"].split("_")[0] in RECORDERS]
    days_by_recording = group_dates(manifest)
    included = set(days_by_recording)
    removed = len(included & excluded)
    included -= excluded
    lines = {}
    training = []
    for line in csv_at(ARCHIVE, ATLANTIC + "atlantic-lines.csv.gz"):
        recording = line["recording"]
        finder = line["finder"]
        if recording in included and finder in ("new", "old"):
            lines.setdefault(recording, []).append(line)
            evidence = line["answer"] + "/" + line["side"]
            backed = True if "1" in evidence.split("/") else False if "0" in evidence.split("/") else None
            training.append((days_by_recording[recording], finder, float(line["score"]), backed))
    minutes = [row for row in csv_at(ARCHIVE, ATLANTIC + "atlantic-minutes.csv.gz")
               if row["recording"] in included and float(row["ms"]) >= 26]
    days = {days_by_recording[m["recording"]] for m in minutes} | {row[0] for row in training}
    cutoffs = {date: find_cutoff([row for row in training if row[0] != date]) for date in sorted(days)}
    found = Counter()
    for minute in minutes:
        key = minute["recording"]
        strongest = scores_at(lines.get(key, []), minute)
        cutoff = cutoffs[days_by_recording[key]]
        old = "old" in strongest
        new = cutoff is not None and strongest.get("new", float("-inf")) >= cutoff
        found["v3"] += old
        found["v4"] += new
        found[(old, new)] += 1
    issued = Counter()
    for date, finder, score, backed in training:
        cutoff = cutoffs[date]
        if finder == "old" or (cutoff is not None and score >= cutoff):
            issued[(finder, backed)] += 1
    print(f"Independent: {removed} propeller recordings excluded; {len(days)} scored dates")
    print(f"Independent minutes: {found['v4']}/{len(minutes)} v4 vs {found['v3']}/{len(minutes)} v3")
    print(f"Independent both {found[True, True]}, v4 only {found[False, True]}, "
          f"v3 only {found[True, False]}, neither {found[False, False]}")
    for version, finder in (("v4", "new"), ("v3", "old")):
        good = issued[(finder, True)]
        bad = issued[(finder, False)]
        unknown = issued[(finder, None)]
        print(f"Independent {version}: {good}/{good + bad} backed, {good + bad + unknown} issued, "
              f"{unknown} unadjudicable")
    print(f"Independent cutoff abstentions: {sum(value is None for value in cutoffs.values())}")


if __name__ == "__main__":
    run()
