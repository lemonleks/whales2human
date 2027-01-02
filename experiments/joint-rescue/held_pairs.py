"""Recount synthetic held-pair decisions from DIR/held-tails.txt."""
# SPDX-License-Identifier: MIT
import argparse
from collections import Counter
from math import isfinite
from pathlib import Path

SPLITS = {"cal": (8700000, 2000), "dev": (8710000, 1000), "check": (8720000, 2000)}


def load(path):
    rows = {s: ({}, {}) for s in SPLITS}
    flags = {}
    with path.open(encoding="utf-8") as f:
        name, *fields = next(f).split()
        cuts = tuple(map(float, fields))
        assert name == "cuts" and len(cuts) == 4 and all(map(isfinite, cuts))
        assert next(f).strip() == "split panel arm scene offset label replacement E U K J"
        for line in f:
            split, p, a, i, k, label, flag, *fields = line.split()
            i, k, label, flag = map(int, (i, k, label, flag))
            start, n = SPLITS[split]
            assert p in ("N", "V") and a in ("F", "D") and 0 <= k < 4
            assert start <= i < start+n and flag in (0, 1) and label in (0, 1)
            assert split != "cal" or label == 0
            assert flags.setdefault((p, i), flag) == flag
            scores = tuple(map(float, fields))
            assert len(scores) == 4 and all(map(isfinite, scores))
            assert any(x >= t for x, t in zip(scores, cuts, strict=True))
            key = (p, i, a, k)
            assert key not in rows[split][label]
            rows[split][label][key] = scores

    for j, cut in enumerate(cuts):
        def counts(inclusive):
            return Counter((p, a, k) for (p, i, a, k), s in rows["cal"][0].items()
                           if s[j] > cut or (inclusive and s[j] == cut))
        assert max(counts(False).values(), default=0) <= 5 < max(counts(True).values(), default=0)
    return cuts, rows, flags


def report(split, cuts, background, target, flags):
    # All unlisted views are negative at the frozen and every raised threshold.
    n = SPLITS[split][1]
    print(split, "eligible per strength", n*8, "backgrounds", n*16)

    def calls(rows, j, threshold, shared):
        return {key for key, s in rows.items()
                if s[j] > threshold or (shared and s[0] > cuts[0])}

    def match(indices, shared):
        # Exhaustive pooled costs. Ascending thresholds keep the smallest increase.
        options = {}
        for j in indices:
            grid = {cuts[j]} | {s[j] for s in background.values() if s[j] > cuts[j]}
            options[j] = {}
            for cut in sorted(grid):
                options[j].setdefault(len(calls(background, j, cut, shared)), cut)
        cost = max(set.intersection(*(set(d) for d in options.values())))
        return {j: d[cost] for j, d in options.items()}, cost

    def describe(name, hits, bg):
        for status, kind in enumerate(("unchanged", "replacement")):
            selected = {x for x in hits if flags[x[:2]] == status}
            absent = selected-bg
            print(name, kind, "views", len(selected), "groups", len({x[:2] for x in selected}),
                  "absent on background", len(absent), "groups", len({x[:2] for x in absent}))

    def compare(mode, thresholds, cost, shared=True):
        print(mode)
        results = {}
        for j, cut in thresholds.items():
            name = ("EBHR" if shared else "EUKJ")[j]
            bg = calls(background, j, cut, shared)
            hits = calls(target, j, cut, shared)
            weak = {x for x in hits if x[1] % 2 == 0}
            if cost is not None:
                assert len(bg) == cost
            print(name, "cut", cut, "alarms", len(bg), "weak", len(weak),
                  "weak misses", n*8-len(weak), "strong", len(hits-weak))
            results[name] = weak, hits-weak, bg
            if mode in ("fixed", "matched H B"):
                describe(name+" weak", weak, bg)
                describe(name+" strong", hits-weak, bg)
        left = "H" if shared else "K"
        for right in sorted(results.keys() - {left}):
            for j, label in enumerate(("weak", "strong", "alarms")):
                new, old = results[left][j], results[right][j]
                print(left, "vs", right, label, "gained", len(new-old), "lost", len(old-new))
                if right == "B" and j < 2:
                    describe("H-only "+label, new-old, results[left][2])
                    describe("B-only "+label, old-new, results[right][2])

    compare("fixed", {j: cuts[j] for j in (1, 2, 3)}, None)
    compare("matched H B", *match((2, 1), True))
    compare("matched H R", *match((2, 3), True))
    compare("standalone K U J", *match((2, 1, 3), False), shared=False)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    thresholds, data, replaced = load(parser.parse_args().directory/"held-tails.txt")
    for part in ("dev", "check"):
        report(part, thresholds, *data[part], replaced)
