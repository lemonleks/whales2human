"""Discard each deployment block from both query and reference sides."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import archive
from folds import Groups, Panel
from nearest import Lookup
from primary import heading, summary


def report(lookup):
    heading()
    total = summary("all", lookup)
    # Reuse the feature ranking only. Every vote and common size is recomputed.
    penalties = [summary(block, lookup, omit=block) for block in lookup.panel.blocks]
    print("matched deletion range", f"{min(penalties):+.9f}", f"{max(penalties):+.9f}")
    print("PASS" if total >= .05 and min(penalties) > 0 else "FAIL")


if __name__ == "__main__":
    report(Lookup(Panel(Groups(archive.inventory(sys.argv[1])))))
