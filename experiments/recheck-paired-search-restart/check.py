"""Recount from source rows with scan joins and a least-squares fit."""
import argparse
from collections import defaultdict
import json
from math import fsum, isfinite
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import GROUPS, load_sources


def spans_by_union(raw, shift):
    # Walk boundaries in start order and reconstruct interval components.
    union = []
    members = []
    right = None
    for s in sorted(raw, key=lambda row: (row.start, row.end, row.first_row)):
        left, end = s.start + shift, s.end + shift
        if right is not None and left > right:
            union.append((members[0][0], right, members[0][2], max(members, key=lambda m: m[1])[2]))
            members = []
        members.append((left, end, s.first_row))
        right = max(m[1] for m in members)
    if members:
        union.append((members[0][0], right, members[0][2], max(members, key=lambda m: m[1])[2]))
    return union


def cue(marks, anchor):
    old = [r for r in marks if r[0] < anchor]
    if not old or not 0 <= anchor - old[-1][1] <= 60_000:
        return None
    last = old[-1]
    later = [r for r in marks if anchor <= r[0] < anchor + 60_000]
    if not later:
        return "continued", last, None
    next_mark = later[0]
    if 20_000 <= next_mark[0] - last[1] <= 120_000:
        return "restart", last, next_mark
    return None


def span_covered(rows, lower, upper):
    series = [r for r in rows if lower - 60_000 < r[1] <= upper]
    before = [r for r in series if r[1] <= lower]
    if not before or not series or upper - series[-1][1] >= 60_000:
        return False
    points = [r for r in series if r[1] >= before[-1][1]]
    return all(r[-1] for r in points) and all(
        59_999 <= newer[1] - older[1] <= 60_001 for older, newer in zip(points, points[1:])
    )


def past(rows, at, lower):
    old = [r for r in rows if r[1] <= at][-10:][::-1]
    if not old or at - old[0][1] >= 60_000:
        return None
    run = []
    for row in old:
        if (row[0] < lower or not row[-1] or not isfinite(row[2]) or row[2] < 100
                or (run and not 59_999 <= run[-1][1] - row[1] <= 60_001)):
            break
        run.append(row)
    if len(run) < 3:
        return None
    (latest, previous, older) = (r[2] for r in run[:3])
    return [latest, latest - previous, previous - older, len(run)], run


def reconstruct(source, shift):
    marks, depths, recorded_censors = source
    cases = {}
    for group, pair in GROUPS.items():
        clock = {pair[0]: 0, pair[1]: shift}
        acoustic = {tag: spans_by_union(marks[tag], clock[tag]) for tag in pair}
        rows = {tag: [(r.start + clock[tag], r.available + clock[tag], r.metres,
                       r.locator, r.exposure_known) for r in depths[tag]] for tag in pair}
        oldest = max(seq[0][0] for seq in rows.values()) + 180_000
        horizons = [seq[-1][1] for seq in rows.values()]
        horizons.extend(t + clock[tag] - 20_000 for tag in pair for t in recorded_censors[tag])
        ending = min(horizons)
        for a, b in (pair, pair[::-1]):
            for i, (_, t, depth, row_id, _) in enumerate(rows[b]):
                if not oldest <= t <= ending:
                    continue
                q = t - 80_000
                b_history = past(rows[b], t, oldest)
                a_history = past(rows[a], q, oldest)
                choice = cue(acoustic[a], q)
                if b_history is None or a_history is None or choice is None:
                    continue
                b_features, b_run = b_history
                a_features, a_run = a_history
                begin = min(b_run[2][1], a_run[2][1])
                if not all(span_covered(rows[tag], begin, t) for tag in pair):
                    continue
                earlier_b = [r for r in acoustic[b] if r[0] <= q]
                if not earlier_b:
                    active, age = 0, 120.0
                else:
                    b_start, b_end = earlier_b[-1][:2]
                    active, age = int(q < b_end), min(120.0, (q - b_start) / 1000)
                choice_name, last, first = choice
                h = b_features + [active, age]
                c = h + a_features + [(q - last[1]) / 1000, a_features[0] - b_features[0]]
                later = cue(acoustic[a], t + 100_000) if t + 160_000 < ending else None
                y, step, outcome_row = None, None, None
                if i + 1 < len(rows[b]) and t + 60_000 <= ending:
                    end, target, locator = rows[b][i + 1][1:4]
                    if 59_999 <= end - t <= 60_001 and isfinite(target) and all(
                        span_covered(rows[tag], t, end) for tag in pair
                    ):
                        step, y, outcome_row = target - depth, int(target > depth), locator
                case_key = (group, b, row_id)
                assert case_key not in cases
                cases[case_key] = {
                    "issue_ms": t, "a_depth_row": a_run[0][3], "b_outcome_row": outcome_row,
                    "a_previous_end_ms": last[1], "a_previous_end_row": last[3],
                    "a_restart_ms": first[0] if first else None, "a_restart_row": first[2] if first else None,
                    "sound": choice_name, "later": later[0] if later else None,
                    "h": h, "c": c, "y": y, "step": step,
                }
    return cases


def fitted_values(training, cases, feature):
    train = np.asarray([row[feature] for row in training])
    location = train.mean(axis=0)
    deviation = train.std(axis=0)
    deviation = np.where(deviation > 0, deviation, 1)
    features = (train - location) / deviation
    design = np.column_stack((np.ones(len(training)), features))
    penalty = np.column_stack((np.zeros(features.shape[1]), np.sqrt(10) * np.eye(features.shape[1])))
    coef, *_ = np.linalg.lstsq(np.vstack((design, penalty)),
                              np.r_[[row["y"] for row in training], np.zeros(features.shape[1])], rcond=None)
    test = np.asarray([row[feature] for row in cases])
    prediction = coef[0] + ((test - location) / deviation) @ coef[1:]
    return np.clip(prediction, .05, .95)


def recount(own, reported):
    by_group = defaultdict(list)
    for k, row in own.items():
        if row["y"] is not None:
            by_group[k[0]].append((k, row))
    max_error = 0.0
    before_after = {}
    for group, cases in by_group.items():
        training = [row for tag, entries in by_group.items() if tag not in ("241", group) for _, row in entries]
        if not training:
            assert all("p" not in reported[k] for k, _ in cases)
            continue
        evaluate = [row for _, row in cases]
        h = fitted_values(training, evaluate, "h")
        c = fitted_values(training, evaluate, "c")
        gains = defaultdict(list)
        for i, (k, row) in enumerate(cases):
            delta = np.sign(row["c"][7])
            expected = {"H": h[i], "C": c[i], "persistence": .5 + .25 * np.sign(row["h"][1])}
            for name, coefficient in (("F", delta * (row["sound"] == "restart")), ("U", delta),
                                      ("mirror", -delta * (row["sound"] == "restart"))):
                expected[name] = 1 / (1 + (1 / c[i] - 1) * 2 ** (-coefficient))
            if row["later"] is not None:
                coefficient = delta * (row["later"] == "restart")
                expected["future"] = 1 / (1 + (1 / c[i] - 1) * 2 ** (-coefficient))
            observed = reported[k]
            assert observed["training"] == len(training)
            assert delta == observed["direction"] and expected.keys() == observed["p"].keys()
            max_error = max(max_error, max(abs(expected[m] - observed["p"][m]) for m in expected))
            for name, p in expected.items():
                assert abs((p - row["y"]) ** 2 - observed["losses"][name]) < 1e-11
            gains[k[1]].append((c[i] - row["y"]) ** 2 - (expected["F"] - row["y"]) ** 2)
        before_after[group] = fsum(fsum(x) / len(x) for x in gains.values()) / len(gains)
    return max_error, before_after


def index_issues(issues, shift):
    rows = {}
    for row in issues:
        key = (row["group"], row["b"], row["issue_row"])
        if key in rows:
            raise ValueError(f"Duplicate issue at shift {shift} ms: {key}")
        rows[key] = row
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pressure", type=Path)
    parser.add_argument("cases", type=Path)
    args = parser.parse_args()
    source = load_sources(args.pressure)
    evidence = json.loads(args.cases.read_text(encoding="utf-8"))
    for shift in (0, -20_000, 20_000):
        rows = index_issues(evidence["issues"][str(shift)], shift)
        own = reconstruct(source, shift)
        assert rows.keys() == own.keys(), (shift, len(rows), len(own))
        for key, entry in own.items():
            for field, value in entry.items():
                assert rows[key][field] == value, (shift, key, field, rows[key][field], value)
        difference, gains = recount(own, rows)
        assert difference < 1e-11
        for group, value in gains.items():
            reported = evidence["results"][group]["shifts"][str(shift)]["gain_all"]
            assert abs(value - reported) < 1e-11
        print(f"independent shift {shift // 1000:+d}s: {len(own)} issues, max forecast error {difference:.2g}")


if __name__ == "__main__":
    main()
