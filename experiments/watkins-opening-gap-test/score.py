#!/usr/bin/env python3
"""Score the two claims of plan.md on the Watkins rows of S19. Standard library only."""

from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import io
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

SHA256 = "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4"
EXPECTED_DISTINCT, EXPECTED_DATES = 1551, 14
MIN_N, MAX_N = 4, 10
MIN_ICI_S = 0.015
BLANK = {"", "na", "nan", "#n/a"}
BAR_R = 0.3302          # lowest of the 12 published T-5076 cohorts
BAR_R2 = 0.0493         # lowest held-date R^2 of the same 12
BAR_P = 0.05
MIN_DATES, MIN_CODAS = 8, 300
B_BOOT, B_PERM = 2000, 1999
SEED_BOOT, SEED_PERM = 20261229, 20261230
TINY = 1e-12


def number(raw):
    try:
        v = float((raw or "").strip())
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def load(text):
    """Return (rows, counts). rows: (iso_date, n, gaps) in file order."""
    reader = csv.DictReader(io.StringIO(text))
    columns = {int(c[3:]): c for c in reader.fieldnames if c.startswith("ICI") and c[3:].isdigit()}
    counts = Counter()
    keys, exact, rows, dates = {}, set(), [], set()
    for row in reader:
        counts["file_rows"] += 1
        year = number(row.get("year"))
        if (row.get("recloc") or "").strip() != "CAR" or year is None or year > 1995:
            continue
        counts["region_years"] += 1
        day = datetime.datetime.strptime(row["date"].strip(), "%m/%d/%Y").date()
        group, label = row["grpvar"].strip(), row["codanum"].strip()
        if not group or not label or day.year != year:
            raise ValueError("malformed archive key")
        key = (day.isoformat(), group, label)
        marks = tuple((row.get(columns[k]) or "").strip() for k in sorted(columns))
        mark = ((row.get("nclicks") or "").strip(), marks)
        if key in keys:
            if keys[key] != mark:
                raise ValueError("two different rows under one archive key")
            counts["repeated_key"] += 1
            continue
        keys[key] = mark
        dates.add(key[0])
        clicks = number(row.get("nclicks"))
        if clicks is None or clicks != int(clicks) or not MIN_N <= clicks <= MAX_N:
            counts["clicks_outside_4_10"] += 1
            continue
        n = int(clicks)
        gaps = [number(row.get(columns.get(k, ""))) for k in range(1, n)]
        if any(g is None or g < MIN_ICI_S for g in gaps):
            counts["bad_gap"] += 1
            continue
        rest = [(row.get(columns[k]) or "").strip() for k in columns if k >= n]
        if any(v.lower() not in BLANK and number(v) != 0.0 for v in rest):
            counts["extra_gap"] += 1
            continue
        copy = (key[0], n, tuple(round(g, 6) for g in gaps))
        if copy in exact:
            counts["exact_copy"] += 1
            continue
        exact.add(copy)
        rows.append((key[0], n, gaps))
    counts["distinct_rows"] = len(keys)
    counts["distinct_dates"] = len(dates)
    counts["kept"] = len(rows)
    return rows, dict(counts)


def percentile(values, q):
    values = sorted(values)
    i = q * (len(values) - 1)
    lo = int(i)
    hi = min(lo + 1, len(values) - 1)
    return values[lo] + (values[hi] - values[lo]) * (i - lo)


def interval(per_date, ratio):
    """Date-cluster bootstrap 95% interval of ratio(summed per-date vectors)."""
    rng = random.Random(SEED_BOOT)
    draws = []
    for _ in range(B_BOOT):
        pick = [per_date[rng.randrange(len(per_date))] for _ in per_date]
        v = ratio([sum(c) for c in zip(*pick)])
        if v is not None:
            draws.append(v)
    return [percentile(draws, 0.025), percentile(draws, 0.975)] if draws else None


def corr(s):
    return s[2] / math.sqrt(s[0] * s[1]) if s[0] > TINY and s[1] > TINY else None


# ---- T-5076: opening gap and remaining duration ----

def cells_of(rows):
    cells = defaultdict(list)
    for day, n, gaps in rows:
        cells[day, n].append((math.log(gaps[0]), math.log(sum(gaps[1:]))))
    return cells


def summarise(cells):
    """(date, n) -> (count, mean x, mean y, Sxx, Syy, Sxy), centred in the cell."""
    out = {}
    for key, pts in cells.items():
        k = len(pts)
        mx = sum(p[0] for p in pts) / k
        my = sum(p[1] for p in pts) / k
        out[key] = (k, mx, my,
                    sum((x - mx) ** 2 for x, _ in pts),
                    sum((y - my) ** 2 for _, y in pts),
                    sum((x - mx) * (y - my) for x, y in pts))
    return out


def per_date_moments(stats):
    by_date = defaultdict(lambda: [0.0, 0.0, 0.0, 0])
    for (day, _), (k, _, _, sxx, syy, sxy) in stats.items():
        if k >= 2:
            t = by_date[day]
            t[0] += sxx
            t[1] += syy
            t[2] += sxy
            t[3] += k
    return [by_date[d] for d in sorted(by_date)]


def held_date_r2(stats):
    """1 - SSE(click-count mean plus slope on opening gap) / SSE(click-count mean)."""
    dates = sorted({d for d, _ in stats})
    e0 = e1 = 0.0
    scored = 0
    for held in dates:
        train = defaultdict(lambda: [0, 0.0, 0.0])
        sxx = sxy = 0.0
        for (d, n), (k, mx, my, cxx, _, cxy) in stats.items():
            if d == held:
                continue
            t = train[n]
            t[0] += k
            t[1] += k * mx
            t[2] += k * my
            if k >= 2:
                sxx += cxx
                sxy += cxy
        if sxx <= TINY:
            continue
        b = sxy / sxx
        for (d, n), (k, mx, my, cxx, cyy, cxy) in stats.items():
            if d != held or n not in train or train[n][0] < 2:
                continue
            ax, ay = train[n][1] / train[n][0], train[n][2] / train[n][0]
            e0 += cyy + k * (my - ay) ** 2
            e1 += cyy - 2 * b * cxy + b * b * cxx + k * (my - ay - b * (mx - ax)) ** 2
            scored += k
    return (1 - e1 / e0 if e0 > TINY else None), scored


def judge_gap(stats):
    per_date = per_date_moments(stats)
    # a date contributes if it holds a cell of two or more codas with differing opening gaps
    used = [t for t in per_date if t[0] > TINY]
    codas = sum(t[3] for t in used)
    total = [sum(c) for c in zip(*per_date)] if per_date else [0, 0, 0, 0]
    r = corr(total)
    r2, scored = held_date_r2(stats)
    enough = len(used) >= MIN_DATES and codas >= MIN_CODAS and r is not None and r2 is not None
    verdict = "CANNOT_TELL" if not enough else "PASS" if r >= BAR_R and r2 >= BAR_R2 else "FAIL"
    return {"verdict": verdict, "r": r, "r2_held_date": r2, "dates": len(used),
            "codas_in_cells": codas, "codas_scored_held_date": scored}


def permutation_p(cells, observed):
    rng = random.Random(SEED_PERM)
    groups = []
    for key in sorted(cells):
        pts = cells[key]
        if len(pts) >= 2:
            mx = sum(p[0] for p in pts) / len(pts)
            my = sum(p[1] for p in pts) / len(pts)
            groups.append(([x - mx for x, _ in pts], [y - my for _, y in pts]))
    sxx = sum(v * v for xs, _ in groups for v in xs)
    syy = sum(v * v for _, ys in groups for v in ys)
    hits = 0
    for _ in range(B_PERM):
        sxy = 0.0
        for xs, ys in groups:
            shuffled = ys[:]
            rng.shuffle(shuffled)
            sxy += sum(a * b for a, b in zip(xs, shuffled))
        hits += abs(sxy / math.sqrt(sxx * syy)) >= abs(observed) - TINY
    return (1 + hits) / (B_PERM + 1)


# ---- T-5002: duration against click count ----

def slope_moments(rows):
    """Per date, in date order: (w, s, codas)."""
    by_date = defaultdict(list)
    for day, n, gaps in rows:
        by_date[day].append((math.log(n - 1), math.log(sum(gaps))))
    out = []
    for day in sorted(by_date):
        pts = by_date[day]
        mx = sum(p[0] for p in pts) / len(pts)
        my = sum(p[1] for p in pts) / len(pts)
        out.append((sum((x - mx) ** 2 for x, _ in pts),
                    sum((x - mx) * (y - my) for x, y in pts), len(pts)))
    return out


def sign_flip_p(deltas):
    """Exact two-sided p over all 2^D sign vectors."""
    if len(deltas) > 18:
        raise ValueError("more dates than the archive holds")
    sums = [0.0]
    for d in deltas:
        sums = [t + d for t in sums] + [t - d for t in sums]
    bar = abs(sum(deltas)) - TINY
    return sum(abs(t) >= bar for t in sums) / len(sums)


def judge_slope(moments):
    used = [m for m in moments if m[0] > TINY]
    codas = sum(m[2] for m in used)
    alpha = p = p0 = None
    if used:
        alpha = sum(m[1] for m in used) / sum(m[0] for m in used)
        p = sign_flip_p([s - w for w, s, _ in used])   # against slope 1
        p0 = sign_flip_p([s for _, s, _ in used])      # against slope 0
    if len(used) < MIN_DATES or codas < MIN_CODAS:
        verdict = "CANNOT_TELL"
    else:
        verdict = "PASS" if 0 < alpha < 1 and p < BAR_P and p0 < BAR_P else "FAIL"
    return {"verdict": verdict, "alpha": alpha, "p_against_1": p, "p_against_0": p0, "dates": len(used),
            "codas_on_those_dates": codas}


def analyse(rows):
    cells = cells_of(rows)
    stats = summarise(cells)
    gap = judge_gap(stats)
    moments = slope_moments(rows)
    slope = judge_slope(moments)
    if gap["r"] is not None:
        gap["r_ci95"] = interval(per_date_moments(stats), corr)
        gap["p_permutation"] = permutation_p(cells, gap["r"])
    if slope["alpha"] is not None:
        slope["alpha_ci95"] = interval([m[:2] for m in moments],
                                       lambda t: t[1] / t[0] if t[0] > TINY else None)
    per_date = Counter(r[0] for r in rows)
    biggest = min(per_date, key=lambda d: (-per_date[d], d))
    left = [r for r in rows if r[0] != biggest]
    return {"T-5076": gap, "T-5002": slope,
            "without_largest_date": {"date": biggest, "codas": per_date[biggest],
                                     "T-5076": judge_gap(summarise(cells_of(left))),
                                     "T-5002": judge_slope(slope_moments(left))},
            "codas_by_date": dict(sorted(per_date.items())),
            "codas_by_clicks": {str(k): v for k, v in sorted(Counter(r[1] for r in rows).items())}}


def invented_csv(seed=1):
    """A small invented table in the S19 layout, for the self-test. No real rows."""
    rng = random.Random(seed)
    head = ["recloc", "year", "date", "grpvar", "codanum", "nclicks"] + [f"ICI{k}" for k in range(1, 12)]
    out = [head]
    for d in range(12):
        day = datetime.date(1981 + d, 3, 1 + d)
        for i in range(30 + 5 * d):
            n = rng.choice((4, 5, 5, 5, 6, 7))
            tempo = rng.gauss(0, 0.25)
            gaps = [round(0.2 * math.sqrt(4 / (n - 1)) * math.exp(tempo + rng.gauss(0, 0.1)), 4)
                    for _ in range(n - 1)]
            out.append(["CAR", day.year, f"{day.month}/{day.day}/{day.year}", f"g{d}", i, n]
                       + gaps + [0] * (11 - len(gaps)))
    extra = list(out[1])
    out.append(extra)                                   # repeated key
    out.append(extra[:4] + [999] + extra[5:])           # exact copy under another key
    out.append(["BAL"] + extra[1:])                     # other region
    out.append(extra[:4] + [998, 3, 0.2, 0.2] + [0] * 9)  # too few clicks
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(out)
    return buf.getvalue()


def self_test():
    rows, counts = load(invented_csv())
    assert counts["repeated_key"] == 1 and counts["exact_copy"] == 1
    assert counts["clicks_outside_4_10"] == 1 and counts["distinct_dates"] == 12
    assert counts["kept"] == sum(30 + 5 * d for d in range(12))
    out = analyse(rows)
    assert out["T-5076"]["verdict"] == "PASS" and out["T-5002"]["verdict"] == "PASS", out
    assert judge_gap(summarise(cells_of(rows[:100])))["verdict"] == "CANNOT_TELL"
    assert judge_slope(slope_moments(rows[:100]))["verdict"] == "CANNOT_TELL"
    # duration proportional to click intervals: the slope is 1, so T-5002 must fail
    flat = [(d, n, [0.1 * (1 + (i % 7) / 20)] * (n - 1)) for i, (d, n, _) in enumerate(rows)]
    assert judge_slope(slope_moments(flat))["verdict"] == "FAIL"
    # duration unrelated to click count: the slope is 0, so T-5002 must fail
    level = [(d, n, [0.6 * math.exp((i % 7 - 3) / 20) / (n - 1)] * (n - 1)) for i, (d, n, _) in enumerate(rows)]
    assert judge_slope(slope_moments(level))["verdict"] == "FAIL"
    # opening gap unrelated to the rest: T-5076 must fail
    rng = random.Random(2)
    loose = [(d, n, [0.2 * math.exp(rng.gauss(0, 0.2))] + [0.2 * math.exp(rng.gauss(0, 0.2))] * (n - 2))
             for d, n, _ in rows]
    assert judge_gap(summarise(cells_of(loose)))["verdict"] == "FAIL"
    assert sign_flip_p([1.0, 1.0, 1.0]) == 0.25
    print("self-test passed (invented rows only)")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("table", nargs="?", type=Path, help="IDcallR_SpermWhaleCodas.csv of S19, version 2")
    ap.add_argument("--out", type=Path, help="write results JSON here")
    ap.add_argument("--invented", action="store_true", help="the table is invented: skip digest and intake checks")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if args.table is None:
        ap.error("give the S19 table or --self-test")
    data = args.table.read_bytes()
    if not args.invented and hashlib.sha256(data).hexdigest() != SHA256:
        sys.exit("wrong S19 digest")
    rows, counts = load(data.decode("utf-8-sig"))
    if not args.invented and (counts["distinct_rows"], counts["distinct_dates"]) != (EXPECTED_DISTINCT, EXPECTED_DATES):
        sys.exit(f"intake differs from T-44, nothing scored: {counts}")
    text = json.dumps({"intake": counts, **analyse(rows)}, indent=2) + "\n"
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    print(text, end="")


if __name__ == "__main__":
    main()
