"""Paired catalogue coverage on Hawaii's existing blind window annotations."""

import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal as D
from hashlib import sha1
from io import StringIO
import json
from pathlib import Path
import subprocess

BLOBS = {
    "windows": "48c3f2219ffb0cbf603fe62274f7cfca258ddab5",
    "j1": "0a7bc5d11105c59dd7887469d6f1e0affaa27cfd",
    "j2": "c3ab6c12f9fc51201723399a4ff9c940e071399a",
    "codas": "a41e82da438a81fdba6f949b749dea3c2e9f4ec4",
    "encounters": "29b7d9185e5250600b118f854b9c002348293dcd",
    "noaa": "900d374359492d41fad01b057cfae2d93844d97f",
    "published_scorer": "42d771ce938b16755abbab4621467f12724eb8f3",
    "published_clock": "6d79430ba43a5bfe9d1bf403743a154aa7916e78",
}
DATES = ("2017-07-16", "2017-07-19", "2017-07-31", "2017-09-18", "2017-10-28")
TIME = D("0.30")
DELAY = D("0.06")


def blob(name):
    expected = BLOBS[name]
    raw = subprocess.check_output(["git", "cat-file", "blob", expected])
    actual = sha1(f"blob {len(raw)}\0".encode("ascii") + raw).hexdigest()
    if actual != expected:
        raise ValueError(f"Wrong git object: {name}")
    return raw.decode("utf-8")


def table(name):
    return list(csv.DictReader(StringIO(blob(name), newline="")))


def decimal(value):
    result = D(value)
    if not result.is_finite():
        raise ValueError(f"Nonfinite field: {value}")
    return result


def good_clock(window):
    return not (window["encounter"] == "2017-10-28" and D(window["start"]) >= 77164)


def published(windows, judges, candidates, settings):
    """Replay the old first-judge anchored, many-to-one, floating-point join."""
    total = hits = 0
    for window in windows:
        key = window["window"]
        date = window["encounter"]
        start = float(window["start"])
        ratio = float(settings[date]["ratio"])
        local = [
            (float(row["start"]) - start, float(row["delay_ms"]) / ratio)
            for row in candidates
            if row["encounter"] == date
            and -float(row["end"]) + float(row["start"]) < float(row["start"]) - start < 10
        ]
        second = [(float(row["time"]), float(row["height"])) for _, row in judges[1][key]]
        for _, row in judges[0][key]:
            time, delay = float(row["time"]), float(row["height"])
            if any(abs(time - t) < 0.30 and abs(delay - h) < 0.06 for t, h in second):
                total += 1
                hits += any(abs(time - t) < 0.30 and abs(delay - h) < 0.06 for t, h in local)
    return hits, total


def select_windows(windows):
    selected, overlap = [], []
    last_end = {}
    for window in sorted(windows, key=lambda w: (w["encounter"], D(w["start"]), w["window"])):
        date, start = window["encounter"], D(window["start"])
        if date in last_end and start < last_end[date]:
            overlap.append(window["window"])
        else:
            selected.append(window)
            last_end[date] = start + 10
    return selected, overlap


def nearby_marks(a, b):
    return abs(a["time"] - b["time"]) < TIME and abs(a["height"] - b["height"]) < DELAY


def consensus(windows, judges):
    events, review = [], []
    for window in windows:
        key = window["window"]
        arms = [
            [
                {"ordinal": i, "time": decimal(r["time"]), "height": decimal(r["height"]),
                 "clicks": int(r["clicks"])}
                for i, r in by_window[key]
            ]
            for by_window in judges
        ]
        edges = [(a, b) for a in arms[0] for b in arms[1] if nearby_marks(a, b)]
        degree = Counter((arm, mark["ordinal"]) for edge in edges for arm, mark in enumerate(edge))
        for arm, marks in enumerate(arms):
            for mark in marks:
                connections = [
                    edge[1 - arm]["ordinal"] for edge in edges
                    if edge[arm]["ordinal"] == mark["ordinal"]
                ]
                review.append({
                    "window": key, "judge": arm + 1, **mark, "connected_ordinals": connections,
                    "weight": 0,
                })
        for a, b in edges:
            if degree[0, a["ordinal"]] != 1 or degree[1, b["ordinal"]] != 1:
                continue
            valid = all(0 <= m["time"] < 10 and m["clicks"] >= 4 for m in (a, b))
            events.append({"window": window, "marks": (a, b), "valid": valid})
    isolated = {(p["window"]["window"], j + 1, m["ordinal"])
                for p in events for j, m in enumerate(p["marks"])}
    for row in review:
        identity = (row["window"], row["judge"], row["ordinal"])
        if identity in isolated:
            row["status"] = "unique"
        else:
            row["status"] = "multimark" if row["connected_ordinals"] else "unmatched"
    return events, review


def intervals(rows):
    def elapsed(timestamp, date):
        diff = datetime.fromisoformat(timestamp) - datetime.fromisoformat(date)
        return D(diff.days * 86400 + diff.seconds) + D(diff.microseconds) / 1_000_000

    by_date = defaultdict(list)
    for row in rows:
        date = row["encounter"]
        if row["species"] == "Sperm whale" and date in DATES:
            a, b = (elapsed(row[key], date) for key in ("start_utc", "end_utc"))
            if not a < b:
                raise ValueError(f"Invalid NOAA interval in {date}")
            by_date[date].append((a, b))
    merged = {}
    for date, values in by_date.items():
        joined = []
        for a, b in sorted(values):
            if joined and a <= joined[-1][1]:
                joined[-1] = joined[-1][0], max(b, joined[-1][1])
            else:
                joined.append((a, b))
        merged[date] = joined
    return merged


def catalogue(rows):
    by_date = defaultdict(list)
    invalid = []
    for ordinal, row in enumerate(rows, 1):
        if row["encounter"] not in DATES:
            continue
        try:
            pick = {
                "row": ordinal, "start": decimal(row["start"]), "end": decimal(row["end"]),
                "delay_ms": decimal(row["delay_ms"]), "clicks": int(row["clicks"]),
                "likely": decimal(row["likely"]), "flags": row["flags"].split(),
            }
            if row["kind"] != "coda" or pick["end"] <= pick["start"] or pick["clicks"] < 1:
                raise ValueError("invalid coda row")
        except (ArithmeticError, ValueError):
            invalid.append(ordinal)
            continue
        by_date[row["encounter"]].append(pick)
    return by_date, invalid


def eligible_edges(event, candidates, ratio, interval):
    start = D(event["window"]["start"])
    temporal, directional = [], []
    for row in candidates:
        if row["start"] >= start + 10 or row["end"] <= start:
            continue
        if interval is not None and not interval[0] <= row["start"] < interval[1]:
            continue
        if not all(abs(row["start"] - (start + mark["time"])) < TIME for mark in event["marks"]):
            continue
        temporal.append(row)
        if all(abs(row["delay_ms"] - ratio * mark["height"]) < abs(ratio) * DELAY
               for mark in event["marks"]):
            directional.append(row)
    return temporal, directional


def audit(events, by_date, ratios, noaa):
    cases, candidate_degree = [], Counter()
    for event in events:
        window = event["window"]
        date, start = window["encounter"], D(window["start"])
        a, b = event["marks"]
        case = {
            "date": date, "window": window["window"], "window_start": start, "marks": (a, b),
            "agreed_clicks": a["clicks"] if a["clicks"] == b["clicks"] else None,
            "weight": 0, "interval": None, "time_only": [], "candidates": [],
        }
        cases.append(case)
        if not event["valid"]:
            case["status"] = "invalid mark"
            continue
        if noaa is not None:
            case["interval"] = next(
                (iv for iv in noaa.get(date, []) if all(iv[0] <= start + m["time"] < iv[1]
                                                      for m in event["marks"])), None,
            )
            if case["interval"] is None:
                case["status"] = "outside NOAA scope"
                continue
        temporal, directional = eligible_edges(event, by_date[date], ratios[date], case["interval"])
        case["time_only"], case["candidates"] = temporal, directional
        candidate_degree.update(row["row"] for row in directional)

    for case in cases:
        candidates = case["candidates"]
        if "status" in case:
            continue
        if case["agreed_clicks"] is None:
            case["status"] = "count disagreement"
        elif len(candidates) > 1 or any(candidate_degree[r["row"]] > 1 for r in candidates):
            case["status"] = "ambiguous assignment"
        elif not candidates:
            case.update(status="no directional match", weight=1)
        else:
            row = candidates[0]
            failures = [reason for bad, reason in (
                (row["likely"] < D("0.50"), "likely"), ("endfire" in row["flags"], "endfire")
            ) if bad]
            wrong_count = row["clicks"] != case["agreed_clicks"]
            status = ("both" if wrong_count else "gate only") if failures else (
                "count only" if wrong_count else "kept"
            )
            case.update(status=status, gate_failures=failures, weight=1)
    return cases


def tally(cases):
    n = sum(case["weight"] for case in cases)
    raw = sum(case["status"] in {"kept", "gate only", "count only", "both"} for case in cases)
    usable = sum(case["status"] == "kept" for case in cases)
    return n, raw, usable


def display(name, cases):
    n, raw, usable = tally(cases)
    delta = f"{100 * (usable - raw) / n:+.2f} pp" if n else "undefined"
    print(f"{name}: raw {raw}/{n}; usable count {usable}/{n}; change {delta}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, help="Optional private JSON case ledger")
    args = parser.parse_args()
    windows = [w for w in table("windows") if w["encounter"] in DATES]
    clock_ok = [w for w in windows if good_clock(w)]
    raw_catalogue = table("codas")
    settings = {r["encounter"]: r for r in table("encounters")}
    ratios = {date: decimal(settings[date]["ratio"]) for date in DATES}
    if any(ratio == 0 for ratio in ratios.values()):
        raise ValueError("Zero pair-spacing ratio")
    judges = [defaultdict(list), defaultdict(list)]
    for index, judge in enumerate(judges, 1):
        for ordinal, row in enumerate(table(f"j{index}"), 1):
            if row["time"] != "none":
                judge[row["window"]].append((ordinal, row))
    for name in ("published_scorer", "published_clock"):
        blob(name)
    hits, anchors = published(clock_ok, judges, raw_catalogue, settings)
    print(f"Published replay: {hits}/{anchors} matches in {len(clock_ok)} windows")
    if (hits, anchors, len(clock_ok)) != (8, 15, 36):
        raise ValueError("Published aggregate does not reproduce")

    selected, overlap = select_windows(clock_ok)
    events, review = consensus(selected, judges)
    by_date, invalid = catalogue(raw_catalogue)
    print(f"Excluded windows: clock {len(windows) - len(clock_ok)}; overlap {len(overlap)}")
    print(f"Unique judge pairs: {len(events)}; reviewer marks {dict(sorted(Counter(r['status'] for r in review).items()))}")
    print(f"Invalid catalogue rows: {len(invalid)}")
    scoped = audit(events, by_date, ratios, intervals(table("noaa")))
    unscoped = audit(events, by_date, ratios, None)
    display("Primary", scoped)
    display("Without NOAA scope", unscoped)
    reasons = Counter(r["status"] for r in scoped)
    print(f"Primary statuses: {dict(sorted(reasons.items()))}")
    print(f"Gate flags: {dict(sorted(Counter(f for c in scoped for f in c.get('gate_failures', [])).items()))}")
    diagnostic = sum(c["status"] == "no directional match" and bool(c["time_only"]) for c in scoped)
    print(f"Time-only availability among directional misses: {diagnostic}/{reasons['no directional match']}")
    groups = {settings[d]["field_encounter"]: [c for c in scoped if c["date"] == d] for d in DATES}
    largest = max(groups, key=lambda g: tally(groups[g])[0])
    print(f"Largest group by scored events: {largest}")
    losses = informative = 0
    for group, cases in groups.items():
        display(f"Group {group}", cases)
        remaining = [case for other, others in groups.items() if other != group for case in others]
        if tally(remaining)[0]:
            display(f"Omit {group}", remaining)
        _, raw, usable = tally(cases)
        losses += raw > usable
        informative += raw > 0
    n, raw, usable = tally(scoped)
    ambiguous = reasons["ambiguous assignment"]
    total = n + ambiguous
    print(f"Reduction over scored and ambiguous count-agreed cases: "
          f"{raw - usable}/{total} to {raw - usable + ambiguous}/{total}")
    verdict = ("limited support" if informative < 2 else
               "cross-encounter loss" if losses >= 2 else
               "local loss only" if losses else "no observed loss")
    print(f"Verdict: {verdict}; loss in {losses} of {informative} raw-hit groups")
    if args.cases is not None:
        args.cases.write_text(json.dumps({
            "primary": scoped, "without_noaa_scope": unscoped, "reviewer_marks": review,
            "excluded_clock_windows": [w["window"] for w in windows if not good_clock(w)],
            "excluded_overlap_windows": overlap, "invalid_catalogue_rows": invalid,
        }, default=str, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
