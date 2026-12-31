"""Tables for audio_overlap.py from the files of #5023 at 6865ec9717, without any sound.

    python3 -I tools/audio-overlap/from_5023.py FOLDER ANCHORS.csv OUT

FOLDER holds encounters_roster.csv, tier3_candidates.tsv, tier3b_candidates.tsv and tier3c_files.tsv of that revision.
ANCHORS.csv is experiments/postcoda-departures/anchors.csv (#3886). OUT gets used.csv and windows.csv.

The exact start and end of each stretch of recording stands in the headers of the sound files. This program does not
fetch them. It rebuilds the stretches from the names: a file holds 30 pieces of 75 s, and a recorder with pauses is on
for four pieces, 300 s, at a time. A file can begin and end inside such a stretch, and the next file goes on with the
rest. The clock of a stretch can be a second off. The search of #5023 leaves out parts under 250 s.
"""
import csv
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
import re
import sys

PAUSE = {"continuous": 0, "5on1off": 60, "5on2off": 120, "5on5off": 300}
CONTROLS = (-5, -4, -3, -2, 2, 3, 4, 5)


def read(path, mark):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter=mark))


def begins(name):
    day, clock = re.search(r"_(\d{6})_(\d{6})\.", name).groups()
    return datetime.strptime(day + clock, "%y%m%d%H%M%S").replace(tzinfo=timezone.utc).timestamp()


def stretches(start, pause, first):
    """The stretches of the file that starts here with `first` pieces, and the start and first pieces of the next file."""
    if not pause:
        return [(start, start + 2250)], start + 2250, 4
    out, a, left, n = [], start, 30, first
    while left:
        n = min(n, left)
        out.append((a, a + 75 * n))
        a, left, last, n = a + 75 * n + pause, left - n, n, 4
    whole = last == 4
    return out, a if whole else a - pause, 4 if whole else 4 - last


def before(start, pause, first):
    """The start and first pieces of the file before."""
    if not pause:
        return start - 2250, 4
    last = 4 - first or 4                                   # pieces in its last stretch
    end = start if first < 4 else start - pause
    head = (30 - last) % 4 or 4
    return end - 2250 - pause * ((30 - last - head) // 4 + 1), head


def first_pieces(start, zero, pause):
    """How many pieces of its first stretch a file holds. zero is the start of any stretch nearby."""
    rest = (zero - start) % (300 + pause) - pause           # seconds until the next pause, or below 30 for a full one
    return round(rest / 75) if pause and 30 < rest < 270 else 4


def main(folder, anchors, out):
    roster = read(folder / "encounters_roster.csv", ",")
    near = defaultdict(list)                                # every stretch within some hours of an encounter
    for r in roster:
        zero, pause = float(r["t_block0_utc"]), PAUSE[r["duty"]]
        a = begins(r["gcs_object"])
        first = first_pieces(a, zero, pause)
        for _ in range(8):
            a, first = before(a, pause, first)
        for _ in range(17):
            some, a, first = stretches(a, pause, first)
            near[r["deployment"]] += some
    with (out / "used.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["stream", "start", "end", "purpose", "evidence", "endpoint", "source"])

        def used(r, a, b, *rest):
            w.writerow([r["deployment"], f"{a:.3f}", f"{b:.3f}", *rest])

        for name in ("tier3_candidates.tsv", "tier3b_candidates.tsv"):
            for r in read(folder / name, "\t"):
                u = float(r["utc"])
                inside = [s for s in near[r["deployment"]] if s[0] <= u < s[1]]
                if inside and inside[0][1] - inside[0][0] < 250:
                    continue
                a, b = inside[0] if inside else (u - 30, u + 30)
                used(r, max(a, u - 30), min(b, u + 30), "search", "planned", "", f"short look, {name}")
        for r in read(folder / "tier3c_files.tsv", "\t"):
            a, pause = begins(r["gcs_object"]), PAUSE[r["duty"]]
            zeros = [float(e["t_block0_utc"]) for e in roster if e["deployment"] == r["deployment"]]
            zero = min(zeros, key=lambda z: abs(z - a), default=a)
            for s in stretches(a, pause, first_pieces(a, zero, pause))[0]:
                if s[1] - s[0] >= 250:
                    used(r, *s, "search", "planned", "", "whole file, tier3c_files.tsv")
        for r in read(anchors, ","):
            u = float(r["clock_mid"])
            used(r, u - 68 * 60, u + 72 * 60, "score", "scored", "departures", "#3886 anchors.csv")
    with (out / "windows.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["stream", "start", "end", "encounter", "date", "block", "role"])
        for r in roster:
            if r["isolated"] != "1":
                continue
            zero, step = float(r["t_block0_utc"]), float(r["stride_s"])
            for k in range(-8, 7):
                a = zero + k * step
                role = "target" if k == 1 else "control" if k - 1 in CONTROLS else "history"
                w.writerow([r["deployment"], f"{a:.3f}", f"{a + 300:.3f}", r["encounter"], r["date_utc"], f"B{k:+d}", role])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:4]))
