#!/usr/bin/env python3
"""How often each pass rule of plan.md passes on invented rows. No real coda is read."""

import math
import random
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I leaves the script's folder out
import score  # noqa: E402

# five-or-more-click codas per Watkins date, from experiments/watkins/aggregate.csv
SIZES = [204, 137, 35, 36, 167, 42, 44, 363, 250, 27, 17, 74, 62, 27]
# invented click-count mix, mostly five (1,296 of 1,551 rows have five: experiments/idcall-prefix-suffix)
CLICKS = (4, 5, 6, 7, 8, 9, 10)
MIXES = {"mostly five": (3, 84, 5, 4, 2, 1, 1), "nearly all five": (1, 96, 1, 1, 1, 0, 0),
         "spread": (10, 60, 12, 8, 5, 3, 2)}
WORLDS = 1000
SEED = 5076


def gap_world(rng, rho, sizes, mix, spread):
    """log opening gap and log rest share correlation rho within a date, plus date tempo."""
    cells = {}
    for d, size in enumerate(sizes):
        rd = max(-0.95, min(0.95, rng.gauss(rho, spread)))
        tempo = rng.gauss(0, 0.15)
        for n in rng.choices(CLICKS, MIXES[mix], k=size):
            a, b = rng.gauss(0, 1), rng.gauss(0, 1)
            x = tempo + 0.25 * a
            y = math.log(n - 2) + tempo + 0.25 * (rd * a + math.sqrt(1 - rd * rd) * b)
            cells.setdefault((d, n), []).append((x, y))
    return score.summarise(cells)


def slope_world(rng, alpha, sizes, mix, spread):
    """log duration = date level + (alpha + date slope) * ln(n-1) + noise."""
    moments = []
    for size in sizes:
        b = alpha + rng.gauss(0, spread)
        xs = [math.log(n - 1) for n in rng.choices(CLICKS, MIXES[mix], k=size)]
        ys = [b * x + rng.gauss(0, 0.25) for x in xs]
        mx, my = sum(xs) / size, sum(ys) / size
        moments.append((sum((x - mx) ** 2 for x in xs),
                        sum((x - mx) * (y - my) for x, y in zip(xs, ys)), size))
    return moments


def share(results):
    return " / ".join(f"{100 * results.count(v) / len(results):.0f}" for v in ("PASS", "FAIL", "CANNOT_TELL"))


def main():
    print(f"{WORLDS} invented worlds per line: percent PASS / FAIL / CANNOT_TELL")
    layouts = [("14 dates", SIZES), ("first 8 dates", SIZES[:8]), ("first 7 dates", SIZES[:7])]
    for title, world, judge, truths, spread in (
        ("T-5076, true r", gap_world, score.judge_gap, (0.65, 0.45, 0.33, 0.15, 0.0), 0.15),
        ("T-5002, true slope", slope_world, score.judge_slope, (0.506, 0.75, 1.0, 0.0), 0.3),
    ):
        for mix in MIXES:
            for name, sizes in layouts:
                if name != "14 dates" and mix != "mostly five":
                    continue
                for truth in truths:
                    rng = random.Random(SEED)
                    got = [judge(world(rng, truth, sizes, mix, spread))["verdict"] for _ in range(WORLDS)]
                    print(f"{title} {truth}, {mix}, {name}: {share(got)}")
    for mix in ("mostly five",):
        for spread in (0.0, 0.6):
            for truth in (0.506, 1.0):
                rng = random.Random(SEED)
                got = [score.judge_slope(slope_world(rng, truth, SIZES, mix, spread))["verdict"]
                       for _ in range(WORLDS)]
                print(f"T-5002, true slope {truth}, {mix}, date-slope SD {spread}: {share(got)}")


if __name__ == "__main__":
    main()
