"""Aims the four hydrophones of a recorder at each whale that ../whale-minutes/listen.py follows, adds them up, and keeps every click of that sum, also the faint ones of a buzz. Decides nothing

    python3 hear.py LIST.json OUT PROCESSES     LIST: [[recorder, recording, [files]], ...], files in NOAA's archive or on this computer. No sound is kept. Can be started again

For each recording OUT/RECORDER/NAME.npz with
where   the whales as listen.py follows them: whale, second, direction (3)
clicks  their clicks in listen.py: whale, second
aims    one line for each beam: whale, degrees to the side (0, or 40 and -40 where no whale is within 15 degrees, to see what such a beam finds by chance), first and last second
heard   clicks of the beams: beam, second, dB over the noise of that second in the sum of the four at 4 to 7.6 kHz, that noise in dB, how alike the four are (1: the same wave), dB over the noise at
        2 to 3.7 kHz"""

import io
import json
import multiprocessing
import os
import pathlib
import sys

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(k, "1")
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "whale-minutes"), str(HERE.parent / "pace-and-size")]
import numpy as np  # noqa: E402
from rows import listen  # noqa: E402  knows the recorders inside the Gulf of Maine as well

lander = listen.lander
FS = lander.FS
SIZE, SHARED = 1 << 18, FS  # samples read at a time, 16.4 s, one second of them twice
FAINT, ALIKE, APART = 5.0, 0.5, 0.008  # dB, share, s from click to click at least
MORE = 45  # s before and after a whale was followed
FREQ = np.fft.rfftfreq(SIZE, 1 / FS)


def band(low, high):
    return (1 / np.sqrt((1 + (low / np.maximum(FREQ, 1e-6)) ** 8) * (1 + (FREQ / high) ** 8))).astype("f4")


HIGH, LOW = band(4000, 7600), band(2000, 3700)


def sound(files):
    import soundfile

    x = []
    for name in files:
        data = pathlib.Path(name).read_bytes() if pathlib.Path(name).exists() else lander.fetch(name)
        with soundfile.SoundFile(io.BytesIO(data)) as f:
            assert f.samplerate == FS, f.samplerate
            x.append(f.read(-1, dtype="float32", always_2d=True).T)
    x = np.concatenate(x)
    assert len(x) == 4, x.shape
    return x


def level(y):
    """Energy in each millisecond"""
    c = np.r_[0, np.cumsum(y.astype(float) ** 2)]
    a = np.clip(np.arange(len(y)) - 8, 0, len(y))
    return (c[np.clip(a + 16, 0, len(y))] - c[a]) / 16


def noise(e):
    n = np.array([np.median(e[k * FS : (k + 1) * FS : 8]) if len(e) - k * FS > FS // 2 else 0 for k in range(len(e) // FS + 1)])
    n[n <= 0] = np.inf
    return n


def turned(v, up, degrees):
    a = np.radians(degrees)
    return v * np.cos(a) + np.cross(up, v) * np.sin(a) + up * (v @ up) * (1 - np.cos(a))


def picks(e, alike, low):
    """The highest places of a beam, 8 ms or more from each other"""
    quiet, quiet_low = noise(e), noise(low)
    top = np.flatnonzero((e[1:-1] >= e[:-2]) & (e[1:-1] > e[2:])) + 1
    top = top[e[top] > 10 ** (FAINT / 10) * quiet[top // FS]]
    kept = []
    for k in top:
        if kept and k - kept[-1] < APART * FS:
            if e[k] > e[kept[-1]]:
                kept[-1] = k
        else:
            kept.append(k)
    k = np.array(kept, int)
    k = k[alike[k] >= ALIKE]
    with np.errstate(divide="ignore"):
        return np.c_[k / FS, 10 * np.log10(e[k] / quiet[k // FS]), 10 * np.log10(quiet[k // FS]), alike[k], 10 * np.log10(low[k] / quiet_low[k // FS])]


def beams(x, aims, cal):
    """aims: (first second, last second, function that gives the direction at a second). Clicks of each"""
    n, back = x.shape[1], np.linalg.inv(cal["T"])
    out = [np.zeros((3, n), "f4") for _ in aims]
    for a in range(0, n, SIZE - SHARED):
        full = np.fft.rfft(x[:, a : a + SIZE], SIZE)
        m = min(SIZE, n - a)
        lo, hi = 0 if a == 0 else SHARED // 2, m if a + SIZE >= n else SIZE - SHARED // 2
        y = full * HIGH
        each = [np.pad(level(h[:m]), 16) for h in np.fft.irfft(y, SIZE)]
        for o, (first, last, aim) in zip(out, aims):
            if last < a / FS or first > (a + m) / FS:
                continue
            late = -(lander.VERT @ (back @ aim((a + m / 2) / FS))) / lander.C  # when this wave comes to each hydrophone
            turn = np.exp(2j * np.pi * FREQ * late[:, None])
            e = level(np.fft.irfft((y * turn).sum(0), SIZE)[:m])
            whole = sum(h[16 + s : 16 + s + m] for h, s in zip(each, np.round(late * FS).astype(int)))
            o[0, a + lo : a + hi], o[1, a + lo : a + hi] = e[lo:hi] / 16, (e / (4 * whole + 1e-30))[lo:hi]
            o[2, a + lo : a + hi] = level(np.fft.irfft((full * LOW * turn).sum(0), SIZE)[:m])[lo:hi] / 16
        if a + SIZE >= n:
            break
    return [picks(*o) for o in out]


def along(way):
    """The direction of a whale at any second"""

    def at(t):
        v = np.array([np.interp(t, way[:, 1], way[:, k]) for k in (2, 3, 4)])
        return v / np.linalg.norm(v)

    return at


def one(job):
    recorder, name, files, out = job
    target = pathlib.Path(out) / recorder / f"{name}.npz"
    if target.exists():
        return ""
    try:
        x, cal = sound(files), listen.array(recorder, name.split(".")[1])
        d, quiet = lander.detect(x)
        where, clicks = [], []
        for i, (s, g, t) in enumerate(listen.whales(lander.usable(d).astype("f4"), cal, len(quiet))):
            where.append(np.c_[np.full(len(s), i), s, g])
            clicks.append(np.c_[np.full(len(t), i), t])
        ways, aims, lines = [along(w) for w in where], [], []
        for i, w in enumerate(where):
            first, last = max(w[0, 1] - MORE, 0), min(w[-1, 1] + MORE, x.shape[1] / FS)
            for side in (0, 40, -40):
                aim = (lambda t, i=i, side=side: turned(ways[i](t), cal["up"], side)) if side else ways[i]
                if side and any(aim(t) @ v(t) > np.cos(np.radians(15)) for t in np.arange(first, last, 30) for v in ways):
                    continue
                aims.append((first, last, aim))
                lines.append((i, side, first, last))
        got = beams(x, aims, cal) if aims else []
        got = [np.c_[np.full(len(p), k), p][(p[:, 0] >= a[0]) & (p[:, 0] <= a[1])] for k, (p, a) in enumerate(zip(got, aims))]
        target.parent.mkdir(parents=True, exist_ok=True)
        part = target.with_suffix(".part.npz")
        join = lambda v, n: np.concatenate(v) if v else np.zeros((0, n))
        np.savez_compressed(part, where=join(where, 5), clicks=join(clicks, 2), aims=np.array(lines).reshape(-1, 4), heard=join(got, 6).astype("f4"), seconds=x.shape[1] / FS)
        os.replace(part, target)
        return ""
    except Exception as e:  # said, and tried again at the next start
        return f"{recorder} {name} {e!r}"


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    jobs = [(*j, sys.argv[2]) for j in json.loads(pathlib.Path(sys.argv[1]).read_text())]
    bad = 0
    with multiprocessing.Pool(int(sys.argv[3])) as pool:
        for i, problem in enumerate(pool.imap_unordered(one, jobs), 1):
            if problem:
                bad += 1
                print("PROBLEM", problem, flush=True)
            if i % 20 == 0 or i == len(jobs):
                print(i, "of", len(jobs), "read,", bad, "problems", flush=True)
