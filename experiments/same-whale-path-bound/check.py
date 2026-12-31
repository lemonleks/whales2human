"""Replay the bound in plan.md with the public, pinned #4395 summaries."""

from dataclasses import dataclass
from decimal import Decimal as D
from fractions import Fraction
import hashlib
from itertools import product
import re
import subprocess

BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
REPORT = "7f7e518a0e5aa0f525946db4ec02e263eac567a6"
PRIOR_PLAN = "33e930096bcaf5a9eecc24979b3952daaa54b726"
SPEED = 10
ROUNDING = D("0.0005")
PRIMARY = (25, 1400, 10)


@dataclass(frozen=True)
class Band:
    hour: int
    pairs: int
    line_max: D
    hold_median: D
    hold_max: D

    @property
    def median_lower(self):
        return self.hold_median - ROUNDING

    @property
    def max_lower(self):
        return self.hold_max - ROUNDING

    @property
    def line_upper(self):
        return self.line_max + ROUNDING


def pinned_text(filename, digest):
    relative = f"experiments/one-whale-clock/{filename}"
    body = subprocess.check_output(["git", "show", f"{BASE}:{relative}"])
    header = f"blob {len(body)}\0".encode("ascii")
    if hashlib.sha1(header + body).hexdigest() != digest:
        raise ValueError(f"Pinned Git blob mismatch for {relative}")
    return body.decode("utf-8")


def read_bands(report):
    bands = []
    pair_total = None
    for line in report.splitlines():
        fields = [field.strip() for field in line.strip("|").split("|")]
        if len(fields) != 9 or fields[0] not in ("1", "2", "3", "4", "5", "6", "All"):
            continue
        first, pairs, _, _, line_max, hold_median, _, hold_max, _ = fields
        if first == "All":
            pair_total = int(pairs)
        else:
            bands.append(Band(int(first), int(pairs), D(line_max), D(hold_median), D(hold_max)))
    if [band.hour for band in bands] != list(range(1, 7)):
        raise ValueError("Expected exactly one row for each of the six bands")
    if sum(band.pairs for band in bands) != pair_total:
        raise ValueError("Hourly counts do not match the published total")
    return bands


def ceiling(spacing, sound, mark):
    return D(2000 * spacing) / (sound - SPEED) + 4 * mark


def classify(band, cap):
    median_exceeds = band.median_lower > cap
    if median_exceeds:
        return True, (band.pairs + 1) // 2
    return False, int(band.max_lower > cap)


def frontier(band, spacing, sound, mark):
    rate_free_error = band.median_lower
    spacing_limit = (rate_free_error - 4 * mark) * (sound - SPEED) / 2000
    mark_limit = (rate_free_error - ceiling(spacing, sound, 0)) / 4
    return spacing_limit, mark_limit


def exact_check(report, bands, settings):
    # Read by row pattern and compare both inequalities after clearing denominators.
    row = re.compile(
        r"^\| ([1-6]) \| (\d+) \| (?:\d+\.\d{3} \| ){2}"
        r"(\d+\.\d{3}) \| (\d+\.\d{3}) \| "
        r"\d+\.\d{3} \| (\d+\.\d{3}) \| \d+ \|$", re.MULTILINE
    )
    other_rows = row.findall(report)
    if len(other_rows) != len(bands):
        raise ValueError("Independent table extraction missed a row")
    for other, band in zip(other_rows, bands):
        hour, count, line_max, median, maximum = other
        independent_fields = (
            int(hour), int(count), Fraction(line_max), Fraction(median), Fraction(maximum)
        )
        if independent_fields != (
            band.hour, band.pairs, band.line_max, band.hold_median, band.hold_max
        ):
            raise ValueError("Independent table extraction disagrees")
        half_step = Fraction(1, 2000)
        for spacing, sound, mark in settings:
            relative_speed = sound - SPEED
            required = 2000 * spacing + 4 * mark * relative_speed
            median_slack = (Fraction(median) - half_step) * relative_speed - required
            max_slack = (Fraction(maximum) - half_step) * relative_speed - required
            certified = -(-int(count) // 2) if median_slack > 0 else int(max_slack > 0)
            if (median_slack > 0, certified) != classify(band, ceiling(spacing, sound, mark)):
                raise ValueError("Exact check disagrees on an exceedance certificate")
            offset_excess = max(Fraction(0), median_slack / relative_speed)
            decimal_excess = max(D(0), band.median_lower - ceiling(spacing, sound, mark))
            if abs(offset_excess - Fraction(decimal_excess)) > Fraction(1, 10**23):
                raise ValueError("Exact check disagrees on unexplained discrepancy")
            spacing_limit, mark_limit = frontier(band, spacing, sound, mark)
            exact_spacing = (Fraction(median) - half_step - 4 * mark) * relative_speed / 2000
            exact_mark = Fraction(median) / 4 - half_step / 4 - Fraction(500 * spacing, relative_speed)
            if max(abs(exact_spacing - Fraction(spacing_limit)),
                   abs(exact_mark - Fraction(mark_limit))) > Fraction(1, 10**23):
                raise ValueError("Exact check disagrees on a frontier")
    print("Independent exact replay agrees on all band and sensitivity certificates.")


def synthetic_checks():
    # Separation 1 m and effective sound speed 1,000 m/s allow ±1 ms.
    # Mark errors of ±1 ms per device allow observable lags of ±3 ms.
    # The anchor and late lag can be at opposite endpoints.
    cap = ceiling(1, 1010, 1)
    if cap != 6:
        raise ValueError("Wrong worst-case lag difference")
    tests = (
        (Band(1, 10, D(0), D("6.0005"), D("6.0005")), (False, 0)),
        (Band(1, 10, D(0), D("6.0005"), D("6.0010")), (False, 1)),
        (Band(1, 10, D(0), D("6.0010"), D("6.0010")), (True, 5)),
        (Band(1, 11, D(0), D("6.0010"), D("6.0010")), (True, 6)),
    )
    if any(classify(band, cap) != expected for band, expected in tests):
        raise ValueError("Strict boundary or median-count check failed")


def display_limit(limit):
    return f"{limit:.3f}" if limit > 0 else "none"


def main():
    synthetic_checks()
    pinned_text("plan.md", PRIOR_PLAN)
    report = pinned_text("README.md", REPORT)
    bands = read_bands(report)
    settings = tuple(product((15, 25, 50), (1400, 1500), (0, 5, 10, 25)))
    exact_check(report, bands, settings)
    spacing, sound, mark = PRIMARY
    cap = ceiling(*PRIMARY)
    print(f"Primary fixed-lag ceiling: {cap:.3f} ms")
    print("hour pairs hold-median hold-max line-max-upper certified unexplained-ms "
          "conditional-ms/h spacing-bound-m mark-bound-ms")
    decisions = []
    for band in bands:
        median_exceeds, count = classify(band, cap)
        decisions.append((median_exceeds, count))
        excess = max(D(0), band.median_lower - cap)
        rate = excess / (band.hour + D("0.5"))
        spacing_limit, mark_limit = frontier(band, spacing, sound, mark)
        print(f"{band.hour} {band.pairs} {band.hold_median:.3f} {band.hold_max:.3f} "
              f"{band.line_upper:.4f} {count} {excess:.3f} {rate:.3f} "
              f"{display_limit(spacing_limit)} {display_limit(mark_limit)}")

    median_bands = sum(median_exceeds for median_exceeds, _ in decisions)
    certified = sum(count for _, count in decisions)
    pairs = sum(band.pairs for band in bands)
    print(f"Primary: {median_bands} median violations, at least {certified}/{pairs} links")
    print("Hour omissions (omitted hour, median violations, certified/retained):")
    for band, (median_exceeds, count) in zip(bands, decisions):
        print(f"{band.hour} {median_bands - median_exceeds} {certified - count}/{pairs - band.pairs}")
    print("Sensitivity (spacing-m sound-m/s mark-ms ceiling-ms median-violations certified):")
    for setting in settings:
        budget = ceiling(*setting)
        classifications = [classify(band, budget) for band in bands]
        print(*setting, f"{budget:.3f}", sum(flag for flag, _ in classifications),
              sum(count for _, count in classifications))
    sufficient = median_bands >= 2 and median_bands - decisions[-1][0] >= 2
    print("Verdict:", "equal-rate direct-path rival insufficient" if sufficient else "inconclusive")


if __name__ == "__main__":
    main()
