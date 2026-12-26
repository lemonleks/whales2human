"""Blind, visit-blocked test of tagged sperm whale directions. See plan.md."""

import argparse
import bisect
import csv
import gzip
import json
import math
import os
import random
import re
import subprocess
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from itertools import product
from pathlib import Path
from statistics import mean
from typing import NamedTuple
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
LISTEN = HERE.parent / "whale-minutes"
MINUTES = Path.home() / "whales2human-inputs/heard/known-whales/minutes.csv"
ARCHIVE = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
LIST_OBJECTS = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?"
RECORDERS = ("VAC2018-510", "VAC2019-510")
STAMP = "%Y%m%dT%H%M%SZ"
DAY = timedelta(days=1)
WINDOW = timedelta(minutes=40)
CADENCE = timedelta(minutes=20)
LOT_SEED = 5102019
DRAW_SEED = 5102020
MAX_RECORDINGS = 4000
DRAWS = 10_000
VERDICT_P = 0.006


def rows(path):
    op = gzip.open if path.suffix == ".gz" else open
    with op(path, "rt", encoding="utf-8-sig", newline="") as handle:
        yield from csv.DictReader(handle)


def utc(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00")).astimezone(UTC)


def stamp(text):
    return datetime.strptime(text, STAMP).replace(tzinfo=UTC)


def archive_files(prefix):
    query = {"prefix": prefix, "fields": "nextPageToken,items(name,md5Hash,size)"}
    while True:
        with urlopen(LIST_OBJECTS + urlencode(query), timeout=30) as reply:
            page = json.load(reply)
        for item in page.get("items", ()):
            name = Path(item["name"]).name
            if re.fullmatch(r"AMAR510\.\d{8}T\d{6}Z\.flac", name):
                yield stamp(name.split(".")[1]), [item["name"], item["md5Hash"], int(item["size"])]
        if "nextPageToken" not in page:
            break
        query["pageToken"] = page["nextPageToken"]


def flac_duration(part):
    # STREAMINFO contains the sample rate and the exact sample count in the same 64-bit field.
    request = Request(ARCHIVE + quote(part[0]), headers={"Range": "bytes=0-41"})
    with urlopen(request, timeout=30) as reply:
        data = reply.read(42)
    if len(data) != 42 or data[:4] != b"fLaC" or data[4] & 127 or data[5:8] != b"\x00\x00\x22":
        raise ValueError(f"Not a FLAC STREAMINFO block: {part[0]}")
    bits = int.from_bytes(data[18:26], "big")
    rate, channels, samples = bits >> 44, ((bits >> 41) & 7) + 1, bits & ((1 << 36) - 1)
    if rate != 16000 or channels != 4 or not 0 < samples <= rate * CADENCE.total_seconds():
        raise ValueError(f"Unexpected FLAC stream: {part[0]}, {rate=}, {channels=}, {samples=}")
    return timedelta(seconds=samples / rate)


def before(starts, times):
    """Recordings that could overlap a window's left edge; none spans a whole cadence."""
    for t in times:
        edge = t - WINDOW
        yield from starts[bisect.bisect_right(starts, edge - CADENCE) : bisect.bisect_left(starts, edge)]


def window(starts, ends, t):
    edge = t - WINDOW
    past = [s for s in before(starts, [t]) if ends[s] > edge]
    return past + starts[bisect.bisect_left(starts, edge) : bisect.bisect_right(starts, t + WINDOW)]


def visit_groups(fixtures):
    visits = []
    for r, day in sorted(fixtures):
        if not visits or visits[-1][0] != r or day - visits[-1][1][-1] > 2 * DAY:
            visits.append((r, []))
        visits[-1][1].append(day)
    return visits


def shift_lot(days, visit):
    excluded = {day + i * DAY for day in days for i in (-1, 0, 1)}
    return [i for i in range(-28, 29) if abs(i) >= 4 and all(day + i * DAY not in excluded for day in visit)]


def clock_offsets(table_dir):
    return {row["recorder"]: timedelta(seconds=float(row["clock"])) for row in rows(table_dir / "ships.csv") if row["recorder"] in RECORDERS}


def make_files(minutes_path, out):
    fixtures = defaultdict(lambda: defaultdict(list))
    all_days = set()
    known_ends = {}
    for row in rows(minutes_path):
        t = utc(row["utc"])
        all_days.add(t.date())
        r = row["deployment"]
        if r not in RECORDERS:
            continue
        fixtures[r, t.date()][t].append(row["id"])
        if row["all_expected_files_found"] == "yes":
            known_ends[r, utc(row["recording_start_utc"])] = utc(row["recording_end_utc"])
    folders = {r["recorder"]: r["folder"] for r in rows(HERE.parent / "start-stop/inputs.csv") if r["recorder"] in RECORDERS}
    recordings = {r: dict(archive_files(folders[r])) for r in RECORDERS}
    starts = {r: sorted(rs) for r, rs in recordings.items()}
    clocks = clock_offsets(LISTEN)
    visits = [
        (r, days, [fixtures[r, day] for day in days], [0, *shift_lot(all_days, days)])
        for r, days in visit_groups(fixtures)
    ]
    edges = {
        (r, s)
        for r, _, groups, shifts in visits
        for i in shifts
        for s in before(starts[r], (t + i * DAY + clocks[r] for group in groups for t in group))
        if (r, s) not in known_ends
    }
    edges = sorted(edges)
    with ThreadPoolExecutor(12) as pool:
        durations = pool.map(flac_duration, (recordings[r][s] for r, s in edges))
        known_ends.update(((r, s), s + duration) for (r, s), duration in zip(edges, durations, strict=True))
    lot = random.Random(LOT_SEED)
    focal, blocks, alternatives = set(), [], []
    for r, days, groups, shifts in visits:
        times = [sorted(group) for group in groups]
        ends = {s: known_ends[r, s] for s in starts[r] if (r, s) in known_ends}
        options = {}
        for i in shifts:
            clips = [[window(starts[r], ends, t + i * DAY + clocks[r]) for t in date_times] for date_times in times]
            if i and not all(parts for day in clips for parts in day):
                continue
            names = {(r, start) for day in clips for parts in day for start in parts}
            slots = [[[s.strftime(STAMP) for s in parts] for parts in day] for day in clips]
            options[str(i)] = (names, slots)
        home, slots = options.pop("0")
        focal.update(home)
        blocks.append({
            "recorder": r,
            "days": [day.isoformat() for day in days],
            "fixes": [[[t.isoformat(), group[t]] for t in date_times] for group, date_times in zip(groups, times, strict=True)],
            "windows": {"0": slots},
        })
        alternatives.append(iter(lot.sample(list(options.items()), len(options))))
    take = focal.copy()
    for _ in range(16):
        for visit, options in zip(blocks, alternatives, strict=True):
            for i, (names, slots) in options:
                if len(take | names) <= MAX_RECORDINGS:
                    take.update(names)
                    visit["windows"][i] = slots
                    break
    for visit in blocks:
        days = visit["days"]
        shifts = sorted(map(int, visit["windows"]))
        print(f'{visit["recorder"]} {days[0]}–{days[-1]}: {len(shifts) - 1} shifts {shifts}', flush=True)
    take_rows = [[r, Path(recordings[r][s][0]).name, [recordings[r][s]]] for r, s in sorted(take)]
    out.write_text(json.dumps({"take": take_rows, "leave": [], "visits": blocks}, separators=(",", ":")) + "\n", encoding="utf-8")
    size = sum(part[2] for _, _, [part] in take_rows)
    print(f"{len(take)} distinct recordings: {len(focal)} focal, {len(take - focal)} control only; {size / 1e9:.2f} GB")


class Fix(NamedTuple):
    id: str
    bearing: float
    metres: float
    error: float | None


class Track(NamedTuple):
    utc: datetime
    bearing: float
    metres: float | None = None
    pulses: float | None = None
    uneven: float | None = None


class Effect(NamedTuple):
    excess: float
    raw: float


class Match(NamedTuple):
    nearest: float | None
    effect: Effect | None
    hits: tuple[Track, ...]


def compass(bearing, north):
    return (bearing - north) % 360


def gap(a, b):
    return abs((a - b + 180) % 360 - 180)


def angle(error, seconds, metres):
    spread = (error + 1.5 * abs(seconds)) / metres if metres else 1
    return math.degrees(math.asin(min(1, spread))) + 5


def assess(fix, t, tracks):
    nearest, n, expected, hits = None, 0, 0.0, []
    for tr in tracks:
        seconds = abs((tr.utc - t).total_seconds())
        if seconds > WINDOW.total_seconds():
            continue
        miss = gap(tr.bearing, fix.bearing)
        nearest = miss if nearest is None else min(nearest, miss)
        if fix.error is not None and (limit := angle(fix.error, seconds, fix.metres)) <= 45:
            n += 1
            expected += limit / 180
            if miss <= limit:
                hits.append(tr)
    effect = Effect((len(hits) - expected) / n, len(hits) / n) if n else None
    return Match(nearest, effect, tuple(hits))


def usable(row, other):
    return (
        row["recording"][:8] not in other
        and (float(row["fit"]) >= 70 if row["fit"] else row["whales"] == "0")
        and bool(row["noise"])
        and float(row["noise"]) <= -40
    )


def make_tracks(manifest, table_dir, out):
    recs = {row["recorder"]: row for row in rows(table_dir / "recorders.csv")}
    clocks = clock_offsets(table_dir)
    other = defaultdict(set)
    for row in rows(table_dir / "days.csv"):
        if row["kind"] == "other":
            other[row["recorder"]].add(row["day"])
    expected = defaultdict(set)
    for r, name, _ in manifest["take"]:
        expected[r].add(name.split(".")[1])
    by_recorder = {}
    for r, wanted in expected.items():
        north = float(recs[r]["north"])
        until = recs[r]["north_until"] or "9"
        got = {
            row["recording"]: [] if usable(row, other[r]) and row["recording"][:8] < until else None
            for row in rows(table_dir / "recordings" / f"{r}.csv.gz")
            if row["recording"] in wanted
        }
        if missing := wanted - got.keys():
            raise ValueError(f"{r}: {len(missing)} recordings have no table output (first: {min(missing)})")
        for row in rows(table_dir / "whales" / f"{r}.csv.gz"):
            recording = row["recording"]
            if (tracks := got.get(recording)) is None or not row["bearing"]:
                continue
            t = stamp(recording) + timedelta(seconds=(float(row["first"]) + float(row["last"])) / 2) - clocks[r]
            measurements = [float(row[k]) if row[k] else None for k in ("range", "pulses", "uneven")]
            tracks.append([t.isoformat(), compass(float(row["bearing"]), north), *measurements])
        by_recorder[r] = got
        count = sum(len(at) for at in got.values() if at is not None)
        print(f"{r}: {count} tracks in {len(got)} processed recordings, {sum(at is None for at in got.values())} excluded recordings")
    out.write_text(json.dumps(by_recorder, separators=(",", ":"), sort_keys=True) + "\n", encoding="utf-8")


def load_fixes(path, wanted):
    errors = {"3": 250, "2": 500, "1": 1500, "G": 100}
    fixes = {}
    for row in rows(path):
        id_ = row["id"]
        if id_ not in wanted:
            continue
        if id_ in fixes:
            raise ValueError(f"Duplicate truth row: {id_}")
        tag = re.match(r"Argos class ([123G]);", row["accuracy"]) if row["kind"] == "satellite fix" else None
        bearing, metres = float(row["truth_bearing_deg"]), float(row["distance_km"]) * 1000
        if not math.isfinite(bearing) or not math.isfinite(metres) or metres < 0:
            raise ValueError(f"Invalid truth geometry: {id_}")
        fixes[id_] = Fix(id_, bearing % 360, metres, errors[tag[1]] if tag else None)
    if fixes.keys() != wanted:
        raise ValueError(f"Truth rows missing: {sorted(wanted - fixes.keys())}")
    return fixes


def average(effects):
    scored = [e for e in effects if e is not None]
    return Effect(mean(e.excess for e in scored), mean(e.raw for e in scored)) if scored else None


def randomization(blocks, draws=DRAWS, seed=DRAW_SEED):
    """Each visit starts with its actual score, followed by its scored shifts."""
    rows = [[e.excess for e in visit] for visit in blocks]
    arrangements = math.prod(map(len, rows))
    threshold = sum(row[0] for row in rows) - 1e-12
    if arrangements <= draws:
        last = sorted(rows[-1])
        ge = sum(len(last) - bisect.bisect_left(last, threshold - sum(others)) for others in product(*rows[:-1]))
        draws = arrangements
    else:
        rng = random.Random(seed)
        lots = zip(*(rng.choices(row, k=draws) for row in rows), strict=True)
        ge = sum(sum(values) >= threshold for values in lots)
    return (ge + 1) / (draws + 1), arrangements


def raw_contrasts(blocks):
    differences = [row[0].raw - mean(e.raw for e in row[1:]) for row in blocks]
    return mean(differences), [mean(differences[:i] + differences[i + 1:]) for i in range(len(differences))] if len(differences) > 1 else []


def report(blocks, label):
    if not blocks:
        print(f"{label}: no scored visits with a scored shift")
        return None
    focal = average(visit[0] for visit in blocks)
    shifted = average(average(visit[1:]) for visit in blocks)
    gain, left_out = raw_contrasts(blocks)
    p, arrangements = randomization(blocks)
    print(f"{label}: {len(blocks)} visits; focal/shift excess {focal.excess:.4f}/{shifted.excess:.4f}; p={p:.5f} ({arrangements:,} assignments)")
    print(f"{label}: focal/shift raw {focal.raw:.4f}/{shifted.raw:.4f}; gain {gain:+.4f}; leave-one-visit-out gains {', '.join(f'{v:+.4f}' for v in left_out)}")
    return p


def supports_agreement(blocks, p, limit=VERDICT_P):
    if len(blocks) != 3 or p is None or p > limit:
        return False
    gain, left_out = raw_contrasts(blocks)
    return gain > 0 and min(left_out) > 0


def load_tracks(manifest, path):
    raw = json.loads(path.read_text(encoding="utf-8"))
    expected = {(r, n.split(".")[1]) for r, n, _ in manifest["take"]}
    if {(r, n) for r, rs in raw.items() for n in rs} != expected:
        raise ValueError("Tracks do not cover exactly this recording list")
    return {
        r: {n: [Track(utc(t), b, m, p, u) for t, b, m, p, u in v] if v is not None else None for n, v in rs.items()}
        for r, rs in raw.items()
    }


def band(metres):
    edges = [(5000, "0–5"), (10_000, "5–10"), (20_000, "10–20")]
    return next((label for edge, label in edges if metres < edge), "20–30" if metres <= 30_000 else ">30")


def classify(match, available):
    if not available:
        return "unavailable"
    if match.nearest is None:
        return "silent"
    if match.effect is None:
        return "uninformative"
    return "hit" if match.hits else "miss"


def score_shift(fix_days, windows, tracks, offset, tally, times):
    who = "focal" if offset == 0 else "control"
    daily, pulse_daily = [], []
    for fixes, clips in zip(fix_days, windows, strict=True):
        every, clear = [], []
        for (t, tags), names in zip(fixes, clips, strict=True):
            at = t + offset * DAY
            available = [tracks[n] for n in names if tracks[n] is not None]
            candidates = [tr for group in available for tr in group]
            pulses = [tr for tr in candidates if tr.pulses is not None and tr.pulses > 0]
            states, effects, pulse_effects = [], [], []
            for fix in tags:
                match = assess(fix, at, candidates)
                state = classify(match, available)
                states.append(state)
                tally[who, band(fix.metres)][state] += 1
                effects.append(match.effect)
                pulse_effects.append(assess(fix, at, pulses).effect)
                if offset == 0:
                    if match.nearest is not None and not match.hits:
                        print(f"{fix.id} {state}: nearest {match.nearest:.1f}°")
                    for tr in match.hits:
                        if tr.metres is not None:
                            print(f"{fix.id} range: {tr.utc.isoformat()} track {tr.metres:.0f} m, tag {fix.metres:.0f} m")
            value = average(effects)
            every.append(value)
            clear.append(average(pulse_effects))
            times[who]["counted" if value is not None else states[0]] += 1
        daily.append(average(every))
        pulse_daily.append(average(clear))
    return average(daily), average(pulse_daily)


def score(manifest, tracks, sealed):
    fixes = load_fixes(sealed, {i for visit in manifest["visits"] for day in visit["fixes"] for _, ids in day for i in ids})
    tally, times = defaultdict(Counter), defaultdict(Counter)
    paired, pulse_paired = [], []
    for visit in manifest["visits"]:
        r, days = visit["recorder"], visit["days"]
        fix_days = [[(utc(t), [fixes[i] for i in ids]) for t, ids in day] for day in visit["fixes"]]
        labeled = {i: score_shift(fix_days, clips, tracks[r], int(i), tally, times) for i, clips in visit["windows"].items()}
        focal, focal_pulse = labeled.pop("0")
        others = [v for v, _ in labeled.values() if v is not None]
        pulse_others = [p for _, p in labeled.values() if p is not None]
        if focal is not None and others:
            paired.append([focal, *others])
        if focal_pulse is not None and pulse_others:
            pulse_paired.append([focal_pulse, *pulse_others])
        description = f"focal excess {focal.excess:.4f}, raw {focal.raw:.4f}" if focal is not None else "focal not scored"
        print(f"{r} {days[0]}–{days[-1]}: {description}; {len(others)}/{len(labeled)} shifts with a score")
    for who in ("focal", "control"):
        counts = times[who]
        print(f"{who.capitalize()} times: counted {counts['counted']}, uninformative {counts['uninformative']}, "
              f"silent {counts['silent']}, unavailable {counts['unavailable']}")
        for label in ("0–5", "5–10", "10–20", "20–30", ">30"):
            c = tally[who, label]
            heard = c["hit"] + c["miss"] + c["uninformative"]
            print(f"{label} km {who}: heard {heard}/{heard + c['silent']} covered fix windows; {c['unavailable']} unavailable")
    p = report(paired, "All tracks")
    report(pulse_paired, "Clear pulses (descriptive)")
    if supports_agreement(paired, p):
        print("Near Virginia Canyons the recorded click directions agreed with the bearings of satellite-tagged sperm whales more often than on other days.")
    else:
        print("This test did not establish agreement.")


def simulated_sea(shapes, rng, fraction, distance, regime, focal_count, control_count):
    def direction():
        return rng.uniform(0, 360) if regime == "uniform" else rng.choice((60, 240)) + rng.gauss(0, 12)

    t = datetime(2020, 1, 1, tzinfo=UTC)
    blocks = []
    for day_counts, labels in shapes:
        fix = Fix("synthetic", direction(), distance, 500)
        values = []
        for i in range(labels):
            headings = [direction() for _ in range(control_count if i else focal_count)]
            if regime in ("none", "all"):
                headings = [fix.bearing + (120 if regime == "none" else 0)] * len(headings)
            tracks = [Track(t + timedelta(seconds=rng.uniform(-1200, 1200)), b) for b in headings]
            background = assess(fix, t, tracks).effect
            if i or not fraction:
                values.append(background)
                continue
            # With headings fixed throughout a label, only the daily share of planted times changes its mean.
            share = mean(sum(rng.random() < fraction for _ in range(n)) / n for n in day_counts)
            tracks[0] = Track(t + timedelta(minutes=5), fix.bearing + rng.uniform(-3, 3))
            seen = assess(fix, t, tracks).effect
            values.append(Effect(background.excess + share * (seen.excess - background.excess), background.raw + share * (seen.raw - background.raw)))
        blocks.append(values)
    return blocks


def simulation(manifest, trials=2000):
    shapes = [([len(day) for day in visit["fixes"]], len(visit["windows"])) for visit in manifest["visits"]]
    rng = random.Random(20261226)

    def run(fraction, distance, regime, focal_count, control_count):
        for _ in range(trials):
            blocks = simulated_sea(shapes, rng, fraction, distance, regime, focal_count, control_count)
            yield randomization(blocks)[0] if supports_agreement(blocks, 0) else 1.0

    cases = (
        ("uniform, visit-constant", "uniform", 1, 1),
        ("shelf, visit-constant", "shelf", 1, 1),
        ("shelf, four times the tracks", "shelf", 4, 1),
        ("shelf, one quarter the tracks", "shelf", 1, 4),
        ("no hits", "none", 1, 4),
        ("all hits", "all", 4, 1),
    )
    null = {}
    for label, regime, focal_count, control_count in cases:
        values = null[label] = sorted(run(0, 10_000, regime, focal_count, control_count))
        print(f"Null {label}: {bisect.bisect_right(values, 0.05)}/{trials} at 0.05", flush=True)
    limit = next(k / 1000 for k in range(50, -1, -1) if all(bisect.bisect_right(v, k / 1000) <= trials / 20 for v in null.values()))
    print(f"Calibrated cutoff: {limit:g}", flush=True)
    if limit != VERDICT_P:
        raise ValueError(f"Synthetic calibration suggests {limit:g}; the frozen cutoff is {VERDICT_P:g}")
    for label, values in null.items():
        print(f"Null {label}: {bisect.bisect_right(values, limit)}/{trials} at {limit:g}", flush=True)
    for distance in (5000, 10_000, 20_000):
        for fraction in (1.0, 0.5, 0.25):
            result = sum(p <= limit for p in run(fraction, distance, "shelf", 4, 1))
            print(f"{distance / 1000:g} km, {fraction:.0%} tagged: {result}/{trials} positive tests", flush=True)


def listen_pc(manifest_path, manifest, out, kept):
    gate = HERE.parents[2] / "fartracks.log"
    print(f"WAITING FOR TRACKS DONE: {gate}", flush=True)
    while True:
        if gate.is_file():
            with gate.open("rb") as handle:
                handle.seek(max(0, gate.stat().st_size - 8192))
                if b"TRACKS DONE" in handle.read():
                    break
        time.sleep(20)
    print("TRACKS DONE seen; starting blind listening.", flush=True)
    env = os.environ | dict.fromkeys(("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"), "1")
    # Keep one controller, one pool parent and three workers below the PC's seven-process limit.
    for script, args in [("listen.py", ["run", manifest_path, kept, "3"]), ("tables.py", [manifest_path, kept, "3"])]:
        subprocess.run([sys.executable, "-u", LISTEN / script, *args], env=env, check=True)
    make_tracks(manifest, LISTEN, out)
    print("TAGGED_DONE", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--files", type=Path, default=HERE / "files.json")
    parser.add_argument("--tracks", type=Path, default=HERE / "tracks.json")
    subs = parser.add_subparsers(dest="step", required=True)
    subs.add_parser("files").add_argument("--minutes", type=Path, default=MINUTES)
    subs.add_parser("tracks").add_argument("--tables", type=Path, default=LISTEN)
    subs.add_parser("score").add_argument("sealed", type=Path)
    subs.add_parser("power")
    subs.add_parser("listen-pc").add_argument("--kept", type=Path, default=HERE / "kept")
    args = parser.parse_args()
    if args.step == "files":
        make_files(args.minutes, args.files)
        return
    manifest = json.loads(args.files.read_text(encoding="utf-8"))
    if args.step == "tracks":
        make_tracks(manifest, args.tables, args.tracks)
    elif args.step == "score":
        score(manifest, load_tracks(manifest, args.tracks), args.sealed)
    elif args.step == "power":
        simulation(manifest)
    elif args.step == "listen-pc":
        listen_pc(args.files, manifest, args.tracks, args.kept)


if __name__ == "__main__":
    main()
