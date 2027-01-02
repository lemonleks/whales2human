"""Reproduce the conversation split from the review on PR 5550."""

from bisect import bisect_left
from collections import defaultdict
from csv import DictReader
from decimal import Decimal as D
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run


BOTH = {"sw061b", "sw100b"}


def recordings(dialogues, s19a, tags):
    data = run.checked(
        s19a, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    )
    onsets = defaultdict(list)
    for i, r in enumerate(DictReader(data.decode("utf-8-sig").splitlines()), 2):
        onsets[r["Tag"].lower()].append((float(r["TsTo"]), int(float(r["Bout"])), i))
    for seq in onsets.values():
        seq.sort()
    grouped = defaultdict(set)
    mapped = {}
    far = 0
    for line, row in enumerate(DictReader(dialogues.decode().splitlines()), 2):
        rec = row["REC"]
        tag = rec[:6]
        t = float(row["TsTo"]) - (7446.3 if tag == "sw133a" else 0)
        seq = onsets[tag]
        k = bisect_left(seq, (t,))
        gap, bout, _ = min(
            (abs(t - s), b, i) for s, b, i in seq[max(k - 1, 0) : k + 1]
        )
        far += gap > 0.1
        grouped[rec].add(bout)
        if tag in tags:
            mapped[line] = f"{rec}-{bout}"
    mixed = {rec: len(b) for rec, b in grouped.items() if len(b) > 1}
    if {rec[:6] for rec in mixed} != BOTH:
        raise ValueError(f"Unexpected conversation scope {mixed}")
    print("mixed recordings", sorted(mixed.items()), "nearest over 100 ms", far)
    return mapped


def scenes(data, mask, pairs, s19a, tags=BOTH):
    return run.source(data, mask, pairs, lambda raw: recordings(raw, s19a, tags))


if __name__ == "__main__":
    for tags in (set(), {"sw061b"}, {"sw100b"}, BOTH):
        print("separate conversations on", sorted(tags))
        sample = scenes(*sys.argv[1:], tags=tags)
        for g in (D(0), D(".205")):
            run.summarize(run.evaluate(sample, g), "all")
