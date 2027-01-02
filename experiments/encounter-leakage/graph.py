"""Construct event and scene components before filtering, including rejected rows."""

from collections import Counter
from decimal import Decimal as D
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from alignment import cross
import archive


class Forest:
    def __init__(self, keys):
        self.parent = {k: k for k in keys}

    def find(self, key):
        p = self.parent
        while key != p[key]:
            p[key] = p[p[key]]
            key = p[key]
        return key

    def join(self, a, b):
        x, y = sorted([self.find(a), self.find(b)])
        self.parent[y] = x

    def labels(self):
        return {key: self.find(key) for key in self.parent}


def paired_links(rows):
    index = {r.key: r for r in rows}
    for lnk in archive.local("pairs"):
        if lnk["table"] not in archive.NAMES:
            continue
        src = archive.NAMES[lnk["table"]]
        a, b = (src, int(lnk["line"])), (src, int(lnk["other_line"]))
        assert index[a].tag == lnk["tag"] and index[b].tag == lnk["other_tag"]
        assert index[a].day == index[b].day
        if index[a].block:
            yield a, b


class Groups:
    def __init__(self, rows, tolerance=D(".100")):
        self.rows = [r for r in rows if r.block]
        self.index = {r.key: r for r in self.rows}
        assert len(self.index) == len(self.rows)
        forest = Forest(self.index)
        for a, b in cross(self.rows, tolerance):
            forest.join(a, b)
        self.onset = forest.labels()
        for a, b in paired_links(rows):
            forest.join(a, b)
        self.event = forest.labels()
        first = {}
        for r in self.rows:
            key = (r.source, r.tag, r.rec)
            forest.join(r.key, first.setdefault(key, r.key))
        self.scene = forest.labels()
        for r in self.rows:
            k = r.key
            assert self.event[self.onset[k]] == self.event[k]
            assert self.scene[self.event[k]] == self.scene[k]
            assert self.index[self.scene[k]].day == r.day


def report(g):
    print("unit components largest both-exports multiple-tags supported-by-either")
    for name in ("onset", "event", "scene"):
        mapping = getattr(g, name)
        counts = Counter(mapping.values())
        sources, tags, eligible = set(), set(), set()
        for r in g.rows:
            k = mapping[r.key]
            if r.source != g.index[k].source:
                sources.add(k)
            if r.tag != g.index[k].tag:
                tags.add(k)
            if r.prefix:
                eligible.add(k)
        print(name, len(counts), max(counts.values()), len(sources), len(tags), len(eligible))
        if name == "event":
            print("event rows per component", sorted(Counter(counts.values()).items()))


if __name__ == "__main__":
    report(Groups(archive.inventory(sys.argv[1])))
