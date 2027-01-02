"""Frozen Norway peak selection against S04 point annotations, by date."""

import argparse
from collections import Counter
from decimal import Decimal
from fractions import Fraction
import hashlib
import importlib.util
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.signal import butter, resample_poly, sosfiltfilt
import soundfile as sf
import xlrd

EXP = Path(__file__).resolve().parents[1]
EXTRA = "sw140b_Coda_26"
HEADERS = ["Coda size", "Focal", "Intensity [V]", "IPI [ms]", "ToA [sec]"]
NATIVE = 60000


def checked_text(path, digest):
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"changed file: {path.name}")
    return raw.decode("utf-8")


def norway(path):
    checked_text(path, "cf4a481655cb984579de07a988f58a1b8563935f31ad040c35817675bad3673f")
    spec = importlib.util.spec_from_file_location("norway", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def inputs(root):
    manifest = checked_text(EXP / "voice-id/may.tsv",
                            "1a52f37f320670699e3b33701d81da68ec40933e358945135218068489bbebdc")
    pins = {Path(name).name: sha for sha, name, _ in
            (line.split("\t") for line in manifest.splitlines())}
    for line in (EXP / "sensor-shape.sha256").read_text().splitlines():
        sha, name = line.split()
        if Path(name).stem == EXTRA:
            pins[name] = sha
    stems = sorted({Path(name).stem for name in pins})
    if len(stems) != 28 or len(pins) != 56:
        raise ValueError("wrong panel")
    for stem in stems:
        for ext in (".flac", ".xls"):
            name = stem + ext
            with (root / name).open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != pins[name]:
                    raise ValueError(f"changed input: {name}")
    return stems


def marks(sheet):
    if [str(v).strip() for v in sheet.row_values(0)[:5]] != HEADERS:
        raise ValueError("wrong columns")
    points = []
    for i in range(1, sheet.nrows):
        row = sheet.row_values(i)
        if all(v == "" for v in row):
            continue
        count = int(row[0])
        values = row[4:4 + count]
        if (count < 1 or count != row[0] or len(values) != count
                or any(v != "" for v in row[4 + count:])
                or not all(isinstance(v, (int, float)) and np.isfinite(v) for v in values)
                or any(a >= b for a, b in zip(values, values[1:]))):
            raise ValueError(f"bad arrival times on row {i + 1}")
        points.extend(Decimal(str(v)) for v in values)
    # Preserve worksheet order for the final tie-break after rounding.
    return list(dict.fromkeys(points)), len(points)


def pooled(points):
    retained = []
    for t in sorted(points):
        if not retained or t - retained[-1] >= Decimal("0.0005"):
            retained.append(t)
    return set(retained)


def starts(frames):
    return range(5, frames // NATIVE - 29 - 3 + 1, 29)


class Block(NamedTuple):
    stem: str
    boxes: list
    picks: list
    clipped: set
    retained: set


def recording(root, stem, base):
    sheet = xlrd.open_workbook(str(root / (stem + ".xls"))).sheet_by_name("Sheet1")
    points, count = marks(sheet)
    keep = pooled(points)
    with sf.SoundFile(root / (stem + ".flac")) as source:
        if (source.samplerate, source.channels, source.subtype) != (NATIVE, 1, "PCM_16"):
            raise ValueError("unexpected audio format")
        audio = source.read(dtype="float64")
    signal = resample_poly(audio, 4, 5)
    filters = [butter(4, band, btype="bandpass", fs=base.F, output="sos") for band in base.BANDS]
    blocks = []
    for start in starts(len(audio)):
        x = signal[(start - 3) * base.F:(start + 32) * base.F]
        x = x - x.mean()
        picks = [base.select(sosfiltfilt(sos, x, padtype="odd", padlen=27)[3*base.F:32*base.F])
                 for sos in filters]
        boxes, clipped, retained = [], set(), set()
        for i, t in enumerate(points):
            if start <= t < start + 29:
                tick = round((t - start) * base.F)
                boxes.append((tick, tick, i))
                j = round(t * NATIVE)
                if np.max(np.abs(audio[j-120:j+121])) >= 0.999:
                    clipped.add(i)
                if t in keep:
                    retained.add(i)
        blocks.append(Block(stem, boxes, picks, clipped, retained))
    included = sum(len(b.boxes) for b in blocks)
    inventory = Counter(files=1, raw=count, duplicates=count - len(points),
                        outside=len(points) - included, short=int(not blocks))
    return blocks, inventory


def counts(base, block, key, other=None):
    boxes = block.boxes
    picks = other.picks if key == "wrong" else block.picks
    if key == "pooled":
        boxes = [box for box in boxes if box[2] in block.retained]
    if key == "unclipped":
        # Keep original assignments even when two marks compete for a pick.
        w, n = (base.hits(boxes, p, 96) - block.clipped for p in picks)
        return len(w & n), len(w - n), len(n - w), len(boxes) - len(block.clipped) - len(w | n)
    return base.compare(boxes, picks, key if isinstance(key, int) else 2)


def evaluate(base, blocks):
    return {key: [counts(base, b, key, blocks[(i + 1) % len(blocks)]) for i, b in enumerate(blocks)]
            for key in (2, 0, 5, "wrong", "unclipped", "pooled")}


def delta(rows):
    both, w, n, neither = map(sum, zip(*rows))
    return Fraction(n - w, both + w + n + neither)


def deletions(rows, groups):
    return [delta([r for r, g in zip(rows, groups, strict=True) if g != omit])
            for omit in sorted(set(groups))]


def verdict(mains, checks):
    if min(mains) <= 0:
        return "failed"
    return "supported here" if all(checks) else "unresolved"


def display(base, key, rows):
    print(key, *map(sum, zip(*rows)), "|", *base.summary(rows), "|", f"{float(100 * delta(rows)):.4f}")


def run(root, base):
    stems = inputs(root)
    mains, checks = [], []
    for tag in ("sw140", "sw143"):
        blocks, inventory = [], Counter()
        for stem in stems:
            if stem.startswith(tag) and stem != EXTRA:
                group, info = recording(root, stem, base)
                blocks.extend(group)
                inventory.update(info)
        print(tag, *[f"{k}={v}" for k, v in inventory.items()], "blocks", len(blocks))
        table = evaluate(base, blocks)
        print("setting both wide_only narrow_only neither | wide narrow total | narrow_minus_wide_pp")
        for key, rows in table.items():
            display(base, key, rows)
        rows = table[2]
        w, n, _ = base.summary(rows)
        cw, cn, _ = base.summary(table["wrong"])
        budget = len(blocks) * 29
        print("picks per band", budget, "unmatched wide narrow", budget - w, budget - n)
        mains.append(delta(rows))
        checks.extend((w > cw, n > cn, n - w > cn - cw, delta(table[0]) > 0, delta(table[5]) > 0))
        names = [b.stem for b in blocks]
        for label, groups in (("block", range(len(rows))), ("file", names)):
            omit = deletions(rows, groups)
            print("omit one", label, "pp", f"{float(100 * min(omit)):.4f}", f"{float(100 * max(omit)):.4f}")
            checks.append(min(omit) > 0)
        for stem in sorted(set(names)):
            subset = [r for name, r in zip(names, rows) if name == stem]
            display(base, stem, subset)
        if tag == "sw140":
            extra, info = recording(root, EXTRA, base)
            extra_rows = [counts(base, b, 2) for b in extra]
            print("extra", *[f"{k}={v}" for k, v in info.items()], "blocks", len(extra))
            display(base, EXTRA, extra_rows)
            display(base, "with_b26", rows + extra_rows)
    print("Narrow lead on both dates", verdict(mains, checks))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="28 verified FLAC/XLS pairs")
    parser.add_argument("helper", type=Path, help="pinned #5483 score.py")
    args = parser.parse_args()
    run(args.directory, norway(args.helper))
