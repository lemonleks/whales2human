"""Compare observed adjacent type repeats with exact clock-conditioned orders."""

import argparse
import csv
import hashlib
import json
import random
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
from itertools import groupby, pairwise
from pathlib import Path
from statistics import mean

HASHES = {
    "times.csv": "8a3c75b2b22ca31cbd407d175183861f3b52398fb1b7198bf5cf2c0f97ddce01",
    "pacific_coda_data.csv": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
}
YEARS = ["1985", "1987", "1989", "1991", "1995", "1999", "2000"]


def read_inputs(folder):
    tables = {}
    for name, digest in HASHES.items():
        path = folder / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected digest for {name}")
        with path.open(encoding="utf-8-sig", newline="") as handle:
            tables[name] = list(csv.DictReader(handle))
    clock, source = tables["times.csv"], tables["pacific_coda_data.csv"]
    keys = {int(row["row"]) for row in clock}
    if (len(clock), len(source), len(keys)) != (16219, 24237, 16219):
        raise ValueError("Unexpected input size or duplicate join key")
    if min(keys) < 1 or max(keys) > len(source):
        raise ValueError("Out-of-range join key")
    return clock, source


def extract(clock, source, mode):
    doubled = {row["time"][:10] for row in clock if row["gaps"] == "doubled"}
    skipped = Counter()
    records = defaultdict(list)
    number = Decimal if mode == "decimal" else float
    limit = number("0.001")
    for row in clock:
        item = source[int(row["row"]) - 1]
        if row["coda_number"] != item["coda_number"]:
            raise ValueError("Join disagrees on coda_number")
        when = datetime.fromisoformat(row["time"])
        date = when.date().isoformat()
        if date in doubled:
            skipped["doubled_day"] += 1
            continue
        if when.year >= 2013:
            skipped["coarse_year"] += 1
            continue
        if row["note"] == "year differs":
            skipped["year_mismatch"] += 1
            continue
        if date != item["date"] or int(item["year"]) != when.year:
            raise ValueError("Join disagrees on date or year")
        if mode == "click_count" and row["note"] == "click count differs":
            skipped["click_count_mismatch"] += 1
            continue
        if mode == "coarse_period" and "1992-06-01" <= date <= "1993-04-30":
            skipped["coarse_period"] += 1
            continue
        sec = when.hour * 3600 + when.minute * 60 + when.second
        ici = tuple(number(item[f"ICI{i}"]) for i in range(1, 31))
        records[date].append((sec, item["coda_type"], int(item["nclicks"]), ici))

    runs, pairs = defaultdict(list), Counter()
    sessions = 0
    tails = Counter()
    for date, rows in sorted(records.items()):
        kept = []
        for current in sorted(rows, key=lambda row: row[0]):
            sec, _, clicks, ici = current
            if mode != "no_thin" and clicks >= 4 and any(
                sec - prior[0] <= 2 and clicks == prior[2]
                and all(abs(a - b) <= limit for a, b in zip(ici, prior[3]))
                for prior in kept[-30:]
            ):
                skipped["thin"] += 1
                continue
            kept.append(current)

        run = []
        prev = None
        for sec, grouped in groupby(kept, key=lambda row: row[0]):
            types = [item[1] for item in grouped]
            if prev is None or sec - prev > 300:
                sessions += 1
            prev = sec
            if len(types) != 1 or types[0] in {"", "#N/A"}:
                skipped["tie_stamps" if len(types) != 1 else "untyped_stamps"] += 1
                if run:
                    runs[date].append(run)
                run = []
                continue
            if run and sec - run[-1][0] > 10:
                runs[date].append(run)
                run = []
            run.append((sec, types[0]))
        if run:
            runs[date].append(run)
        for seq in runs[date]:
            pairs[date] += len(seq) - 1
            tails[date] += len(seq) % 6
        skipped["retained_rows"] += len(kept)
    return runs, pairs, sessions, skipped, tails


def orders(counts, length):
    if length == 0:
        yield ()
        return
    for label in counts:
        if counts[label]:
            counts[label] -= 1
            for suffix in orders(counts, length - 1):
                yield (label, *suffix)
            counts[label] += 1


def sums(labels, offsets):
    totals = defaultdict(int)
    for label, offset in zip(labels, offsets):
        totals[label] += offset
    return totals


def repeat_count(labels):
    return sum(left == right for left, right in pairwise(labels))


def summarize_window(window):
    offsets = [sec - window[0][0] for sec, _ in window]
    labels = [label for _, label in window]
    target = sums(labels, offsets)
    counts = Counter(labels)
    drift, static = Counter(), Counter()
    for order in orders(counts, len(labels)):
        n = repeat_count(order)
        static[n] += 1
        if sums(order, offsets) == target:
            drift[n] += 1
    return repeat_count(labels), drift, static


def expected(histogram):
    return Fraction(sum(value * count for value, count in histogram.items()), histogram.total())


def score(clock, source, mode, allowed=None, audit=None):
    runs, pairs, sessions, skipped, tails = extract(clock, source, mode)
    dates = [date for date in sorted(pairs) if pairs[date] >= 20 and (allowed is None or date in allowed)]
    years = sorted({date[:4] for date in dates})
    if mode == "primary" and (sessions, len(dates), sum(pairs[d] for d in dates), years) != (247, 51, 5409, YEARS):
        raise ValueError("Pinned input did not reproduce the parent inventory")
    daily, informative_daily = {}, {}
    support_sizes = Counter()
    below = tied = tails_count = 0
    totals = [0, Fraction(), Fraction()]
    for date in dates:
        all_scores, informative = [], []
        tails_count += tails[date]
        for run in runs[date]:
            for start in range(0, len(run) - 5, 6):
                window = run[start:start + 6]
                observed, drift, static = summarize_window(window)
                null = expected(drift)
                static_null = expected(static)
                support_sizes[drift.total()] += 1
                all_scores.append((observed, null, static_null))
                if len(drift) > 1:
                    informative.append((observed, null, static_null))
                    totals[0] += observed
                    totals[1] += null
                    totals[2] += static_null
                    below += observed < null
                    tied += observed == null
                if audit is not None and observed <= null:
                    audit.append({"date": date, "stamp_seconds": [stamp for stamp, _ in window],
                                  "observed_repeats": observed, "null_repeats": str(null),
                                  "informative": len(drift) > 1})
        if all_scores:
            daily[date] = (len(all_scores), tuple(map(sum, zip(*all_scores))))
        if informative:
            informative_daily[date] = (len(informative), tuple(map(sum, zip(*informative))))

    exact_payload = json.dumps({
        date: [n, [str(x) for x in sums_all], informative_daily.get(date, (0, ()))[0],
               [str(x) for x in informative_daily.get(date, (0, ()))[1]]]
        for date, (n, sums_all) in daily.items()
    }, separators=(",", ":"))
    day_exact = hashlib.sha256(exact_payload.encode()).hexdigest()
    rates = {
        date: tuple(Fraction(value, n * 5) for value in sums_all)
        for date, (n, sums_all) in informative_daily.items()
    }
    effects = {date: obs - null for date, (obs, null, _) in rates.items()}
    window_count = sum(n for n, _ in daily.values())
    n_info = sum(n for n, _ in informative_daily.values())
    out = {
        "sessions": sessions, "eligible_dates": len(dates), "eligible_pairs": sum(pairs[d] for d in dates),
        "exclusions": dict(skipped), "tail_stamps": tails_count, "windows": window_count,
        "all_window_dates": len(daily), "informative_windows": n_info,
        "fixed_score_windows": window_count - n_info, "support_sizes": dict(sorted(support_sizes.items())),
        "below_null_informative": below, "tied_null_informative": tied,
        "informative_repeat_totals": [str(value) for value in totals],
        "daily_exact_sha256": day_exact,
    }
    if daily:
        out["all_rates"] = [float(mean(Fraction(totals[i], n * 5) for n, totals in daily.values()))
                            for i in range(3)]
    info_years = sorted({date[:4] for date in effects})
    out["informative_dates"] = len(effects)
    out["informative_years"] = len(info_years)
    out["verdict"] = "inconclusive"
    if not effects:
        return out, set(dates)

    by_year = {year: [v for d, v in effects.items() if d[:4] == year] for year in info_years}
    year_totals = {year: sum(values) for year, values in by_year.items()}
    rng = random.Random(20261229)
    draws = []
    for _ in range(10000):
        drawn = rng.choices(info_years, k=len(info_years))
        draws.append(sum(year_totals[year] for year in drawn) / sum(len(by_year[year]) for year in drawn))
    draws.sort()
    lower, upper = draws[249], draws[9749]
    largest = min(effects, key=lambda date: (-informative_daily[date][0], date))
    deletion = [v for d, v in effects.items() if d != largest]
    omit_date = mean(deletion) if deletion else None
    omit_year = {year: mean(v for d, v in effects.items() if d[:4] != year)
                 for year in info_years if len(info_years) > 1}
    gain = mean(effects.values())
    positive = sum(value > 0 for value in effects.values())
    out.update({
        "primary_rates": [float(mean(values)) for values in zip(*rates.values())],
        "effect": float(gain), "exact_effect": str(gain),
        "positive_dates": positive, "interval": [float(lower), float(upper)],
        "by_year": {year: [len(by_year[year]), float(mean(by_year[year]))] for year in info_years},
        "omit_largest_date": float(omit_date) if omit_date is not None else None,
        "largest_date_windows": informative_daily[largest][0],
        "omit_year": {year: float(value) for year, value in omit_year.items()},
    })
    if n_info >= 30 and len(effects) >= 10 and len(info_years) >= 4:
        passes = (gain >= Fraction(3, 100) and 4 * positive >= 3 * len(effects)
                  and lower > 0 and omit_date > 0 and min(omit_year.values()) > 0)
        out["verdict"] = "supported" if passes else "not supported"
    return out, set(dates)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("--audit", type=Path, help="Private at-or-below-null window inventory")
    args = parser.parse_args()
    clock, source = read_inputs(args.input_dir)
    audit = [] if args.audit is not None else None
    primary, dates = score(clock, source, "primary", audit=audit)
    sensitivities = {mode: score(clock, source, mode, dates)[0]
                     for mode in ("no_thin", "decimal", "click_count", "coarse_period")}
    if args.audit is not None:
        args.audit.write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"primary": primary, "sensitivity": sensitivities}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
