"""Rebuild the selected pressure pairs from both local NOAA files."""

import argparse
import hashlib
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.interpolate import CubicSpline
from scipy.signal import find_peaks

ROOT = Path(__file__).resolve().parent
FS = 16000
FILES = {
    "A": (
        "AMAR384.20191029T220618Z.flac",
        "b61145841925a3e16d2c56fa30e694ab137bae4fa00bb647bb8b45e75aa23691",
    ),
    "B": (
        "AMAR705.20191029T215958Z.flac",
        "fb035ff75fbf4b4346e4f155557e52b9e0e733a2df5b716497ffcd0a39b7e0d4",
    ),
}


class Recording:
    def __init__(self, path, digest):
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, path
        with sf.SoundFile(path) as f:
            assert (f.samplerate, f.subtype, f.channels) == (FS, "PCM_24", 4)
            x = f.read(dtype="int32") >> 8
        self.clipped = ((x == -(2**23)) | (x == 2**23 - 1)).any(axis=1)
        self.dx = np.diff(x, axis=0, prepend=x[:1])
        energy = np.einsum("ij,ij->i", self.dx, self.dx, dtype=np.int64)
        self.e = np.convolve(
            np.pad(energy, (6, 5)), np.ones(12, dtype=np.int64), mode="valid"
        )
        base = np.array(
            [np.median(self.e[j : j + FS : 8]) for j in range(0, len(x), FS)]
        )
        assert np.min(base) > 0
        self.power = self.e / np.repeat(base, FS)[: len(x)]

    def heads(self):
        peaks = find_peaks(self.e)[0]
        peaks = peaks[self.power[peaks] >= 10**1.2]
        blocked = np.zeros(len(self.e), dtype=bool)
        keep = []
        for i in peaks[np.argsort(-self.e[peaks], kind="stable")]:
            if blocked[i]:
                continue
            blocked[max(0, i - 79) : i + 80] = True
            if 128 <= i <= len(self.e) - 128:
                keep.append(i)
        peaks = np.sort(keep)
        return peaks[np.r_[True, np.diff(peaks) > 640]]

    def measure(self, i, centre, refine=False):
        assert 848 <= i <= len(self.e) - 848
        frames = np.arange(-32, 32)
        x = self.dx[i + frames].astype(float)
        x -= x.mean(axis=0)

        def scores(y):
            y = y - y.mean(axis=1, keepdims=True)
            a = (x * x).sum(axis=0)
            b = (y * y).sum(axis=1)
            dot = (x * y).sum(axis=1)
            scale = np.sqrt(a * b)
            den = np.sqrt(a.sum() * b.sum(axis=1))
            return (
                np.divide(dot.sum(axis=1), den, out=np.zeros_like(den), where=den > 0),
                np.divide(dot, scale, out=np.zeros_like(dot), where=scale > 0),
            )

        shifts = centre + np.arange(-8, 9)
        joint, channels = scores(self.dx[i + shifts[:, None] + frames].astype(float))
        j = joint.argmin()
        k = i + shifts[j]
        ok = (
            joint[j] <= -0.65
            and (channels[j] <= -0.5).sum() >= 3
            and self.power[k] >= 10**0.3
            and not self.clipped[i + frames].any()
            and not self.clipped[k + frames].any()
        )
        if not refine:
            return bool(ok)
        grid = np.arange(-256, 256)
        offset = np.arange(-32, 33) / 16
        late = CubicSpline(grid, self.dx[k + grid], axis=0)(frames + offset[:, None])
        values, _ = scores(late)
        m = values.argmin()
        return [
            i,
            int(ok),
            shifts[j],
            joint[j],
            (shifts[j] + offset[m]) / 16,
            values[m],
        ]


def replay(folder):
    files = {site: Recording(folder / name, sha) for site, (name, sha) in FILES.items()}
    for site, r in files.items():
        centre, start = (190, 0) if site == "A" else (178, 329)
        heads = r.heads()
        hits = np.array([r.measure(i, centre) for i in heads])
        reverse = sum(r.measure(i, -centre) for i in heads)
        minute = (heads >= start * FS) & (heads < (start + 60) * FS)
        counts = len(heads), hits.sum(), reverse, minute.sum(), hits[minute].sum()
        n, forward, reverse, total, found = counts
        print(
            f"{site} whole {n} heads, {forward} forward, {reverse} reverse, minute {total} heads, {found} forward"
        )
        assert counts == {"A": (587, 2, 0, 83, 2), "B": (334, 16, 0, 66, 13)}[site]
        if site == "A":
            assert list(heads[hits]) == [132359, 172295]
            assert (sum(heads < 58 * FS), sum(hits[heads < 58 * FS])) == (80, 2)
        if site == "B":
            events = heads[minute & hits]

    a = files["A"]
    rows = []
    for b in events:
        projected = round(b - 329 * FS - 4091.8701423245 - 0.0000225643 * (b - 6840830))
        j = projected - 32 + np.argmax(a.power[projected - 32 : projected + 33])
        rows.append(files["B"].measure(b, 178, True) + a.measure(j, 190, True))
    return np.array(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    data = replay(parser.parse_args().folder)
    saved = np.loadtxt(ROOT / "events.tsv", skiprows=1)
    np.testing.assert_allclose(data, saved, rtol=0, atol=1e-8)
    print("All 26 heads, gates, integer and refined lags and scores reproduced.")
