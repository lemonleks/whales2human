"""Retrospective whole-component deletion for disputed listings and timings."""

from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import archive
from folds import Groups, Panel
from nearest import Lookup
from primary import heading, summary


def flagged(folder, groups):
    flags = defaultdict(set)

    def mark(reason, key):
        if key in groups.event:
            flags[reason].add(groups.event[key])

    for row in archive.local("shared"):
        for field in ("line", "other_line"):
            key = archive.NAMES[row["table"]], int(row[field])
            if key in groups.index:
                assert groups.index[key].tag == row["tag"]
            mark("shared-click", key)
    for row in archive.local("repairs"):
        mark("repair-list", ("S19A", int(row["line"])))
    for r in groups.rows:
        if r.tag == "sw061b":
            mark("sw061b", r.key)
        if r.tag == "sw078c" and r.start >= 16346:
            mark("late-sw078c", r.key)
    for source, spec in archive.FILES.items():
        for i, r in enumerate(archive.read(Path(folder), spec), 2):
            for k in range(1, int(r["nClicks"])):
                gap = D(r.get(f"ICI{k}") or "NaN")
                if not gap.is_finite() or gap < D(".001"):
                    mark("incomplete-or-tiny", (source, i))
                    break
    return flags


def report(folder, groups):
    flags = flagged(folder, groups)
    bad = set().union(*flags.values())
    original, clean = Panel(groups), Panel(groups, excluded=bad)
    for name in ("shared-click", "repair-list", "sw061b", "late-sw078c", "incomplete-or-tiny"):
        print("flagged components", name, len(flags[name]))
    print("union", len(bad), "queries removed", len(original.queries)-len(clean.queries),
          "references removed", len(original.refs)-len(clean.refs))
    print("lost dates", sorted(set(original.dates)-set(clean.dates)))
    assert not any(groups.event[r.key] in bad for r in clean.refs + clean.queries)
    heading()
    summary("retrospective", Lookup(clean))


if __name__ == "__main__":
    report(sys.argv[1], Groups(archive.inventory(sys.argv[1])))
