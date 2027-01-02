"""M28 exact synthetic grid. No reference module is executed."""
from csv import writer
from fractions import Fraction
from itertools import accumulate
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
PUBLIC = HERE.parent / "inputs" / "public"
REF = PUBLIC / "experiments" / "quiet-listener-restart"
OUTPUT = HERE.parent / "results" / "grid.csv"
HEADER = ("rho", "support", "opposite", "zero_arm")
N = 96


def cutoff(n):
    tail = 0
    for d in range(n, -1, -1):
        tail += comb(2*n, n+d)
        if 40*tail > 4**n:
            return d+1
    raise ArithmeticError("missing cutoff")


def weights(n, h):
    return [comb(n, j)*h**j*(40-h)**(n-j) for j in range(n+1)]


def diff(a, b):
    n = len(a)-1
    out = [0]*(2*n+1)
    for i in range(1, n+1):
        for j in range(1, n+1):
            out[n+i-j] += a[i]*b[j]
    return out


def evaluate(n, k):
    p, q = weights(n, 20), weights(n, 20+k)
    x, y = diff(p, q), diff(q, q)
    cumulative = list(accumulate(y, initial=0))
    cx, cz = cutoff(n), cutoff(2*n)
    support = opposite = 0
    for i, mass in enumerate(x):
        if i-n >= cx:
            support += mass*cumulative[max(0, i-cz+1)]
        if n-i >= cx:
            opposite += mass*(cumulative[-1]-cumulative[min(len(y), i+cz)])
    den = 40**(4*n)
    kept = sum(x)*sum(y)
    if not 0 <= support+opposite <= kept <= den:
        raise ArithmeticError("mass")
    return tuple(Fraction(v, den) for v in (support, opposite, den-kept))


def first(grid, sign):
    for step in range(1, 11):
        k = sign*step
        for direction, value in zip(HEADER[1:3], grid[k][:2], strict=True):
            if value > Fraction(1, 20):
                return k, direction, value
    return None


def main():
    grid = {k: evaluate(N, k) for k in range(-10, 11)}
    OUTPUT.parent.mkdir(exist_ok=True)
    with OUTPUT.open("w", encoding="ascii", newline="") as stream:
        csv = writer(stream)
        csv.writerow(HEADER)
        for k, row in grid.items():
            csv.writerow([f"{k/20:.2f}", *(f"{float(v):.17g}" for v in row)])
    for sign in (-1, 1):
        hit = first(grid, sign)
        if hit:
            k, direction, value = hit
            print(f"{k/20:+.2f} {direction} {float(value):.12%}")
        else:
            print(sign, "none")


if __name__ == "__main__":
    main()
