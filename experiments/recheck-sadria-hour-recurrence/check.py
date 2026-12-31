"""Replay T-5269 from the four pinned private SADRIA inputs."""
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from datetime import date
from hashlib import sha256
import io
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize
from scipy.special import expit

INPUTS = {
    1: ("6e110349f0a0ce8eca73e4308e66727e64bc61897ef103efc47e24e39901d103",
        "baa922d0a2e4a2f7c0047c0819b048bd616569119664a9595ee8e3cf0985810a",
        date(2018, 10, 19), date(2019, 5, 5), (1396087, 51540, 51498, 42)),
    2: ("e3ad2577a39c042d3c12631f96d3029937bd0582cdc97acac6064afd6ce8b4ac",
        "0b924a4d4e5eb0cc1315e0750e29dd619952f96d9578b4dd22a9630d85ab995e",
        date(2019, 6, 6), date(2019, 12, 23), (1908268, 36665, 36422, 98)),
}
PANELS = (("main", 2, False), ("strict_labels", 2, True),
          ("quarters", 4, False), ("hour", 1, False))
METRICS = ("U", "R", "G", "A", "D", "beaked_own")


def checked(path, digest):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"Input digest mismatch: {path.name}")
    return raw


def load(root, period):
    annot_sha, mtt_sha, start, stop, expected = INPUTS[period]
    annotation = loadmat(io.BytesIO(checked(root / f"annot{period:02}.mat", annot_sha)))
    marks = annotation[f"ADRIA_JD_{period:02}_annot"]
    mtt = np.sort(np.frombuffer(checked(root / f"raw{period:02}.f64", mtt_sha), dtype="<f8"))
    if (not np.isfinite(mtt).all() or not np.all(mtt[1:] > mtt[:-1])
            or not np.isfinite(marks).all() or set(marks[:, 1]) != {1, 3}):
        raise ValueError(f"Invalid SADRIA marks in period {period}")
    times, inverse, counts = np.unique(marks[:, 0], return_inverse=True, return_counts=True)
    indices = np.searchsorted(mtt, times)
    if (counts.max() > 2 or np.any(indices == mtt.size)
            or not np.array_equal(mtt[indices], times)
            or np.intersect1d(times + 1, mtt).size):
        raise ValueError(f"Unexpected annotation join in period {period}")
    codes = np.zeros(len(times), dtype=np.int8)
    np.add.at(codes, inverse, marks[:, 1].astype(np.int8))
    if (len(mtt), len(marks), len(times), int(np.sum(codes == 4))) != expected:
        raise ValueError(f"Unexpected input counts in period {period}")
    is_unannotated = np.ones(len(mtt), dtype=bool)
    is_unannotated[indices] = False
    days = np.arange(start.toordinal() + 366, stop.toordinal() + 366)
    return days, mtt[is_unannotated], times, counts, codes, marks


def bin_counts(times, days, bins):
    edges = np.r_[(days[:, None] + np.arange(bins) / bins).ravel(), days[-1] + 1]
    return np.diff(np.searchsorted(times, edges)).reshape(-1, bins)


def hour_table(data, quarters, strict):
    days, background, times, counts, codes, _ = data
    background_bins = bin_counts(background, days, 24 * quarters).reshape(-1, 24, quarters)
    label_times = (
        times[(codes == 1) | ((not strict) & (codes == 2))],
        times[(codes == 3) | ((not strict) & (codes == 6))],
    )
    return (np.all(background_bins > 0, axis=2),
            background_bins.sum(axis=2),
            *(bin_counts(values, days, 24) > 0 for values in label_times))


def independent_bins(data, quarters, strict, actual):
    days, background, _, _, _, marks = data
    backgrounds = background.tolist()
    votes = defaultdict(list)
    for time, label in marks:
        votes[time].append(int(label))
    sperm = sorted(time for time, labels in votes.items() if labels == [1] or (not strict and labels == [1, 1]))
    beaked = sorted(time for time, labels in votes.items()
                    if labels == [3] or (not strict and labels == [3, 3]))
    operation, volume, sperm_hour, beaked_hour = actual
    for i, day in enumerate(days.tolist()):
        for hour in range(24):
            edges = [day + (hour * quarters + k) / (24 * quarters)
                     for k in range(quarters + 1)]
            positions = [bisect_left(backgrounds, bound) for bound in edges]
            # The half-hour and hour formulas have the same hour endpoints.
            seen_sperm = bisect_left(sperm, edges[-1]) > bisect_left(sperm, edges[0])
            seen_beaked = bisect_left(beaked, edges[-1]) > bisect_left(beaked, edges[0])
            if (bool(operation[i, hour]), int(volume[i, hour]),
                    bool(sperm_hour[i, hour]), bool(beaked_hour[i, hour])) != (
                    all(a < b for a, b in zip(positions, positions[1:])),
                    positions[-1] - positions[0], seen_sperm, seen_beaked):
                raise AssertionError(f"Independent hour check failed at {day}, {hour}")


def design(hours, volumes):
    angle = 2 * np.pi * hours / 24
    return np.column_stack((np.ones(len(hours)), np.sin(angle), np.cos(angle),
                            np.log1p(volumes) / np.log(1001)))


def learn(x, y):
    pseudo = np.zeros((2, x.shape[1]))
    pseudo[:, 0] = 1
    x = np.concatenate((x, pseudo))
    y = np.r_[y, 0, 1]

    def objective(coef):
        z = x @ coef
        ridge = coef.copy()
        ridge[0] = 0
        loss = np.sum(np.logaddexp(0, z) - y * z) + 0.5 * (ridge @ ridge)
        gradient = x.T @ (expit(z) - y) + ridge
        return loss, gradient

    fit = minimize(objective, np.zeros(x.shape[1]), jac=True, method="BFGS",
                   options={"gtol": 1e-7})
    if np.max(np.abs(objective(fit.x)[1])) >= 0.0001:
        raise RuntimeError(f"Regression gradient failed tolerance: {fit.message}")
    return fit.x


def issue(train_x, train_y, test_x):
    return expit(test_x @ learn(train_x, train_y))


def prior_designs(common, sperm, beaked):
    return (
        common, np.column_stack((common, sperm)), np.column_stack((common, beaked)),
        np.column_stack((common, sperm, beaked)),
    )


def monday(day):
    return day - (day - 367) % 7


def iso(day):
    return date.fromordinal(int(day) - 366).isoformat()


def forecast_period(period, days, table):
    covered, background, sperm, beaked = table
    day_index = np.repeat(np.arange(len(days)), 23)
    hour = np.tile(np.arange(1, 24), len(days))
    day = days[day_index]
    group = monday(day)
    prior_ok = covered[day_index, hour - 1]
    later_ok = covered[day_index, hour]
    decoy_ok = (day_index > 0) & covered[day_index - 1, hour - 1]
    count = background[day_index, hour - 1]
    s = sperm[day_index, hour - 1]
    b = beaked[day_index, hour - 1]
    old_b = beaked[day_index - 1, hour - 1]
    target = sperm[day_index, hour]
    beaked_target = beaked[day_index, hour]
    common = design(hour, count)
    base, own, other, both = prior_designs(common, s, b)
    shifted = np.column_stack((common, s, old_b))
    probability = np.full((len(day), 8), np.nan)
    status = np.where(prior_ok, "training_unavailable", "prior_unwitnessed")
    for cut in np.unique(group):
        if cut - days[0] < 4:
            continue
        training = (day >= cut - 56) & (day < cut) & prior_ok & later_ok
        if not training.any():
            continue
        issued = (group == cut) & prior_ok
        status[issued] = np.where(later_ok[issued], "verified", "followup_unwitnessed")

        for col, x in enumerate((base, own, other, both)):
            probability[issued, col] = issue(x[training], target[training], x[issued])
        for col, x in ((6, base), (7, other)):
            probability[issued, col] = issue(x[training], beaked_target[training], x[issued])

        placebo_train = training & decoy_ok
        placebo_issue = issued & decoy_ok
        if placebo_train.any():
            for col, x in ((4, both), (5, shifted)):
                probability[placebo_issue, col] = issue(
                    x[placebo_train], target[placebo_train], x[placebo_issue]
                )

    return [
        {"period": period, "date": iso(d), "week": iso(g), "hour": int(h),
         "status": str(state), "background": int(n), "prior_sperm": int(ps),
         "prior_beaked": int(pb), "displaced_beaked": int(db) if ok else "",
         "sperm": int(ys) if state == "verified" else "",
         "beaked": int(yb) if state == "verified" else "",
         **{name: "" if np.isnan(p) else float(p) for name, p in zip(
             ("common", "own", "other", "both", "actual_matched", "displaced",
              "beaked_common", "beaked_prior"), probs)}}
        for d, g, h, n, state, ps, pb, db, ok, ys, yb, probs in zip(
            day, group, hour, count, status, s, b, old_b, decoy_ok, target,
            beaked_target, probability)
    ]


def case_values(row):
    y = row["sperm"]
    if y == "":
        return {}
    c, s, b, both = ((row[name] - y) ** 2 for name in ("common", "own", "other", "both"))
    u, r = c - s, b - both
    values = {"U": u, "R": r, "G": s - both, "A": u - r}
    if row["actual_matched"] != "":
        values["D"] = (row["displaced"] - y) ** 2 - (row["actual_matched"] - y) ** 2
    yb = row["beaked"]
    values["beaked_own"] = (row["beaked_common"] - yb) ** 2 - (row["beaked_prior"] - yb) ** 2
    return values


def panel_support(rows, metric):
    groups = defaultdict(set)
    levels = defaultdict(set)
    level_weeks = defaultdict(set)
    fields = {"U": ("prior_sperm",), "R": ("prior_sperm", "prior_beaked"),
              "G": ("prior_beaked",), "A": ("prior_sperm", "prior_beaked"),
              "D": ("prior_beaked", "displaced_beaked"), "beaked_own": ("prior_beaked",)}
    target = "beaked" if metric == "beaked_own" else "sperm"
    for row in rows:
        key = row["period"], row["week"]
        groups[key].add(row[target])
        for field in fields[metric]:
            levels[field].add(row[field])
            level_weeks[field, row[field]].add(key)
    mixed = Counter(period for (period, _), outcomes in groups.items() if outcomes == {0, 1})
    enough = sum(mixed.values()) >= 6 and all(mixed[p] >= 2 for p in INPUTS)
    support = enough and all(len(levels[field]) == 2 for field in fields[metric])
    return mixed, support, {f"{field}={value}": len(weeks)
                            for (field, value), weeks in sorted(level_weeks.items())}


def contrast(rows, metric, values):
    record = [(row, value[metric]) for row, value in zip(rows, values) if metric in value]
    selected = [row for row, _ in record]
    mixed, supported, levels = panel_support(selected, metric)
    if not selected:
        return {"n": 0, "mixed": mixed, "supported": False}
    by_week = defaultdict(list)
    positive = Counter()
    target = "beaked" if metric == "beaked_own" else "sperm"
    for row, value in record:
        key = row["period"], row["week"]
        by_week[key].append(value)
        positive[key] += row[target]
    means = {key: float(np.mean(values)) for key, values in sorted(by_week.items())}
    total = sum(means.values())
    mean = total / len(means)
    rng = np.random.default_rng(32)
    draws = np.zeros(20_000)
    by_period = {}
    for period in INPUTS:
        v = np.array([value for (p, _), value in means.items() if p == period])
        by_period[period] = float(v.mean()) if v.size else float("nan")
        if v.size:
            draws += rng.choice(v, size=(len(draws), v.size)).sum(axis=1)
    lo, hi = np.percentile(draws / len(means), (2.5, 97.5), method="linear")
    leave = {key: (total - value) / (len(means) - 1) for key, value in means.items()
             if len(means) > 1}
    dominant = min(means, key=lambda key: (-positive[key], key[1], key[0]))
    return {"n": len(selected), "positive": sum(positive.values()), "weeks": len(means),
            "mixed": mixed, "supported": supported, "levels": levels, "mean": mean, "lo": lo, "hi": hi,
            "period": by_period, "omit": leave, "dominant": dominant,
            "drop_dominant": leave.get(dominant, float("nan"))}


def independent_loss(rows, metric, result):
    """Recount each loss contrast from persisted forecast probabilities."""
    pairs = {"U": (("common", "own", 1),), "R": (("other", "both", 1),),
             "G": (("own", "both", 1),), "A": (("common", "own", 1), ("other", "both", -1)),
             "D": (("displaced", "actual_matched", 1),),
             "beaked_own": (("beaked_common", "beaked_prior", 1),)}
    scored = defaultdict(list)
    for row in rows:
        y = row["beaked" if metric == "beaked_own" else "sperm"]
        if y == "" or any(row[name] == "" for a, b, _ in pairs[metric] for name in (a, b)):
            continue
        target = float(y)
        # Difference of squares, evaluated through a separate arithmetic path.
        value = sum(sign * (float(row[a]) - float(row[b]))
                    * (float(row[a]) + float(row[b]) - 2 * target)
                    for a, b, sign in pairs[metric])
        scored[row["period"], row["week"]].append(value)
    n = sum(map(len, scored.values()))
    if n != result["n"]:
        raise AssertionError(f"Independent sample mismatch for {metric}")
    if n:
        independently = sum(sum(v) / len(v) for v in scored.values()) / len(scored)
        np.testing.assert_allclose(independently, result["mean"], atol=1e-13, rtol=0)


def synthesize():
    days = np.arange(737000, 737000 + 56)
    rng = np.random.default_rng(210)
    beaked = rng.random((len(days), 24)) < 0.45
    innovation = rng.random(beaked.shape)
    covered = np.ones(beaked.shape, dtype=bool)
    volume = np.full(beaked.shape, 12)
    result = []
    for shared in (True, False):
        sperm = np.zeros(beaked.shape, dtype=bool)
        for h in range(1, 24):
            prior = beaked[:, h - 1] if shared else sperm[:, h - 1]
            sperm[:, h] = innovation[:, h] < np.where(prior, 0.93, 0.07)
        table = covered, volume, sperm, beaked
        rows = forecast_period(1, days, table)
        values = [case_values(row) for row in rows]
        losses = {k: float(np.mean([v[k] for v in values if k in v])) for k in ("R", "G", "D")}
        result.append(losses)
        cutoff = int(days[len(days) // 2])
        mutated = sperm.copy()
        mutated[days >= cutoff] = ~mutated[days >= cutoff]
        altered = forecast_period(1, days, (covered, volume, mutated, beaked))
        for a, b in zip(rows, altered):
            if a["date"] < iso(cutoff):
                assert all(a[k] == b[k] for k in ("common", "own", "other", "both"))
        boundary_row = next(i for i, row in enumerate(rows)
                            if row["date"] == iso(cutoff) and row["hour"] == 1)
        mutated = sperm.copy()
        day_index = int(np.where(days == cutoff)[0][0])
        mutated[day_index, 1:] = ~mutated[day_index, 1:]
        altered = forecast_period(1, days, (covered, volume, mutated, beaked))
        assert all(rows[boundary_row][k] == altered[boundary_row][k]
                   for k in ("common", "own", "other", "both"))
    assert result[0]["G"] > 0.1 and result[0]["D"] > 0.1 and abs(result[0]["R"]) < 0.02
    assert result[1]["R"] > 0.1 and abs(result[1]["G"]) < 0.02 and abs(result[1]["D"]) < 0.02
    print("Synthetic shared state, species recurrence and cutoff checks passed")


def write_cases(path, rows):
    n = Counter((row["period"], row["week"]) for row in rows if row["sperm"] != "")
    match = Counter((row["period"], row["week"]) for row in rows
                    if row["sperm"] != "" and row["actual_matched"] != "")
    for row in rows:
        key = row["period"], row["week"]
        row["weight"] = 1 / (len(n) * n[key]) if row["sperm"] != "" else ""
        row["matched_weight"] = (1 / (len(match) * match[key])
                                 if row["sperm"] != "" and row["actual_matched"] != "" else "")
        row["miss_at_half"] = (int((row["both"] >= 0.5) != bool(row["sperm"]))
                               if row["sperm"] != "" else "")
    with path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def run(root):
    data = {p: load(root, p) for p in INPUTS}
    summaries = {}
    for panel, bins, strict in PANELS:
        rows = []
        for period, source in data.items():
            table = hour_table(source, bins, strict)
            independent_bins(source, bins, strict, table)
            rows.extend(forecast_period(period, source[0], table))
        path = root / f"sadria-{panel}-cases.csv"
        write_cases(path, rows)
        with path.open(encoding="utf-8", newline="") as file:
            persisted = list(csv.DictReader(file))
        values = [case_values(row) for row in rows]
        omissions = []
        summary = summaries[panel] = {}
        for p in INPUTS:
            subset = [r for r in rows if r["period"] == p]
            status = Counter(r["status"] for r in subset)
            positive = sum(r["sperm"] == 1 for r in subset)
            missed = sum(r["sperm"] == 1 and r["both"] < 0.5 for r in subset)
            false_alarm = sum(r["sperm"] == 0 and r["both"] >= 0.5 for r in subset)
            print(f"{panel} P{p:02}: verified={status['verified']} positive={positive} "
                  f"prior-unwitnessed={status['prior_unwitnessed']} "
                  f"followup-unwitnessed={status['followup_unwitnessed']} "
                  f"no-training={status['training_unavailable']} missed={missed} "
                  f"false-alarm={false_alarm}")
        for metric in METRICS:
            stats = summary[metric] = contrast(rows, metric, values)
            independent_loss(persisted, metric, stats)
            if not stats["n"]:
                print(f"{panel} {metric}: no cases")
                continue
            omissions.extend((metric, p, week, gain) for (p, week), gain in stats["omit"].items())
            by_period = ", ".join(f"P{p:02}={v:+.6f}" for p, v in stats["period"].items())
            print(f"{panel} {metric}: n={stats['n']} positive={stats['positive']} weeks={stats['weeks']} "
                  f"mixed={stats['mixed'][1]}+{stats['mixed'][2]} supported={stats['supported']} "
                  f"gain={stats['mean']:+.6f} [{stats['lo']:+.6f}, {stats['hi']:+.6f}] "
                  f"{by_period} dominant={stats['dominant'][1]} "
                  f"drop={stats['drop_dominant']:+.6f} "
                  f"least-omission={min(stats['omit'].values(), default=float('nan')):+.6f}")
            print(f"{panel} {metric} history-level weeks: {stats['levels']}")
        with (root / f"sadria-{panel}-omissions.csv").open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(("contrast", "period_omitted", "week_omitted", "gain"))
            writer.writerows(omissions)
    print("Independent scalar binning and CSV loss recount matched")
    return summaries


def passes(stats, interval):
    return (stats["supported"] and bool(stats["omit"])
            and min(stats["omit"].values()) > 0 and all(v > 0 for v in stats["period"].values())
            and (not interval or stats["lo"] > 0))


def verdict(summaries, metrics):
    if any(not summaries[panel][key]["supported"]
           for panel in ("main", "strict_labels", "quarters") for key in metrics):
        return "inconclusive (support)"
    if all(passes(summaries[panel][key], panel == "main")
           for panel in ("main", "strict_labels", "quarters") for key in metrics):
        return "supported"
    return "inconclusive (direction or uncertainty)"


if __name__ == "__main__":
    synthesize()
    if sys.argv[1:] != ["--synthetic"]:
        if len(sys.argv) != 2:
            raise SystemExit("usage: check.py CACHE or check.py --synthetic")
        summaries = run(Path(sys.argv[1]))
        print("Own recurrence:", verdict(summaries, ("R",)))
        print("Shared observation proxy:", verdict(summaries, ("G", "A", "D")))
