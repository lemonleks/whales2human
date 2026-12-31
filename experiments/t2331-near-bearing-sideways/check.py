"""Independently select candidate issues and compute date errors."""
import math
import runpy
from collections import defaultdict
from decimal import Decimal
from itertools import permutations
from pathlib import Path
from statistics import mean

P = runpy.run_path(str(Path(__file__).with_name("score.py")))


def degrees(data, track, end):
    left, right = (data[track, k][1] for k in (end - 1, end))
    if left is None or right is None:
        return None
    offset = (right - left + 540) % 360 - 180
    if abs(offset) == 180:
        return None
    return left + offset / 2


def recalculate():
    original = {s: defaultdict(dict) for s in P["SEASONS"]}
    for season in original:
        for row in P["source"](season):
            file = original[season][row["recording"]]
            key = int(row["whale"]), int(row["minute"])
            if key in file:
                raise ValueError("duplicate key in check")
            file[key] = tuple(Decimal(row[k]) if row[k] else None for k in ("side", "bearing", "range"))
    fit_season = P["FIT"]
    fit_dates = {rec.split(".")[1][:8] for rec in original[fit_season]}
    replay = {p: {band: {} for band in P["STRATA"]} for p in ("fit", "evaluation")}
    for season, files in original.items():
        fit = season == fit_season
        group = replay["fit" if fit else "evaluation"]
        for rec, data in files.items():
            raw_date, raw_time = rec.split(".")[1].split("T")
            if raw_time[:6] >= "233000" or (not fit and raw_date in fit_dates):
                continue
            date = f"{raw_date[:4]}-{raw_date[4:6]}-{raw_date[6:]}"
            wh = sorted({i for i, _ in data})
            for m in range(5, 28):
                def val(i, t, col=0):
                    return data.get((i, t), (None,) * 3)[col]

                pair_bearing = {}
                for i in wh:
                    ranges = [val(i, t, 2) for t in (m - 2, m - 1)]
                    if None not in ranges and sum(ranges) <= 7000:
                        angle = degrees(data, i, m - 1)
                        if angle is not None:
                            pair_bearing[i] = angle
                for i, b in pair_bearing.items():
                    own = [val(i, t) for t in (m - 3, m - 2, m + 1, m + 2)]
                    if None in own:
                        continue
                    ranked = []
                    for j, a in pair_bearing.items():
                        gap = abs((a - b + 540) % 360 - 180)
                        if j != i and gap >= 5:
                            ranked.append((gap, j, a))
                    for gap, j, a in sorted(ranked):
                        band = "near" if gap < 15 else "wide"
                        key = rec, i, m
                        if key in group[band]:
                            continue
                        earlier = [val(j, t) for t in range(m - 5, m - 1)]
                        if None in earlier:
                            continue
                        old = degrees(data, j, m - 4)
                        if old is None:
                            continue
                        xy = [float(mean(earlier[:2])) * math.cos(math.radians(old - b)),
                              float(mean(earlier[2:])) * math.cos(math.radians(a - b))]
                        group[band][key] = (date, j, float(own[0]), float(own[1]), *xy, float(mean(own[2:])))
    return replay


def determinant(matrix):
    terms = []
    for cols in permutations(range(len(matrix))):
        sign = (-1) ** sum(a > b for j, a in enumerate(cols) for b in cols[j+1:])
        terms.append(sign * math.prod(matrix[i][j] for i, j in enumerate(cols)))
    return math.fsum(terms)


def grouped(rows):
    groups = defaultdict(list)
    for row in rows.values():
        groups[row[0]].append(row)
    return groups


def reference_fit(fitting, columns):
    if not fitting:
        return None
    parts = grouped(fitting)

    def cross(a, b):
        return sum(mean(row[a] * row[b] for row in part) for part in parts.values())

    gram = [[cross(a, b) for b in columns] for a in columns]
    main = determinant(gram)
    if not main:
        return None
    rhs = [cross(a, 6) for a in columns]
    return [determinant([[rhs[i] if j == k else value for j, value in enumerate(row)]
                         for i, row in enumerate(gram)]) / main for k in range(len(columns))]


def close(a, b):
    if not math.isclose(a, b, abs_tol=1e-9, rel_tol=1e-9):
        raise AssertionError((a, b))


def main():
    expected = P["load"]()
    alternative = recalculate()
    checked = 0
    for band in P["STRATA"]:
        for split in ("fit", "evaluation"):
            actual, reference = expected[split][band], alternative[split][band]
            if actual.keys() != reference.keys():
                raise AssertionError((band, split, len(actual), len(reference),
                                      next(iter(actual.keys() ^ reference.keys()))))
            for key, row in actual.items():
                other = reference[key]
                assert row[:2] == other[:2], key
                for a, b in zip(row[2:], other[2:]):
                    close(a, b)
            checked += len(reference)
        result = P["summarize"](expected["fit"][band], expected["evaluation"][band], band)
        columns = ((2, 3), (2, 3, 4), (2, 3, 5))
        fits = [reference_fit(alternative["fit"][band], c) for c in columns]
        evaluation = grouped(alternative["evaluation"][band])
        if result is None:
            assert not evaluation or any(f is None for f in fits)
            continue
        betas, dates = result
        for beta, ref in zip(betas, fits):
            for a, b in zip(beta, ref):
                close(a, b)
        for date, rows in evaluation.items():
            n, loss = dates[date]
            assert len(rows) == n
            for coefficient, c, value in zip(fits, columns, loss):
                err = mean((row[-1] - sum(row[k] * b for k, b in zip(c, coefficient))) ** 2 for row in rows)
                close(value, err)
    print(f"INDEPENDENT CHECK PASS: {checked} matched issues across both strata and partitions")


if __name__ == "__main__":
    main()
