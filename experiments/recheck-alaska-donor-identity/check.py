"""Run the frozen donor-identity forecasts on two Alaska catalogue campaigns."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime, timedelta
import hashlib
from pathlib import Path
import random
import subprocess

import numpy as np

PIN = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
HASHES = {
    "CB-1": "7152171596c71d8098223eaa0bffe6630e6d37d960de46893c3d7e0bd3917ad1",
    "CB-2": "2d8eeb52cee7fb611eaa9555b8c6d49457f102942b496481fc3e1ef8e473312c",
    "PT": "ebd601ffd8876d53809177e9195e1a8d8b0c56aa5d0c20ede0b763f47cc7a17b",
    "AB": "c3a9c54efd5d245a52a722f373c3163ead99b30223da94b7cfa672c06ad747af",
    "QN": "b5733f0700bf627bec0e80d5afa1d1c3a69deee92f487559997a827548791e16",
}
CAMPAIGNS = (
    ("PT", datetime(2013, 9, 12), datetime(2014, 3, 21)),
    ("AB", datetime(2017, 4, 30), datetime(2017, 9, 15)),
)
HOUR = timedelta(hours=1)
WIDTHS = (9, 12, 15)
MODEL_NAMES = ("local", "pooled", "identity")


def read_archive():
    archive = defaultdict(lambda: defaultdict(list))
    for label, expected in HASHES.items():
        data = subprocess.check_output([
            "git", "show", f"{PIN}:experiments/killer-whale-visits/hourly/{label}.csv",
        ])
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f"Incorrect Git input for {label}")
        station = archive[label.split("-")[0]]
        for row in csv.DictReader(data.decode("utf-8").splitlines()):
            stamp = datetime.strptime(row["tbin"], "%m/%d/%Y %H:%M")
            station[stamp].append(row)
    return archive


def required_label(archive, site, stamp, label):
    values = archive[site].get(stamp, ())
    if len(values) != 1:
        return None, f"{label}_{'duplicate' if values else 'missing'}"
    row = values[0]
    if (int(row["Effort_Bin"]), int(row["Effort_Sec"])) != (12, 3600):
        return None, f"{label}_effort"
    bins = int(row["Count_Bin"])
    if not 0 <= bins <= 12:
        raise ValueError(f"Count_Bin out of range at {site} {stamp}")
    return int(bins > 0), None


def roster(archive, other, start, stop):
    eligible, excluded = [], []
    for offset in range((stop - start) // HOUR):
        issue = start + offset * HOUR
        if offset < 3:
            excluded.append((issue, "pre_campaign_history"))
            continue
        outcome, reason = required_label(archive, "QN", issue, "QN0")
        reasons = [reason] if reason else []
        history = {}
        for site in ("QN", "CB", other):
            marks = []
            for lag in (1, 2, 3):
                mark, reason = required_label(archive, site, issue - lag * HOUR, f"{site}{lag}")
                if reason:
                    reasons.append(reason)
                marks.append(mark)
            history[site] = marks
        if reasons:
            excluded.append((issue, ";".join(reasons)))
        elif history["QN"][0]:
            excluded.append((issue, "QN1_positive"))
        else:
            eligible.append((issue, outcome, history))
    return eligible, excluded


def donor_rates(training, other):
    seen = {site: {} for site in ("CB", other)}
    for issue, _, labels in training:
        for site in seen:
            for lag, mark in enumerate(labels[site], 1):
                seen[site][issue - lag * HOUR] = mark
    rates = {}
    for site, observations in seen.items():
        bins = [[], [], [], []]
        for stamp, value in observations.items():
            bins[stamp.hour // 6].append(value)
        rates[site] = [float(np.clip((sum(cell) + 0.5) / (len(cell) + 1), 0.05, 0.95))
                       for cell in bins]
    return rates


def feature_matrix(rows, other, rates):
    all_features = []
    for issue, _, labels in rows:
        clock = issue.hour * (2 * np.pi / 24)
        season = (issue.timetuple().tm_yday - 1) * (2 * np.pi / 365.2425)
        features = [1, np.sin(clock), np.cos(clock), np.sin(season), np.cos(season),
                    *labels["QN"][1:]]
        donor_features = []
        for site in ("CB", other):
            typical = [rates[site][(issue - lag * HOUR).hour // 6] for lag in (1, 2, 3)]
            features.append(2 * typical[0] - 1)
            donor_features.append([
                0.2 * (label - rate) / np.sqrt(rate * (1 - rate))
                for label, rate in zip(labels[site], typical)
            ])
        first, second = np.array(donor_features)
        all_features.append([*features, *((first + second) / 2), *((first - second) / 2)])
    return np.array(all_features, dtype=float)


def sigmoid(score):
    return 1 / (1 + np.exp(-score))


def fit(matrix, outcome):
    positive = outcome.sum()
    parameters = np.zeros(matrix.shape[1])
    parameters[0] = np.log((positive + 0.5) / (len(outcome) - positive + 0.5))
    for _ in range(300):
        residual = sigmoid(np.einsum("ij,j->i", matrix, parameters)) - outcome
        gradient = np.einsum("ij,i->j", matrix, residual) / len(outcome)
        gradient[1:] += 0.02 * parameters[1:]
        parameters -= 0.2 * gradient
    return parameters


def losses(outcome, probabilities):
    bounded = np.clip(probabilities, 1e-12, 1 - 1e-12)
    return -np.where(outcome, np.log(bounded), np.log1p(-bounded))


def run_campaign(archive, other, start, stop):
    eligible, excluded = roster(archive, other, start, stop)
    predictions, fold_rates = [], []
    by_week = defaultdict(list)
    for row in eligible:
        by_week[(row[0] - start).days // 7].append(row)
    training = []
    skipped = Counter()
    for week, trial in sorted(by_week.items()):
        if week < 4:
            skipped["warmup"] += len(trial)
        elif len({row[1] for row in training}) < 2:
            skipped["training_one_class_or_empty"] += len(trial)
        else:
            rates = donor_rates(training, other)
            fold_rates.append((other, week, len(training), *rates["CB"], *rates[other]))
            train_table = feature_matrix(training, other, rates)
            trial_table = feature_matrix(trial, other, rates)
            target = np.array([row[1] for row in training])
            models = []
            for width in WIDTHS:
                parameters = fit(train_table[:, :width], target)
                models.append(sigmoid(np.einsum("ij,j->i", trial_table[:, :width], parameters)))
            for (issue, outcome, marks), probability in zip(trial, zip(*models)):
                predictions.append({
                    "campaign": other, "issue": issue, "week": week,
                    "block": (issue - start).days // 14, "target": outcome,
                    "QN1": marks["QN"][0], "QN2": marks["QN"][1], "QN3": marks["QN"][2],
                    "CB1": marks["CB"][0], "CB2": marks["CB"][1], "CB3": marks["CB"][2],
                    "other1": marks[other][0], "other2": marks[other][1], "other3": marks[other][2],
                    "direction": ("tie" if marks["CB"][0] == marks[other][0] else
                                  "CB" if marks["CB"][0] else other),
                    **dict(zip(MODEL_NAMES, probability)),
                })
        training.extend(trial)
    return predictions, fold_rates, excluded, skipped


def summarize(rows):
    observed = np.array([row["target"] for row in rows])
    if not len(observed):
        return np.full(3, np.nan)
    return np.array([
        np.mean(losses(observed, [row[name] for row in rows])) for name in MODEL_NAMES
    ])


def blocks_for(rows):
    blocks = defaultdict(list)
    for row in rows:
        blocks[row["block"]].append(row)
    return {
        key: (len(rows), len(rows) * (losses_.item(1) - losses_.item(2)))
        for key, rows in blocks.items()
        for losses_ in (summarize(rows),)
    }


def gain(blocks):
    count = sum(row[0] for row in blocks)
    return sum(row[1] for row in blocks) / count if count else float("nan")


def intervals_by_campaign(block_groups):
    if not all(block_groups):
        return np.full((len(block_groups) + 1, 2), np.nan)
    rng = random.Random(83131)
    draws = []
    for _ in range(4000):
        campaign_gains = [gain(rng.choices(blocks, k=len(blocks))) for blocks in block_groups]
        draws.append([*campaign_gains, float(np.mean(campaign_gains))])
    return np.quantile(np.array(draws), [0.025, 0.975], axis=0).T


def evaluate(campaign_runs):
    groups, enough, campaign_losses = [], [], []
    primary_rows = []
    for (other, _, _), (predictions, rates, excluded, skipped) in zip(CAMPAIGNS, campaign_runs):
        primary = [row for row in predictions if row["direction"] != "tie"]
        primary_rows.append(primary)
        directions = {site: [row for row in primary if row["direction"] == site]
                      for site in ("CB", other)}
        direction_days = {site: len({row["issue"].date() for row in rows})
                          for site, rows in directions.items()}
        blocks = list(blocks_for(primary).values())
        groups.append(blocks)
        positives = sum(row["target"] for row in primary)
        enough.append(len(blocks) >= 7 and min(direction_days.values()) >= 15
                      and min(positives, len(primary) - positives) >= 10)
        comparison = summarize(primary)
        campaign_losses.append(comparison)
        print(f"{other} scored={len(predictions)} excluded={len(excluded)} "
              f"warmup={skipped['warmup']} unfit={skipped['training_one_class_or_empty']} "
              f"folds={len(rates)} primary={len(primary)} positives={positives} blocks={len(blocks)}")
        print(f"{other} directions " + " ".join(
            f"{site}={len(rows)}/{direction_days[site]}d/{sum(row['target'] for row in rows)}pos"
            for site, rows in directions.items()))
        print(f"{other} primary local={comparison[0]:.6f} pooled={comparison[1]:.6f} "
              f"identity={comparison[2]:.6f} gain={comparison[1] - comparison[2]:+.6f} "
              f"changed_p={sum(abs(row['pooled'] - row['identity']) > 1e-12 for row in primary)} "
              f"mean_abs_change={np.mean([abs(row['pooled'] - row['identity']) for row in primary]) if primary else np.nan:.6f}")
        all_comparison = summarize(predictions)
        print(f"{other} all local={all_comparison[0]:.6f} pooled={all_comparison[1]:.6f} identity={all_comparison[2]:.6f}")
        patterns = Counter(reason for _, reason in excluded)
        print(f"{other} exclusion_patterns " + ", ".join(f"{k}={v}" for k, v in patterns.most_common()))
        print(f"{other} primary hours " + ",".join(
            str(sum(row["issue"].hour == hour for row in primary)) for hour in range(24)))
        for name in MODEL_NAMES:
            misses = sum(row["target"] and row[name] < 0.5 for row in primary)
            alarms = sum(not row["target"] and row[name] >= 0.5 for row in primary)
            print(f"{other} display {name} misses={misses} false_positives={alarms}")
    intervals = intervals_by_campaign(groups)
    campaign_gains = [gain(blocks) for blocks in groups]
    campaign_omissions = [
        [gain(blocks[:idx] + blocks[idx + 1:]) for idx in range(len(blocks))]
        for blocks in groups
    ]
    leave_out = [float(np.mean([held if group == idx else value for idx, value in enumerate(campaign_gains)]))
                 for group, omissions in enumerate(campaign_omissions) for held in omissions]
    for (other, _, _), interval, omissions in zip(CAMPAIGNS, intervals, campaign_omissions):
        print(f"{other} CI=[{interval[0]:+.6f},{interval[1]:+.6f}] "
              f"omit14=[{min(omissions, default=np.nan):+.6f},{max(omissions, default=np.nan):+.6f}]")
    local, pooled, identity = np.mean(campaign_losses, axis=0)
    point = float(np.mean(campaign_gains))
    lower, upper = intervals[-1]
    omit_min = min(leave_out, default=np.nan)
    if not all(enough):
        verdict = "INCONCLUSIVE_SUPPORT"
    elif point >= 0.005 and lower > 0 and min(campaign_gains) > 0 and omit_min > 0:
        verdict = "USEFUL"
    elif point <= 0:
        verdict = "NO_AVERAGE_GAIN"
    else:
        verdict = "INCONCLUSIVE_CRITERION"
    print(f"equal campaign local={local:.6f} pooled={pooled:.6f} identity={identity:.6f} "
          f"pool_gain={local - pooled:+.6f} identity_gain={point:+.6f} "
          f"CI=[{lower:+.6f},{upper:+.6f}] omit14=[{omit_min:+.6f},{max(leave_out, default=np.nan):+.6f}]")
    print(f"verdict={verdict} excludes_minimum={bool(upper < 0.005)} "
          f"support_PT={enough[0]} support_AB={enough[1]}")
    return primary_rows


def write_csv(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        writer.writerows(rows)


def details(path, runs, primary_counts):
    root = Path(subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip()).resolve()
    path = path.resolve()
    if path == root or root in path.parents:
        raise ValueError("Details must be written outside the worktree")
    path.mkdir(parents=True, exist_ok=True)
    keys = ["campaign", "issue", "week", "block", "target", "QN1", "QN2", "QN3",
            "CB1", "CB2", "CB3", "other1", "other2", "other3", "direction", *MODEL_NAMES]
    weights = [1 / (2 * len(rows)) if rows else 0 for rows in primary_counts]
    write_csv(path / "forecasts.csv", [*keys, "primary_weight"], (
        [*(row[k] for k in keys), weight if row["direction"] != "tie" else 0]
        for weight, (rows, _, _, _) in zip(weights, runs) for row in rows
    ))
    write_csv(path / "exclusions.csv", ("campaign", "issue", "reason"), (
        (other, stamp, reason) for (other, _, _), (_, _, exclusions, _) in zip(CAMPAIGNS, runs)
        for stamp, reason in exclusions
    ))
    write_csv(path / "rates.csv", ("campaign", "week", "training", "CB00", "CB06", "CB12", "CB18",
                                    "other00", "other06", "other12", "other18"), (
        rates for _, fold_rates, _, _ in runs for rates in fold_rates
    ))


def synthetic_guards():
    issue = datetime(2000, 1, 10, 12)
    rates = {"CB": [0.5] * 4, "PT": [0.5] * 4}
    no_identity, does_identity = [], []
    for cb in (0, 1):
        for pt in (0, 1):
            marks = {"CB": [cb] * 3, "PT": [pt] * 3, "QN": [0] * 3}
            no_identity.extend([(issue, int(cb + pt == 2), marks)] * 20)
            does_identity.extend([(issue, cb, marks)] * 20)
    comparison = []
    for rows in (no_identity, does_identity):
        table = feature_matrix(rows, "PT", rates)
        outcomes = np.array([row[1] for row in rows])
        predicted = [sigmoid(np.einsum("ij,j->i", table[:, :w], fit(table[:, :w], outcomes)))
                     for w in WIDTHS[1:]]
        comparison.append(float(np.mean(losses(outcomes, predicted[0]) - losses(outcomes, predicted[1]))))
    assert abs(comparison[0]) < 1e-12 and comparison[1] > 0.05, comparison

    def observed(bins):
        return [{"Effort_Bin": "12", "Effort_Sec": "3600", "Count_Bin": str(bins)}]

    start = issue - 3 * HOUR
    archive = {site: {start + h * HOUR: observed(0) for h in range(7)}
               for site in ("QN", "CB", "PT")}
    first = roster(archive, "PT", start, issue + HOUR)
    archive["CB"][issue] = observed(1)
    archive["PT"][issue] = []
    archive["CB"][issue + HOUR] = observed(1)
    archive["PT"][issue + HOUR] = observed(1)
    second = roster(archive, "PT", start, issue + HOUR)
    assert first == second and len(first[0]) == 1
    print("synthetic guards PASS redundant contrast, active contrast, future donor rows")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--details", type=Path)
    args = parser.parse_args()
    synthetic_guards()
    archive = read_archive()
    runs = [run_campaign(archive, *campaign) for campaign in CAMPAIGNS]
    primary = evaluate(runs)
    if args.details:
        details(args.details, runs, primary)


if __name__ == "__main__":
    main()
