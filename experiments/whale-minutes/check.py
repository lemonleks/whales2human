"""Do the tables agree with what was published from the same sound before?

  python3 check.py              the tables of this folder against published paces, pulses, slow clicks and depths. A minute, needs only this repository
  python3 check.py findings     the shared pace of #1978 and #2022, scored by its own program on the published whales and on ours from the same recordings. Needs numpy, numba, scipy
  python3 check.py two CLICKS   the same whales on two recorders 280 m apart: do both put them at one depth? CLICKS is a folder with their files of the release. Needs numpy, pyarrow
  python3 check.py clicks OUT   what listen.py kept in OUT, with the arrays of #2069, against its starts and stops: are the clicks the same?
  python3 check.py directions OUT   how far apart are the directions that the arrays of #2069 and ours give for the same clicks of whales?

The published whales were told apart with other verticals and with echoes among their clicks, so theirs and ours have no common number. The pace is compared with the whale
of ours that was followed in the same direction through the same minutes. Beside it stands how often a whale there in the next recording has the same pace. Pulses are
compared where one of ours in the same recording has the same pace within 2%, depths where one lies in the same direction. These are selected tables, not all that was published."""

import collections
import csv
import datetime
import gzip
import json
import multiprocessing
import pathlib
import statistics
import sys
import tempfile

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


def between(a, b):
    """Degrees from one bearing to another"""
    return abs((a - b + 180) % 360 - 180)


def turned_by(both):
    """The zero of a published bearing is arbitrary, and it may run the other way round: the mirror and the turn that bring most pairs (theirs, ours) within 4 degrees"""
    some = both[:: max(1, len(both) // 400)]
    return max(((m, t) for m in (1, -1) for t in range(-180, 180, 2)), key=lambda h: sum(between(h[0] * a + h[1], b) < 4 for a, b in some))


def nearest(bearing, some, how):
    """The whale in this direction, within 5 degrees"""
    there = [(between(how[0] * bearing + how[1], float(w["bearing"])), w) for w in some]
    return min((v for v in there if v[0] < 5), key=lambda v: v[0], default=(0, None))[1]


def tables():
    heard = list(ours("recordings"))
    after = dict(zip(heard, [*heard[1:], heard[0]]))
    whales, slow = ours("whales"), ours("slow")

    def same(r, name):
        a, b = float(r["start"]), float(r["end"])
        near = [w for w in whales.get(name, ()) if w["interval"] and min(b, float(w["last"])) - max(a, float(w["first"])) >= (b - a) / 2]
        near = [(abs(float(w["interval"]) / float(r["pace"]) - 1), w) for w in near]
        best = min(near, key=lambda v: v[0], default=(1, None))
        return best[1] if best[0] <= 0.02 else None

    def beside(r, name):
        """Whales followed through the same minutes, within 30 s at both ends"""
        return [
            w
            for w in whales.get(name, ())
            if abs(float(w["first"]) - float(r["start"])) <= 30 and abs(float(w["last"]) - float(r["end"])) <= 30 and w["interval"]
        ]

    match = {}
    print("Pace of the published whales that the tables follow through the same minutes in the same direction")
    for f in PACES:
        every = [r for r in rows(OTHER / f"{f}.csv") if r["recording"] in after]
        match |= {(r["recording"], r["whale"]): w for r in every if (w := same(r, r["recording"]))}
        here, there = [], []
        for amar in {r["recording"].split(".")[0] for r in every}:
            mine = [r for r in every if r["recording"].startswith(amar)]
            both = [(float(r["bearing"]), float(w["bearing"])) for r in mine for w in beside(r, r["recording"])]
            if len(both) < 20:
                continue
            how = turned_by(both)
            for r in mine:
                for found, name in (here, r["recording"]), (there, after[r["recording"]]):
                    if w := nearest(float(r["bearing"]), beside(r, name), how):
                        found.append(abs(float(w["interval"]) / float(r["pace"]) - 1))
        if len(here) > 20:
            chance = f"{sum(x <= 0.02 for x in there) / len(there):.0%} of {len(there)}" if there else "none to compare"
            print(
                f"  {f:24s} {len(here)} of {len(every)} published, {sum(x <= 0.02 for x in here) / len(here):.0%} within 2%, half within {statistics.median(here):.1%} (in the next recording {chance})"
            )
    print("Pulses inside the clicks of these whales")
    for f in LENGTHS:
        d = [
            float(w["pulses"]) - float(r["spacing"])
            for r in rows(OTHER / f"{f}.csv")
            if r["clear"] == "1" and (w := match.get((r["recording"], r["whale"]))) and w["pulses"]
        ]
        if d:
            print(f"  {f:24s} {len(d)} whales with both, {sum(abs(x) <= 0.1 for x in d)} within 0.1 ms")
    print("Rows of slow clicks (with the array of #2069 our clicks give all of them, see `check.py clicks`)")
    for y in YEARS:
        every = [r for r in rows(OTHER / f"slow-listeners/{y}-bouts.csv") if r["recording"] in after]
        if every:
            keys = (("begin", 0.1), ("end", 0.1), ("clicks", 0), ("gap", 0.01))
            same_row = sum(any(all(abs(float(r[k]) - float(q[k])) <= d + 1e-6 for k, d in keys) for q in slow.get(r["recording"], ())) for r in every)
            at_once = sum(any(float(q["end"]) > float(r["begin"]) and float(q["begin"]) < float(r["end"]) for q in slow.get(r["recording"], ())) for r in every)
            here = sum(1 for _ in rows(HERE / f"slow/{y}.csv.gz"))
            print(f"  {y:24s} {len(every)} published, {at_once} found, {same_row} of them with the same begin, end, number and gap, {here} in our tables")
    print("Depth and range of whales in the same direction")
    short = {(name.split(".")[0][-3:], name.split(".")[1][:15]): name for name in whales}
    for f in DEPTHS:
        every = collections.defaultdict(list)
        for r in rows(OTHER / f"{f}.csv"):
            if there := [w for w in whales.get(short.get((r["deployment"][-3:], r["file"])), ()) if w["depth"]]:
                every[r["deployment"]].append((r, there))
        for k, some in sorted(every.items()):
            how = turned_by([(float(r["bearing"]), float(w["bearing"])) for r, there in some for w in there])
            pairs = [(r, w) for r, there in some if (w := nearest(float(r["bearing"]), there, how))]
            if len(pairs) >= 20:
                deeper, farther = [float(w["depth"]) - float(r["depth"]) for r, w in pairs], [float(w["range"]) / float(r["range"]) for r, w in pairs]
                print(
                    f"  {k:24s} {len(pairs)} of {len(some)} whales, depth {statistics.median(deeper):+.0f} m, half within {statistics.median(map(abs, deeper)):.0f} m, "
                    f"range x{statistics.median(farther):.2f}, half within {statistics.median(abs(x - 1) for x in farther):.0%}"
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


def findings():
    """Our whales, written in the form of the published tables of paces, go through the published score"""
    sys.path.append(str(OTHER / "adeon"))
    import pace

    def score(some):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "whales.csv"
            with path.open("w", newline="") as f:
                w = csv.DictWriter(f, pace.FIELDS, extrasaction="ignore")
                w.writeheader()
                w.writerows(some)
            d = pace.read([path])
        pairs = pace.pairs(d)
        z = pace.centred(d, pairs)
        value, (low, high), days, _ = pace.score_of(d["station_day"][pairs[:, 0]], z[pairs[:, 0]], z[pairs[:, 1]])
        return f"{value:+.2f} ({low:+.2f} to {high:+.2f}), {len(some)} whales, {len(pairs)} pairs, {len(days)} station-days"

    whales, heard = ours("whales"), ours("recordings")
    for f in PACES:
        every = [r for r in rows(OTHER / f"{f}.csv") if r["recording"] in heard]
        days = {r["recording"]: r["station_day"] for r in every}
        if len(set(days.values())) < 10:
            continue
        mine = [
            dict(w, recording=name, station_day=day, hour=0, start=w["first"], end=w["last"], pace=w["interval"], early="", late="", snr=w["loud"], noise="")
            for name, day in days.items()
            for w in whales.get(name, ())
            if int(w["steady"]) >= pace.LEAST and 0.5 <= float(w["uneven"] or 99) < 10
        ]
        print(f"{f}\n  published    {score(every)}\n  this table   {score(mine)}")


def again(job):
    sys.path[:0] = [str(OTHER / "start-stop"), str(OTHER / "adeon")]
    import numpy as np
    import others
    import start_stop

    recorder, path, array = job
    how = start_stop if recorder in YEARS else others
    cal = {k: np.array(v) for k, v in array.items()}
    name, _, whales, events = how.recording((path, cal))
    rows_of_slow = []
    if recorder in YEARS:
        sys.path.append(str(OTHER / "slow-listeners"))
        import lander
        import slow

        with np.load(path) as z:
            c, u = lander.directions(z["d"], cal, 11.8)
        if len(c) >= 5:
            rows_of_slow = [(round(v[0], 1), int(v[2])) for v in slow.bouts(c[:, 0].astype(float), lander.azel(u, cal["up"])[0], c[:, 1], c[:, 9])]
    return (recorder, name), (whales, [(i, int(f"{c:.0f}"), k, s) for i, c, k, s, *_ in events]), rows_of_slow


def clicks(kept):
    import listen

    want, count = published(), collections.defaultdict(collections.Counter)
    bouts = collections.defaultdict(list)
    for y in YEARS:
        for r in rows(OTHER / f"slow-listeners/{y}-bouts.csv"):
            bouts[y, r["recording"]].append((float(r["begin"]), int(r["clicks"])))
    arrays = json.loads((OTHER / "start-stop/array.json").read_text()) | json.loads((OTHER / "start-stop/others-array.json").read_text())
    jobs = [(p.parent.name, p, arrays[p.parent.name]) for p in sorted(pathlib.Path(kept).glob("*/*Z.npz"))]
    with multiprocessing.Pool(listen.JOBS) as pool:
        for key, got, slow_rows in pool.imap_unordered(again, jobs, chunksize=20):
            c = count[key[0]]
            c["recordings"] += 1
            c["rows of slow clicks published"] += len(bouts[key])
            c["the same rows"] += sum(any(abs(b - g) <= 0.1 and n == m for g, m in slow_rows) for b, n in bouts[key])
            if key in want:
                c["compared"] += 1
                c["same"] += got == want[key]
                c["starts and stops published"] += len(want[key][1])
                c["the same"] += len(set(got[1]) & set(want[key][1]))
            elif got[0] > 1 and got[1]:
                c["not published"] += 1
    total = sum(count.values(), collections.Counter())
    for k, c in [*sorted(count.items()), ("all", total)]:
        print(
            f"{k:12s} "
            + ", ".join(
                f"{c[n]} {n}"
                for n in (
                    "recordings",
                    "compared",
                    "same",
                    "starts and stops published",
                    "the same",
                    "not published",
                    "rows of slow clicks published",
                    "the same rows",
                )
            )
        )


# ---------------------------------------------------------------- directions


def turned(job):
    """Heights and bearings of the same clicks with both arrays, up to 300 clicks of followed whales in a recording. Neither array knows north, and #2069 did not claim to tell up from
    down or left from right. So the best mirror and turn is taken out before: the nearest rotation or reflection between both shapes, then the shortest turn that makes the verticals one"""
    import numpy as np

    sys.path[:0] = [str(HERE)]
    import listen

    label, paths, theirs = job
    ours, rays = listen.array(label.split("+")[0], paths[0].stem.split(".")[1]), []
    for p in paths:
        with np.load(p) as z:
            d, seconds = z["d"], len(z["noise"])
        if whales := listen.whales(d, ours, seconds):
            c = d[np.isin(d[:, 0], np.concatenate([t for *_, t in whales]).astype("f4"))]
            rays.append(c[np.random.default_rng(0).permutation(len(c))[:300], 2:5].astype(float))
    raw = np.concatenate(rays)
    a, b = ((raw @ q["T"].T) for q in (ours, theirs))
    a, b = (v / np.linalg.norm(v, axis=1)[:, None] for v in (a, b))
    left, _, right = np.linalg.svd(theirs["T"] @ np.linalg.inv(ours["T"]))
    turn = left @ right
    b, up = b @ turn, theirs["up"] @ turn
    down = up @ ours["up"] < 0
    up = -up if down else up
    axis, cos = np.cross(up, ours["up"]), up @ ours["up"]
    k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    b = b @ (np.eye(3) + k + k @ k / (1 + cos)).T
    height = [np.degrees(np.arcsin(np.clip(v @ ours["up"], -1, 1))) for v in (a, b)]
    flat = [v - np.outer(v @ ours["up"], ours["up"]) for v in (a, b)]
    flat = [v / np.linalg.norm(v, axis=1)[:, None] for v in flat]
    bearing = np.degrees(np.arccos(np.clip((flat[0] * flat[1]).sum(1), -1, 1)))
    low = [100 * np.mean(h < -5) for h in height]
    return label, len(paths), len(raw), down, np.median(abs(height[0] - height[1])), np.median(bearing), low


def directions(kept):
    import listen
    import numpy as np

    arrays = json.loads((OTHER / "start-stop/array.json").read_text()) | json.loads((OTHER / "start-stop/others-array.json").read_text())
    jobs = []
    for r in rows(HERE / "recorders.csv"):
        name, paths = r["recorder"], sorted((pathlib.Path(kept) / r["recorder"]).glob("*Z.npz"))
        theirs = {k: np.array(v) for k, v in arrays[name].items()}
        first = ["", *(r["from"] for r in listen.MOVED if r["recorder"] == name)]
        for a, b in zip(first, [*first[1:], "9"]):
            if some := [p for p in paths if a <= p.stem.split(".")[1] < b]:
                jobs.append((f"{name}+{a}" if a else name, some, theirs))
    print(
        "recorder, recordings, clicks of followed whales | half of them move by more than, in height and in bearing | more than 5 degrees below the horizon, #2069 and here"
    )
    with multiprocessing.Pool(listen.JOBS) as pool:
        for recorder, n, clicks_, down, height, bearing, (here, there) in sorted(pool.imap_unordered(turned, jobs), key=lambda v: -v[4] - v[5]):
            print(f"{recorder:20s} {n:5d} {clicks_:7d} | {height:4.0f} {bearing:4.0f} | {there:3.0f}% {here:3.0f}%{'  upside down' if down else ''}")


# ---------------------------------------------------------------- two recorders


def heard_by(recorder, clicks, days, clock):
    """For every whale the times of its clicks and their directions along the three arms, and depth and range by the minute, on one clock"""
    import numpy as np
    import pyarrow.parquet as pq

    begins = lambda name: datetime.datetime.strptime(name + "+0000", "%Y%m%dT%H%M%SZ%z").timestamp() - clock
    where = [("recording", ">=", days[0]), ("recording", "<", days[1]), ("whale", ">=", 0)]
    t = pq.read_table(pathlib.Path(clicks) / f"{recorder}.parquet", columns=["recording", "second", "whale", "x", "y", "up"], filters=where)
    names, seconds, whale, *way = (t[c].to_numpy() for c in ("recording", "second", "whale", "x", "y", "up"))
    way, out = np.stack(way, 1).astype(float), {}
    for name in np.unique(names):
        for i in np.unique(whale[names == name]):
            k = np.flatnonzero((names == name) & (whale == i))
            k = k[np.argsort(seconds[k])]
            out[name, int(i)] = name[:8], seconds[k].astype(float) + begins(name), way[k], {}
    for m in rows(HERE / f"minutes/{recorder}.csv.gz"):
        if m["depth"] and (key := (m["recording"], int(m["whale"]))) in out:
            out[key][3][begins(m["recording"]) + 60 * int(m["minute"])] = float(m["depth"]), float(m["range"])
    return out


def one_delay(a, b):
    """How many clicks of both fall together within 30 ms at the best delay? None if another delay does half as well. The way of #2968"""
    import numpy as np

    d = (a[:, None] - b[None]).ravel()
    d = np.sort(d[abs(d) < 2])
    if len(d) < 12:
        return None
    n = np.searchsorted(d, d + 0.03) - np.arange(len(d))
    i = n.argmax()
    return n[i] if n[i] >= 12 and n[i] >= 2 * n[abs(d - d[i]) > 0.1].max(initial=0) else None


def on_both(here, there):
    """Pairs of tracks that are one whale. Those with most common clicks first, and each track once"""
    found = []
    for i, a in here.items():
        for j, b in there.items():
            if min(a[1][-1], b[1][-1]) - max(a[1][0], b[1][0]) >= 60 and (n := one_delay(a[1], b[1])):
                found.append((n, i, j))
    taken, both = set(), []
    for _, i, j in sorted(found, key=lambda v: -v[0]):
        if not {(0, *i), (1, *j)} & taken:
            taken |= {(0, *i), (1, *j)}
            both.append((here[i], there[j]))
    return both


def rotation(both):
    """The turn between both arrays: it brings the directions of the same whales in the same half minutes on top of each other. The whales are far away, so both see them nearly alike"""
    import numpy as np

    middle = lambda u, k: np.median(u[k], 0) / np.linalg.norm(np.median(u[k], 0))
    pairs, w = [], []
    for (_, s, u, _), (_, t, v, _) in both:
        some = [(middle(u, p), middle(v, q)) for m in np.unique(s // 30) if (p := s // 30 == m).sum() >= 5 and (q := t // 30 == m).sum() >= 5]
        pairs += some
        w += [1 / len(some)] * len(some)
    x, y, k = np.array([p[0] for p in pairs]), np.array([p[1] for p in pairs]), np.array(w)
    for wide in 40, 20, 10, 5, 5, 5, 5:  # degrees. Wrong pairs lose their say
        a, _, b = np.linalg.svd((y * k[:, None]).T @ x)
        turn = a @ np.diag([1, 1, np.linalg.det(a @ b)]) @ b
        k = w / (1 + (np.degrees(np.arccos(np.clip((y * (x @ turn.T)).sum(1), -1, 1))) / wide) ** 2)
    return turn


def two(clicks):
    import listen
    import numpy as np

    first, second, days = "BLE2018-384", "BLE2019-705", ("20191028", "20191117")  # both lay there
    there = heard_by(second, clicks, days, 0)
    for clock in 31, 71, 51:  # s between both clocks: two wrong ones and that of #2968
        both = on_both(heard_by(first, clicks, days, clock), there)
        print(f"clocks {clock} s apart: {len(both)} whales on both")
    print(f"How {first} leaned, by the directions of the whales on both and the vertical of {second}, and in our table, which knows nothing of {second}:")
    say = lambda v: f"{np.degrees(np.arccos(v[2])):.1f} degrees toward {np.degrees(np.arctan2(v[1], v[0])):.0f}"
    starts = sorted({days[0], *(r["from"] for r in listen.MOVED if r["recorder"] == first and days[0] < r["from"] < days[1])})
    for a, b in zip(starts, [*starts[1:], days[1]]):
        some = [p for p in both if a <= p[0][0] < b]
        up, ours = rotation(some).T @ listen.array(second, a)["up"], listen.array(first, a)["up"]
        print(f"  from {a}: {say(up)}, {say(ours)}, {np.degrees(np.arccos(up @ ours)):.1f} apart, {len(some)} whales")
    print(f"Depth and range by the minute, {first} less {second}")
    for most in float("inf"), 4000:
        pairs = []
        for (*_, a), (*_, b) in both:
            same = [(*a[s], *b[t]) for s in a for t in b if abs(s - t) <= 30 and max(a[s][1], b[t][1]) < most]
            if same:
                pairs.append(np.median(same, 0))
        d, r = np.array([(p[0] - p[2], p[1] / p[3]) for p in pairs]).T
        print(
            f"  {'at any range' if most > 4000 else 'within 4 km'}: {len(d)} with a depth in the same minute, {np.median(d):+.0f} m, half within {np.median(abs(d)):.0f} m, "
            f"{np.mean(abs(d) > 100):.0%} more than 100 m apart; range x{np.median(r):.2f}, half within {np.median(abs(r - 1)):.0%}"
        )


if __name__ == "__main__":
    if len(sys.argv) == 1:
        tables()
    elif sys.argv[1:] == ["findings"]:
        findings()
    elif len(sys.argv) == 3 and (step := {"two": two, "clicks": clicks, "directions": directions}.get(sys.argv[1])):
        step(sys.argv[2])
    else:
        sys.exit(__doc__)
