"""Compare two equal peak budgets against channel B boxes on a single Norway clip."""

import argparse
import csv
from decimal import Decimal
from fractions import Fraction
import hashlib
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, resample_poly, sosfiltfilt

WAV = "2023-12-19--22-10-13--fully_annotated_clip.wav"
TASKS = ("annotated_no_orca_clicks.csv", "annotated_with_orca_clicks.csv")
PINS = Path(__file__).resolve().parents[1] / "close-lead.sha256"
F = 48000
STARTS = tuple(range(5, 266, 29))
BANDS = ((3000, 20000), (6000, 12000))


def verify(root):
    hashes = {name: sha for sha, name in
              (line.split(maxsplit=1) for line in PINS.read_text().splitlines() if line.strip())}
    for name in (WAV, *TASKS):
        with (root / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != hashes[name]:
                raise ValueError(f"changed input: {name}")


def annotations(rows):
    blocks = [[] for _ in STARTS]
    seen = 0
    for i, row in enumerate(rows):
        if row["species"] != "sperm whale":
            continue
        if row["filename"] != WAV or row["channelIndex"] != "1":
            raise ValueError("wrong clip or channel")
        seen += 1
        a, b = Decimal(row["onset"]), Decimal(row["offset"])
        if b < a:
            raise ValueError("backwards annotation")
        for start, boxes in zip(STARTS, blocks):
            if start <= a and b < start + 29:
                boxes.append((round((a - start) * F), round((b - start) * F), i))
                break
    return blocks, seen


def select(x, count=29, gap=9600, edge=480):
    """Use #5476's score and circular masks. Resolve near ties exactly."""
    power = np.convolve(x ** 2, np.ones(49) / 49, mode="same")
    power[:edge] = power[-edge:] = -np.inf
    offsets = np.arange(1 - gap, gap)

    def exact(i):
        return sum(Fraction(float(v)) ** 2 for v in x[i - 24:i + 25])

    picks = []
    for _ in range(count):
        i = power.argmax()
        if not np.isfinite(power[i]) or power[i] <= 0:
            raise ValueError("cannot fill peak budget")
        tied = np.flatnonzero(power >= power[i] * (1 - 128 * np.finfo(float).eps))
        if len(tied) > 1:
            i = max(tied, key=exact)
        picks.append(int(i))
        power[(i + offsets) % len(x)] = -np.inf
    return sorted(picks)


def centers(path):
    rate, audio = wavfile.read(path, mmap=True)
    if rate != 100000 or audio.shape != (27090629, 4):
        raise ValueError("unexpected WAV format")
    channel = resample_poly(audio[:, 1].astype(float), 12, 25)
    filters = [butter(4, band, btype="bandpass", fs=F, output="sos") for band in BANDS]
    result = []
    for start in STARTS:
        x = channel[(start - 3) * F:(start + 32) * F]
        x = x - x.mean()
        result.append([select(sosfiltfilt(sos, x, padtype="odd", padlen=27)[3*F:32*F])
                       for sos in filters])
    return result


def hits(boxes, picks, margin):
    claimed = set()
    for t in sorted(picks):
        options = [(end, start, i) for start, end, i in boxes
                   if start - margin <= t <= end + margin and i not in claimed]
        if options:
            claimed.add(min(options)[2])
    return claimed


def compare(boxes, pair, ms):
    wide, narrow = (hits(boxes, picks, ms * 48) for picks in pair)
    return (len(wide & narrow), len(wide - narrow), len(narrow - wide),
            len(boxes) - len(wide | narrow))


def rows(blocks, picks):
    return {setting: [compare(boxes, picks[(i + (setting == "wrong")) % len(picks)],
                              2 if setting == "wrong" else setting)
                      for i, boxes in enumerate(blocks)] for setting in (2, 0, 5, "wrong")}


def summary(data):
    both, w, n, neither = map(sum, zip(*data))
    return both + w, both + n, both + w + n + neither


def paired(data):
    wide, narrow, total = summary(data)
    return Fraction(wide - narrow, total)


def decision(table):
    main = table[2]
    omissions = [paired(main[:i] + main[i+1:]) for i in range(len(main))]
    w, n, _ = summary(main)
    cw, cn, _ = summary(table["wrong"])
    if w <= n:
        verdict = "failed"
    elif (min(omissions) > 0 and paired(table[0]) > 0 and paired(table[5]) > 0
          and w > cw and n > cn and w - n > cw - cn):
        verdict = "supported here"
    else:
        verdict = "unresolved"
    return verdict, min(omissions), max(omissions)


def run(root):
    verify(root)
    picks = centers(root / WAV)
    for task, name in enumerate(TASKS, start=1):
        with (root / name).open(encoding="utf-8-sig", newline="") as f:
            blocks, seen = annotations(csv.DictReader(f))
        table = rows(blocks, picks)
        used = sum(map(len, blocks))
        print("task", task, "marked", seen, "eligible", used, "excluded", seen - used)
        print("ms both wide_only narrow_only neither | wide narrow total | delta_pp")
        for key, data in table.items():
            print(key, *map(sum, zip(*data)), "|", *summary(data), "|", f"{float(100 * paired(data)):.4f}")
        if task == 1:
            w, n, _ = summary(table[2])
            budget = sum(len(pair[0]) for pair in picks)
            print("primary unmatched at 2 ms (wide narrow)", budget - w, budget - n)
            print("start_s both wide_only narrow_only neither | wide narrow total")
            for start, row in zip(STARTS, table[2]):
                print(start, *row, "|", *summary([row]))
            verdict, low, high = decision(table)
            print("omit one block (pp)", f"{float(100 * low):.4f}", f"{float(100 * high):.4f}")
    print("Wider band advantage", verdict)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="verified WAV and two CSVs from S87M")
    run(parser.parse_args().directory)
