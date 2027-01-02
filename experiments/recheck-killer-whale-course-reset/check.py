"""Independent course calculation and case audit using vector geometry."""
import csv
import hashlib
import io
import json
import math
import random
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

EXPECTED = {
    3: "973ca45ca6de2f5d9e9ac6f15738161a90bc2938c855ae87433570c532ad4ab6",
    6: "af1b87edd154a33a6000b469e7d14376f2a5094ab4899617239d11a37fe099c1",
}


def expect(actual, expected, where):
    if actual != expected:
        raise AssertionError((where, actual, expected))


def near(actual, expected, where):
    if not math.isclose(actual, expected, rel_tol=0, abs_tol=1e-9):
        raise AssertionError((where, actual, expected))


def source(directory, number):
    blob = (directory / f"41598_2026_35574_MOESM{number}_ESM.csv").read_bytes()
    expect(hashlib.sha256(blob).hexdigest(), EXPECTED[number], number)
    return list(csv.DictReader(io.StringIO(blob.decode("utf-8-sig"))))


def get_positions(rows):
    result = []
    for row in rows:
        try:
            z = complex(float(row["x"]), float(row["y"])) * 1000
            result.append(z if math.isfinite(abs(z)) else None)
        except ValueError:
            result.append(None)
    return result


def get_runs(rows):
    labels = [r["PB"] if r["PB"] not in {"", "NA"} else "Upsweep" for r in rows]
    starts = [i for i in range(len(labels)) if i == 0 or labels[i] != labels[i - 1]]
    ends = starts[1:] + [len(labels)]
    return [(a, b - 1, labels[a]) for a, b in zip(starts, ends) if labels[a] != "OFF"]


def have(points, left, right):
    return left >= 0 and right < len(points) and None not in points[left:right + 1]


def signed(a, b):
    product = b * a.conjugate()
    return math.degrees(math.atan2(product.imag, product.real))


def get_history(points, anchor):
    if not have(points, anchor - 4, anchor - 1):
        return None, "history_positions"
    seq = points[anchor - 4:anchor]
    legs = [b - a for a, b in zip(seq, seq[1:])]
    chord = seq[-1] - seq[0]
    if abs(chord) < 135 or min(map(abs, legs)) < 45:
        return None, "history_direction"
    return ([abs(z) / 300 for z in legs],
            [signed(a, b) for a, b in zip(legs, legs[1:])], chord), None


def get_outcome(points, a, b, h):
    if not have(points, a - 4, b + 3):
        return None, "outcome_positions"
    seq = points[b:b + 4]
    legs = [last - first for first, last in zip(seq, seq[1:])]
    u, v = legs[1:]
    if min(abs(u), abs(v)) < 45:
        return None, "outcome_direction"
    departure_u, departure_v = abs(signed(h, u)), abs(signed(h, v))
    agreement = (u.real * v.real + u.imag * v.imag) / (abs(u) * abs(v))
    return {
        "score": min(departure_u, departure_v) * max(0, agreement),
        "depart_first": departure_u, "depart_last": departure_v,
        "disagreement": abs(signed(u, v)),
        "speed": sum(map(abs, legs)) / 900, "chord": abs(seq[-1] - seq[0]) / 900,
    }, None


def rank_key(left, right):
    speed0, turn0, h0 = left
    speed1, turn1, h1 = right
    differences = [(x - y) / 0.75 for x, y in zip(speed0, speed1)]
    for x, y in zip(turn0, turn1):
        relative = math.remainder(x - y, 360)
        differences.append(relative / 90)
    differences.append(signed(h0, h1) / 90)
    return round(math.sqrt(sum(x * x for x in differences)), 12)


def source_pool(points, runs):
    unavailable = set()
    for first, last, _ in runs:
        unavailable.update(range(first - 8, first + 7))
        unavailable.update(range(first - 1, last + 4))
    pool = {}
    for anchor in range(4, len(points) - 4):
        if unavailable.isdisjoint(range(anchor - 4, anchor + 4)):
            item, error = get_history(points, anchor)
            if not error:
                pool[anchor] = item
    return pool


def check_outcome(actual, calculated, where):
    if calculated is None:
        expect(actual, None, where)
    else:
        expect(set(actual), set(calculated), where)
        for key, value in calculated.items():
            near(actual[key], value, (where, key))


def check_variant(case, name, points, runs, current, pool):
    actual = case[name]
    where = case["tag"], case["order"], name
    t, _, kind = current
    if kind == "Upsweep":
        expect(actual, {"excluded": "upsweep"}, where)
        return
    anchor = t - 4 if name == "placebo" else t
    shift = {"early": -1, "late": 1}.get(name, 0)
    start = anchor + shift
    expect([actual["anchor"], actual["outcome_start"]], [anchor, start], where)
    history, reason = get_history(points, anchor)
    if not reason:
        for k, p, label in runs:
            if (k, p, label) != current and set(range(anchor - 4, start + 3)).intersection(
                    range(k - 1, p + 4)):
                reason = "other_exposure"
                break
    if reason:
        expect(actual["excluded"], reason, where)
        expect(actual["donors"], [], where)
        return
    if name in ("early", "late"):
        ids = [d["anchor"] for d in case["main"]["donors"]]
        expected = [(rank_key(history, pool[i]), i) for i in ids]
    else:
        expected = [(rank_key(history, pool[i]), i) for i in pool
                    if name != "local" or abs(i - anchor) <= 24]
        expected = sorted((d, i) for d, i in expected if d <= 3)[:5]
    expect([d["anchor"] for d in actual["donors"]], [i for _, i in expected], where)
    valid = []
    for donor, (distance, i) in zip(actual["donors"], expected):
        near(donor["distance"], distance, where)
        near(donor["initial_weight"], 1 / len(expected), where)
        if len(expected) >= 3:
            check, error = get_outcome(points, i, i + shift, pool[i][-1])
            expect(donor["excluded"], error, where)
            check_outcome(donor["outcome"], check, where)
            if check is not None:
                valid.append(check)
    if len(expected) < 3:
        expect(actual["excluded"], "initial_support", where)
        return
    observed, error = get_outcome(points, anchor, start, history[-1])
    check_outcome(actual["observed"], observed, where)
    for donor in actual["donors"]:
        required = 1 / len(valid) if len(valid) >= 3 and donor["outcome"] else 0
        near(donor["scored_weight"], required, where)
    known = sum(v["score"] for v in valid) / len(expected)
    unknown_mass = (len(expected) - len(valid)) / len(expected)
    lo, hi = (observed["score"],) * 2 if observed else (0, 180)
    near(actual["bounds"][0], lo - known - 180 * unknown_mass, where)
    near(actual["bounds"][1], hi - known, where)
    if error or len(valid) < 3:
        expect(actual["excluded"], error or "scored_support", where)
        return
    expect(actual.get("excluded"), None, where)
    for key in observed:
        reference = sum(v[key] for v in valid) / len(valid)
        near(actual["reference"][key], reference, (where, key))
        near(actual["residual"][key], observed[key] - reference, (where, key))


def check_cases(directory, results):
    track = source(directory, 6)
    trials = source(directory, 3)
    tags = sorted({r["ID"] for r in track})
    seen = set()
    for tag in tags:
        locators = [n for n, row in enumerate(track, 2) if row["ID"] == tag]
        rows = [track[n - 2] for n in locators]
        cases = sorted([c for c in results["cases"] if c["tag"] == tag],
                       key=lambda row: row["order"])
        points = get_positions(rows)
        runs = get_runs(rows)
        expected = sorted((int(r["Order"][1:]), r["Stimuli"], n)
                          for n, r in enumerate(trials, 2) if r["ID"] == tag)
        expect([(k, s) for k, s, _ in expected],
               [(k, run[2]) for k, run in enumerate(runs, 1)], tag)
        expect(len(cases), len(runs), tag)
        pool = source_pool(points, runs)
        for (order, stimulus, locator), case, run in zip(expected, cases, runs):
            expect((case["order"], case["kind"], case["trial_source"]),
                   (order, stimulus, locator), tag)
            expect(case["run"], list(run), tag)
            expect(case["date"], tag[:8], tag)
            expect(case["track_rows"], locators, tag)
            seen.add((tag, order))
            for name in ("main", "placebo", "early", "late", "local"):
                check_variant(case, name, points, runs, run, pool)
    expect(len(seen), len(results["cases"]), "track and trial rows")


def verify_panel(actual, entries, name):
    groups = {(c["date"], c["tag"]) for c, *_ in entries}
    dates = sorted({d for d, _ in groups})
    expect((actual["trials"], actual["tags"], actual["dates"]),
           (len(entries), len(groups), len(dates)), name)
    expected = []
    counts = Counter((c["date"], c["tag"]) for c, *_ in entries)
    tags = Counter(d for d, _ in groups)
    for day in dates:
        weights = [(val, 1 / (tags[day] * counts[(day, c["tag"])]))
                   for c, *val in entries if c["date"] == day]
        expected.append([sum(w * v[i] for v, w in weights) for i in range(3)])
        for x, y in zip(actual["date_values"][day], expected[-1]):
            near(x, y, (name, day))
    weight_rows = {tuple(r[:2]): r[2:] for r in actual["weights"]}
    expect(set(weight_rows), groups, name)
    for day, tag in groups:
        n, wd, wt, wr = weight_rows[day, tag]
        expect(n, counts[day, tag], name)
        for x, y in zip((wd, wt, wr), (1 / len(dates), 1 / tags[day], 1 / n)):
            near(x, y, name)
    if not dates:
        return
    for j, x in enumerate(actual["means"]):
        near(x, sum(v[j] for v in expected) / len(dates), name)
    draws = random.Random(259272)
    index = range(len(expected))
    draws = [draws.choices(index, k=len(expected)) for _ in range(20_000)]
    for j in range(3):
        simulated = sorted(sum(expected[i][j] for i in sample) / len(dates)
                           for sample in draws)
        for q, endpoint in zip((0.025, 0.975), actual["intervals"][j]):
            rank = 19999 * q
            whole = int(rank)
            fraction = rank - whole
            near(endpoint, (1 - fraction) * simulated[whole]
                 + fraction * simulated[whole + 1], (name, j, q))
    for day, value in actual["omit"].items():
        kept = [r for d, r in zip(dates, expected) if d != day]
        for x, series in zip(value, zip(*kept)):
            near(x, sum(series) / len(kept), (name, day))


def check_panels(results):
    cases = results["cases"]
    panels = results["panels"]
    pilot = [c for c in cases if c["kind"] == "PW"]
    noise = [c for c in cases if c["kind"] == "Noise"]

    def includes(c, keys):
        return all("residual" in c[k] for k in keys)

    def row(c, k):
        return tuple(c[k][f]["score"] for f in ("observed", "reference", "residual"))

    designs = [
        ("pilot", pilot, "main", ("main",)),
        ("noise", noise, "main", ("main",)),
        ("quality", [c for c in pilot if c["tag"] not in ("oo22_228a", "oo23_181b")],
         "main", ("main",)),
        ("local", pilot, "local", ("local",)),
    ]
    for key in ("placebo", "early", "late"):
        designs.append(("main_" + key, pilot, "main", ("main", key)))
        designs.append((key, pilot, key, ("main", key)))
    for name, group, key, required in designs:
        verify_panel(panels[name], [(c, *row(c, key)) for c in group
                                    if includes(c, required)], name)
    before = [(c, row(c, "main")[2], row(c, "placebo")[2]) for c in pilot
              if includes(c, ("main", "placebo"))]
    pairs = [(p, row(p, "main")[2], row(n, "main")[2])
             for p in pilot for n in noise if p["tag"] == n["tag"]
             and includes(p, ("main",)) and includes(n, ("main",))]
    for name, rows in (
        ("minus_placebo", before), ("paired_noise", pairs),
        ("pilot_first", [r for r in pairs if r[0]["order"] == 1]),
        ("noise_first", [r for r in pairs if r[0]["order"] != 1]),
    ):
        verify_panel(panels[name], [(c, a, b, a - b) for c, a, b in rows], name)
    eligible = [c for c in pilot if "bounds" in c["main"]]
    dates = {c["date"] for c in eligible}
    by_tag = Counter(c["tag"] for c in eligible)
    by_date = Counter(d for d, _ in {(c["date"], c["tag"]) for c in eligible})
    expect(panels["bounds"]["dates"], len(dates), "bounds")
    for j in range(2):
        if dates:
            near(panels["bounds"]["means"][j], sum(
                c["main"]["bounds"][j] / (len(dates) * by_date[c["date"]] * by_tag[c["tag"]])
                for c in eligible), "bounds")


def check_decision(results):
    p = results["panels"]
    unsupported = []
    for key in ("pilot", "main_placebo", "quality", "early", "late"):
        if p[key]["dates"] < (5 if key in ("pilot", "main_placebo") else 4):
            unsupported.append(key)
    if unsupported:
        expected = "unresolved coverage", unsupported
    else:
        checks = [("pilot interval", min(p["pilot"]["means"][2], p["pilot"]["intervals"][2][0])),
                  ("date omission", min(v[2] for v in p["pilot"]["omit"].values()))]
        checks += [(k, p[k]["means"][2]) for k in
                   ("minus_placebo", "quality", "early", "late", "main_early", "main_late")]
        failed = [key for key, value in checks if value <= 0]
        expected = ("registered excess unsupported" if failed
                    else "course change supported on scored trials"), failed
    expect(results["verdict"][0], list(expected), "primary verdict")
    paired = p["paired_noise"]
    if paired["dates"] < 4 or not p["pilot_first"]["dates"] or not p["noise_first"]["dates"]:
        specificity = "specificity unresolved (coverage)"
    else:
        requirements = [paired["intervals"][2][0], paired["means"][2],
                        p["pilot_first"]["means"][2], p["noise_first"]["means"][2]]
        requirements += [v[2] for v in paired["omit"].values()]
        specificity = ("descriptive pilot-over-noise" if min(requirements) > 0
                       else "specificity unresolved (direction)")
    expect(results["verdict"][1], specificity, "noise verdict")


def main(directory):
    with tempfile.TemporaryDirectory() as tmp:
        case_path = Path(tmp) / "course-cases.json"
        subprocess.run([sys.executable, "-I", "-B", str(Path(__file__).with_name("score.py")),
                        str(directory), "--cases", str(case_path)],
                       stdout=subprocess.DEVNULL, check=True)
        results = json.loads(case_path.read_text(encoding="utf-8"))
    check_cases(directory, results)
    check_panels(results)
    check_decision(results)
    print(f"Independent check: {len(results['cases'])} trials, 75 case variants, 15 panels agree")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: check.py DIRECTORY")
    main(Path(sys.argv[1]))
