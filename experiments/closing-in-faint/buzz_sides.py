"""From which side does a buzz come, and which of the whales followed at that time is there? For every row that way.py calls a buzz (ways.csv), at all recorders

    python3 buzz_sides.py LIST.json FOLDER OUT.csv PROCESSES     LIST as for hear.py: [[recorder, recording, [files]], ...], FOLDER: outputs of hear.py. No sound is kept

A side is the direction in which the four hydrophones add up best over all clicks of the buzz. It is sure if both halves of the clicks agree to 3 degrees.
The usual clicks of each whale, from 40 s before the buzz to 40 s after it, are read in the same way. A buzz belongs to a whale if that one was read so, is 3 degrees or less from it, and every other
one is at least 3 degrees farther and twice as far"""

import csv
import json
import multiprocessing
import pathlib
import sys

import numpy as np

import hear
import way
from rows import tables  # hear.py has put the folder on the path

HERE = pathlib.Path(__file__).resolve().parent
listen, lander = hear.listen, hear.lander
FS, W = lander.FS, 24
FREQ = np.fft.rfftfreq(2 * W, 1 / FS)
USED = (FREQ >= 1500) & (FREQ <= 7600)
LAG = np.arange(-900, 901) * 1e-6
NEAR, FAR = 3, 3  # degrees


def angle(a, b):
    return float(np.degrees(np.arccos(np.clip(a @ b, -1, 1))))


def sphere():
    n = 12000
    z = 1 - (2 * np.arange(n) + 1) / n
    a = np.pi * (1 + 5 ** .5) * np.arange(n)
    r = np.sqrt(1 - z ** 2)
    return np.c_[r * np.cos(a), r * np.sin(a), z]


SPHERE = sphere()


def late(v, cal):
    """When the sound from these directions comes to each hydrophone, s, as in hear.py"""
    return -(np.atleast_2d(v) @ np.linalg.inv(cal["T"]).T @ lander.VERT.T) / lander.C


def crossed(x, at, aim):
    """Cross spectra of the four hydrophones around these times (samples at the middle of the array), each window where the sound from the aim comes"""
    s = np.round(at[:, None] + aim[None] * FS).astype(int)
    ok = (s.min(1) > W) & (s.max(1) < x.shape[1] - W)
    at, s = at[ok], s[ok]
    if not len(s):
        return np.zeros((0, 4, 4, USED.sum()), complex)
    k = s[..., None] + np.arange(-W, W)
    y = np.fft.rfft(x[np.arange(4)[None, :, None], k] * np.hanning(2 * W), axis=2)[..., USED]
    y *= np.exp(2j * np.pi * FREQ[USED] * ((at[:, None] - s + W) / FS)[..., None])
    return y[:, :, None] * y[:, None].conj()


def direction(c, cal, one=False, about=None):
    """Where the hydrophones add up best. Over many clicks each frequency counts by how well they agree in it (Knapp and Carter 1976), which tells the true side from its doubles: the hydrophones
    stand farther apart than a wave is long. about: only within 12 degrees of this direction. Gives the direction and how much of the possible sum it reaches"""
    pairs = [(i, j) for i in range(4) for j in range(i)]
    turn = np.exp(2j * np.pi * FREQ[USED][:, None] * LAG[None])
    r, most = [], 0
    for i, j in pairs:
        w = c[i, j]
        if not one:
            g = np.clip(np.abs(w) / np.sqrt(np.maximum((c[i, i] * c[j, j]).real, 1e-30)), 0, .98)
            w = w / np.maximum(np.abs(w), 1e-30) * g ** 2 / (1 - g ** 2)
        r.append((w @ turn).real)
        most += np.abs(w).sum()

    def value(v):
        d = late(v, cal)
        return sum(np.interp(d[:, i] - d[:, j], LAG, q) for (i, j), q in zip(pairs, r))
    grid = SPHERE if about is None else SPHERE[SPHERE @ about > np.cos(np.radians(12))]
    best = grid[np.argmax(value(grid))]
    for wide in (4, 1, .25):  # degrees
        a, b = np.linalg.svd(best[None])[2][1:]
        g = np.radians(np.linspace(-wide, wide, 41))
        near = best + np.tan(g)[:, None, None] * a + np.tan(g)[None, :, None] * b
        near = (near / np.linalg.norm(near, axis=2, keepdims=True)).reshape(-1, 3)
        best = near[np.argmax(value(near))]
    return best, float(value(best)[0] / most)


def side(x, t, aim, cal, about=None):
    """Direction of the clicks at these seconds of x, how far its two halves lie apart, and how well it fits"""
    each = crossed(x, t * FS, aim)
    if len(each) < 5:
        return None
    each /= np.einsum("caaf->c", each).real[:, None, None, None]  # a loud click of somebody else counts no more than any other
    best, fit = direction(each.mean(0), cal, about=about)
    return best, angle(*(direction(e.mean(0), cal, about=about)[0] for e in (each[::2], each[1::2]))), fit


def goes_on(x, first, beam, usual, support, v0, start, end, cal):
    """Loud usual clicks from the side of a whale in a second of the buzz against those of the 12 s before. Loud: less than 8 dB under their middle one before. In the buzz every loud sound of the beam
    is taken whose own side is 6 degrees or less from the whale, because the click list of a whale ends 30 s after it was last found"""
    c = usual[(usual >= start - 12) & (usual < start - 1)]
    if start - 12 < support[0] or start - 1 > support[1] or len(c) < 5 or not len(beam) or end - start < 1.8:
        return np.nan
    k = np.abs(beam[:, 1].astype(float)[:, None] - c[None]).argmin(0)
    v = np.where(np.abs(beam[k, 1] - c) < .004, beam[k, 2], np.nan)
    if np.isfinite(v).sum() < 5:
        return np.nan
    loud = np.nanmedian(v) - 8
    t = beam[(beam[:, 2] >= loud) & (beam[:, 1] >= start + .5) & (beam[:, 1] < end - .3), 1].astype(float)
    each = crossed(x, (t - first) * FS, late(v0, cal)[0])
    own = sum(angle(direction(e, cal, one=True)[0], v0) <= 6 for e in each)
    return own / (end - start - .8) / (np.sum(v >= loud) / 11)


def read(z, x, first, cal, k, second):
    """One buzz of a recording: the row of the beam k that begins nearest to this second, its side, and every whale followed at that time by the distance of its side from it.
    x: the sound from the second `first` on. z: outputs of hear.py"""
    where, clicks, aims, beams = z["where"], z["clicks"], z["aims"], z["heard"]

    def track(whale, m):
        w = where[where[:, 0] == whale]
        v = np.array([np.interp(m, w[:, 1], w[:, q]) for q in (2, 3, 4)])
        return v / np.linalg.norm(v), np.abs(w[:, 1] - m).min()
    t, v, _ = way.beam(z, k, clicks[clicks[:, 0] == aims[k, 0], 1])
    i, j = min(way.buzzes(t), key=lambda q: abs(t[q[0]] - second))
    t, v = t[i:j + 1], v[i:j + 1]
    middle = (t[0] + t[-1]) / 2
    aim = late(track(aims[k, 0], middle)[0], cal)[0]
    got = side(x, t[v <= np.median(v) + 8] - first, aim, cal)  # without loud clicks of others
    if got is None:
        return t, v, None, 180., 0., [], []
    own, halves, fit = got
    near = []
    for whale in np.unique(where[:, 0]):
        v0, away = track(whale, middle)
        c = clicks[clicks[:, 0] == whale, 1]
        c = c[(c > t[0] - 40) & (c < t[-1] + 40) & ((c < t[0] - .5) | (c > t[-1] + .5))]
        got = side(x, c - first, late(v0, cal)[0], cal) if len(c) >= 5 else None
        if got is None and away > 45:
            continue
        beam = beams[beams[:, 0] == np.flatnonzero((aims[:, 0] == whale) & (aims[:, 1] == 0))[0]]
        measured = bool(got and got[1] <= NEAR)
        v0 = got[0] if measured else v0
        s = where[where[:, 0] == whale, 1]
        near.append((angle(own, v0), whale, goes_on(x, first, beam, clicks[clicks[:, 0] == whale, 1], (s[0] - 30, s[-1] + 30), v0, t[0], t[-1], cal), measured))
    near.sort(key=lambda q: q[0])
    return t, v, own, halves, fit, near, [track(q, middle)[0] for q in np.unique(where[:, 0])]


def owner(halves, near):
    """The whale that buzzes, if there is no doubt"""
    if halves <= NEAR and near and near[0][3] and near[0][0] <= NEAR and (len(near) < 2 or near[1][0] >= max(near[0][0] + FAR, 2 * near[0][0])):
        return near[0]


def bearing(z, whale, cal):
    w = z["where"][z["where"][:, 0] == whale]
    return f"{tables.compass(np.unwrap(lander.azel(w[:, 2:], cal['up'])[0], period=360).mean()):.1f}"


def one(job):
    recorder, name, files, folder, rows = job
    try:
        x, cal = hear.sound(files), listen.array(recorder, name.split(".")[1])
        with np.load(pathlib.Path(folder) / recorder / f"{name}.npz") as z:
            z = {n: z[n] for n in z.files}
        names = {}  # two tracks can have the same side to a tenth of a degree
        for k, (whale, aside, *_) in enumerate(z["aims"]):
            if not aside:
                names.setdefault(bearing(z, whale, cal), []).append(k)

        def nearest(k, second):
            t, *_ = way.beam(z, k, z["clicks"][z["clicks"][:, 0] == z["aims"][k, 0], 1])
            return min((abs(t[i] - second) for i, _ in way.buzzes(t)), default=np.inf)
        out = []
        for r in rows:
            k = min(names[r["bearing"]], key=lambda q: nearest(q, float(r["second"])))
            t, v, own, halves, fit, near, _ = read(z, x, 0., cal, k, float(r["second"]))
            row = dict(recorder=recorder, recording=r["recording"], bearing=r["bearing"], second=f"{t[0]:.3f}", lasts=f"{t[-1] - t[0]:.2f}", clicks=len(t), level=f"{np.median(v):.1f}")
            if own is not None:
                mine = owner(halves, near)
                azimuth, height = lander.azel(own[None], cal["up"])
                far = [q[2] for q in near if q[0] > 15 and np.isfinite(q[2])]
                row |= dict(side=f"{float(np.squeeze(tables.compass(azimuth))):.1f}", height=f"{float(np.squeeze(height)):.1f}", halves=f"{halves:.2f}", fit=f"{fit:.3f}", nearest=f"{near[0][0]:.2f}" if near else "",
                            next=f"{near[1][0]:.2f}" if len(near) > 1 else "", owner=bearing(z, mine[1], cal) if mine else "", goes_on="" if not mine or np.isnan(mine[2]) else f"{mine[2]:.2f}", others=" ".join(f"{q:.2f}" for q in far))
            out.append(row)
        return out
    except Exception as e:
        return f"{recorder} {name} {e!r}"


if __name__ == "__main__":
    listed, folder, target, processes = sys.argv[1:]
    rows = {}
    for r in csv.DictReader(open(HERE / "ways.csv")):
        rows.setdefault((r["recorder"], r["recording"]), []).append(r)
    jobs = [(rec, name, files, folder, rows[rec, name.split(".")[1]]) for rec, name, files in json.loads(pathlib.Path(listed).read_text()) if (rec, name.split(".")[1]) in rows]
    print(len(jobs), "recordings,", sum(len(j[4]) for j in jobs), "rows", flush=True)
    fields = "recorder recording bearing second lasts clicks level side height halves fit nearest next owner goes_on others".split()
    with multiprocessing.Pool(int(processes)) as pool, open(target, "w", newline="") as f:
        o = csv.DictWriter(f, fields, lineterminator="\n")
        o.writeheader()
        for n, got in enumerate(pool.imap_unordered(one, jobs), 1):
            if isinstance(got, str):
                print(got, flush=True)
            else:
                o.writerows(got)
                f.flush()
            if n % 40 == 0:
                print(n, flush=True)
