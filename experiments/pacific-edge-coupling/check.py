"""Recount tau-b with contingency counts and rebuild matched donor forecasts."""
from collections import Counter, defaultdict
from datetime import date
from math import comb, isclose, sqrt
from pathlib import Path
from runpy import run_path
import sys


def recount(rows):
    table = Counter((g[0] / g[1], g[-1] / g[-2]) for _, g, _ in rows)
    x_counts, y_counts = Counter(), Counter()
    for (x, y), n in table.items():
        x_counts[x] += n
        y_counts[y] += n
    x_ties = sum(comb(n, 2) for n in x_counts.values())
    y_ties = sum(comb(n, 2) for n in y_counts.values())
    both = sum(comb(n, 2) for n in table.values())
    total = comb(len(rows), 2)
    product = (total - x_ties) * (total - y_ties)
    untied = total - x_ties - y_ties + both
    discordant = sum(n * m for (x, y), n in table.items()
                     for (a, b), m in table.items() if x < a and y > b)
    concordant = untied - discordant
    tau = (untied - 2 * discordant) / sqrt(product) if product else None
    return tau, (concordant, discordant, x_ties - both, y_ties - both, both)


def day_weighted(entries):
    daily = defaultdict(list)
    for key, _, losses in entries:
        daily[key[0]].append(losses)
    total = [0.0] * 3
    for losses in daily.values():
        for i in range(3):
            total[i] += sum(row[i] for row in losses) / len(losses)
    return tuple(value / len(daily) for value in total) if daily else ()


def mean(items):
    return sum(items) / len(items)


def check(mode, mode_summary, diagnostics, records, groups_by_year, dates_by_year):
    seen = set()
    cells = defaultdict(list)
    for key, group, gaps, line in records:
        pair = key[0], gaps
        if mode == "retain_repeats" or pair not in seen:
            cells[key].append((group, gaps, line))
        seen.add(pair)
    assert set(diagnostics) == set(cells)
    assert mode_summary["retained_rows"] == sum(map(len, cells.values()))
    eligible = {}
    by_form = defaultdict(list)
    for key, rows in cells.items():
        audit = diagnostics[key]
        assert audit["n"] == len(rows)
        if len(rows) < 6:
            assert audit["status"] == "small"
            continue
        tau, pairs = recount(rows)
        assert pairs == audit["pairs"]
        if tau is None:
            assert audit["status"] == "constant" and audit["tau"] is None
            continue
        assert isclose(tau, audit["tau"], abs_tol=1e-12)
        eligible[key] = tau
        by_form[key[2:]].append(key)
    entries = []
    pair_count = 0
    for target, tau in eligible.items():
        day, area, clan, form = target
        ordered = sorted(by_form[clan, form], key=lambda k: (
            abs((date(2000, k[0].month, k[0].day) - date(2000, day.month, day.day)).days), k[0], k[1]))
        best = {}
        for donor in ordered:
            donor_day, donor_area, _, _ = donor
            if donor_day.year == day.year:
                continue
            if any(abs((donor_day - when).days) <= 1 for when in dates_by_year[day.year]):
                continue
            if any(group in groups_by_year[day.year] for group, _, _ in cells[donor]):
                continue
            best.setdefault((donor_day.year, donor_area == area), donor)
        roster = [(best[year, True], best[year, False]) for year in sorted({k[0] for k in best})
                  if (year, True) in best and (year, False) in best]
        audit = diagnostics[target]
        if not roster:
            assert audit["status"] == "no_donors"
            continue
        assert audit["status"] == "scored" and audit["donors"] == roster
        forecasts = (mean([eligible[a] for a, _ in roster]), mean([eligible[b] for _, b in roster]), 0)
        losses = tuple(abs(tau - prediction) for prediction in forecasts)
        assert all(isclose(a, b, abs_tol=1e-12) for a, b in zip(losses, audit["errors"]))
        entries.append((target, roster, losses))
        pair_count += len(roster)
    assert mode_summary["pairs_across_scored_cells"] == pair_count
    cases = {"full": entries}
    if entries:
        counts = Counter(key[0] for key, _, _ in entries)
        busiest = sorted(counts, key=lambda day: (-counts[day], day))[0]
        cases["omit_busiest"] = [entry for entry in entries if entry[0][0] != busiest]
        if any(key[1] == "GAL" for key, _, _ in entries):
            cases["omit_gal"] = [entry for entry in entries if entry[0][1] != "GAL"]
    assert set(cases) == set(mode_summary["scenarios"])
    for name, selected in cases.items():
        summary = mode_summary["scenarios"][name]
        assert summary["cells"] == len(selected)
        assert summary["dates"] == len({key[0] for key, _, _ in selected})
        assert summary["years"] == len({key[0].year for key, _, _ in selected})
        assert summary["areas"] == len({key[1] for key, _, _ in selected})
        assert all(isclose(a, b, abs_tol=1e-12)
                   for a, b in zip(day_weighted(selected), summary.get("mae", ()), strict=True))
    print(f"{mode}: {len(entries)} cells on {len({key[0] for key, _, _ in entries})} dates, {pair_count} paired donor years")


def main(path):
    source = run_path(str(Path(__file__).with_name("score.py")))
    summary, audits = source["analyze"](path)
    records, _, groups, dates = source["load"](path)
    for mode, diagnostics in audits.items():
        check(mode, summary[mode], diagnostics, records, groups, dates)
    print(f"Independent tie, roster and loss recount passed; verdict: {summary['verdict']}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
