import csv
import hashlib
import math
import statistics
import sys
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

PIN = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
SCALE = 10**30
ABSENT = {"", "#N/A", "#N/A N/A", "#NA", "-1.#IND", "-1.#QNAN", "1.#IND", "1.#QNAN", "<NA>", "N/A", "NA", "NULL", "NaN", "n/a", "nan", "null"}


def as_ms(s):
    return Fraction(Decimal(s)) * 1000


def root_pair(q):
    if q <= 0:
        return Fraction(0), Fraction(0)
    v = q.numerator * SCALE * SCALE // q.denominator
    lo = math.isqrt(v)
    if lo * lo * q.denominator == q.numerator * SCALE * SCALE:
        return Fraction(lo, SCALE), Fraction(lo, SCALE)
    return Fraction(lo, SCALE), Fraction(lo + 1, SCALE)


def independent_corr_range(x, y):
    n = len(x)
    cx = sum(x, Fraction(0)) / n
    cy = sum(y, Fraction(0)) / n
    xdev = [a - cx for a in x]
    ydev = [a - cy for a in y]
    vx = sum((a * a for a in xdev), Fraction(0))
    vy = sum((a * a for a in ydev), Fraction(0))
    cross = sum((a * b for a, b in zip(xdev, ydev)), Fraction(0))
    xradius = 4 * sum((abs(a) for a in xdev), Fraction(0)) + 4 * n
    yradius = 4 * sum((abs(a) for a in ydev), Fraction(0)) + 4 * n
    cradius = 4 * (sum((abs(a) for a in xdev), Fraction(0)) + sum((abs(a) for a in ydev), Fraction(0))) + 4 * n
    minx, maxx = max(Fraction(0), vx - xradius), vx + xradius
    miny, maxy = max(Fraction(0), vy - yradius), vy + yradius
    if minx == 0 or miny == 0:
        return Fraction(-1), Fraction(1), True
    nmin, nmax = cross - cradius, cross + cradius
    denom_min = root_pair(minx * miny)[0]
    denom_max = root_pair(maxx * maxy)[1]
    left = nmin / (denom_max if nmin >= 0 else denom_min)
    right = nmax / (denom_min if nmax >= 0 else denom_max)
    return max(Fraction(-1), left), min(Fraction(1), right), False


def read_panel(file):
    if hashlib.sha256(file.read_bytes()).hexdigest() != PIN:
        raise SystemExit("S02 checksum mismatch")
    blocks = defaultdict(list)
    with file.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            date = row.get("date", "")
            if date in ABSENT or len(date) != 10:
                continue
            try:
                nclick = int(float(row["nclicks"]))
                if nclick < 5 or nclick > 10:
                    continue
                src = [row["ICI" + str(i)] for i in range(1, nclick)]
                raw_float = list(map(float, src))
                raw_exact = [as_ms(s) for s in src]
            except (KeyError, ValueError, TypeError, ArithmeticError):
                continue
            if any(not math.isfinite(z) or z <= 0 for z in raw_float):
                continue
            key = tuple(None if row.get(name, "") in ABSENT else row.get(name)
                        for name in ("loc", "date", "clan_name", "coda_type")) + (nclick,)
            blocks[key].append((raw_float, raw_exact))
    panel = []
    for key, observations in blocks.items():
        width = len(observations[0][0])
        medians = [statistics.median(obs[0][j] for obs in observations) for j in range(width)]
        kept = [(floats, exact) for floats, exact in observations
                if all(abs(floats[j] / medians[j] - 1) <= 0.5 for j in range(width))]
        if len(kept) < 8:
            continue
        floats = [r[0] for r in kept]
        if any(len({r[j] for r in floats}) < 2 for j in range(width)):
            continue
        means = [sum(r[j] for r in floats) / len(floats) for j in range(width)]
        if width < 6 or max(means) / min(means) >= 1.3:
            continue
        panel.append((key, [r[1] for r in kept], floats))
    return panel


def lag_band(matrix, distance):
    width = len(matrix[0])
    result = []
    for j in range(width - distance):
        result.append(independent_corr_range([r[j] for r in matrix], [r[j + distance] for r in matrix]))
    return (sum((r[0] for r in result), Fraction(0)) / len(result),
            sum((r[1] for r in result), Fraction(0)) / len(result),
            sum(r[2] for r in result))


def contrast_band(matrix, farther):
    near, far = lag_band(matrix, 1), lag_band(matrix, farther)
    return near[0] - far[1], near[1] - far[0], near[2] + far[2]


def point_corr(x, y):
    n = len(x)
    cx = sum(x) / n
    cy = sum(y) / n
    xx = sum((v-cx)**2 for v in x)
    yy = sum((v-cy)**2 for v in y)
    xy = sum((a-cx)*(b-cy) for a,b in zip(x,y))
    return xy / math.sqrt(xx*yy)


def point_contrast(matrix, farther):
    width = len(matrix[0])
    def lag(d):
        return sum(point_corr([r[j] for r in matrix], [r[j+d] for r in matrix])
                   for j in range(width-d)) / (width-d)
    return lag(1)-lag(farther)


def main(path):
    panel = read_panel(Path(path))
    dates = sorted({key[1] for key, _, _ in panel})
    print(f"independent eligibility: {len(panel)} groups / {sum(len(x) for _,x,_ in panel)} calls / {len(dates)} dates")
    for farther in (5, 2):
        date = {}
        uncertain = 0
        for day in dates:
            gs = [(m, f) for key,m,f in panel if key[1] == day]
            den = sum(len(m) for m,_ in gs)
            low = high = 0
            value = 0.0
            for m, f in gs:
                band = contrast_band(m, farther)
                low += len(m) * band[0]
                high += len(m) * band[1]
                uncertain += band[2]
                value += len(m) * point_contrast(f, farther)
            date[day] = (low/den, high/den, value/den)
        lo = sum((date[d][0] for d in dates), Fraction(0)) / len(dates)
        hi = sum((date[d][1] for d in dates), Fraction(0)) / len(dates)
        est = sum(date[d][2] for d in dates) / len(dates)
        terms = sum((len(matrix[0]) - 1) + (len(matrix[0]) - farther) for _, matrix, _ in panel)
        print(f"independent lag1-lag{farther}: point {est:+.8f}; certified [{float(lo):+.8f}, {float(hi):+.8f}]; unguaranteed denominator pairs {uncertain}/{terms}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python -I experiments/inner-clock/quantization-check.py S02.csv")
    main(sys.argv[1])
