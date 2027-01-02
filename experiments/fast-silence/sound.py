"""Do the clicks stop where a Gulf track ends? Part 2 of plan.md. Needs numpy, scipy, soundfile, numba.

    python3 sound.py read OUT.csv     fetches 14 minutes around every end that is in a pair, by pieces, from the public archive. No sound is kept
    python3 sound.py score OUT.csv    which ends are confirmed, and the planned count with these alone"""
import csv
import gzip
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.argv, ARGS = [sys.argv[0], "none"], sys.argv[1:]
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("fast", HERE / "fast.py")
fast = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fast)
E, js = fast.E, fast.js
BEFORE, AFTER, BEAM = 360, 480, .03            # s, s, sine


def ends():
    """site, file, its path and size, whale, end (s from the begin of the file), sine at the end: kept tracks that are in a pair"""
    size = {q["file"].rsplit("/", 1)[1][5:-5] + q["file"].split("_ngomexpam_")[1].split("/")[0]: (q["file"], int(q["bytes"])) for q in csv.DictReader(open(E / "gulf-pace" / "inputs.csv"))}
    F, _ = fast.slope.old(E / "gulf-pace", E / "joint-silence" / "noise.csv")
    last = {}
    for s in fast.slope.OLD:
        rows = defaultdict(list)
        for q in csv.DictReader(gzip.open(E / "gulf-pace" / f"minutes-{s}.csv.gz", "rt")):
            if q["sine"]:
                rows[q["whale"]].append((float(q["time"]), float(q["sine"])))
        last[s] = {w: np.median([b for _, b in sorted(v)[-3:]]) for w, v in rows.items()}
    every = defaultdict(list)                                                     # all tracks of T-2560 in a file, for an angle from which nobody is followed
    for s in fast.slope.OLD:
        for q in csv.DictReader(open(E / "gulf-pace" / f"whales-{s}.csv")):
            every[s, q["file"]].append((float(q["first"]), float(q["last"]), float(q["sine"])))
    out = []
    for f, day, x, y, z, ids in F:
        site, name = f.split("/")
        i, j = np.triu_indices(len(x), 1)
        ok = (abs(z[i] - z[j]) >= js.APART) & (np.minimum(y[i], y[j]) - np.maximum(x[i], x[j]) >= js.SHARED)
        key = {"canyon2018": "shru_2018_canyon", "rest2018": "shru_2018_canyon", "canyon2019": "shru_2019_canyon", "slope2019": "shru_2019_slope"}[site]
        for k in sorted(set(i[ok]) | set(j[ok])):
            s = last[site].get(ids[k], z[k])
            there = [c for a, b, c in every[site, name] if a < y[k] + AFTER and b > y[k] - BEFORE]
            empty = [s + d for d in (.07, -.07, .1, -.1, .14, -.14, .2, -.2) if all(abs(s + d - c) > .06 for c in there)]
            out.append((site, name, *size[name + key], ids[k], y[k] - js.start(name), s, empty[0] if empty else 9.))
    return out


def one(a):
    """steady intervals at the angle of the track in every minute of the window"""
    import soundfile as sf
    vla, tracks, noise = (fast.module(n, E / p) for n, p in (("vla", "gulf-pace/vla.py"), ("tracks", "gulf-pace/tracks.py"), ("noise", "joint-silence/noise.py")))
    site, name, path, size, whale, end, sine, empty = a
    fs = int(vla.FS)
    m = (BEFORE + AFTER) // 60
    n = [[""] * m for _ in range(3)]
    far = noise.Far(noise.URL + path, size)
    f = sf.SoundFile(far)
    for k in range(m):
        at = end - BEFORE + 60 * k
        if at < 0 or int((at + 60) * fs) > f.frames:
            continue
        try:
            f.seek(int(at * fs))
            x = f.read(60 * fs, dtype="float32", always_2d=True)
        except sf.LibsndfileError:                                                # some files hold a broken frame: that minute stays empty
            far.seek(0)
            f = sf.SoundFile(far)
            continue
        d, _ = vla.clicks(x)
        for q, (at_sine, half) in enumerate(((sine, BEAM), (sine, BEAM / 2), (empty, BEAM))):
            t = np.sort(d[abs(tracks.sine(d) - at_sine) <= half, 0].astype(float)) if len(d) else []
            n[q][k] = "" if at_sine == 9 else tracks.steady(t)[0] if len(t) > 2 else 0
    return [site, name, whale, f"{end:.0f}", f"{sine:.3f}", *n[0], *n[1], *n[2]]


def read(path):
    T = ends()
    print(len(T), "ends", flush=True)
    with ProcessPoolExecutor(2) as p, open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["site", "file", "whale", "end", "sine", *[f"{c}{(k * 60 - BEFORE) // 60:+d}" for c in "mne" for k in range((BEFORE + AFTER) // 60)]])
        for r in p.map(one, T):
            w.writerow(r)
            f.flush()


def confirmed(q, before="m", after="m"):
    """steady intervals in minutes 2 to 6 after the end at most a third of those in minutes 2 to 6 before it (middle values). None if too few before.
    m: within .03 of the sine of the track, n: within .015, e: an angle from which nobody is followed"""
    v = lambda c, ks: [float(q[f"{c}{k:+d}"]) for k in ks if q[f"{c}{k:+d}"] != ""]
    a, b = v(before, range(-6, -1)), v(after, range(1, 6))
    return None if len(a) < 3 or len(b) < 3 or np.median(a) < 6 else bool(np.median(b) <= np.median(a) / 3)


def score(path):
    Q = {(q["site"], q["whale"]): confirmed(q) for q in csv.DictReader(open(path))}
    F, _ = fast.slope.old(E / "gulf-pace", E / "joint-silence" / "noise.csv")
    S = fast.gulf()
    near, rest = [], []
    keep = []
    for b, (f, _, x, y, z, ids) in zip(S.blocks, F):
        site = f.split("/")[0]
        c = [Q.get((site, k), "not in a pair, not read") for k in ids]
        i, j = np.triu_indices(len(x), 1)
        ok = (abs(z[i] - z[j]) >= js.APART) & (np.minimum(y[i], y[j]) - np.maximum(x[i], x[j]) >= js.SHARED)
        close = ok & (abs(y[i] - y[j]) <= S.near)
        joint = set(i[close]) | set(j[close])
        for k in set(i[ok]) | set(j[ok]):
            (near if k in joint else rest).append(c[k])
        m = np.array([v not in (None, False) for v in c])
        if m.sum() > 1:
            keep.append(fast.Block(b.group, x[m], y[m], z[m], b.ok))
    R = list(csv.DictReader(open(path)))
    for name, a, b in (("narrow beam, .015", "n", "n"), ("an empty angle in place of the track afterwards", "m", "e")):
        v = [k for k in (confirmed(q, a, b) for q in R) if k is not None]
        print(f"{name}: can be told {len(v)}, the clicks stop at {sum(v)} ({np.mean(v):.0%})")
    for name, v in (("ends with another end within 2 minutes", near), ("other ends of pairs", rest)):
        n = [bool(k) for k in v if k is not None]
        print(f"{name}: {len(v)}, can be told {len(n)}, the clicks stop at {sum(n)} ({np.mean(n):.0%})")
    print("planned count, all ends:            ", fast.text(fast.result(*fast.count_local(S)[1:])))
    S.blocks = keep
    print("the same with confirmed ends alone: ", fast.text(fast.result(*fast.count_local(S)[1:])))


if __name__ == "__main__":
    {"read": read, "score": score}[ARGS[0]](ARGS[1])
