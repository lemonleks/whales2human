"""Recount the main risk set and log scores from source rows and private forecasts."""
import csv
import gzip
import hashlib
import math
import statistics
import subprocess
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path


TYPES = {"trill": 1, "phee": 2, "unknown": 4, "na": 4, "n/a": 4, "?": 4, "": 4}
CLASSES = ("trill", "phee", "other", "unknown")
PIN = ("39df4cc25ff3271bc66df2bb73a8aa34e459c36d:"
       "experiments/marmoset-call-again/cage-kinds.csv.gz")
DIGEST = "8451a78dee4c176cc022f2b9c8e83aaeaecde6768a4ecfe10f15dd598dd7338d"


def direct():
    blob = subprocess.check_output(["git", "show", PIN], cwd=Path(__file__).resolve().parents[2])
    assert hashlib.sha256(blob).hexdigest() == DIGEST
    streams = defaultdict(list)
    for line, row in enumerate(csv.DictReader(gzip.decompress(blob).decode("utf-8").splitlines()), 2):
        raw_kind = row["kind"].strip().casefold()
        kind = "trill" if raw_kind == "tr" else "phee" if raw_kind == "ph" else raw_kind
        streams[int(row["pair"]), row["setting"]].append(
            (Decimal(row["start_s"]), Decimal(row["end_s"]), int(row["animal"]),
             kind, line))
    got, eligible, strata = {}, {}, defaultdict(Counter)
    margin = Decimal(".15")
    for (pair, setting), stream in streams.items():
        earliest = min(row[0] for row in stream)
        latest = max(row[0] for row in stream)
        closed_until = defaultdict(lambda: Decimal("-Infinity"))
        for start, end, speaker, kind, line in sorted(stream, key=lambda event: (event[1], event[4])):
            if kind not in ("trill", "phee"):
                continue
            key = pair, setting, line
            t = end + margin
            b = 3 - speaker
            peers = [(s, e, a, k, i) for s, e, a, k, i in stream if s <= t and i != line]
            if t < earliest + 30 or t > latest - 2:
                reason = "outer-coverage"
            elif any(s >= start and a == speaker for s, _, a, _, _ in peers):
                reason = "later-or-tied-A"
            elif any(s >= start - margin and a == b for s, _, a, _, _ in peers):
                reason = "B-started-before-cutoff"
            elif any((s < start and e >= start) or e >= t for s, e, _, _, _ in peers):
                reason = "overlap"
            elif t < closed_until[b]:
                reason = "already-open"
            else:
                reason = "kept"
                closed_until[b] = t + 2
                possible = sorted((s, i, k) for s, _, a, k, i in stream if a == b and t < s <= t + 2)
                first = [row for row in possible if row[0] == possible[0][0]]
                labels = {row[2] for row in first}
                category = 0 if not labels else TYPES.get(next(iter(labels)), 3) if len(labels) == 1 else 4
                response = ",".join(str(row[1]) for row in first)
                bin_code = setting == "together", min(8, int(4 * (end - start)))
                strata[bin_code, kind][pair] += 1
                eligible[key] = str(t), kind, category, response, bin_code
            got[key] = str(t), kind, reason
    supported = {}
    for key, entry in eligible.items():
        pair = key[0]
        bin_code = entry[-1]
        distributions = [strata[bin_code, k].copy() for k in ("trill", "phee")]
        for count in distributions:
            count.pop(pair, None)
        if all(len(count) >= 2 and count.total() >= 5 for count in distributions):
            supported[key] = entry[:-1]
    return got, eligible, supported


def read_table(path):
    with path.open(encoding="utf-8", newline="") as stream:
        rows = {}
        for row in csv.DictReader(stream, delimiter="\t"):
            key = int(row["pair"]), row["setting"], int(row["cue_line"])
            if key in rows:
                raise ValueError(f"duplicate exported row {key}")
            rows[key] = row
    return rows


def gain(row, category):
    columns = {field: 2 ** float(row[field])
               for prefix in ("base", "cue") for field in
               (f"{prefix}_{label}" for label in ("no", "start", *CLASSES))}
    for prefix in ("base", "cue"):
        assert math.isclose(columns[f"{prefix}_no"] + columns[f"{prefix}_start"], 1, abs_tol=1e-12)
        assert math.isclose(sum(columns[f"{prefix}_{label}"] for label in CLASSES), 1, abs_tol=1e-12)
    binary = "start" if category else "no"
    onset = math.log2(columns[f"cue_{binary}"] / columns[f"base_{binary}"])
    choice = 0.
    if category:
        label = CLASSES[category - 1]
        choice = math.log2(columns[f"cue_{label}"] / columns[f"base_{label}"])
    components = choice, onset, choice + onset
    for name, value in zip(("choice", "onset", "joint"), components):
        assert math.isclose(float(row[f"{name}_gain"]), value, abs_tol=1e-12)
    return components


def main():
    forecasts = Path(sys.argv[1])
    all_rows, eligible, expected = direct()
    audit = read_table(forecasts.with_name("exclusions.tsv"))
    unmodeled = read_table(forecasts.with_name("eligible.tsv"))
    actual = read_table(forecasts)
    assert audit.keys() == all_rows.keys()
    assert unmodeled.keys() == eligible.keys()
    assert actual.keys() == expected.keys()
    for key, row in unmodeled.items():
        cutoff, kind, outcome, reply, (_, duration_bin) = eligible[key]
        assert (row["cutoff"], row["cue_kind"], int(row["outcome"]), row["response_lines"],
                int(row["duration_bin"])) == (cutoff, kind, outcome, reply, duration_bin), key
    for key, row in audit.items():
        assert (row["cutoff"], row["cue_kind"], row["status"]) == all_rows[key], key
    by_pair = defaultdict(list)
    claimed = set()
    for key, row in actual.items():
        category = int(row["outcome"])
        assert (row["cutoff"], row["cue_kind"], category, row["response_lines"]) == expected[key], key
        for response in row["response_lines"].split(","):
            if response:
                assert response not in claimed
                claimed.add(response)
        by_pair[key[0]].append(gain(row, category))
    print(f"RECOUNT PASS: {len(audit)} cue decisions, {len(eligible)} eligible, "
          f"{len(actual)} supported forecasts, {len(by_pair)} scored pairs")
    if by_pair:
        means = [statistics.mean(statistics.mean(event[i] for event in rows)
                                for rows in by_pair.values()) * 100 for i in range(3)]
        print("RECOUNT gains per 100 cutoffs: " + ", ".join(
            f"{label} {value:+.4f}" for label, value in zip(("choice", "onset", "joint"), means)))


if __name__ == "__main__":
    main()
