"""Rebuild all predictions in blocks, sharing only the published T-749 train extraction."""

import csv
from hashlib import sha256
from pathlib import Path
from statistics import median
import sys
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.stats import linregress
import soundfile as sf

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import two_tag_labels as source  # noqa: E402

RATE = 60000


def inputs(folder):
    assert (
        sha256(Path(source.__file__).read_bytes()).hexdigest()
        == "c3382b65a69363acd74ac2813b3f96dbbbb11f895b40df38b62002a71ad8680d"
    )
    for key, seconds, pin in [
        (
            "sw140a_Coda_15",
            45,
            "577804ca0c4f31110a7b09d96b04c82d2824ce3c8c4f02a8b3ed37d246fc6048",
        ),
        (
            "sw140b_Coda_19",
            46.19,
            "9066371a27f38d9aceedba0a9815ae30a6c04ac57f4dcf89d163ae49fe1817c1",
        ),
    ]:
        f = folder / (key + ".flac")
        assert sha256(f.read_bytes()).hexdigest() == pin
        sos = butter(4, [1 / 15, 0.8], "bandpass", output="sos")
        state = np.zeros((len(sos), 2))
        blocks = []
        for chunk in sf.blocks(f, blocksize=65536, dtype="int32"):
            v, state = sosfilt(sos, chunk / 2**31, zi=state)
            blocks.append(v)
        n = round(seconds * RATE)
        yield source.detect(sf.read(f, frames=n)[0], RATE), np.concatenate(blocks), n


def path(x, y):
    lags = y[None, :, :] - x[:, None, :]
    allow = np.all((lags >= 0.0005) & (lags <= 0.3), axis=-1)
    allow[:, (y[:, 0] < x[0, 0]) | (y[:, 0] > x[-1, 0])] = False
    i, j = np.nonzero(allow)
    d = lags[i, j]
    possible = (i[:, None] > i) & (j[:, None] > j)
    possible &= np.max(abs(d[:, None] - d), axis=-1) <= 0.001 + 0.01 * (
        x[i, 0, None] - x[i, 0]
    )
    length = np.ones(len(i), int)
    for k, mask in enumerate(possible):
        if mask.any():
            length[k] += length[mask].max()
    q = length.argmax()
    use = [q]
    while length[q] > 1:
        q = np.flatnonzero(possible[q] & (length == length[q] - 1))[0]
        use.append(q)
    return x[i[use[::-1]]], d[use[::-1]]


def watcher(y, origin, coeff):
    amp = np.sqrt(np.correlate(np.pad(y**2, (11, 0)), np.ones(12) / 12, mode="valid"))
    level = np.array(
        [np.quantile(amp[j : j + RATE], 0.5) for j in range(0, len(y), RATE)]
    )
    events = (
        np.where(
            amp[origin : origin + 80 * RATE]
            >= 8 * np.repeat(level, RATE)[origin - RATE : origin + 79 * RATE]
        )[0]
        + origin
    )
    last = -(10**9)
    feedback = 0
    for t in events:
        if t - last < 15000:
            continue
        last = t
        base = t + coeff.intercept * RATE + coeff.slope * t
        p = round(base + feedback)
        strip = y[p - 540 : p + 540]
        power = np.correlate(strip**2, np.ones(120), mode="valid")[::15]
        change = (int(power.argmax()) - 32) * 15
        if 0 < power.max() and power.max() >= median(power) * 2:
            feedback += min(240, max(-240, change)) / 4
            feedback = max(-3600, min(3600, feedback))
        yield t, base, p, p + 539, feedback


def hitmask(y, centre):
    def db(index):
        wave = y[index - 240 : index + 240]
        return 10 * np.log10(1e-24 + np.dot(wave, wave))

    dbs = [db(centre + i * 600) for i in range(-8, 9)]
    return np.array(
        [s - median(dbs[:j] + dbs[j + 1 :]) >= 3 for j, s in enumerate(dbs)], int
    )


def run(folder, reference):
    (a, x, sa), (b, y, sb) = inputs(folder)
    acc, c = source.match(a, b, 1.190)
    tracks = source.echo_screen(acc, c, a, b)[0]
    u, v = [
        np.array([(acc[k][2], acc[k][3] + acc[k][2]) for k in row])
        for row in sorted(tracks, key=len, reverse=True)[:2]
    ]
    early, lag = path(u, v)
    assert len(early) == 46 and len(path(v, u)[0]) == 21
    left = list(watcher(x, sa, linregress(early[:, 0], lag[:, 0])))
    right = list(watcher(y, sb, linregress(early[:, 1], lag[:, 1])))
    waves = []
    for t, z, p, _, updated in right:
        prev = [
            next((a[4] for a in reversed(left) if a[3] + 71400 + g * RATE < t), 0.0)
            for g in (1, 2)
        ]
        own = waves[-1][-1] if waves else 0
        estimates = [
            round(z),
            p,
            round(z + prev[0]),
            round(z + prev[1]),
            round(z + (prev[0] + own) / 2),
        ]
        waves.append((t, estimates, [hitmask(y, k) for k in estimates], updated))
    with reference.open() as f:
        published = list(csv.reader(f))[1:]
    for (t, positions, m, _), row in zip(waves, published, strict=True):
        assert [t, *positions, *np.array(m)[:, 8]] == list(map(int, row))
    print(
        "matched triggers / predictions / scores",
        len(waves),
        len(waves) * 5,
        len(waves) * 5,
    )
    t = np.array([r[0] for r in waves])
    for col, name in enumerate(("line", "own", "other", "older", "mean")):
        h = np.array([r[2][col] for r in waves])
        first = t < sb + 52 * RATE
        print(
            name,
            "hits and strongest displacement",
            *(
                (int(p[:, 8].sum()), int(np.delete(p.sum(0), 8).max()))
                for p in [h[first], h[~first], h]
            ),
        )
        changes = []
        for j in range(1, len(t) - 1):
            pre = t[j] - t[j - 1]
            post = t[j + 1] - t[j]
            shift = (post - pre) / 2
            if (
                min(pre, post) >= 15000
                and max(pre, post) <= 36000
                and abs(shift) >= 480
            ):
                changes.append(
                    [h[j, 8], hitmask(y, waves[j][1][col] + round(shift))[8]]
                )
        print("actual midpoint eligible", *np.sum(changes, axis=0), len(changes))


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
