"""Recount from an independently indexed timeline and exact rational pitch sums."""
import csv
import hashlib
import runpy
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import mean

EXPECTED = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
ALLOWED = {
    "sw16_" + suffix for suffix in "126a 130a 131a 134a 134b 135a 136a".split()
} | {
    "sw17_" + suffix for suffix in "180a 182a 182b 184a 186a 186b 188a 191a".split()
}
FIELDS = ("duration", "depth_first", "depth_last", "pitch_first",
          "pitch_mean", "vspeed_mean", "ClickN")


def fraction(raw):
    try:
        return Fraction(raw)
    except ValueError:
        return None


def load(path):
    with path.open("rb") as handle:
        if hashlib.file_digest(handle, "sha256").hexdigest() != EXPECTED:
            raise ValueError("Input fingerprint mismatch")
    timeline = defaultdict(dict)
    exposures = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            tag = row["ind"].strip()
            if tag not in ALLOWED:
                continue
            time = Fraction(row["sfromtot"])
            exposure = row["ExposureType"].strip()
            if exposure in ("CAS", "HPS", "MPS"):
                exposures[tag].append(time)
            signature = (row["label"].strip(), row["nextLabel"].strip(), exposure,
                         *(fraction(row[key]) for key in FIELDS))
            timeline[tag].setdefault(time, set()).add(signature)
    if set(timeline) != ALLOWED:
        raise ValueError("Missing deployment")
    return timeline, exposures


def build(times, exposure_times):
    seen = {}
    full = sorted(times)
    for i, time in enumerate(full):
        if len(times[time]) != 1:
            continue
        label, next_label, exposure, duration, start_depth, end_depth, first, avg, speed, clicks = (
            next(iter(times[time]))
        )
        if (exposure != "BP" or duration is None or duration <= 0
                or (exposure_times and time + duration >= min(exposure_times))
                or start_depth is None or end_depth is None or min(start_depth, end_depth) < 200):
            continue
        is_rc = label == "RC" and clicks is not None and 5 <= clicks <= duration * 5
        seen[i] = dict(time=time, end=time + duration, dur=duration, label=label, nxt=next_label,
                       depth=start_depth, opening=first, speed=speed, rc=is_rc,
                       delta=None if first is None or avg is None else avg - first)
    rows = []
    for i, b in seen.items():
        a, c = seen.get(i - 1), seen.get(i + 1)
        if not a or not a["rc"] or (not b["rc"] and b["label"] != "BUZZ"):
            continue
        if b["label"] != a["nxt"] or not a["end"] <= b["time"] <= a["end"] + 60:
            continue
        if None in (a["delta"], a["speed"], b["delta"]):
            continue
        stays = (c and c["rc"] and c["label"] == b["nxt"]
                 and b["end"] <= c["time"] <= b["end"] + 60 and c["end"] >= b["end"] + 30)
        rows.append((a, b, c if stays else None))
    return rows


def measure(rows, resumed, slow):
    graph, reuse = [], Counter()
    counts = Counter({key: 0 for key in
                      ("candidates", "controls", "matched", "matches", "positive", "negative", "zero")})
    groups = defaultdict(list)
    for tag, entries in rows.items():
        available = [entry for entry in entries if not resumed or entry[2] is not None]
        available = [entry for entry in available if not slow or abs(entry[0]["speed"]) <= Fraction(1, 5)]
        controls = [entry for entry in available if entry[1]["rc"]]
        counts["controls"] += len(controls)
        for a, b, c in available:
            if b["rc"]:
                continue
            counts["candidates"] += 1
            segment = (a, b, c) if resumed else (a, b)
            matched = []
            for x, y, z in controls:
                comparison = (x, y, z) if resumed else (x, y)
                if any(left["time"] == right["time"] for left in segment for right in comparison):
                    continue
                ratio = b["dur"] / y["dur"]
                if not Fraction(1, 2) <= ratio <= 2:
                    continue
                distances = (abs(b["opening"] - y["opening"]), abs(b["depth"] - y["depth"]),
                             abs(a["delta"] - x["delta"]), abs(a["speed"] - x["speed"]))
                if any(value > cut for value, cut in zip(distances, (Fraction(1, 10), 150,
                                                                    Fraction(1, 10), Fraction(1, 5)))):
                    continue
                matched.append((b["delta"] - y["delta"], a["delta"] - x["delta"]))
                reuse[tag, y["time"]] += 1
                graph.append(f'{tag},{b["time"]},{y["time"]}')
            if matched:
                counts["matches"] += len(matched)
                counts["matched"] += 1
                w, p = (sum(values) / len(matched) for values in zip(*matched))
                counts["positive" if w > p else "negative" if w < p else "zero"] += 1
                groups[tag].append((w, p))
    tags = {tag: values for tag, values in groups.items() if len(values) >= 5}
    day_tags = defaultdict(list)
    for tag in tags:
        day_tags[tag[:-1]].append(tag)
    block_days = defaultdict(list)
    for day in day_tags:
        combined = "sw16_134–136" if day[2:] in ("16_134", "16_135", "16_136") else day
        block_days[combined].append(day)
    totals = {}
    for block, days in block_days.items():
        w = p = Fraction()
        for day in days:
            for tag in day_tags[day]:
                weight = Fraction(1, len(days) * len(day_tags[day]) * len(tags[tag]))
                w += weight * sum(value[0] for value in tags[tag])
                p += weight * sum(value[1] for value in tags[tag])
        totals[block] = (w, p, w - p)
    deltas = [values[2] for values in totals.values()]
    observed = sum(deltas)
    reference = [Fraction()]
    for value in deltas:
        reference = [total + offset for total in reference for offset in (value, -value)]
    tail = [sum(abs(value) >= abs(observed) for value in reference), len(reference)]
    omissions = [(observed - value) / (len(deltas) - 1) for value in deltas] if len(deltas) > 1 else []
    averages = [float(mean(column)) for column in zip(*totals.values())] if totals else [None] * 3
    lead = (len(deltas) >= 6 and observed / len(deltas) >= Fraction(35, 1000)
            and averages[0] > 0 and min(omissions) > 0 and 20 * tail[0] <= tail[1])
    return {
        **counts,
        "retained_cases": sum(map(len, tags.values())),
        "tags": len(tags),
        "days": len(day_tags),
        "blocks": {key: list(map(float, values)) for key, values in totals.items()},
        "w": averages[0], "p": averages[1], "residual": averages[2],
        "omit_range": [float(min(omissions)), float(max(omissions))] if omissions else [],
        "tail": tail, "lead": lead,
        "unique_controls": len(reuse), "max_reuse": max(reuse.values(), default=0),
        "match_digest": hashlib.sha256("\n".join(sorted(graph)).encode()).hexdigest(),
    }


def check(path):
    timeline, exposures = load(path)
    rows = {tag: build(times, exposures[tag]) for tag, times in timeline.items()}
    recounts = {
        "resumed": measure(rows, True, False),
        "unrestricted_follow_up": measure(rows, False, False),
        "resumed_slow_search": measure(rows, True, True),
    }
    primary = runpy.run_path(str(Path(__file__).with_name("score.py")))["score"](path)
    for name, rebuilt in recounts.items():
        if rebuilt != primary[name]:
            mismatches = [key for key, value in rebuilt.items() if value != primary[name][key]]
            raise ValueError(f"{name} disagrees on {mismatches}")
    print("Independent PASS: all three risk sets, matches, counts, and block estimates agree.")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
