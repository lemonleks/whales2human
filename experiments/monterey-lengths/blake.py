"""Can lengths.py measure small whales? Sixty recordings of Blake Escarpment, where ../adeon/length.py measured whales of all sizes with four hydrophones. Here only the first one is used

python3 blake.py [PROCESSES]   fetches 1.3 GB from NOAA's archive and keeps no sound

It needs ../../tools/raven-detector, https://github.com/DenisSergeevitch/whales2human/pull/4598
"""

import pathlib
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
from scipy.signal import sosfiltfilt

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "adeon"), str(HERE.parents[1] / "tools" / "raven-detector")]
import lander  # noqa: E402
import lengths as l  # noqa: E402
import raven_detector as raven  # noqa: E402

FILE = "adeon/audio/ble/adeon_ble_{0}.1-2-3-4.16/audio/{1}.flac"
# the settings of the public tables off Monterey, ../monterey-sizes
FINDS = raven.settings(l.FS, 1400, 4000, 0.008125, 0.0325, 0.0325, window=512, step=26, block=2, hop=0.496)


def one(name):
    """Trains of a recording: do they stand alone, loud clicks, spacing"""
    x = np.rint(lander.load(FILE.format(name.split(".")[0].lower(), name))[0].astype(float) * 2**23)
    t = l.z.ticks([r[0] for r in raven.detect(x, FINDS)])
    if len(t) < 20:
        return []
    runs = l.z.m.trains(t)
    r = l.z.m.table(t, runs)
    alone = l.z.m.good(r) & ~l.z.m.machines(r)
    even = (r[:, 2] >= 20) & (r[:, 5] < 0.05)
    y, out = sosfiltfilt(l.SOS, x), []
    for k in np.flatnonzero(alone | even):
        n, c = l.cepstra(y, 0, t[runs[k]] / l.z.m.TICK)
        out.append((name, bool(alone[k]), n, l.spacing(c) if n >= l.CLICKS else np.nan))
    return out


if __name__ == "__main__":
    known = pd.read_csv(HERE.parent / "adeon" / "length-development.csv")
    known = known[(known.clear == 1) & (known.clicks >= 150)]
    names = known.groupby("recording").size().sample(60, random_state=3).sort_index().index
    with ThreadPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as pool:
        q = pd.DataFrame([r for rows in pool.map(one, names) for r in rows], columns=["recording", "alone", "loud", "spacing"])
    q.round({"spacing": 3}).to_csv(HERE / "blake.csv", index=False)
    k = known[known.recording.isin(names)]
    print(f"{len(names)} recordings with {len(k)} whales of known spacing, {k.spacing.min():.1f} to {k.spacing.max():.1f} ms, middle {k.spacing.median():.1f}")
    for title, x in (("trains that stand alone, as off Monterey", q[q.alone]), ("even trains with company let in", q)):
        s = x[x.spacing.notna()]
        near = [(known.spacing[known.recording == a] - b).abs().min() < 0.15 for a, b in zip(s.recording, s.spacing)]
        print(f"   {title}: {len(x)}, {(x.loud >= l.CLICKS).sum()} with {l.CLICKS} loud clicks, {len(s)} of them with a spacing, {sum(near)} of these within 0.15 ms of a whale known in the recording")
