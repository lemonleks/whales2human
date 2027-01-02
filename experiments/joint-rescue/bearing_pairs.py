"""Recount weak and strong hits on paired synthetic views from DIR/bearing-tails.txt."""
# SPDX-License-Identifier: MIT
import argparse
from collections import Counter
from math import isfinite
from pathlib import Path

SPLITS = {"cal": (8600000, 2000), "dev": (8610000, 1000), "check": (8620000, 2000)}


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
            assert any(x >= t for x, t in zip(scores, cuts))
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
    def calls(rows, j, t):
        return {key for key, s in rows.items() if s[0] > cuts[0] or s[j] > t}

    def costs(j):
        # Enumerate all thresholds in ascending order, keeping ties intact.
        grid = {cuts[j]} | {s[j] for s in background.values() if s[j] > cuts[j]}
        by_size = {}
        for t in sorted(grid):
            by_size.setdefault(len(calls(background, j, t)), t)
        return by_size

    def describe(name, hits, bg):
        print(name, "views", len(hits))
        for status, kind in enumerate(("unchanged", "replacement")):
            selected = {x for x in hits if flags[x[:2]] == status}
            print(kind, "views", len(selected), "groups", len({x[:2] for x in selected}),
                  "silent on paired background", len(selected-bg))

    print(split, "eligible per strength", SPLITS[split][1]*8, "backgrounds", SPLITS[split][1]*16)
    b, h = costs(1), costs(2)
    common = max(b.keys() & h.keys())
    for mode, thresholds in [("fixed", cuts[1:]), ("matched", (b[common], h[common]))]:
        print(mode)
        results = {}
        for j, t in enumerate(thresholds, 1):
            name = "BHR"[j-1]
            bg = calls(background, j, t)
            hits = calls(target, j, t)
            weak = {x for x in hits if x[1] % 2 == 0}
            if mode == "matched":
                assert len(bg) == common
            print(name, "cut", t, "alarms", len(bg), "strong hits", len(hits-weak))
            describe(name+" weak", weak, bg)
            describe(name+" strong", hits-weak, bg)
            results[name] = weak, hits-weak, bg
        for left, right in (("H", "B"), ("B", "H")):
            weak, strong, bg = results[left]
            describe(left+"-only weak", weak-results[right][0], bg)
            describe(left+"-only strong", strong-results[right][1], bg)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    thresholds, data, replaced = load(parser.parse_args().directory/"bearing-tails.txt")
    for part in ("dev", "check"):
        report(part, thresholds, *data[part], replaced)

