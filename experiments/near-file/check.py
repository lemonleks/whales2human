"""Test exact reuse, then audit mark and group timing on the known excerpt."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import argparse
import runpy

import numpy as np
from scipy.optimize import linear_sum_assignment
import soundfile as sf
import xlrd


NEAR = "04e75c4331cd52ff1dc3bf1b1ea9f1b675256dcac246c95d89f0b04cb4209636"
SHEET = "a72d80f5bac98c06c2448113b9089054c76db4dd2186da975b06e4679fd272ea"
OLD = "9b28e3adcfe8d65d3ea4dfb6bef6206ec2adfe91d2db0a929be078f579ffa6f8"
PINS = {
    "may-audio.sha256": "79b905ad4ea01a7eb9f2bc1d3777592b3ef12242848f2f08089458058c8f8a86",
    "sensor-shape.sha256": "bf967176bb164c1a0a5417f8783483c2d13f7b7dca2a13dedde3c06201a6baac",
}
RATE = 60_000
SHIFT = (0, -50, 50)


def require(value, reason):
    if not value:
        raise ValueError(reason)


def checked(path, expected, text=False):
    data = path.read_bytes()
    if text:
        data = data.replace(b"\r\n", b"\n")
    require(sha256(data).hexdigest() == expected, "Check input " + path.name)
    return path


def decode(path, expected):
    with sf.SoundFile(checked(path, expected)) as h:
        require((h.format, h.subtype, h.channels, h.samplerate) ==
                ("FLAC", "PCM_16", 1, RATE), "Expected mono PCM16 at 60 kHz")
        x = h.read(dtype="int16")
        require(x.shape == (h.frames,), "Incomplete decode")
    return x.astype("<i2", copy=False)


def locate(base, part):
    """All offsets in native frames. Discard matches mid-sample."""
    result = []
    k = base.find(part)
    while k >= 0:
        if k % 2 == 0:
            result.append(k // 2)
        k = base.find(part, k + 1)
    return result


def inventory(folder):
    expected = {}
    for filename, digest in PINS.items():
        m = checked(folder / filename, digest, text=True)
        for line in m.read_text().splitlines():
            h, name = line.split()
            if name.endswith(".flac"):
                key = Path(name).name
                require(expected.setdefault(key, h) == h, "Conflicting hashes")
    require(len(expected) == 30, "Incomplete May inventory")
    return expected


def search(x, dirs, folder):
    candidates = inventory(folder)
    reversed_x = x[::-1].tobytes()
    changed = x.copy()
    changed[len(x) // 2] ^= 1
    changed = changed.tobytes()
    full = x.tobytes()
    print("Query frames and SHA256 of s16le PCM", len(x), sha256(full).hexdigest())
    n = 0
    results = [[], [], []]
    for name, digest in sorted(candidates.items()):
        files = [d / name for d in dirs if (d / name).is_file()]
        require(bool(files), "Missing " + name)
        for duplicate in files[1:]:
            checked(duplicate, digest)
        y = decode(files[0], digest)
        n += len(y)
        base = y.tobytes()
        for report, query in zip(results, (full, reversed_x, changed), strict=True):
            for k in locate(base, query):
                report.append((name, k, k + len(x), len(y)))
                if query is full:
                    require(np.array_equal(x, y[k:k + len(x)]), "Different full array")
    print("Files and total frames", len(candidates), n)
    for label, hits in zip(("Original", "Reversed", "One sample changed"), results, strict=True):
        print(label, len(hits), hits)
    require(list(map(len, results)) == [1, 0, 0], "Ambiguity or failed control")
    (name, start, stop, frames), = results[0]
    require(name == "sw140b_Coda_26.flac", "Check original worksheet")
    print("Start and exclusive stop in seconds", start / RATE, stop / RATE)
    return Path(name).stem, start, stop


def read_sheet(path, stem, start, stop):
    require(path.stem == stem, "Names must agree")
    with xlrd.open_workbook(str(checked(path, SHEET))) as book:
        s = book.sheet_by_index(0)
        header = [v.strip() for v in s.row_values(0)[:5]]
        require(header == ["Coda size", "Focal", "Intensity [V]", "IPI [ms]", "ToA [sec]"],
                "Unexpected header")
        groups = []
        for i in range(1, s.nrows):
            row = s.row_values(i)
            n = int(row[0])
            require(n == row[0] and n >= 1, "Check size")
            require(all(v == "" for v in row[4 + n:]), "Check extra marks")
            t = np.array(row[4:4 + n], dtype=float)
            require(len(t) == n and np.isfinite(t).all() and (np.diff(t) > 0).all(),
                    "Check times")
            groups.append(t * RATE)
    print("Sheet groups and marks", len(groups), sum(map(len, groups)))
    rows = []
    for change in (-1, 0, 1):
        masks = [(a >= start + change) & (a < stop + change) for a in groups]
        whole = [a - start for a, m in zip(groups, masks) if m.all()]
        partial = sum(bool(m.any() and not m.all()) for m in masks)
        marks = np.sort(np.concatenate([a[m] for a, m in zip(groups, masks)])) - start
        print("Shift in samples, full, partial, marks", change, len(whole), partial, len(marks))
        rows.append((whole, marks))
    full, marks = rows[1]
    require(all(np.array_equal(t, marks) for _, t in rows), "Unstable crop membership")
    print("Complete group sizes and counts", sorted(Counter(map(len, full)).items()))
    return full, marks


def primary(x):
    """T-5235 on the entire native file."""
    x = x.astype(float)
    hz = np.fft.rfftfreq(len(x), 1 / RATE)
    gain = np.interp(hz, [1500, 2000, 18000, 20000], [0, 1, 1, 0])
    band = np.fft.irfft(np.fft.rfft(x - x.mean()) * gain, n=len(x))
    width = 2 * round(RATE / 10000) + 1
    env = np.sqrt(np.convolve(band ** 2, np.ones(width) / width, mode="same"))
    threshold = max(np.median(env) * 6, .05 * env.max())
    idx = np.flatnonzero((env[1:-1] > env[:-2]) & (env[1:-1] >= env[2:]) &
                         (env[1:-1] > threshold)) + 1
    chosen = []
    for k in idx[np.argsort(-env[idx], kind="stable")]:
        if all(abs(i - k) > .004 * RATE for i in chosen):
            chosen.append(k)
    return np.sort(chosen)


def paired(sheet, picks, ms, delta):
    """Maximum bipartite cardinality on times or pairs of endpoints."""
    if not len(sheet) or not len(picks):
        return 0
    d = sheet[:, None, :] + (delta * RATE / 1000) - picks[None, :, :]
    good = np.max(np.abs(d), axis=2) <= ms * RATE / 1000 + 1e-7
    i, j = linear_sum_assignment(good.astype(int), maximize=True)
    return int(good[i, j].sum())


def compare(x, full, marks, old):
    prev = runpy.run_path(str(checked(old, OLD, text=True)))
    y = x[:30 * RATE].astype(float) / 32768
    energy = np.asarray(prev["detect"](RATE, y))
    slope = np.asarray(prev["observe"](RATE, y))
    print("Detector, peaks, tolerance ms, matches at 0 / -50 / +50 ms")
    for name, p in (("T-5235", primary(x)), ("energy", energy * RATE), ("slope", slope * RATE)):
        for tol in (2, 5):
            print(name, len(p), tol,
                  *(paired(marks[:, None], p[:, None], tol, d) for d in SHIFT))
    edges = np.array([(a[0], a[-1]) for a in full])
    print("Detector, gap ms, groups, both endpoints within 5 ms at 0 / -50 / +50 ms")
    for name, p in (("energy", energy), ("slope", slope), ("worksheet", marks / RATE)):
        for gap in (150, 250, 400):
            groups = np.asarray(prev["intervals"](p, gap / 1000)) * RATE
            print(name, gap, len(groups), *(paired(edges, groups, 5, d) for d in SHIFT))


def gap_bounds(full):
    """How many complete rows can one threshold recover exactly?"""
    # Keep sheet row membership for diagnosis only. Group gaps <= g.
    pairs = sorted((v, i) for i, a in enumerate(full) for v in a)
    t, row = map(np.array, zip(*pairs))
    require((np.diff(t) > 0).all(), "Repeated marks make the order ambiguous")
    ranges = []
    lost_order = lost_spacing = 0
    for i in range(len(full)):
        idx = np.flatnonzero(row == i)
        first, last = idx[0], idx[-1]
        if last - first + 1 != len(idx):
            lost_order += 1
            continue
        low = np.max(np.diff(t[idx]), initial=0.)
        high = min(t[first] - t[first - 1] if first else np.inf,
                   t[last + 1] - t[last] if last + 1 < len(t) else np.inf)
        if low >= high:
            lost_spacing += 1
        else:
            ranges.append((low, high))
    ceiling = max((sum(lo <= g < hi for lo, hi in ranges) for g, _ in ranges),
                  default=0)
    # Independent enumeration of all partitions at observed gaps.
    truth = {tuple(a) for a in full}
    require(len(truth) == len(full), "Repeated groups")
    grid = set(np.diff(t)) | {0., .15 * RATE, .25 * RATE, .40 * RATE}
    scores = {}
    for g in grid:
        proposed = {tuple(a) for a in np.split(t, np.flatnonzero(np.diff(t) > g) + 1)}
        scores[g] = len(truth & proposed)
    require(max(scores.values()) == ceiling, "Different ceilings")
    return lost_order, lost_spacing, len(ranges), ceiling


def diagnose(full, marks):
    require(sum(map(len, full)) == len(marks), "Partial group at edge")
    print("Interleaved, inconsistent spacing, feasible separately, common ceiling",
          *gap_bounds(full))


def test():
    require(locate(b"aaaaaa", b"aa") == [0, 1, 2], "Overlapping matches")
    require(locate(b"abcde", b"bc") == [], "Misaligned match")
    require(locate(b"abcde", b"cd") == [1], "Aligned match")
    sheet = np.array([[0., 500.], [1., 501.]])
    require(paired(sheet, np.array([[0., 500.]]), 5, 0) == 1, "Repeated group")
    require(paired(sheet, np.array([[0., 1000.]]), 5, 0) == 0, "Wrong last mark")
    require(paired(sheet, sheet + 3000, 5, 50) == 2, "Shift")
    require(paired(sheet, sheet + 3000, 5, -50) == 0, "Wrong shift")
    require(paired(sheet, sheet + 300, 5, 0) == 2, "Boundary")
    for rows, expected in [([[1, 4], [2, 5]], (2, 0, 0, 0)),
                           ([[1, 4], [7, 10]], (0, 2, 0, 0)),
                           ([[1, 4], [9, 10]], (0, 0, 2, 2)),
                           ([[1, 2], [4, 9], [20, 24]], (0, 1, 2, 1))]:
        require(gap_bounds(list(map(np.array, rows))) == expected, "Synthetic gap check")
    require(not len(primary(np.zeros(60000))), "Silent clip")


if __name__ == "__main__":
    test()
    parser = argparse.ArgumentParser()
    parser.add_argument("near", type=Path)
    parser.add_argument("sheet", type=Path)
    parser.add_argument("folders", type=Path, nargs="+")
    parser.add_argument("--experiments", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--old", type=Path)
    args = parser.parse_args()
    query = decode(args.near, NEAR)
    stem, lo, hi = search(query, args.folders, args.experiments)
    complete, inside = read_sheet(args.sheet, stem, lo, hi)
    compare(query, complete, inside, args.old or args.experiments / "blind-clip-edges" / "continuous.py")
    diagnose(complete, inside)
