"""Locate the far-field example of T-2584. Local files only."""
import argparse
from hashlib import sha256
from pathlib import Path
import runpy
import struct
import sys
import wave
from xml.etree import ElementTree as ET

import numpy as np
import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import checked, locate, OLD, require, SHIFT

FAR = "da17d763268a7f7387e2df9242e61693e4a5dcd219d22d4c8faf43a941707801"
PINS = "db6ff83fa584b64b95402599f35b02c0ce2da0d4b20e7f33dbc8251d7760fc7a"
SOURCE = "CETI22-027"
FS = 96000


def manifest(folder):
    m = checked(folder / "paired-opening.sha256", PINS, text=True)
    pins = {}
    for line in m.read_text().splitlines():
        h, name = line.split(maxsplit=1)
        if name.startswith("Remote/"):
            pins[Path(name).name] = h
    require(len(pins) == 66, "Unexpected S62R inventory")
    return pins


def read_wav(path, digest, channels):
    checked(path, digest)
    with wave.open(str(path)) as w:
        require((w.getframerate(), w.getsampwidth(), w.getnchannels()) ==
                (FS, 2, channels), "Check WAV format")
        pcm = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
        return pcm.reshape(w.getnframes(), channels)


def metadata(path):
    date, tracks = None, None
    with path.open("rb") as f:
        f.seek(12)
        while header := f.read(8):
            kind, n = struct.unpack("<4sI", header)
            start = f.tell()
            if kind == b"bext":
                date = f.read(n)[320:330].decode("ascii")
            elif kind == b"iXML":
                xml = ET.fromstring(f.read(n).split(b"\0")[0])
                tracks = [(int(t.findtext("INTERLEAVE_INDEX")),
                           int(t.findtext("CHANNEL_INDEX")), t.findtext("NAME"))
                          for t in xml.findall("TRACK_LIST/TRACK")]
            f.seek(start + n + n % 2)
    require(date and tracks, "Missing header fields")
    print("Header origin date, interleaved index, channel index, name", date, tracks)


def read_sheet(path, digest):
    # Remote sheets start in cell A1, with no row size or role column.
    with xlrd.open_workbook(str(checked(path, digest))) as w:
        s = w.sheet_by_index(0)
        rows = [tuple(v for v in s.row_values(i) if v != "") for i in range(s.nrows)]
    for r in rows:
        require(r and all(t > 0 and np.isfinite(t) for t in r) and
                all(a < b for a, b in zip(r, r[1:])), "Unexpected times")
    return rows


def best(peaks, times):
    """Largest number of detected peaks within 5 ms of distinct sheet marks."""
    # The detector leaves >10 ms between peaks. A mark therefore cannot
    # match two peaks. Coalesce nearby worksheet windows, so even repeated
    # annotations give just one vote per peak. Count intersecting closed
    # intervals of possible translations by sweeping the left endpoints.
    require(all(b - a > FS // 100 for a, b in zip(peaks, peaks[1:])), "Spacing")
    # Use exact integers. Every stored float has a power-of-two denominator.
    unit = max(t.as_integer_ratio()[1] for t in times)
    half = unit * FS // 200
    spans = []
    for t in sorted(set(times)):
        center = int(t * unit) * FS
        if spans and center - half <= spans[-1][1]:
            spans[-1] = spans[-1][0], center + half
        else:
            spans.append((center - half, center + half))
    starts = sorted(a - p * unit for p in peaks for a, _ in spans)
    ends = sorted(b - p * unit for p in peaks for _, b in spans)
    count = expired = 0
    for i, a in enumerate(starts, start=1):
        while ends[expired] < a:
            expired += 1
        count = max(count, i - expired)
    return count


def survey(x, picker, root, pins):
    p = [round(v * FS) for v in picker(FS, x.astype(float) / 32768)]
    reverse = [len(x) - 1 - v for v in p[::-1]]
    records = []
    for file, pin in sorted(pins.items()):
        if file.endswith(".xls"):
            rows = read_sheet(root / file, pin)
            times = [v for r in rows for v in r]
            records.append((best(p, times), best(reverse, times), file))
    require(len(records) == 33, "Missing sheets")
    rival = max(r for _, r, _ in records)
    leads = [file for score, _, file in records if score >= max(20, rival + 10)]
    print("Survey sheets and peaks", len(records), len(p))
    print("Top matches and corresponding reverse scores", sorted(records, reverse=True)[:3])
    print("Best reversal and passing worksheets", rival, leads)
    require(leads == [SOURCE + ".xls"], "Check the source selection")


def exact_link(x, path, digest):
    y = read_wav(path, digest, 2)
    metadata(path)
    print("Query frames and SHA256 of s16le PCM", len(x), sha256(x.tobytes()).hexdigest())
    print("Parent frames", len(y))
    changed = x.copy()
    changed[len(x) // 2] ^= 1
    matches = []
    for j, v in enumerate(y.T, start=1):
        buf = v.tobytes()
        for name, q in (("original", x), ("reversed", x[::-1]), ("changed", changed)):
            offsets = locate(buf, q.tobytes())
            print("Channel, query, starts", j, name, offsets)
            if name == "original":
                for k in offsets:
                    require(np.array_equal(x, v[k:k + len(x)]), "Array mismatch")
                    matches.append((j, k))
            else:
                require(not offsets, "Negative control match")
    require(len(matches) == 1, "Expected one exact match in this recording")
    j, start = matches[0]
    print("Channel, start and exclusive stop", j, start, start + len(x))
    return start


def hits(sheet, picked, tol_ms):
    """Maximum one-to-one matching, both arrays in seconds."""
    from scipy.optimize import linear_sum_assignment
    if not len(sheet) or not len(picked):
        return [0] * len(SHIFT)
    scores = []
    for delta in SHIFT:
        dist = sheet[:, None, :] + delta / 1000 - picked[None, :, :]
        eligible = np.max(np.abs(dist), axis=2) <= tol_ms / 1000 + 1e-12
        i, j = linear_sum_assignment(eligible.astype(int), maximize=True)
        scores.append(int(eligible[i, j].sum()))
    return scores


def compare(x, start, rows, code):
    print("Worksheet groups and marks", len(rows), sum(map(len, rows)))
    all_times = sorted(t for r in rows for t in r)
    selected = []
    for shift in (-1, 0, 1):
        low, high = start + shift, start + len(x) + shift
        full = [r for r in rows if low <= r[0] * FS and r[-1] * FS < high]
        inside = [v for v in all_times if low <= v * FS < high]
        partial = sum(any(low <= v * FS < high for v in r) for r in rows) - len(full)
        print("Offset in samples, complete, partial, marks", shift, len(full), partial, len(inside))
        selected.append((full, inside))
    full, inside = selected[1]
    require(all(s == selected[1] for s in selected), "Unstable boundaries")
    marks = np.array(inside) - start / FS
    edges = np.array([(r[0], r[-1]) for r in full]) - start / FS
    y = x[:30 * FS].astype(float) / 32768
    sets = [("energy", np.asarray(code["detect"](FS, y))),
            ("slope", np.asarray(code["observe"](FS, y)))]
    print("Picker, peaks, tolerance ms, matches at 0 / -50 / +50 ms")
    for name, t in sets:
        for tol in (2, 5):
            print(name, len(t), tol, *hits(marks[:, None], t[:, None], tol))
    print("Input, gap ms, groups, both endpoints within 5 ms at 0 / -50 / +50 ms")
    for name, t in sets + [("sheet", marks)]:
        for gap in (150, 250, 400):
            proposed = np.array(code["intervals"](t, gap / 1000))
            print(name, gap, len(proposed), *hits(edges, proposed, 5))


def tests():
    p = [0, 1920, 3840]
    require(best(p, [.125, .125, .145, .165]) == 3, "Shift")
    require(best(p, [.125, .126, .127]) == 1, "Cluster")
    require(best(p, [.125, .125, .125]) == 1, "Repeats")
    # Exact doubling from a tangency of the two closed 5 ms windows.
    require(best([0, 2040], [.125, .15625]) == 2, "Tolerance boundary")
    require(best([0, 2039], [.125, .15625]) == 1, "Beyond boundary")
    rows = np.array([[1., 2.], [2., 3.]])
    require(hits(rows, rows, 5) == [2, 0, 0], "Assignment")


if __name__ == "__main__":
    tests()
    parser = argparse.ArgumentParser()
    parser.add_argument("far", type=Path)
    parser.add_argument("remote", type=Path)
    parser.add_argument("--survey", action="store_true")
    parser.add_argument("--experiments", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--old", type=Path)
    args = parser.parse_args()
    pins = manifest(args.experiments)
    old = args.old or args.experiments / "blind-clip-edges" / "continuous.py"
    code = runpy.run_path(str(checked(old, OLD, text=True)))
    x = read_wav(args.far, FAR, 1)[:, 0]
    if args.survey:
        survey(x, code["detect"], args.remote, pins)
    start = exact_link(x, args.remote / (SOURCE + ".WAV"), pins[SOURCE + ".WAV"])
    rows = read_sheet(args.remote / (SOURCE + ".xls"), pins[SOURCE + ".xls"])
    compare(x, start, rows, code)
