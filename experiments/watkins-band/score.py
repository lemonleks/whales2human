"""Compare two fixed peak budgets on short Watkins excerpts. Print aggregates only."""

import argparse
import csv
from decimal import Decimal, ROUND_CEILING
from fractions import Fraction
import hashlib
import math
from statistics import mean
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
LINKS = "a7016ed64eacf1cc5649b5b7988407296a50e9c57d4671d8bfe31fff9197ec95"
MANIFEST = "e214b99364c8447061390c63b8207a26a3680bb2e5afea8c59ca1facb1c15635"
N, F = 1_459_200, 81_920
K, GAP, EDGE = N // F, F // 5, math.ceil(F / 100)


def checked(path, digest, text=False):
    data = path.read_bytes()
    if text:
        data = data.replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("input checksum mismatch")
    if text:
        return data.decode().splitlines()


def bounds(row, trim_ms=0):
    start = -Decimal(row["start"])
    trim = Decimal(trim_ms) / 1000
    times = start + trim, start + Decimal(row["seconds_b"]) - trim
    return tuple(int((t * F).to_integral_value(ROUND_CEILING)) for t in times)


def inputs(directory):
    table = checked(ROOT / "watkins-table/recuts.csv", LINKS, text=True)
    links = [r for r in csv.DictReader(table) if r["a"].startswith("91003")]
    children = {r["b"] for r in links}
    parents = sorted({r["a"] for r in links} - children)
    extra = [r for r in links if r["a"] in children]
    linked = {r[k] for r in extra for k in ("a", "b")}
    direct = {r["b"] for r in links if r["a"] in parents}
    if (len(parents) != 4 or len(direct) != 70 or direct != children
            or len(extra) != 3 or len(linked) != 5):
        raise ValueError("unexpected link structure")
    manifest = checked(ROOT / "w01-watkins-gap/inputs.sha256", MANIFEST, text=True)
    pins = {name: digest for digest, name, _ in map(str.split, manifest)}
    paths = [directory / (key + ".flac") for key in parents]
    if len({pins[path.name] for path in paths}) != 4:
        raise ValueError("repeated parent")
    groups = []
    for key, path, expected in zip(parents, paths, (14, 17, 9, 30), strict=True):
        checked(path, pins[path.name])
        info = sf.info(path)
        if (info.frames, info.samplerate, info.channels, info.subtype) != (N, F, 1, "PCM_16"):
            raise ValueError("unexpected audio header")
        rows = [r for r in links if r["a"] == key]
        if len(rows) != expected or any(
            r["found_by"] != "wave" or Decimal(r["speed"]) != 1
            or Decimal(r["seconds_b"]) != Decimal(r["shared_s"]) for r in rows
        ):
            raise ValueError("unexpected direct links")
        full = np.array([bounds(r) for r in rows])
        trimmed = np.array([bounds(r, 10) for r in rows])
        left, right = full[full[:, 0].argsort()].T
        if (left[0] < 0 or right[-1] > N or np.any(left[1:] < right[:-1])
                or np.any(right - left >= GAP) or np.any(trimmed[:, 0] >= trimmed[:, 1])):
            raise ValueError("invalid window layout")
        groups.append((path, full, trimmed, full[[r["b"] not in linked for r in rows]]))
    return groups


def select(power, count, gap, edge):
    """Greedy suppression on a ring. np.argmax breaks ties by first index."""
    scores = power.copy()
    scores[:edge] = scores[len(scores) - edge:] = -np.inf
    offsets = np.arange(1 - gap, gap)
    peaks = []
    for _ in range(count):
        p = scores.argmax()
        if not np.isfinite(scores[p]):
            raise ValueError("cannot fill peak budget")
        peaks.append(p)
        scores[(p + offsets) % len(scores)] = -np.inf
    return np.array(peaks)


def shortlists(samples):
    x = samples - samples.mean()
    sos = butter(4, (6000, 12000), btype="bandpass", fs=F, output="sos")
    band = sosfiltfilt(sos, x, padtype="odd", padlen=27)
    return [select(np.convolve(y * y, np.ones(81) / 81, "same"), K, GAP, EDGE)
            for y in (band, x)]


def hits(peaks, windows):
    left, right = windows.T
    return ((left[:, None] <= peaks) & (peaks < right[:, None])).any(axis=1)


def rotations(peaks, windows, size):
    """A peak p hits [a+s, b+s) for integer shifts s in [p-b+1, p-a+1)."""
    a, b = windows.T
    start = (peaks[:, None] - b + 1) % size
    stop = start + (b - a)
    changes = np.zeros(size + 1, dtype=np.int32)
    np.add.at(changes, start, 1)
    np.add.at(changes, np.minimum(stop, size), -1)
    wrapped = stop[stop > size] - size
    changes[0] += len(wrapped)
    np.add.at(changes, wrapped, -1)
    counts = changes[:-1].cumsum(dtype=np.int32)
    # Disjoint windows and suppression guarantee at most one match either way.
    if counts[0] != hits(peaks, windows).sum() or counts.sum(dtype=np.int64) != len(peaks) * (b - a).sum():
        raise ValueError("rotation check failed")
    return counts


def verdict(delta, omissions, sensitivity, band_tail, gain_tail, size):
    if delta <= 0:
        return "failed"
    if min(*omissions, *sensitivity) > 0 and 20 * max(band_tail, gain_tail) <= size:
        return "supported here"
    return "unresolved"


def run(directory):
    groups = inputs(directory)
    den = math.lcm(*(len(full) for _, full, _, _ in groups))
    curves = np.zeros((2, N), dtype=np.int64)
    totals = np.zeros(4, dtype=int)
    differences = []
    print(f"Budget {K} each per file, {K * len(groups)} each overall")
    print("File windows both band_only broadband_only neither band broadband gain_pp")
    for label, (path, full, trimmed, reduced) in zip("ABCD", groups, strict=True):
        samples, _ = sf.read(path, dtype="float64")
        lists = shortlists(samples)
        for curve, peaks in zip(curves, lists):
            curve += rotations(peaks, full, N) * (den // len(full))
        band, broad = [hits(peaks, full) for peaks in lists]
        cells = [int(m.sum()) for m in (band & broad, band & ~broad, ~band & broad, ~band & ~broad)]
        totals += cells
        differences.append([
            Fraction(int(hits(lists[0], w).sum() - hits(lists[1], w).sum()), len(w))
            for w in (full, trimmed, reduced)
        ])
        print(label, len(full), *cells, band.sum(), broad.sum(), f"{100 * float(differences[-1][0]):+.4f}")
    print("All", totals.sum(), *totals, totals[0] + totals[1], totals[0] + totals[2])
    print("Unlabelled band, broadband", *(K * len(groups) - totals[0] - totals[1:3]))
    scale = 100 / (len(groups) * den)
    gain = curves[0] - curves[1]
    tails = []
    print(f"Equal-file scores (%) and phase counts >= observed out of {N}")
    for name, curve in zip(("band", "broadband", "gain_pp"), (*curves, gain)):
        tails.append(np.count_nonzero(curve >= curve[0]))
        print(name, f"{curve[0] * scale:.4f}", tails[-1], f"({tails[-1] / N:.6f})")
    primary, trimmed_gains, reduced_gains = zip(*differences)
    omissions = [mean(primary[:i] + primary[i + 1:]) for i in range(len(groups))]
    sensitivity = mean(trimmed_gains), mean(reduced_gains)
    print("Omit A/B/C/D (pp)", *(f"{100 * float(x):+.4f}" for x in omissions))
    print("Trim, omit linked (pp)", *(f"{100 * float(x):+.4f}" for x in sensitivity))
    print("Prediction", verdict(gain[0], omissions, sensitivity, tails[0], tails[2], N))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="directory with the four pinned FLACs")
    run(parser.parse_args().directory)
