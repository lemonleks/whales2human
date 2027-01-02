import argparse
from collections import defaultdict
from fractions import Fraction
from itertools import accumulate
from math import ceil, floor, isfinite
from pathlib import Path
from random import Random
from runpy import run_path
from statistics import mean

import numpy as np


PHASE_STEPS = 2**53
TRIALS = 150


def moments(x, y):
    mx, my = mean(x), mean(y)
    u = [a - mx for a in x]
    v = [b - my for b in y]
    return (sum(a * a for a in u), sum(b * b for b in v),
            sum(a * b for a, b in zip(u, v)),
            sum(map(abs, u)), sum(map(abs, v)))


def raw_moments(x, y):
    n = len(x)
    sx, sy = sum(x), sum(y)
    return (sum(a * a for a in x) - sx * sx / n,
            sum(b * b for b in y) - sy * sy / n,
            sum(a * b for a, b in zip(x, y)) - sx * sy / n,
            sum(abs(n * a - sx) for a in x) / n,
            sum(abs(n * b - sy) for b in y) / n)


def corr_interval(x, y, get_moments, sqrt_interval):
    n = len(x)
    xvar, yvar, cov, xabs, yabs = get_moments(x, y)
    bx, by = 2 * xabs + n, 2 * yabs + n
    if xvar <= bx or yvar <= by:
        return Fraction(-1), Fraction(1), True
    bc = xabs + yabs + n
    lo = sqrt_interval((xvar - bx) * (yvar - by))[0]
    hi = sqrt_interval((xvar + bx) * (yvar + by))[1]
    a, b = cov - bc, cov + bc
    return max(Fraction(-1), a / (hi if a >= 0 else lo)), min(Fraction(1), b / (lo if b >= 0 else hi)), False


def lag_interval(matrix, lag, get_moments, sqrt_interval):
    columns = list(zip(*matrix))
    bands = [corr_interval(x, y, get_moments, sqrt_interval)
             for x, y in zip(columns, columns[lag:])]
    lo, hi, uncertain = zip(*bands)
    return mean(lo), mean(hi), sum(uncertain), len(bands)


def centered_bounds(dates, get_moments, sqrt_interval):
    by_contrast = defaultdict(list)
    for groups in dates.values():
        daily = defaultdict(list)
        for matrix in groups:
            one = lag_interval(matrix, 1, get_moments, sqrt_interval)
            for lag in (5, 2):
                other = lag_interval(matrix, lag, get_moments, sqrt_interval)
                daily[lag].append((len(matrix), one[0] - other[1], one[1] - other[0],
                                   one[2] + other[2], one[3] + other[3]))
        for lag, rows in daily.items():
            counts, lowers, uppers, fallback, terms = zip(*rows)
            size = sum(counts)
            by_contrast[lag].append((sum(n * a for n, a in zip(counts, lowers)) / size,
                                     sum(n * b for n, b in zip(counts, uppers)) / size,
                                     sum(fallback), sum(terms)))
    for lag in (5, 2):
        lo, hi, fallback, terms = zip(*by_contrast[lag])
        print(f"centered lag1-lag{lag}: [{float(mean(lo)):+.8f}, {float(mean(hi)):+.8f}]; "
              f"fallbacks {sum(fallback)}/{sum(terms)}")


def float_times(matrix):
    gaps = np.asarray(matrix, dtype=float)
    return np.column_stack((np.zeros(len(gaps)), np.cumsum(gaps, axis=1)))


def float_round(times, phases):
    shifted = times + np.array(phases)[:, None] / PHASE_STEPS + 0.5
    return np.diff(np.floor(shifted), axis=1)


def exact_times(matrix):
    prepared = []
    for row in matrix:
        clicks = accumulate(row, initial=Fraction(0))
        shifted = [t + Fraction(1, 2) for t in clicks]
        floors = [floor(t) for t in shifted]
        thresholds = [ceil((base + 1 - t) * PHASE_STEPS)
                      for base, t in zip(floors, shifted)]
        prepared.append((floors, thresholds))
    return prepared


def exact_round(times, phases):
    result = []
    for (floors, thresholds), phase in zip(times, phases):
        ticks = [base + (phase >= threshold) for base, threshold in zip(floors, thresholds)]
        result.append([b - a for a, b in zip(ticks, ticks[1:])])
    return result


def phase_scores(panel, prepare, quantize, contrast):
    prepared = [(day, prepare(exact)) for day, exact in panel]
    rng = Random(2314)
    values = []
    for _ in range(TRIALS):
        dates = defaultdict(list)
        for day, times in prepared:
            phases = [rng.randrange(PHASE_STEPS) for _ in range(len(times))]
            stat = contrast(quantize(times, phases))
            if not isfinite(stat):
                raise ValueError("Quantized correlation is undefined")
            dates[day].append((len(times), stat))
        values.append(mean(sum(n * value for n, value in groups) / sum(n for n, _ in groups)
                           for groups in dates.values()))
    print(f"phase lag1-lag5: {TRIALS} trials, [{min(values):+.8f}, {max(values):+.8f}]; "
          f"{sum(value <= 0 for value in values)} at or below zero")
    return values


def main():
    parser = argparse.ArgumentParser(description="Post hoc S02 quantization review checks")
    parser.add_argument("input", type=Path)
    parser.add_argument("--check", action="store_true", help="Use independent parser, moments and exact rounding")
    args = parser.parse_args()
    if args.check:
        check = run_path(str(Path(__file__).with_name("quantization-check.py")))
        panel = [(key[1], exact) for key, exact, _ in check["read_panel"](args.input)]
        get_moments, root = raw_moments, check["root_pair"]
        prepare, round_clicks = exact_times, exact_round

        def contrast(gaps):
            return check["point_contrast"](gaps, 5)
    else:
        frozen = run_path(str(Path(__file__).with_name("quantization.py")))
        groups, _, _ = frozen["read_groups"](args.input)
        panel = [(g["key"][1], g["exact"]) for g in groups]
        get_moments, root = moments, frozen["sqrt_interval"]
        prepare, round_clicks = float_times, float_round

        def contrast(gaps):
            return frozen["lag_point"](gaps, 1) - frozen["lag_point"](gaps, 5)
    dates = defaultdict(list)
    for day, exact in panel:
        dates[day].append(exact)
    print(f"panel: {len(panel)} groups / {sum(len(row) for _, row in panel)} calls / {len(dates)} dates")
    centered_bounds(dates, get_moments, root)
    phase_scores(panel, prepare, round_clicks, contrast)


if __name__ == "__main__":
    main()
