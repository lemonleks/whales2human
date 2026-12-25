"""Standalone ADEON check. Run with panel path and 'select', then 'measure'."""

import csv
import hashlib
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from numpy.lib.stride_tricks import sliding_window_view as windows
from scipy.signal import butter, find_peaks, sosfiltfilt

FS, K = 16000, 16 / 3
BP = butter(4, [2000, 7400], "bandpass", fs=FS, output="sos")
LIMIT = np.cos(np.deg2rad(5))
PANEL = Path(sys.argv[1])
CHOICES = Path("verify.csv")
PIN = Path("verify.sha256")


def digest(path):
    with path.open("rb") as raw:
        return hashlib.file_digest(raw, "sha256").hexdigest()


def load(r):
    path = PANEL / r["file"]
    assert path.stat().st_size == int(r["size"]) and digest(path) == r["sha256"]
    audio, rate = sf.read(path, dtype="float64")
    assert rate == FS and audio.shape[1] == 4
    return audio.T, sosfiltfilt(BP, audio[:, 2])


def lead(corner, channel, peaks):
    """Return signed fractional lead and quality using local normalized correlations."""
    ref = windows(corner, 48)[peaks - 16]
    side = windows(sosfiltfilt(BP, channel), 64)[peaks - 24]
    stack = windows(side, 48, axis=1)
    dot = np.einsum("ik,ijk->ij", ref, stack)
    den = np.sqrt(
        np.einsum("ik,ik->i", ref, ref)[:, None]
        * np.einsum("ijk,ijk->ij", stack, stack)
    )
    scores = np.divide(dot, den, out=np.zeros_like(dot), where=den > 0)
    which = scores.argmax(axis=1)
    valid = (scores.max(axis=1) >= 0.65) & (abs(which - 8) <= 6)
    left, top, right = np.take_along_axis(
        scores, np.clip(which[:, None] + [-1, 0, 1], 0, 16), axis=1
    ).T
    curvature = 2 * (2 * top - left - right)
    offset = np.divide(
        right - left,
        curvature,
        out=np.zeros_like(top),
        where=(which > 0) & (which < 16) & (curvature != 0),
    )
    return 8 - which - offset.clip(-0.5, 0.5), valid


def links(t, coordinates):
    heads = coordinates / np.linalg.norm(coordinates, axis=1)[:, None]
    lo = np.searchsorted(t, t + 480)
    hi = np.searchsorted(t, t + 7201)
    a = np.repeat(np.arange(t.size), hi - lo)
    b = np.arange(a.size) - np.repeat((hi - lo).cumsum() - hi, hi - lo)
    keep = np.einsum("ij,ij->i", heads[a], heads[b]) >= LIMIT
    a, b = a[keep], b[keep]
    x, gaps = t[a], t[b] - t[a]
    candidates = []
    for i, (start, end, p, q) in enumerate(
        zip(a, b, np.searchsorted(x, x - 80000), np.searchsorted(x, x + 80001))
    ):
        other = np.arange(p, q)
        close = other[250 * abs(gaps[p:q] - gaps[i]) <= 4000 + abs(x[p:q] - x[i])]
        c, d = a[close], b[close]
        valid = (c != start) & (c != end) & (d != start) & (d != end)
        support = np.unique(c[valid & (heads[c] @ heads[start] >= LIMIT)]).size
        if support >= 4:
            candidates.append((-support, start, end))
    used, chosen = set(), []
    for neg, start, end in sorted(candidates):
        if start not in used and end not in used:
            used.update((start, end))
            chosen.append((start, end, -neg))
    return np.array(sorted(chosen), dtype=int).reshape(-1, 3).T, len(a), len(candidates)


def predict(r):
    audio, corner = load(r)
    absolute = abs(corner)
    peaks = find_peaks(absolute, distance=320)[0]
    baseline = np.array(
        [np.median(absolute[j : j + FS]) for j in range(0, len(corner), FS)]
    )
    strong = (absolute[peaks] >= 12 * baseline[peaks // FS]) & (absolute[peaks] > 0)
    peaks = peaks[strong & (peaks >= 80) & (peaks + 80 < len(corner))]
    arm2, ok1 = lead(corner, audio[1], peaks)
    arm4, ok2 = lead(corner, audio[3], peaks)
    h = np.hypot(arm2, arm4) / K
    valid = ok1 & ok2 & (h >= 0.20) & (h <= 1.08)
    xy, t = np.column_stack([arm2, arm4])[valid], peaks[valid]
    (i, j, _), _, _ = links(t, xy)
    x, y = xy[i], xy[j]
    early, good = lead(corner, audio[0], t[i])
    d = 750 * (t[j] - t[i]) / FS / int(r["depth"])
    u = np.clip(early / K, -1, 1)
    ok = good & (abs(early / K) <= 1.05)
    possible = ok & (d + u > 0)
    den = 1 + d * d + 2 * d * u
    target = x * ((1 - d * d) / den)[:, None]
    D = K * 2 * d * (1 - u * u) / den

    def norm(z):
        return np.linalg.norm(z, axis=1)

    separate = possible & (D >= 0.5) & (norm(target - x) >= 0.5)
    A, B = norm(y - target), norm(y - x)
    mirror = separate & (A <= 0.5) & (B - A >= 0.25)
    stable = separate & (B <= 0.5) & (A - B >= 0.25)
    geometry = np.sqrt(np.maximum(0.0, K**2 - norm(y) ** 2)) - early
    chosen = np.flatnonzero(mirror | stable)
    for p in chosen:
        yield (t[i[p]], t[j[p]], int(mirror[p]), early[p], D[p], geometry[p])


def check(r, links):
    if not links:
        print(r["file"], 0, 0, "nan nan", 0, 0, "nan nan", 0, 0, 0, 0)
        return
    raw, corner = load(r)
    _, late, label, early, D, G = np.array(links).T
    lead2, ok = lead(corner, raw[0], late.astype(int))
    mirror = label[ok].astype(bool)
    z, d, g = (lead2 - early)[ok], D[ok], G[ok]
    a, b = abs(z - d), abs(z)
    win_m, win_s = b - a > 1e-12, a - b > 1e-12

    def wins(flag):
        return np.where(flag, win_m, win_s).sum()

    def detail(group, win, error, other):
        if not any(group):
            return 0, 0, np.nan, np.nan
        return (
            group.sum(),
            win[group].sum(),
            np.median(error[group]),
            np.median(other[group]),
        )

    reflect = detail(mirror, win_m, a, b)
    stable = detail(~mirror, win_s, b, a)
    offsets = 1 + np.arange(999) % max(1, len(mirror) - 1)
    rotation = np.median([wins(np.roll(mirror, k)) for k in offsets])
    geometry = abs(g - d) < abs(g)
    print(
        r["file"],
        *reflect,
        *stable,
        wins(mirror),
        max(win_m.sum(), win_s.sum()),
        rotation,
        wins(geometry),
    )


with open("dates.csv") as f:
    files = list(csv.DictReader(f))
assert (
    digest(Path("dates.csv"))
    == "9851ebb002f5e15a83700821bbcc1ffd379266d9eafbe3d244589f50f39a53a6"
)
if sys.argv[2] == "select":
    with CHOICES.open("x") as out:
        table = csv.writer(out)
        for record in files:
            table.writerows((record["file"], *p) for p in predict(record))
    with PIN.open("x") as out:
        print(digest(CHOICES), CHOICES, sep="  ", file=out)
elif sys.argv[2] == "measure":
    assert PIN.read_text().split()[0] == digest(CHOICES)
    points = {row["file"]: [] for row in files}
    with CHOICES.open() as f:
        for name, *fields in csv.reader(f):
            points[name].append(tuple(map(float, fields)))
    print("file M winM MAE_M zero S winS MAE_S mirror chosen best rotation geometry")
    for record in files:
        check(record, points[record["file"]])
