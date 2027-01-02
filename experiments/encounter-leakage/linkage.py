"""Check whether broadened onset groups alone explain apparent leakage."""

from decimal import Decimal as D
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import archive
from folds import Groups, Panel
from nearest import Lookup
from primary import heading, summary


def report(rows):
    heading()
    for tolerance in (D(".005"), D(".500")):
        groups = Groups(rows, tolerance)
        lookup = Lookup(Panel(groups))
        summary(f"onset-{tolerance}", lookup)
        same = sum(groups.event[q.key] == groups.event[lookup.panel.refs[j].key]
                   for q, j in zip(lookup.panel.queries, lookup.order[:, 0], strict=True))
        print("components", len(set(groups.event.values())),
              "queries whose nearest reference is linked", same)


if __name__ == "__main__":
    report(archive.inventory(sys.argv[1]))
