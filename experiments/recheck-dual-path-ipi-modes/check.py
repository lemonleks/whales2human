"""Recount the frozen audit without importing the scorer."""
from collections import Counter
import csv
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from statistics import mean
import subprocess
import sys


OBJECT = "90d024d76f7b3b361cedeeb68627d0bda4b1a15f:experiments/dual-viewpoint-ipi/full-tracks.tsv"
HASH = "c9de617e962a17c4b174c9cfe163bdad75b2c933015898aa141038c65cc31c46"
HALVES = ("d1", "e1", "d2", "e2")
LABELS = ("concordant", "path", "chronological", "crossed", "unresolved")


def quantities(row, alternate):
    values = {}
    for half in HALVES:
        lag_col = "_alt_ms" if alternate else "_ipi_ms"
        q_col = "_alt_q" if alternate else "_q"
        try:
            # The table prints integer microseconds as milliseconds to three decimal places.
            lag = 1000 * Fraction(row[half + lag_col])
            clarity = Fraction(row[half + q_col])
        except (ValueError, ZeroDivisionError):
            continue
        if lag.denominator != 1:
            raise ValueError(f"Unexpected lag precision for {half}")
        if 2200 <= lag <= 10000 and clarity >= 2:
            values[half] = (lag.numerator, clarity)
    return values


def identify(values):
    if len(values) != 4:
        return "incomplete", "", False
    by_lag = sorted((lag, name) for name, (lag, _) in values.items())
    low1, low2, high1, high2 = [lag for lag, _ in by_lag]
    edges = [abs(values[a][0] - values[b][0]) <= 150 for a, b in combinations(HALVES, 2)]
    mask = "".join(str(int(agrees)) for agrees in edges)
    if high2 - low1 <= 150:
        return "concordant", mask, False
    if low2 - low1 > 150 or high2 - high1 > 150 or high1 - low2 <= 150:
        return "unresolved", mask, False
    low_names = {name for _, name in by_lag[:2]}
    if len({name[0] for name in low_names}) == 1:
        label = "path"
    elif len({name[1] for name in low_names}) == 1:
        label = "chronological"
    else:
        label = "crossed"
    harmonic = 19 * (low1 + low2) <= 10 * (high1 + high2) <= 21 * (low1 + low2)
    return label, mask, harmonic


def compare_diagonals(values):
    candidates = sorted(
        (-min(values[a][1], values[b][1]), order, abs(values[a][0] - values[b][0]) <= 150)
        for order, (a, b) in enumerate((("d1", "e2"), ("e1", "d2")))
        if a in values and b in values
    )
    return [entry[2] for entry in candidates] + [None] * (2 - len(candidates))


def recount(raw):
    rows = csv.reader(raw.decode("utf-8").splitlines(), delimiter="\t")
    header = next(rows)
    result = []
    track_keys = set()
    for index, fields in enumerate(rows, 2):
        row = dict(zip(header, fields, strict=True))
        key = tuple(row[field] for field in ("ocean", "deployment", "file_name", "block_idx", "track_idx"))
        if key in track_keys:
            raise ValueError("Repeated track key")
        track_keys.add(key)
        primary = quantities(row, False)
        label, mask, harmonic = identify(primary)
        alternate, alt_mask, _ = identify(quantities(row, True))
        selected, other = compare_diagonals(primary)
        result.append(dict(line=index, ocean=row["ocean"], week=row["iso_week"],
                           deployment=row["deployment"], clear=len(primary), mask=mask,
                           harmonic=harmonic, alternate=alternate, alternate_mask=alt_mask,
                           selected=selected, other=other, **{"class": label}))
    if len(result) != 561:
        raise ValueError("Wrong track count")
    return result


def contrast(rows):
    signed = {"path": 1, "chronological": -1}
    groups = Counter((r["ocean"], r["week"]) for r in rows)
    signed_total = Counter()
    for row in rows:
        signed_total[row["ocean"], row["week"]] += signed.get(row["class"], 0)
    return mean(Fraction(signed_total[week], groups[week]) for week in groups)


def remove_each(rows, field):
    group_keys = {(r["ocean"], r[field]) for r in rows}
    return {
        key: contrast([r for r in rows if (r["ocean"], r[field]) != key])
        for key in group_keys
    }


def verify_gates(summary, complete, panels, omitted):
    resolved = [r for r in complete if r["class"] in ("path", "chronological")]
    counts = Counter(r["class"] for r in complete)
    n_weeks = len({(r["ocean"], r["week"]) for r in resolved})
    pooled = panels["All"]

    def verify(name, evidence, passes):
        assert f"Support gate {name}: {evidence} -> {'PASS' if passes else 'FAIL'}" in summary
        return passes

    gates = [
        verify("qualifying tracks", f"{len(resolved)}; need >=10", len(resolved) >= 10),
        verify("qualifying ocean-weeks", f"{n_weeks}; need >=5", n_weeks >= 5),
    ]
    for ocean in ("Atlantic", "Pacific"):
        n_ocean = sum(r["ocean"] == ocean for r in resolved)
        gates.append(verify(f"{ocean} qualifying tracks", f"{n_ocean}; need >=3", n_ocean >= 3))
    atlantic, pacific = panels["Atlantic"], panels["Pacific"]
    common_sign = (min(pooled, atlantic, pacific) > 0 or max(pooled, atlantic, pacific) < 0)
    gates.append(verify("direction across oceans",
                        f"pooled={float(pooled):+.6f}, Atlantic={float(atlantic):+.6f},"
                        f" Pacific={float(pacific):+.6f}; need common nonzero sign", common_sign))
    for field, results in omitted.items():
        n_retained = sum(pooled * omitted_score > 0 for omitted_score in results.values())
        gates.append(verify(f"ocean-{field} deletions",
                            f"{n_retained}/{len(results)} retain a nonzero pooled direction",
                            pooled != 0 and n_retained == len(results)))
    favored = "path" if pooled > 0 else "chronological" if pooled < 0 else "none"
    gates.append(verify("favored count above crossed",
                        f"favored={favored}, path={counts['path']}, chronological={counts['chronological']},"
                        f" crossed={counts['crossed']}; need favored count > crossed count",
                        pooled != 0 and counts[favored] > counts["crossed"]))
    expected = favored.upper() + "_EXCESS" if all(gates) else "INCONCLUSIVE"
    assert f"Verdict: {expected}" in summary
    return len(gates)


def main():
    raw = subprocess.check_output(["git", "show", OBJECT])
    if sha256(raw).hexdigest() != HASH:
        raise ValueError("Wrong input hash")
    recounted = recount(raw)
    command = [sys.executable, "-I", "-B", str(Path(__file__).with_name("score.py"))]
    output = subprocess.check_output(command + ["--cases"], text=True)
    main_cases = [json.loads(line) for line in output.splitlines()]
    for observed, expected in zip(main_cases, recounted, strict=True):
        if observed != expected:
            raise ValueError(f"Scorers disagree at table line {expected['line']}")
    summary = subprocess.check_output(command, text=True).splitlines()
    complete = [row for row in recounted if row["clear"] == 4]
    groups = {(row["ocean"], row["week"]) for row in complete}
    panels = {}
    for scope in ("All", "Atlantic", "Pacific"):
        members = complete if scope == "All" else [r for r in complete if r["ocean"] == scope]
        counts = Counter(row["class"] for row in members)
        classes = " ".join(f"{label}={counts[label]}" for label in LABELS)
        value = contrast(members)
        panels[scope] = value
        assert f"{scope} classes: {classes}" in summary
        assert f"{scope} equal-week contrast: {float(value):+.6f} ({value})" in summary
    omitted = {field: remove_each(complete, field) for field in ("week", "deployment")}
    for field, deletions in omitted.items():
        values = deletions.values()
        name = f"Omit ocean-{field}: {float(min(values)):+.6f} to {float(max(values)):+.6f};"
        assert any(line.startswith(name) for line in summary)
        for key, value in deletions.items():
            count = sum((r["ocean"], r[field]) == key for r in complete)
            expected = f"  Omit ocean-{field} {' '.join(key)} n={count} contrast={float(value):+.6f} ({value})"
            assert expected in summary
    n_gates = verify_gates(summary, complete, panels, omitted)
    counts = Counter(row["class"] for row in complete)
    print(f"Independent integer check passed: {len(recounted)} rows, {len(complete)} four-clear,"
          f" {len(groups)} ocean-weeks, path={counts['path']}, chronological={counts['chronological']}")
    print(f"Independent support check passed: {n_gates} gates and"
          f" {sum(len(results) for results in omitted.values())} group deletions")


if __name__ == "__main__":
    main()
