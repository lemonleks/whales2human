"""Reduce private per-second masks to one public summary per file and condition."""

import csv
import sys

import numpy as np


def summarize(source):
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        [
            "site",
            "date",
            "arm",
            "db",
            "existing",
            "blank",
            "miss1",
            "miss2",
            "miss3",
            "miss4",
            "miss5",
            "local_products",
        ]
    )
    for row in csv.DictReader(source):
        masks = np.frombuffer(bytes.fromhex(row["masks"]), dtype=np.uint8)
        if masks.size != 48 or masks.max() > 31:
            raise ValueError(row)
        misses = (masks[:, None] & (1 << np.arange(5))) != 0
        local = misses.reshape(6, 8, 5).sum(axis=1).prod(axis=1).sum()
        writer.writerow(
            [
                row["site"],
                row["date"],
                row["arm"],
                row["db"],
                row["existing"],
                misses.all(axis=1).sum(),
                *misses.sum(axis=0),
                local,
            ]
        )


if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        summarize(f)
