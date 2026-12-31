"""After scoring. Does an extra mark sit suspiciously close to another one?"""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import CAL, CHECKS, CONE, E, HERE, VIEWS, analyse, check, digest, read, save, savannah


def near(arg):
    cache, key, count = arg
    r, ref = VIEWS[key], CHECKS[key]
    x, header, raw = savannah(cache, r)
    assert (header, raw, digest(x)) == (ref["header"], ref["raw"], ref["converted"])
    first, extra, guard, _, _ = analyse(x, CAL[r["device"]])
    added = extra.subset(guard)
    assert len(first.t) == int(ref["marks"]) and len(added.t) == count
    rows = []
    for t, u in zip(added.t, added.u):
        # Absolute sample distance. Keep the nearest of each kind separately.
        old, other = abs(first.t-t), abs(added.t-t)
        same = first.u @ u >= CONE
        rows.append([key, t, old.min(), old[same].min(),
                     other[other > 0].min() if len(other) > 1 else ""])
    return rows


if __name__ == "__main__":
    check()
    cache, out = (Path(s).resolve() for s in sys.argv[1:3])
    assert not cache.is_relative_to(E.parent) and not out.is_relative_to(E.parent)
    files = read(HERE / "files.csv")
    jobs = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    with ProcessPoolExecutor(jobs) as pool:
        args = [(cache, r["view"], int(r["extras"])) for r in files]
        result = [row for block in pool.map(near, args) for row in block]
    save(out / "near.csv", "view t old same other".split(), result)
    print(len(result), "extra marks checked")
