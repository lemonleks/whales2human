"""The planned score once more, and with other rules, from the published tables. Shares no code with turned.py or who.py.   python3 recount.py"""
import csv
import gzip
import random
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
AEON = HERE.parent / "aeon"
SEASONS = {"2023": ("pace.csv", "aeon1-nec"), "2024": ("last-pace.csv", "aeon1-nec"), "georges2022": ("inner-pace.csv", "aeon2"), "georges2023": ("sides-pace.csv", "aeon2-ecs"),
           "georges2024": ("inner-pace.csv", "aeon2-ecs"), "jordan2023": ("inner-pace.csv", "aeon4-job"), "wilkinson2024": ("inner-pace.csv", "aeon5-wib"), "basin2023": ("inner-pace.csv", "aeon3-geb")}


def tracks():
    """distance in degrees to the next whale of the recording"""
    out = {}
    for season, (name, station) in SEASONS.items():
        rec = defaultdict(list)
        for r in csv.DictReader(open(AEON / name)):
            if r["station_day"][:-8] == station:
                rec[r["recording"]].append((str(int(float(r["whale"]))), float(r["bearing"])))
        for k, v in rec.items():
            for i, (w, b) in enumerate(v):
                out[season, k, w] = min((min(abs(b - c) % 360, 360 - abs(b - c) % 360) for j, (_, c) in enumerate(v) if j != i), default=999)
    return out


def spacing(peaks, strong, lead):
    v = sorted((x for x in peaks if 4.3 < x[0] < 9.0), key=lambda x: -x[1])
    return v[0] if v and v[0][1] >= strong and (len(v) == 1 or v[0][1] >= lead * v[1][1]) else None


def verdict(a, b, strong=12.0, lead=2.0, other=0.3):
    s, u = spacing(a, strong, lead), spacing(b, strong, lead)
    if s is None or u is None:
        return None
    gap = abs(s[0] - u[0])
    if gap < 0.1:
        return "one"
    trace = any(abs(x - u[0]) < 0.12 and h >= max(4, 0.15 * s[1]) for x, h in a) or any(abs(x - s[0]) < 0.12 and h >= max(4, 0.15 * u[1]) for x, h in b)
    return "two" if gap > other and not trace else "neither"


free = tracks()
gaps = {(r["season"], r["recording"], r["whale"]): {k: float(v) for k, v in r.items() if k[:5] == "under"} for r in csv.DictReader(open(HERE / "gaps.csv"))}
parts = defaultdict(dict)
for r in csv.DictReader(gzip.open(HERE / "parts.csv.gz", "rt")):
    if r["season"] in SEASONS:
        parts[r["season"], r["recording"], r["whale"], int(r["clicks"])][r["split"], int(r["part"])] = [tuple(map(float, x.split("/"))) for x in r["peaks"].split()]


def count(split, apart=25.0, short="under_0.3", few=0.05, least=150, reps=2000, **rule):
    days = defaultdict(lambda: [0, 0, 0])
    for (s, k, w, n), p in parts.items():
        if n >= least and free[s, k, w] > apart and gaps[s, k, w][short] < few:
            v = verdict(p[split, 0], p[split, 1], **rule)
            if v:
                days[s, k.split(".")[1][:8]][("one", "neither", "two").index(v)] += 1
    d = list(days.values())
    rng = random.Random(1)
    b = []
    for _ in range(reps):
        x = rng.choices(d, k=len(d))
        b.append(sum(y[2] for y in x) / max(sum(y[0] for y in x), 1))
    b.sort()
    one, no, two = (sum(y[i] for y in d) for i in range(3))
    return f"one {one:3d}, neither {no:2d}, two {two:2d}, r {two / one:5.1%} ({b[int(.025 * reps)]:4.1%} to {b[int(.975 * reps)]:5.1%})"


if __name__ == "__main__":
    for lab, o in (("as planned", {}), ("no other whale within 15 degrees", dict(apart=15.0)), ("within 40 degrees", dict(apart=40.0)), ("nobody else in the recording", dict(apart=998.0)),
                   ("fewer than 2% short gaps", dict(few=0.02)), ("fewer than 10%", dict(few=0.10)), ("gaps under 0.25 s", dict(short="under_0.25")), ("gaps under 0.35 s", dict(short="under_0.35")),
                   ("240 clicks or more", dict(least=240)), ("height 9 is enough", dict(strong=9.0)), ("height 18", dict(strong=18.0)), ("two whales from 0.2 ms", dict(other=0.2)), ("lead 1.5 is enough", dict(lead=1.5))):
        print(f"{lab:34s} by time: {count('time', **o)} | by loudness: {count('loudness', **o)}")
    everything = dict(parts)
    for lab, names in (("2023 to 2025, the entrance", ["2023", "2024"]), ("2023, the entrance", ["2023"]), ("2024 to 2025, the entrance", ["2024"]), ("inside the Gulf", [s for s in SEASONS if s[:3] != "202"])):
        parts.clear()
        parts.update({k: v for k, v in everything.items() if k[0] in names})
        print(f"{lab:34s} by time: {count('time')} | by loudness: {count('loudness')}")
