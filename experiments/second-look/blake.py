"""Development check only. Pass the #5229 experiment directory and an external cache."""
from collections import defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from center import E, analyse, separated

PINS = {
    "source.py": "612a17857755f79641d2431d32c6627b08974bddb7d89fb5965ba0506c8d643c",
    "roster.py": "16cb43eb49b1d8384a74e4b2c388ee290d37ec59bb55aa11de2c47fb62b56b64",
    "marks.csv": "7b3edcb91e59f0eb51569a18dfa5592386af7729f8fff167f0ccb0d051725bfe",
    "stages.csv": "07a8ba135d667945ceed218b4fd63f167f963dd282c1b5f5f1c82da5874c1e3e",
}


def main(folder, cache):
    assert __debug__ and not cache.is_relative_to(E.parent)
    for name, pin in PINS.items():
        assert sha256((folder/name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() == pin
    sys.path.insert(0, str(folder))
    from source import decode, prior, read, EXPECTED, VIEWS
    (cache / "clips").mkdir(parents=True, exist_ok=True)
    groups = defaultdict(list)
    for r in read(folder / "stages.csv"):
        groups[r["target"]].append(r)
    rows = []
    for k, group in groups.items():
        wave, _ = decode(cache, k, True)
        first, extra, passed, _, _ = analyse(wave, prior.CAL["384"])
        assert sha256(first.t.astype("<i8")).hexdigest() == EXPECTED[k]["times_sha256"]
        additions = extra.subset(passed)
        strict = additions.t[separated(first, additions)]
        for r in group:
            center = int(r["center"])
            assert not np.any(abs(first.t-center) <= 64)
            row = [k, VIEWS[k]["date"], center, r["hit"], r["isolated"], r["stage"]]
            for t in (center, int(r["peak"])):
                near = abs(extra.t-t) <= 64
                row.extend([int(near.any()), int((near & passed).any())])
            # Descriptive replay after the held-out strict test.
            row.extend(int(np.any(abs(strict-t) <= 64)) for t in (center, int(r["peak"])))
            rows.append(row)
    assert len(rows) == 121
    out = Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else cache
    assert not out.is_relative_to(E.parent)
    with (out / "blake.csv").open("w", newline="", encoding="ascii") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("view date center hit isolated stage all guarded peak_all peak_guarded strict peak_strict".split())
        w.writerows(rows)
    print(len(rows), "old windows checked in", len(groups), "recordings")


if __name__ == "__main__":
    main(*[Path(arg).resolve() for arg in sys.argv[1:3]])
