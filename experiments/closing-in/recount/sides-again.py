"""Check Gulf buzz directions by fitting six arrival delays, without steering the sound.

    python3 adviser-sides.py GULF-BUZZES.csv SOUND_FOLDER OUT.csv

Use the table in experiments/closing-in and the original four-channel files named
in it (numpy, soundfile). Click selection is shared, not an independent search:
look.csv identifies the beam, way.beam supplies times and levels. Reuse hear.py
outputs in SOUND_FOLDER/../all/RECORDER, or rebuild missing ones temporarily
from the local audio with hear.py (also needs scipy and numba). No downloads.
Only after fitting do we compare with late1_us ... late4_us. Blank angles mean
abstention. Azimuth is clockwise from geographic north; array_deg is local.
"""

import csv
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
import soundfile

FS, SPEED = 16000, 1500
I, J = np.triu_indices(4, 1)
FREQ = np.fft.rfftfreq(128, 1 / FS)
LAGS = np.arange(-9 * 16, 9 * 16 + 1)  # sixteenth samples
# Ships, T-3158: sign and offset for these array frames (../pace-and-size/sides.py).
COMPASS = {"AEON4-504": (1, -12.9), "AEON4JOB-929": (1, 9.4), "AEON2-507": (1, 95.7),
           "AE22023-705": (1, -86.9), "2024": (-1, -127.1)}


def rows(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def geometry(site):
    """Hydrophone positions in metres relative to the corner, and local vertical."""
    corner = int(site["corner"]) - 1
    arms = [i for i in (1, 2, 3) if i != corner]
    if site.get("swapped") == "yes":
        arms.reverse()
    xyz = np.zeros((4, 3))
    xyz[arms + [0]] = np.diag([float(site[k]) / 100 for k in ("x_cm", "y_cm", "up_cm")])
    lean, toward = np.radians([float(site[k]) for k in ("lean", "toward")])
    up = np.array([np.sin(lean) * np.cos(toward), np.sin(lean) * np.sin(toward), np.cos(lean)])
    return xyz[J] - xyz[I], up


def local(v, up):
    y = np.cross(up, [1, 0, 0])
    y /= np.linalg.norm(y)
    return np.degrees(np.arctan2(v @ y, v @ np.cross(y, up)))


def angle(a, b):
    return float(np.degrees(np.arccos(np.clip(a @ b, -1, 1))))


def times(row, key, z, up, beam):
    where, clicks = z["where"], z["clicks"]
    for k, (whale, side, *_) in enumerate(z["aims"]):
        if side:
            continue
        g = where[where[:, 0] == whale, 2:]
        bearing = np.unwrap(local(g, up), period=360).mean()
        if abs((bearing - float(key["bearing"]) + 180) % 360 - 180) < .051:
            t, v, _ = beam(z, k, clicks[clicks[:, 0] == whale, 1])
            start = float(key["second"])
            i = np.argmin(abs(t - start))
            j = i + int(row["clicks"])
            if abs(t[i] - start) > .006 or abs(t[j - 1] - t[i] - float(row["lasts_s"])) > .051:
                raise ValueError(f"Click list differs at picture {row['picture']}")
            t, v = t[i:j], v[i:j]
            middle = np.median(v)
            return t[(t > t[0] + .1) & (v >= middle - 4) & (v < middle + 5)]
    raise ValueError(f"Beam missing for picture {row['picture']}")


def spectra(file, t):
    """Same unshifted 4 ms Hann window on all channels. Unit energy per click and channel."""
    centres = np.rint(t * FS).astype(int)
    with soundfile.SoundFile(file) as sound:
        if sound.samplerate != FS or sound.channels != 4:
            raise ValueError(f"Expected four channels at 16 kHz: {file.name}")
        centres = centres[(centres > 32) & (centres < len(sound) - 32)]
        if len(centres) < 6:
            return None
        first = centres[0] - 32
        sound.seek(first)
        x = sound.read(centres[-1] + 32 - first, dtype="float32")
    windows = x[(centres - first)[:, None] + np.arange(-32, 32)].transpose(0, 2, 1)
    y = np.fft.rfft(windows * np.hanning(64), n=128)
    y[..., (FREQ < 2200) | (FREQ > 7500)] = 0
    y /= np.sqrt((abs(y) ** 2).sum(axis=2, keepdims=True) + 1e-20)
    return y[:, J] * y[:, I].conj()


def measure(row, file, t, pairs, up):
    cross = spectra(file, t)
    if cross is None:
        return [row["picture"], "no", len(t), *([""] * 7)]
    inverse = np.linalg.pinv(pairs)

    def fit(c):
        corr = np.fft.irfft(c.mean(axis=0), n=128 * 16)
        delay = LAGS[corr[:, LAGS].argmax(axis=1)] / 16
        projected = inverse @ delay
        residual = np.sqrt(np.mean((delay - pairs @ projected) ** 2))
        v = -projected * SPEED / FS
        norm = np.linalg.norm(v)
        return v / norm if norm else np.full(3, np.nan), norm, residual

    v, norm, residual = fit(cross)
    split = angle(fit(cross[::2])[0], fit(cross[1::2])[0])
    ok = .85 < norm < 1.15 and residual < .3 and split <= 3
    result = [row["picture"], "yes" if ok else "no", len(cross), f"{norm:.5f}", f"{residual:.5f}", f"{split:.4f}"]
    if not ok:
        return result + [""] * 4
    late = np.array([float(row[f"late{k}_us"]) for k in range(1, 5)])
    reference = -inverse @ (late[J] - late[I])
    error = angle(v, reference / np.linalg.norm(reference))
    bearing = local(v, up)
    sign, offset = COMPASS[row["recorder"]]
    azimuth = (sign * bearing + offset) % 360
    elevation = np.degrees(np.arcsin(np.clip(v @ up, -1, 1)))
    return result + [f"{v:.4f}" for v in (bearing, azimuth, elevation, error)]


def main(table, sound, output):
    folder = table.resolve().parent
    sys.path.insert(0, str(folder))
    from way import beam

    sites = {r["recorder"]: r for name in ("whale-minutes", "pace-and-size")
             for r in rows(folder.parent / name / "recorders.csv")}
    lookup = {r["number"]: r for r in rows(folder / "look.csv")}
    results = []
    with TemporaryDirectory() as tmp:
        for row in rows(table):
            rec = row["recorder"]
            file = sound / Path(row["recording"]).name
            if not file.is_file():
                raise FileNotFoundError(file)
            path = sound.parent / "all" / rec / (file.stem + ".npz")
            if not path.exists():
                import hear
                problem = hear.one((rec, file.stem, [str(file)], tmp))
                if problem:
                    raise RuntimeError(problem)
                path = Path(tmp) / rec / (file.stem + ".npz")
            pairs, up = geometry(sites[rec])
            with np.load(path) as z:
                t = times(row, lookup[row["picture"]], z, up, beam)
            results.append(measure(row, file, t, pairs, up))
    with output.open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow("picture pass clicks norm residual_samples odd_even_deg array_deg azimuth_deg elevation_deg angle_to_table_deg".split())
        writer.writerows(results)
    errors = [float(r[-1]) for r in results if r[1] == "yes"]
    print(f"{len(errors)} of {len(results)} pass; largest angle to the table: {max(errors, default=float('nan')):.4f} degrees")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*map(Path, sys.argv[1:]))
