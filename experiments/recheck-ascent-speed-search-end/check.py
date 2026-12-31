"""Independent row enumeration and Newton fit for the terminal-search plan."""
from bisect import bisect_left, bisect_right
from collections import Counter
import csv
import json
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score
import numpy as np
from scipy.special import expit


def native_windows(tag, native, rate, attached, detached):
    last = int((len(native) - 1) / rate)
    depth = np.full(last + 1, np.nan)
    for second in range(attached + 1, min(last + 1, detached)):
        if any(first - 1 <= second and second - 1 <= end + 1
               for first, end in score.s06.FAULTS.get(tag, ())):
            continue
        first = int((second - 1) * rate) + 1
        end = int(second * rate) + 1
        values = native[first:end].tolist()
        if all(np.isfinite(values)):
            depth[second] = median(values)
    return score.Pressure(native, rate, attached, detached, depth)


def regular_runs(clicks):
    if not clicks:
        return []
    runs = []
    start = 0
    for pos in range(1, len(clicks)):
        if not .2 <= clicks[pos] - clicks[pos - 1] <= 2:
            if pos - start >= 6:
                runs.append((start, pos - 1))
            start = pos
    if len(clicks) - start >= 6:
        runs.append((start, len(clicks) - 1))
    return runs


def enumerate_depth_dive(z):
    start = None
    for index, depth in enumerate(z):
        if depth >= 20:
            if start is None:
                start = index
        elif start is not None:
            yield start, index
            start = None
    if start is not None:
        yield start, len(z)


def enumerate_cases(tag, pressure, times, original, mode):
    z = pressure.seconds.tolist()
    all_clicks = times.tolist()
    cases, counts = [], Counter()
    previous = []
    for low, high in enumerate_depth_dive(z):
        if max(z[low:high]) < 250:
            continue
        counts["deep_dives"] += 1
        pressure_complete = (low >= 15 and high + 15 <= len(z)
                             and all(v < 20 for v in z[low - 15:low] + z[high:high + 15]))
        counts["no_shallow_bracket"] += int(not pressure_complete)
        audio_complete = bool(len(original) and original[0] <= low and high <= original[-1])
        counts["no_catalogue_bracket"] += int(not audio_complete)
        c = all_clicks[bisect_left(all_clicks, low):bisect_left(all_clicks, high)]
        endpoints = regular_runs(c)
        if endpoints:
            first_index, last_index = endpoints[0][0], endpoints[-1][1]
            last = c[last_index]
            long_gap = any(c[k] - c[k - 1] >= 120 for k in range(first_index + 1, last_index + 1))
        else:
            last, long_gap = None, False
        counts["no_regular_endpoint"] += int(last is None)
        counts["dives_with_long_gap"] += int(long_gap)
        deepest = 0
        for t in range(low, high):
            deepest = max(deepest, z[t])
            if t % 60 or t - low < 80 or deepest < 250 or z[t] < 100:
                continue
            fast = (z[t - 20] - z[t]) / 20
            slow = (z[t - 60] - z[t - 20]) / 40
            if fast < .35 or slow < .20:
                continue
            counts["movement_candidates"] += 1
            end = bisect_right(c, t)
            past_endpoints = regular_runs(c[:end])
            if not past_endpoints or c[past_endpoints[-1][1]] < t - 2:
                counts["no_causal_train"] += 1
                continue
            left = bisect_right(c, t - 60, 0, end)
            regular = []
            for j in range(left + 1, end):
                gap = c[j] - c[j - 1]
                if .2 <= gap <= 2:
                    regular.append(gap)
            if len(regular) < 5:
                counts["not_enough_recent_gaps"] += 1
                continue
            checks = ((not pressure_complete, "no_shallow_bracket"),
                      (not audio_complete, "no_catalogue_bracket"),
                      (last is None, "no_regular_endpoint"),
                      (t + 60 >= pressure.off or t + 60 >= len(z), "right_censored"),
                      (last is not None and last < t, "endpoint_already_passed"),
                      (mode == "no_long_gap" and long_gap, "long_gap_sensitivity"))
            flag = next((name for condition, name in checks if condition), "eligible")
            row = score.Case(tag, low, high, t, last, flag)
            cases.append(row)
            if flag != "eligible":
                counts["issue_" + flag] += 1
                continue
            row.target = int(last < t + 60)
            age = t - c[past_endpoints[0][0]]
            row.features = (z[t], z[t]**2, deepest, age, age**2,
                            (t - low) / 60, (t - pressure.on) / 60, fast, slow, end - left,
                            end - bisect_right(c, t - 10, 0, end), median(regular), t - c[end - 1],
                            median(previous) if previous else 0., int(not previous))
            row.cue = (z[t - 10] - z[t]) / 10 - (z[t - 20] - z[t - 10]) / 10
            row.earlier = (z[t - 70] - z[t - 60]) / 10 - (z[t - 80] - z[t - 70]) / 10
        if pressure_complete and audio_complete and endpoints:
            previous.append(last - c[endpoints[0][0]])
    return cases, {key: count for key, count in counts.items() if count}


def solve(x, y, w):
    pen = np.eye(x.shape[1]) * .01
    pen[0, 0] = 0.
    b = np.zeros(x.shape[1])
    for _ in range(100):
        p = expit(x @ b)
        gradient = x.T @ (w * (p - y)) + pen @ b
        if np.linalg.norm(gradient, np.inf) < 1e-11:
            return b
        curvature = x.T @ (x * (w * p * (1 - p))[:, None]) + pen
        step = np.linalg.solve(curvature, gradient)
        current = np.dot(w, np.logaddexp(0., x @ b) - y * (x @ b)) + .5 * b @ pen @ b
        for power in range(24):
            trial = b - step * 2.**-power
            eta = x @ trial
            target = np.dot(w, np.logaddexp(0., eta) - y * eta) + .5 * trial @ pen @ trial
            if target <= current + 1e-15:
                b = trial
                break
        else:
            break
    if np.linalg.norm(x.T @ (w * (expit(x @ b) - y)) + pen @ b, np.inf) > 1e-6:
        raise RuntimeError("Newton fit did not converge")
    return b


def synthetic():
    known = np.r_[0., np.arange(35, 130, .75), 142., 320.]
    delayed = np.r_[0., np.arange(35, 205, .75), 230., 320.]
    z = np.array([0. if t < 20 or t >= 300 else 450. - t for t in range(350)])
    curve = z.copy()
    curve[110] += 10.
    rr = {}
    for name, depth, clicks in (("urgent", curve, known), ("later", z, delayed),
                                ("censored", z[:-50], known)):
        cut = depth[:-50] if name == "censored" else depth
        p = score.Pressure(cut, 1, 0, len(cut), cut)
        r1, _ = score.slices_for_tag(score.TAGS[0], p, clicks, clicks, "primary")
        r2, _ = enumerate_cases(score.TAGS[0], p, clicks, clicks, "primary")
        key = lambda r: (r.t, r.endpoint, r.reason, r.target, r.features)
        assert list(map(key, r1)) == list(map(key, r2)), name
        rr[name] = next(r for r in r1 if r.t == 120)
    urgent, later, censored = rr["urgent"], rr["later"], rr["censored"]
    assert urgent.target == 1 and later.target == 0 and urgent.endpoint < 142.
    assert urgent.features == later.features and urgent.cue > later.cue
    assert censored.reason == "no_shallow_bracket" and censored.target is None
    train = [urgent, later]
    base, _ = score.model(train, train, None, solve)
    added, _ = score.model(train, train, "cue", solve)
    assert base[0] == base[1] and added[0] > added[1]
    urgent.cue = later.cue
    equal, _ = score.model(train, train, "cue", solve)
    np.testing.assert_allclose(equal, base, atol=1e-10)
    print("Synthetic alignment, agreement and censoring checks passed")


def compare(path, cases, scored):
    with path.open(encoding="utf-8", newline="") as handle:
        expected = {(r["mode"], r["tag"], int(r["issue"])): r for r in csv.DictReader(handle)}
    error = 0.
    observed = 0
    for mode, records in cases.items():
        count = len(scored[mode][0]["groups"])
        scored_rows = {(r.tag, r.t): (w, w / count, *ps) for r, w, ps in scored[mode][1]}
        for r in records:
            key = mode, r.tag, r.t
            rec = expected.pop(key)
            assert (int(rec["start"]), int(rec["stop"]), rec["reason"]) == (r.start, r.stop, r.reason), key
            assert (float(rec["endpoint"]) if rec["endpoint"] else None) == r.endpoint, key
            assert rec["target"] == (str(r.target) if r.target is not None else ""), key
            np.testing.assert_allclose(json.loads(rec["features_in_plan_order"]), r.features, atol=1e-10, rtol=0,
                                       err_msg=str(key))
            if r.cue is not None:
                np.testing.assert_allclose((float(rec["cue"]), float(rec["earlier"])), (r.cue, r.earlier),
                                           atol=1e-10, rtol=0, err_msg=str(key))
            fields = ("group_weight", "pooled_weight", "rival", "recent", "earlier_forecast")
            if rec["pooled_weight"]:
                values = scored_rows.pop((r.tag, r.t))
                diff = max(abs(float(rec[name]) - value) for name, value in zip(fields, values))
                error = max(error, diff)
            observed += 1
        assert not scored_rows
    assert not expected
    assert error < 1e-6, error
    print(f"Independent recount matches {observed} releases; max weight/probability error {error:.3g}")


def main():
    args = score.arguments()
    synthetic()
    result, cases, scored = score.evaluate(score.catalogue(args.clicks),
                                          score.pressures(args.sensors, native_windows),
                                          enumerate_cases, solve)
    score.brief(result)
    if args.cases:
        compare(args.cases, cases, scored)
    if args.json:
        args.json.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
