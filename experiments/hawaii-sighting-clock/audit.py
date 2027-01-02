"""Reconcile three linked HICEAS sightings with nominal audio coverage."""

import csv
import sys
from bisect import bisect_right
from datetime import datetime, timedelta
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inputs import CASES, ROOT, inputs, selected

PAD = timedelta(seconds=60)


def visual_time(cache, cruise, detection, sighting):
    """Use only the two time columns of the original GPS log."""
    offset = timedelta(seconds=round((detection[1] - detection[0]).total_seconds()))
    day = datetime.strptime(sighting[0], "%m/%d/%Y").date()
    local = datetime.combine(day, sighting[1])
    ship = "Sette" if cruise == 1706 else "Lasker"
    fixes = []
    with (cache / f"{ship}.csv").open(newline="") as src:
        reader = csv.reader(src)
        next(reader)
        for utc, wall, *_ in reader:
            if wall.partition(" ")[0] == sighting[0]:
                u, w = (datetime.strptime(t, "%m/%d/%Y %H:%M:%S") for t in (utc, wall))
                if abs(w - local) <= PAD:
                    fixes.append((w - local, u - w))
    before = max((x for x in fixes if x[0] <= timedelta()), default=None)
    after = min((x for x in fixes if x[0] >= timedelta()), default=None)
    if not before or not after or before[1] != offset or after[1] != offset:
        raise ValueError(f"{cruise}: unresolved visual clock")
    print(f"  local +{offset} = {local + offset} UTC, GPS offsets from sighting (s)",
          int(before[0].total_seconds()), int(after[0].total_seconds()))
    return local + offset


def duration(header):
    if len(header) != 42 or header[:4] != b"fLaC" or header[4] & 127 or header[5:8] != b"\0\0\x22":
        raise ValueError("Invalid STREAMINFO")
    stream = int.from_bytes(header[18:26], "big")
    rate = stream >> 44
    channels = 1 + ((stream >> 41) & 7)
    frames = stream & ((1 << 36) - 1)
    if rate == 500_000 and channels == 6 and frames:
        return timedelta(microseconds=frames * 2)
    return None


def union(spans, slack=timedelta()):
    result = []
    for a, b in sorted(spans):
        if result and a <= result[-1][1] + slack:
            result[-1] = (result[-1][0], max(result[-1][1], b))
        else:
            result.append((a, b))
    return result


def file_times(book, cruise, minutes, headers):
    arrays = list(book[f"{cruise}_Array"].iter_rows(min_row=2, values_only=True))
    files = {}
    for row in minutes:
        stem = row["file"]
        t = datetime.strptime(stem, f"{cruise}_%Y%m%d_%H%M%S_%f")
        valid = any(a[2] and a[2] <= t <= a[3] and
                    all(isinstance(d, (int, float)) for d in a[6:18:2]) for a in arrays)
        length = duration(headers[stem])
        if not (valid and length):
            print(f"  excluded {stem}, array={valid}, duration={length}")
        files[int(row["start"])] = (t, t + length if valid and length else None, stem)
    if len(files) != len(minutes):
        raise ValueError("Ambiguous minute start")
    return files


def endpoint(files, starts, seconds):
    pos = bisect_right(starts, seconds) - 1
    if pos < 0:
        return None
    t, end, _ = files[starts[pos]]
    stamp = t + timedelta(seconds=seconds - starts[pos])
    return stamp if end and stamp < end else None


def covers(spans, start, end):
    return any(a <= start - PAD and end + PAD <= b for a, b in spans)


def report(rows, files, detection, point, spans, excerpt):
    starts = sorted(files)
    unmapped = 0
    inside = []
    for r in rows:
        a, b = (endpoint(files, starts, float(r[k])) for k in ("start", "end"))
        if a is None or b is None or b < a:
            unmapped += 1
        elif detection[1] <= a and b <= detection[2]:
            inside.append((a, b))

    def gap(pair):
        a, b = pair
        return max(a - point, point - b, timedelta())

    buffered = [(a, b) for a, b in inside if covers(spans, a, b)]
    hits = sum(gap(pair) <= PAD for pair in buffered)
    possible = sum(gap(pair) <= 2 * PAD for pair in buffered)
    short = sum(covers(excerpt, a, b) for a, b in buffered)
    print(f"rows={len(rows)} unmapped={unmapped} in_detection={len(inside)} "
          f"buffered={len(buffered)} in_#55={short} near={hits} possible={possible}")
    if buffered:
        nearest = min(buffered, key=lambda pair: (gap(pair), pair[0]))
        radius = min(max(point - a, b - point) + PAD for a, b in buffered)
        print("    closest UTC", *(t.time() for t in nearest),
              f"gap={gap(nearest).total_seconds():.4f}s radius={radius.total_seconds():.4f}s")
    # Post hoc. File labels sometimes move by one millisecond at a boundary.
    bridged = union(spans, timedelta(milliseconds=1))
    print("    sensitivity: buffered bridging 1 ms", sum(covers(bridged, a, b) for a, b in inside),
          "near without coverage requirement", sum(gap(pair) <= PAD for pair in inside))
    return bool(hits)


def main(cache):
    minutes, headers = inputs(cache)
    codas = selected("hawaii-codas.csv")
    groups = selected("hawaii-codas-encounters.csv")
    old = {Path(line.split()[1]).stem for line in (ROOT / "pacific-arrival.sha256").read_text().splitlines()}
    book = openpyxl.load_workbook(cache / "dclde.xlsx", read_only=True, data_only=True)
    counts = {"all": 0, "screen": 0}
    for key, (ship, number, visual, field) in CASES.items():
        print(key, field, f"detection {number} / sighting {visual}")
        group, = (r for r in groups if r["encounter"] == key)
        if (group["field_encounter"] != field or int(group["cruise"]) != ship or
                str(number) not in group["detections"].split()):
            raise ValueError("Wrong field encounter")
        sheet = "1706_OdontocetesDetections" if ship == 1706 else "1705_OdontoceteDetections"
        matches = [r for r in book[sheet].values if r[3:5] == (number, visual) and 46 in r[12:15]]
        sightings = [r for r in book[f"{ship}_VisualSightings"].values if r[2:4] == (visual, 46)]
        if len(matches) != 1 or len(sightings) != 1:
            raise ValueError(f"{key}: unresolved species or ID link")
        detection = matches[0]
        point = visual_time(cache, ship, detection, sightings[0])
        files = file_times(book, ship, [m for m in minutes if m["encounter"] == key], headers)
        valid = [(a, b) for a, b, _ in files.values() if b]
        spans = union(valid)
        short = [(a, b) for a, b, stem in files.values() if b and stem in old]
        if len(short) != 5:
            raise ValueError(f"{key}: incomplete #55 excerpt")
        print(f"  valid={len(valid)}/{len(files)} spans={len(spans)} #55_files={len(short)}")
        rows = [r for r in codas if r["encounter"] == key]
        screen = [r for r in rows if float(r["likely"]) >= .5 and "endfire" not in r["flags"].split()]
        for label, subset in [("all", rows), ("screen", screen)]:
            print(" ", label, end=" ")
            counts[label] += report(subset, files, detection, point, spans, union(short))
    book.close()
    print(f"Linked sightings={len(CASES)}, near a buffered row={counts['all']}, screened={counts['screen']}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
