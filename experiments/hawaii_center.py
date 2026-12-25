"""Check two withheld channels. From a local directory of original NOAA S08 FLACs."""

from argparse import ArgumentParser
from base64 import b64encode
from collections import Counter
import csv
from hashlib import md5, sha256
from io import StringIO
import json
from math import ceil
from pathlib import Path

import numpy as np
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfilt
import soundfile as sf

FS = 100000
PIN = "6bd28e0c4145907f6163c91b9d7feb9a19e911961266f91c201809d96b1e86ce"
FILTER = butter(3, [3000, 20000], btype="bandpass", fs=FS, output="sos").astype("f4")


def manifest():
    x = Path(__file__).with_name("hawaii-center.tsv").read_bytes()
    if sha256(x).hexdigest() != PIN:
        raise ValueError("Wrong file selection")
    rows = list(csv.DictReader(StringIO(x.decode()), delimiter="\t"))
    assert len({r["filename"] for r in rows}) == len(rows) == 22
    return rows


def check(path, row):
    if path.stat().st_size != int(row["bytes"]):
        raise ValueError("Length mismatch")
    m = md5()
    s = sha256()
    with path.open("rb") as f:
        for part in iter(lambda: f.read(1 << 20), b""):
            m.update(part)
            s.update(part)
    if b64encode(m.digest()).decode() != row["md5_b64"]:
        raise ValueError("File digest mismatch")
    return s.hexdigest()


def read(path):
    x = np.empty((6, 60 * FS), dtype="f4")
    with sf.SoundFile(path) as f:
        if (f.channels, f.samplerate, f.subtype, len(f)) != (6, 500000, "PCM_16", 30000000):
            raise ValueError("Unsupported format, abstain")
        for i in range(60):
            a = f.read(5 * FS, dtype="int16")
            for j in range(6):
                x[j, i * FS : (i + 1) * FS] = a[:, j].reshape(-1, 5).mean(axis=1)
    return x


def prepare(x):
    y = sosfilt(FILTER, x)
    e = np.sqrt(np.maximum(0.0, uniform_filter1d(y * y, 20)))
    noise = np.maximum(1e-3, np.median(e.reshape(-1, FS)[:, :-10:20], axis=1))
    return y, e, noise


def match(a, b, t, width, shift=0):
    # Uncentered normalized correlation. Test the sign only as a diagnostic.
    x = a[0][t - 25 : t + 55].astype(float)
    s = t + shift
    y = b[0][s - 25 - width : s + 55 + width].astype(float)
    assert len(x) == 80 and len(y) == 80 + 2 * width
    energy = np.cumsum(np.r_[0.0, y * y])
    r = np.correlate(y, x, "valid") / np.sqrt(np.maximum(1e-20, (x @ x) * (energy[80:] - energy[:-80])))
    i = int(abs(r).argmax())
    lag = i - width
    at = s + lag
    margin = abs(r[i]) - max(abs(r[abs(np.arange(len(r)) - i) > 10]))
    level = b[1][at - 15 : at + 16].max() / b[2][at // FS - 1]
    if abs(r[i]) < 0.60 or margin < 0.08 or level < 3:
        return None
    return lag, float(r[i])


def anchors(w, d):
    e = w[1][1]
    peaks = np.flatnonzero((e == maximum_filter1d(e, 201)) & (e > 0))
    by_bin = {}
    counts = Counter()
    for t in map(int, peaks):
        if not FS + 10000 <= t < 60 * FS - 10000 or e[t] < 4 * w[1][2][t // FS - 1]:
            continue
        counts["candidate"] += 1
        delays = []
        for j in (2, 4, 6):
            hit = match(w[1], w[j], t, ceil(d[j] * FS / 1400) + 12)
            if hit is None:
                break
            delays.append(hit[0])
        if len(delays) < 3:
            counts["no_match"] += 1
            continue
        m, long_lag, k = delays
        b = k - long_lag
        if not (
            25 <= abs(m) <= 85
            and 50 <= abs(b) <= 156
            and m * long_lag > 0
            and m * b > 0
            and abs(m - b * d[2] / (d[6] - d[4])) <= 12
            and abs(m - long_lag * d[2] / d[4]) <= 20
        ):
            counts["geometry"] += 1
            continue
        cell = t // 25000
        if cell in by_bin:
            counts["same_bin"] += 1
            if e[by_bin[cell][0]] >= e[t]:
                continue
        by_bin[cell] = (t, m, long_lag, b)
    counts["issued"] = len(by_bin)
    assert counts["candidate"] == sum(counts.values()) - counts["candidate"]
    return counts, list(by_bin.values())


def classify(hit, pred):
    if hit is None:
        return "unknown"
    if abs(hit[0]) <= 8:
        return "zero"
    if abs(hit[0] - pred) <= 8:
        return "line"
    return "other"


def assess(w, issues, d):
    cnt = Counter()
    calls = []
    for t, m, long_lag, b in issues:
        r3 = match(w[2], w[3], t + m, 180)
        r5 = match(w[4], w[5], t + long_lag, 180)
        p3 = m * (d[3] - d[2]) / d[2]
        p5 = b * (d[5] - d[4]) / (d[6] - d[4])
        a = classify(r3, p3)
        q = classify(r5, p5)
        cnt[a] += 1
        cnt["positive_direction"] += int(m > 0)
        cnt["phone5_" + q] += 1
        cnt["both_line"] += int((a, q) == ("line", "line"))
        cnt["zero_and_line"] += int((a, q) == ("zero", "line"))
        for v in (-5000, 5000):
            shift3 = match(w[2], w[3], t + m, 180, v)
            shift5 = match(w[4], w[5], t + long_lag, 180, v)
            cnt[f"shift3_{v}"] += int(classify(shift3, p3) in ("line", "zero"))
            cnt[f"shift5_{v}"] += int(classify(shift5, p5) in ("line", "zero"))
        calls.append([t, m, long_lag, b, p3, p5, r3, r5, a, q])
    return cnt, calls


def measure(raw, row, details=False):
    d = {j: float(row[f"h{j}"]) for j in range(2, 7)}
    # FLAC is interleaved. Only these four columns can enter the selection.
    channels = {j: prepare(raw[j - 1]) for j in (1, 2, 4, 6)}
    counts, issues = anchors(channels, d)
    for j in (3, 5):
        channels[j] = prepare(raw[j - 1])
    tally, calls = assess(channels, issues, d)
    ans = dict(
        file=row["filename"], day=row["filename"][5:13], group=row["group"], flow=counts, score=tally
    )
    if details:
        ans["calls"] = calls
    return ans


def summary(files):
    days = {}
    for group in sorted({f["group"] for f in files}):
        part = [f for f in files if f["group"] == group]
        for date in sorted({f["day"] for f in part}):
            counts = Counter()
            for f in part:
                if f["day"] == date:
                    counts.update(f["score"])
                    counts.update(f["flow"])
            assert counts["issued"] == sum(counts[k] for k in ("zero", "line", "other", "unknown"))
            days[group, date] = counts
            print(group, date, json.dumps(counts, sort_keys=True))
    return days


def run(folder, groups, details):
    rows = [r for r in manifest() if r["group"] in groups]
    for r in rows:
        path = folder / r["filename"]
        digest = check(path, r)
        yield dict(measure(read(path), r, details), sha256=digest)


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("groups", nargs="+")
    ap.add_argument("--details", type=Path)
    a = ap.parse_args()
    values = list(run(a.folder, a.groups, bool(a.details)))
    if a.details:
        with a.details.open("x") as f:
            json.dump(values, f)
    summary(values)
