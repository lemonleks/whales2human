"""Were hunting whales about? Hours with a sperm whale train at the seabed recorder nearest to each array, and what the array's tracker found.

    python nearby.py FOLDER      FOLDER: edges- and whales-slope2018.csv. Tracks are counted before any is left out

Trains: deep-gulf/trains.csv.gz of @abarsegov, about two minutes of every hour. A train is taken for a whale if it is at a hunting pace (0.35 to 1.2 s)
and the spacing of the pulses inside its clicks, 2 to 8 ms, stands out clearly (peak 6 or more). S7 lies 5.5 km from Slope, S6 13 km from Canyon."""
import csv
import gzip
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
GULF = HERE.parent / "gulf-pace"
when = lambda s, f: datetime.strptime(s, f).replace(tzinfo=timezone.utc).timestamp()
arr = lambda s: when(s, "%Y_%m%d_%H%M%S")


def trains(dep):
    out = {}
    with gzip.open(HERE.parent / "deep-gulf" / "trains.csv.gz", "rt") as f:
        for q in csv.DictReader(f):
            if q["recorder"] == dep and 0.35 <= float(q["pace"]) <= 1.2 and float(q["peak"]) >= 6 and 2 <= float(q["spacing"]) <= 8:
                t = when(q["file"], "%Y%m%d_%H%M%SZ")
                out[t] = out.get(t, 0) + 1
    return out


def tell(name, near, cover, tracks):
    """hours: whale trains by file at the seabed. cover: spans of the array. tracks: first and last moment"""
    inside = {t: n for t, n in near.items() if any(a <= t <= b for a, b in cover)}
    hours = sum(b - a for a, b in cover) / 3600
    tracks = [(a, b) for a, b in tracks if any(x <= a < y for x, y in cover)]
    held = sum(any(a - 1800 <= t <= b + 1800 for a, b in tracks) for t in inside)
    print(f"{name}: {hours:.0f} hours of the array, {len(tracks)} tracks. In {len(inside)} of these hours the recorder nearby has a whale train "
          f"({100 * len(inside) / hours:.1f} in 100), in {held} of them the array has a track within half an hour")
    d = {}
    for t in inside:
        k = datetime.fromtimestamp(t, timezone.utc).strftime("%m%d")
        d[k] = d.get(k, 0) + 1
    print("   by day:", " ".join(f"{k}:{v}" for k, v in sorted(d.items())))


if __name__ == "__main__":
    folder = sys.argv[1]
    cover = [(arr(q["file"]), int(q["end"])) for q in csv.DictReader(open(f"{folder}/edges-slope2018.csv"))]
    T = [(float(q["first"]), float(q["last"])) for q in csv.DictReader(open(f"{folder}/whales-slope2018.csv"))]
    tell("Slope and S7", trains("dep01_s7"), cover, T)
    starts = sorted(arr(q["file"].rsplit("/", 1)[1][5:-5]) for q in csv.DictReader(open(GULF / "inputs.csv")) if "2018_canyon" in q["file"])
    C = [(a, min(b, a + 13743)) for a, b in zip(starts, starts[1:] + [starts[-1] + 13743])]
    T = [(float(q["first"]), float(q["last"])) for s in ("canyon2018", "rest2018") for q in csv.DictReader(open(GULF / f"whales-{s}.csv"))]
    near = trains("dep01_s6")
    tell("Canyon and S6, same dates as Slope", near, [(a, b) for a, b in C if any(x < b and a < y for x, y in cover)], T)
    tell("Canyon and S6, all", near, C, T)
