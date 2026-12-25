"""Could one whale heard in two directions count as a pair? Asked by the reviewer of #2613, after the score.

    python3 -I experiments/turns-elsewhere/twins.py D > experiments/turns-elsewhere/results/twins.txt

D as in elsewhere.py. Two public checks by @abarsegov, pinned in twins.sha256, are joined to the planned pairs:
- his click test: do the clicks of one track follow those of the other at one delay (an echo), or do both together make one steady train
  (a split train)? Suspicious is a pair above 99% of the values that his tables give after one track is turned round in time.
- the click pace of every track. One whale in two directions has one pace."""
import csv
import hashlib
import sys
from pathlib import Path
from urllib.request import urlopen

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402

import elsewhere as e  # noqa: E402


def tables(where):
    clicks, pace = {}, {}
    for line in (e.HERE / "twins.sha256").read_text().splitlines():
        digest, name = line.split()
        path = where / name.split("/")[-1]
        if not path.exists():
            path.write_bytes(urlopen(e.URL + name, timeout=60).read())
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise SystemExit("unexpected file: " + name)
        for r in csv.DictReader(open(path)):
            if "echo" in r:
                clicks[r["recording"], frozenset((int(r["a"]), int(r["b"])))] = [float(r[x]) for x in ("echo", "echo_moved", "joint", "joint_moved")]
            else:
                pace[r["recording"], int(r["whale"])] = float(r["pace"]), float(r["bearing"])
    return clicks, pace


def main(where):
    d = e.ready(where)
    clicks, pace = tables(where)
    n, (i, j) = d["names"], d["pairs"].T
    print(f"{len(i)} pairs in {len({n[x][0] for x in i})} files, {len({n[x][:2] for x in i})} pieces of up to 17 marks")
    v = np.array([clicks.get((n[a][0], frozenset((n[a][3], n[b][3]))), [np.nan] * 4) for a, b in zip(i, j)])
    tested = np.isfinite(v).all(1)
    limit = np.nanpercentile(np.array(list(clicks.values()))[:, [1, 3]], 99, axis=0)
    odd = tested & ((v[:, 0] > limit[0]) | (v[:, 2] > limit[1]))
    p = np.array([[pace.get((n[x][0], n[x][3]), (np.nan, np.nan))[0] for x in ab] for ab in zip(i, j)])
    t = np.array([[pace.get((n[x][0], n[x][3]), (np.nan, np.nan))[1] for x in ab] for ab in zip(i, j)])
    off = abs(e.turn(t - np.c_[d["mean"][i], d["mean"][j]]))
    print(f"the tables name the same tracks: bearings agree within {np.nanpercentile(off, 99):.1f} degrees in 99% of tracks")
    known = np.isfinite(p).all(1)
    near = np.where(known, abs(np.log(np.where(known, p[:, 0] / p[:, 1], 1))), np.nan)
    print(f"click test: {tested.sum()} pairs tested, {odd.sum()} suspicious (one delay above {limit[0]:.2f} or one train above {limit[1]:.2f})")
    print(f"pace: known for {known.sum()} pairs, {np.sum(near < .01)} within 1%, {np.sum(near < .03)} within 3%")
    print(f"neither known: {(~tested & ~known).sum()} pairs")
    top, bottom = e.parts(d, d["b"])
    week = d["week"][i]
    e.show("all pairs, as planned", top, bottom, week)
    e.show("click test passed", top, bottom, week, tested & ~odd)
    e.show("paces more than 1% apart", top, bottom, week, near > .01)
    e.show("paces more than 3% apart", top, bottom, week, near > .03)
    e.show("click test passed, or untested with paces 3% apart", top, bottom, week, (tested & ~odd) | (~tested & (near > .03)))
    e.show("both: test passed and paces 3% apart", top, bottom, week, tested & ~odd & (near > .03))
    e.show("the ones that could be one whale", top, bottom, week, odd | (near <= .03))
    e.show("nothing known", top, bottom, week, ~tested & ~known)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
