"""Recount the frozen Gulf clock audit using rational interval bounds."""

import csv
from collections import Counter
from fractions import Fraction
import hashlib
from io import StringIO
from statistics import median
import subprocess


BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
DIGESTS = (
    "a559654b55335acf80512ca3ace4cc79962a5852de3d80b960468659daea2e37",
    "91f85e1351313b2e1130f8111285c97d76c4de61955b257d3fbbf072ed3a972a",
    "53b7efb11ac4bb2301c0387385a1d88ebf6b602ca02ca585e1d4f30df86ca540",
)


def recount():
    half_tick = Fraction(1, 20)
    parent, table, blocks, dates = Counter(), Counter(), Counter(), Counter()
    seen, positive = set(), []
    for part, digest in enumerate(DIGESTS, 1):
        ref = f"{BASE}:experiments/own-clicks/live-{part}.csv"
        data = subprocess.run(["git", "show", ref], check=True, capture_output=True).stdout
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Unpinned bytes for {ref}")
        reader = csv.reader(StringIO(data.decode("utf-8")))
        index = {column: i for i, column in enumerate(next(reader))}
        for fields in reader:
            field = lambda name: fields[index[name]]
            if field("sea") != "gulf":
                continue
            key = tuple(field(k) for k in ["deployment", "encounter", "file", "start", "kind"])
            if key in seen:
                raise ValueError(f"Ambiguous repeated row {key}")
            seen.add(key)
            if not field("second_click") or field("kind") == "lost" or not field("second_left"):
                continue
            if (field("second_after"), field("second_sure")) != ("0", "1"):
                continue
            hit = int(field("second_left")) in (0, 1, 2)
            parent[hit] += 1
            day = field("file")[:8]
            if field("deployment") == "dep04_s9" and day >= "20200402":
                continue
            ready = Fraction(field("since_ms"))
            deadline = Fraction(field("second_end_ms"))
            if ready - half_tick > deadline + half_tick:
                category = "pre-seed"
            elif ready + half_tick < deadline - half_tick:
                category = "seed earlier"
            else:
                category = "rounding band"
            table[category, hit] += 1
            blocks[int(field("encounter")), category, hit] += 1
            dates[day, category, hit] += 1
            if ready > deadline:
                positive.append(ready - deadline)
    if parent != Counter({True: 733, False: 493}):
        raise ValueError(f"Parent totals differ: {parent}")
    counts = lambda a, label: f"{a[label, True]}/{a[label, True] + a[label, False]}"
    categories = ("pre-seed", "rounding band", "seed earlier")
    print("Independent right/nominal: " + " | ".join(counts(table, k) for k in categories))
    for label, grouped in (("encounters", blocks), ("UTC dates", dates)):
        all_groups = {group for group, _, _ in grouped}
        affected = {group for group, category, _ in grouped if category == "pre-seed"}
        print(f"Independent affected {label}: {len(affected)}/{len(all_groups)}")
    size = Counter()
    for (block, _, _), count in blocks.items():
        size[block] += count
    largest = max(size, key=lambda block: (size[block], -block))
    rest = Counter()
    for (block, category, hit), count in blocks.items():
        if block != largest:
            rest[category, hit] += count
    print(f"Independent without {largest}: " + " | ".join(counts(rest, k) for k in categories))
    if positive:
        print(f"Independent positive deficit: median {float(median(positive)):g} ms, "
              f"maximum {float(max(positive)):g} ms across {len(positive)} rows")


if __name__ == "__main__":
    recount()
