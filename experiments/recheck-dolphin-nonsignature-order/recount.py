"""Independently recount a PDF transcription and optionally verify search witnesses."""

from argparse import ArgumentParser
from collections import Counter
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import csv
import json


def pdf_rows(path):
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as file:
        for index, (id_flag, related, unrelated, coa1, coa2) in enumerate(csv.reader(file), 1):
            flagged = id_flag.endswith("a")
            receiver = id_flag.removesuffix("a")
            rows.append((index, receiver, int(flagged), int(related), int(unrelated),
                         Decimal(coa1).normalize(), Decimal(coa2).normalize()))
    return rows


def min_turns(n, published_mean):
    return -(-(Fraction(published_mean) - Fraction(1, 20)) * n // 1)


def recount_witness(rows, keys, subset, use_w, expected, metric, dominant, clean_means):
    if len(keys) != 20 or len(set(keys)) != 20:
        raise ValueError("Expected 20 distinct related-first trials")
    first_indices = set(keys)
    positions = [[], []]
    eligible = [
        row for row in rows if row[5] != row[6]
        and (subset != "unflagged" or not row[2])
        and (subset != "without_dominant" or row[1] != dominant)
    ]
    multiplicity = Counter(row[1] for row in eligible)
    for index, receiver, _, related, unrelated, coa_related, coa_unrelated in eligible:
        related_first = index in first_indices
        higher_is_related = coa_related > coa_unrelated
        higher_first = related_first == higher_is_related
        high, low = (related, unrelated) if higher_is_related else (unrelated, related)
        positions[int(not higher_first)].append((high - low, Fraction(1, multiplicity[receiver])))
    higher_first, higher_second = [
        sum(turns * weight for turns, weight in pairs) / sum(weight for _, weight in pairs)
        for pairs in positions
    ]
    actual = {
        "higher_first": higher_first,
        "higher_second": higher_second,
        "association": (higher_first + higher_second) / 2,
        "order": (higher_first - higher_second) / 2,
    }[metric]
    if actual != Fraction(expected):
        raise ValueError("Witness contrast disagrees with PDF recount")
    for clean_only, displayed_first, displayed_second, expected_rank in (
        (False, "12.5", "10.3", Fraction("193.5")),
        (True, "14.4", "12.3", Fraction("94.5")),
    ):
        first_total = second_total = total_rows = 0
        differences = []
        for index, _, flagged, related, unrelated, _, _ in rows:
            if clean_only and flagged:
                continue
            first, second = (related, unrelated) if index in first_indices else (unrelated, related)
            first_total += first
            second_total += second
            total_rows += 1
            if first != second:
                differences.append(first - second)
        if not clean_only or clean_means:
            for total, published in ((first_total, displayed_first), (second_total, displayed_second)):
                if abs(Fraction(total, total_rows) - Fraction(published)) > Fraction(1, 20):
                    raise ValueError("Witness means disagree with the published margins")
        if use_w:
            ranks = {}
            sorted_differences = sorted(map(abs, differences))
            for magnitude in set(sorted_differences):
                positions = [i for i, d in enumerate(sorted_differences, 1) if magnitude == d]
                ranks[magnitude] = Fraction(sum(positions), len(positions))
            sums = [sum(ranks[abs(d)] for d in differences if sign * d > 0) for sign in (1, -1)]
            if expected_rank not in sums:
                raise ValueError("Witness signed ranks disagree with the published margins")


def invariants(data):
    for mode, subsets in data.items():
        if mode == "dominant_receiver":
            yield mode, data[mode]
            continue
        for subset, summary in subsets.items():
            fixed = {key: value for key, value in summary.items() if key != "ranges"}
            ranges = {name: [item["value"] for item in endpoints]
                      for name, endpoints in summary["ranges"].items()}
            yield (mode, subset), (fixed, ranges)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("pdf_entry", type=Path)
    parser.add_argument("html_entry", type=Path)
    parser.add_argument("--audit", type=Path, nargs=2)
    args = parser.parse_args()
    rows = pdf_rows(args.pdf_entry)
    normalized = "".join(",".join(map(str, row)) + "\n" for row in rows).encode("utf-8")
    if normalized != args.html_entry.read_bytes():
        raise ValueError("PDF and HTML transcriptions differ")
    print(f"PDF and PMC table entries agree: {len(rows)} rows, SHA-256 {sha256(normalized).hexdigest()}")
    retained = [row for row in rows if not row[2]]
    related = sum(r[3] for r in retained)
    unrelated = sum(r[4] for r in retained)
    first = min_turns(len(retained), "14.4")
    second = min_turns(len(retained), "12.3")
    print(f"Unflagged table total: {related}+{unrelated}={related+unrelated}")
    print(f"Printed unflagged means require at least {first}+{second}={first+second}")
    if related + unrelated >= first + second:
        raise ValueError("The expected incompatible totals disappeared")
    if args.audit:
        solutions = [json.loads(path.read_text(encoding="utf-8")) for path in args.audit]
        if dict(invariants(solutions[0])) != dict(invariants(solutions[1])):
            raise ValueError("The two groupings disagree")
        checked = 0
        for solution in solutions:
            for mode in ("rounded_means", "also_signed_ranks"):
                for subset, summary in solution[mode].items():
                    for metric, endpoints in summary["ranges"].items():
                        for endpoint in endpoints:
                            recount_witness(rows, endpoint["related_first"], subset,
                                            mode == "also_signed_ranks", endpoint["value"],
                                            metric, solution["dominant_receiver"], clean_means=False)
                            checked += 1
        print(f"Exploratory partitions agree exactly; PDF witness recounts: {checked}")


if __name__ == "__main__":
    main()
