"""All paths by which the clicks of a whale come in, also those too weak to be heard in a single click. python3 stack.py recordings.json.gz FOUND OUT [PROCESSES]

FOUND/RECORDER/*.npz: what listen.py kept of them. For each followed whale and each minute the sound around every click, from 60 ms before
to 450 ms after it, is cut into frames of 4 ms. For each frame the phases between the four hydrophones are averaged over the clicks, and it is noted how well they fit a sound from the
bearing of the whale at each steepness. No sound is kept."""

import multiprocessing
import os
import pathlib
import sys

import numpy as np
from places import lander, listen, recordings, tables
from scipy import signal

RATE, LONG, HOP = 16000, 64, 16  # samples: frames of 4 ms, one each ms
BEFORE, AFTER = 60, 450  # ms
STEEP = np.arange(-15, 61, 1.5)  # degrees above the horizon
MOST = 150  # clicks of a minute
F = np.fft.rfftfreq(LONG, 1 / RATE)
BAND = (F >= 2000) & (F <= 7000)
PAIRS = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
WINDOW = np.hanning(LONG).astype("f4")


def waves(recorder, up, side):
    """What the phases between the hydrophones are for sound from this side (degrees, as lander.azel counts) at each steepness"""
    a = np.cross(up, [1, 0, 0]) if abs(up[0]) < 0.9 else np.cross(up, [0, 1, 0])
    a /= np.linalg.norm(a)
    b = np.cross(up, a)
    s, h = np.radians(side), np.radians(STEEP)[:, None]
    u = np.cos(h) * (np.cos(s) * a + np.sin(s) * b) + np.sin(h) * up
    r = listen.recorders()[recorder]
    late = np.zeros((len(u), 4))
    late[:, listen.ends(r)] = -u * np.array([float(r[k]) / 100 for k in ("x_cm", "y_cm", "up_cm")]) / lander.C
    return np.stack([np.exp(2j * np.pi * (late[:, j] - late[:, i])[:, None] * F[BAND]) for i, j in PAIRS], 1).astype("c8")  # steepness, pair, frequency


def align(y, clicks):
    """In faint clicks now the first, now the second arrival was taken for the click. So each click is moved by up to 40 ms to where its sound resembles the mean of all most"""
    first, n, reach = np.round(clicks * RATE).astype(int) - LONG // 2, 170, 40
    ok = (first - (60 + reach) * HOP > 0) & (first + (n + reach) * HOP + LONG < y.shape[1])
    first = first[ok]
    if len(first) < 8:
        return clicks[:0]
    at = np.arange(-60 - reach, n - 60 + reach)[:, None] * HOP + np.arange(LONG)
    e = np.array([10 * np.log10((y[:, s + at] ** 2).sum((0, 2)) + 1e-20) for s in first])
    e = np.maximum(e - np.median(e, 1, keepdims=True), 0)
    e = np.minimum(e, np.quantile(e, 0.98, axis=1, keepdims=True))
    move = np.zeros(len(first), int)
    for _ in range(8):
        mean = np.mean([v[reach + m : reach + m + n] for v, m in zip(e, move)], 0)
        mean -= mean.mean()
        fits = np.array(
            [
                [
                    v[reach + m : reach + m + n] @ mean / (np.linalg.norm(v[reach + m : reach + m + n] - v[reach + m : reach + m + n].mean()) + 1e-9)
                    for m in range(-reach, reach + 1)
                ]
                for v in e
            ]
        )
        new = fits.argmax(1) - reach
        new -= int(np.median(new))
        if (new == move).all():
            break
        move = np.clip(new, -reach, reach)
    return (first + LONG // 2 + move * HOP) / RATE


def pile(y, clicks, w):
    """The image: for each ms around the clicks and each steepness how well the phases agree (1 is best), and the loudness (dB over that before the clicks)"""
    first = np.round(clicks * RATE).astype(int) - BEFORE * HOP - LONG // 2
    n = BEFORE + AFTER
    first = first[(first >= 0) & (first + n * HOP + LONG < y.shape[1])]
    if len(first) < 8:
        return None
    total, loud = np.zeros((n, len(PAIRS), BAND.sum()), "c8"), np.zeros(n)
    at = np.arange(n)[:, None] * HOP + np.arange(LONG)
    for s in first:
        z = np.fft.rfft(y[:, s + at] * WINDOW, axis=2)[:, :, BAND]
        for k, (i, j) in enumerate(PAIRS):
            c = z[j] * np.conj(z[i])
            total[:, k] += c / (abs(c) + 1e-20)
        e = (abs(z) ** 2).sum((0, 2))
        loud += np.log10(e / np.median(e[: BEFORE - 40]) + 1e-9)
    image = np.einsum("nkf,hkf->nh", total / len(first), w).real / (len(PAIRS) * BAND.sum())
    return image.astype("f2"), (10 * loud / len(first)).astype("f2"), len(first)


def one(job):
    recorder, name, parts, found, out = job
    target = out / recorder / f"{name}.npz"
    if target.exists():
        return ""
    try:
        with np.load(found / recorder / f"{name}.npz") as z:
            d, seconds = z["d"], len(z["noise"])
        stamp = name.split(".")[1]
        cal, keep = listen.array(recorder, stamp), {}
        whales = tables.alone(listen.whales(d, cal, seconds))
        if whales:
            x, rate = listen.sound(parts)
            assert rate == RATE
            y = signal.sosfiltfilt(lander.SOS, x - x.mean(1, keepdims=True), axis=1).astype("f4")
            rng = np.random.default_rng(int(stamp[:8]))
            for i, (s, g, t) in enumerate(whales):
                side = np.unwrap(lander.azel(g, cal["up"])[0], period=360)
                for m in range(int(max(s[0] - 30, 0) // 60), int((s[-1] + 30) // 60)):
                    c = t[(t >= 60 * m) & (t < 60 * m + 60)]
                    if len(c) < 10:
                        continue
                    c = np.sort(rng.permutation(c)[:MOST])
                    w = waves(recorder, cal["up"], np.interp(60 * m + 30, s, side))
                    c = align(y, c)
                    if len(c) < 8:
                        continue
                    other = np.sort((c + rng.uniform(2, 12, len(c)) * rng.choice([-1, 1], len(c))).clip(0.1, seconds - 1))  # moments that are no clicks
                    for kind, when in (("whale", c), ("chance", other)):
                        got = pile(y, when, w)
                        if got:
                            keep |= {f"{kind}.{i}.{m}": got[0], f"{kind}.{i}.{m}.loud": got[1], f"{kind}.{i}.{m}.clicks": np.array(got[2])}
        part = target.with_suffix(".part.npz")
        np.savez_compressed(part, **keep)
        os.replace(part, target)
        return ""
    except Exception as e:  # noqa: BLE001, written down, the next start tries again
        return f"{recorder} {name} {e!r}"


if __name__ == "__main__":
    take, (found, out) = recordings(sys.argv[1]), map(pathlib.Path, sys.argv[2:4])
    for r in {t[0] for t in take}:
        (out / r).mkdir(parents=True, exist_ok=True)
    with multiprocessing.Pool(int((sys.argv[4:] or [1])[0])) as pool:
        wrong = [e for e in pool.imap_unordered(one, [(*t, found, out) for t in take]) if e]
    print(len(take), "recordings,", len(wrong), "problems", *wrong[:5], sep="\n")
