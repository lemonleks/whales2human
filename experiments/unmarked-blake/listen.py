"""Inspect the locked requests in the target sound. No search for a different witness."""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from source import HERE, write, read, probe, wave
from propose import METHODS, load

FIELDS = "target t4 method center hit delta ratio low top clip below near nearest"


def main(out):
    assert __debug__ and not out.is_relative_to(HERE.parents[1])
    grouped = defaultdict(list)
    table = read(HERE/"proposals.csv")
    assert table == read(out/"proposals.csv")
    for row in table:
        grouped[row["target"]].append(row)
    rows, withheld = [], []
    for k, requests in grouped.items():
        marks = load(out, k)
        check = probe.Probe(wave(out, k), 0)
        for r in requests:
            ids = marks.t.searchsorted([int(r["t3"]), int(r["t4"])])
            vec = marks.v[ids].mean(axis=0)
            if r["transfer"]:
                t = int(r["t4"])
                ix = marks.near(ids[-1], t+2400, t+19200)
                withheld.append([k, t, marks.t[ix[0]] if len(ix) else ""])
            for method in METHODS:
                if not r[method]:
                    continue
                q = int(r[method])
                test = check.score(q, -vec if method == "reverse" else vec)
                near = int(marks.t.searchsorted(q-64) < marks.t.searchsorted(q+64, "right"))
                value = int(marks.t[np.argmin(abs(marks.t-q))])
                rows.append([k, r["t4"], method, q, *test, check.below(q), near, value])
        del check
    write(out, "hits.csv", FIELDS, rows)
    write(out, "withheld.csv", "target t4 reference", withheld)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
