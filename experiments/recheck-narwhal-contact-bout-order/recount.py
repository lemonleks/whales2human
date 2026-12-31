"""Independently recount the primary contrast using timestamp-indexed rows."""
import argparse
import hashlib
import math
from collections import defaultdict
from datetime import datetime
from fractions import Fraction
from itertools import combinations
from pathlib import Path


def recount(path):
    marks = {}
    seconds_by_index = {}
    tied = set()
    origin = None
    with path.open(encoding="utf-8") as source:
        next(source)
        for index, line in enumerate(source):
            stamp, _, *fields = line.rstrip("\n").split("\t")
            clock = datetime.strptime(stamp.strip(), "%m/%d/%y %H:%M:%S")
            if origin is None:
                origin = clock
            second = int((clock - origin).total_seconds())
            seconds_by_index[index] = second
            if second < 600:
                continue
            own = set()
            multiplicity = 0
            for field in fields:
                value = field.strip()
                if value in ("contactCall", "mixedCall", "pulsedCall", "tonalCall"):
                    own.add(value)
                    multiplicity += 1
            if multiplicity == 1:
                marks[index] = own == {"contactCall"}
            elif multiplicity > 1:
                tied.add(index)

    groups = []
    preceding = None
    for row in marks:
        if preceding is None:
            groups.append([row])
        else:
            elapsed = seconds_by_index[row] - seconds_by_index[preceding]
            if elapsed > 30 or elapsed != row - preceding or any(preceding < t < row for t in tied):
                groups.append([row])
            else:
                groups[-1].append(row)
        preceding = row

    observed = opportunities = informative = 0
    expectation = Fraction(0)
    deployment_counts = {0: 1}
    for group in groups:
        n = len(group)
        k = sum(marks[row] for row in group)
        edges = set()
        for position in range(1, n):
            left, right = group[position - 1:position + 1]
            if 2 <= seconds_by_index[right] - seconds_by_index[left] <= 9:
                edges.add((position - 1, position))
                observed += marks[left] and marks[right]
        opportunities += len(edges)
        if edges:
            expectation += len(edges) * Fraction(k * (k - 1), n * (n - 1))
        if math.comb(n, k) > 100_000:
            raise ValueError("Independent enumeration exceeds its bound")
        counts = defaultdict(int)
        for case in combinations(range(n), k):
            assignment = set(case)
            hits = sum(left in assignment and right in assignment for left, right in edges)
            counts[hits] += 1
        assert Fraction(sum(hits * weight for hits, weight in counts.items()), sum(counts.values())) == (
            len(edges) * Fraction(k * (k - 1), n * (n - 1)) if n > 1 else 0
        )
        informative += len(counts) > 1
        updated = defaultdict(int)
        for observed_so_far, global_weight in deployment_counts.items():
            for local_hits, local_weight in counts.items():
                updated[observed_so_far + local_hits] += global_weight * local_weight
        deployment_counts = updated

    total_weight = sum(deployment_counts.values())
    tail = Fraction(sum(weight for hits, weight in deployment_counts.items() if hits >= observed), total_weight)
    return observed, opportunities, expectation, len(groups), informative, tail

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    args = parser.parse_args()
    pins = (
        ("Eistla", "9883a3483c38788a9900b6fb3d5c0e9c7c2e32c1029e7b497f5a6484105fa973"),
        ("Thora", "1c40748e97ace42947a3523832bf44f3dd1639222a4edcad621546200e80dc0f"),
    )
    for name, pin in pins:
        path = args.inputs / f"{name}_FS.txt"
        assert hashlib.sha256(path.read_bytes()).hexdigest() == pin
        observed, eligible, expected, bouts, informative, tail = recount(path)
        print(f"Recount {name}: {observed}/{eligible} vs {float(expected):.6f} expected, {bouts} bouts")
        print(f"  exact enumeration of all bouts: {informative} informative, p={float(tail):.8g}")


if __name__ == "__main__":
    main()
