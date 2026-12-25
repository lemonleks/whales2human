"""Does a hunting sperm whale fall silent, or change its pace, when another whale makes a coda? The rules of T-2256 and T-1415 on recorders on the sea floor. See plan.md.

  python3 listeners.py find OUT FOUND.pkl JOBS [RECORDER ...]     codas, and hunting whales just before them, at the real and at moved times. OUT is the folder of whale-minutes/listen.py
  python3 listeners.py gate FOUND.pkl                             numbers and power, moved codas only
  python3 listeners.py rehearse FOUND.pkl                         the whole score with one of the moves in place of the real times
  python3 listeners.py score FOUND.pkl                            once

Caller and listener are told apart by direction alone. A listener is found from clicks before the coda only. The statistics are those of the two programs, imported unchanged."""

import argparse
import datetime
import importlib.util
import multiprocessing
import os
import pathlib
import pickle
import sys

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(k, "1")
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "whale-minutes"), str(HERE.parent / "adeon")]

import find
import length
import listen
import numpy as np
from listen import lander
from numba import njit

GAP, TIMES, AFTER, FORGET = (
    4.0,
    3.0,
    4.0,
    12.0,
)  # T-2256: a silence of 4 s and three own intervals, begun within 4 s after the coda. After 12 s the whale is lost
BEFORE, LEAST = 15.0, 8  # s of history, regular intervals needed in it (both)
WAIT, JUMP, QUIET = 1.0, 0.3, 30.0  # T-1415: s between the coda and the second window, largest change of log pace, s without a coda before a bout
REGULAR, PACE = 0.25, (0.3, 2.0)  # T-1171: share of the median of the eleven intervals around, s
CONE, APART, REPEAT = (
    3.0,
    15.0,
    0.12,
)  # degrees around a whale, degrees between caller and listener, s between two clicks of one whale (the first and last as in listen.py)
EARLY = -10.0  # s, T-2256 asks once more just before the coda
FEW, SURE, PULSES = 5, 3, 0.25  # an encounter needs five codas, three times as many as chance gives, and pulses in the clicks of a quarter of its whales
MOVES, SEED, NEAR = 999, 20261225, 60.0  # moves by 60 s or more around the circle of the recording
NARROW, TWICE, OTHER = np.cos(np.radians(CONE)), np.cos(np.radians(2 * CONE)), np.cos(np.radians(APART))


@njit(cache=True)
def regular(x):
    """Intervals within a quarter of the median of the eleven around them, that median between 0.3 and 2 s"""
    ok = np.zeros(len(x), np.bool_)
    for k in range(len(x)):
        m = np.median(x[max(0, k - 5) : k + 6])
        ok[k] = PACE[0] < m < PACE[1] and abs(x[k] / m - 1) < REGULAR
    return ok


@njit(cache=True)
def clicks(t, u, g, lo, hi):
    """Clicks within 3 degrees of g from lo to hi, echoes and pulses close behind a click left out"""
    out, last = [], -9.0
    for k in range(np.searchsorted(t, lo), np.searchsorted(t, hi)):
        if u[k, 0] * g[0] + u[k, 1] * g[1] + u[k, 2] * g[2] > NARROW:
            if t[k] - last > REPEAT:
                out.append(t[k])
            last = t[k]
    return np.array(out)


@njit(cache=True)
def hunters(t, u, t0):
    """Whales that click steadily in the 15 s before t0, from these clicks alone: rows of direction and pace"""
    i, j = np.searchsorted(t, t0 - BEFORE), np.searchsorted(t, t0)
    n, out = j - i, []
    count = np.zeros(n, np.int64)
    for a in range(n):
        for b in range(n):
            count[a] += u[i + a, 0] * u[i + b, 0] + u[i + a, 1] * u[i + b, 1] + u[i + a, 2] * u[i + b, 2] > NARROW
    while n and count.max() > LEAST:
        k = count.argmax()
        near = np.array([a for a in range(n) if u[i + a, 0] * u[i + k, 0] + u[i + a, 1] * u[i + k, 1] + u[i + a, 2] * u[i + k, 2] > NARROW])
        g = np.array([np.median(u[i + near, c]) for c in range(3)])
        g /= np.sqrt((g**2).sum())
        q = clicks(t, u, g, t0 - BEFORE, t0)
        x = np.diff(q)
        ok = regular(x)
        if ok.sum() >= LEAST:
            m = np.median(x[ok])
            if max(x.max(), q[0] - t0 + BEFORE) < max(GAP, TIMES * m) and t0 - q[-1] <= 2 * m:
                out.append((g[0], g[1], g[2], m))
        for a in range(n):
            if u[i + a, 0] * g[0] + u[i + a, 1] * g[1] + u[i + a, 2] * g[2] > TWICE:
                count[a] = 0
        count[k] = 0
    return out


@njit(cache=True)
def pace(q, lo, hi):
    """Log of the median regular interval that lies wholly between lo and hi"""
    x, ok = np.diff(q), regular(np.diff(q))
    w = np.array([x[k] for k in range(len(x)) if ok[k] and q[k] >= lo and q[k + 1] <= hi])
    return np.log(np.median(w)) if len(w) >= LEAST else np.nan


@njit(cache=True)
def after(t, u, g, m, t0, t1):
    """What the whale at g does: 1 pause, 2 lost, 0 none. Then its change of log pace over the coda, and the change that ends where the coda begins (nan if it cannot be told)"""
    q = clicks(t, u, g, t0 - BEFORE, t1 + AFTER + FORGET + BEFORE)
    long, state = max(GAP, TIMES * m), 0
    for k in range(np.searchsorted(q, t0) - 1, len(q)):  # from the last click before the coda
        if q[k] > t1 + AFTER:
            break
        x = q[k + 1] - q[k] if k + 1 < len(q) else np.inf
        if x >= long:
            state = 1 if x <= FORGET else 2
            break
    now = pace(q[q < t0], t0 - BEFORE, t0)
    d = pace(q, t1 + WAIT, t1 + WAIT + BEFORE) - now
    q = clicks(t, u, g, t0 - 2 * BEFORE - WAIT, t0)
    b = now - pace(q, t0 - 2 * BEFORE - WAIT, t0 - BEFORE - WAIT)
    return state, d if abs(d) <= JUMP else np.nan, b if abs(b) <= JUMP else np.nan


def cases(t, u, up, events, move, end, shift=0.0):
    """For each event: listeners, pauses, losses, then number and mean of the changes of pace over the coda and before it. Events are (start, end, direction)"""
    out = []

    def bearing(v):
        v = v - (v @ up) * up
        return v / np.linalg.norm(v)

    for t0, t1, way in events:
        long = t1 - t0
        a = (t0 + move) % end + shift
        n, change = np.zeros(3), []
        if BEFORE <= a and a + long + AFTER + FORGET <= end:
            taken = [bearing(way)]  # an echo off the surface has the bearing of its whale, so nobody else is taken from there
            for *g, m in hunters(t, u, a):
                g = np.array(g)
                if g @ way < OTHER and max(bearing(g) @ b for b in taken) < OTHER:
                    taken.append(bearing(g))
                    state, *d = after(t, u, g, m, a, a + long)
                    n += (1, state == 1, state == 2)
                    change.append(d)
        some = [[x for x in v if np.isfinite(x)] for v in np.array(change).reshape(-1, 2).T]
        out.append((*n, *(y for v in some for y in (len(v), np.mean(v or [0.0])))))
    return np.array(out).reshape(-1, 7)


def first(events):
    """T-1415: a bout begins with a coda that has no other in the 30 s before it"""
    starts = sorted(e[0] for e in events)
    return [i for i, e in enumerate(events) if not any(0 < e[0] - s <= QUIET for s in starts)]


def one(job):
    recorder, path = job
    cal = listen.ARRAYS[recorder]
    with np.load(path) as z:
        d, end = z["d"], float(len(z["noise"]))
        body = [bool(length.spacing(z[k].astype(float))[2]) for k in z.files if k.startswith("pulses")]
    if not 60 <= len(d) <= listen.MOST:
        return None
    c, u = lander.directions(d, cal, 0)
    clicks = c[:, 0].astype(float), c[:, 1].astype(float), u, c[:, 8].astype(float)
    found = {}
    for name, q in (("codas", clicks), ("dealt", find.deal(*clicks))):
        found[name] = [(x["start"], x["end"], x["u"]) for x in find.codas(*q, cal["up"], find.LOUD) if find.kind(x)]
    out = {
        "recorder": recorder,
        "recording": path.stem.split(".")[1],
        "number": len(found["codas"]),
        "chance": len(found["dealt"]),
        "whales": len(body),
        "clear": sum(body),
    }
    if not found["codas"]:
        return out
    keep = (c[:, 1] > 11.8) & (c[:, 8] < listen.far.KHZ)
    t, u = c[keep, 0].astype(float), np.ascontiguousarray(u[keep], float)
    rng = np.random.default_rng((SEED, int(out["recording"][:8]), int(out["recording"][9:15])))
    moves = rng.uniform(NEAR, end - NEAR, MOVES)
    for name, events in found.items():
        if events:
            bouts = np.isin(np.arange(len(events)), first(events))
            for label, shift in (("", 0.0), (" before", EARLY)):
                if name == "codas" or not shift:
                    out[name + label] = np.stack([cases(t, u, cal["up"], events, m, end, shift) for m in (0.0, *moves)])
            out[name + " bouts"] = bouts
    return out


def load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


sys.path.append(str(HERE.parent))
pace_of = load("pace_of", HERE.parent / "hawaii_coda_effect.py")
hush = load("hush", HERE.parent / "coda-hush" / "score.py")


def when(r):
    return datetime.datetime.strptime(r["recording"], "%Y%m%dT%H%M%SZ").timestamp()


def encounters(rows):
    """Recordings of one recorder less than six hours apart are one encounter. It counts if its codas are more than chance and its hunters are sperm whales"""
    groups = []
    for r in sorted(rows, key=lambda r: (r["recorder"], r["recording"])):
        if groups and groups[-1][-1]["recorder"] == r["recorder"] and when(r) - when(groups[-1][-1]) < 6 * 3600:
            groups[-1].append(r)
        else:
            groups.append([r])
    total = lambda g, k: sum(r[k] for r in g)
    sixteen = {k for k, v in listen.recorders().items() if v["samples_per_s"] == "16000"}
    return [
        g
        for g in groups
        if g[0]["recorder"] in sixteen and total(g, "number") >= max(FEW, SURE * total(g, "chance")) and total(g, "clear") >= PULSES * total(g, "whales") > 0
    ]


def pauses(groups, name):
    """Moves (the first is the real one) by encounters by pauses, losses, pairs, codas with a pair: what T-2256 calls run()"""
    out = np.zeros((MOVES + 1, len(groups), 4))
    for e, g in enumerate(groups):
        for r in g:
            if name in r:
                q = r[name]
                out[:, e] += np.stack([q[:, :, 1].sum(1), q[:, :, 2].sum(1), q[:, :, 0].sum(1), (q[:, :, 0] > 0).sum(1)], 1)
    return out


def paces(groups, name, back=False):
    """Moves by encounters by the sum over bouts of the mean change, bouts, pairs: what T-1415 calls together()"""
    n = 5 if back else 3
    out = np.zeros((MOVES + 1, len(groups), 3))
    for e, g in enumerate(groups):
        for r in g:
            if name in r:
                q = r[name][:, r[name.split()[0] + " bouts"]]
                out[:, e] += np.stack([q[:, :, n + 1].sum(1), (q[:, :, n] > 0).sum(1), q[:, :, n].sum(1)], 1)
    return out


def gate(groups):
    a, b = pauses(groups, "codas")[1:], paces(groups, "codas")[1:]
    print("encounter, codas, by chance, whales, with pulses | codas moved: pairs, pauses, losses | bouts and pairs with a pace")
    for e, g in enumerate(groups):
        n = a[:, e].mean(0)
        total = lambda k: sum(r[k] for r in g)
        print(
            f"{g[0]['recorder']:12s} {g[0]['recording']} {total('number'):4d} {total('chance'):3d} {total('whales'):4d} {total('clear'):4d} | {n[2]:6.1f} {n[0] / max(n[2], 1e-9):.3f} {n[1] / max(n[2], 1e-9):.3f} | {b[:, e, 1].mean():5.1f} {b[:, e, 2].mean():5.1f}"
        )
    print(
        f"all: {a[:, :, 2].sum(1).mean():.0f} pairs, {b[:, :, 1].sum(1).mean():.0f} bouts. SD of the excess: pause {hush.excess(a, a)[0].std():.4f}, log pace {pace_of.excess(b, b)[0].std():.4f}"
    )
    rng = np.random.default_rng(1)
    print("planted: more pauses among whales that would not have paused, read as in T-2256")
    for q in (0, 0.03, 0.05, 0.08, 0.1, 0.15, 0.2):
        got = []
        for s in range(300):
            real = a[s].copy()
            real[:, 0] += rng.binomial((real[:, 2] - real[:, 0] - real[:, 1]).astype(int), q)
            v = hush.verdict(real, np.delete(a, s, 0))
            got.append("found" if v["p"] <= 0.05 and v["half"] < v["x"] else "excluded" if v["p"] > 0.05 and abs(v["x"]) + v["half"] <= hush.SMALL else "open")
        print(f"  {q:.2f}: " + ", ".join(f"{k} {got.count(k) / 3:.0f}%" for k in ("found", "excluded", "open")))
    print("planted: a change of pace in every listener, read as in T-1415")
    pace_of.power(b, 300)


def score(groups):
    names = [f"{g[0]['recorder']} {g[0]['recording'][:8]}" for g in groups]

    def pause(label, name, what=0):
        both = pauses(groups, name)
        v = hush.show(label, both[0], both[1:], what)
        return v, both

    v, both = pause("PAUSE after a coda", "codas")
    _, part, base = hush.excess(both[0], both[1:])
    for name, n, b in zip(names, both[0], base):
        if n[2]:
            print(f"   {name}: {int(n[0])} of {int(n[2])}, expected {b * n[2]:.1f}")
    print("   leaving out one encounter: " + ", ".join(f"{x:+.3f}" for x in v["left"]))
    before, _ = pause("pause just before the coda", "codas before")
    chance, _ = pause("pause after a chain made by chance", "dealt")
    pause("track lost after a coda", "codas", 1)
    pause("track lost just before the coda", "codas before", 1)
    print("READING, T-2256:", hush.reading(v, both[0], before, (chance,), {"p": 1.0, "x": 0.0}))
    seen = {}
    for label, name, back in (
        ("PACE after a coda", "codas", False),
        ("pace before the coda", "codas", True),
        ("pace after a chain made by chance", "dealt", False),
    ):
        both = paces(groups, name, back)
        x, p, half, sd = seen[label] = pace_of.verdict(both[0], both[1:])
        print(
            f"{label}: {int(both[0][:, 1].sum())} bouts, {int(both[0][:, 2].sum())} pairs, {(both[0][:, 1] > 0).sum()} encounters; change {x:+.4f} (95% {x - half:+.4f} to {x + half:+.4f}), p {p:.4f}, SD of moves {sd:.4f}"
        )
        if label.startswith("PACE"):
            part = pace_of.excess(both[0], both[1:])[1] / np.maximum(both[0][:, 1], 1)
            print("   " + ", ".join(f"{n} {y:+.3f} ({int(k)})" for n, y, k in zip(names, part, both[0][:, 1]) if k))
            keep = both[0], both[1:]
    a, b, c = seen.values()
    print("READING, T-1415:", pace_of.reading(*keep, b, (c,)))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("step", choices=("find", "gate", "rehearse", "score"))
    p.add_argument("paths", nargs="+")
    a = p.parse_args()
    if a.step == "find":
        src, dst, jobs, *only = a.paths
        work = [(q.parent.name, q) for q in sorted(pathlib.Path(src).glob("*/*Z.npz")) if not only or q.parent.name in only]
        with multiprocessing.Pool(int(jobs)) as pool:
            rows = [r for r in pool.imap_unordered(one, work, chunksize=4) if r]
        pickle.dump(sorted(rows, key=lambda r: (r["recorder"], r["recording"])), open(dst, "wb"))
        print(len(work), "recordings,", sum(r["number"] for r in rows), "codas,", sum(r["chance"] for r in rows), "by chance")
    else:
        rows = pickle.load(open(a.paths[0], "rb"))
        if a.step == "rehearse":
            for r in rows:
                r |= {k: np.concatenate([v[1:2], v[1:]]) for k, v in r.items() if getattr(v, "ndim", 0) == 3}
        (gate if a.step == "gate" else score)(encounters(rows))
