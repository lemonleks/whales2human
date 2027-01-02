"""Frozen comparison for T-1417, using only pinned public Git blobs."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
import random
from statistics import mean
import subprocess

BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
EXTRACT = "experiments/dc-blackfish-audit/extract/"
PINS = {
    "events": (EXTRACT + "s2648r_audit_rc_buzz.csv.gz",
               "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d"),
    "minutes": (EXTRACT + "s2648r_mtabs_c2b.csv.gz",
                "e4277e3ffa4b596f8182f6c03256f9ea474e1e279bdf199ca0366647d6e74c77"),
    "exposure": ("experiments/tagged-course/norway/headings.csv.gz",
                 "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b"),
}
LINKS = [set(tags.split()) for tags in (
    "sw05_199a sw05_199b sw05_199c", "sw16_134a sw16_134b sw16_135a sw16_136a",
    "sw17_182a sw17_182b", "sw17_186a sw17_186b",
)]
MINUTE, DAY = 60_000, 86_400_000
METRICS = ("positive", "elapsed_starts", "search_starts", "released_starts", "lower", "upper")


def read(source):
    path, digest = PINS[source]
    compressed = subprocess.check_output(["git", "show", f"{BASE}:{path}"])
    if hashlib.sha256(compressed).hexdigest() != digest:
        raise ValueError(f"Unexpected input bytes for {path}")
    return enumerate(csv.DictReader(io.StringIO(gzip.decompress(compressed).decode("utf-8"))), 1)


def number(value):
    try:
        parsed = Decimal(value)
    except InvalidOperation:
        return None
    return parsed if parsed.is_finite() else None


def ms(value):
    parsed = number(value)
    return None if parsed is None else round(parsed * 1000)


def utc_ms(value):
    timestamp = datetime.fromisoformat(value)
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)
    return round(timestamp.timestamp() * 1000)


def inputs():
    events, moments, exposure = defaultdict(list), defaultdict(list), defaultdict(list)
    for loc, row in read("events"):
        if row["label"] in {"RC", "BUZZ"}:
            events[row["ind"]].append((loc, ms(row["sfromtot"]), ms(row["duration"]),
                                        row["label"], ms(row["GMTtime"])))
    for loc, row in read("minutes"):
        moments[row["ind"]].append((loc, ms(row["sfromtot"]), number(row["dive"]),
                                    number(row["depth_mean"]), row["Session"], number(row["nBUZZ"])))
    for loc, row in read("exposure"):
        exposure[row["tag"]].append((utc_ms(row["start_utc"]), loc, row["sonar"]))
    return events, moments, exposure


def clocks(events):
    origins, bad_starts = {}, set()
    for tag, rows in events.items():
        if any(start is None or start < 0 for _, start, _, _, _ in rows):
            bad_starts.add(tag)
            continue
        shifts = sorted(utc - start for _, start, _, _, utc in rows if utc is not None)
        if shifts:
            origin = (shifts[len(shifts) // 2] + shifts[(len(shifts) - 1) // 2]) // 2
            if max(abs(shift - origin) for shift in shifts) <= 999:
                origins[tag] = origin
    return origins, bad_starts


def date_groups(moments, origins):
    dates = {}
    for tag in moments.keys() & origins.keys():
        stamps = [t + origins[tag] for _, t, _, _, _, _ in moments[tag] if t is not None]
        if stamps:
            dates[tag] = set(range((min(stamps) - 1000) // DAY,
                                   (max(stamps) + MINUTE + 1000) // DAY + 1))
    remaining = set(dates)
    groups = {}
    while remaining:
        group = {min(remaining)}
        while True:
            span = set().union(*(dates[tag] for tag in group))
            linked = set().union(*(link for link in LINKS if link & group))
            grown = group | {tag for tag in remaining if dates[tag] & span or tag in linked}
            if grown == group:
                break
            group = grown
        day = datetime.fromtimestamp(min(span) * 86400, timezone.utc).date().isoformat()
        groups.update({tag: f"{day}/{min(group)}" for tag in group})
        remaining -= group
    return groups


def audit_index(rows):
    labels, buzz, rc, invalid = defaultdict(set), defaultdict(list), {}, []
    for loc, start, duration, label, _ in rows:
        labels[start].add(label)
        if label == "BUZZ":
            buzz[start].append(loc)
        elif duration is None or duration <= 0:
            invalid.append((start, loc))
        else:
            key = (start, start + duration)
            rc[key] = min(loc, rc.get(key, loc))
    certain, previous = set(), set()
    for start, current in sorted(labels.items()):
        if current == {"BUZZ"} and previous == {"RC"}:
            certain.add(start)
        previous = current
    return sorted(buzz), buzz, certain, sorted(rc), rc, sorted(invalid)


def rc_union(intervals, start, stop):
    total, latest = 0, start
    for begin, end in intervals:
        if begin >= stop:
            break
        left, right = max(begin, latest), min(end, stop)
        if right > left:
            total += right - left
            latest = right
    return total


def classify(events, moments, exposure):
    origins, bad_starts = clocks(events)
    groups = date_groups(moments, origins)
    cases, invalid_tags = [], set()
    for tag, minute_rows in sorted(moments.items()):
        if tag not in groups or tag not in exposure or tag == "sw19_255d":
            reason = "invalid audit start" if tag in bad_starts else "invalid depth sensor" if tag == "sw19_255d" else "unsupported clock or exposure"
            cases.extend({"tag": tag, "row": row[0], "reason": reason} for row in minute_rows)
            continue
        times, buzz, certain, intervals, rc, invalid = audit_index(events[tag])
        if invalid:
            invalid_tags.add(tag)
        origin = origins[tag]
        utc = sorted(exposure[tag])
        utc_times = [row[0] for row in utc]
        cutoff = min((t for t, _, flag in utc if flag == "yes"), default=math.inf)
        repeated = Counter(row[1] for row in minute_rows)
        good = {}
        for loc, t, dive, depth, session, count in minute_rows:
            if t is None or repeated[t] != 1 or dive is None or dive <= 0 or depth is None or session != "Baseline":
                continue
            instant = t + origin
            matches = utc[bisect_left(utc_times, instant - 999):bisect_left(utc_times, instant + 1000)]
            if len(matches) == 1 and matches[0][2] == "no" and matches[0][0] + MINUTE < cutoff:
                good[t] = (loc, dive, depth, count, matches[0][1])
        for loc, t, dive, depth, _, count in minute_rows:
            record = {"tag": tag, "row": loc, "group": groups[tag], "ms": t,
                      "dive": None if dive is None else str(dive.normalize())}
            cases.append(record)
            if t not in good or t - MINUTE not in good or t + MINUTE not in good:
                record["reason"] = "minute triple or exposure"
                continue
            prior, following = good[t - MINUTE], good[t + MINUTE]
            if prior[1] != dive or following[1] != dive:
                record["reason"] = "dive boundary"
                continue
            record["exposure_rows"] = [prior[4], good[t][4], following[4]]
            record["depth"] = float(depth)
            increments = (depth - prior[2], following[2] - depth)
            band = "shallow" if 200 <= depth <= 400 else "deep" if depth > 800 else ""
            direction = "descent" if min(increments) >= 10 else "ascent" if max(increments) <= -10 else ""
            if not band or not direction:
                record["reason"] = "depth or direction"
                continue
            record.update(band=band, direction=direction, older_invalid_rc=any(a < t - MINUTE for a, _ in invalid))
            stop = t + MINUTE
            starts = times[bisect_left(times, t):bisect_left(times, stop)]
            record.update(buzz_rows=[buzz[s] for s in starts], rc_rows=[rc[a, b] for a, b in intervals if a < stop and t < b])
            record["invalid_rc_rows"] = [line for a, line in invalid if t - MINUTE <= a < stop]
            if record["invalid_rc_rows"]:
                record["reason"] = "local invalid RC"
                continue
            eligible_search = rc_union(intervals, t, stop)
            record["rc_ms"] = eligible_search
            if eligible_search < 5000:
                record["reason"] = "less than five search seconds"
                continue
            edges = [edge for edge in (t, stop) if bisect_left(times, edge - 250) != bisect_left(times, edge + 251)]
            if edges:
                record["reason"] = "boundary BUZZ"
                record["edge_ms"] = edges
                continue
            lower, upper = sum(start in certain for start in starts), len(starts)
            record.update(L=lower, U=upper, released=None if count is None else str(count))
            if count is None or count != int(count) or not lower <= count <= upper:
                record["reason"] = "unreconciled count"
                continue
            record.update(P=int(count > 0), released=int(count), reason="candidate")
    return cases, invalid_tags


def summarize(cases, removed=()):
    strata = defaultdict(lambda: defaultdict(list))
    for row in cases:
        if row["reason"] == "candidate" and row["tag"] not in removed:
            key = tuple(row[name] for name in ("group", "tag", "dive", "direction"))
            strata[key][row["band"]].append(row)
    hierarchy = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    rows_used = []
    for (group, tag, dive, _), bands in sorted(strata.items()):
        if set(bands) != {"shallow", "deep"}:
            continue
        shallow, deep = (bands[name] for name in ("shallow", "deep"))
        rows_used.extend(shallow + deep)
        def rate(rows, field, search):
            denom = sum(row["rc_ms"] for row in rows) / MINUTE if search else len(rows)
            return sum(row[field] for row in rows) / denom
        diff = [rate(deep, field, search) - rate(shallow, field, search)
                for field, search in (("P", False), ("U", False), ("U", True), ("released", True))]
        diff.extend((rate(deep, "L", True) - rate(shallow, "U", True),
                     rate(deep, "U", True) - rate(shallow, "L", True)))
        hierarchy[group][tag][dive].append(tuple(diff))
    def average(vectors):
        return tuple(mean(col) for col in zip(*vectors))
    comp = {group: average([average([average(values) for values in dives.values()])
                            for dives in tags.values()]) for group, tags in sorted(hierarchy.items())}
    if not comp:
        return {"groups": {}, "row_ids": [], "dives": 0, "n": 0, "verdict": "unresolved"}
    avg = average(list(comp.values()))
    randomizer = random.Random(100)
    vectors = list(comp.values())
    values = [average([vectors[randomizer.randrange(len(vectors))] for _ in vectors])
              for _ in range(10_000)]
    def percentile(col, fraction):
        return sorted(col)[math.ceil(fraction * len(col)) - 1]
    ci = [(percentile(col, 0.025), percentile(col, 0.975)) for col in zip(*values)]
    loo = {group: average([value for key, value in comp.items() if key != group])
           for group in comp if len(comp) > 1}
    def signed(low, high):
        if ci[low][0] > .05 and all(v[low] > .05 for v in loo.values()):
            return 1
        if ci[high][1] < -.05 and all(v[high] < -.05 for v in loo.values()):
            return -1
        return 0
    dives = sum(len(dives) for tags in hierarchy.values() for dives in tags.values())
    p, r = signed(0, 0), signed(4, 5)
    verdict = "unresolved"
    if dives >= 20 and len(comp) >= 6 and p and r:
        verdict = "concordant ranking" if p == r else "ranking reversal"
    return dict(groups=comp, row_ids=sorted(row["row"] for row in rows_used),
                older_invalid_rc=sum(row["older_invalid_rc"] for row in rows_used),
                dives=dives, n=len(rows_used), contrast=avg, ci=ci, loo=loo,
                bands={name: dict(N=len(band_rows), **{field: sum(row[field] for row in band_rows)
                                                       for field in ("P", "L", "U", "released", "rc_ms")})
                       for name in ("shallow", "deep") for band_rows in
                       [[row for row in rows_used if row["band"] == name]]}, verdict=verdict)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--summary", type=Path)
    args = parser.parse_args()
    cases, invalid_tags = classify(*inputs())
    summary = summarize(cases)
    used = set(summary["row_ids"])
    for row in cases:
        if row["reason"] == "candidate":
            row["reason"] = "scored" if row["row"] in used else "no opposite band"
    if args.cases:
        args.cases.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in cases),
                              encoding="utf-8", newline="\n")
    for row in cases:
        if row["reason"] in {"scored", "no opposite band"}:
            row["reason"] = "candidate"
    sensitivity = summarize(cases, invalid_tags)
    summary["no_invalid_rc_tags"] = sensitivity
    if args.summary:
        args.summary.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f'Common opportunities: {summary["n"]} minutes, {summary["dives"]} dives, {len(summary["groups"])} components')
    if summary["n"]:
        for name, value, (low, high) in zip(METRICS, summary["contrast"], summary["ci"]):
            print(f"{name}: {value:+.6f} [{low:+.6f}, {high:+.6f}]")
    print(f'Verdict: {summary["verdict"]}')
    print(f'Sensitivity with no invalid RC tags: {sensitivity["n"]} minutes, {sensitivity["dives"]} dives, {len(sensitivity["groups"])} components')


if __name__ == "__main__":
    main()
