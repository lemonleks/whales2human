"""Looked at after the count: do the two instruments of late 2016 hear some of the same clicks? They lay 2.4 km apart

python3 two.py WORK            every hour that both mark: fetches both recordings into WORK (100 MB) and shifts one against the other. WORK/two.csv
"""

import hashlib
import sys

import numpy as np
import pandas as pd

import ear
import read
from also import every
from season import HERE

A, B = "3444", "3445"
FROM, TO = "2016-09-24", "2016-12-30"
STEP = 0.002  # seconds


def whole(work, d, hour, file):
    path = work / f"{d}-{file}.DAT"
    if not path.exists():
        path.write_bytes(read.Line().get(f"{read.ROOT}{d}/{hour:%Y%m%d}/raw/{file}.DAT")[0])
    data = path.read_bytes()
    x, begin = read.sound(data, longest=10**6)
    return x - np.median(x), begin, hashlib.md5(data).hexdigest()


def height(x):
    """dB over the noise around, every 2 ms"""
    e, n = ear.loud(x), len(x) // (ear.FS * 2)
    middle = np.median(e[: n * ear.FS * 2].reshape(n, -1), axis=1)
    h = 20 * np.log10(e / np.interp(np.arange(len(x)), (np.arange(n) + 0.5) * ear.FS * 2, middle) + 1e-3)
    k = int(STEP * ear.FS)
    return h[: len(h) // k * k].reshape(-1, k).max(1)


def peaky(h):
    v = np.clip(h - 6, 0, 8)
    return v - v.mean()


def shifts(a, b):
    """r of the two for every shift: b is that much later than a on its own clock"""
    n = 1 << int(np.ceil(np.log2(len(a) + len(b))))
    c = np.fft.irfft(np.fft.rfft(b, n) * np.conj(np.fft.rfft(a, n)), n) / np.sqrt((a @ a) * (b @ b))
    lag = np.arange(n)
    lag[lag > n // 2] -= n
    return lag * STEP, c


def both():
    q = every()
    q = q[(q.day >= FROM) & (q.day <= TO) & (q.mark == 1)]
    a, b = (q[q.deployment == d].set_index("hour").file for d in (A, B))
    return [(h, a[h], b[h]) for h in a.index.intersection(b.index)]


def best(a, b):
    """The shift with the highest r, this r, and the highest r at any shift half a second and more away"""
    lag, c = shifts(a, b)
    j = int(c.argmax())
    return round(float(lag[j]), 3), round(float(c[j]), 3), round(float(c[np.abs(lag - lag[j]) > 0.5].max()), 3)


def match(work):
    """shift_s: so many seconds later stand the clicks of the first in the recording of the second, by their own clocks.
    For chance: the largest r / next_best of the first with the 13 recordings of the second from other hours (wrong_hours), and with the right one turned round in time (reversed)"""
    pairs = both()
    q = [(h, *whole(work, A, h, f), *whole(work, B, h, g)) for h, f, g in pairs]
    if (HERE / "two.csv").exists() and [(r[3], r[6]) for r in q] != list(pd.read_csv(HERE / "two.csv")[["md5_3444", "md5_3445"]].itertuples(index=False, name=None)):
        raise SystemExit("a recording is not the one of two.csv")
    a, b, rows = [peaky(height(r[1])) for r in q], [peaky(height(r[4])) for r in q], []
    for i, r in enumerate(q):
        lag, top, second = best(a[i], b[i])
        wrong = max(x[1] / x[2] for x in (best(a[i], b[j]) for j in range(len(q)) if j != i))
        back = best(a[i], b[i][::-1])
        rows.append(dict(hour=r[0], begin_3444=r[2], begin_3445=r[5], shift_s=lag, r=top, next_best=second, times=round(top / second, 2), wrong_hours=round(wrong, 2), reversed=round(back[1] / back[2], 2), md5_3444=r[3], md5_3445=r[6]))
        print(rows[-1], flush=True)
    pd.DataFrame(rows).to_csv(work / "two.csv", index=False)


if __name__ == "__main__":
    match(read.outside(sys.argv[1]))
