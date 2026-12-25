"""Condense the existing links for reuse in rival tests. Individual measurements stay local."""

import csv
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import predict as p  # noqa: E402
import panel  # noqa: E402


def extract(f):
    base, x, y, mast = p.filtered(f, [2, 1, 3, 0])
    _, t, unit, _ = p.direction(base, x, y)
    *_, links = p.repeated(t, unit)
    early = np.array([t[i] for i, _, _ in links], int)
    late = np.array([t[j] for _, j, _ in links], int)
    ticks = np.r_[early, late]
    vals = [p.lead(base, arm, ticks) for arm in [x, y, mast]]
    columns = [np.array([n for _, _, n in links], int), early, late]
    for lag, ok, cc in vals:
        columns.extend(
            [*np.split(lag, 2), *np.split(ok.astype(int), 2), *np.split(cc, 2)]
        )
    return columns


def run(folder, out):
    with out.open("x", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "recording",
                "support",
                "a",
                "b",
                *[s + q for s in "xyz" for q in ["a", "b", "qa", "qb", "ca", "cb"]],
            ]
        )
        for r in panel.inventory():
            target = folder / r["file"]
            panel.verify(target, r)
            columns = extract(target)
            for row in zip(*columns, strict=True):
                w.writerow([target.name, *row])
            print(target.name, len(columns[0]), flush=True)
    print(sha256(out.read_bytes()).hexdigest(), out.name)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
