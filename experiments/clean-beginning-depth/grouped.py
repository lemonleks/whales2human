"""Post-review check, 30 December 2026: reassign arm labels to whole beginnings.

Added after the maintainer review of #5073. It does not change the planned
score. The planned row shuffle in score.py stays as a diagnostic.

    python3 -I experiments/clean-beginning-depth/grouped.py
"""
import csv
import hashlib
from collections import defaultdict
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

CASES = Path(__file__).resolve().parent / "cases.csv"
CASES_SHA256 = "1df2fdb0170cd1738e570466fce6d17e605fb96bc25ba8c7a887a55bba2c02ef"


def load():
    got = hashlib.sha256(CASES.read_bytes()).hexdigest()
    if got != CASES_SHA256:
        raise SystemExit(f"checksum mismatch cases.csv: {got}")
    days = defaultdict(dict)
    with open(CASES, newline="") as f:
        for row in csv.DictReader(f):
            if row["excess"] == "":
                continue
            key = (row["recording"], row["begin"])
            arm, values = days[row["day"]].setdefault(key, (row["arm"], []))
            if arm != row["arm"]:
                raise SystemExit(f"two arms for one beginning {key}")
            values.append(Fraction(row["excess"]))
    return days


def day_contrast(groups, clean):
    a = [v for i, g in enumerate(groups) if i in clean for v in g]
    b = [v for i, g in enumerate(groups) if i not in clean for v in g]
    return sum(a) / len(a) - sum(b) / len(b)


def main():
    days = load()
    observed, per_day, loose = [], [], []
    print("post-review check 2026-12-30: whole beginnings keep one label")
    for day in sorted(days):
        items = [days[day][k] for k in sorted(days[day])]
        groups = [v for _, v in items]
        clean = {i for i, (arm, _) in enumerate(items) if arm == "clean"}
        if not clean or len(clean) == len(groups):
            continue
        n_cases = sum(len(groups[i]) for i in clean)
        every = [set(c) for c in combinations(range(len(groups)), len(clean))]
        options = [c for c in every if sum(len(groups[i]) for i in c) == n_cases]
        loose.append([day_contrast(groups, c) for c in every])
        obs = day_contrast(groups, clean)
        observed.append(obs)
        per_day.append([day_contrast(groups, c) for c in options])
        total = sum(len(g) for g in groups)
        print(
            f"{day} clean {len(clean)} beginnings/{n_cases} cases, "
            f"faint {len(groups) - len(clean)} beginnings/{total - n_cases} cases, "
            f"assignments {len(options)}, contrast {float(obs):.6f}"
        )
    n = len(per_day)
    obs_sum = sum(observed)
    sums = [sum(s) for s in product(*per_day)]
    hits = sum(1 for s in sums if s >= obs_sum)
    print(f"paired days {n}")
    print(f"primary contrast {float(obs_sum / n):.6f}")
    print("assignments " + " x ".join(str(len(d)) for d in per_day) + f" = {len(sums)}")
    print(f"at least as large {hits}/{len(sums)}")
    print(f"grouped p {hits / len(sums):.4f}")
    print(f"smallest possible p {1 / len(sums):.4f}")
    print(f"largest contrast {float(max(sums) / n):.6f}")
    other = [sum(s) for s in product(*loose)]
    other_hits = sum(1 for s in other if s >= obs_sum)
    print(f"other reading, only beginning counts kept: {other_hits}/{len(other)} = {other_hits / len(other):.4f}")
    print("planned row shuffle p 0.028 (diagnostic only, can split one beginning)")
    print("VERDICT inconclusive (unchanged, floor missed)")


if __name__ == "__main__":
    main()
