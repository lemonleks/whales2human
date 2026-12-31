"""Recompute positive normal binary64 crop equations with exact rational arithmetic."""
import csv
from fractions import Fraction as F
from hashlib import sha256
from itertools import islice
from math import floor
from pathlib import Path
import sys


def nearest(x):
    """Round a nonnegative rational to 53 significant binary bits, ties to even."""
    if not x:
        return F(0)
    assert x > 0
    e = x.numerator.bit_length() - x.denominator.bit_length()
    if F(2)**e > x:
        e -= 1
    assert -1022 <= e <= 1023
    unit = F(2)**(e-52)
    return round(x/unit)*unit


def exact(x):
    y = nearest(1000*x)
    return nearest(y*120), nearest(nearest(y*120000)/1000)


def verify(table):
    assert sha256(table.read_bytes()).hexdigest() == (
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    with table.open(encoding="utf8", newline="") as f:
        rows = list(islice(csv.DictReader(f), 218))
    assert len(rows) == 218 and all(r["Tag"] == "sw061b" for r in rows)
    h = F(1, 2)
    errors = {(m, label): [] for m in ("multiply", "sample") for label in ("start", "stop")}
    distinct = [0, 0]
    for r in rows:
        t, d = F(r["TsTo"]), F(r["Duration"])
        u, v = nearest(t), nearest(d)
        p, q = float(r["TsTo"]), float(r["Duration"])
        assert u == F(p) and v == F(q)
        for label, real, arg, native in (
                ("start", t-h, nearest(u-h), p-0.5),
                ("stop", t+d+h, nearest(nearest(u+v)+h), p+q+0.5)):
            a, b = exact(arg)
            assert a == F(native*1000*120) and b == F(native*1000*120000/1000)
            distinct[0] += a != b
            distinct[1] += floor(a) != floor(b)
            for name, value in [("multiply", a), ("sample", b)]:
                errors[name, label].append(value - 120000*real)
    for key, values in errors.items():
        print(*key, "error in frames", format(float(min(values)), ".9g"), format(float(max(values)), ".9g"))
    print("Endpoints checked, unequal before and after floor", 2*len(rows), *distinct)


def separate():
    # Earliest synthetic four-decimal TsTo at which the two operations differ.
    for i in range(5001, 200000001):
        arg = float(F(i, 10000))-0.5
        first = floor(arg*1000*120)
        second = floor(arg*1000*120000/1000)
        if first != second:
            a, b = exact(nearest(nearest(F(i, 10000))-F(1, 2)))
            assert (floor(a), floor(b)) == (first, second)
            print("Synthetic TsTo, first path, second path", format(i/10000, ".4f"), first, second)
            return
    print("No difference on synthetic grid through 20000 s")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("python3 -IB verify_ms.py S19A.csv")
    assert nearest(1+F(1, 2**53)) == 1
    assert nearest(1+F(3, 2**53)) == 1+F(1, 2**51)
    verify(Path(sys.argv[1]))
    separate()
