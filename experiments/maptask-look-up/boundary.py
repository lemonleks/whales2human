"""Post hoc audit of Map Task gaze and speech boundary alignment."""
import argparse
from bisect import bisect_left
from collections import Counter
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from random import Random
from runpy import run_path
from statistics import mean
from xml.etree import ElementTree
from zipfile import ZipFile


BASE = "maptaskv2-2/Data/"
PIN = "d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416"


def read(archive, member):
    return ElementTree.fromstring(archive.read(BASE + member))


def time_us(value):
    exact = Decimal(value) * 1_000_000
    if exact != int(exact):
        raise ValueError("Source time exceeds microsecond precision")
    return int(exact)


def bounds(mark):
    return time_us(mark.get("start")), time_us(mark.get("end"))


def look_ups(segments):
    return [
        current[0] for previous, current in zip(segments, segments[1:])
        if previous[0] < previous[1] == current[0] < current[1]
        and previous[2] == "down" and current[2] == "up"
    ]


def raw_gaze(archive, dialogue):
    marks = []
    types = {f"gaze-types.xml#id(gtype_{label})": label for label in ("up", "down", "off")}
    for mark in read(archive, f"gaze/{dialogue}.f.gaze.xml"):
        if mark.tag == "look":
            links = [child.get("href") for child in mark if child.get("role") == "type"]
            marks.append((*bounds(mark), types.get(links[0]) if len(links) == 1 else None))
    return sorted(marks, key=lambda row: row[:2])


def speech(archive, dialogue):
    boundaries = set()
    audible = []
    giver_end = set()
    for role in ("g", "f"):
        for mark in read(archive, f"timed-units/{dialogue}.{role}.timed-units.xml"):
            if mark.tag not in ("tu", "sil", "noi"):
                continue
            start, end = bounds(mark)
            if start >= end:
                continue
            boundaries.update((start, end))
            word = mark.tag == "tu" and any(character.isalpha() for character in "".join(mark.itertext()))
            if mark.tag == "noi" or word:
                audible.append((start, end))
            if role == "g" and word:
                giver_end.add(end)
    return sorted(boundaries), audible, giver_end


def near(ordered, time, tolerance=100):
    index = bisect_left(ordered, time - tolerance)
    return index < len(ordered) and ordered[index] <= time + tolerance


def raw_counts(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Map Task ZIP checksum mismatch")
    totals = Counter()
    contact = []
    with ZipFile(path) as archive:
        files = set(archive.namelist())
        for row in read(archive, "corpus-resources/maptask-corpus.xml"):
            dialogue = row.get("id")
            if not all(BASE + f"gaze/{dialogue}.{role}.gaze.xml" in files for role in ("g", "f")):
                continue
            totals["dialogues"] += 1
            moves = look_ups(raw_gaze(archive, dialogue))
            boundaries, audible, giver_end = speech(archive, dialogue)
            if row.get("eyecontact") == "yes":
                contact.append((moves, boundaries))
            ends = sorted({right for _, right in audible})
            for time in moves:
                if not any(left <= time < right for left, right in audible):
                    totals["quiet"] += 1
                    totals["quiet near audible end"] += near(ends, time)
                    totals["quiet exact giver word end"] += time in giver_end
    count = sum(len(moves) for moves, _ in contact)
    aligned = sum(near(boundaries, time) for moves, boundaries in contact for time in moves)
    random = Random(2515)
    draws = []
    for _ in range(1_000):
        close = 0
        for moves, boundaries in contact:
            shift = random.choice((-1, 1)) * random.randint(50_000, 300_000)
            close += sum(near(boundaries, time + shift) for time in moves)
        draws.append(close)
    print(f"Raw adjacent marks, eye contact: {aligned}/{count} look-ups within 0.1 ms of a boundary")
    print(f"Shift control: mean {mean(draws):.3f}, range {min(draws)}–{max(draws)} of {count}")
    print(f"All {totals['dialogues']} dialogues: {totals['quiet']} quiet look-ups, "
          f"{totals['quiet near audible end']} within 0.1 ms of a word or noise end, "
          f"{totals['quiet exact giver word end']} exactly at a giver word end")


def normalized_counts(path):
    # Reuse frozen eligibility only. No matching, outcome labels or scores.
    scorer = run_path(str(Path(__file__).with_name("score.py")))
    data, _ = scorer["load"](path)
    aligned = total = 0
    shifted_issues = Counter()
    for _, _, eye, speech_tracks, gaze_tracks in data:
        if eye != "yes":
            continue
        moves = look_ups(gaze_tracks[1].segments)
        boundaries = sorted({t for track in speech_tracks for a, b, _ in track.records for t in (a, b)})
        aligned += sum(near(boundaries, t, Decimal("0.0001")) for t in moves)
        total += len(moves)
        for shift in (Decimal(-2), Decimal(2)):
            shifted = gaze_tracks[0], gaze_tracks[1].shift(shift)
            shifted_issues[shift] += sum(row.cue for row in scorer["issues"](speech_tracks, shifted, Counter()))
    print(f"Normalized gaze, eye contact: {aligned}/{total} look-ups within 0.1 ms of a boundary")
    for shift, count in sorted(shifted_issues.items()):
        print(f"Follower gaze {shift:+} s: {count} eye-contact cue issues, before matching")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    config = parser.parse_args()
    raw_counts(config.input)
    normalized_counts(config.input)
