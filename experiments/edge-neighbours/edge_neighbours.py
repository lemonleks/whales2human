"""Check whether edge pulses are quieter than both directly linked neighbours."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np


def load_trend(ref):
    path = ref.resolve() / "level-trend" / "level_trend.py"
    digest = sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if digest != "e789ad7793832ef40e84d4f501899c166274d9b3d0bb17f66c316122b159d69b":
        raise ValueError("changed #5511 scorer")
    sys.path.insert(0, str(path.parent))
    import level_trend
    return level_trend


def marks(keys):
    return {(b, tick) for key in keys for b, tick in enumerate(key)}


class Links:
    """Keys are BCDA tick tuples. An edge is (window index, position 0 or 3)."""

    def __init__(self, windows):
        self.windows = windows
        self.before = defaultdict(set)
        self.after = defaultdict(set)
        self.interior = set()
        self.exact = defaultdict(set)
        self.b_only = defaultdict(set)
        assignments = defaultdict(set)
        for row in windows:
            self.interior.update(row[1:3])
            for key in row:
                for mark in enumerate(key):
                    assignments[mark].add(key)
            for a, b in zip(row, row[1:]):
                self.after[a].add(b)
                self.before[b].add(a)
        self.collisions = {key for keys in assignments.values() if len(keys) > 1 for key in keys}

        for i, left in enumerate(windows):
            for k, right in enumerate(windows):
                if all(a[0] == b[0] for a, b in zip(left[1:], right[:3], strict=True)):
                    self.b_only[i, 3].add(k)
                    self.b_only[k, 0].add(i)
                    if left[1:] == right[:3]:
                        self.exact[i, 3].add(k)
                        self.exact[k, 0].add(i)

    def describe(self):
        print("side slots B_pairs exact_pairs extra_pairs B_slots exact_slots multiple_exact")
        for j in (0, 3):
            edges = [(i, j) for i in range(len(self.windows))]
            b, full = [[len(table[e]) for e in edges] for table in (self.b_only, self.exact)]
            print(j+1, len(edges), sum(b), sum(full), sum(b)-sum(full), sum(map(bool, b)),
                  sum(map(bool, full)), sum(n > 1 for n in full))
        print("unique_keys keys_sharing_local_marks", len(set(self.before) | set(self.after)),
              len(self.collisions))

    def pool(self, edges):
        targets = defaultdict(list)
        for i, j in edges:
            targets[self.windows[i][j]].append((i, j))
        return targets

    def disjoint(self, targets):
        seen, kept = set(), {}
        for key, edges in sorted(targets.items()):
            keys = {k for i, _ in edges for k in self.windows[i]}
            used = marks(keys | self.before[key] | self.after[key])
            if seen.isdisjoint(used):
                kept[key] = edges
                seen.update(used)
        return kept

    def classify(self, key, edges, levels, *, relaxed=False, mask=False):
        left, right = self.before[key], self.after[key]
        if mask and self.collisions.intersection(left | right | {key}):
            return "masked"
        if len(left) > 1 or len(right) > 1:
            return "ambiguous"
        covered = key in self.interior if relaxed else any(self.exact[e] for e in edges)
        inside = {self.windows[i][1 if j == 0 else 2] for i, j in edges}
        if not all(np.all(levels[key] < levels[k]) for k in inside):
            return "inside_fail" if covered else "known_fail"
        if not covered:
            return "missing"
        if len(left) != 1 or len(right) != 1:
            raise ValueError("incomplete continuation")
        return "low" if all(np.all(levels[key] < levels[k]) for k in left | right) else "outside_fail"


def bounds(counts):
    n = counts.total()
    low = counts["low"]
    upper = low + counts["missing"] + counts["ambiguous"] + counts["masked"]
    verdict = "open"
    if 2*low > n:
        verdict = "majority"
    elif n and 2*upper <= n:
        verdict = "no_majority"
    return low, upper, verdict


def summarize(name, links, targets, levels, **options):
    counts = Counter(links.classify(k, v, levels, **options) for k, v in targets.items())
    fails = counts["inside_fail"] + counts["outside_fail"]
    print(name, sum(map(len, targets.values())), len(targets), counts["low"] + fails,
          counts["low"], fails, counts["inside_fail"], counts["outside_fail"],
          counts["known_fail"], counts["missing"], counts["ambiguous"], counts["masked"],
          *bounds(counts))


def report(links, levels, trend, limit, kept):
    ticks = np.asarray(links.windows).transpose(0, 2, 1)
    db = np.asarray([[levels[k] for k in row] for row in links.windows]).transpose(0, 2, 1)
    drop, _, residual, scale = trend.decompose(ticks, db)
    adjusted = (residual * scale >= limit).all(axis=1)
    original = (drop >= limit).all(axis=1)
    inside = adjusted.copy()
    inside[:, 0] &= (db[:, :, 0] < db[:, :, 1]).all(axis=1)
    inside[:, 3] &= (db[:, :, 3] < db[:, :, 2]).all(axis=1)
    print("panel slots keys covered low failed inside_fail outside_fail known_fail_without_link",
          "missing ambiguous masked lower upper verdict")
    for name, flags, expected in (("adjusted", adjusted, [10, 7]), ("original", original, [14, 18]),
                                  ("inward", inside, [9, 6]), ("all", np.ones_like(adjusted), [99, 99])):
        if flags[:, [0, 3]].sum(axis=0).tolist() != expected:
            raise ValueError("changed #5511 counts")
        edges = [(i, j) for i in range(len(flags)) for j in (0, 3) if flags[i, j]]
        first, last = [links.pool(e for e in edges if e[1] == j) for j in (0, 3)]
        targets = links.pool(edges)
        print(name, "first_last_overlap", len(set(first) & set(last)))
        for part, subset in (("first", first), ("last", last), ("pooled", targets)):
            summarize(name + "_" + part, links, subset, levels)
        # Restrict nominated edges only. Outside neighbours still come from all 99 windows.
        prior = links.pool((i, j) for i, j in edges if i in kept)
        summarize("prior_" + name, links, prior, levels)
        if name == "adjusted":
            summarize("interior", links, targets, levels, relaxed=True)
            summarize("collision_mask", links, targets, levels, mask=True)
            separate = links.disjoint(targets)
            summarize("disjoint", links, separate, levels)
            sides = Counter(j for v in separate.values() for _, j in v)
            print("disjoint_first_last_slots", sides[0], sides[3])
            block = {k: 5 + 29*((k[0]-500000)//2900000) for k in targets}
            for t in sorted(set(block.values())):
                remaining = {k: v for k, v in targets.items() if block[k] != t}
                summarize(f"omit_{t}", links, remaining, levels)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="original S87M WAV and CSVs")
    parser.add_argument("experiments", type=Path, help="pinned files through #5511, see replay")
    parser.add_argument("track", type=Path, help="decoded tracks from #5498")
    parser.add_argument("cache", type=Path, help="new or verified external f32 file")
    parser.add_argument("--local", type=Path, help="read S09 HDF5 instead of HTTP ranges")
    args = parser.parse_args()
    trend = load_trend(args.experiments)
    positions = trend.load_positions(args.experiments)
    four = positions.load_four(args.experiments)
    blocks = four.load_blocks(args.experiments)
    level = blocks.load_level(args.experiments)
    loss = level.load_loss(args.experiments)
    prior = loss.load_prior(args.experiments)
    windows = prior.windows
    events, _, kept = windows.panel(args.directory, args.experiments, args.track)
    links = Links([tuple(zip(*row, strict=True)) for row in events])
    links.describe()
    keys = windows.roster(events)
    cuts = windows.frames(keys, args.cache, args.local)
    pressure, low = {}, set()
    for k, cut in zip(keys, cuts, strict=True):
        p, n = level.pressure(cut, prior.SOS)
        pressure[k] = np.mean(20 * np.log10(p))
        if np.any(p < 3 * n[0]):
            low.add(k)
    if (len(pressure), len(low), len(kept)) != (759, 12, 39):
        raise ValueError("changed #5504 inputs")
    levels = {k: np.array([pressure[b, t] for b, t in zip(windows.BUOYS, k, strict=True)])
              for row in links.windows for k in row}
    report(links, levels, trend, four.LIMIT, kept)
