"""Read-only verification by polynomial expansion and direct joint classification."""
import csv
import hashlib
import runpy
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
REF = HERE.parent / "inputs" / "public" / "experiments" / "quiet-listener-restart"
if not __debug__:
    raise RuntimeError("Assertions required")
r = runpy.run_path(str(HERE / "run.py"))
for filename, digest in (
    ("fixed.py", "5636d53ffd77244cc60a653bd18129c90cfc59944bfe4975223478470b210473"),
    ("fixed.txt", "29b033872ea164969d78d9668573bf04310799fdf4b404b998e3cb108f1fe601"),
):
    assert hashlib.sha256((REF / filename).read_bytes()).hexdigest() == digest


def expand(n, a, b):
    # Coefficients of (a + b*z)^n by successive Bernoulli trials.
    row = [1]
    for _ in range(n):
        row = [a*x+b*y for x, y in zip(row+[0], [0]+row)]
    return row


def threshold(n):
    fair = expand(2*n, 1, 1)
    return min(d for d in range(n+2) if 40*sum(fair[n+d:]) <= sum(fair))


def reference(n, k):
    # Use denominator 2 for the first arm. Subtract zero-arm slices
    # from full Laurent products by inclusion-exclusion.
    a, b = 20-k, 20+k
    p, q = expand(n, 1, 1), expand(n, a, b)
    assert sum(p) == 2**n and sum(q) == 40**n
    assert r["weights"](n, 20+k) == q
    def product_diff(left):
        out = {}
        for d in range(-n, n+1):
            v = sum(left[j+d]*q[j] for j in range(max(0, -d), min(n, n-d)+1))
            if d <= 0:
                v -= left[0]*q[-d]
            if d >= 0:
                v -= left[d]*q[0]
            if d == 0:
                v += left[0]*q[0]
            assert v >= 0
            out[d] = v
        return out
    x, y = product_diff(p), product_diff(q)
    den = 2**n * 40**(3*n)
    empty = den - (2**n-1)*(40**n-a**n)**3
    c, t = threshold(n), threshold(2*n)
    assert (c, t) == (r["cutoff"](n), r["cutoff"](2*n))
    up = down = neutral = 0
    for i, u in x.items():
        for j, v in y.items():
            if i >= c and i-j >= t:
                up += u*v
            elif -i >= c and j-i >= t:
                down += u*v
            else:
                neutral += u*v
    assert up+down+neutral+empty == den
    return tuple(F(v, den) for v in (up, down, empty))


anchors = {}
for line in (REF / "fixed.txt").read_text(encoding="utf-8").splitlines():
    fields = line.split()
    if fields[:1] == ["rho"]:
        rho, p = F(fields[1]), F(fields[3])
    elif fields[:1] == ["96"] and p == F(1, 2):
        assert list(map(int, fields[1:4])) == [16*96, threshold(96), threshold(192)]
        assert rho not in anchors
        anchors[rho] = tuple(map(F, fields[4:]))
assert set(anchors) == {F(-1, 2), 0, F(1, 2)}
assert r["N"] == 96
for n in (1, 2, 8):
    for k in (-20, -10, 0, 10, 20):
        assert r["evaluate"](n, k) == reference(n, k)
    assert reference(n, -20) == (0, 0, 1)
with (HERE.parent / "results" / "grid.csv").open(encoding="ascii", newline="") as stream:
    header, *rows = csv.reader(stream)
assert header == ["rho", "support", "opposite", "zero_arm"] and len(rows) == 21
grid = {}
for k, row in enumerate(rows, -10):
    rho = F(k, 20)
    assert F(row[0]) == rho
    expected = reference(96, k)
    assert expected == r["evaluate"](96, k)
    assert row[1:] == [format(float(v), ".17g") for v in expected]
    grid[k] = expected
    if rho in anchors:
        errors = [abs(x-y) for x, y in zip(expected, anchors[rho], strict=True)]
        assert max(errors) <= F(1, 10**6)
        print(rho, "absolute differences", *(f"{float(e):.8g}" for e in errors))
assert grid[0][0] == grid[0][1] < F(1, 20)
for sign in (-1, 1):
    hits = [(k, name, grid[k][i]) for k in sorted(grid, key=abs) if sign*k > 0
            for i, name in enumerate(header[1:3]) if 20*grid[k][i] > 1]
    assert r["first"](grid, sign) == (hits[0] if hits else None)
    print("first", hits[0][:2] if hits else None)
    boundary = {k: (F(1, 20), F(1, 20), 0) for k in grid}
    assert r["first"](boundary, sign) is None
print("W2H_OK_M28")
