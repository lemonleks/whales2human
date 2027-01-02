"""The null cells of the tag onset bench, with every band counted by the nearer side.

Added after the full run, by the supervisor of that run. Exploratory: the rates of the
plan's count had been read when this was written. Nothing in tools/tag_onset_bench.py
and nothing in output.txt is changed.

The plan counts a band by distance from zero: k is the number of chance sets whose
score is at least as far from zero as the observed score, and p = (k + 1) / 201. That
count is fair when the chance sets are centred on zero. When they are centred somewhere
else it asks a different question from the one a reader usually asks of a control,
which is whether the observed score lies outside the controls.

This file counts the other way, the way of `band_one` in tools/onset_bench.py (T-4217,
the score as one more set): with `low` the chance sets at or below the observed score
and `high` those at or above it,

    p = min(1, 2 * (min(low, high) + 1) / (sets + 1))

A tie counts on both sides. A chance set with no cue left counts on both sides. With
200 sets a fair band is found in 10 of 201 studies, 4.98%.

Same studies, same seeds, same chance sets as output.txt: only the count differs. The
three readings against zero (Zb, Zf, Zs) use no band, so their lines must equal the
lines in output.txt, and the program stops if they do not.

From the repository root:

    python3 -I experiments/tag-onset-bench/rank.py | diff experiments/tag-onset-bench/rank.txt -
"""
import math
import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import tag_onset_bench as tb  # noqa: E402


def rank_p(observed, sets):
    """Two-sided rank of the observed score among the chance sets, as one more set."""
    if observed is None or (isinstance(observed, float) and math.isnan(observed)):
        return 1.0
    values = np.asarray(sets, dtype=np.float64).ravel()
    if values.size == 0:
        return 1.0
    missing = np.isnan(values)
    low = int(np.count_nonzero(missing | (values <= float(observed) + 1e-12)))
    high = int(np.count_nonzero(missing | (values >= float(observed) - 1e-12)))
    return min(1.0, 2 * (min(low, high) + 1) / (values.size + 1))


def main(argv=None):
    jobs = os.cpu_count() or 1
    if argv is None:
        argv = sys.argv[1:]
    if len(argv) == 2 and argv[0] == "--jobs":
        jobs = max(1, int(argv[1]))
    elif argv:
        raise SystemExit("usage: rank.py [--jobs N]")
    tb.ensure()
    tb.band_p = rank_p  # forked workers inherit the patched module
    cells = [c for c in tb.cell_list("full") if c["name"] not in ("busy", "plant")]
    committed = (Path(__file__).resolve().parent / "output.txt").read_text().splitlines()
    print("tag-onset-bench rank reading: bands counted by the nearer side, the observed score as one more set")
    for cell in cells:
        acc = tb.run_cells([cell], jobs)[tb._key(cell)]
        lines = tb.format_cell(cell, acc)
        start = committed.index(lines[0]) if lines[0] in committed else -1
        if start < 0:
            raise SystemExit("STOP the cell header is not in output.txt: " + lines[0])
        block = committed[start:start + len(lines)]
        for mine, theirs in zip(lines, block):
            if mine.split(" ", 1)[0] in ("Zb", "Zf", "Zs") and mine != theirs:
                raise SystemExit("STOP a reading against zero differs from output.txt: " + mine)
        for line in lines:
            print(line, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
