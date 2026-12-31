"""Recount the window audit from the Git objects with a clipped-edge sweep."""

from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from fractions import Fraction
import gzip
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys


REV = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
M = timedelta(minutes=1)
EPOCH = datetime(1970, 1, 1)
ACTIVE = "CAS CAS2 HPAS HPASF-C HPASS-C HPASS-D HPAS_ds MPAS MPASS-C PAS_mf TSF TSS XHPAS-C XHPAS-D".split()


def read(path, digest):
    packed = subprocess.run(["git", "cat-file", "blob", REV + ":experiments/" + path],
                            check=True, capture_output=True).stdout
    assert hashlib.sha256(packed).hexdigest() == digest
    with gzip.GzipFile(fileobj=io.BytesIO(packed)) as f:
        yield from csv.DictReader(io.TextIOWrapper(f, encoding="utf-8"))


def finite(text):
    if text in {"", "NA", "NaN", "nan", "Inf", "-Inf"}:
        return None
    return Decimal(text)


def milli(text):
    value = finite(text)
    return None if value is None else round(value * 1000)


def millis(dt):
    return round(dt.replace(tzinfo=timezone.utc).timestamp() * 1000)


def area(intervals, left, right, shift=0):
    edges = Counter()
    for a, b in intervals:
        start, stop = max(a + shift, left), min(b + shift, right)
        if stop > start:
            edges[start] += 1
            edges[stop] -= 1
    total = level = 0
    previous = left
    for edge in sorted(edges):
        if level:
            total += edge - previous
        level += edges[edge]
        previous = edge
    assert level == 0
    return total


def count(starts, left, right, shift=0):
    return sum(left <= value + shift < right for value in starts)


def recount(row_table, audit, minute_rows, cases, relax_history, relax_outcome):
    ready = matched = stable = placebo_stable = zero = placebo_zero = 0
    direct = []
    cases = {(c["tag"], datetime.fromisoformat(c["time"])): c for c in cases}
    audited_case_keys = set()
    for tag, dates in row_table.items():
        if tag == "sw19_255d":
            continue
        event_rows = audit[tag]
        offsets = sorted(gmt - start for _, start, gmt, _ in event_rows if None not in (gmt, start))
        origin = None
        if offsets and not any(start is None or start < 0 for _, start, _, _ in event_rows):
            middle = len(offsets) // 2
            median = round(Fraction(offsets[middle] + offsets[(len(offsets) - 1) // 2], 2))
            if max(median - offsets[0], offsets[-1] - median) <= 1000:
                origin = median
        starts, rc, counts = set(), [], {}
        if origin is not None:
            rcs = defaultdict(set)
            for label, a, _, length in event_rows:
                if label == "RC":
                    rcs[origin + a].add(length)
                elif label == "BUZZ":
                    starts.add(origin + a)
            for a, lengths in rcs.items():
                if len(lengths) == 1:
                    b, = lengths
                    if b is not None and b > 0:
                        rc.append((a, a + b))
            hits = defaultdict(list)
            bindings = Counter()
            dt_by_ms = {millis(d): d for d in dates}
            for i, (elapsed, n) in enumerate(minute_rows[tag]):
                if elapsed is None:
                    continue
                event = elapsed + origin
                near = [dt_by_ms[point] for point in range(event - 1000, event + 1001) if point in dt_by_ms]
                bindings[i] = len(near)
                for d in near:
                    hits[d].append((i, n))
            for d, matches in hits.items():
                if len(matches) == len(dates[d]) == 1 and bindings[matches[0][0]] == 1:
                    counts[d] = matches[0][1]

        def pre(d):
            history = [d - k * M for k in (5, 4, 3, 2, 1)]
            if any(dates[h][0][1] != "no" for h in history):
                return "prior_sonar", None
            if any(h not in counts for h in history):
                return "prior_join", None
            depth = [dates[h][0][2] for h in history]
            if None in depth:
                return "prior_depth_missing", None
            n = [count(starts, millis(h), millis(h + M)) for h in history]
            if not relax_history and any(counts[h] != expected for h, expected in zip(history, n)):
                return "prior_buzz_disagreement", None
            if sum(n) == 0:
                return "no_prior_buzz", None
            depth_rc = area(rc, millis(history[0]), millis(d))
            if depth_rc < 30_000:
                return "prior_rc_below_30s", None
            if min(depth[-2:]) < 100:
                return "prior_shallow", None
            return "eligible", (min(sum(n), 2), depth[-1], depth[-1] - depth[-2], depth_rc)

        def post(d, emitted):
            times = [d + k * M for k in range(1, 11)]
            if any(h not in counts or dates[h][0][2] is None for h in times):
                assert emitted == {"nominal": "unknown", "reason": "outcome_join_or_depth",
                                   "stable": False, "stable_buzz": False}
                return False, False
            bins = [(h, millis(h), millis(h + M)) for h in times if dates[h][0][2] >= 100]
            depths = {shift: [sum(area(rc, a, b, shift) for h, a, b in bins if (h >= times[5]) == half)
                              for half in (False, True)] for shift in (0, -1000, 1000)}
            trimmed = [depths[0][0] - sum(area(rc, a, b) for h, a, b in bins if h == times[0]), depths[0][1]]
            ns = [count(starts, millis(times[0]), millis(times[-1] + M), shift) for shift in (0, -1000, 1000)]
            result = "buzz" if ns[0] else "no_buzz"
            result += "_search" if min(depths[0]) >= 60_000 else "_no_search_evidence"
            if not ns[0] and not relax_outcome and any(counts[h] != 0 for h in times):
                result = "unknown"
            witness = result == "no_buzz_search" and not any(ns) and min(sum(depths.values(), trimmed)) >= 60_000
            assert (emitted["nominal"], emitted["stable"], emitted["stable_buzz"], emitted["buzz_starts"]) == (result, witness, all(ns), ns[0])
            assert (emitted["deep_rc_ms"], emitted["trimmed_deep_rc_ms"], emitted["shifted_deep_rc_ms"]) == (depths[0], trimmed, [depths[-1000], depths[1000]])
            return witness, result.startswith("no_buzz_")

        first_active = min((d for d in dates if dates[d][0][1] == "yes"), default=datetime.max)
        windows = {d: [d + k * M for k in range(-5, 11)] for d in dates}
        base = {}
        if origin is not None:
            for d in dates:
                if d + 11 * M <= first_active and all(dates.get(h, [(None, None, None)])[0][:2] == ("Baseline", "no")
                                                       and len(dates[h]) == 1 for h in windows[d]):
                    _, features = pre(d)
                    if features is not None:
                        base[d] = features
        used = []
        for d, rows in sorted(dates.items()):
            label, flag, _ = rows[0]
            if label not in ACTIVE or flag != "yes" or dates.get(d - M, [(None, None)])[0][1] != "no":
                continue
            case = cases[tag, d]
            audited_case_keys.add((tag, d))
            complete = all(len(dates.get(h, ())) == 1 for h in windows[d]) and all(
                dates[h][0][:2] == (label, "yes") for h in windows[d][5:])
            if not complete or origin is None:
                assert case["status"] == ("unsupported_clock" if complete else "incomplete_schedule")
                continue
            status, features = pre(d)
            assert status == case["status"]
            if features is None:
                continue
            ready += 1
            observed, no_buzz = post(d, case["observed"])
            stable += observed
            zero += no_buzz
            if observed:
                direct.append(case["observed"]["deep_rc_ms"])
            options = []
            for candidate, f in base.items():
                if f[0] != features[0] or any(abs(candidate - p) < 16 * M for p in [d] + used):
                    continue
                differences = tuple(abs(Fraction(x) - Fraction(y)) for x, y in zip(features[1:], f[1:]))
                limits = (100, 30, 60_000)
                if all(a <= b for a, b in zip(differences, limits)):
                    options.append((sum(a / b for a, b in zip(differences, limits)), abs(candidate - d), candidate))
            if options:
                chosen = min(options)[2]
                assert datetime.fromisoformat(case["control"]) == chosen
                used.append(chosen)
                matched += 1
                witness, no_buzz = post(chosen, case["placebo"])
                placebo_stable += witness
                placebo_zero += no_buzz
            else:
                assert case["control"] is None
    assert audited_case_keys == set(cases)
    return ready, matched, stable, placebo_stable, zero, placebo_zero, direct


def main():
    audit, minute_rows = defaultdict(list), defaultdict(list)
    row_table = defaultdict(lambda: defaultdict(list))
    archive = "dc-blackfish-audit/extract/"
    for r in read("tagged-course/norway/headings.csv.gz", "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b"):
        row_table[r["tag"]][datetime.fromisoformat(r["start_utc"])].append((r["session"], r["sonar"], finite(r["least_depth_m"])))
    for r in read(archive + "s2648r_audit_rc_buzz.csv.gz", "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d"):
        audit[r["ind"]].append((r["label"], milli(r["sfromtot"]), milli(r["GMTtime"]), milli(r["duration"])))
    for r in read(archive + "s2648r_mtabs_c2b.csv.gz", "e4277e3ffa4b596f8182f6c03256f9ea474e1e279bdf199ca0366647d6e74c77"):
        minute_rows[r["ind"]].append((milli(r["sfromtot"]), finite(r["nBUZZ"])))
    saved = json.loads(Path(sys.argv[1] if len(sys.argv) > 1 else "../private/cases.json").read_text(encoding="utf-8"))
    for name, history, outcome in (("strict", False, False), ("audit_only_outcome", False, True), ("audit_only", True, True)):
        ready, matched, stable, placebo_stable, zero, placebo_zero, direct = recount(
            row_table, audit, minute_rows, saved[name], history, outcome)
        print(f"CHECK PASS {name}: {ready} eligible, {matched} matched, real {stable}/{zero} vs placebo {placebo_stable}/{placebo_zero} buzz-free; deep RC ms {direct}")


if __name__ == "__main__":
    main()
