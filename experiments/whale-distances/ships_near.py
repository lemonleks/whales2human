"""A test with ships, whose places are known (AIS). Their noise too comes in by several paths. The four hydrophones let one look at the ship with one beam, and at the same time with
beams that go steeply up on the same side and let nothing through from the ship itself. What both hear, one later than the other, came by way of floor and surface.
python3 ships_near.py PASSES.json OUT [PROCESSES]. Kept for every ten seconds: how much more than by chance the two beams share, for each delay (ms) and steepness. No sound"""

import json
import multiprocessing
import os
import pathlib
import sys

import numpy as np
from places import listen, ships
from scipy import fft

RATE, LAGS, EVERY = 16000, 460, 10
STEEP = np.arange(6, 58, 3.0)
SHORT, WHOLE, COARSE = 2048, 10000, 512  # samples. WHOLE holds SHORT and all delays


def steer(recorder, up, side, high, f):
    """Phase at each hydrophone of a wave from this side and height (degrees)"""
    x = np.array([1.0, 0, 0]) - up[0] * up
    x /= np.linalg.norm(x)
    y = np.cross(up, x)
    s, h = np.radians(side), np.radians(np.atleast_1d(high))[:, None]
    u = np.cos(h) * (np.cos(s) * x + np.sin(s) * y) + np.sin(h) * up
    r = listen.recorders()[recorder]
    late = np.zeros((len(u), 4))
    late[:, listen.ends(r)] = -u * np.array([float(r[k]) / 100 for k in ("x_cm", "y_cm", "up_cm")]) / 1495.0
    return np.exp(-2j * np.pi * late[:, :, None] * f)


def image(x, recorder, up, side, high, band):
    need = LAGS * RATE // 1000
    x = x / np.sqrt((x**2).mean(1, keepdims=True))
    fc = np.fft.rfftfreq(COARSE, 1 / RATE)
    at = np.arange(0, x.shape[1] - COARSE, COARSE // 2)[:, None] + np.arange(COARSE)
    X = np.fft.rfft(x[:, at] * np.hanning(COARSE), axis=2)
    X = X[:, np.argsort(abs(X).sum((0, 2)))[: int(0.9 * len(at))]]
    C = np.einsum("iwf,jwf->fij", X, X.conj()) / X.shape[1]
    C = C / np.trace(C, axis1=1, axis2=2)[:, None, None].real * 4 + 0.003 * np.eye(4)
    v = steer(recorder, up, side, STEEP, fc)
    w = np.einsum("fij,bjf->bif", np.linalg.inv(C), v)
    w /= np.einsum("bif,bif->bf", v.conj(), w)[:, None]
    f = np.fft.rfftfreq(WHOLE, 1 / RATE)
    ok = np.flatnonzero((f >= band[0]) & (f <= band[1]))
    at = np.arange(0, x.shape[1] - SHORT - need, SHORT)
    A = fft.rfft((np.stack([x[:, i : i + SHORT] for i in at]) * np.hanning(SHORT)).astype("f4"), WHOLE, axis=2)[:, :, ok]
    B = fft.rfft(np.stack([x[:, i : i + SHORT + need] for i in at]).astype("f4"), WHOLE, axis=2)[:, :, ok]
    even = lambda y: y / (np.sqrt(np.convolve((abs(y) ** 2).mean(0), np.ones(183) / 183, "same")) + 1e-9)
    a = even(np.einsum("whf,hf->wf", A, steer(recorder, up, side, high, f[ok])[0].conj())).conj().astype("c8")
    out = np.zeros((LAGS, len(STEEP)))
    for b in range(len(STEEP)):
        look = np.stack([np.interp(f[ok], fc, w[b, h].real) + 1j * np.interp(f[ok], fc, w[b, h].imag) for h in range(4)])
        z = np.zeros((len(at), WHOLE), "c8")
        z[:, ok] = a * even(np.einsum("whf,hf->wf", B, look.conj().astype("c8")))
        e = (abs(fft.ifft(z, axis=1)[:, :need]) ** 2).reshape(len(at), LAGS, -1).mean(2)
        e /= np.median(e[:, 20:], 1, keepdims=True)
        out[:, b] = np.sort(e, 0)[: int(0.9 * len(e))].mean(0)  # without the loudest tenth: single clicks
    return out / np.median(out[20:], 0) - 1


def one(job):
    p, out = job
    target = out / f"{p['recorder']}.{p['recording']}.npz"
    if target.exists():
        return ""
    try:
        x, rate = listen.sound([tuple(q) for q in p["files"]])
        assert rate == RATE
        x = x - x.mean(1, keepdims=True)
        up, pick = listen.array(p["recorder"], p["recording"])["up"], []
        whence = np.array(ships.whence(x.astype("f4"), rate, p["recorder"]))
        sides, highs = ships.angles(whence[:, 1:4], up)
        when = np.arange(0, x.shape[1] / RATE - EVERY - 1.6, EVERY)
        images = {"low": [], "high": []}
        for s in when:
            k = np.flatnonzero(abs(whence[:, 0] - s - EVERY / 2) <= EVERY / 2)
            k = k[whence[k, 4].argmax()]
            y = x[:, int(s * RATE) : int((s + EVERY + 1) * RATE)].astype("f8")
            pick.append((s + EVERY / 2, sides[k], highs[k], whence[k, 4]))
            for name, band in (("low", (400, 2500)), ("high", (2000, 7000))):
                images[name].append(image(y, p["recorder"], up, sides[k], min(max(highs[k], 0), 40), band).astype("f2"))
        part = target.with_suffix(".part.npz")
        np.savez_compressed(part, whence=whence, sides=sides, highs=highs, pick=np.array(pick), low=np.array(images["low"]), high=np.array(images["high"]))
        os.replace(part, target)
        return ""
    except Exception as e:  # noqa: BLE001, written down, the next start tries again
        return f"{p['recorder']} {p['recording']} {e!r}"


if __name__ == "__main__":
    take, out = json.loads(pathlib.Path(sys.argv[1]).read_text()), pathlib.Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    with multiprocessing.Pool(int((sys.argv[3:] or [1])[0]), maxtasksperchild=8) as pool:
        wrong = []
        for i, e in enumerate(pool.imap_unordered(one, [(p, out) for p in take])):
            wrong += [e] if e else []
            if i % 10 == 9:
                print(i + 1, "of", len(take), len(wrong), "problems", flush=True)
    print(len(take), "passes,", len(wrong), "problems", *wrong[:5], sep="\n")
