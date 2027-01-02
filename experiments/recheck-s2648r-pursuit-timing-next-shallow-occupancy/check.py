"""Independently sweep pressure runs and audit intervals, then refit the contrasts."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import groupby
import json
import math
from pathlib import Path
import runpy
import statistics
import subprocess
import sys
import tempfile

SCORER = Path(__file__).with_name("score.py")
SHARED = runpy.run_path(str(SCORER))
SPACING = 60000


def reconstruct(inputs):
    minutes, headings, audit = inputs
    result = {}
    excluded = {}
    for group, deployment_list in SHARED["ROSTER"].items():
        for tag in deployment_list.split():
            rows = minutes[tag]
            labels = sorted(headings[tag])
            sounds = audit[tag]
            if any(start is None or start < 0 for _, _, start, _, _ in sounds):
                excluded[tag] = "invalid audit start"
                continue
            origins = sorted(utc - start for _, _, start, _, utc in sounds if utc is not None)
            if not origins:
                excluded[tag] = "unknown UTC origin"
                continue
            middle = len(origins) // 2
            origin = round(Fraction(origins[middle] + origins[(len(origins) - 1) // 2], 2))
            if max(origin - origins[0], origins[-1] - origin) > 1000:
                excluded[tag] = "inconsistent UTC origin"
                continue
            stamps = [t for t, _, _ in labels]
            if any(row[0] is None for row in rows):
                excluded[tag] = "invalid elapsed minute"
                continue
            if len(stamps) != len(set(stamps)) or len({r[0] for r in rows}) != len(rows):
                excluded[tag] = "duplicate minute clock"
                continue
            cutoff = next((t for t, label, flag in labels if label != "Baseline" or flag != "no"), None)
            stop = stamps[-1] + SPACING if cutoff is None else cutoff
            begin = min(r[0] for r in rows)
            slot_rows = {}
            heading_matches = set()
            depth = {}
            count = {}
            for elapsed, z, n, session in rows:
                slot, rem = divmod(elapsed - begin + 50, SPACING)
                if rem > 100:
                    continue
                if slot in slot_rows:
                    excluded[tag] = "duplicate minute slot"
                    break
                slot_rows[slot] = elapsed
                target = elapsed + origin
                a, b = bisect_left(stamps, target - 50), bisect_right(stamps, target + 50)
                if b - a != 1:
                    continue
                utc, phase, flag = labels[a]
                if a in heading_matches:
                    excluded[tag] = "duplicate heading match"
                    break
                heading_matches.add(a)
                if z is not None and phase == session and flag == "no" and utc < stop and utc + SPACING <= stop + 50:
                    depth[slot] = z
                    count[slot] = n
            if tag in excluded:
                continue
            solid = sorted(depth)
            dedup = {}
            for line, call, start, duration, _ in sounds:
                key = (call, start, duration)
                if key not in dedup:
                    dedup[key] = line
            sorted_marks = sorted(dedup.items(), key=lambda pair: (pair[0][1], pair[1]))
            for _, contiguous in groupby(enumerate(solid), key=lambda pair: pair[1] - pair[0]):
                segment = [slot for _, slot in contiguous]
                runs = [(is_deep, list(cells)) for is_deep, cells in
                        groupby(segment, key=lambda slot: depth[slot] > 10)]
                for index, (under, run) in enumerate(runs[:-1]):
                    if not under:
                        continue
                    first_slot = run[0]
                    anchor = runs[index + 1][1][0]
                    uid = f"{tag}:{begin + anchor * SPACING}"
                    case = {"group": group}
                    result[uid] = case
                    deep = {slot for slot in run if depth[slot] >= 100}
                    if index == 0:
                        case["reason"] = "run continuity"
                    elif len(run) < 10 or not deep:
                        case["reason"] = "excursion length/depth"
                    elif first_slot - segment[0] < 12:
                        case["reason"] = "pre-dive history"
                    else:
                        mark_rows = [(t, length, line) for (kind, t, length), line in sorted_marks
                                     if kind == "BUZZ" and (t - begin) // SPACING in deep]
                        issue = begin + (anchor + 1) * SPACING
                        if (len(mark_rows) < 2 or len({t for t, _, _ in mark_rows}) < len(mark_rows)
                            or any(not length or length < 0 or t + length > issue for t, length, _ in mark_rows)
                            or any(kind == "RC" and (not length or length < 0) and t < issue - SPACING
                                   for (kind, t, length), _ in sorted_marks)):
                            case["reason"] = "audit support"
                            continue
                        left, right = min(deep), max(deep) + 1
                        presence = Counter((time - begin) // SPACING for time, _, _ in mark_rows)
                        occupied = [(begin + j * SPACING, begin + (j + 1) * SPACING) for j in deep]
                        expected = sum(Fraction(t - (begin + left * SPACING), (right - left) * SPACING)
                                       for t, _, _ in mark_rows) / len(mark_rows)
                        rc_intervals = [(t, min(issue, t + length)) for (kind, t, length), _ in sorted_marks
                                        if kind == "RC" and length and length > 0 and t < issue]
                        buzz_intervals = [(t, t + length) for t, length, _ in mark_rows]
                        features = [
                            float(depth[anchor]), float(depth[anchor] - depth[anchor - 3]), len(run),
                            float(max(depth[j] for j in run)), float(sum(depth[j] for j in run) / len(run)),
                            len(deep), right - left, anchor - right,
                            sum(depth[j] <= 10 for j in range(first_slot - 12, first_slot)),
                            anchor, len(mark_rows), occupied_time(buzz_intervals, occupied) / 1000,
                            occupied_time(rc_intervals, occupied) / 1000, float(expected),
                        ]
                        last = min(anchor + 12, segment[-1])
                        observed = last - anchor
                        known = sum(depth[j] <= 10 for j in range(anchor + 1, last + 1))
                        censor = None
                        if observed < 12:
                            next_utc = begin + (last + 1) * SPACING + origin
                            ended = next_utc >= stop or next_utc + SPACING > stop + 50
                            censor = ("end of coverage" if cutoff is None else "exposure/label cutoff") if ended else "gap"
                        case.update(reason="issued", features=features,
                                    buzz_rows=[line for _, _, line in mark_rows],
                                    count_agreement=all(count[j] == presence[j] for j in deep),
                                    observed=observed, known_shallow=known, lower=known,
                                    upper=known + 12 - observed, censor=censor)
    return result, excluded


def occupied_time(sounds, bins):
    if not sounds:
        return 0
    changes = defaultdict(lambda: [0, 0])
    for stream, intervals in enumerate((sounds, bins)):
        for start, end in intervals:
            if end > start:
                changes[start][stream] += 1
                changes[end][stream] -= 1
    active = [0, 0]
    previous = min(changes)
    answer = 0
    for time, (sound, deep) in sorted(changes.items()):
        if all(active):
            answer += time - previous
        active[0] += sound
        active[1] += deep
        previous = time
    return answer


def ridge(training, targets, width, costs):
    # Solve a penalized system including an explicit intercept by Cholesky factors.
    def average(values):
        return math.fsum(weight * value for weight, value in zip(costs, values))

    values = [r["features"][:width] for r in training]
    columns = list(zip(*values))
    center = [average(col) for col in columns]
    spread = [math.sqrt(average([(x - c)**2 for x in col])) if len(set(col)) > 1 else 0
              for c, col in zip(center, columns)]

    def design(row):
        return [1.0] + [(x - c) / s if s else 0 for x, c, s in zip(row["features"], center, spread)]

    x = [design(row) for row in training]
    y = [row["lower"] for row in training]
    cols = list(zip(*x))
    factor = [[0.0] * len(cols) for _ in cols]
    for i, a in enumerate(cols):
        for j, b in enumerate(cols[:i + 1]):
            v = average([p * q for p, q in zip(a, b)]) + 0.05 * (i == j and i > 0)
            v -= sum(factor[i][k] * factor[j][k] for k in range(j))
            factor[i][j] = math.sqrt(v) if i == j else v / factor[j][j]
    z = []
    for i, col in enumerate(cols):
        cross = average([a * b for a, b in zip(col, y)])
        z.append((cross - sum(a * b for a, b in zip(factor[i], z))) / factor[i][i])
    beta = [0.0] * len(z)
    for i in reversed(range(len(z))):
        beta[i] = (z[i] - sum(factor[j][i] * beta[j] for j in range(i + 1, len(z)))) / factor[i][i]
    return [max(0, min(12, sum(a * b for a, b in zip(design(row), beta)))) for row in targets], beta[-1]


def within(value, target):
    if not math.isclose(value, target, abs_tol=1e-8, rel_tol=1e-9):
        raise AssertionError(f"{value} != {target}")


def refit(rows, data, mode="group"):
    partitions = defaultdict(list)
    for uid, row in rows.items():
        if row["reason"] == "issued":
            key = row["group"][:4] if mode == "year" else row["group"]
            partitions[key].append((uid, row))
    output = defaultdict(list)
    for block, hold in sorted(partitions.items()):
        train = [row for key, entries in partitions.items() if key != block
                 for _, row in entries if row["censor"] is None]
        if not train:
            return None
        counts = Counter(row["group"] for row in train)
        weights = [Fraction(1, counts[r["group"]] * len(counts)) for r in train]
        first_y = next(y for y in range(13) if
                       sum(w for w, row in zip(weights, train) if row["lower"] <= y) >= Fraction(1, 2))
        targets = [row for _, row in hold]
        model_0, _ = ridge(train, targets, len(SHARED["FEATURES"]) - 1, list(map(float, weights)))
        model_1, slope = ridge(train, targets, len(SHARED["FEATURES"]), list(map(float, weights)))
        if data:
            within(slope, data["slopes"][block])
        for (uid, row), a, b in zip(hold, model_0, model_1):
            if data:
                scored = data["predictions"][uid]
                within(a, scored["rival"])
                within(b, scored["expanded"])
                assert first_y == scored["median"], uid
            bottom, top = row["lower"], row["upper"]
            # The absolute-error contrast is monotone, so the endpoints give its range.
            bound_start, bound_end = abs(bottom - a) - abs(bottom - b), abs(top - a) - abs(top - b)
            losses = None if row["censor"] else (abs(bottom - a), abs(bottom - b), abs(bottom - first_y))
            output[row["group"]].append((losses, min(bound_start, bound_end), max(bound_start, bound_end)))
    points = [list(zip(*(r[0] for r in group if r[0] is not None))) for group in output.values()]
    complete = [tuple(statistics.mean(loss) for loss in group) for group in points if group]
    x, y, m = (statistics.mean(col) for col in zip(*complete))
    low = statistics.mean(statistics.mean(r[1] for r in group) for group in output.values())
    high = statistics.mean(statistics.mean(r[2] for r in group) for group in output.values())
    return (x, y, m, x - y), (low, high)


def main():
    with tempfile.TemporaryDirectory() as scratch:
        details = Path(scratch) / "results.json"
        subprocess.check_output([sys.executable, "-I", "-B", str(SCORER), "--details", str(details)])
        official = json.loads(details.read_text(encoding="utf-8"))
    cases, excluded = reconstruct(SHARED["load_inputs"]())
    assert excluded == {row["tag"]: row["reason"] for row in official["tag_exclusions"]}
    expected = {case["case"]: case for case in official["cases"]}
    assert cases.keys() == expected.keys(), cases.keys() ^ expected.keys()
    for uid, row in cases.items():
        published = expected[uid]
        for key, value in row.items():
            if key == "features":
                for a, b in zip(value, published[key], strict=True):
                    within(a, b)
            else:
                assert value == published[key], (uid, key, value, published[key])
    if official["complete"]:
        official["predictions"] = {row["case"]: row for row in official["predictions"]}
        comparison, bounds = refit(cases, official)
        for value, key in zip(comparison, ("rival_error", "expanded_error", "median_error", "gain")):
            within(value, official["complete"][key])
        for value, key in zip(bounds, ("gain_low", "gain_high")):
            within(value, official["bounds"][key])
        for group, gain in official["omissions"].items():
            reduced = refit({uid: row for uid, row in cases.items() if row["group"] != group}, None)
            if gain is not None:
                within(gain, reduced[0][-1])
        strict = {uid: r for uid, r in cases.items() if r.get("count_agreement")}
        for pool, mode, name in ((cases, "year", "year"), (strict, "group", "count_agreement")):
            replay = refit(pool, None, mode)
            if official["sensitivity"][name]["metrics"] is not None:
                within(replay[0][-1], official["sensitivity"][name]["metrics"]["gain"])
        print(f'Independent MAE {comparison[0]:.6f} to {comparison[1]:.6f}; gain {comparison[-1]:+.6f}')
    print(f'Independent match on {len(cases)} candidates and {official["n_issued"]} issued forecasts')


if __name__ == "__main__":
    main()
