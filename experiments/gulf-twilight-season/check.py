"""Independent exact recount of the T-2802 twilight season comparison."""
import csv
from collections import Counter
from decimal import Decimal as D, ROUND_FLOOR
from fractions import Fraction as Q
import json
from math import isclose
from statistics import mean
import subprocess
import sys

BLOBS = (
    ("dep02_s1.csv", "013324691caaf2e826c33ae5d470e36985f3fcc7"),
    ("dep02_s3.csv", "83ffd5e7d92008293ad18a3fe368a0affbc44480"),
    ("dep02_s9_2.csv", "9fc6acf20189d05eb1e535e2ccf73e97da53f517"),
    ("dep04_s3.csv", "58a52a92dc6982f4d06494bd43940c86a54f8a39"),
    ("s6-near/dep04_s6.csv", "a6cf58c74f5835b1a6610dedda696ae5a0b7eb0f"),
)
OFFSETS = {-210, -150, -60, -45, -30, -15, 75, 135}


def load(name, blob, year):
    raw = subprocess.check_output(["git", "cat-file", "blob", blob])
    got = subprocess.check_output(["git", "hash-object", "--stdin"], input=raw).decode().strip()
    if got != blob:
        raise ValueError(f"Hash mismatch for {name}")
    records = []
    for offset, day, seconds, count, _, _, _, noise, _ in list(
        csv.reader(raw.decode("utf-8").splitlines())
    )[1:]:
        month = int(day[5:7])
        if int(day[:4]) == year and month in (1, 2, 4):
            records.append((day, D(offset) * 100, D(seconds), D(count), D(noise)))
    keys = Counter(day for day, *_ in records)
    admissible = Counter(
        (day, offset) for day, offset, seconds, count, noise in records
        if offset in OFFSETS and seconds.is_finite() and 4 <= seconds <= 12
        and count.is_finite() and count >= 0 and count == count.to_integral_value()
        and noise.is_finite()
    )
    complete = {
        day for day, rows in keys.items()
        if rows == 8 and all(admissible[day, offset] == 1 for offset in OFFSETS)
    }
    rejected = Counter(int(day[5:7] == "04") for day in keys if day not in complete)
    return [row for row in records if row[0] in complete], [rejected[0], rejected[1]]


def floor(value):
    return int(value.to_integral_value(rounding=ROUND_FLOOR))


def check_variant(tables, reported, minimum=3, duration=False, omit=""):
    yearly = {2019: [], 2020: []}
    totals = {2019: [[0, 0], [0, 0]], 2020: [[0, 0], [0, 0]]}
    support = True
    for (name, _), records in zip(BLOBS, tables):
        year = int(records[0][0][:4])
        count, retained, hit, retained_hit = [0, 0], [0, 0], [0, 0], [0, 0]
        sizes = [0, 0]
        contrasts = []
        records = [row for row in records if not omit or not row[0].startswith(omit)]
        for slot in OFFSETS:
            samples = [
                (int(day[5:7] == "04"), clicks >= minimum,
                 (floor(noise / 3), floor(seconds)) if duration else (floor(noise / 3),))
                for day, offset, seconds, clicks, noise in records if offset == slot
            ]
            bins = sorted({key for _, _, key in samples})
            numerator, denominator = Q(0), 0
            for key in bins:
                its = [[int(y) for p, y, k in samples if p == phase and k == key] for phase in range(2)]
                n = [len(values) for values in its]
                y = [sum(values) for values in its]
                retained_bin = min(n) >= 5
                sizes[int(retained_bin)] += 1
                for phase in range(2):
                    count[phase] += n[phase]
                    hit[phase] += y[phase]
                    if retained_bin:
                        retained[phase] += n[phase]
                        retained_hit[phase] += y[phase]
                if retained_bin:
                    weight = min(n)
                    denominator += weight
                    numerator += weight * (Q(y[1], n[1]) - Q(y[0], n[0]))
            if denominator:
                contrasts.append(numerator / denominator)

        raw = Q(hit[1], count[1]) - Q(hit[0], count[0]) if min(count) else None
        overlap = Q(retained_hit[1], retained[1]) - Q(retained_hit[0], retained[0]) if min(retained) else None
        matched = mean(contrasts) if len(contrasts) == 8 else None
        yearly[year].append((raw, overlap, matched))
        support = support and min(count) >= 80 and len(contrasts) == 8
        for phase in range(2):
            totals[year][phase][0] += retained[phase]
            totals[year][phase][1] += count[phase]
        reference = reported["detail"][name]
        assert [n // 8 for n in count] == reference["days"], name
        assert count == reference["rows"] and hit == reference["positive"], name
        assert retained == reference["kept"] and retained_hit == reference["kept_positive"], name
        assert sizes == [reference["sparse_bins"], reference["retained_bins"]], name
        check_equal([raw, overlap, matched], reference["delta"])

    coverage = all(5 * kept >= 3 * count for seasons in totals.values() for kept, count in seasons)
    assert {str(year): n for year, n in totals.items()} == reported["totals"]
    years = {
        year: [mean(values) if None not in values else None for values in zip(*rows)]
        for year, rows in yearly.items()
    }
    for year in years:
        check_equal(years[year], reported["yearly"][str(year)])
    pooled = [mean(values) if None not in values else None for values in zip(*years.values())]
    check_equal(pooled, reported["pooled"])
    verdict = "insufficient support"
    if support and coverage:
        verdict = "inconclusive"
        overlaps = [row[1] for row in years.values()]
        adjusted = [row[2] for row in years.values()]
        if min(adjusted) >= Q(1, 20) or max(adjusted) <= -Q(1, 20):
            verdict = "material residual"
        elif (min(overlaps) >= Q(1, 20) or max(overlaps) <= -Q(1, 20)) and max(map(abs, adjusted)) <= Q(1, 40):
            verdict = "attenuation"
    assert verdict == reported["verdict"], (verdict, reported["verdict"])
    return verdict


def check_equal(exact, reported):
    for left, right in zip(exact, reported):
        if left is None:
            assert right is None
        else:
            assert isclose(left, right, rel_tol=0, abs_tol=1e-12), (left, right)


if __name__ == "__main__":
    inputs = [load(name, blob, 2019 if "dep02" in name else 2020) for name, blob in BLOBS]
    tables, excluded = zip(*inputs)
    summary = json.loads(subprocess.check_output(
        [sys.executable, "-I", "experiments/gulf-twilight-season/score.py"]
    ))
    assert {name: counts for (name, _), counts in zip(BLOBS, excluded)} == summary["excluded"]
    primary = check_variant(tables, summary["primary"])
    five = check_variant(tables, summary["five"], minimum=5)
    check_variant(tables, summary["duration"], duration=True)
    omission = [
        check_variant(tables, summary["omits"][month], omit=month)
        for month in ("2019-01", "2019-02", "2020-01", "2020-02")
    ]
    stable = all(value in ("insufficient support", primary) for value in [five, *omission])
    assert summary["stable"] == stable
    print(f"Exact recount agrees on five blobs and seven comparisons. Verdict: {primary}.")
