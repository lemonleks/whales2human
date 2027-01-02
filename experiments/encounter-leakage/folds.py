"""Define query anchors and nested training exclusions without reading labels."""

from collections import Counter
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import archive
from graph import Groups

CHAIN = ("file", "event", "scene", "date", "block")
ALL = ("file", "rec", "tag", "event", "scene", "date", "block")


class Panel:
    def __init__(self, groups, query="S19A", last=False, excluded=()):
        drop = set(excluded)
        anchors, references = {}, []
        q_order = Counter()
        for r in groups.rows:
            event = groups.event[r.key]
            if not r.prefix or event in drop:
                continue
            if r.source != query:
                references.append(r)
            else:
                q_order[event] += 1
                if last or event not in anchors:
                    anchors[event] = r
        self.groups = groups
        self.queries = sorted(anchors.values(), key=lambda r: r.line)
        self.refs = sorted(references, key=lambda r: r.line)
        self.discarded = q_order.total() - len(anchors)
        self.dates = sorted({q.day for q in self.queries})
        self.blocks = sorted({q.block for q in self.queries})
        if len(self.blocks) < 5:
            raise ValueError("ABSTAIN fewer than five scored blocks")
        self.r_codes, self.q_codes = {}, {}
        getters = {
            "rec": lambda r: r.rec,
            "tag": lambda r: r.tag,
            "event": lambda r: groups.event[r.key],
            "scene": lambda r: groups.scene[r.key],
            "date": lambda r: r.day,
            "block": lambda r: r.block,
        }
        for kind, getter in getters.items():
            codes = {}
            for data, target in [(self.refs, self.r_codes), (self.queries, self.q_codes)]:
                target[kind] = np.array([codes.setdefault(getter(r), len(codes)) for r in data])

    def masks(self, i, kinds=ALL, valid=None):
        if valid is None:
            valid = np.ones(len(self.refs), dtype=bool)
        masks = {k: valid if k == "file" else valid & (self.r_codes[k] != self.q_codes[k][i])
                 for k in kinds}
        if min(m.sum() for m in masks.values()) < 5:
            raise ValueError("ABSTAIN training pool below five")
        return masks


def audit(panel):
    print("queries", len(panel.queries), "extra eligible query rows", panel.discarded,
          "references", len(panel.refs), "dates", len(panel.dates), "blocks", len(panel.blocks))
    sizes = {k: [] for k in ALL}
    levels = CHAIN[1:]
    exposed = {k: Counter() for k in ALL}
    for i, query in enumerate(panel.queries):
        masks = panel.masks(i)
        for a, b in zip(CHAIN, CHAIN[1:]):
            assert not (masks[b] & ~masks[a]).any()
        for kind, m in masks.items():
            sizes[kind].append(m.sum())
            for level in levels:
                exposed[kind][level] += int((m & ~masks[level]).any())
    print("split training-min training-max queries-exposed-to event scene date block")
    for kind in ALL:
        print(kind, min(sizes[kind]), max(sizes[kind]), *(exposed[kind][x] for x in levels))
    assert all(exposed[k][k] == 0 for k in levels)


if __name__ == "__main__":
    audit(Panel(Groups(archive.inventory(sys.argv[1]))))
