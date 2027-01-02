"""Score the same anchors at native and common training sizes."""

from collections import defaultdict
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import archive
from folds import Groups, Panel, ALL, CHAIN
from finite import expected
from nearest import Lookup

CORE = ("file", "event", "block")


def evaluate(lookup, kinds=ALL, omit=None):
    panel = lookup.panel
    valid = np.array([r.block != omit for r in panel.refs])
    data = defaultdict(list)
    for i, query in enumerate(panel.queries):
        if query.block == omit:
            continue
        masks = panel.masks(i, kinds, valid)
        m = int(masks["block"].sum())
        scores = []
        for kind in kinds:
            chosen, misses = lookup.errors(i, masks[kind])
            matching = expected(misses, m) if kind in CHAIN else np.nan
            majority = 2 * np.count_nonzero(lookup.labels[chosen]) >= len(chosen)
            scores.append([misses[0], matching, misses[:5].sum() >= 3, majority != query.ends])
        data[query.day].append(scores)
    if len(set(panel.blocks) - {omit}) < 5:
        raise ValueError("ABSTAIN fewer than five scored blocks")
    return {day: np.asarray(data[day], dtype=float) for day in sorted(data)}


def average(data):
    return np.mean([rows.mean(axis=0) for rows in data.values()], axis=0)


def summary(name, lookup, omit=None):
    data = evaluate(lookup, CORE, omit)
    score = average(data)
    print(name, sum(map(len, data.values())), len(data),
          *(f"{v:.9f}" for v in [*score[:, 0], *score[:, 1], score[1, 1] - score[0, 1]]))
    return score[1, 1] - score[0, 1]


def heading():
    print("case n dates natural-file event block matched-file event block matched-event-minus-file")


def report(lookup):
    data = evaluate(lookup)
    print("split one matched-one five majority, equal date weights")
    for kind, means in zip(ALL, average(data), strict=True):
        print(kind, *("-" if np.isnan(v) else f"{v:.9f}" for v in means))
    print("date n ends natural-misses(file event scene date block) matched(file event scene date block) penalty")
    counts = defaultdict(int)
    for r in lookup.panel.queries:
        counts[r.day] += int(r.ends)
    for day, rows in data.items():
        subset = rows[:, [ALL.index(k) for k in CHAIN]]
        matched = subset[:, :, 1].mean(0)
        print(day, len(rows), counts[day], *subset[:, :, 0].sum(0).astype(int),
              *(f"{v:.9f}" for v in matched), f"{matched[1]-matched[0]:+.9f}")


if __name__ == "__main__":
    report(Lookup(Panel(Groups(archive.inventory(sys.argv[1])))))
