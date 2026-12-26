"""A second lot for December to May, where the first is too thin. python3 draw_more.py SAMPLE.csv.gz SAMPLE-2.json.gz (rewrites SAMPLE.csv.gz)

In the first lot one recording stands for 18. If whales are there on few winter days, a lot like that can miss them all. So in every six hours from December to May one more recording is drawn
at the entrance and three more 85 km inside, from those that nobody had heard. Decided on 26 December 2026, 19:00 UTC, from the numbers known before, when no whale in the first lot had been counted."""

import collections
import csv
import gzip
import json
import random
import sys

from draw import SEED, STAY, listing

MORE = {"2022": 1, "2023": 1, "2024": 1, "AEON2-507": 3, "AE22023-705": 3, "AEON2ECS-507": 3}

if __name__ == "__main__":
    with gzip.open(sys.argv[1], "rt") as f:
        rows = [[r["recorder"], r["recording"], float(r["weight"]), r["why"]] for r in csv.DictReader(f)]
    lot, take = random.Random(SEED + 1), []
    for recorder, more in MORE.items():
        folder, first, last = STAY[recorder]
        files = listing(folder)
        known = {r[1] for r in rows if r[0] == recorder}
        rest = collections.defaultdict(list)
        for name in sorted(files):
            stamp = name.split(".")[1]
            if first <= stamp[:8] <= last and stamp not in known and not 6 <= int(stamp[4:6]) <= 11:
                rest[stamp[:8], int(stamp[9:11]) // 6].append(name)
        for r in [r for r in rows if r[0] == recorder and r[3] == "drawn" and not 6 <= int(r[1][4:6]) <= 11]:
            names = rest.get((r[1][:8], int(r[1][9:11]) // 6), [])
            some = lot.sample(names, min(more, len(names)))
            r[2] = (len(names) + 1) / (len(some) + 1)
            take += [[recorder, n, [files[n]]] for n in some]
            rows += [[recorder, n.split(".")[1], r[2], "drawn again"] for n in some]
        mine = [r for r in rows if r[0] == recorder]
        total = sum(first <= n.split(".")[1][:8] <= last for n in files)
        assert abs(sum(r[2] for r in mine) - total) < 0.01  # every recording is stood for
        print(recorder, sum(r[3] == "drawn again" for r in mine), "more, weights add up to all", total)
    lot.shuffle(take)
    with open(sys.argv[2], "wb") as f, gzip.GzipFile("", "wb", 9, f, 0) as z:
        z.write(json.dumps({"take": take}).encode())
    with open(sys.argv[1], "wb") as f, gzip.GzipFile("", "wb", 9, f, 0) as z:
        z.write("\n".join(["recorder,recording,weight,why", *(f"{a},{b},{w:g},{y}" for a, b, w, y in rows)]).encode() + b"\n")
    print(len(take), "more to hear,", round(sum(t[2][0][2] for t in take) / 1e9), "GB")
