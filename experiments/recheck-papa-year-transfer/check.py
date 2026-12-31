"""Replay the frozen T-5170 year-transfer plan without downloading recordings."""

import argparse
import csv
import gzip
import hashlib
import io
import math
import os
import random
import subprocess
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np

PIN = "0fd5f0587ef4e06e9b1d7768d007c9ca36f1fdc6"
DEPLOYMENT = "nrs_02_2020-2022"
INPUTS = {
    "pieces-02-12-1-2-6-7-8.csv.gz": "6a81b97173dc6f27a50a1606f2dec4822be94991",
    "laid-02-12-1-2-6-7-8.csv.gz": "ae1f8b30ee9a1153a3ae2c4e72356f9b5bd06e9a",
    "files/02.csv.gz": "c04020c4b93e87d571ec4baa4c92d816647da7eb",
}
GROUPS = (
    (date(2020, 12, 1), date(2021, 2, 28)),
    (date(2021, 6, 1), date(2021, 8, 31)),
    (date(2021, 12, 1), date(2022, 2, 28)),
    (date(2022, 6, 1), date(2022, 8, 23)),
)
NAMES = ("train winter", "train summer", "test winter", "test summer")


def rows(name):
    source = f"{PIN}:experiments/papa-season/{name}"
    data = subprocess.check_output(["git", "show", source])
    digest = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    if digest != INPUTS[name]:
        raise ValueError(f"Blob differs: {source} {digest}")
    with io.TextIOWrapper(io.BytesIO(gzip.decompress(data)), encoding="utf-8") as handle:
        yield from csv.DictReader(handle)


def instant(begin):
    return datetime.strptime(begin[:13], "%Y%m%dT%H%M") + timedelta(seconds=int(begin[13:]))


def finite(row, fields):
    return all(row[field] != "" and math.isfinite(float(row[field])) for field in fields)


def piece_key(row):
    return row["begin"], int(row["piece"])


def read_opportunities():
    manifest = {(r["deployment"], r["begin"]) for r in rows("files/02.csv.gz")}
    by_file = defaultdict(list)
    for row in rows("pieces-02-12-1-2-6-7-8.csv.gz"):
        if row["deployment"] == DEPLOYMENT:
            by_file[row["begin"]].append(row)
    excluded, eligible = [], []
    for begin, pieces in sorted(by_file.items()):
        timestamp = instant(begin)
        day = timestamp.date()
        group = next((i for i, (a, b) in enumerate(GROUPS) if a <= day <= b), None)
        if group is None:
            continue
        file_reason = ""
        if (DEPLOYMENT, begin) not in manifest:
            file_reason = "unlisted file"
        elif sorted(int(r["piece"]) for r in pieces) != list(range(4)) or any(
            float(r["seconds"]) != 200 for r in pieces
        ):
            file_reason = "incomplete file"
        preceding = {int(row["piece"]): row for row in pieces}
        for row in sorted(pieces, key=piece_key):
            _, piece = piece_key(row)
            reason = file_reason
            if not reason:
                if piece == 0:
                    reason = "first piece"
                elif not finite(row, ("noise", "full", "clock", "thump", "score", "clicks")):
                    reason = "nonfinite target"
                elif float(row["full"]) >= 1000:
                    reason = "saturation"
                elif float(row["clock"]) != 0:
                    reason = "clock"
                elif float(row["thump"]) >= -4:
                    reason = "thump"
                elif not finite(preceding[piece - 1], ("wide", "noise", "full")):
                    reason = "nonfinite preceding piece"
                elif float(preceding[piece - 1]["full"]) >= 1000:
                    reason = "saturated preceding piece"
            if reason:
                excluded.append((group, begin, piece, reason))
                continue
            noise = float(row["noise"])
            prior = preceding[piece - 1]
            slot = timestamp.hour // 4
            eligible.append({
                "begin": begin,
                "piece": piece,
                "day": day,
                "group": group,
                "block": (day - GROUPS[group][0]).days // 14,
                "cell": (math.floor(noise / 4), slot),
                "noise": noise,
                "prior_surplus": float(prior["wide"]) - float(prior["noise"]),
                "mark": int(float(row["score"]) >= 15 and float(row["clicks"]) >= 10),
            })
    return eligible, excluded


def common_support(eligible, excluded):
    files = defaultdict(set)
    for row in eligible:
        files[row["cell"], row["group"]].add(row["begin"])
    cells = {cell for cell, _ in files if all(len(files.get((cell, g), ())) >= 10 for g in range(4))}
    kept = []
    for row in eligible:
        if row["cell"] in cells:
            kept.append(row)
        else:
            excluded.append((row["group"], *piece_key(row), "outside common support"))
    return kept, cells


def injection_rows(targets):
    hosts = {piece_key(row): row for row in targets}
    used, seen = [], set()
    for row in rows("laid-02-12-1-2-6-7-8.csv.gz"):
        if float(row["level"]) != 60:
            continue
        key = piece_key(row)
        if key not in hosts:
            continue
        if key in seen or float(row["noise"]) != hosts[key]["noise"]:
            raise ValueError(f"Ambiguous or inconsistent injection host: {key}")
        seen.add(key)
        donor = int(row["whale"])
        if donor not in range(8):
            raise ValueError(f"Unknown donor: {donor}")
        found = (
            float(row["score"]) >= 15 and float(row["clicks"]) >= 10
            and float(row["clock"]) == 0 and float(row["thump"]) < -4
            and float(row["own"]) >= 0.5
        )
        used.append(hosts[key] | {"donor": donor, "found": int(found)})
    return used


def features(records):
    values = []
    for row in records:
        n = (row["noise"] - 50) / 5
        b = (row["prior_surplus"] - 10) / 5
        slot = row["cell"][1]
        values.append([1, n, n * n, b, *[int(slot == i) for i in range(1, 6)],
                       int(row["piece"] == 2), int(row["piece"] == 3)])
    return np.asarray(values)


def sigmoid(x):
    return np.exp(-np.logaddexp(0, -x))


def solve(x, y):
    """Damped Newton steps for the stated summed penalized objective."""
    c = np.zeros(x.shape[1])
    ridge = np.eye(x.shape[1])
    ridge[0, 0] = 0

    def objective(coefficients):
        z = x @ coefficients
        return float(np.sum(np.logaddexp(0, (1 - 2 * y) * z)) + 0.5 * np.dot(coefficients[1:], coefficients[1:]))

    for _ in range(80):
        p = sigmoid(x @ c)
        gradient = x.T @ (p - y) + ridge @ c
        if np.max(np.abs(gradient)) < 1e-7:
            return c
        hessian = (x.T * (p * (1 - p))) @ x + ridge
        step = np.linalg.solve(hessian, gradient)
        damping = 1.0
        before = objective(c)
        while objective(c - damping * step) > before + 1e-12 and damping > 1e-6:
            damping *= 0.5
        c -= damping * step
    raise RuntimeError("Logistic fit did not converge")


def donor_features(records):
    donor = np.asarray([r["donor"] for r in records])
    return np.column_stack((features(records), donor[:, None] == np.arange(1, 8)))


def fit_predict(targets, injections, airguns=False):
    def is_training(row):
        return row["group"] < 2 and not (
            airguns and date(2021, 7, 21) <= row["day"] <= date(2021, 8, 20)
        )

    calibration_train = [r for r in injections if is_training(r)]
    recovery = solve(donor_features(calibration_train), np.asarray([r["found"] for r in calibration_train]))
    calibration_test = [r for r in injections if r["group"] >= 2]
    recovery_test = sigmoid(donor_features(calibration_test) @ recovery)

    x = features(targets)
    donor_effects = np.r_[0, recovery[-7:]]
    mean_recovery = sigmoid((x @ recovery[:-7])[:, None] + donor_effects).mean(axis=1)
    mean_recovery = np.clip(mean_recovery, 1e-6, 1 - 1e-6)
    base = np.column_stack((x, np.log(mean_recovery / (1 - mean_recovery))))
    calendar = np.column_stack((base, [row["group"] % 2 for row in targets]))
    y = np.asarray([r["mark"] for r in targets])
    train = np.asarray([is_training(r) for r in targets])
    test = np.asarray([r["group"] >= 2 for r in targets])
    c0, c1 = solve(base[train], y[train]), solve(calendar[train], y[train])
    logits = base[test] @ c0, calendar[test] @ c1
    losses = [np.logaddexp(0, (1 - 2 * y[test]) * z) for z in logits]
    test_rows = [row for row in targets if row["group"] >= 2]
    scored = [row | {"p_base": float(p), "p_calendar": float(q), "loss_base": float(lb), "loss_calendar": float(lc)}
              for row, p, q, lb, lc in zip(test_rows, sigmoid(logits[0]), sigmoid(logits[1]), *losses)]
    calibrated = [row | {"p_recovery": float(p)} for row, p in zip(calibration_test, recovery_test)]
    return float(c1[-1]), scored, calibrated


def means_by_block(scored):
    blocks = defaultdict(list)
    for row in scored:
        blocks[row["group"], row["block"]].append((row["loss_base"], row["loss_calendar"]))
    return {key: np.mean(values, axis=0) for key, values in sorted(blocks.items())}


def sample_interval(blocks):
    by_season = [np.asarray([x for (g, _), x in blocks.items() if g == group]) for group in (2, 3)]
    means = [x.mean(axis=0) for x in by_season]
    average = np.mean(means, axis=0)
    draws = np.zeros(10000)
    rng = random.Random(5170)
    for matrix in by_season:
        change = matrix[:, 0] - matrix[:, 1]
        indexes = rng.choices(range(len(change)), k=len(change) * len(draws))
        draws += change[np.reshape(indexes, (-1, len(change)))].mean(axis=1) / 2
    return means, average, np.percentile(draws, (5, 95))


def calibration_summary(calibrated):
    cells = sorted({r["cell"] for r in calibrated})
    cell_index = {cell: i for i, cell in enumerate(cells)}
    bands = []
    for group in (2, 3):
        in_season = [r for r in calibrated if r["group"] == group]
        block_ids = sorted({r["block"] for r in in_season})
        block_index = {block: i for i, block in enumerate(block_ids)}
        block_counts = np.zeros((len(block_ids), len(cells)))
        block_residuals = np.zeros_like(block_counts)
        for row in in_season:
            pos = block_index[row["block"]], cell_index[row["cell"]]
            block_counts[pos] += 1
            block_residuals[pos] += row["found"] - row["p_recovery"]
        bands.append((block_counts, block_residuals))
        observed = np.mean([r["found"] for r in in_season])
        predicted = np.mean([r["p_recovery"] for r in in_season])
        print(f"Recovery {NAMES[group]}: {sum(r['found'] for r in in_season)}/{len(in_season)}, observed {observed:.4f}, predicted {predicted:.4f}, residual {observed-predicted:+.4f}")

    def contrast(n0, r0, n1, r1):
        with np.errstate(divide="ignore", invalid="ignore"):
            total = (n0 * n1 / (n0 + n1))
            num = (n0 * r1 - n1 * r0) / (n0 + n1)
            return np.nansum(num, axis=-1) / np.nansum(total, axis=-1)

    total = [array.sum(axis=0) for pair in bands for array in pair]
    overlap = [int(a[(total[0] > 0) & (total[2] > 0)].sum()) for a in (total[0], total[2])]
    rng = random.Random(5170)
    resampled = []
    for counts, residuals in bands:
        n = len(counts)
        picks = np.reshape(rng.choices(range(n), k=n * 10000), (-1, n))
        resampled += [array[picks].sum(axis=1) for array in (counts, residuals)]
    draws = contrast(*resampled)
    valid = np.isfinite(draws)
    empty = int((~valid).sum())
    low, high = np.percentile(draws[valid], (5, 95)) if valid.any() else (math.nan, math.nan)
    print(f"Recovery matched summer-winter residual: {contrast(*total):+.4f} [{low:+.4f}, {high:+.4f}]; hosts {overlap[0]}/{overlap[1]}; invalid draws {empty}/10000")
    for donor in range(8):
        group = [r for r in calibrated if r["donor"] == donor]
        error = np.mean([r["found"] - r["p_recovery"] for r in group])
        print(f"Recovery donor {donor}: {len(group)} hosts; residual {error:+.4f}")
    return min(overlap) >= 100 and min(len(a) for a, _ in bands) >= 4 and empty <= 500 and low >= -0.10 and high <= 0.10


def synthetic_checks():
    # Two matched noise cells, each with 100 opportunities per season.
    # Fit one panel and predict its identical second cycle with frozen coefficients.
    n = np.repeat([-1, 1, -1, 1], 100)
    summer = np.repeat([0, 0, 1, 1], 100)
    x = np.column_stack((np.ones(len(n)), n))
    z = np.column_stack((x, summer))
    for expected, counts in ((False, (70, 30, 70, 30)), (True, (55, 15, 85, 45))):
        y = np.concatenate([np.arange(100) < count for count in counts]).astype(int)
        base, added = x @ solve(x, y), z @ solve(z, y)
        gain = np.mean(np.logaddexp(0, (1 - 2*y) * base) - np.logaddexp(0, (1 - 2*y) * added))
        if (expected and gain < 0.005) or (not expected and abs(gain) > 1e-10):
            raise AssertionError("Synthetic calendar contrast failed")
        print(f"Synthetic calendar addition ({'persistent effect' if expected else 'equal risk'}): {gain:+.6f}")


def export(directory, scored, calibrated, excluded):
    directory.mkdir(parents=True, exist_ok=True)
    tables = {
        "predictions.csv": (
            ("group", "begin", "piece", "block", "mark", "p_base", "p_calendar"),
            ([r[key] for key in ("group", "begin", "piece", "block", "mark", "p_base", "p_calendar")] for r in scored),
        ),
        "recoveries.csv": (
            ("group", "begin", "piece", "block", "donor", "found", "p_recovery"),
            ([r[key] for key in ("group", "begin", "piece", "block", "donor", "found", "p_recovery")] for r in calibrated),
        ),
        "exclusions.csv": (("group", "begin", "piece", "reason"), excluded),
    }
    for name, (header, records) in tables.items():
        with (directory / name).open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(header)
            writer.writerows(records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", type=Path, help="Write audit CSV files into the given private path")
    args = parser.parse_args()
    synthetic_checks()
    raw, excluded = read_opportunities()
    targets, cells = common_support(raw, excluded)
    print(f"Common support: {len(cells)} cells")
    initial = Counter(r["group"] for r in raw)
    for g in range(4):
        season = [r for r in targets if r["group"] == g]
        print(f"Coverage {NAMES[g]}: {len(season)}/{initial[g]}, {sum(r['mark'] for r in season)} marks; raw {sum(r['mark'] for r in raw if r['group'] == g)}")
    for reason, count in sorted(Counter(reason for _, _, _, reason in excluded).items()):
        print(f"Excluded {reason}: {count}")
    injections = injection_rows(targets)
    coefficient, scored, calibrated = fit_predict(targets, injections)
    blocks = means_by_block(scored)
    means, average, interval = sample_interval(blocks)
    gain = average[0] - average[1]
    print(f"Training summer coefficient: {coefficient:+.6f}")
    for group, loss in zip((2, 3), means):
        print(f"Loss {NAMES[group]}: {loss[0]:.6f} -> {loss[1]:.6f}")
    for (group, block), loss in blocks.items():
        count = sum(r["group"] == group and r["block"] == block for r in scored)
        print(f"Block {NAMES[group]} {block + 1}: n={count}, gain={loss[0] - loss[1]:+.6f}")
    omitted = []
    for key in blocks:
        means = [np.mean([loss[0] - loss[1] for k, loss in blocks.items() if k != key and k[0] == g])
                 for g in (2, 3)]
        omitted.append(float(np.mean(means)))
    print(f"Test loss: {average[0]:.6f} -> {average[1]:.6f}; gain {gain:+.6f} [{interval[0]:+.6f}, {interval[1]:+.6f}]")
    print(f"Leave-one-block-out gain: {min(omitted):+.6f} to {max(omitted):+.6f}")
    guard = calibration_summary(calibrated)
    print(f"Recovery guard: {'pass' if guard else 'unresolved'}")
    _, airgun_scored, _ = fit_predict(targets, injections, airguns=True)
    airgun_blocks = means_by_block(airgun_scored)
    airgun_losses = np.mean([np.mean([loss for k, loss in airgun_blocks.items() if k[0] == g], axis=0)
                             for g in (2, 3)], axis=0)
    print(f"Without airgun-period training dates: gain {airgun_losses[0] - airgun_losses[1]:+.6f}")
    enough = all(sum(r["group"] == g for r in targets) >= 0.5 * initial[g] for g in range(4))
    enough &= all(sum(k[0] == g for k in blocks) >= 4 for g in (2, 3))
    verdict = "unresolved"
    if gain <= 0:
        verdict = "does not improve held-out prediction"
    elif enough and guard and coefficient > 0 and gain >= 0.005 and interval[0] > 0:
        verdict = "supports a transporting summer increment"
    print(f"Verdict: {verdict}")
    if args.audit is not None:
        export(args.audit, scored, calibrated, excluded)


if __name__ == "__main__":
    main()
