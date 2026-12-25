"""Whose position do the Sperm Whale Seismic Study surface notes give?

Usage: python3 -I ship.py FOLDER
FOLDER holds the four ship logs and the GBIF pages named in README.md.
Prints counts and distances only, never a position. Standard library only.
"""
import bisect
import datetime as dt
import hashlib
import json
import math
import pathlib
import re
import statistics
import sys

LOGS = {  # year: (file, SHA-256)
    2002: ("s2s_underway.txt", "6c3780ee71eff540be984e9a292746070c1498f873479eabcfacfcb522ee2070"),
    2003: ("s3s_underway.txt", "fbf6e29781b133b346ec24c5ea044ae6fa098b6c4f2a006cca58424c49d04d0d"),
    2004: ("s4s_underway.txt", "0129faf0c28dc490c1674cce72bbe2c3658f0d27328e39b9b3d39d5b7c097ec6"),
    2005: ("s5s_underway.txt", "0fd3886e2efb72a87589dd1bf8362e2b031cb51a30a6b8b2f5eab7354e4f3cd4"),
}
# GBIF adds the day of access to every page, so the hash is taken over the fields used here.
NOTES = {
    "904": "da37c350c2ff3db50cd2580d32dcbf1593f33164e378d91f946902765fbae75c",
    "905": "b06182b8f9db20886fb0b081f2cb818c8f4d76ad8c0a05a60920728b583efb78",
}
LINE = re.compile(r"\s*(\d\d)/(\d\d)/(\d{4})\s+(\d\d):(\d\d):(\d\d)\s+(-?[\d.]+)\s+(-?[\d.]+)\s")
UTC = dt.timezone.utc
NEAR = 150        # metres: the log's three decimals alone can move a point by up to 74 m
LONGEST_GAP = 600  # seconds between two log lines that may be joined by a straight line


def metres(a, b):
    (la1, lo1), (la2, lo2) = a, b
    p, q = math.radians(la1), math.radians(la2)
    h = (math.sin((q - p) / 2) ** 2
         + math.cos(p) * math.cos(q) * math.sin(math.radians(lo2 - lo1) / 2) ** 2)
    return 2 * 6371008.8 * math.asin(math.sqrt(h))


def read_log(path, digest):
    raw = path.read_bytes()
    print(f"  {path.name}: SHA-256 {'as expected' if hashlib.sha256(raw).hexdigest() == digest else 'DIFFERS'}")
    points = {}
    for line in raw.decode("latin1").splitlines():
        m = LINE.match(line)
        if m:
            mo, d, y, h, mi, s = map(int, m.groups()[:6])
            points[dt.datetime(y, mo, d, h, mi, s, tzinfo=UTC).timestamp()] = (float(m[7]), float(m[8]))
    times = sorted(points)
    return times, [points[t] for t in times]


def read_notes(folder, name):
    rows = {}
    for page in sorted(folder.glob(f"{name}-*.json")):
        for r in json.loads(page.read_text())["results"]:
            rows[r["occurrenceID"]] = r
    out, used = [], []
    for key, r in sorted(rows.items()):
        used.append("|".join(str(r.get(k)) for k in (
            "occurrenceID", "species", "verbatimEventDate", "eventTime", "decimalLatitude", "decimalLongitude")))
        if r.get("species") != "Physeter macrocephalus":
            continue
        t = dt.datetime.fromisoformat(r["verbatimEventDate"][:19])
        if name == "905":  # local day and hour here; eventTime ends in Z and is UTC
            z = dt.datetime.strptime(r["eventTime"], "%H:%M:%SZ").time()
            whole = dt.datetime.combine(t.date(), z)
            t = whole if whole >= t else whole + dt.timedelta(days=1)
            offsets.add((t - dt.datetime.fromisoformat(r["verbatimEventDate"][:19])).total_seconds() / 3600)
        out.append((t.replace(tzinfo=UTC).timestamp(), t.year, (r["decimalLatitude"], r["decimalLongitude"])))
    digest = hashlib.sha256("\n".join(used).encode()).hexdigest()
    print(f"  table {name}: {len(rows)} rows, {len(out)} of sperm whales, SHA-256 of the fields used {digest[:16]} "
          f"{'as expected' if digest == NOTES[name] else 'DIFFERS ' + digest}")
    return out


def ship_at(log, t):
    times, places = log
    i = bisect.bisect_right(times, t)
    if i == 0 or i == len(times) or times[i] - times[i - 1] > LONGEST_GAP:
        return None
    f = (t - times[i - 1]) / (times[i] - times[i - 1])
    return tuple(a + f * (b - a) for a, b in zip(places[i - 1], places[i]))


def distances(notes, logs, hours=0):
    out = []
    for t, year, place in notes:
        ship = ship_at(logs[year], t + 3600 * hours)
        if ship:
            out.append(metres(ship, place))
    return out


offsets = set()

if __name__ == "__main__":
    folder = pathlib.Path(sys.argv[1])
    print("Inputs")
    logs = {y: read_log(folder / f, digest) for y, (f, digest) in LOGS.items()}
    notes = read_notes(folder, "904") + read_notes(folder, "905")
    print(f"  table 905: UTC minus local time, hours: {sorted(offsets)}")

    print("\nDistance from each note's position to the ship at the same time")
    print("year  notes  with ship log  within 150 m  median m  95% below m  farthest km")
    for label, years in [(y, [y]) for y in LOGS] + [("all", list(LOGS))]:
        some = [n for n in notes if n[1] in years]
        d = sorted(distances(some, logs))
        near = sum(x <= NEAR for x in d)
        print(f"{label}  {len(some):5}  {len(d):13}  {near:5} ({near / len(d):5.1%})  {statistics.median(d):8.0f}"
              f"  {d[int(.95 * len(d))]:11.0f}  {d[-1] / 1000:11.1f}")
    d = distances(notes, logs)
    print("notes farther than 150 m, 1 km, 5 km:", *(sum(x > k for x in d) for k in (NEAR, 1000, 5000)))

    print("\nSame, with the clock of the notes moved: median km, and share within 150 m")
    for h in (-6, -5, -1, 0, 1, 5, 6):
        cells = []
        for y in LOGS:
            d = distances([n for n in notes if n[1] == y], logs, h)
            cells.append(f"{y} {statistics.median(d) / 1000:6.2f} {sum(x <= NEAR for x in d) / len(d):6.1%}")
        print(f"{h:+d} h   " + "   ".join(cells))

    print("\nWere the clocks off by minutes? One shift for a whole day, within 10 minutes; days that need 60 s or more")
    days = {}
    for n in notes:
        days.setdefault(dt.datetime.fromtimestamp(n[0], UTC).date(), []).append(n)
    on_track = 0
    for day, some in sorted(days.items()):
        shift = min(range(-600, 601, 10), key=lambda s: statistics.median(distances(some, logs, s / 3600)))
        shift = shift if abs(shift) >= 60 else 0
        before, after = (sum(x <= NEAR for x in distances(some, logs, s / 3600)) for s in (0, shift))
        on_track += after
        if shift:
            print(f"{day}  {shift:+d} s  {len(some)} notes, within 150 m: {before} before, {after} after")
    print(f"{len(days)} days in all; with these shifts {on_track} of {len(notes)} notes lie within 150 m of the ship")

    print("\nTwo notes in a row, at most two minutes apart: how far apart are they?")
    notes.sort()
    apart, sailed = [], []
    for a, b in zip(notes, notes[1:]):
        if b[0] - a[0] <= 120 and a[1] == b[1]:
            p, q = ship_at(logs[a[1]], a[0]), ship_at(logs[b[1]], b[0])
            if p and q:
                apart.append(metres(a[2], b[2]))
                sailed.append(metres(p, q))
    print(f"{len(apart)} pairs, median {statistics.median(apart):.0f} m between the notes, "
          f"{statistics.median(sailed):.0f} m sailed by the ship in the meantime")
