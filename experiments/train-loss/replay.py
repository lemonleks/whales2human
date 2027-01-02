"""Recompute train loss and whole-week uncertainty from daily totals."""

import csv
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

import numpy as np


def read(file):
    rows = defaultdict(dict)
    with file.open() as f:
        for row in csv.DictReader(f):
            blank = int(row["blank"])
            cols = np.array([int(row[f"miss{i}"]) for i in range(1, 6)])
            expected = np.prod(cols / 48)
            local = int(row["local_products"]) / (6 * 8**5)
            day = date.fromisoformat(row["date"])
            key = (row["arm"], int(row["db"]))
            if key in rows[row["site"], day] or not 0 <= blank <= min(cols) <= max(cols) <= 48:
                raise ValueError(row)
            rows[row["site"], day][key] = np.array(
                [
                    blank,
                    240 - cols.sum(),
                    int(row["existing"]),
                    100 * (blank / 48 - expected),
                    100 * (blank / 48 - local),
                ]
            )
    with Path(__file__).with_name("inputs.csv").open() as f:
        dates = {
            (r["file"].split("_")[1], date.fromisoformat(r["date"])) for r in csv.DictReader(f)
        }
    if set(rows) != dates or any(len(arms) != 4 for arms in rows.values()):
        raise ValueError("Expected all four conditions for each of the 112 retained dates")
    return rows


def summarize(rows, site):
    weeks = defaultdict(list)
    for (station, day), arms in sorted(rows.items()):
        if station == site:
            weeks[day.isocalendar()[:2]].append(
                [arms[arm, db] for db in (8, 14) for arm in ("real", "phase")]
            )
    files = sum(map(len, weeks.values()))
    print(site, files, "files", len(weeks), "weeks")
    if not weeks:
        return "inconclusive"
    weekly = np.array([np.mean(v, axis=0) for v in weeks.values()])
    totals = np.concatenate(list(weeks.values())).sum(axis=0)
    avg = weekly.mean(axis=0)
    for label, sums, mean in zip(("real8", "phase8", "real14", "phase14"), totals, avg):
        blank, hits, existing = sums[:3].astype(int)
        print(
            f"{label}: blank {blank}/{files * 48}, recovered {hits}/{files * 240}, "
            f"existing {existing}, blank % {mean[0] / 0.48:.4f}, "
            f"expected % {mean[0] / 0.48 - mean[3]:.4f}, excess pp {mean[3]:.4f}"
        )
    if len(weeks) < 2:
        return "inconclusive"
    diff = weekly[:, 0, 3] - weekly[:, 1, 3]
    boot = np.random.default_rng(3112).choice(diff, size=(10000, len(diff)))
    lo, hi = np.percentile(boot.mean(axis=1), [2.5, 97.5])
    omit = (diff.sum() - diff) / (len(diff) - 1)
    local = avg[0, 4] - avg[1, 4]
    print("weekly pp", " ".join(f"{v:.3f}" for v in diff))
    print(
        f"contrast {diff.mean():.4f} pp, 95% [{lo:.4f}, {hi:.4f}], "
        f"omit [{omit.min():.4f}, {omit.max():.4f}], 8 s {local:.4f}"
    )
    if files < 42 or len(weeks) < 7 or min(avg[2:, 1]) < 0.90 * 240:
        print("Coverage or strong control failed")
        return "inconclusive"
    if hi < 2:
        return "retire"
    if diff.mean() >= 2 and min(lo, omit.min(), local) > 0:
        return "support"
    return "open"


if __name__ == "__main__":
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("daily.csv")
    data = read(source)
    results = [summarize(data, site) for site in ("HI01", "SB01")]
    if "inconclusive" in results:
        print("INCONCLUSIVE")
    elif "retire" in results:
        print("RETIRE")
    elif results == ["support", "support"]:
        print("SUPPORT")
    else:
        print("INCONCLUSIVE")
