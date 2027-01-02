"""Independent second pass using UTC joins and endpoint integration."""
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import gzip
import hashlib
import io
import json
from pathlib import Path
import random
import subprocess
import sys

REVISION = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
DIR = "experiments/dc-blackfish-audit/extract/"
FILES = (
    (DIR + "s2648r_audit_rc_buzz.csv.gz", "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d"),
    (DIR + "s2648r_mtabs_c2b.csv.gz", "e4277e3ffa4b596f8182f6c03256f9ea474e1e279bdf199ca0366647d6e74c77"),
    ("experiments/tagged-course/norway/headings.csv.gz", "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b"),
)
STEP = 60000
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
LINKS = tuple(map(set, (
    ("sw05_199a", "sw05_199b", "sw05_199c"),
    ("sw16_134a", "sw16_134b", "sw16_135a", "sw16_136a"),
    ("sw17_182a", "sw17_182b"), ("sw17_186a", "sw17_186b"),
)))


def read(spec):
    path, digest = spec
    raw = subprocess.run(["git", "cat-file", "blob", f"{REVISION}:{path}"],
                         check=True, capture_output=True).stdout
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"Unexpected input bytes for {path}")
    return list(csv.DictReader(io.StringIO(gzip.decompress(raw).decode("utf-8"))))


def numeric(value):
    try:
        out = Decimal(value)
    except InvalidOperation:
        return None
    return out if out.is_finite() else None


def millis(value):
    value = numeric(value)
    return round(value * 1000) if value is not None else None


def absolute(value):
    instant = datetime.fromisoformat(value)
    if instant.tzinfo is None:
        instant = instant.replace(tzinfo=timezone.utc)
    span = instant - EPOCH
    return round(Fraction((span.days * 86400 + span.seconds) * 1_000_000 + span.microseconds, 1000))


def search_seconds(boundaries, left, right):
    active, last, amount = 0, left, 0
    for t, net in sorted(boundaries.items()):
        if t >= right:
            break
        if t > left and active > 0:
            amount += t - max(left, last)
        last = t
        active += net
    return amount + (right - max(left, last) if active > 0 else 0)


def disjoint_components(minute_index, origins):
    day_length = 86_400_000
    starts = {tag: (origin + min(minute_index[tag]) - 1000) // day_length
              for tag, origin in origins.items() if minute_index[tag]}
    ends = {tag: (origins[tag] + max(minute_index[tag]) + STEP + 1000) // day_length for tag in starts}
    parent = {tag: tag for tag in starts}
    def root(tag):
        while parent[tag] != tag:
            tag = parent[tag]
        return tag
    for tag in sorted(starts):
        for other in sorted(starts):
            if other >= tag:
                break
            if (max(starts[tag], starts[other]) <= min(ends[tag], ends[other])
                    or any({tag, other} <= group for group in LINKS)):
                parent[root(tag)] = root(other)
    cells = defaultdict(list)
    for tag in starts:
        cells[root(tag)].append(tag)
    return {tag: f"{(EPOCH + timedelta(days=min(starts[t] for t in cell))).date()}/{min(cell)}"
            for cell in cells.values() for tag in cell}


def discover():
    audit, minutes, exposures = (read(spec) for spec in FILES)
    minute_index = defaultdict(lambda: defaultdict(list))
    sonar = defaultdict(list)
    events = defaultdict(list)
    for loc, row in enumerate(minutes, 1):
        t = millis(row["sfromtot"])
        if t is not None:
            minute_index[row["ind"]][t].append((loc, row))
    for row in exposures:
        sonar[row["tag"]].append((absolute(row["start_utc"]), row["sonar"]))
    for row in audit:
        if row["label"] in ("RC", "BUZZ"):
            events[row["ind"]].append((millis(row["sfromtot"]), row))
    origins = {}
    for tag, rows in events.items():
        if any(start is None or start < 0 for start, row in rows):
            continue
        candidates = sorted(millis(row["GMTtime"]) - start for start, row in rows
                            if millis(row["GMTtime"]) is not None)
        if candidates:
            midpoint = (candidates[len(candidates) // 2] + candidates[(len(candidates) - 1) // 2]) // 2
            if candidates[0] >= midpoint - 999 and candidates[-1] <= midpoint + 999:
                origins[tag] = midpoint
    groups = disjoint_components(minute_index, origins)
    selected = defaultdict(lambda: defaultdict(list))
    invalid_tags = set()
    for tag in minute_index.keys() & origins.keys() & sonar.keys() - {"sw19_255d"}:
        origin = origins[tag]
        timeline = defaultdict(set)
        endpoints = Counter()
        bad_rc = set()
        for start, row in events[tag]:
            label = row["label"]
            timeline[start + origin].add(label)
            if label == "RC":
                dur = millis(row["duration"])
                if dur is None or dur <= 0:
                    bad_rc.add(start + origin)
                else:
                    endpoints[start + origin] += 1
                    endpoints[start + origin + dur] -= 1
        if bad_rc:
            invalid_tags.add(tag)
        all_starts = sorted(timeline)
        buzzes = [t for t in all_starts if "BUZZ" in timeline[t]]
        guaranteed = {t for t, prev in zip(all_starts[1:], all_starts)
                      if timeline[t] == {"BUZZ"} and timeline[prev] == {"RC"}}
        tagged = sorted(sonar[tag])
        utc = [t for t, _ in tagged]
        stop = min((t for t, flag in tagged if flag == "yes"), default=float("inf"))
        validated = {}
        for t, matches in minute_index[tag].items():
            if len(matches) != 1:
                continue
            line, row = matches[0]
            depth, dive = numeric(row["depth_mean"]), numeric(row["dive"])
            if depth is None or dive is None or dive <= 0 or row["Session"] != "Baseline":
                continue
            clock_idx = bisect_left(utc, t + origin - 999)
            clock_rows = []
            while clock_idx < len(utc) and utc[clock_idx] < t + origin + 1000:
                clock_rows.append(tagged[clock_idx])
                clock_idx += 1
            if len(clock_rows) == 1 and clock_rows[0][1] == "no" and clock_rows[0][0] + STEP < stop:
                validated[t + origin] = (line, dive, depth, numeric(row["nBUZZ"]))
        for start, (line, dive, depth, count) in sorted(validated.items()):
            if start - STEP not in validated or start + STEP not in validated:
                continue
            left, right = validated[start - STEP], validated[start + STEP]
            if left[1] != dive or right[1] != dive:
                continue
            direction = "descent" if depth >= left[2] + 10 and right[2] >= depth + 10 else (
                "ascent" if depth <= left[2] - 10 and right[2] <= depth - 10 else None)
            band = "shallow" if 200 <= depth <= 400 else "deep" if depth > 800 else None
            if not direction or not band:
                continue
            end = start + STEP
            if any(start - STEP <= t < end for t in bad_rc):
                continue
            duration = search_seconds(endpoints, start, end)
            if duration < 5000:
                continue
            around = buzzes[bisect_left(buzzes, start - 250):bisect_left(buzzes, end + 251)]
            if any(abs(t - start) <= 250 or abs(t - end) <= 250 for t in around):
                continue
            low, high = len(guaranteed.intersection(around)), len(around)
            if count is None or count % 1 or not low <= count <= high:
                continue
            selected[groups[tag], tag, dive, direction][band].append(
                (line, int(count > 0), high, int(count), low, duration))
    return selected, invalid_tags


def recount(selected, ignored_tags=frozenset()):
    rows, dives = [], set()
    indexed = defaultdict(list)
    for key, bands in selected.items():
        group, tag, dive, direction = key
        if tag in ignored_tags or len(bands) != 2:
            continue
        stats = {}
        for band, members in bands.items():
            rows.extend(row[0] for row in members)
            positive, upper, count, lower, duration = map(sum, list(zip(*members))[1:])
            stats[band] = (
                Fraction(positive, len(members)), Fraction(upper, len(members)),
                Fraction(upper * STEP, duration), Fraction(count * STEP, duration),
                Fraction(lower * STEP, duration),
            )
        d, s = stats["deep"], stats["shallow"]
        indexed[key] = tuple(d[i] - s[i] for i in range(4)) + (d[4] - s[2], d[2] - s[4])
        dives.add(key[:3])
    deck = defaultdict(list)
    for group, tag, dive, direction in indexed:
        deck[group, tag, dive].append(indexed[group, tag, dive, direction])
    for length in (2, 1):
        merged = defaultdict(list)
        for key, vectors in deck.items():
            merged[key[:length]].append(tuple(sum(values) / len(values) for values in zip(*vectors)))
        deck = merged
    groups = {key[0]: tuple(sum(col) / len(col) for col in zip(*vectors))
              for key, vectors in sorted(deck.items())}
    return sorted(rows), len(dives), groups


def compare(primary, selected, excluded=frozenset()):
    rows, dives, groups = recount(selected, excluded)
    assert primary["row_ids"] == rows
    assert primary["dives"] == dives and primary["n"] == len(rows)
    assert list(primary["groups"]) == list(groups)
    if not groups:
        return
    for key, vector in groups.items():
        assert all(abs(float(x) - y) < 1e-12 for x, y in zip(vector, primary["groups"][key]))
    columns = [list(map(float, column)) for column in zip(*groups.values())]
    n_groups = len(groups)
    rng = random.Random(100)
    samples = [Counter(rng.randrange(n_groups) for _ in range(n_groups)) for _ in range(10000)]
    for i, metric in enumerate(columns):
        assert abs(sum(metric) / n_groups - primary["contrast"][i]) < 1e-12
        estimates = sorted(sum(metric[j] * count for j, count in cluster.items()) / n_groups
                           for cluster in samples)
        assert abs(estimates[249] - primary["ci"][i][0]) < 1e-12
        assert abs(estimates[9749] - primary["ci"][i][1]) < 1e-12
        if n_groups > 1:
            for j, group in enumerate(groups):
                estimate = sum(x for k, x in enumerate(metric) if j != k) / (n_groups - 1)
                assert abs(estimate - primary["loo"][group][i]) < 1e-12


def main():
    if len(sys.argv) >= 2:
        primary = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    else:
        import tempfile
        with tempfile.TemporaryDirectory() as out:
            summary = Path(out) / "summary.json"
            processor = Path(__file__).with_name("score.py")
            subprocess.run([sys.executable, "-I", "-B", str(processor), "--summary", str(summary)],
                           check=True, capture_output=True)
            primary = json.loads(summary.read_text(encoding="utf-8"))
    selected, invalid_tags = discover()
    compare(primary, selected)
    compare(primary["no_invalid_rc_tags"], selected, invalid_tags)
    print(f'Independent endpoint recount agrees on {primary["n"]} minutes, {primary["dives"]} dives, and both depth contrasts')


if __name__ == "__main__":
    main()
