"""Two failed tests of @abarsegov once more, with the right vertical. Plan, written before the numbers: recount-plan.md

python3 recount.py same OUT      step 1: do our clicks give back the published bearings and events, with the published verticals?
python3 recount.py make OUT JOBS bearings and events with our directions, from what listen.py kept in OUT
python3 recount.py score         steps 2 and 3, without any sound"""

import contextlib
import csv
import gzip
import io
import json
import multiprocessing
import pathlib
import sys
import tempfile

import listen
import numpy as np
from listen import far

sys.path.insert(0, str(listen.SOURCE))  # others.py of start-stop, not the one of adeon
import others

HERE = pathlib.Path(__file__).resolve().parent
ADEON, STARTS = HERE.parent / "adeon", HERE.parent / "start-stop"
COURSE = "VAC2018-510", "HAT2018-501", "JAX2018-511", "CHB2018-507"  # the test of #1782
LAST = "hat=20191019", "chb=20191031", "jax=20200112"  # its last days
TILTS = 6
WRONG = 10  # degrees between two verticals, upside down does not count
TRACKS, EVENTS = HERE / "recount-tracks.csv.gz", HERE / "recount-events.csv.gz"


def published():
    out = json.loads((STARTS / "others-array.json").read_text())
    return {r: {k: np.array(v) for k, v in a.items()} for r, a in out.items()}


def apart(recorder, theirs):
    """Degrees between two verticals: where does theirs point in our directions? For a recorder that moved the farthest of ours"""
    ours = listen.ARRAYS[recorder]
    up = ours["T"] @ np.linalg.solve(theirs["T"], theirs["up"])
    every = [ours["up"], *(listen.vertical(r) for r in listen.MOVED if r["recorder"] == recorder)]
    return max(min(a, 180 - a) for v in every for a in [np.degrees(np.arccos(np.clip(up @ v / np.linalg.norm(up), -1, 1)))])


def bearings(job):
    path, cal, tilt = job
    if tilt:  # wrong by 10 degrees, as in far.py
        e = np.cross(cal["up"], np.random.default_rng(tilt - 1).normal(size=3))
        cal = dict(cal, up=np.cos(np.radians(10)) * cal["up"] + np.sin(np.radians(10)) * e / np.linalg.norm(e))
    with np.load(path) as z:
        d, seconds = z["d"], len(z["noise"])
    return path.stem, far.tracks(d, cal, max(seconds, 300)) if 60 <= len(d) <= listen.MOST else []


def day(recorder, name):
    return recorder[:3].lower() + name.split(".")[1][:8]


def kept(out, recorder):
    return sorted((pathlib.Path(out) / recorder).glob("*Z.npz"))


def make(out, jobs):
    rows = ["recording,station_day,tilt,whale,second,bearing"]
    with multiprocessing.Pool(jobs) as pool:
        for r in COURSE:
            paths = kept(out, r)
            for tilt in range(TILTS + 1):
                many = []
                for path, (name, whales) in zip(paths, pool.imap(bearings, [(p, listen.array(r, p.stem.split(".")[1]), tilt) for p in paths], chunksize=20)):
                    if len(whales) > 1:
                        many.append(path)
                    if tilt == 0 or len(whales) > 1:
                        rows += [f"{name},{day(r, name)},{tilt},{i},{s:.0f},{b:.2f}" for i, w in enumerate(whales) for s, b in w]
                if tilt == 0:
                    print(r, len(paths), "recordings,", len(many), "with two whales or more", flush=True)
                    paths = many
        TRACKS.write_bytes(gzip.compress("\n".join([*rows, ""]).encode(), 9, mtime=0))
        rows = ["recorder,recording,steps_of_5s,whales,events"]
        for r, theirs in published().items():
            if r in listen.ARRAYS and (off := apart(r, theirs)) > WRONG:
                print(r, f"vertical {off:.0f} degrees off, events made again", flush=True)
                for name, steps, n, e in pool.imap(others.recording, [(p, listen.array(r, p.stem.split(".")[1])) for p in kept(out, r)], chunksize=20):
                    if n > 1 and e:
                        rows.append(f"{r},{name},{steps},{n},{' '.join(f'{i}:{c:.0f}:{kind}:{k}:{h:.0f}' for i, c, kind, k, h in e)}")
        EVENTS.write_bytes(gzip.compress("\n".join([*rows, ""]).encode(), 9, mtime=0))


def same(out):
    """Bearings may differ by one turn or mirror for a recorder, because the zero of a fitted array is arbitrary"""
    arrays = published()
    theirs = {}
    for r in csv.DictReader(gzip.open(ADEON / "far-test.csv.gz", "rt")):
        if r["tilt"] == "0":
            theirs.setdefault(r["recording"], []).append((float(r["second"]), float(r["bearing"])))
    with multiprocessing.Pool(listen.JOBS) as pool:
        for r in COURSE:
            pairs, n = [], 0
            for name, whales in pool.imap(bearings, [(p, arrays[r], 0) for p in kept(out, r) if p.stem in theirs], chunksize=20):
                for s, b in theirs[name]:
                    near = [w[w[:, 0] == s, 1] for w in whales]
                    pairs.append((b, np.array([x[0] for x in near if len(x)])))
            if not pairs:
                continue
            best = 0
            for mirror in (1, -1):
                for turn in range(-180, 180):
                    n = sum((abs(far.turn(mirror * b + turn - x)) < 3).any() for b, x in pairs[:: max(1, len(pairs) // 400)])
                    if n > best:
                        best, how = n, (mirror, turn)
            n = sum((abs(far.turn(how[0] * b + how[1] - x)) < 3).any() for b, x in pairs)
            print(
                f"{r}: {n} of {len(pairs)} published half minutes with a whale at the same bearing ({n / len(pairs):.0%})",
                "" if how == (1, 0) else f"after a turn {how}",
            )


def score():
    print("#1782 as published")
    far.score(ADEON / "far-test.csv.gz", ADEON / "far-spent.csv", LAST)
    print("\n#1782 with our directions")
    far.score(TRACKS, ADEON / "far-spent.csv", LAST)
    again = gzip.decompress(EVENTS.read_bytes()).decode().splitlines()[1:]
    names = {x.split(",")[0] for x in again}
    old = gzip.decompress((STARTS / "others.csv.gz").read_bytes()).decode().splitlines()
    print("\n#2069, second test, as published")
    others.score()
    print(f"\n#2069, second test, with our directions at {', '.join(sorted(names))}")
    with tempfile.TemporaryDirectory() as folder:
        rows = [old[0], *(x for x in old[1:] if x.split(",")[0] not in names), *again]
        (pathlib.Path(folder) / "others.csv.gz").write_bytes(gzip.compress("\n".join([*rows, ""]).encode()))
        others.T.HERE = pathlib.Path(folder)
        others.score()


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    if step == "same" and len(rest) == 1:
        same(rest[0])
    elif step == "make" and len(rest) == 2:
        make(rest[0], int(rest[1]))
    elif step == "score" and not rest:
        text = io.StringIO()
        with contextlib.redirect_stdout(text):
            score()
        print(text.getvalue(), end="")
        (HERE / "recount.txt").write_text(text.getvalue())
    else:
        sys.exit(__doc__)
