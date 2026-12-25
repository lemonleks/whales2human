"""Do the tables agree with what was published from the same sound before?

  python3 check.py              the tables of this folder against published paces, pulses, slow clicks and depths. A minute, needs only this repository
  python3 check.py clicks OUT   what listen.py kept in OUT, with the arrays of #2069, against its starts and stops: are the clicks the same?

The published whales were told apart with other verticals and with echoes among their clicks, so theirs and ours have no common number. A published whale counts as found if
one of ours in the same recording, heard for half of the same time, has the same pace within 2%. Beside it stands how often a whale of the next recording has it."""

import collections
import csv
import gzip
import json
import multiprocessing
import pathlib
import statistics
import sys

HERE = pathlib.Path(__file__).resolve().parent
OTHER = HERE.parent
YEARS = "2022", "2023", "2024"
PACES = [f"adeon/pace-{n}" for n in ("development", "late", "test-ble", "test-other", "test-third")] + [
    f"aeon/{n}" for n in ("pace", "last-pace", "sides-pace", "course-pace")
]
LENGTHS = "adeon/length-development", "adeon/length-test"
DEPTHS = "depth-elsewhere/escarpment", "depth-elsewhere/elsewhere"


def rows(path):
    text = gzip.decompress(path.read_bytes()).decode() if path.suffix == ".gz" else path.read_text()
    return csv.DictReader(text.splitlines())


def ours(kind):
    """The rows of one kind of table by the name of the recording in the archive, for example AMAR700.20230411T000138Z"""
    amar = {r["recorder"]: r["amar"] for r in rows(HERE / "recorders.csv")}
    out = {}
    for p in sorted((HERE / kind).glob("*.csv.gz")):
        for r in rows(p):
            out.setdefault(f"{amar[p.name.split('.')[0]]}.{r['recording']}", []).append(r)
    return out


def tables():
    heard = list(ours("recordings"))
    after = dict(zip(heard, [*heard[1:], heard[0]]))
    whales, slow, minutes = ours("whales"), ours("slow"), ours("minutes")

    def same(r, name):
        a, b = float(r["start"]), float(r["end"])
        near = [w for w in whales.get(name, ()) if w["interval"] and min(b, float(w["last"])) - max(a, float(w["first"])) >= (b - a) / 2]
        near = [(abs(float(w["interval"]) / float(r["pace"]) - 1), w) for w in near]
        best = min(near, key=lambda v: v[0], default=(1, None))
        return best[1] if best[0] <= 0.02 else None

    match = {}
    print("Whales with the same pace")
    for f in PACES:
        every = [r for r in rows(OTHER / f"{f}.csv") if r["recording"] in after]
        if every:
            match |= {(r["recording"], r["whale"]): w for r in every if (w := same(r, r["recording"]))}
            by_chance = sum(same(r, after[r["recording"]]) is not None for r in every)
            print(f"  {f:24s} {len(every)} published, {sum((r['recording'], r['whale']) in match for r in every)} found, {by_chance} by chance")
    print("Pulses inside the clicks of these whales")
    for f in LENGTHS:
        d = [
            float(w["pulses"]) - float(r["spacing"])
            for r in rows(OTHER / f"{f}.csv")
            if r["clear"] == "1" and (w := match.get((r["recording"], r["whale"]))) and w["pulses"]
        ]
        if d:
            print(f"  {f:24s} {len(d)} whales with both, {sum(abs(x) <= 0.1 for x in d)} within 0.1 ms")
    print("Rows of slow clicks: the same beginning, end, number and gap")
    for y in YEARS:
        every = [r for r in rows(OTHER / f"slow-listeners/{y}-bouts.csv") if r["recording"] in after]
        keys = (("begin", 0.1), ("end", 0.1), ("clicks", 0), ("gap", 0.01))
        n = sum(any(all(abs(float(r[k]) - float(q[k])) <= d + 1e-6 for k, d in keys) for q in slow.get(r["recording"], ())) for r in every)
        if every:
            print(
                f"  {y:24s} {len(every)} published, {n} found, {sum(len(v) for k, v in slow.items() if k.startswith(every[0]['recording'][:7]))} in our tables"
            )
    print("Depth and range")
    short = {}
    for name in minutes:
        a, b = name.split(".")
        short[a[-3:], b[:15]] = name
    for f in DEPTHS:
        d = []
        for r in rows(OTHER / f"{f}.csv"):
            here = [m for m in minutes.get(short.get((r["deployment"][-3:], r["file"])), ()) if m["depth"]]
            if here:
                best = min(here, key=lambda m: abs(float(m["range"]) / float(r["range"]) - 1) + abs(float(m["depth"]) - float(r["depth"])) / 300)
                d.append((r["deployment"], float(best["depth"]) - float(r["depth"]), float(best["range"]) / float(r["range"])))
        for k in sorted({x[0] for x in d}):
            v = [x for x in d if x[0] == k]
            off, far = [x[1] for x in v], [x[2] for x in v]
            print(
                f"  {k:24s} {len(v)} whales, depth {statistics.median(off):+.0f} m, half within {statistics.median(map(abs, off)):.0f} m, range x{statistics.median(far):.2f}"
            )


# ---------------------------------------------------------------- starts and stops


def published():
    """recorder, recording: number of whales, and its starts and stops as (whale, bearing, kind, step)"""
    out = {}
    for y in YEARS:
        events = collections.defaultdict(list)
        for r in rows(OTHER / f"start-stop/{y}-events.csv"):
            events[r["recording"]].append((int(r["whale"]), int(r["bearing"]), r["kind"], int(r["step"])))
        for r in rows(OTHER / f"start-stop/{y}-recordings.csv"):
            out[y, r["recording"]] = int(r["whales"]), events[r["recording"]]
    for r in rows(OTHER / "start-stop/others.csv.gz"):  # only recordings with two whales and an event
        e = [x.split(":") for x in r["events"].split()]
        out[r["recorder"], r["recording"]] = int(r["whales"]), [(int(i), int(c), k, int(s)) for i, c, k, s, _ in e]
    return out


def again(job):
    sys.path[:0] = [str(OTHER / "start-stop"), str(OTHER / "adeon")]
    import numpy as np
    import others
    import start_stop

    recorder, path, array = job
    how = start_stop if recorder in YEARS else others
    name, _, whales, events = how.recording((path, {k: np.array(v) for k, v in array.items()}))
    return (recorder, name), (whales, [(i, int(f"{c:.0f}"), k, s) for i, c, k, s, *_ in events])


def clicks(kept):
    want, count = published(), collections.defaultdict(collections.Counter)
    arrays = json.loads((OTHER / "start-stop/array.json").read_text()) | json.loads((OTHER / "start-stop/others-array.json").read_text())
    jobs = [(p.parent.name, p, arrays[p.parent.name]) for p in sorted(pathlib.Path(kept).glob("*/*Z.npz"))]
    with multiprocessing.Pool(2) as pool:
        for key, got in pool.imap_unordered(again, jobs, chunksize=20):
            c = count[key[0]]
            c["recordings"] += 1
            if key in want:
                c["compared"] += 1
                c["same"] += got == want[key]
                c["starts and stops published"] += len(want[key][1])
                c["the same"] += len(set(got[1]) & set(want[key][1]))
            elif got[0] > 1 and got[1]:
                c["not published"] += 1
    total = sum(count.values(), collections.Counter())
    for k, c in [*sorted(count.items()), ("all", total)]:
        print(f"{k:12s} " + ", ".join(f"{c[n]} {n}" for n in ("recordings", "compared", "same", "starts and stops published", "the same", "not published")))


if __name__ == "__main__":
    if len(sys.argv) == 1:
        tables()
    elif sys.argv[1] == "clicks" and len(sys.argv) == 3:
        clicks(sys.argv[2])
    else:
        sys.exit(__doc__)
