"""Compare two independent peak selections per recorder. All times use 48 kHz."""

import argparse
import csv
import hashlib
import math
from pathlib import Path
from fractions import Fraction
import wave

import numpy as np
from scipy.signal import butter, correlate, resample_poly, sosfiltfilt

HERE = Path(__file__).resolve().parent
F = 48000
K = 29
N = K * F
TOL = 144
FIXED = {9: 5, 11: 6, 15: -304}
MANIFEST = "b99c331d14f4d22fcd04aab55e610bb071e1f0248ce08b911101b39fe2079646"


def inputs(root):
    data = (HERE.parent / "id-hydrohold-manifest.csv").read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != MANIFEST:
        raise ValueError("changed minute selection")
    manifest = list(csv.DictReader(data.decode().splitlines()))
    primary = {r["stamp"] for r in manifest if r["selected"] == "0"}
    expected_files = {f"B_D{r['device']}_{r['stamp']}.WAV" for r in manifest}
    lines = (HERE / "inputs.sha256").read_text().splitlines()
    pins = dict(line.split() for line in lines)
    for prefix in ("id-hydroblind", "id-hydrohold"):
        for line in (HERE.parent / (prefix + "-hashes.txt")).read_text().splitlines():
            name, expected = line.split()
            expected_files.add(name)
            if pins[name] != expected:
                raise ValueError("prior pin mismatch")
    if len(lines) != 54 or pins.keys() != expected_files:
        raise ValueError("wrong set of recording files")
    pairs = {}
    for name, digest in sorted(pins.items()):
        path = root / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"wrong bytes for {name}")
        odd = int(name[3:5])
        if odd in FIXED:
            other = f"B_D{odd + 1:02d}" + name[5:]
            stamp = name[6:-4]
            if other not in pins:
                raise ValueError("missing partner")
            pairs[stamp] = odd, path, root / other
    if len(pairs) != 27 or len(primary) != 18 or not primary <= pairs.keys():
        raise ValueError("unexpected panel")
    return pairs, primary


def read(path, rate):
    with wave.open(str(path), "rb") as wav:
        if wav.getparams()[:5] != (1, 2, rate, 55 * rate, "NONE"):
            raise ValueError("wrong PCM format")
        audio = np.frombuffer(wav.readframes(55 * rate), dtype="<i2").astype(float)
    if audio.size != 55 * rate:
        raise ValueError("short WAV")
    parts = np.split(audio, [20 * rate])
    return parts if rate == F else [resample_poly(y, 1, 4) for y in parts]


def filtered(x, band):
    sos = butter(4, band, btype="bandpass", fs=F, output="sos")
    return sosfiltfilt(sos, x, padtype="odd", padlen=27)


def local_clock(a, b):
    """#2149 Pearson search using only the disjoint first 20 seconds."""
    def envelope(x):
        bins = filtered(x, (3000, 20000)).reshape(-1, 48)
        return np.log(np.maximum(1e-12, np.sqrt(np.mean(bins * bins, axis=1))))

    x = envelope(a)[3000:17000]
    x -= x.mean()
    y = envelope(b)[1000:19000]

    def moving_sum(v):
        total = np.r_[0, np.cumsum(v)]
        return total[len(x):] - total[:-len(x)]

    power = moving_sum(y * y) - moving_sum(y) ** 2 / len(x)
    if np.any(power <= 0) or x @ x <= 0:
        raise ValueError("degenerate clock")
    r = correlate(y, x, mode="valid", method="fft") / np.sqrt(power * (x @ x))
    return int(r.argmax()) - 2000


def best_center(scores, signal, radius):
    i = scores.argmax()
    if not np.isfinite(scores[i]) or scores[i] <= 0:
        raise ValueError("cannot fill budget with positive energy")
    # Summing 49 terms in different orders can break an exact tie. Only
    # shortlist by roundoff here. Exact sums decide, then earliest index.
    close = np.flatnonzero(scores >= scores[i] * (1 - 128 * np.finfo(float).eps))
    if len(close) == 1:
        return i

    def energy(j):
        return sum(Fraction(float(v)) ** 2 for v in signal[j - radius:j + radius + 1])

    return max(close, key=energy)


def select(signal, count, gap, edge, radius=24):
    width = 2 * radius + 1
    remaining = np.convolve(signal ** 2, np.ones(width) / width, mode="same")
    remaining[:edge] = remaining[len(signal) - edge:] = -np.inf
    offsets = np.arange(1 - gap, gap)
    chosen = []
    for _ in range(count):
        i = best_center(remaining, signal, radius)
        chosen.append(i)
        remaining[(i + offsets) % len(signal)] = -np.inf
    return np.array(chosen)


def picks(block, offset_ms):
    x = block - block.mean()
    start = 3 * F + offset_ms * 48
    result = []
    for y in (filtered(x, (6000, 12000)), x):
        segment = y[start:start + N]
        result.append(select(segment, K, 9600, 480))
    return np.array(result)


def matches(a, b):
    # Separation > 2 * tolerance on each side makes every link unique.
    return (np.abs(a[:, :, None] - b[:, None, :]) <= TOL).sum(axis=(1, 2))


def rotations(a, b, n=N, tol=TOL):
    """A pair agrees for 2*tol+1 consecutive circular shifts of B."""
    left = (a[:, None] - b - tol) % n
    right = left + 2 * tol + 1
    changes = np.zeros(n + 1, dtype=np.int32)
    np.add.at(changes, left, 1)
    np.add.at(changes, np.minimum(n, right), -1)
    over = right[right > n] - n
    changes[0] += len(over)
    np.add.at(changes, over, -1)
    return changes[:-1].cumsum(dtype=np.int32)


def rates(rows):
    # One vote per deployment, regardless of the number of minutes.
    sessions = {d for d, _ in rows}
    result = np.zeros((3, 2), dtype=object)
    for key in sessions:
        session = [counts for d, counts in rows if d == key]
        result += sum(session).astype(object) * Fraction(1, len(session) * len(sessions) * K)
    return result


def decision(fixed, local, wrong, omissions, tails):
    gain = fixed[0] - fixed[1]
    if gain <= 0:
        return "failed"
    if (local[0] > local[1] and min(omissions) > 0 and 20 * max(tails) <= N
            and fixed[0] > wrong[0] and gain > wrong[0] - wrong[1]):
        return "supported here"
    return "unresolved"


def summarize(minutes):
    stamps = sorted(minutes)
    groups = {d: [s for s in stamps if minutes[s][0] == d] for d in FIXED.values()}
    groups = [g for g in groups.values() if g]
    den = math.lcm(*(len(g) for g in groups))
    curves = np.zeros((2, N), dtype=np.int32)
    rows = []
    print("stamp fixed_ms local_ms fixed_pair local_pair wrong_pair (band then broadband)")
    for group in groups:
        for stamp, next_stamp in zip(group, group[1:] + group[:1]):
            fixed, local, a, b = minutes[stamp]
            counts = np.array([matches(a, b), matches(a, b - (local - fixed) * 48),
                               matches(a, minutes[next_stamp][3])])
            rows.append((fixed, counts))
            print(stamp, fixed, local, *counts.ravel())
            for i in range(2):
                counts_by_shift = rotations(a[i], b[i])
                if (counts_by_shift[0] != counts[0, i] or counts_by_shift.max() > K
                        or counts_by_shift.sum() != K * K * (2 * TOL + 1)):
                    raise ValueError("invalid circular count")
                curves[i] += counts_by_shift * (den // len(group))

    tails = [int(np.count_nonzero(c >= c[0])) for c in (curves[0], curves[0] - curves[1])]
    fixed, local, wrong = rates(rows)
    omissions = []
    for i in range(len(rows)):
        band, broad = rates(rows[:i] + rows[i + 1:])[0]
        omissions.append(band - broad)
    total = np.sum([c[0] for _, c in rows], axis=0)
    print("fixed hits", *total, "unmatched per device", *(K * len(rows) - total))
    for name, (band, broad) in zip(("fixed", "local", "wrong"), (fixed, local, wrong)):
        print(name, f"{band:.6f} {broad:.6f} gain {100 * (band - broad):+.4f} pp")
    print("omit one, pp", *(f"{100 * x:+.4f}" for x in (min(omissions), max(omissions))))
    print("offsets >= observed for band, gain", *tails, "of", N)
    return decision(fixed, local, wrong, omissions, tails)


def run(root):
    pairs, primary = inputs(root)
    outcomes = []
    for panel, selected in (("primary", primary), ("reused", pairs.keys() - primary)):
        for date in ("20240512", "20240613"):
            minutes = {}
            for stamp in sorted(selected):
                if stamp.startswith(date):
                    device, first, second = pairs[stamp]
                    fixed = FIXED[device]
                    ac, a = read(first, F)
                    bc, b = read(second, 4 * F)
                    minutes[stamp] = fixed, local_clock(ac, bc), picks(a, 0), picks(b, fixed)
            print(panel, date, len(minutes), "minutes", len(minutes) * K, "peaks per list")
            result = summarize(minutes)
            if panel == "primary":
                print("date", result)
                outcomes.append(result)
    print("Cross-date prediction", min(outcomes, key=("failed", "unresolved", "supported here").index))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="directory with all 54 pinned WAVs")
    run(parser.parse_args().root)
