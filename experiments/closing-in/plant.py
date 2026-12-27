"""Buzzes with a known way, planted into the sound of the sea floor: does way.py find them and read them as they are?

    python3 plant.py ways SOUND HEARD       every kind of way, with a click of 5 ms, without its echoes
    python3 plant.py places SOUND HEARD     two kinds and usual clicks without any buzz, place by place, with the click and all its echoes of 0.35 s

SOUND: a folder with recordings (FLAC or WAV), HEARD: what hear.py keeps of them. A loud usual click is cut out of a recording, four hydrophones at once, and put into other minutes of the same
recorder in which nobody is followed on its side: 30 usual clicks, the way, the buzz. In the buzz the gaps shrink from 0.15 to 0.03 s within 3 s. Each click comes up to 5% early or late and is
some 2 dB louder or weaker"""

import pathlib
import sys
from collections import defaultdict

import hear
import numpy as np
import soundfile
import way

WAY = 0.85, 0.72, 0.61, 0.52, 0.44, 0.37  # gaps on a slow way, as shares of the usual one
DOWN = 2.5, 5, 7.5, 10, 12, 14  # dB less at its clicks
KINDS = {  # gaps, levels, dB less at the first click of the buzz, dB more that it loses in 2 s
    "both at once": ((), (), 15, 8),
    "both step by step": (WAY, DOWN, 15, 8),
    "level step by step, pace at once": ((1,) * 6, DOWN, 15, 8),
    "pace step by step, level at once": (WAY, (0,) * 6, 15, 8),
    "level stays, pace at once": ((), (), 0, 0),
    "only 9 dB less, at once": ((), (), 9, 0),
    "25 dB less at once, 10 more later": ((), (), 25, 10),
}
NONE = "usual clicks, no buzz"


def row(kind, usual, draw):
    """Times of the clicks, dB against the usual level, and which one begins the buzz"""
    if kind == NONE:
        t = np.cumsum(usual * draw.uniform(0.95, 1.05, 200))
        return t, draw.normal(0, 2, len(t)), 0
    steps, less, first, more = KINDS[kind]
    gap = np.r_[np.full(29, usual), usual * np.array(steps), usual * (steps[-1] if steps else 1)]
    quick = [0.15]
    while sum(quick) < 4:
        quick.append(max(0.03, 0.15 * 0.2 ** (sum(quick) / 3)))
    inside = np.r_[0, np.cumsum(quick)]
    t = np.cumsum(np.r_[0, gap * draw.uniform(0.95, 1.05, len(gap)), quick * draw.uniform(0.95, 1.05, len(quick))])
    level = np.r_[np.zeros(30), -np.array(less, float), -first - more * np.minimum(inside / 2, 1)]
    return t, level + draw.normal(0, 2, len(t)), 30 + len(less)


def as_listen(b):
    """The usual clicks as listen.py may have them: every click of 18 dB or more in the beam that comes 0.12 s after the last one taken, strong echoes among them"""
    out = [-1.0]
    for t in b[b[:, 1] >= 18, 0]:
        if t - out[-1] > 0.12:
            out.append(float(t))
    return np.array(out[1:])


def cut(sound, name, start, length):
    path = next(p for p in pathlib.Path(sound).glob(f"{name}.*") if p.suffix in (".flac", ".wav"))
    with soundfile.SoundFile(path) as f:
        f.seek(start)
        return f.read(length, dtype="float32", always_2d=True).T


def planted(sound, heard, place, length, louds, kinds, draw, whales, minutes):
    """Of each kind and loudness what way.py makes of every buzz: nothing, or how late it begins and what ways() says"""
    got, sources, hosts = defaultdict(list), [], []
    names = {p.stem for p in pathlib.Path(sound).iterdir()}
    for path in sorted(p for r in place for p in (pathlib.Path(heard) / r).glob("*.npz") if p.stem in names):
        with np.load(path) as z:
            hosts.append((path, z["where"][:, 1:], float(z["seconds"])))
            for k in np.flatnonzero(z["aims"][:, 1] == 0):
                b = z["heard"][(z["heard"][:, 0] == k) & (z["heard"][:, 2] > 40) & (z["heard"][:, 4] > 0.9)]
                alone = np.flatnonzero(np.minimum(np.diff(b[:, 1], prepend=-9), np.diff(b[:, 1], append=1e9)) > 0.36)
                if len(alone) > 10:
                    i = alone[len(alone) // 2]
                    sources.append((path, float(b[i, 1]), hear.along(z["where"][z["where"][:, 0] == z["aims"][k, 0]])(b[i, 1])))
    for path, second, side in [sources[i] for i in draw.permutation(len(sources))[:whales]]:
        cal = hear.listen.array(path.parent.name, path.stem.split(".")[1])
        click = cut(sound, path.stem, int((second - 0.001) * hear.FS), length)
        click *= np.minimum(1, np.minimum(np.arange(1, length + 1) / 8, np.arange(length, 0, -1) / 16))
        late = -(hear.lander.VERT @ (np.linalg.inv(cal["T"]) @ side)) / hear.lander.C
        alone = np.zeros((4, hear.SIZE), "f4")
        alone[:, 1000 : 1000 + length] = click
        power = hear.level(np.fft.irfft((np.fft.rfft(alone) * hear.HIGH * np.exp(2j * np.pi * hear.FREQ * late[:, None])).sum(0), hear.SIZE)).max() / 16
        free = [(p, m) for p, w, s in hosts if p.parent == path.parent for m in range(0, int(s) - 60, 60) if not len(w) or (w[:, 1:] @ side).max() < np.cos(np.radians(25))]
        for p, m in [free[i] for i in draw.permutation(len(free))[:minutes]]:
            x = cut(sound, p.stem, m * hear.FS, 60 * hear.FS)
            aim = [(0, 60, lambda t, side=side: side)]
            table = lambda b: {"heard": np.c_[np.zeros(len(b)), b]}
            before = hear.beams(x, aim, cal)[0]
            floor = np.median(before[:, 2])  # dB, the noise in this beam
            t0 = way.beam(table(before), 0, as_listen(before))[0]
            there = np.array([(t0[i], t0[j]) for i, j in way.buzzes(t0)]).reshape(-1, 2)
            for loud in louds:
                for kind in kinds:
                    t, d, i = row(kind, draw.uniform(0.4, 0.8), draw)
                    t += draw.uniform(2, 6)
                    y = x.copy()
                    for s, less in zip(t[t < 58], d[t < 58]):
                        y[:, int(s * hear.FS) : int(s * hear.FS) + length] += click * 10 ** ((loud + less + floor) / 20) / np.sqrt(power)
                    b = hear.beams(y, aim, cal)[0]
                    if kind == NONE:
                        known = as_listen(b)
                        t1, v1, _ = way.beam(table(b), 0, known)
                        new = [way.goes_on(t1, v1, known, i, j) for i, j in way.buzzes(t1) if not np.any((there[:, 0] < t1[j]) & (there[:, 1] > t1[i]))]
                        got[kind, loud].append((len(new), sum(not x >= 0.5 for x in new)))
                        continue
                    known = as_listen(b)
                    r = [r for r in way.ways(*way.beam(table(b), 0, known[known < t[29] + 0.1])) if abs(r[0] - t[i]) < 1.5]
                    got[kind, loud].append((r[0][0] - t[i], *r[0][2:]) if r else None)
    return got


def say(got):
    for kind, loud in got:
        g = got[kind, loud]
        if kind == NONE:
            print(f"   {kind}, {loud} dB: {sum(x for x, _ in g)} new rows in {len(g)} minutes, {sum(x for _, x in g)} of them without loud usual clicks going on")
            continue
        r = np.array([x for x in g if x is not None], float).reshape(-1, 8)
        r = r[np.isfinite(r[:, 1])]
        c = r[:, 4]
        line = f"{np.sum(c <= 1)} at once, {np.sum((c > 1) & np.isfinite(c))} step by step, {np.isinf(c).sum()} never 12 dB less; begins {np.median(r[:, 0]):+.2f} s late" if len(r) else ""
        print(f"   {kind}, usual clicks {loud} dB: {sum(x is not None for x in g)} of {len(g)} found, {len(r)} with a steady row before. Read as {line}")


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in ("ways", "places"):
        sys.exit(__doc__)
    from silences import PLACES

    mode, sound, heard = sys.argv[1:]
    draw = np.random.default_rng(1)
    if mode == "ways":
        say(planted(sound, heard, [r for names in PLACES.values() for r in names], 80, (32, 36, 40, 50), KINDS, draw, 12, 2))
    else:
        for place, recorders in PLACES.items():
            print(place)
            say(planted(sound, heard, recorders, 5600, (36, 42), ("both at once", "both step by step", NONE), draw, 8, 3))
