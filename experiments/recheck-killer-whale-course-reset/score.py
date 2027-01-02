"""Predeclared same-tag comparison of sampled course during playback."""
import argparse
import csv
import hashlib
import io
import json
import math
import random
from collections import defaultdict
from itertools import groupby
from pathlib import Path
from statistics import mean

HASHES = {
    3: "973ca45ca6de2f5d9e9ac6f15738161a90bc2938c855ae87433570c532ad4ab6",
    6: "af1b87edd154a33a6000b469e7d14376f2a5094ab4899617239d11a37fe099c1",
}
WEAK = {"oo22_228a", "oo23_181b"}
VARIANTS = {"main": 0, "placebo": 0, "early": -1, "late": 1, "local": 0}
FIELDS = ("score", "depart_first", "depart_last", "disagreement", "speed", "chord")


def load(folder, number):
    data = (folder / f"41598_2026_35574_MOESM{number}_ESM.csv").read_bytes()
    if hashlib.sha256(data).hexdigest() != HASHES[number]:
        raise ValueError(f"Unexpected SHA-256 for supplement {number}")
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))


def point(row):
    if row["x"] in ("", "NA") or row["y"] in ("", "NA"):
        return None
    pair = tuple(float(row[k]) * 1000 for k in ("x", "y"))
    return pair if all(map(math.isfinite, pair)) else None


def playback_runs(rows):
    i = 0
    for kind, marks in groupby(rows, key=lambda row: (
            "Upsweep" if row["PB"] in ("", "NA") else row["PB"])):
        end = i + sum(1 for _ in marks)
        if kind != "OFF":
            yield i, end - 1, kind
        i = end


def present(points, start, end):
    return 0 <= start <= end < len(points) and None not in points[start:end + 1]


def vector(first, last):
    return last[0] - first[0], last[1] - first[1]


def bearing(v):
    return math.degrees(math.atan2(v[1], v[0]))


def wrapped(angle):
    return (angle + 180) % 360 - 180


def history(points, anchor):
    start, stop = anchor - 4, anchor - 1
    if not present(points, start, stop):
        return None, "history_positions"
    steps = [vector(points[i], points[i + 1]) for i in range(start, stop)]
    speeds = [math.hypot(*step) / 300 for step in steps]
    chord = vector(points[start], points[stop])
    if min(speeds) < 0.15 or math.hypot(*chord) / 900 < 0.15:
        return None, "history_direction"
    headings = list(map(bearing, steps))
    turns = [wrapped(last - first) for first, last in zip(headings, headings[1:])]
    return (*speeds, *turns, bearing(chord)), None


def outcome(points, anchor, start, heading):
    if not present(points, anchor - 4, start + 3):
        return None, "outcome_positions"
    steps = [vector(points[i], points[i + 1]) for i in range(start, start + 3)]
    speeds = [math.hypot(*step) / 300 for step in steps]
    if min(speeds[1:]) < 0.15:
        return None, "outcome_direction"
    u, v = map(bearing, steps[1:])
    departures = abs(wrapped(u - heading)), abs(wrapped(v - heading))
    disagreement = abs(wrapped(v - u))
    agreement = max(0, math.cos(math.radians(disagreement)))
    return dict(zip(FIELDS, (min(departures) * agreement, *departures,
                             disagreement, mean(speeds),
                             math.dist(points[start], points[start + 3]) / 900))), None


def overlaps(start, stop, other_start, other_stop):
    return start < other_stop and other_start < stop


def donor_pool(points, runs):
    pool = {}
    for a in range(4, len(points) - 4):
        if any(overlaps(a - 4, a + 4, k - 8, k + 7)
               or overlaps(a - 4, a + 4, k - 1, p + 4) for k, p, _ in runs):
            continue
        feature, _ = history(points, a)
        if feature is not None:
            pool[a] = feature
    return pool


def distance(source, candidate):
    differences = [(s - c) / 0.75 for s, c in zip(source[:3], candidate[:3])]
    differences.extend(wrapped(s - c) / 90 for s, c in zip(source[3:], candidate[3:]))
    return round(math.sqrt(sum(d * d for d in differences)), 12)


def select(pool, feature, anchor, local):
    ranked = sorted((distance(feature, h), a) for a, h in pool.items()
                    if not local or abs(a - anchor) <= 24)
    return [(d, a) for d, a in ranked[:5] if d <= 3]


def compare_trial(points, runs, current, pool, name, fixed=None):
    t, _, _ = current
    a = t - 4 if name == "placebo" else t
    shift = VARIANTS[name]
    b = a + shift
    row = {"anchor": a, "outcome_start": b, "donors": []}
    feature, error = history(points, a)
    if error:
        return {**row, "excluded": error}
    if any(other != current and overlaps(a - 4, b + 3, other[0] - 1, other[1] + 4)
           for other in runs):
        return {**row, "excluded": "other_exposure"}
    if fixed is not None:
        picks = [(d["distance"], d["anchor"]) for d in fixed["donors"]]
    else:
        picks = select(pool, feature, a, name == "local")
    row["donors"] = [
        {"anchor": c, "distance": d, "initial_weight": 1 / len(picks)}
        for d, c in picks
    ]
    if len(picks) < 3:
        return {**row, "excluded": "initial_support"}
    valid = []
    for donor in row["donors"]:
        c = donor["anchor"]
        donor["outcome"], donor["excluded"] = outcome(points, c, c + shift, pool[c][-1])
        if donor["outcome"] is not None:
            valid.append(donor["outcome"])
    for donor in row["donors"]:
        donor["scored_weight"] = 1 / len(valid) if donor["outcome"] and len(valid) >= 3 else 0
    row["observed"], error = outcome(points, a, b, feature[-1])
    total = sum(d["score"] for d in valid)
    missing = len(picks) - len(valid)
    lower, upper = (row["observed"]["score"],) * 2 if not error else (0, 180)
    row["bounds"] = [lower - (total + 180 * missing) / len(picks),
                     upper - total / len(picks)]
    if error or len(valid) < 3:
        return {**row, "excluded": error or "scored_support"}
    row["reference"] = {key: mean(d[key] for d in valid) for key in FIELDS}
    row["residual"] = {key: row["observed"][key] - row["reference"][key] for key in FIELDS}
    return row


def dataset(folder):
    tracks, audit = defaultdict(list), defaultdict(list)
    for locator, row in enumerate(load(folder, 6), 2):
        tracks[row["ID"]].append((locator, row))
    for locator, row in enumerate(load(folder, 3), 2):
        audit[row["ID"]].append((int(row["Order"][1:]), row["Stimuli"], locator))
    if tracks.keys() != audit.keys():
        raise ValueError("Supplements have different tag IDs")
    cases = []
    for tag, records in sorted(tracks.items()):
        locators, rows = zip(*records)
        points = list(map(point, rows))
        runs = list(playback_runs(rows))
        expected = [(order, kind) for order, kind, _ in sorted(audit[tag])]
        if expected != [(i, run[2]) for i, run in enumerate(runs, 1)]:
            raise ValueError(f"Playback runs and stimulus/order audit differ: {tag}")
        pool = donor_pool(points, runs)
        for (order, kind, trial_source), run in zip(sorted(audit[tag]), runs):
            case = {"tag": tag, "date": tag[:8], "order": order, "kind": kind,
                    "track_rows": locators, "trial_source": trial_source, "run": run}
            if kind == "Upsweep":
                case.update({key: {"excluded": "upsweep"} for key in VARIANTS})
            else:
                main = compare_trial(points, runs, run, pool, "main")
                case.update({
                    "main": main,
                    "placebo": compare_trial(points, runs, run, pool, "placebo"),
                    "local": compare_trial(points, runs, run, pool, "local"),
                    "early": compare_trial(points, runs, run, pool, "early", main),
                    "late": compare_trial(points, runs, run, pool, "late", main),
                })
            cases.append(case)
    return cases


def quantile(values, q):
    rank = q * (len(values) - 1)
    lo, hi = math.floor(rank), math.ceil(rank)
    return values[lo] + (rank - lo) * (values[hi] - values[lo])


def group_rows(entries):
    nested = defaultdict(lambda: defaultdict(list))
    for case, *value in entries:
        nested[case["date"]][case["tag"]].append(value)
    dates = {}
    weights = []
    for date, tags in sorted(nested.items()):
        tag_values = []
        for tag, values in sorted(tags.items()):
            tag_values.append(tuple(map(mean, zip(*values))))
            weights.append([date, tag, len(values), 1 / len(nested), 1 / len(tags),
                            1 / len(values)])
        dates[date] = tuple(map(mean, zip(*tag_values)))
    return dates, weights


def summary(entries):
    dates, weights = group_rows(entries)
    result = {"trials": len(entries), "tags": len({c["tag"] for c, *_ in entries}),
              "dates": len(dates), "weights": weights, "date_values": dates}
    if not dates:
        return result
    rows = list(dates.values())
    result["means"] = list(map(mean, zip(*rows)))
    rng = random.Random(259272)
    draws = list(zip(*(tuple(map(mean, zip(*rng.choices(rows, k=len(rows)))))
                       for _ in range(20_000))))
    result["intervals"] = [
        [quantile(ordered, q) for q in (0.025, 0.975)]
        for ordered in map(sorted, draws)
    ]
    result["omit"] = {
        date: list(map(mean, zip(*(row for other, row in dates.items() if other != date))))
        for date in dates if len(dates) > 1
    }
    return result


def available(case, *variants):
    return all("excluded" not in case[key] for key in variants)


def values(case, key):
    row = case[key]
    return row["observed"]["score"], row["reference"]["score"], row["residual"]["score"]


def panels(cases):
    pilot = [c for c in cases if c["kind"] == "PW"]
    noise = [c for c in cases if c["kind"] == "Noise"]
    panels = {}

    def add(name, group, key, common=()):
        panels[name] = summary([(c, *values(c, key)) for c in group
                                if available(c, key, *common)])

    add("pilot", pilot, "main")
    add("noise", noise, "main")
    add("quality", [c for c in pilot if c["tag"] not in WEAK], "main")
    add("local", pilot, "local")
    add("main_placebo", pilot, "main", ("placebo",))
    add("placebo", pilot, "placebo", ("main",))
    for name in ("early", "late"):
        add(name, pilot, name, ("main",))
        add("main_" + name, pilot, "main", (name,))
    placebo = [(c, values(c, "main")[2], values(c, "placebo")[2])
               for c in pilot if available(c, "main", "placebo")]
    noise_by_tag = {c["tag"]: c for c in noise if available(c, "main")}
    pair = [(c, values(c, "main")[2], values(noise_by_tag[c["tag"]], "main")[2])
            for c in pilot if available(c, "main") and c["tag"] in noise_by_tag]
    for name, group in (("minus_placebo", placebo), ("paired_noise", pair),
                        ("pilot_first", [r for r in pair if r[0]["order"] == 1]),
                        ("noise_first", [r for r in pair if r[0]["order"] == 2])):
        panels[name] = summary([(c, x, y, x - y) for c, x, y in group])
    bounds, weights = group_rows([(c, *c["main"]["bounds"])
                                  for c in pilot if "bounds" in c["main"]])
    panels["bounds"] = {
        "dates": len(bounds), "weights": weights,
        "means": list(map(mean, zip(*bounds.values()))) if bounds else [],
    }
    return panels


def classify(p):
    floors = {"pilot": 5, "main_placebo": 5, "quality": 4, "early": 4, "late": 4}
    short = [key for key, floor in floors.items() if p[key]["dates"] < floor]
    if short:
        main = "unresolved coverage", short
    else:
        failures = []
        if p["pilot"]["means"][2] <= 0 or p["pilot"]["intervals"][2][0] <= 0:
            failures.append("pilot interval")
        if any(values[2] <= 0 for values in p["pilot"]["omit"].values()):
            failures.append("date omission")
        failures.extend(name for name in ("minus_placebo", "quality", "early", "late",
                                          "main_early", "main_late")
                        if p[name]["means"][2] <= 0)
        main = ("registered excess unsupported" if failures
                else "course change supported on scored trials"), failures
    noise = p["paired_noise"]
    if min(p["pilot_first"]["dates"], p["noise_first"]["dates"]) == 0 or noise["dates"] < 4:
        specificity = "specificity unresolved (coverage)"
    elif (noise["means"][2] > 0 and noise["intervals"][2][0] > 0
          and all(v[2] > 0 for v in noise["omit"].values())
          and min(p[name]["means"][2] for name in ("pilot_first", "noise_first")) > 0):
        specificity = "descriptive pilot-over-noise"
    else:
        specificity = "specificity unresolved (direction)"
    return main, specificity


def planted():
    base = [(60 * step, 0) for step in range(5)]
    tracks = [base + [(240 + step * stride, 0) for step in (1, 2, 3)]
              for stride in (60, 120)]
    tracks.extend([base + [(240, 60), (240, 120), (240, 180)],
                   base + [(240, 60), (300, 60), (360, 60)]])
    observed = [outcome(points, 4, 4, history(points, 4)[0][-1])[0]["score"]
                for points in tracks]
    if observed != [0, 0, 90, 0]:
        raise AssertionError(observed)
    points = [(60 * step, 0) for step in range(50)]
    run = (20, 22, "PW")
    for i in (21, 22, 23):
        points[i] = (1200, 100 * (i - 20))
    changed = points[:]
    changed[22:24] = [(float("inf"), 0), None]
    pick = lambda track: select(donor_pool(track, [run]), history(track, 20)[0], 20, False)
    if pick(points) != pick(changed) or len(pick(points)) != 5:
        raise AssertionError("Reference assignment leaks target outcome")


def display(cases, p, verdict):
    print(f"Trials: {len(cases)}")
    for name, row in p.items():
        if name == "bounds":
            print(f"{name}: {row['dates']} dates {row['means']}")
        elif row["trials"]:
            means = " ".join(f"{x:+.6f}" for x in row["means"])
            lo, hi = row["intervals"][2]
            print(f"{name}: {row['trials']} trials {row['dates']} dates "
                  f"{means} degrees [{lo:+.6f}, {hi:+.6f}]")
        else:
            print(f"{name}: 0 trials")
    print("Pilot verdict:", verdict[0][0], verdict[0][1])
    print("Noise verdict:", verdict[1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    planted()
    cases = dataset(args.source)
    p = panels(cases)
    verdict = classify(p)
    display(cases, p, verdict)
    if args.cases is not None:
        args.cases.write_text(json.dumps({"cases": cases, "panels": p, "verdict": verdict},
                                        indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
