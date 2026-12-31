"""Recount the matched-pair summary by multiplying stratum frequencies."""

from collections import Counter, defaultdict
from itertools import combinations_with_replacement
from math import comb
from pathlib import Path
import runpy

score = runpy.run_path(str(Path(__file__).with_name("score.py")))
load = score["load"]
tally = score["tally"]
summarize = score["summarize"]
emit = score["emit"]
GROUPS = score["GROUPS"]
SPACINGS = score["SPACINGS"]


def recount(frequencies):
    """Use cells ordered by count: higher-count label minus lower-count label."""
    totals = {group: Counter() for group in GROUPS}
    for stratum, frequencies_in_stratum in frequencies.items():
        for low, high in combinations_with_replacement(sorted(frequencies_in_stratum), 2):
            n_low = frequencies_in_stratum[low]
            ways = comb(n_low, 2) if low == high else n_low * frequencies_in_stratum[high]
            if ways == 0:
                continue
            count_tie = low[0] == high[0]
            prior = high[1] - low[1]
            future = high[2] - low[2]
            result = (
                0 if count_tie else prior,
                0 if count_tie else future,
                count_tie,
                prior == 0,
                future == 0,
            )
            totals[stratum[0]][result] += ways
    return totals


def compare(anchors, spacing, frequencies, omitted):
    cells = recount(frequencies)
    direct, _ = tally([row for row in anchors if row.identifier != omitted], spacing)
    if direct != cells:
        raise ValueError(f"Recount mismatch at {spacing} ms, deletion {omitted}")
    return {(spacing, group): summarize(cells[group]) for group in GROUPS}


def main():
    anchors, excluded = load()
    baseline = {}
    deletions = {row.identifier: {} for row in anchors}
    for spacing in SPACINGS:
        frequencies = defaultdict(Counter)
        for row in anchors:
            frequencies[row.stratum][row.counts[spacing], row.prior, row.future] += 1
        baseline.update(compare(anchors, spacing, frequencies, None))
        for row in anchors:
            cell = row.counts[spacing], row.prior, row.future
            frequencies[row.stratum][cell] -= 1
            deletions[row.identifier].update(compare(anchors, spacing, frequencies, row.identifier))
            frequencies[row.stratum][cell] += 1
    emit(anchors, excluded, baseline, deletions)
    print(f"Independent frequency recount matched at both spacings for baseline and {len(anchors)} deletions.")


if __name__ == "__main__":
    main()
