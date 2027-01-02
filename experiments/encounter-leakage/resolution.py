"""Stress the rank order with coarser clocks and reversed ties."""

from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import archive
from folds import Groups, Panel
from nearest import Lookup
from primary import heading, summary


def report(lookup):
    panel = lookup.panel
    heading()
    for name, coarse, reverse in (("10ms", True, False), ("reverse-ties", False, True)):
        other = Lookup(panel, coarse, reverse)
        summary(name, other)
        print("file ties", np.count_nonzero(other.ties > 1),
              "file winner changed", np.count_nonzero(other.order[:, 0] != lookup.order[:, 0]))
        changed = 0
        for i in range(len(panel.queries)):
            valid = panel.masks(i, ("event",))["event"]
            a, b = lookup.order[i], other.order[i]
            changed += int(a[valid[a].argmax()] != b[valid[b].argmax()])
        print("event winner changed", changed)


if __name__ == "__main__":
    report(Lookup(Panel(Groups(archive.inventory(sys.argv[1])))))
