"""Score the frozen crossed-path IPI audit from its published Git export."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import hashlib
import io
import json
import re
import subprocess


PIN = "90d024d76f7b3b361cedeeb68627d0bda4b1a15f:experiments/dual-viewpoint-ipi/full-tracks.tsv"
SHA256 = "c9de617e962a17c4b174c9cfe163bdad75b2c933015898aa141038c65cc31c46"
HALVES = ("d1", "e1", "d2", "e2")
EDGES = ((0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3))
PATTERNS = {
    (1, 4): "path",
    (0, 5): "chronological",
    (2, 3): "crossed",
}
CLASSES = ("concordant", "path", "chronological", "crossed", "unresolved")
KEY_COLUMNS = ("ocean", "deployment", "file_name", "block_idx", "track_idx")
OCEANS = ("Atlantic", "Pacific")
DEV_WEEKS = {
    "Atlantic": {"2011-W33", "2011-W34"},
    "Pacific": {"2006-W35", "2006-W36", "2008-W31", "2008-W32",
                "2011-W25", "2011-W26", "2011-W48"},
}
TOL = Decimal("0.15")


def load_rows():
    raw = subprocess.check_output(["git", "show", PIN])
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("Pinned export digest mismatch")
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8")), delimiter="\t")
    required = set(KEY_COLUMNS) | {"iso_week", "block_utc"}
    required.update(f"{half}_{field}" for half in HALVES
                    for field in ("ipi_ms", "q", "alt_ms", "alt_q"))
    if not required.issubset(reader.fieldnames or ()):
        raise ValueError("Missing required columns")
    seen = set()
    rows = []
    for row in reader:
        key = tuple(row[name] for name in KEY_COLUMNS)
        week = row["iso_week"]
        if (not all(key) or key[0] not in OCEANS or key in seen
                or not re.fullmatch(r"\d{4}-W(?:0[1-9]|[1-4]\d|5[0-3])", week or "")
                or not all(part.isascii() and part.isdigit() for part in key[3:])):
            raise ValueError(f"Invalid or duplicate track key at line {reader.line_num}")
        seen.add(key)
        rows.append((reader.line_num, row))
    if len(rows) != 561:
        raise ValueError(f"Expected 561 tracks, found {len(rows)}")
    return rows


def finite_decimal(value):
    try:
        number = Decimal(value)
    except (TypeError, InvalidOperation):
        return None
    return number if number.is_finite() else None


def clear_reading(row, half, alt=False):
    lag_column, quality_column = ("alt_ms", "alt_q") if alt else ("ipi_ms", "q")
    lag = finite_decimal(row[f"{half}_{lag_column}"])
    quality = finite_decimal(row[f"{half}_{quality_column}"])
    if lag is not None and quality is not None and Decimal("2.20") <= lag <= 10 and quality >= 2:
        return lag, quality
    return None


def classify(readings):
    if None in readings:
        return "incomplete", "", False
    lags = tuple(lag for lag, _ in readings)
    agreements = tuple(index for index, (a, b) in enumerate(EDGES)
                       if abs(lags[a] - lags[b]) <= TOL)
    mask = "".join(str(int(index in agreements)) for index in range(len(EDGES)))
    if len(agreements) == 6:
        return "concordant", mask, False
    if agreements not in PATTERNS:
        return "unresolved", mask, False
    pair_sums = sorted(lags[a] + lags[b] for a, b in (EDGES[index] for index in agreements))
    harmonic = Decimal("1.90") * pair_sums[0] <= pair_sums[1] <= Decimal("2.10") * pair_sums[0]
    return PATTERNS[agreements], mask, harmonic


def diagonal_diagnostic(readings):
    choices = []
    for left, right in EDGES[2:4]:
        first, second = readings[left], readings[right]
        if first is not None and second is not None:
            choices.append((min(first[1], second[1]), abs(first[0] - second[0]) <= TOL))
    if not choices:
        return None, None
    chosen = max(range(len(choices)), key=lambda index: choices[index][0])
    other = choices[1 - chosen][1] if len(choices) == 2 else None
    return choices[chosen][1], other


def make_case(line, row):
    readings = [clear_reading(row, half) for half in HALVES]
    alternate = [clear_reading(row, half, alt=True) for half in HALVES]
    category, mask, harmonic = classify(readings)
    alt_class, alt_mask, _ = classify(alternate)
    selected, other = diagonal_diagnostic(readings)
    return {
        "line": line,
        "ocean": row["ocean"],
        "week": row["iso_week"],
        "deployment": row["deployment"],
        "clear": sum(reading is not None for reading in readings),
        "class": category,
        "mask": mask,
        "harmonic": harmonic,
        "alternate": alt_class,
        "alternate_mask": alt_mask,
        "selected": selected,
        "other": other,
    }


def recording_week_diagnostic(rows, cases):
    """Check published group labels against actual block UTC, without changing groups."""
    development = []
    mismatches = []
    for (_, row), case in zip(rows, cases, strict=True):
        year, week, _ = datetime.fromisoformat(row["block_utc"]).isocalendar()
        label = f"{year}-W{week:02}"
        if label in DEV_WEEKS[case["ocean"]]:
            development.append(case)
        if label != case["week"]:
            mismatches.append(case)
    print(f"Known development-week seam: all={len(development)}"
          f" complete={sum(case['clear'] == 4 for case in development)}")
    print(f"Printed week differs from block UTC: all={len(mismatches)}"
          f" complete={sum(case['clear'] == 4 for case in mismatches)}")


def panel(cases):
    grouped = defaultdict(list)
    for case in cases:
        grouped[case["ocean"], case["week"]].append(case["class"])
    if not grouped:
        return Fraction(0)
    return sum(Fraction(labels.count("path") - labels.count("chronological"), len(labels))
               for labels in grouped.values()) / len(grouped)


def omissions(cases, field):
    counts = Counter((case["ocean"], case[field]) for case in cases)
    return [
        (key, counts[key], panel([case for case in cases if (case["ocean"], case[field]) != key]))
        for key in sorted(counts)
    ]


def verdict(cases, weeks, deployments):
    informative = [case for case in cases if case["class"] in {"path", "chronological"}]
    week_support = len({(case["ocean"], case["week"]) for case in informative})
    ocean_support = Counter(case["ocean"] for case in informative)
    contrast = panel(cases)
    direction = (contrast > 0) - (contrast < 0)
    favored = {1: "path", -1: "chronological", 0: "none"}[direction]
    ocean_contrasts = [panel([case for case in cases if case["ocean"] == o]) for o in OCEANS]
    counts = Counter(case["class"] for case in cases)
    week_retained = sum(value * direction > 0 for _, _, value in weeks)
    deployment_retained = sum(value * direction > 0 for _, _, value in deployments)
    gates = [
        ("qualifying tracks", f"{len(informative)}; need >=10", len(informative) >= 10),
        ("qualifying ocean-weeks", f"{week_support}; need >=5", week_support >= 5),
        *((f"{ocean} qualifying tracks", f"{ocean_support[ocean]}; need >=3",
           ocean_support[ocean] >= 3) for ocean in OCEANS),
        ("direction across oceans",
         f"pooled={float(contrast):+.6f}, Atlantic={float(ocean_contrasts[0]):+.6f},"
         f" Pacific={float(ocean_contrasts[1]):+.6f}; need common nonzero sign",
         all(value * direction > 0 for value in ocean_contrasts)),
        ("ocean-week deletions", f"{week_retained}/{len(weeks)} retain a nonzero pooled direction",
         direction != 0 and week_retained == len(weeks)),
        ("ocean-deployment deletions",
         f"{deployment_retained}/{len(deployments)} retain a nonzero pooled direction",
         direction != 0 and deployment_retained == len(deployments)),
        ("favored count above crossed",
         f"favored={favored}, path={counts['path']}, chronological={counts['chronological']},"
         f" crossed={counts['crossed']}; need favored count > crossed count",
         direction != 0 and counts[favored] > counts["crossed"]),
    ]
    for name, evidence, passed in gates:
        print(f"Support gate {name}: {evidence} -> {'PASS' if passed else 'FAIL'}")
    return favored.upper() + "_EXCESS" if all(passed for _, _, passed in gates) else "INCONCLUSIVE"


def counts_text(cases):
    counts = Counter(case["class"] for case in cases)
    return " ".join(f"{label}={counts[label]}" for label in CLASSES)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", action="store_true", help="print track classifications as JSON lines")
    args = parser.parse_args()
    rows = load_rows()
    cases = [make_case(line, row) for line, row in rows]
    if args.cases:
        for case in cases:
            print(json.dumps(case, sort_keys=True, separators=(",", ":")))
        return

    complete = [case for case in cases if case["clear"] == 4]
    for ocean in ("All", *OCEANS):
        subset = [case for case in cases if ocean == "All" or case["ocean"] == ocean]
        counts = Counter(case["clear"] for case in subset)
        members = [case for case in subset if case["clear"] == 4]
        print(f"{ocean} clear: " + " ".join(f"{n}={counts[n]}" for n in range(5)))
        print(f"{ocean} classes: {counts_text(members)}")
        print(f"{ocean} equal-week contrast: {float(panel(members)):+.6f} ({panel(members)})")
    print("Four-clear tracks by ocean and week:")
    for ocean, week in sorted({(case["ocean"], case["week"]) for case in complete}):
        members = [case for case in complete if (case["ocean"], case["week"]) == (ocean, week)]
        print(f"  {ocean} {week} n={len(members)} {counts_text(members)}")

    for sample, label in ((cases, "All"), (complete, "Four-clear")):
        ready = sum(case["selected"] is not None for case in sample)
        selected = sum(case["selected"] is True for case in sample)
        both = sum(case["selected"] is True and case["other"] is True for case in sample)
        contradicted = sum(case["selected"] is True and case["other"] is False for case in sample)
        missing = sum(case["selected"] is True and case["other"] is None for case in sample)
        print(f"{label} diagonals: selected_agreement={selected}/{ready} both_agree={both}"
              f" other_disagrees={contradicted} other_unavailable={missing}")
    for category in CLASSES:
        members = [case for case in complete if case["class"] == category]
        alt_counts = Counter(case["alternate"] for case in members)
        harmonic = sum(case["harmonic"] for case in members)
        print(f"{category} diagnostics: n={len(members)} alternate_clear={len(members) - alt_counts['incomplete']}"
              f" alternate_same={alt_counts[category]} harmonic={harmonic}")
    recording_week_diagnostic(rows, cases)

    weeks = omissions(complete, "week")
    deployments = omissions(complete, "deployment")
    for label, results in (("ocean-week", weeks), ("ocean-deployment", deployments)):
        largest = min(results, key=lambda row: (-row[1], row[0]))
        low, high = min(row[2] for row in results), max(row[2] for row in results)
        print(f"Omit {label}: {float(low):+.6f} to {float(high):+.6f};"
              f" largest={' '.join(largest[0])} n={largest[1]} contrast={float(largest[2]):+.6f}")
        for key, removed, value in results:
            print(f"  Omit {label} {' '.join(key)} n={removed} contrast={float(value):+.6f} ({value})")
    print("Verdict:", verdict(complete, weeks, deployments))


if __name__ == "__main__":
    main()
