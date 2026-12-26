"""Blind, matched-date test of tagged sperm whale directions. See plan.md."""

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
SWAP_SEED = 5102021
DRAWS = 10_000
VERDICT_P = 0.032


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


def date_lot(days, focal):
    return [focal + i * DAY for i in range(-25, 26) if abs(i) >= 4 and not any(focal + (i + j) * DAY in days for j in (-1, 0, 1))]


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
    dates = {key: [key[1], *date_lot(all_days, key[1])] for key in fixtures}
    edges = {
        (r, s)
        for (r, day), times in fixtures.items()
        for d in dates[r, day]
        for s in before(starts[r], (t + (d - day) for t in times))
        if (r, s) not in known_ends
    }
    edges = sorted(edges)
    with ThreadPoolExecutor(12) as pool:
        durations = pool.map(flac_duration, (recordings[r][s] for r, s in edges))
        known_ends.update(((r, s), s + duration) for (r, s), duration in zip(edges, durations, strict=True))
    lot = random.Random(LOT_SEED)
    take, focal, blocks = set(), set(), []
    for (r, day), groups in sorted(fixtures.items()):
        times = sorted(groups)
        ends = {s: known_ends[r, s] for s in starts[r] if (r, s) in known_ends}
        eligible, windows = [], {}
        for d in dates[r, day]:
            clips = [window(starts[r], ends, t + (d - day)) for t in times]
            if d == day or all(clips):
                windows[d] = clips
                if d != day:
                    eligible.append(d)
        others = sorted(lot.sample(eligible, min(8, len(eligible))))
        use = {}
        for d in [day, *others]:
            rs = {(r, start) for clips in windows[d] for start in clips}
            take.update(rs)
            if d == day:
                focal.update(rs)
            use[d.isoformat()] = [[s.strftime(STAMP) for s in clips] for clips in windows[d]]
        blocks.append({"recorder": r, "day": day.isoformat(), "fixes": [[t.isoformat(), groups[t]] for t in times], "windows": use})
        print(r, day, len(times), "times,", len(others), "control dates", flush=True)
    take_rows = [[r, Path(recordings[r][s][0]).name, [recordings[r][s]]] for r, s in sorted(take)]
    out.write_text(json.dumps({"take": take_rows, "leave": [], "dates": blocks}, separators=(",", ":")) + "\n", encoding="utf-8")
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


class Match(NamedTuple):
    nearest: float | None
    expected: float | None
    hits: tuple[Track, ...]


class Window(NamedTuple):
    utc: datetime
    tracks: list[Track]
    fixes: list[Fix]


def compass(bearing, north):
    return (bearing - north) % 360


def gap(a, b):
    return abs((a - b + 180) % 360 - 180)


def angle(error, seconds, metres):
    spread = (error + 1.5 * abs(seconds)) / metres if metres else 1
    return math.degrees(math.asin(min(1, spread))) + 5


def assess(fix, t, tracks):
    nearest, no_hit, hits = None, 1.0, []
    for tr in tracks:
        seconds = abs((tr.utc - t).total_seconds())
        if seconds > WINDOW.total_seconds():
            continue
        miss = gap(tr.bearing, fix.bearing)
        nearest = miss if nearest is None else min(nearest, miss)
        if fix.error is not None and (limit := angle(fix.error, seconds, fix.metres)) <= 45:
            no_hit *= 1 - limit / 180
            if miss <= limit:
                hits.append(tr)
    return Match(nearest, 1 - no_hit if no_hit < 1 else None, tuple(hits))


def usable(row, other):
    return (
        row["recording"][:8] not in other
        and (float(row["fit"]) >= 70 if row["fit"] else row["whales"] == "0")
        and bool(row["noise"])
        and float(row["noise"]) <= -40
    )


def make_tracks(manifest, table_dir, out):
    recs = {row["recorder"]: row for row in rows(table_dir / "recorders.csv")}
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
            t = stamp(recording) + timedelta(seconds=(float(row["first"]) + float(row["last"])) / 2)
            tracks.append([t.isoformat(), compass(float(row["bearing"]), north), float(row["range"]) if row["range"] else None])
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


def time_score(matches):
    residuals = [bool(m.hits) - m.expected for m in matches if m.expected is not None]
    return mean(residuals) if residuals else None


def day_score(groups):
    scores = [value for matches in groups if (value := time_score(matches)) is not None]
    return mean(scores) if scores else None


def profile_score(windows, donor):
    """Split each receiver time's rank interval across the donor's time intervals."""
    n, m = len(windows), len(donor)
    total, weight = 0.0, 0
    for i, (t, tracks, _) in enumerate(windows):
        if not tracks:
            continue
        left, right = i * m, (i + 1) * m
        for j in range(left // n, (right - 1) // n + 1):
            part = min(right, (j + 1) * n) - max(left, j * n)
            value = time_score(assess(fix, t, tracks) for fix in donor[j].fixes)
            if value is not None:
                total += value * part
                weight += part
    return total / weight if weight else None


def donor_lot(recorders, draws=DRAWS, seed=SWAP_SEED):
    strata = defaultdict(list)
    n = len(recorders)
    for i, r in enumerate(recorders):
        strata[r].append(i)
    rng = random.Random(seed)
    orders = []
    for _ in range(draws):
        order = list(range(n))
        for s in strata.values():
            for i, j in zip(s, rng.sample(s, len(s)), strict=True):
                order[i] = n * i + j
        orders.append(tuple(order))
    return orders, math.prod(math.factorial(len(s)) for s in strata.values())


def profile_randomization(recorders, days, orders):
    """Keep receiving times and tracks fixed; exchange whole fix profiles within recorder."""
    table = [
        (profile_score(window, donor) or 0.0) if r == rd else 0.0
        for r, window in zip(recorders, days, strict=True)
        for rd, donor in zip(recorders, days, strict=True)
    ]
    n = len(days)
    observed = sum(table[:: n + 1])
    p = (1 + sum(sum(map(table.__getitem__, order)) >= observed - 1e-12 for order in orders)) / (len(orders) + 1)
    return observed / n, p


def passes(n, acoustic_p, profile_p):
    return n >= 5 and acoustic_p <= VERDICT_P and profile_p <= VERDICT_P


def randomization(blocks, draws=DRAWS, seed=DRAW_SEED):
    """Each block starts with its actual score, followed by its eligible control scores."""
    if not blocks:
        return None, None, None
    observed = sum(row[0] for row in blocks)
    rng = random.Random(seed)
    totals = [0.0] * draws
    for row in blocks:
        totals = [a + b for a, b in zip(totals, rng.choices(row, k=draws), strict=True)]
    p = (1 + sum(t >= observed - 1e-12 for t in totals)) / (draws + 1)
    return observed / len(blocks), mean(mean(row[1:]) for row in blocks), p


def load_tracks(manifest, path):
    raw = json.loads(path.read_text(encoding="utf-8"))
    expected = {(r, n.split(".")[1]) for r, n, _ in manifest["take"]}
    if {(r, n) for r, rs in raw.items() for n in rs} != expected:
        raise ValueError("Tracks do not cover exactly this recording list")
    return {
        r: {n: [Track(utc(t), b, m) for t, b, m in v] if v is not None else None for n, v in rs.items()}
        for r, rs in raw.items()
    }


def band(metres):
    edges = [(5000, "0–5"), (10_000, "5–10"), (20_000, "10–20")]
    return next((label for edge, label in edges if metres < edge), "20–30" if metres <= 30_000 else ">30")


def score(manifest, tracks, sealed):
    fixes = load_fixes(sealed, {i for b in manifest["dates"] for _, ids in b["fixes"] for i in ids})
    tally = defaultdict(Counter)
    paired, actual, counts, recorders, focal_windows = [], [], Counter(), [], []
    for block in manifest["dates"]:
        r, day = block["recorder"], block["day"]
        rs = tracks[r]
        values = {}
        focal = []
        for d, windows in block["windows"].items():
            shift = utc(d + "T00:00:00Z") - utc(day + "T00:00:00Z")
            who, groups = ("focal" if d == day else "control"), []
            for (t, ids), names in zip(block["fixes"], windows, strict=True):
                shifted = utc(t) + shift
                available = [rs[n] for n in names if rs[n] is not None]
                candidates = [tr for at in available for tr in at]
                time_fixes = [fixes[id_] for id_ in ids]
                if d == day:
                    focal.append(Window(shifted, candidates, time_fixes))
                group = []
                for fix in time_fixes:
                    match = assess(fix, shifted, candidates)
                    state = ("unavailable" if not available else "silent") if match.nearest is None else (
                        "uninformative" if match.expected is None else "hit" if match.hits else "miss"
                    )
                    tally[who, band(fix.metres)][state] += 1
                    group.append(match)
                    if d == day:
                        counts[state] += 1
                        if match.nearest is not None and not match.hits:
                            print(f"{fix.id} {state}: nearest {match.nearest:.1f}°")
                        for tr in match.hits:
                            if tr.metres is not None:
                                print(f"{fix.id} range: {tr.utc.isoformat()} track {tr.metres:.0f} m, tag {fix.metres:.0f} m")
                groups.append(group)
            values[d] = day_score(groups)
        recorders.append(r)
        focal_windows.append(focal)
        observed = values.pop(day)
        controls = [v for v in values.values() if v is not None]
        if observed is not None:
            actual.append(observed)
            if controls:
                paired.append([observed, *controls])
        text = f"{observed:.3f}" if observed is not None else "not scored"
        print(f"{r} {day}: focal {text}; {len(controls)}/{len(values)} control dates with a count")
    print("Focal fix rows:", ", ".join(f"{key} {counts[key]}" for key in ("hit", "miss", "uninformative", "silent", "unavailable")))
    for label in ("0–5", "5–10", "10–20", "20–30", ">30"):
        for who in ("focal", "control"):
            c = tally[who, label]
            heard = c["hit"] + c["miss"] + c["uninformative"]
            print(f"{label} km {who}: heard {heard}/{heard + c['silent']} covered fix windows; {c['unavailable']} unavailable")
    print(f"Focal mean over all {len(actual)} counted dates: {mean(actual):.4f}" if actual else "No counted focal dates.")
    observed, chance, p = randomization(paired)
    if p is not None:
        print(f"Paired dates {len(paired)}; focal excess {observed:.4f}; controls-only excess {chance:.4f}; other-day p={p:.5f}")
    orders, arrangements = donor_lot(recorders)
    fitted, profile_p = profile_randomization(recorders, focal_windows, orders)
    print(f"Fix-profile shuffle: focal excess {fitted:.4f}; p={profile_p:.5f}; {arrangements:,} within-recorder label arrangements")
    if len(paired) < 5:
        print("No verdict: fewer than five scored dates with a scored control.")
    elif passes(len(paired), p, profile_p):
        print("The directions fit the tagged whales.")
    else:
        print("The test does not establish that the directions fit the tagged whales.")
    print("A surface fix is not an identification of an acoustic track.")


def simulated_sea(shapes, rng, fraction, distance, shelf):
    def direction():
        return rng.choice((60, 240)) + rng.gauss(0, 12) if shelf else rng.uniform(0, 360)

    t = utc("2020-01-01T00:00:00Z")
    days, blocks = [], []
    for n_times, n_days in shapes:
        centre = direction()
        fixes = [Fix(str(j), centre + rng.gauss(0, 8), distance, 500) for j in range(n_times)]
        scores = []
        for j in range(n_days):
            groups, windows = [], []
            for fix in fixes:
                tracks = [Track(t + timedelta(minutes=rng.uniform(-20, 20)), direction()) for _ in range(1 if j else 4)]
                if j == 0 and rng.random() < fraction:
                    tracks[0] = Track(t + timedelta(minutes=5), fix.bearing + rng.uniform(-3, 3))
                groups.append([assess(fix, t, tracks)])
                if j == 0:
                    windows.append(Window(t, tracks, [fix]))
            if j == 0:
                days.append(windows)
            scores.append(day_score(groups))
        if len(scores) >= 2:
            blocks.append(scores)
    return blocks, days


def simulation(manifest, trials=100, null_trials=200):
    recorders = [b["recorder"] for b in manifest["dates"]]
    shapes = [(len(b["fixes"]), len(b["windows"])) for b in manifest["dates"]]
    orders, arrangements = donor_lot(recorders)
    rng = random.Random(20261226)

    def max_p_values(n, fraction, distance, shelf, lot=orders):
        for _ in range(n):
            blocks, days = simulated_sea(shapes, rng, fraction, distance, shelf)
            _, _, p = randomization(blocks, draws=len(lot), seed=rng.getrandbits(64))
            _, other_p = profile_randomization(recorders, days, lot)
            yield max(p, other_p) if len(blocks) >= 5 else 1.0

    print(f"Fix-profile shuffle: {arrangements:,} within-recorder label arrangements", flush=True)
    for shelf, label in ((False, "uniform"), (True, "shelf")):
        pilot = list(max_p_values(null_trials, 0, 10_000, shelf))
        pilot_count = sum(p <= VERDICT_P for p in pilot)
        nominal = sum(p <= 0.05 for p in pilot)
        print(f"Null {label}: {pilot_count}/{null_trials} positive tests at {VERDICT_P:g}; {nominal}/{null_trials} at 0.05", flush=True)
    calibration = list(max_p_values(2000, 0, 10_000, True, orders[:999]))
    count = sum(p <= 0.05 for p in calibration)
    limit = 0.05
    if count > 110:
        limit = next(k / 1000 for k in range(49, -1, -1) if sum(p <= k / 1000 for p in calibration) <= 100)
    print(f"Shelf calibration (999 draws): {count}/2000 at 0.05; {sum(p <= limit for p in calibration)}/2000 at {limit:g}", flush=True)
    if limit != VERDICT_P:
        raise ValueError(f"Shelf calibration suggests {limit:g}, but the frozen cutoff is {VERDICT_P:g}")
    for distance in (5000, 10_000, 20_000):
        for fraction in (1.0, 0.5, 0.25):
            result = sum(p <= limit for p in max_p_values(trials, fraction, distance, True))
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
