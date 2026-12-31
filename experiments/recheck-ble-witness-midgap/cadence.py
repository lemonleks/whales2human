"""Replay the post-hoc Blake cadence and timing comparisons from pinned tables."""
from fractions import Fraction
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import read_sources, recount, wide

METHODS = ("transfer", "last", "median", "mean", "trend", "mirror")


def main():
    tables = read_sources()
    _, _, _, geometry = recount(tables)
    primary = {r["target"] for r in tables["views.csv"] if r["panel"] == "R"}
    hits = {}
    for row in tables["hits.csv"]:
        key = row["target"], row["t4"], row["method"]
        if row["method"] in METHODS and key[:2] in geometry:
            assert key not in hits
            hits[key] = row

    all_votes, common_votes = [], []
    witness_error, midpoint_error = [], []
    for key, (reference, h2) in geometry.items():
        if key[0] not in primary:
            continue
        anchor = int(key[1])
        rows = [hits[(*key, method)] for method in METHODS]
        centers = [int(row["center"]) for row in rows]
        votes = [int(row["hit"]) for row in rows]
        all_votes.append(votes)
        if all(row["near"] == "0" and
               all(wide(center + edge, anchor, reference, Fraction(h2, 2)) for edge in (-64, 64))
               for row, center in zip(rows, centers)):
            common_votes.append(votes)
        if votes[0]:
            delta = int(rows[0]["delta"])
            witness_error.append(abs(delta))
            midpoint_error.append(abs(centers[0] + delta - Fraction(anchor + reference, 2)))

    print("Methods: " + "/".join(METHODS))
    for scope, votes in (("all eligible", all_votes), ("common unlisted bounds", common_votes)):
        print(f"R {scope} {len(votes)}: " + "/".join(str(sum(column)) for column in zip(*votes)))
    n = len(witness_error)
    print(f"Witness peak offsets: {sum(e <= 4 for e in witness_error)}/{n} within 0.25 ms, "
          f"{sum(e <= 16 for e in witness_error)}/{n} within 1 ms")
    print(f"Midpoint offsets: {sum(e <= 64 for e in midpoint_error)}/{n} within 4 ms, "
          f"median {float(median(midpoint_error)/16):.5f} ms, max {float(max(midpoint_error)/16):.5f} ms")


if __name__ == "__main__":
    main()
