"""Independently rebuild the windows and verify exact conditional repeat scores."""

import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from itertools import permutations, product
from pathlib import Path
from statistics import mean


def read(path, digest):
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != digest:
        raise ValueError(f"Unexpected digest for {path.name}")
    return list(csv.DictReader(content.decode("utf-8-sig").splitlines()))


def inventory(folder):
    index = read(folder / "times.csv",
                 "8a3c75b2b22ca31cbd407d175183861f3b52398fb1b7198bf5cf2c0f97ddce01")
    catalogue = read(folder / "pacific_coda_data.csv",
                     "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf")
    references = [int(row["row"]) for row in index]
    assert len(catalogue) == 24237 and len(references) == len(set(references)) == 16219
    assert all(1 <= n <= len(catalogue) for n in references)
    bad = set(row["time"][:10] for row in index if row["gaps"] == "doubled")
    dates = defaultdict(list)
    for row, ref in zip(index, references):
        source = catalogue[ref - 1]
        assert source["coda_number"] == row["coda_number"]
        date = row["time"][:10]
        if date in bad or date[:4] >= "2013" or row["note"] == "year differs":
            continue
        assert date == source["date"] and int(date[:4]) == int(source["year"])
        hours, minutes, seconds = map(int, row["time"][11:19].split(":"))
        stamp = 3600 * hours + 60 * minutes + seconds
        gaps = [source[f"ICI{k}"] for k in range(1, 31)]
        dates[date].append((stamp, source["coda_type"], int(source["nclicks"]), gaps, row["note"]))
    return dates


def assemble(rows_by_date, mode, eligible):
    sessions = deleted = 0
    kept_days = {}
    for date in sorted(rows_by_date):
        if mode == "coarse_period" and "1992-06-01" <= date <= "1993-04-30":
            continue
        stamps, accepted = defaultdict(list), []
        parse = Decimal if mode == "decimal" else float
        boundary = parse("0.001")
        for time, label, clicks, gaps, note in sorted(rows_by_date[date], key=lambda row: row[0]):
            if mode == "click_count" and note == "click count differs":
                continue
            vector = list(map(parse, gaps))
            duplicate = False
            if mode != "no_thin" and clicks >= 4:
                for old_time, old_clicks, old_vector in reversed(accepted[-30:]):
                    if time - old_time > 2:
                        break
                    if (old_clicks == clicks
                            and max(abs(vector[i] - old_vector[i]) for i in range(30)) <= boundary):
                        duplicate = True
                        break
            if duplicate:
                deleted += 1
            else:
                accepted.append((time, clicks, vector))
                stamps[time].append(label)
        times = sorted(stamps)
        if times:
            sessions += 1 + sum(b - a > 300 for a, b in zip(times, times[1:]))
        labels = {t: stamps[t][0] for t in times if len(stamps[t]) == 1 and stamps[t][0] not in {"", "#N/A"}}
        edges = {i for i, (a, b) in enumerate(zip(times, times[1:]))
                 if b - a <= 10 and a in labels and b in labels}
        if len(edges) < 20 or (eligible is not None and date not in eligible):
            continue
        windows = []
        position = 0
        while position < len(times):
            finish = position
            while finish in edges:
                finish += 1
            for start in range(position, finish - 4, 6):
                selected = times[start:start + 6]
                windows.append((selected, tuple(labels[t] for t in selected)))
            position = finish + 1
        kept_days[date] = (len(edges), windows)
    return sessions, deleted, kept_days


def repeats(order):
    return sum(order[k] == order[k + 1] for k in range(5))


def classes(times, order):
    labels = sorted(set(order))
    actual_sums = tuple(sum(t for t, label in zip(times, order) if label == test) for test in labels)
    unordered_pool = set(permutations(order))
    allowed = [candidate for candidate in unordered_pool
               if tuple(sum(t for t, label in zip(times, candidate) if label == test)
                        for test in labels) == actual_sums]
    return allowed, unordered_pool


def reconcile(assembled, forecast):
    sessions, deleted, days = assembled
    assert sessions == forecast["sessions"] and deleted == forecast["exclusions"].get("thin", 0)
    assert len(days) == forecast["eligible_dates"] and sum(n for n, _ in days.values()) == forecast["eligible_pairs"]
    daily_exact, effects = {}, {}
    count_sizes = Counter()
    info_total, info_repeats, info_null, info_static = 0, 0, Fraction(), Fraction()
    below = tied = 0
    for date, (_, windows) in days.items():
        numbers, informative = [], []
        for times, observed in windows:
            allowed, all_orders = classes(times, observed)
            conditional = [repeats(order) for order in allowed]
            row = (repeats(observed), Fraction(sum(conditional), len(conditional)),
                   Fraction(sum(map(repeats, all_orders)), len(all_orders)))
            count_sizes[str(len(allowed))] += 1
            numbers.append(row)
            if min(conditional) != max(conditional):
                informative.append(row)
                below += row[0] < row[1]
                tied += row[0] == row[1]
        if not numbers:
            continue
        full = tuple(map(sum, zip(*numbers)))
        part = tuple(map(sum, zip(*informative)))
        daily_exact[date] = [len(numbers), list(map(str, full)), len(informative), list(map(str, part))]
        if informative:
            info_total += len(informative)
            info_repeats += part[0]
            info_null += part[1]
            info_static += part[2]
            effects[date] = (part[0] - part[1]) / (5 * len(informative))
    encoded = json.dumps(daily_exact, separators=(",", ":")).encode()
    assert hashlib.sha256(encoded).hexdigest() == forecast["daily_exact_sha256"]
    assert sum(count_sizes.values()) == forecast["windows"] and dict(count_sizes) == forecast["support_sizes"]
    assert info_total == forecast["informative_windows"] and len(effects) == forecast["informative_dates"]
    assert (below, tied) == (forecast["below_null_informative"], forecast["tied_null_informative"])
    assert list(map(str, (info_repeats, info_null, info_static))) == forecast["informative_repeat_totals"]
    if effects:
        assert str(mean(effects.values())) == forecast["exact_effect"]
    return effects


def synthetic_check():
    baseline = tuple("AABBBA")
    clock = tuple(range(6))
    allowed, _ = classes(clock, baseline)
    brute = []
    for assignment in product("AB", repeat=6):
        times_of_a = [offset for offset, label in enumerate(assignment) if label == "A"]
        if len(times_of_a) != 3 or sum(times_of_a) != 6:
            continue
        likelihood = Fraction(1)
        for offset, label in enumerate(assignment):
            odds = 2 ** offset
            likelihood *= Fraction(odds if label == "A" else 1, 1 + odds)
        brute.append((assignment, likelihood))
    assert set(allowed) == {order for order, _ in brute}
    assert len({likelihood for _, likelihood in brute}) == 1
    assert max(map(repeats, allowed)) > min(map(repeats, allowed))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    args = parser.parse_args()
    published = json.loads(Path(__file__).with_name("result.json").read_text(encoding="utf-8"))
    grouped = inventory(args.input_dir)
    primary = assemble(grouped, "primary", None)
    assert len(primary[2]) == 51 and sum(n for n, _ in primary[2].values()) == 5409
    effects = reconcile(primary, published["primary"])
    signs = Counter((value > 0) - (value < 0) for value in effects.values())
    assert (signs[1], signs[-1], signs[0]) == (3, 4, 1)
    assert effects["2000-11-07"] == 0
    print("Informative dates: 3 above, 4 below, 1 tied (2000-11-07)")
    for mode, comparison in published["sensitivity"].items():
        reconcile(assemble(grouped, mode, primary[2]), comparison)
    synthetic_check()
    print("CHECK_PASS drift-conditioned exact scores and four extraction sensitivities")


if __name__ == "__main__":
    main()
