#!/usr/bin/env python3
"""Second count for one finding, the shared course of 2019-2020, from its table of days, and a check chosen after the score. Standard library.
Shares no code with cover.py.

python3 -I recount.py"""
import csv, pathlib, random
from concurrent.futures import ProcessPoolExecutor

DAYS = pathlib.Path(__file__).resolve().parents[1] / "adeon" / "heading-days.csv"


def ends(v, w, rng, draws):
    n, s = len(v), []
    for _ in range(draws):
        k = rng.choices(range(n), k=n)
        s.append(sum(v[i] * w[i] for i in k) / sum(w[i] for i in k))
    s.sort()
    return s[round(.025 * draws)], s[round(.975 * draws) - 1]


def share(job):
    """Of made-up worlds with days of one spread, how often the interval holds the truth, and with arms times c"""
    w, shape, c, seed, runs = job
    rng, hit = random.Random(seed), [0, 0]
    for _ in range(runs):
        v = []
        for _ in w:
            a, b = rng.gauss(0, 1), rng.gauss(0, 1)
            v.append(b if shape == "bell" else a * (.4 * a + .84 ** .5 * b) - .4)
        m = sum(x * y for x, y in zip(v, w)) / sum(w)
        lo, hi = ends(v, w, rng, 400)
        hit[0] += lo <= 0 <= hi
        hit[1] += m - c * (m - lo) <= 0 <= m + c * (hi - m)
    return hit


def main():
    rows = [r for r in csv.DictReader(open(DAYS, newline="")) if float(r["weight"]) > 0]
    w, v = [float(r["weight"]) for r in rows], [float(r["common_velocity_m2_s2"]) for r in rows]
    lo, hi = ends(v, w, random.Random(1), 20_000)
    print(f"shared course 2019-2020: {sum(a * b for a, b in zip(v, w)) / sum(w):+.3f} ({lo:+.3f} to {hi:+.3f}), {len(w)} days, like {sum(w) ** 2 / sum(x * x for x in w):.1f} equal ones")
    cases = [("its own weights", w, 1.55)] + [(f"{n} days of one weight", [1.] * n, 1) for n in (15, 25, 37, 87)]
    jobs = [(c[1], s, c[2], 100 * i + 10 * j + k, 250) for i, c in enumerate(cases) for j, s in enumerate(("bell", "skewed")) for k in range(8)]
    with ProcessPoolExecutor(8) as ex:
        res = list(ex.map(share, jobs))
    for i, (name, _, c) in enumerate(cases):
        for j, s in enumerate(("bell", "skewed")):
            part = res[16 * i + 8 * j:16 * i + 8 * j + 8]
            a, b = (sum(p[k] for p in part) / 20 for k in (0, 1))
            print(f"  {name:24s}{s:7s} holds the truth in {a:.1f}% of 2,000" + (f", arms x{c}: {b:.1f}%" if c != 1 else ""))


if __name__ == "__main__":
    main()
