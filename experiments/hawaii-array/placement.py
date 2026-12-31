"""T-5008. Compare a midpoint with a direct rival on the entire segment."""
import csv
import hashlib
from decimal import Decimal as D, getcontext
from pathlib import Path

getcontext().prec = 45
path = Path(__file__).with_name("six-fit.tsv")
if hashlib.sha256(path.read_bytes()).hexdigest() != "75a8a60adee657e648d8898f2ab4b0afbf7bf53d6c52fb34791f7edc73195043":
    raise ValueError("Unexpected fits")
with path.open(encoding="ascii") as stream:
    rows = list(csv.DictReader(stream, delimiter="\t"))
cases = [(i, v) for i in range(1, 8) for v in (1450, 1550)]
step = D("0.1")


def model(i, v, span):
    row = rows[i - 1]
    c, z0, s, R, p, Z = (D(row[k]) for k in ("c", "z0", "s", "R", "b", "Z"))
    center = z0 + 15*s
    z = center - 20
    h = z + Z
    U = R*R + 225 - 30*p + 4*center*Z - 40*(center + Z) + 400
    top = U.sqrt()

    def target(x):
        return v*((U + x*x + 2*h*x).sqrt() - top)/c

    n = target(span)
    assert 0 < n < span
    r = (span*span + 2*z*span - n*n)/(2*n)
    assert r > z + 1

    def gap(x):
        return target(x) - ((r*r + 2*z*x + x*x).sqrt() - r)

    budget = D("0.2")*(1 + v/c) + D("0.0004")*v
    error = step**2 * (v/(c*top) + 1/r)/8
    return gap, budget, error, r


def margin(case, span, offset):
    gap, budget, _, _ = model(*case, span)
    return gap(offset) - budget


def first(skip=None):
    for k in range(400, 551):
        span = k*step
        worst, case = min((margin(pair, span, span/2), pair)
                          for pair in cases if pair[0] != skip)
        if worst > 0:
            print("first", span, case, f"{worst:.9f}")
            return span, case[0]
    raise ValueError("No passing span")


if __name__ == "__main__":
    span, limiting = first()
    first(limiting)
    for i in range(1, 8):
        print(i, *(f"{min(margin((i, v), span, x) for v in (1450, 1550)):.9f}"
                   for x in (span/2, D(20))))
    for length in sorted({span - step, D(50)}):
        for pair in cases:
            gap, budget, error, r = model(*pair, length)
            values = [gap(j*step) for j in range(int(length/step) + 1)]
            bound = max(values) - min(values) + 2*error
            if bound <= budget:
                print("compatible", length, pair, f"r={r:.9f}",
                      f"diameter bound={bound:.9f}", f"L={budget:.9f}")
