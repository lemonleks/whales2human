"""Reconstruct the twelve reported hit/total pairs before any forecast fits."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sources import check
from periods import read_tables
from remote import read_remote, first_views
from cases import describe

CELLS = [(True, True), (True, False), (False, True), (False, False)]
TARGETS = {
    "train": [(23, 35), (7, 28), (13, 64), (5, 302)],
    "older": [(3, 4), (1, 7), (3, 44), (3, 223)],
    "later": [(2, 2), (7, 9), (3, 24), (1, 130)],
}


def cells(rows):
    out = []
    for key in CELLS:
        y = [r.seven for r in rows if (r.sharp, r.quick) == key]
        out.append((sum(y), len(y)))
    return out


def inventory(root):
    sheets = check(root)
    train, older = read_tables(root)
    later = read_remote(sheets)
    raw = dict(train=train, older=older, later=later)
    base = dict(train=first_views(train, "train"), older=older,
                later=first_views(later, "local"))
    panels = {}
    agreement = True
    for name in TARGETS:
        print(name, "excluded views", len(raw[name])-len(base[name]))
        panels[name] = describe(base[name])
        found = cells(panels[name])
        print("cells", found, "agree", found == TARGETS[name])
        agreement &= found == TARGETS[name]
    print("historical remote filter")
    legacy = describe(first_views(later, "legacy"))
    print("cells", cells(legacy), "agree", cells(legacy) == TARGETS["later"])
    return panels, base, raw, legacy, agreement


if __name__ == "__main__":
    inventory(Path(sys.argv[1]))
