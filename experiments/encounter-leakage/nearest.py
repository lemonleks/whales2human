"""Rank by the four available gaps only. Evaluate one and five reference votes."""

from collections import Counter
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import archive
from folds import Groups, Panel, ALL


def features(rows, coarse):
    x = np.asarray([r.prefix for r in rows], dtype=np.int64)
    if coarse:
        # Exact ties to even in units of 10 ms.
        a, b = np.divmod(x, 10000)
        return a + ((b > 5000) | ((b == 5000) & (a % 2 == 1)))
    return x


class Lookup:
    def __init__(self, panel, coarse=False, reverse=False):
        self.panel = panel
        self.labels = np.array([r.ends for r in panel.refs])
        q = features(panel.queries, coarse)
        x = features(panel.refs, coarse)
        self.order = np.empty((len(q), len(x)), dtype=np.int32)
        self.distance = np.empty(len(q), dtype=np.int64)
        self.ties = np.empty(len(q), dtype=np.int32)
        for i, prefix in enumerate(q):
            delta = np.abs(x - prefix).sum(axis=1)
            if reverse:
                rank = len(x) - 1 - np.argsort(delta[::-1], kind="stable")
            else:
                rank = np.argsort(delta, kind="stable")
            self.order[i] = rank
            self.distance[i] = delta[rank[0]]
            self.ties[i] = np.count_nonzero(delta == self.distance[i])

    def errors(self, i, mask):
        ranking = self.order[i]
        chosen = ranking[mask[ranking]]
        misses = self.labels[chosen] != self.panel.queries[i].ends
        return chosen, misses


def report(lookup):
    panel = lookup.panel
    print("queries with exact prefix", sum(lookup.distance == 0),
          "nearest ties", sum(lookup.ties > 1), "largest tie", max(lookup.ties))
    print("split queries one-misses five-misses majority-misses neighbor-shares event scene date block")
    stats = {kind: Counter() for kind in ALL}
    for i, query in enumerate(panel.queries):
        for kind, pool in panel.masks(i).items():
            chosen, misses = lookup.errors(i, pool)
            winner = chosen[0]
            majority = 2 * np.count_nonzero(lookup.labels[chosen]) >= len(chosen)
            stats[kind].update(one=int(misses[0]), five=int(misses[:5].sum() >= 3),
                               majority=int(majority != query.ends))
            for level in ("event", "scene", "date", "block"):
                stats[kind][level] += int(panel.r_codes[level][winner] == panel.q_codes[level][i])
    for kind, counts in stats.items():
        print(kind, len(panel.queries), *(counts[k] for k in
              ("one", "five", "majority", "event", "scene", "date", "block")))


if __name__ == "__main__":
    report(Lookup(Panel(Groups(archive.inventory(sys.argv[1])))))
