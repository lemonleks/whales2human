"""Challenge the annotation direction and the choice of query within event."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import archive
from folds import Groups, Panel
from nearest import Lookup
from primary import heading, summary


def report(groups):
    heading()
    for name, changed in [("S01-query", Panel(groups, query="S01")),
                          ("last-query", Panel(groups, last=True))]:
        summary(name, Lookup(changed))
        print("references", len(changed.refs))
        if name == "last-query":
            first = Panel(groups)
            keys = {groups.event[r.key]: r for r in first.queries}
            assert keys.keys() == {groups.event[r.key] for r in changed.queries}
            replaced = [(keys[groups.event[r.key]], r) for r in changed.queries
                        if keys[groups.event[r.key]] != r]
            print("different query rows", len(replaced),
                  "different ending labels", sum(a.ends != b.ends for a, b in replaced))


if __name__ == "__main__":
    report(Groups(archive.inventory(sys.argv[1])))
