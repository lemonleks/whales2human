"""Replay the frozen exposure and regularly clicking search audit."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from gzip import decompress
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from statistics import median
from subprocess import check_output


BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
EXTRACT = "experiments/dc-blackfish-audit/extract/"
SCHEDULE = ("experiments/tagged-course/norway/headings.csv.gz",
            "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b")
MINUTES = (EXTRACT + "s2648r_mtabs_c2b.csv.gz",
           "e4277e3ffa4b596f8182f6c03256f9ea474e1e279bdf199ca0366647d6e74c77")
EVENTS = (EXTRACT + "s2648r_audit_rc_buzz.csv.gz",
          "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d")
ACTIVE = set("CAS CAS2 HPAS HPASF-C HPASS-C HPASS-D HPAS_ds MPAS MPASS-C PAS_mf TSF TSS XHPAS-C XHPAS-D".split())
LINKS = [set(names.split()) for names in (
    "sw05_199a sw05_199b sw05_199c", "sw16_134a sw16_134b sw16_135a sw16_136a",
    "sw17_182a sw17_182b", "sw17_186a sw17_186b", "sw19_241a sw19_241b",
    "sw19_244a sw19_245a", "sw19_248a sw19_248b", "sw19_250a sw19_250b",
    "sw19_255b sw19_255c sw19_255d", "sw19_259a sw19_259b")]
DISCREPANT = {"sw19_244a", "sw19_255b", "sw19_243a"}
MINUTE = 60_000
DAY = 86_400_000
EPOCH = datetime(1970, 1, 1)
CALIPERS = (100, 30, 60_000)


def records(pin):
    path, digest = pin
    raw = check_output(["git", "show", f"{BASE}:{path}"])
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"Pinned content changed: {path}")
    return csv.DictReader(StringIO(decompress(raw).decode("utf-8")))


def number(value):
    try:
        result = Decimal(value)
        return result if result.is_finite() else None
    except InvalidOperation:
        return None


def ms(value):
    parsed = number(value)
    return None if parsed is None else round(1000 * parsed)


def utc(value):
    d = datetime.fromisoformat(value) - EPOCH
    return d.days * DAY + d.seconds * 1000 + round(d.microseconds / 1000)


def stamp(value):
    return (EPOCH + timedelta(milliseconds=value)).isoformat()


def union(spans):
    merged = []
    for left, right in sorted(spans):
        if merged and left <= merged[-1][1]:
            merged[-1] = merged[-1][0], max(right, merged[-1][1])
        else:
            merged.append((left, right))
    return merged


def overlap(spans, start, end, shift=0):
    return sum(max(0, min(right + shift, end) - max(left + shift, start))
               for left, right in spans if left + shift < end and right + shift > start)


def buzz_count(buzzes, start, end, shift=0):
    return bisect_left(buzzes, end - shift) - bisect_left(buzzes, start - shift)


def ingest():
    schedule = defaultdict(dict)
    duplicated_times = defaultdict(set)
    raw_audit = defaultdict(list)
    raw_minutes = defaultdict(list)
    for row in records(SCHEDULE):
        tag, time = row["tag"], utc(row["start_utc"])
        if time in schedule[tag]:
            duplicated_times[tag].add(time)
        schedule[tag][time] = row["session"], row["sonar"], number(row["least_depth_m"])
    for row in records(EVENTS):
        raw_audit[row["ind"]].append((row["label"], ms(row["sfromtot"]),
                                      ms(row["GMTtime"]), ms(row["duration"])))
    for row in records(MINUTES):
        raw_minutes[row["ind"]].append((ms(row["sfromtot"]), number(row["nBUZZ"])))
    joined, spans, buzzes, origins, audit = {}, {}, {}, {}, {}
    for tag, rows in schedule.items():
        events = raw_audit[tag]
        deltas = [mark - start for _, start, mark, _ in events if start is not None and mark is not None]
        if not deltas or any(start is None or start < 0 for _, start, _, _ in events):
            audit[tag] = {"clock": "no valid origin or invalid elapsed start"}
            continue
        origin = round(median(deltas))
        if max(abs(delta - origin) for delta in deltas) > 1000:
            audit[tag] = {"clock": "event clock residual above 1 s"}
            continue
        origins[tag] = origin
        starts = defaultdict(set)
        for label, start, _, length in events:
            starts[label, start + origin].add(length)
        spans[tag] = union((start, start + next(iter(lengths)))
                           for (label, start), lengths in starts.items() if label == "RC"
                           and len(lengths) == 1 and None not in lengths and next(iter(lengths)) > 0)
        buzzes[tag] = sorted(start for label, start in starts if label == "BUZZ")
        placed = sorted(((elapsed + origin, i, count) for i, (elapsed, count)
                         in enumerate(raw_minutes[tag]) if elapsed is not None))
        times = [item[0] for item in placed]
        near = {t: placed[bisect_left(times, t - 1000):bisect_right(times, t + 1000)] for t in rows}
        row_uses = Counter(i for candidates in near.values() for _, i, _ in candidates)
        joined[tag] = {t: candidates[0][2] for t, candidates in near.items()
                       if t not in duplicated_times[tag] and len(candidates) == 1 and row_uses[candidates[0][1]] == 1}
        audit[tag] = {"clock": "joined", "origin_ms": origin, "joined_bins": len(joined[tag]),
                      "duplicates": len(events) - sum(map(len, starts.values())),
                      "conflicting_rc": sum(label == "RC" and len(lengths) != 1 for (label, _), lengths in starts.items()),
                      "unusable_rc": sum(label == "RC" and len(lengths) == 1 and
                                         (None in lengths or next(iter(lengths)) <= 0)
                                         for (label, _), lengths in starts.items()),
                      "duplicated_schedule_bins": len(duplicated_times[tag])}
    return schedule, duplicated_times, joined, spans, buzzes, origins, audit


def groups(schedule):
    dates = {tag: set(range((min(rows) - 1000) // DAY, (max(rows) + MINUTE + 1000) // DAY + 1))
             for tag, rows in schedule.items()}
    pending, grouped = set(dates), {}
    while pending:
        component = {min(pending)}
        while True:
            seen = set().union(*(dates[tag] for tag in component))
            aliases = set().union(*(link for link in LINKS if link & component))
            enlarged = {tag for tag in pending if tag in aliases or dates[tag] & seen}
            if enlarged == component:
                break
            component = enlarged
        group = (EPOCH + timedelta(days=min(seen))).date().isoformat()
        grouped.update(dict.fromkeys(component, group))
        pending.difference_update(component)
    return grouped


def valid_count(value):
    return value is not None and value >= 0 and value == int(value)


def history(t, grid, counts, search, buzzes, relaxed):
    pre = [t + k * MINUTE for k in range(-5, 0)]
    if any(grid[k][1] != "no" for k in pre):
        return "prior_sonar", None
    if any(k not in counts for k in pre):
        return "prior_join", None
    depths = [grid[k][2] for k in pre]
    if None in depths:
        return "prior_depth_missing", None
    n = [buzz_count(buzzes, k, k + MINUTE) for k in pre]
    if not relaxed and any(not valid_count(counts[k]) or counts[k] != m for k, m in zip(pre, n)):
        return "prior_buzz_disagreement", None
    if not sum(n):
        return "no_prior_buzz", None
    rc = overlap(search, pre[0], t)
    if rc < 30_000:
        return "prior_rc_below_30s", None
    if min(depths[-2:]) < 100:
        return "prior_shallow", None
    return "eligible", (min(2, sum(n)), depths[-1], depths[-1] - depths[-2], rc)


def classify(t, grid, counts, search, buzzes, relaxed):
    post = [t + k * MINUTE for k in range(1, 11)]
    if any(k not in counts or grid[k][2] is None for k in post):
        return {"nominal": "unknown", "reason": "outcome_join_or_depth", "stable": False, "stable_buzz": False}
    left, right = post[0], post[-1] + MINUTE
    nominal_buzz = buzz_count(buzzes, left, right)
    stable_buzz = all(buzz_count(buzzes, left, right, shift) for shift in (-1000, 0, 1000))
    deep = [k for k in post if grid[k][2] >= 100]

    def deep_rc(shift, remove_first=False):
        return [sum(overlap(search, k, k + MINUTE, shift) for k in deep if
                    (k >= post[5]) == second and (not remove_first or k != left))
                for second in (False, True)]

    rc, trimmed = deep_rc(0), deep_rc(0, True)
    shifted = [deep_rc(s) for s in (-1000, 1000)]
    is_deep = min(rc) >= 60_000
    if nominal_buzz:
        nominal = "buzz_search" if is_deep else "buzz_no_search_evidence"
    elif not relaxed and any(counts[k] != 0 for k in post):
        nominal = "unknown"
    else:
        nominal = "no_buzz_search" if is_deep else "no_buzz_no_search_evidence"
    stable = nominal == "no_buzz_search" and min(trimmed + shifted[0] + shifted[1]) >= 60_000
    stable = stable and not any(buzz_count(buzzes, left, right, shift) for shift in (-1000, 1000))
    return {"nominal": nominal, "reason": "count_disagreement" if nominal == "unknown" else None,
            "stable": stable, "stable_buzz": stable_buzz, "buzz_starts": nominal_buzz,
            "deep_rc_ms": rc, "trimmed_deep_rc_ms": trimmed, "shifted_deep_rc_ms": shifted}


def synthetic():
    grid = {k * MINUTE: ("CAS", "yes", 300) for k in range(1, 11)}
    counts = dict.fromkeys(grid, 0)
    continued = [(2 * MINUTE, 4 * MINUTE), (7 * MINUTE, 9 * MINUTE)]
    assert classify(0, grid, counts, continued, [], False)["stable"]
    result = classify(0, grid, counts, [], [], False)
    assert result["nominal"] == "no_buzz_no_search_evidence" and not result["stable"]
    assert not classify(0, grid, counts, continued, [11 * MINUTE], False)["stable"]


def close_enough(found, target):
    if found[0] != target[0]:
        return None
    differences = [abs(Fraction(a) - Fraction(b)) for a, b in zip(found[1:], target[1:])]
    if any(x > bound for x, bound in zip(differences, CALIPERS)):
        return None
    return sum(x / bound for x, bound in zip(differences, CALIPERS))


def disjoint(t, u):
    return abs(t - u) >= 16 * MINUTE


def run(data, relaxed_history, relaxed_outcome):
    schedule, duplicates, joined, spans, buzzes, origins, _audit = data
    grouped = groups(schedule)
    cases = []
    for tag, grid in sorted(schedule.items()):
        if tag == "sw19_255d":
            continue
        real, controls = [], []
        first = min((t for t, (_, flag, _) in grid.items() if flag == "yes"), default=float("inf"))
        for t, (label, flag, _) in sorted(grid.items()):
            times = [t + j * MINUTE for j in range(-5, 11)]
            covered = all(k in grid and k not in duplicates[tag] for k in times)
            if label in ACTIVE and flag == "yes" and grid.get(t - MINUTE, (None, None))[1] == "no":
                if not covered or any(grid[k][:2] != (label, "yes") for k in times[5:]):
                    cases.append({"tag": tag, "time": stamp(t), "group": grouped[tag], "session": label,
                                  "status": "incomplete_schedule", "control": None})
                else:
                    real.append((t, label))
            if (t + 11 * MINUTE <= first and covered and
                    all(grid[k][:2] == ("Baseline", "no") for k in times)):
                controls.append(t)
        if tag in origins:
            counts, search, starts = joined[tag], spans[tag], buzzes[tag]
            controls = [(t, h) for t in controls
                        if (h := history(t, grid, counts, search, starts, relaxed_history)[1]) is not None]
        used = []
        for t, label in real:
            status, before = (history(t, grid, counts, search, starts, relaxed_history) if tag in origins
                              else ("unsupported_clock", None))
            case = {"tag": tag, "time": stamp(t), "group": grouped[tag], "session": label,
                    "status": status, "control": None}
            if before is not None:
                candidates = []
                for u, h in controls:
                    if disjoint(t, u) and all(disjoint(u, v) for v in used):
                        distance = close_enough(h, before)
                        if distance is not None:
                            candidates.append((distance, abs(t - u), u))
                if candidates:
                    _, _, u = min(candidates)
                    used.append(u)
                    case["control"] = stamp(u)
                    case["placebo"] = classify(u, grid, counts, search, starts, relaxed_outcome)
                case["observed"] = classify(t, grid, counts, search, starts, relaxed_outcome)
            cases.append(case)
    return cases


def table(outcomes):
    return {"n": len(outcomes), "nominal": dict(sorted(Counter(o["nominal"] for o in outcomes).items())),
            "stable_search_without_buzz": sum(o["stable"] for o in outcomes),
            "stable_positive_buzz": sum(o["stable_buzz"] for o in outcomes)}


def summarise(cases):
    eligible = [case for case in cases if case["status"] == "eligible"]
    matched = [case for case in eligible if case["control"]]
    dominance = Counter(case["group"] for case in eligible)
    strongest = min(dominance, key=lambda g: (-dominance[g], g), default=None)
    by_group = {g: table([case["observed"] for case in eligible if case["group"] == g])
                for g in sorted(dominance)}
    return {"status": dict(sorted(Counter(case["status"] for case in cases).items())),
            "real": table([case["observed"] for case in eligible]),
            "without_discrepant_tags": table([case["observed"] for case in eligible if case["tag"] not in DISCREPANT]),
            "paired_real": table([case["observed"] for case in matched]),
            "paired_placebo": table([case["placebo"] for case in matched]),
            "paired_matrix": dict(sorted(Counter(case["observed"]["nominal"] + "/" + case["placebo"]["nominal"]
                                                  for case in matched).items())),
            "groups": by_group, "removed_group": strongest,
            "without_largest": table([case["observed"] for case in eligible if case["group"] != strongest])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private-cases", type=Path)
    args = parser.parse_args()
    synthetic()
    data = ingest()
    panels = {"strict": run(data, False, False),
              "audit_only_outcome": run(data, False, True),
              "audit_only": run(data, True, True)}
    result = {name: summarise(cases) for name, cases in panels.items()}
    if args.private_cases:
        panels["clock_audit"] = data[-1]
        args.private_cases.write_text(json.dumps(panels, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
