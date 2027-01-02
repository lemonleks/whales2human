"""Replay the fitted single-launch alternatives for the original 22 contexts.
Run python3 -IB reflections.py /path/to/FLACs. Reads 18 local originals.
"""

import copy
import math
import sys
from pathlib import Path

import numpy as np
from scipy import signal

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blind as b
import catalog
import detect
import native
import verify as inputs

FS = 16000
N = 192
SUPPORT = np.arange(-64, 65)


def sphere(x):
    return x / np.linalg.norm(x)


def kernels(r, p, q, w):
    order = "12" if int(r["p1"]) < int(r["p2"]) else "21"
    ray = [
        [
            sphere(np.array([float(r[station + i + axis]) for axis in "xyz"]))
            for i in order
        ]
        for station in ("local", "far")
    ]
    t = np.array([[int(r[col + i]) for i in order] for col in ("t", "p")])
    z, span, v, a, b, c, d, theta, phi = [
        float(w[k]) for k in ("z", "span", "w", "ax", "ay", "bx", "by", "yaw1", "yaw2")
    ]
    S = np.array([0.0, 0.0, z])
    P = np.array([span, 0.0, v])
    xyz = np.array([S, P])
    mid = xyz.mean(axis=0)
    normal = sphere(P - S)
    assert 0 < z < 868
    result = []
    for j, (dev, O, yaw) in enumerate([(p, [a, b, 0], theta), (q, [c, d, 0], phi)]):
        R = np.array(
            [[np.cos(yaw), -np.sin(yaw), 0], [np.sin(yaw), np.cos(yaw), 0], [0, 0, 1]]
        )
        mics = detect.geometry(dev.s, r["day"]) @ R + O
        d = np.linalg.norm(xyz[:, None, :] - mics, axis=2)
        for mic in mics:
            h = (mid - mic) @ normal
            assert h > 0
            mark = mic + (P - mic) * h / ((P - mic) @ normal)
            assert -1 < mark[-1] < 868 and -1 < mic[-1] < 868
            assert (
                abs(
                    np.linalg.norm(S - mark)
                    + np.linalg.norm(mic - mark)
                    - np.linalg.norm(P - mic)
                )
                < 1e-7
            )
        assert all(
            ray[j][i] @ (R @ sphere(source - O)) > math.cos(math.radians(6))
            for i, source in enumerate(xyz)
        )
        offset = np.mean(t[j] - d[:, 2] * FS / 1500)
        times = d * FS / 1500 + offset
        assert np.max(abs(times[:, 2] - t[j])) <= 64
        centers = [int(r["peak"])] * 2 if j == 0 else list(map(int, t[j]))
        arms = []
        for k, f in enumerate(centers):
            arg = (
                np.arange(-N, N)[:, None, None] + f - times[k][None, :, None] - SUPPORT
            )
            basis = (
                np.where(
                    abs(arg) < 24, np.sinc(arg) * np.cos(np.pi * arg / 48) ** 2, 0.0
                )
                / d[k][None, :, None]
            )
            arms.append((f, basis))
        result.append(arms)
    return result


def first_energy(y):
    delta = np.diff(y, axis=0, prepend=y[:1])
    return np.convolve(np.sum(delta**2, axis=1), np.ones(12), "same")


def render(kern, window, sign):
    return [
        (f, (B @ window) * factor) for (f, B), factor in zip(kern, [1.0, sign * 0.8])
    ]


def pcm(y):
    assert np.max(abs(y)) < 1 - 2**-23
    return np.rint(y * 2**23) / 2**23


def substitute(p, patches, scale):
    y = p.x.copy()
    mask = 1 - signal.windows.tukey(2 * N, 0.35)
    for t in {f for f, Y in patches}:
        k = t - p.first
        y[k - N : k + N] *= mask[:, None]
    for f, X in patches:
        k = f - p.first
        y[k - N : k + N] += scale * X
    for t in {f for f, Y in patches}:
        k = t - p.first
        y[k - N : k + N] = pcm(y[k - N : k + N])
    return y


def redetect(device, patches, scale, day, lo):
    x = substitute(device, patches, scale)
    rows = detect.summarize(x, device.s, day, device.first)
    raw = [
        [f, db, rail, k, *[round(float(u), 10) for u in vec[:3]]]
        for f, db, rail, k, *vec in rows
    ]
    new = b.raw(raw, device.s, device.first)
    new.x = x
    groups = b.outside(new, (lo, lo + 20))
    assert {k: h["members"] for k, h in groups.items()} == {
        k: h["members"] for k, h in device.groups.items()
    }
    new.groups = groups
    return new


def full_check(r, p, q, arms, scale, key):
    lo = int(r["lo"])
    a, z = [
        redetect(dev, patch, scale, r["day"], lo) for dev, patch in zip([p, q], arms)
    ]
    left, right = (a, z) if p.s == "A" else (z, a)
    models = b.fit_groups(left.groups, right.groups)
    if not b.eligible(left.groups, right.groups, models):
        return
    _, hits, _ = b.wrap(a, z, a.groups, z.groups, models, lo, lo + 20, N)
    for h in hits:
        if not h["strict"] or not h["candidate"] or (h["g1"], h["g2"]) != key:
            continue
        row = dict(zip((b.BASE + " " + b.LINK).split(), b.entry(h)))
        if row["verified"] and all(
            abs(row[v] - int(r[v])) <= 48 for v in ("peak", "p1", "p2")
        ):
            return tuple(row[v] for v in ("peak", "p1", "p2"))


def trial(r, w, p, q, key, omitted):
    lo = int(r["lo"])
    peak = int(r["peak"])
    direct = int(int(r["p1"]) > int(r["p2"]))
    marks = b.held(p, p.groups, lo, lo + 20)[key[direct]]
    donors = [
        k
        for k in marks
        if k not in omitted and sum(abs(t - k) < 192 for t in p.frames) == 1
    ]
    assert len(donors) == int(w["donors"])
    model = b.Local(p, p.groups, N)
    k = p.time(peak)
    x0 = first_energy(p.x[k - N : k + N])[N]
    arms = kernels(r, p, q, w)
    tested = full = 0
    for sign in (-1, 1):
        for donor in donors:
            wave = p.x[p.time(donor) + SUPPORT, 2] * signal.windows.tukey(
                len(SUPPORT), 0.4
            )
            y = render(arms[0], wave, sign)
            mix = y[0][1] + y[1][1]
            power = first_energy(mix)
            at = int(np.argmax(power))
            scale = np.sqrt(x0 / power[at])
            if abs(at - N) > 48 or np.max(abs(scale * mix)) >= 1 - 2**-23:
                continue
            local = copy.copy(p)
            local.first = 0
            local.x = pcm(mix * scale)
            local.frames = [at]
            local.at = {at: [at, 0, 0, 0]}
            tested += 1
            _, hits = b.local_scan(model, local, p.groups, 0, 1)
            if not any(h["strict"] and (h["g1"], h["g2"]) == key for h in hits):
                continue
            full += 1
            result = full_check(r, p, q, [y, render(arms[1], wave, sign)], scale, key)
            if result:
                return tested, full, donor, sign, *result
    return tested, full, *(["-"] * 5)


def main(folder):
    inputs.integrity()
    data = catalog.Catalog()
    controls = catalog.read("reflections")
    omitted = {int(r["peak"]) for r in data.events.values() if r["phase"] == "parent"}
    assert len(controls) == len(omitted) == 22
    wins = 0
    loaded = set()
    for w in controls:
        r = data.events[w["id"]]
        index = int(r["file"])
        station = r["station"]
        lo = int(r["lo"])
        row = data.candidates[catalog.ck(dict(r, n="192"))]
        key = tuple(int(row[k]) for k in ("g1", "g2"))
        devices = []
        for s in [station, "A" if station == "B" else "B"]:
            meta = data.meta[index, s]
            path = inputs.file_for(meta, folder, False, None)
            loaded.add(path)
            dev = native.minute(meta, path, int(r["line"]) - index, load=True)
            dev.groups = b.outside(dev, (lo, lo + 20))
            devices.append(dev)
        result = trial(r, w, *devices, key, omitted)
        print(w["id"], *result, flush=True)
        assert list(map(str, result)) == [
            w[k] for k in ("tried", "full", "donor", "sign", "peak", "p1", "p2")
        ]
        wins += result[2] != "-"
    assert wins == 19 and len(loaded) == 18
    print("Passing fitted reflections", wins, "of", len(controls), "contexts")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(Path(sys.argv[1]))
