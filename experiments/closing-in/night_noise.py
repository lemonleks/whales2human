"""It is some 4 dB louder at Blake Escarpment by night. How many of the buzzes heard by day would the rule still find in that noise? After the count of night.py

    python3 night_noise.py FOLDER SOUND [dB]     FOLDER: what hear.py keeps, SOUND: the recordings

Around each buzz of the day noise is added to all four hydrophones, with the spectrum that the sea has there at that moment, until the floor is so many dB higher. Then the beam at the whale is formed
again and the rule of way.py looks for the buzz"""

import multiprocessing
import pathlib
import sys

import numpy as np
import soundfile

import night
from far import table

del sys.modules["far"]  # the programs below need the far.py of ../adeon

import buzz_sides  # noqa: E402
import hear  # noqa: E402
import way  # noqa: E402

FS, AROUND, NEAR = 16000, 30, 3  # s of sound to each side, s from the old start to the new one


def louder(x, db, rng):
    """x and Gaussian noise of its own spectrum. The middle over short windows, so that clicks do not count"""
    if not db:
        return x
    size = 1024
    frames = np.lib.stride_tricks.sliding_window_view(x, size, axis=1)[:, ::size // 2] * np.hanning(size)
    power = np.median(np.abs(np.fft.rfft(frames, axis=2)) ** 2, axis=1) / np.log(2) / np.sum(np.hanning(size) ** 2)
    f, wide = np.fft.rfftfreq(x.shape[1], 1 / FS), np.fft.rfftfreq(size, 1 / FS)
    noise = np.fft.rfft(rng.standard_normal(x.shape), axis=1)
    noise *= np.sqrt([np.interp(f, wide, p) for p in power])
    return x + np.sqrt(10 ** (db / 10) - 1) * np.fft.irfft(noise, x.shape[1], axis=1)


def one(job):
    r, folder, sound, levels = job
    rec, stamp, second, bearing = r["buzz"].split("_")
    second, lasts = float(second), float(r["lasts_s"] or 2)
    cal = buzz_sides.listen.array(rec, stamp)
    with np.load(next((pathlib.Path(folder) / rec).glob(f"*.{stamp}.npz"))) as z:
        where, clicks = z["where"], z["clicks"]
    whale = next(k for k in np.unique(where[:, 0]) if buzz_sides.bearing({"where": where}, k, cal) == f"{float(bearing):.1f}")
    first = max(second - AROUND, 0)
    x = soundfile.read(pathlib.Path(sound) / r["recording"].rsplit("/", 1)[1], start=int(first * FS), frames=int((second - first + lasts + AROUND) * FS), always_2d=True, dtype="float32")[0].T
    way_there = where[where[:, 0] == whale].copy()
    way_there[:, 1] -= first
    usual = clicks[clicks[:, 0] == whale, 1] - first
    usual = usual[(usual > 0) & (usual < x.shape[1] / FS)]
    out, rng = [], np.random.default_rng(int(second * 100))
    for db in levels:
        y = louder(x, db, rng).astype("f4")
        got = hear.beams(y, [(0, y.shape[1] / FS, hear.along(way_there))], cal)[0]
        heard = np.c_[np.zeros(len(got)), got].astype("f4")
        t, _, floor = way.beam({"heard": heard}, 0, usual)
        out.append((any(abs(t[i] - (second - first)) < NEAR for i, _ in way.buzzes(t)), float(np.median(got[:, 2])) if len(got) else np.nan))
    return out


def main(folder, sound, *levels):
    levels = [0, *(float(v) for v in levels or (2, 4, 6))]
    d = night.load()
    dark = {(r, s): bool(v) for r, s, v in zip(d["recorder"], d["recording"], d["night"])}
    rows = [r for r in table(night.HERE / "buzzes.csv") if r["both_say_buzz"] == "yes" and dark.get(tuple(r["buzz"].split("_")[:2])) is False]
    with multiprocessing.Pool(6) as pool:
        got = np.array(pool.map(one, [(r, folder, sound, levels) for r in rows]), float)
    print(f"{len(rows)} buzzes for both readers in recordings of the day")
    base = got[:, 0, 0] > 0
    for k, db in enumerate(levels):
        print(f"   {db:g} dB of noise added: the floor of the beam rises by {np.nanmedian(got[:, k, 1] - got[:, 0, 1]):.1f} dB, the rule still finds {got[:, k, 0].sum():.0f}, {got[base, k, 0].mean():.0%} of the {base.sum()} that it finds in this short piece of sound without")


if __name__ == "__main__":
    main(*sys.argv[1:])
