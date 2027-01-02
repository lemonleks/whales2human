"""Equal-date estimates from integer sums in half samples (32 per ms)."""

import csv
import sys
from pathlib import Path

import numpy as np


def estimate(rows):
    rows = sorted((r for r in rows if int(r["pairs"])), key=lambda r: r["day"])
    if not rows:
        print("No pairs")
        return False, False, False
    n = np.array([int(r["pairs"]) for r in rows])
    print(
        len(rows),
        "dates",
        n.sum(),
        "pairs",
        "largest",
        rows[n.argmax()]["day"],
        n.max(),
    )
    for prefix in ("raw_", "abs_", ""):
        a, b = [
            np.array([int(r[prefix + k]) for r in rows]) / (32 * n)
            for k in ("dip", "control")
        ]
        d = a - b
        print(
            prefix or "signed", f"{a.mean():.5f} vs {b.mean():.5f} = {d.mean():+.5f} ms"
        )
    lo, hi = np.percentile(
        np.random.default_rng(504).choice(d, (10000, len(d))).mean(axis=1), [2.5, 97.5]
    )
    leave = (d.sum() - d) / (len(d) - 1) if len(d) > 1 else np.array([np.nan])
    print(f"95% [{lo:.5f}, {hi:.5f}], omit one [{leave.min():.5f}, {leave.max():.5f}]")
    supported = n.sum() >= 100 and len(n) >= 8
    return (
        supported and hi < 2,
        supported and d.mean() >= 2 and lo > 0 and leave.min() > 0,
        len(n) >= 4 and d.mean() > 0,
    )


def main(path):
    with path.open() as f:
        rows = list(csv.DictReader(f))
    retire, keep = False, True
    for site in ("WIL2018-504", "HAT2019-378"):
        for screen in ("all", "loud"):
            print(site, screen)
            fail, passes, loud = estimate(
                r for r in rows if r["site"] == site and r["screen"] == screen
            )
            if screen == "all":
                retire |= fail
                keep &= passes
            else:
                keep &= loud
    print("RETIRE" if retire else "CANDIDATE" if keep else "INCONCLUSIVE")


if __name__ == "__main__":
    main(
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path(__file__).with_name("daily.csv")
    )
