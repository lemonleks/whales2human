"""Which recordings of 2021 in Jordan Basin are listened to: python3 draw_2021.py sample.csv.gz list.json.gz

In every six hours of each whole day on the sea floor four are drawn from April to June and two in the other months. Each stands for all of its six hours (weight). The order is by lot, too"""

import collections
import gzip
import json
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from draw import listing  # noqa: E402

SEED = 20210401
# Whole days on the floor by the deployment dates of the University of New Hampshire. The archive has files from after both recorders were taken up: 2,341 and 1,119
STAY = {"AEON4-509": ("aeon4/aeon_aeon4_amar509", "20210215", "20210721"), "AEON4-679": ("aeon4/aeon_aeon4_amar679", "20210724", "20220116")}
SPRING = (4, 5, 6)


def save(path, text):
    with open(path, "wb") as f, gzip.GzipFile("", "wb", 9, f, 0) as z:
        z.write(text.encode())


if __name__ == "__main__":
    lot, take, rows = random.Random(SEED), [], []
    for recorder, (folder, first, last) in STAY.items():
        blocks, files = collections.defaultdict(list), listing(folder)
        for name in sorted(files):
            stamp = name.split(".")[1]
            if first <= stamp[:8] <= last:
                blocks[stamp[:8], int(stamp[9:11]) // 6].append(name)
        for (day, _), names in sorted(blocks.items()):
            some = lot.sample(names, min(4 if int(day[4:6]) in SPRING else 2, len(names)))
            take += [[recorder, n, [files[n]]] for n in some]
            rows += [(recorder, n.split(".")[1], f"{len(names) / len(some):g}", "drawn") for n in some]
        mine = [r for r in rows if r[0] == recorder]
        print(recorder, first, "to", last, sum(map(len, blocks.values())), "recordings,", len(mine), "drawn, weights add up to", round(sum(float(r[2]) for r in mine), 3))
    lot.shuffle(take)
    save(sys.argv[1], "\n".join([",".join(("recorder", "recording", "weight", "why")), *(",".join(map(str, r)) for r in rows)]) + "\n")
    save(sys.argv[2], json.dumps({"take": take}))
    print(len(take), "to hear,", round(sum(t[2][0][2] for t in take) / 1e9), "GB")
