"""Inspect the locked requests in the target sound. No search for a different witness."""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from source import VIEWS, HERE, write, read, pulse, digest
from propose import METHODS, load, excess

FIELDS = "target t4 method center hit delta ratio low top clip below near excess_m"


def main(folder, out):
    assert __debug__ and not out.is_relative_to(HERE.parents[1])
    grouped = defaultdict(list)
    table = read(HERE/"proposals.csv")
    assert table == read(out/"proposals.csv")
    for row in table:
        grouped[row["target"]].append(row)
    rows = []
    for k, requests in grouped.items():
        marks, track = load(out, k)
        x = np.load(folder/(k+".npy"), allow_pickle=False)
        assert digest(x) == VIEWS[k]["converted"]
        check = pulse.Probe(x)
        for r in requests:
            v = r["witness"]
            grid = {k: track, v: load(out, v)[1]}
            ids = marks.t.searchsorted([int(r["t3"]), int(r["t4"])])
            vec = marks.v[ids].mean(axis=0)
            for method in METHODS:
                if not r[method]:
                    continue
                q = int(r[method])
                test = check.score(q, -vec if method == "reverse" else vec)
                near = int(marks.t.searchsorted(q-64) < marks.t.searchsorted(q+64, "right"))
                value = ""
                if method == "transfer":
                    value = round(excess(grid, k, v, [q+test[1]], [int(r["next_w"])]), 8)
                rows.append([k, r["t4"], method, q, *test, check.below(q), near, value])
        del check
    write(out, "hits.csv", FIELDS, rows)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
