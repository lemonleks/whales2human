"""M40 exact subset calculation. Read upstream inputs only as bytes."""
import csv
from fractions import Fraction
from hashlib import sha256
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "inputs/public/experiments/listener-persistent-review-label"
OUTPUT = HERE.parent / "results/risk.csv"
DIGESTS = {
    "audit.py": "998dfafd78877d1711011e470ed52084cf29c4cd3d5cdbc69da665afc258c9e5",
    "plan.md": "76cabd110e5ea1ebe2c26dd96c6a11c2e48942578b42b0388b82f4afaee548ad",
}


def verify():
    for name, digest in DIGESTS.items():
        if sha256((SOURCE / name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)


def cutoff(a, n, d):
    ref = min(26 - a, n)
    ways = [comb(ref, i) * comb(n - ref, d - i) for i in range(d + 1)]
    for y in range(2, d + 1):
        if 40 * sum(ways[y - 1:]) <= comb(n, d):
            return y
    return d + 1


def chance(n, h, m, d, limit):
    # Three disjoint groups, with the same m cases marked for every draw.
    other = n - h - m
    ways = sum(comb(h, i) * comb(m, j) * comb(other, d - i - j)
               for i in range(min(h, d) + 1)
               for j in range(max(0, limit - i), min(m, d - i) + 1))
    return Fraction(ways, comb(n, d))


def pools():
    for t in range(27):
        for a in range(t + 1):
            for b in range(41 - t):
                n, h = 40 - a - b, t - a
                d = min(n, 10)
                limit = cutoff(a, n, d)
                rates = [chance(n, h, m, d, limit)
                         for m in range(min(4, n - h) + 1)]
                yield t, a, b, limit, rates


def calculate():
    best = [[Fraction(0)] * 5 for _ in range(27)]
    for t, a, b, limit, rates in pools():
        for k in range(5):
            best[t][k] = max(best[t][k], *rates[:k + 1])
    immediate = Fraction(sum(comb(40, t) for t in range(27, 41)), 2**40)
    below = [sum(Fraction(comb(40, t), 2**40) * (1 - (1 - row[k])**40)
                 for t, row in enumerate(best)) for k in range(5)]
    return best, immediate, below


def pct(x):
    return f"{round(x * 10**10) / 10**8:.8f}"


def main():
    verify()
    _, immediate, below = calculate()
    OUTPUT.parent.mkdir(exist_ok=True)
    with OUTPUT.open("w", encoding="ascii", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["k", "immediate_pct", "below27_contribution_pct",
                         "overall_pct", "above_5pct"])
        for k, part in enumerate(below):
            risk = immediate + part
            row = [k, pct(immediate), pct(part), pct(risk), int(risk > Fraction(1, 20))]
            print(*row)
            writer.writerow(row)


if __name__ == "__main__":
    main()
