"""Audit which chain links actually change when a count changes."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run


def panel(table, pairs):
    with redirect_stdout(StringIO()):
        obs, days, targets, _, _ = run.prepare(Path(table), Path(pairs))
    assert obs.shape == (416, 2) and len(targets) == 368
    return obs, days, targets


def incidence(mask, days, targets):
    # Every non-target starts a chain. A new chain has no incoming edge.
    starts = np.ones(len(days), dtype=bool)
    starts[targets] = False
    chain = np.cumsum(starts)
    assert starts[0] and np.all(days[targets] == days[targets-1])
    for day in sorted(set(days)):
        edges = targets[days[targets] == day]
        slots = mask & (days == day)
        left, right = mask[edges-1], mask[edges]
        yield (day, sum(slots), len(set(chain[slots])), sum(left & ~right),
               sum(right & ~left), sum(left & right), sum(left | right))


if __name__ == "__main__":
    obs, days, targets = panel(*sys.argv[1:])
    print("kind day slots chains predecessor-only target-only both affected-edges")
    for kind, values in [("raw", obs), ("binned", np.clip(obs, 4, 8))]:
        differs = values[:, 0] != values[:, 1]
        for day, *counts in incidence(differs, days, targets):
            print(kind, run.DAYS[day], *counts)
