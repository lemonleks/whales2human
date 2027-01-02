#!/usr/bin/env python3
"""Recompute the deciding numbers of score.py by another route, sharing no code with it.

Counts, both verdicts, r, the held-date R^2, the slope and both sign-flip p values are
recomputed row by row. Bootstrap intervals and the permutation p are descriptive and
are not rechecked.
"""

import argparse
import csv
import datetime
import hashlib
import itertools
import json
import math
import random
import subprocess
import sys
import tempfile
from pathlib import Path

DIGEST = "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4"


def value(text):
    try:
        out = float(text)
    except ValueError:
        return None
    return None if math.isnan(out) or math.isinf(out) else out


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        table = list(csv.reader(handle))
    at = {name: i for i, name in enumerate(table[0])}
    gap_at = {int(n[3:]): i for n, i in at.items() if n[:3] == "ICI" and n[3:].isdigit()}
    seen_keys, seen_codas, kept, days = set(), set(), [], set()
    for line in table[1:]:
        cell = [c.strip() for c in line]
        if cell[at["recloc"]] != "CAR" or float(cell[at["year"]]) >= 1996:
            continue
        month, day, year = (int(p) for p in cell[at["date"]].split("/"))
        when = datetime.date(year, month, day).isoformat()
        key = (when, cell[at["grpvar"]], cell[at["codanum"]])
        if key in seen_keys:       # score.py stops if such rows differ
            continue
        seen_keys.add(key)
        days.add(when)
        n = value(cell[at["nclicks"]])
        if n not in (4, 5, 6, 7, 8, 9, 10):
            continue
        gaps, sound = [], True
        for k in sorted(gap_at):
            raw = cell[gap_at[k]]
            x = value(raw)
            if k < n:
                sound = sound and x is not None and x >= 0.015
                gaps.append(x)
            elif raw.upper() not in ("", "NA", "NAN", "#N/A") and x != 0:
                sound = False
        if not sound or len(gaps) != n - 1:
            continue
        coda = (when, n, tuple(f"{g:.6f}" for g in gaps))
        if coda not in seen_codas:
            seen_codas.add(coda)
            kept.append((when, int(n), gaps))
    return kept, len(seen_keys), len(days)


def mean(v):
    return math.fsum(v) / len(v)


def group(items, key):
    out = {}
    for item in items:
        out.setdefault(key(item), []).append(item)
    return out


def residuals(points):
    """points: (date, n, x, y). Deviations within (date, n) cells of two or more."""
    out = []
    for (day, n), block in group(points, lambda p: p[:2]).items():
        if len(block) > 1:
            mx, my = mean([p[2] for p in block]), mean([p[3] for p in block])
            out += [(day, n, p[2] - mx, p[3] - my) for p in block]
    return out


def opening_gap(kept):
    points = [(d, n, math.log(g[0]), math.log(math.fsum(g[1:]))) for d, n, g in kept]
    res = residuals(points)
    sxy = math.fsum(r[2] * r[3] for r in res)
    sxx = math.fsum(r[2] ** 2 for r in res)
    syy = math.fsum(r[3] ** 2 for r in res)
    used = [block for block in group(res, lambda r: r[0]).values()
            if math.fsum(r[2] ** 2 for r in block) > 1e-12]
    e0 = e1 = 0.0
    for held in sorted({p[0] for p in points}):
        train = [p for p in points if p[0] != held]
        tr = residuals(train)
        bottom = math.fsum(r[2] ** 2 for r in tr)
        if bottom <= 1e-12:
            continue
        slope = math.fsum(r[2] * r[3] for r in tr) / bottom
        by_n = {n: (mean([p[2] for p in b]), mean([p[3] for p in b]))
                for n, b in group(train, lambda p: p[1]).items() if len(b) > 1}
        for _, n, x, y in (p for p in points if p[0] == held):
            if n in by_n:
                ax, ay = by_n[n]
                e0 += (y - ay) ** 2
                e1 += (y - ay - slope * (x - ax)) ** 2
    r = sxy / math.sqrt(sxx * syy) if sxx > 1e-12 and syy > 1e-12 else None
    r2 = 1 - e1 / e0 if e0 > 1e-12 else None
    codas = sum(len(b) for b in used)
    if len(used) < 8 or codas < 300 or r is None or r2 is None:
        verdict = "CANNOT_TELL"
    else:
        verdict = "PASS" if r >= 0.3302 and r2 >= 0.0493 else "FAIL"
    return {"verdict": verdict, "r": r, "r2_held_date": r2, "dates": len(used), "codas_in_cells": codas}


def flips(values):
    target = abs(math.fsum(values)) - 1e-12
    hits = sum(abs(math.fsum(s * v for s, v in zip(signs, values))) >= target
               for signs in itertools.product((1, -1), repeat=len(values)))
    return hits / 2 ** len(values)


def duration(kept):
    top, bottom, codas = [], [], 0
    for block in group(kept, lambda c: c[0]).values():
        xs = [math.log(n - 1) for _, n, _ in block]
        if len(set(n for _, n, _ in block)) < 2:
            continue
        ys = [math.log(math.fsum(g)) for _, _, g in block]
        mx = mean(xs)
        top.append(math.fsum((x - mx) * y for x, y in zip(xs, ys)))
        bottom.append(math.fsum((x - mx) ** 2 for x in xs))
        codas += len(block)
    alpha = math.fsum(top) / math.fsum(bottom) if bottom else None
    one = flips([s - w for s, w in zip(top, bottom)]) if bottom else None
    zero = flips(top) if bottom else None
    if len(bottom) < 8 or codas < 300:
        verdict = "CANNOT_TELL"
    else:
        verdict = "PASS" if 0 < alpha < 1 and one < 0.05 and zero < 0.05 else "FAIL"
    return {"verdict": verdict, "alpha": alpha, "p_against_1": one, "p_against_0": zero,
            "dates": len(bottom), "codas_on_those_dates": codas}


def compare(table, results):
    published = json.loads(results.read_text(encoding="utf-8"))
    kept, distinct, days = read(table)
    got = {"intake": {"kept": len(kept), "distinct_rows": distinct, "distinct_dates": days},
           "T-5076": opening_gap(kept), "T-5002": duration(kept)}
    for part, values in got.items():
        for name, mine in values.items():
            theirs = published[part][name]
            same = (math.isclose(mine, theirs, rel_tol=1e-9, abs_tol=1e-9)
                    if isinstance(mine, float) else mine == theirs)
            if not same:
                sys.exit(f"MISMATCH {part} {name}: check {mine}, score {theirs}")
    print(f"match: {len(kept)} codas, {days} dates, "
          f"T-5076 {got['T-5076']['verdict']}, T-5002 {got['T-5002']['verdict']}")


def self_test():
    rng = random.Random(7)
    head = ["recloc", "year", "date", "grpvar", "codanum", "nclicks"] + [f"ICI{k}" for k in range(1, 11)]
    rows = [head]
    for d in range(11):
        year = 1983 + d
        for i in range(25 + 7 * d):
            n = rng.choice((3, 4, 5, 5, 5, 6, 8, 11))
            tempo = rng.gauss(0, 0.2)
            gaps = [round(0.15 * math.exp(tempo + rng.gauss(0, 0.15)), 3) for _ in range(min(n - 1, 10))]
            if i == 3:
                gaps[0] = 0.001                      # below the gap floor
            rows.append(["CAR", year, f"{d + 1}/{d + 2}/{year}", f"g{d}", i, n]
                        + gaps + ["NA"] * (10 - len(gaps)))
    with tempfile.TemporaryDirectory() as tmp:
        table, results = Path(tmp) / "invented.csv", Path(tmp) / "results.json"
        with table.open("w", newline="", encoding="utf-8") as handle:
            csv.writer(handle).writerows(rows + [rows[1]])
        score = Path(__file__).resolve().with_name("score.py")
        subprocess.run([sys.executable, "-I", str(score), str(table), "--invented", "--out", str(results)],
                       check=True, stdout=subprocess.DEVNULL)
        compare(table, results)
    print("self-test passed (invented rows only)")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("table", nargs="?", type=Path)
    ap.add_argument("results", nargs="?", type=Path, default=Path(__file__).resolve().with_name("results.json"))
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if args.table is None:
        ap.error("give the S19 table or --self-test")
    if hashlib.sha256(args.table.read_bytes()).hexdigest() != DIGEST:
        sys.exit("wrong S19 digest")
    compare(args.table, args.results)


if __name__ == "__main__":
    main()
