"""Re-evaluate T-4607 with UTC-date-held cutoff selection."""
import argparse
import csv
import gzip
import hashlib
import io
import math
import random
import re
import subprocess
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
BEAT = "dfb6265327f568eb399cbf8bfa17026538b8e67e"
ATLANTIC = "experiments/echo-version-4/new/atlantic-"
TRACKS = "experiments/whale-minutes/"
KNOWN_MISSED = {"VAC2019-510_20200308T180101Z", "VAC2019-510_20200308T182101Z"}
MINUTES = "minutes"
SEED = 4607
DRAWS = 10000
VOTE = {
    "BLE2018-384": "f06cf36c66e800dc89687bea73bab281bc5138633b2089e8c46201f1222369a4",
    "BLE2019-705": "db316cbfee1c328bfce056ba338da943fc9de7219ef532c56378b2973bc53f6e",
    "SAV2018-509": "b6d4bee424e63963bf634969441f0b8d214932bab09ec1f2b853aa3cb6149144",
    "WIL2018-504": "2fd3e6686ee714caf626612f03eb74e6cd36145f9bf3ba56c386a9d6fd89e08e",
    "HAT2018-501": "aede0fa88516a820216e7320afe9b4da544963369005088c8a5f470f5e501df2",
    "HAT2019-378": "34d1083141bbbffe3aaec9f6c2d71eaf6b3d31c0831727046dc20b77c20ca26e",
    "VAC2018-510": "ac5cba2e7f6eb325f0e575dac3292d7610b33b7f6fa24ccbc338931c74e87265",
    "VAC2019-510": "cd95f24a0752de8038da8c0f8510142795dbfb87f378fc33aa6e4365a87ab0b0",
}
DIGEST = {
    "recordings": "87e3da75d98a6120822bfc7261c9c2a835ed2cfae36d30e6de1efd90286d59c7",
    "lines": "aa39845b2d9bb64c69499dbe6371f8cc0390a332ff7be3811f33c1dab6e0946e",
    MINUTES: "a8be314235e68e11cd5f34cf0e61b6a01df3ae06868d4f4d7ed9f37ee0315677",
}


def read(pin, path, sha256):
    blob = subprocess.check_output(["git", "show", f"{pin}:{path}"], cwd=ROOT)
    if hashlib.sha256(blob).hexdigest() != sha256:
        raise ValueError(f"Input digest mismatch: {path}")
    with io.TextIOWrapper(gzip.GzipFile(fileobj=io.BytesIO(blob)), encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def unique(rows, key):
    values = {}
    for row in rows:
        index = key(row)
        if index in values:
            raise ValueError(f"Duplicate key: {index}")
        values[index] = row
    return values


def number(value):
    n = float(value)
    if not math.isfinite(n):
        raise ValueError(f"Nonfinite number: {value}")
    return n


def recording_parts(key):
    recorder, stamp = key.rsplit("_", 1)
    if not re.fullmatch(r"\d{8}T\d{6}Z", stamp):
        raise ValueError(f"Invalid UTC key: {key}")
    return recorder, datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")


def propeller_keys():
    beats = read(BEAT, TRACKS + "beats.csv.gz", "8a762ec685005ed0146476366aed58b6a46c82ca8ecd444de815834919d24421")
    masks = set()
    for recorder, sha in VOTE.items():
        key = lambda row: (row["recording"], row["whale"])
        lookup = unique((row for row in beats if row["recorder"] == recorder), key)
        whales = unique(read(BEAT, TRACKS + f"whales/{recorder}.csv.gz", sha), key)
        if whales.keys() != lookup.keys():
            raise ValueError(f"Propeller join is incomplete for {recorder}")
        for track, row in whales.items():
            if number(row["uneven"]) >= 8 and number(lookup[track]["power"]) >= 6:
                masks.add(f"{recorder}_{track[0]}")
    return masks


def backed(row):
    flags = {int(row["answer"]), int(row["side"])}
    if not flags <= {-1, 0, 1}:
        raise ValueError(f"Invalid confirmation flags: {flags}")
    return max(flags)


def prepare(tables):
    manifest = unique(tables["recordings"], lambda row: row["recording"])
    recording_starts = {}
    adjacent_dates = {}
    errors = set()
    for key, row in manifest.items():
        recorder, stamp = recording_parts(key)
        if recorder not in VOTE:
            continue
        if row["error"]:
            errors.add(key)
            continue
        duration = number(row["seconds"])
        if duration <= 0:
            raise ValueError(f"Invalid recording duration: {key}")
        start = stamp.replace(hour=0, minute=0, second=0)
        recording_starts[key] = start
        end = stamp + timedelta(seconds=duration)
        current = start
        following = current + timedelta(days=1)
        while following < end:
            adjacent_dates[following] = current
            current = following
            following += timedelta(days=1)
    recording_dates = {}
    for key, date in recording_starts.items():
        while date in adjacent_dates:
            date = adjacent_dates[date]
        recording_dates[key] = date.strftime("%Y%m%d")
    print("Midnight links:", ", ".join(
        f"{a:%Y%m%d}/{b:%Y%m%d}" for b, a in sorted(adjacent_dates.items())
    ) or "none")
    lines = defaultdict(list)
    minutes = defaultdict(list)
    excluded_lines = excluded_minutes = early = 0
    for row in tables["lines"]:
        key = row["recording"]
        if key not in manifest:
            raise ValueError(f"Line has no manifest key: {key}")
        if row["finder"] not in {"old", "new"}:
            continue
        if key in errors:
            excluded_lines += 1
        if key in recording_dates:
            candidate = tuple(number(row[field]) for field in ("mid", "ms", "way", "score"))
            lines[key].append((row["finder"], *candidate, backed(row)))
    for locator, row in enumerate(tables[MINUTES], 2):
        key = row["recording"]
        if key not in manifest:
            raise ValueError(f"Minute has no manifest key: {key}")
        if key in errors:
            excluded_minutes += 1
        if key in recording_dates:
            delay = number(row["ms"])
            if delay >= 26:
                minutes[key].append((locator, number(row["mid"]), delay))
            else:
                early += 1
    print(f"Manifest errors: {len(errors)} recordings, {excluded_lines} old/new lines, {excluded_minutes} minute rows")
    print("Manifest error keys:", ", ".join(sorted(errors)) or "none")
    print(f"Eligible-recording minutes below 26 ms: {early}")
    return recording_dates, lines, minutes


def threshold(old, new):
    """Select a full score tier by exact ratio comparison."""
    if len(old) < 20:
        return None
    backed_old = sum(old)
    counts = defaultdict(Counter)
    for score, label in new:
        counts[score][label] += 1
    passed = None
    total = good = 0
    for score, labels in sorted(counts.items(), reverse=True):
        good += labels[1]
        total += labels.total()
        if total >= 20 and good * len(old) >= backed_old * total:
            passed = score
    return passed


def match(midpoint, delay, line):
    _, mid, ms, way, _, _ = line
    offset = midpoint - mid
    return abs(offset) <= 20 and abs(ms + way * offset - 1 - delay) < 4


def evaluate(recording_dates, lines, minutes, out=(), pooled=False, retain_misses=False):
    active = sorted(key for key in recording_dates if key not in out and (lines[key] or minutes[key]))
    by_date = defaultdict(list)
    for key in active:
        by_date[recording_dates[key]].append(key)
    old, new = defaultdict(list), defaultdict(list)
    for date, keys in by_date.items():
        for key in keys:
            for finder, _, _, _, score, label in lines[key]:
                if label != -1:
                    if finder == "old":
                        old[date].append(label)
                    else:
                        new[date].append((score, label))
    tallies = {}
    details = {}
    misses = []
    for date, keys in sorted(by_date.items()):
        training = [d for d in by_date if pooled or d != date]
        prior_old = [item for d in training for item in old[d]]
        prior_new = [item for d in training for item in new[d]]
        cutoff = threshold(prior_old, prior_new)
        stats = Counter()
        for key in keys:
            emitted = {f: [] for f in ("old", "new")}
            for line in lines[key]:
                finder, _, _, _, score, label = line
                if finder == "old" or (cutoff is not None and score >= cutoff):
                    emitted[finder].append(line)
                    stats[f"{finder}_issued"] += 1
                    stats[f"{finder}_labelled"] += label >= 0
                    stats[f"{finder}_backed"] += label == 1
            for locator, mid, delay in minutes[key]:
                o = any(match(mid, delay, line) for line in emitted["old"])
                n = any(match(mid, delay, line) for line in emitted["new"])
                stats[MINUTES] += 1
                stats["old_hits"] += o
                stats["new_hits"] += n
                stats["both" if o and n else "old_only" if o else "new_only" if n else "neither"] += 1
                if retain_misses and not (o and n):
                    misses.append((locator, key, int(o), int(n)))
        tallies[date] = stats
        details[date] = (cutoff, sum(prior_old), len(prior_old), len(prior_new), len(keys))
    return tallies, details, misses


def sums(tallies):
    total = Counter()
    for tally in tallies:
        total.update(tally)
    return total


def metrics(s):
    gain = 100 * (s["new_hits"] - s["old_hits"]) / s[MINUTES] if s[MINUTES] else None
    backed_delta = None
    if s["old_labelled"] and s["new_labelled"]:
        backed_delta = 100 * (s["new_backed"] / s["new_labelled"] - s["old_backed"] / s["old_labelled"])
    return gain, backed_delta


def bootstrap(tallies):
    rng = random.Random(SEED)
    dates = sorted(tallies)
    by_date = [tallies[d] for d in dates]
    result = [[], []]
    for _ in range(DRAWS):
        selected = (by_date[rng.randrange(len(by_date))] for _ in dates)
        for values, value in zip(result, metrics(sums(selected))):
            if value is not None:
                values.append(value)
    return [(interval(values), DRAWS - len(values)) for values in result]


def interval(values):
    if not values:
        return None
    ordered = sorted(values)
    bounds = []
    for p in (.025, .975):
        index = (len(ordered) - 1) * p
        low, high = math.floor(index), math.ceil(index)
        bounds.append(ordered[low] + (index - low) * (ordered[high] - ordered[low]))
    return tuple(bounds)


def signed(x):
    return "unavailable" if x is None else f"{x:+.3f}"


def summarize(label, result, with_intervals=False):
    tallies, details, _ = result
    s = sums(tallies.values())
    gain, delta = metrics(s)
    print(f"{label}: {s['new_hits']}/{s[MINUTES]} v4 vs {s['old_hits']}/{s[MINUTES]} v3; gain {signed(gain)} pp")
    print(f"  backed: {s['new_backed']}/{s['new_labelled']} v4 vs {s['old_backed']}/{s['old_labelled']} v3; change {signed(delta)} pp")
    print(f"  issued: {s['new_issued']} v4, {s['old_issued']} v3; unadjudicable: "
          f"{s['new_issued'] - s['new_labelled']} v4, {s['old_issued'] - s['old_labelled']} v3")
    print(f"  {len(tallies)} dates ({sum(bool(c[MINUTES]) for c in tallies.values())} with minutes), "
          f"{sum(x[4] for x in details.values())} active recordings, "
          f"{sum(x[0] is None for x in details.values())} cutoff abstentions; "
          f"both {s['both']}, v4 only {s['new_only']}, v3 only {s['old_only']}, neither {s['neither']}")
    if with_intervals:
        bands = bootstrap(tallies)
        for name, (bounds, invalid) in zip(("gain", "backing change"), bands):
            description = " to ".join(map(signed, bounds)) if bounds is not None else "unavailable"
            print(f"  {name} 95% date interval: {description} pp; {invalid} invalid draws")
        return bands
    return None


def report_exclusions(label, excluded, dates, lines, minutes):
    keys = sorted(set(dates) & excluded)
    print(f"{label}: {len(keys)} recordings, {sum(len(lines[k]) for k in keys)} lines, "
          f"{sum(len(minutes[k]) for k in keys)} eligible minutes")
    print("  keys:", ", ".join(keys) or "none")


def run(args):
    tables = {name: read(BASE, ATLANTIC + name + ".csv.gz", digest) for name, digest in DIGEST.items()}
    dates, lines, minutes = prepare(tables)
    mask = propeller_keys()
    report_exclusions("Propeller exclusions", mask, dates, lines, minutes)
    report_exclusions("Known missed propeller exclusions", KNOWN_MISSED, dates, lines, minutes)
    run_variant = lambda out=(), pooled=False, misses=False: evaluate(dates, lines, minutes, out, pooled, misses)
    result = run_variant(mask, misses=args.misses)
    daily, details, misses = result
    if not daily:
        raise ValueError("No eligible dates")
    (gain_interval, gain_invalid), (back_interval, back_invalid) = summarize(
        "Screened date-held", result, with_intervals=True
    )
    dominant = min(daily, key=lambda date: (-daily[date][MINUTES], date))
    reduced = run_variant(mask | {key for key, date in dates.items() if date == dominant})
    summarize(f"Without dominant UTC date {dominant}", reduced)
    summarize("Date-held without propeller screen", run_variant())
    summarize("Date-held also excluding known misses", run_variant(mask | KNOWN_MISSED))
    summarize("Screened pooled calibration", run_variant(mask, pooled=True))
    reduced_gain, reduced_back = metrics(sums(reduced[0].values()))
    adequate = sum(bool(row[MINUTES]) for row in daily.values()) >= 20 and max(gain_invalid, back_invalid) <= 500
    good = (adequate and all(x[0] is not None for x in details.values())
            and gain_interval is not None and gain_interval[0] > 0
            and back_interval is not None and back_interval[0] > -3
            and reduced_gain is not None and reduced_gain > 0
            and reduced_back is not None and reduced_back > -3)
    adverse = adequate and ((gain_interval is not None and gain_interval[1] <= 0)
                            or (back_interval is not None and back_interval[1] <= -3))
    verdict = "ADVANTAGE" if good else "AGAINST_ADVANTAGE" if adverse else "INCONCLUSIVE"
    print(f"Verdict: {verdict}")
    if args.dates:
        print("Date,cutoff,training_v3_backed,training_v3_labelled,training_v4_labelled,recordings,"
              "minutes,v3_hits,v4_hits,v3_backed,v3_labelled,v3_issued,v4_backed,v4_labelled,v4_issued")
        for date, s in daily.items():
            measures = ("minutes", "old_hits", "new_hits", "old_backed", "old_labelled", "old_issued",
                        "new_backed", "new_labelled", "new_issued")
            print(",".join(map(str, (date, *details[date], *(s[key] for key in measures)))))
    if args.misses:
        print("Atlantic minute CSV row,recording,v3_hit,v4_hit")
        for row in sorted(misses):
            print(",".join(map(str, row)))


def self_test():
    """The held cutoff stays fixed when only held labels alter the pooled cutoff."""
    train_old = [1] * 15 + [0] * 5
    train_new = [(2, 1)] * 20 + [(1, 0)] * 20
    held_old = [1] * 30 + [0] * 10
    held_positive = [(1, 1)] * 40
    held_negative = [(1, 0)] * 40
    assert threshold(train_old, train_new) == 2
    assert threshold(train_old + held_old, train_new + held_positive) == 1
    assert threshold(train_old + held_old, train_new + held_negative) == 2
    assert threshold(train_old[:19], train_new) is None
    assert match(50.0, 30.0, ("old", 30.0, 11.0, 1.0, 0.0, 1))
    assert not match(50.0, 34.0, ("old", 30.0, 11.0, 1.0, 0.0, 1))
    print("Synthetic cases passed: held labels can move the pooled cutoff only")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--dates", action="store_true")
    parser.add_argument("--misses", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    else:
        run(args)
