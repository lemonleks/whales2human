"""T-5356. Reconstruct target-frame decisions from pinned SanctSound prefixes."""

import csv
import hashlib
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
TARGET = np.arange(200, 96000, 400)
PULSE = np.hanning(24) * np.cos(2 * np.pi * 5 * np.arange(24) / 24)


def power(x):
    return (abs(np.fft.rfft(x, axis=-1)[..., 2:9]) ** 2).sum(axis=-1)


def phase_control(x, day):
    z = np.fft.rfft(x)
    rng = np.random.default_rng(int(day.replace("-", "")))
    z[1:-1] = abs(z[1:-1]) * np.exp(1j * rng.uniform(0, 2 * np.pi, z.size - 2))
    return np.fft.irfft(z)


def decisions(frames, p, reference):
    # The five probes are far enough apart that no comparison sees another.
    nearby = np.r_[-40:0, 1:41]
    competitor = p[TARGET[:, None] + nearby].max(axis=1)
    floor = np.median(p[TARGET[:, None] + np.arange(-160, -40)], axis=1)

    def marked(values):
        return (values > competitor) & (values >= floor * 10**0.8)

    existing = marked(p[TARGET])
    for db in (8, 14):
        amplitude = np.sqrt(reference * 10 ** (db / 10) / power(PULSE))
        mixed = power(frames[TARGET] + amplitude * PULSE)
        missed = existing | ~marked(mixed)
        yield db, int(existing.sum()), missed.reshape(48, 5)


def score(folder):
    pins = {
        name: digest
        for digest, name in (s.split() for s in (HERE / "prefix.sha256").read_text().splitlines())
    }
    seen = set()
    with (HERE / "inputs.csv").open() as f, (folder / "misses.csv").open("w") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["site", "date", "arm", "db", "existing", "masks"])
        for row in csv.DictReader(f):
            name, date = row["file"], row["date"]
            file = folder / name
            if hashlib.sha256(file.read_bytes()).hexdigest() != pins[name]:
                raise ValueError(name)
            x, rate = sf.read(file, frames=48 * 48000)
            key = hashlib.sha256(x.tobytes()).digest()
            if rate != 48000 or x.shape != (48 * 48000,) or key in seen:
                raise ValueError(name)
            seen.add(key)
            if np.max(abs(x)) >= 0.999 or bytes(48) in (x != 0).tobytes():
                print(date, "near rail or zero run")
                continue
            recorded = x.reshape(-1, 24)
            control = phase_control(x, date).reshape(-1, 24)
            raw, phase = power(recorded), power(control)
            reference = np.median(raw)
            if reference <= 0 or np.median(phase) <= 0:
                print(date, "zero median")
                continue
            for arm, frames, p in [("real", recorded, raw), ("phase", control, phase)]:
                for db, count, missed in decisions(frames, p, reference):
                    masks = missed @ (1 << np.arange(5))
                    writer.writerow(
                        [
                            name.split("_")[1],
                            date,
                            arm,
                            db,
                            count,
                            "".join(f"{v:02x}" for v in masks),
                        ]
                    )
    print(len(seen), "different decoded excerpts")


if __name__ == "__main__":
    score(Path(sys.argv[1]))
