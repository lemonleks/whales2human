"""Estimate local peaks on B from A templates. Decode B labels only after both searches."""

import argparse
import csv
import hashlib
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt
from scipy.ndimage import maximum_filter1d
import soundfile as sf
import xlrd

FS = 60000
PAIRS = (("a15", "b19", 71400), ("a16", "b21", -1096800))
HERE = Path(__file__).resolve().parent
SOURCES = HERE.parent / "coda-in-progress" / "inputs.tsv"
PINS = {
    r["path"]: r["sha256"]
    for r in csv.DictReader(SOURCES.open(), delimiter="\t")
    if r["path"].startswith("S04/")
}


def path(root, key, suffix):
    rel = f"S04/sw140{key[0]}_Coda_{key[1:]}.{suffix}"
    if hashlib.sha256((root / rel).read_bytes()).hexdigest() != PINS[rel]:
        raise ValueError(rel)
    return root / rel


def labels(root, key):
    sheet = xlrd.open_workbook(str(path(root, key, "xls"))).sheet_by_index(0)
    eligible, all_marks = {}, []
    for line in range(1, sheet.nrows):
        cells = sheet.row_values(line)
        clicks = [round(x * FS) for x in cells[4:] if x != ""]
        all_marks.extend(clicks)
        if len(clicks) >= 5 and cells[0] == len(clicks) and min(np.diff(clicks[:5])) >= 900:
            eligible[line + 1] = np.array(clicks)
    return eligible, np.array(all_marks)


def fast(t):
    return int(t[-1] - t[0] < FS // 2)


def search(x, e, m, t):
    # All offsets in samples. Require the complete background interval.
    left, right = t[0] - FS // 2, t[-1] + FS // 2
    if left < 0 or right >= len(e):
        return None
    bg = np.median(e[left : right + 1])
    lag = np.arange(-1800, 1801)
    strength = m[t[:, None] + lag].min(axis=0)
    if bg <= 0 or strength.max() < 100 * bg:
        return ()
    j = min(lag[strength == strength.max()], key=lambda u: (abs(u), u))
    peaks = np.array([i + np.argmax(e[i : i + 91]) for i in t + j - 45])
    if (
        min(np.diff(peaks)) < 900
        or max(abs(np.diff(peaks) - np.diff(t))) > 120
        or fast(peaks) != fast(t)
    ):
        return ()
    clipped = any(np.isin(x[i - 120 : i + 121], [-32768, 32767]).any() for i in peaks)
    return tuple(map(int, peaks)), int(clipped)


def continuation(e, marks, dt, peaks):
    if len(marks) <= 5:
        return None
    bg = np.median(e[marks[0] + dt - FS // 2 : marks[4] + dt + FS // 2 + 1])
    lag = int(np.median(peaks - marks[:5]))
    targets = marks[5:] + lag
    if targets.min() < 12045 or targets.max() + 12045 >= len(e):
        return None
    shifts = np.arange(-20, 21) * 600
    grid = targets[None, :, None] + shifts[:, None, None] + np.arange(-45, 46)
    minima = e[grid].max(axis=2).min(axis=1) / bg
    decoy = np.delete(minima, 20)
    q = targets - 45 + np.argmax(e[grid[20]], axis=1)
    return (
        ",".join(map(str, q)),
        int(minima[20] >= 100),
        int(sum(decoy >= 100)),
        int(minima[20] > max(decoy)),
    )


def detect(root):
    results = []
    for a, b, dt in PAIRS:
        aseg = sf.info(path(root, a, "flac"))
        x, fs = sf.read(path(root, b, "flac"), dtype="int16")
        assert fs == aseg.samplerate == FS and x.ndim == 1 and aseg.channels == 1
        assert sf.info(path(root, b, "flac")).subtype == "PCM_16"
        templates, _ = labels(root, a)
        print(a, b, "frames", aseg.frames, len(x), "A templates", len(templates))
        for band, shifts in [((3000, 20000), [0, -1, 1]), ((5000, 15000), [0])]:
            filt = butter(4, band, btype="bandpass", fs=FS, output="sos")
            y = sosfiltfilt(filt, x)
            e = np.convolve(y * y, np.ones(15) / 15, mode="same")
            m = maximum_filter1d(e, size=91)
            for shift in shifts:
                for line, marks in templates.items():
                    expected = marks[:5] + dt + shift * FS
                    result = search(x, e, m, expected)
                    tail = continuation(e, marks, dt, result[0]) if result and not shift else None
                    # Post hoc review of a16:7. No change to detection.
                    if a == "a16" and line == 7 and tail:
                        pts = np.array([*result[0], *map(int, tail[0].split(","))])
                        lags = pts - marks
                        residual = lags - int(np.median(lags[:5]))
                        wide = [np.argmax(e[u - 900 : u + 901]) - 900 for u in pts]
                        print(
                            "a16:7",
                            band[0],
                            "residual_samples",
                            *residual,
                            "wide_peak_shift",
                            *wide,
                        )
                    results.append((a, b, band[0], shift, line, expected, result, tail))
    return results


def compare(root, results, save):
    # This is the first read of the held-back B worksheets.
    truth = {b: labels(root, b) for a, b, dt in PAIRS}
    rows = []
    details = []
    counts = {}
    for a, b, band, shift, line, t, result, tail in results:
        key = (a, b, band, shift)
        totals = counts.setdefault(key, np.zeros(7, int))
        if result is None:
            continue
        library, all_marks = truth[b]
        ref = {
            k: v[:5]
            for k, v in library.items()
            if abs(t[0] - v[0]) <= 1800
            and max(abs(np.diff(v[:5]) - np.diff(t))) <= 120
            and fast(t) == fast(v[:5])
        }
        totals[:3] += (1, bool(ref), bool(result))
        if not result:
            continue
        peaks, clipped = result
        match = [k for k, v in ref.items() if max(abs(v - peaks)) <= 120]
        fifth = any(abs(v[4] - peaks[4]) <= 120 for v in ref.values())
        nearby = sum(int(min(abs(all_marks - u)) <= 120) for u in peaks)
        totals[3:] += (bool(match), fifth, clipped, not ref)
        if shift == 0:
            if a == "a16" and line == 7 and tail:
                pts = (*peaks, *map(int, tail[0].split(",")))
                print(
                    "a16:7",
                    band,
                    "closest_any_label_samples",
                    min(int(abs(all_marks - u).min()) for u in pts),
                )
            errors = [abs(v[4] - peaks[4]) for v in ref.values()]
            details.append(
                (
                    band,
                    len(ref),
                    int(min(abs(all_marks - peaks[4])) <= 120),
                    nearby,
                    min(errors) if errors else 0,
                )
            )
            rows_extra = [
                int(min(abs(all_marks - peaks[4])) <= 120),
                min(errors) if errors else "",
                *(tail or ("", "", "", "")),
            ]
            rows.append(
                [
                    a,
                    line,
                    b,
                    band,
                    fast(t),
                    *peaks,
                    clipped,
                    len(ref),
                    len(match),
                    int(fifth),
                    nearby,
                    *rows_extra,
                ]
            )
    print(
        "A B low_Hz shifted_s in_bounds reference detected five_ok fifth_ok clipped no_reference_detected"
    )
    for key, nums in counts.items():
        print(*key, *nums)
    for freq in (3000, 5000):
        group = [r for r in details if r[0] == freq]
        print(
            "low_Hz",
            freq,
            "unmatched near_any / near_fifth",
            sum(r[3] for r in group if not r[1]),
            sum(r[2] for r in group if not r[1]),
            "max_ref_fifth_error_samples",
            max(r[4] for r in group),
        )
    if save:
        with save.open("x", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(
                "A A_row B low_Hz fast peak1 peak2 peak3 peak4 peak5 clipped references five_ok fifth_ok near_any near_fifth fifth_error_samples later_peaks tail_ok shifted_tails above_shifts".split()
            )
            writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--candidates", type=Path)
    args = parser.parse_args()
    compare(args.data, detect(args.data), args.candidates)
