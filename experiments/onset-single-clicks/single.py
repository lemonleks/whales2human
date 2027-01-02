"""H2 at slow-click beginnings on other recorders, from the single-click release.

Version 2. Callers are the committed rows in experiments/whale-minutes/slow/.
Version 1 rebuilt those rows with bouts. That program is commit 47f8ca0691,
and its outputs are in experiments/onset-single-clicks/first/.

    python3 -I -B experiments/onset-single-clicks/single.py callers DATA --derived DIR
    python3 -I -B experiments/onset-single-clicks/single.py check DATA --derived DIR
    python3 -I -B experiments/onset-single-clicks/single.py count DATA --derived DIR
    python3 -I -B experiments/onset-single-clicks/single.py sight DATA --derived DIR
    python3 -I -B experiments/onset-single-clicks/single.py score DATA --derived DIR \\
        --plan-commit HASH --confirm "I have read the plan and no outcome was seen before"

Plan: experiments/onset-single-clicks/plan.md, the version 2 section.
The click folder is an argument. `callers` and `count` store no residual.
`score` is not part of the count. At most eight processes.
"""
import argparse
import csv
import gzip
import hashlib
import json
import multiprocessing
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
import traceback
from collections import defaultdict
from pathlib import Path

import numpy as np

BIN = 5
AWAY = 15
WINDOW = 60
QUIET = 90
EDGE = 60
MINUTE = 12
EXAMINED_DT = 2.0
MATCH_DT = 2.0
LISTENER_MATCH = 6.0
MIN_MATCHES = 50
N_NULL = 8000
N_SIGHT = 2000
GENEROUS_K = 455
STRICT_K = 345
MIN_WEEKS = 8
SIGHT_FLOOR = 1000
SIGHT_STRONG = 1600
SCHEMA = 2
FRAME_PAD = 0.3
FRAME_DEG = 6.0
FRAME_FLOOR = 0.90
SOUNDER_SCATTER = 0.01
SOUNDER_GAP = 6.0
SOUNDER_TOL = 0.02
STEADY_SCATTER = 0.06
CONFIRM = "I have read the plan and no outcome was seen before"
SENTENCE = "No threshold, window or screen is changed after the count"
STAMP_RE = re.compile(r"^\d{8}T\d{6}Z$")
NIGHT_HOURS = frozenset({23, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11})

# T-5184 design.py, the 25 independent deployments outside Virginia Canyons.
PRIMARY = (
    "BLE2018-384", "BLE2019-705", "HAT2018-501", "HAT2019-378",
    "JAX2018-511", "JAX2020-495", "SAV2018-509", "SAV2019-679",
    "CHB2018-507", "CHB2019-706", "WIL2018-504", "WIL2019-532", "WIL2020-371",
    "BLE2017-501", "BLE2018-508", "HAT2017-509", "HAT2018-381",
    "JAX2017-504", "JAX2018-494", "SAV2017-510", "SAV2018-505",
    "CHB2017-507", "CHB2018-493", "WIL2017-511", "WIL2018-379",
)
VIRGINIA = ("VAC2018-510", "VAC2019-510", "VAC2018-506")
VAC_16K = ("VAC2018-510", "VAC2019-510")
UNCERTAIN = ("AE22023-705",)
SPENT = ("2022", "2023", "2024")
PRIMARY_16 = (
    "BLE2018-384", "BLE2019-705", "HAT2018-501", "HAT2019-378",
    "JAX2018-511", "JAX2020-495", "SAV2018-509", "SAV2019-679",
    "CHB2018-507", "CHB2019-706", "WIL2018-504", "WIL2019-532", "WIL2020-371",
)
PRIMARY_8 = (
    "BLE2017-501", "BLE2018-508", "HAT2017-509", "HAT2018-381",
    "JAX2017-504", "JAX2018-494", "SAV2017-510", "SAV2018-505",
    "CHB2017-507", "CHB2018-493", "WIL2017-511", "WIL2018-379",
)
PRIMARY_SET = frozenset(PRIMARY)
PRIMARY_16_SET = frozenset(PRIMARY_16)
VIRGINIA_SET = frozenset(VIRGINIA)
OTHER = PRIMARY + VIRGINIA + UNCERTAIN

# design.py LIFTED, and whale_minutes.hours moved-hydrophone cut.
LIFTED = {
    "VAC2018-510": "20190711T134700Z",
    "VAC2019-510": "20200630T164700Z",
}
MOVED = {"VAC2019-510": "20200607T124700Z"}
SCREENS = (
    "bad_stamp", "no_lays", "no_length", "out_of_water", "named_lift",
    "moved_hydrophone", "noise", "fit", "day_kind",
)
# Version 2 seeds. Version 1 used 20,000,000–23,301,999. Onset-flip used through 15,704,999.
# 34,200,000 is unused: the 16 kHz side line draws no silence in R.
SEED_START = {
    ("primary", "nothing", "R"): 30_000_000,
    ("primary", "nothing", "U"): 30_100_000,
    ("virginia", "nothing", "R"): 31_000_000,
    ("virginia", "nothing", "U"): 31_100_000,
    ("primary", "silence5", "R"): 32_000_000,
    ("primary", "silence5", "U"): 32_100_000,
    ("primary", "silence10", "R"): 32_200_000,
    ("primary", "silence10", "U"): 32_300_000,
    ("virginia", "silence5", "R"): 33_000_000,
    ("virginia", "silence5", "U"): 33_100_000,
    ("virginia", "silence10", "R"): 33_200_000,
    ("virginia", "silence10", "U"): 33_300_000,
    ("primary16", "nothing", "R"): 34_000_000,
    ("primary16", "nothing", "U"): 34_100_000,
    ("primary16", "silence10", "U"): 34_300_000,
}

# Cells sight draws. primary16 has no silence of 5% and no silence of 10% in R.
SIGHT_CELLS = (
    ("primary", "nothing", None, N_NULL, ("R", "U")),
    ("primary", "silence5", 0.05, N_SIGHT, ("R", "U")),
    ("primary", "silence10", 0.10, N_SIGHT, ("R", "U")),
    ("virginia", "nothing", None, N_NULL, ("R", "U")),
    ("virginia", "silence5", 0.05, N_SIGHT, ("R", "U")),
    ("virginia", "silence10", 0.10, N_SIGHT, ("R", "U")),
    ("primary16", "nothing", None, N_NULL, ("R", "U")),
    ("primary16", "silence10", 0.10, N_SIGHT, ("U",)),
)

_SLOW = None
_SCORES = None
_META = None


def repo():
    return Path(__file__).resolve().parents[2]


def wm():
    return repo() / "experiments" / "whale-minutes"


def turn(x):
    """slow.py: (x + 180) % 360 - 180. Maps 180 to -180."""
    return (np.asarray(x, dtype=float) + 180.0) % 360.0 - 180.0


def wrap180(x):
    return float(turn(x))


def apart(a, b):
    return abs(wrap180(float(a) - float(b)))


def week_of(stamp):
    """slow.py minute(stamp) // 10080."""
    d, t = re.search(r"(\d{8})T(\d{6})", stamp).groups()
    minute = np.datetime64(f"{d[:4]}-{d[4:6]}-{d[6:]}T{t[:2]}:{t[2:4]}")
    minute = int(minute.astype("datetime64[m]").astype(int))
    return int(minute // 10080)


def week_datetime(stamp):
    """design.py utc_week and onset_bench.week."""
    from datetime import datetime, timezone
    d, t = re.search(r"(\d{8})T(\d{6})", stamp).groups()
    dt = datetime(int(d[:4]), int(d[4:6]), int(d[6:]), int(t[:2]), int(t[2:4]), tzinfo=timezone.utc)
    return int((dt.timestamp() // 60) // 10080)


def hour_of(stamp):
    return int(stamp[9:11])


def fnum(text, empty):
    if text is None or text == "":
        return empty
    return float(text)


def mins_kept(seconds):
    """design.py: full minutes, plus a short last minute when the tables keep it."""
    full = int(seconds) // 60
    extra = (int(seconds) % 60 >= 53) and full != 8
    return full + int(extra)


def set_name(dep):
    if dep in PRIMARY_SET:
        return "primary"
    if dep in VIRGINIA_SET:
        return "virginia"
    if dep in UNCERTAIN:
        return "uncertain"
    if dep in SPENT:
        return "spent"
    return "other"


def first_failure(dep, stamp, water_from, water_until, noise, fit, kind):
    """First recording screen that rejects this stamp, or None when it is kept.

    Order is the plan. noise and fit already use the empty-as-0 and empty-as--1 readings.
    """
    if not STAMP_RE.match(stamp or ""):
        return "bad_stamp"
    if water_from is None or water_until is None:
        return "no_lays"
    if noise is None or fit is None:
        return "no_length"
    if stamp < water_from or stamp > water_until:
        return "out_of_water"
    cut = LIFTED.get(dep)
    if cut is not None and stamp >= cut:
        return "named_lift"
    cut = MOVED.get(dep)
    if cut is not None and stamp >= cut:
        return "moved_hydrophone"
    if noise > -40.0:
        return "noise"
    if fit < 70.0:
        return "fit"
    if kind == "other":
        return "day_kind"
    return None


def design_rec_ok(dep, stamp, noise, fit, kind):
    """The recording screen of the 83 examined cases. Not the new reading's screen."""
    if dep in LIFTED and stamp >= LIFTED[dep]:
        return False
    if kind == "other" or fit < 70.0 or noise > -40.0:
        return False
    return True


def beginnings_of(rows, length):
    """Rows that are beginnings. rows are (begin, end, gap, ...), sorted by begin, end, gap."""
    length = int(length)
    last = -1e9
    out = []
    for row in sorted(rows, key=lambda r: (r[0], r[1], r[2])):
        begin = row[0]
        if begin - last > QUIET and WINDOW <= begin <= length - WINDOW:
            out.append(row)
        last = begin
    return out


def is_near(begin, examined):
    return any(abs(float(begin) - float(e)) <= EXAMINED_DT for e in examined)


def reading_beginnings(rows, length, examined, drop_recording):
    """Beginnings on the full row list, then drop examined ones. drop_recording drops all."""
    if drop_recording:
        return []
    return [row for row in beginnings_of(rows, length) if not is_near(row[0], examined)]


def recomputed_beginnings(rows, length, examined):
    """Drop examined rows first, then apply the beginning rule again."""
    kept = [row for row in rows if not is_near(row[0], examined)]
    return beginnings_of(kept, length)


def caller_beginnings(rows, length):
    """Walk every committed row, then drop a beginning whose own row is not a caller.

    rows are (begin, end, gap, caller, ...). The caller flag is not a sort key.
    """
    return [row for row in beginnings_of(rows, length) if row[3]]


def frame_share(found, clicks):
    """Admitted clicks in the row's window, divided by the row's clicks, capped at 1."""
    clicks = int(clicks)
    if clicks < 1:
        return 0.0
    return min(1.0, float(found) / clicks)


def is_sounder(scatter, gap):
    """Default echosounder row: almost no scatter, and a gap of 6.00 s."""
    return float(scatter) < SOUNDER_SCATTER and abs(float(gap) - SOUNDER_GAP) <= SOUNDER_TOL


def marked_majority(marked, total):
    """More than half. Exactly half stays. No clicks in the window is not a majority."""
    return int(total) > 0 and int(marked) * 2 > int(total)


def classify_row(dep, scatter, gap, marked, total, apply_screens):
    """First caller screen that drops the row.

    Returns (screen, caller, excludes). screen is 0, 1 sounder, 2 marked, 3 steady.
    On a spent deployment apply_screens is false: the screen is still named, and the
    row stays a caller whose bearing still removes listeners.
    """
    if is_sounder(scatter, gap):
        screen = 1
    elif marked_majority(marked, total):
        screen = 2
    elif dep in VIRGINIA_SET and not (float(scatter) < STEADY_SCATTER):
        # Version 1 keeps a Virginia row only when scatter is strictly under 0.06.
        # Equality is screen 3. The dated note of 1 January 2027 records why.
        screen = 3
    else:
        screen = 0
    if not apply_screens:
        return screen, 1, 1
    if screen == 0:
        return 0, 1, 1
    if screen == 3:
        return 3, 0, 0
    return screen, 0, 1


def window_counts(second, bearing, whale, admitted, begin, end, row_bearing, bad):
    """Admitted clicks in [begin − 0.3, end + 0.3] within 6 degrees, and how many are marked."""
    if len(second) == 0:
        return 0, 0
    lo = int(np.searchsorted(second, float(begin) - FRAME_PAD, side="left"))
    hi = int(np.searchsorted(second, float(end) + FRAME_PAD, side="right"))
    if hi <= lo:
        return 0, 0
    near = admitted[lo:hi] & (np.abs(turn(bearing[lo:hi] - row_bearing)) <= FRAME_DEG)
    found = int(near.sum())
    if found == 0 or len(bad) == 0:
        return found, 0
    marked = int(np.count_nonzero(near & np.isin(whale[lo:hi], bad)))
    return found, marked


def largest_gap(values):
    """Largest gap on the circle, including the wrap. One value has gap 360."""
    if len(values) == 0:
        return None
    angles = np.sort(np.array([wrap180(v) for v in values], dtype=float))
    if len(angles) == 1:
        return 360.0
    wrap = (float(angles[0]) + 360.0) - float(angles[-1])
    return float(max(np.max(np.diff(angles)), wrap))


def choose_transform(published, committed):
    """Rotation if the differences lie together, else reflection if the sums do, else none.

    Differences are tried first. A largest gap strictly under 180 degrees is no centre.
    """
    if len(published) == 0:
        return None, None
    diffs = [wrap180(p - c) for p, c in zip(published, committed)]
    offset = circular_median(diffs)
    if offset is not None:
        return "rotation", offset
    sums = [wrap180(p + c) for p, c in zip(published, committed)]
    centre = circular_median(sums)
    if centre is not None:
        return "reflection", centre
    return None, None


def fitted_transform(pairs, minimum=MIN_MATCHES):
    """pairs are (published bearing, committed bearing). Fewer than `minimum` recovers nothing."""
    if len(pairs) < minimum:
        return None, None
    return choose_transform([p for p, _c in pairs], [c for _p, c in pairs])


def apply_transform(kind, value, bearing):
    if kind == "rotation":
        return wrap180(float(bearing) + float(value))
    if kind == "reflection":
        return wrap180(float(value) - float(bearing))
    return None


def step_counts(times, length, bin_s=BIN):
    """np.histogram edges of slow.py recording: arange(0, length + 5, 5). No half-second deletion."""
    length = int(length)
    edges = np.arange(0, length + bin_s, bin_s)
    times = np.asarray(times, dtype=float)
    if times.size == 0:
        return np.zeros(max(len(edges) - 1, 0), dtype=np.int32)
    return np.histogram(times, bins=edges)[0].astype(np.int32)


def active_steps(counts):
    return np.asarray(counts) >= 2


def onset_step(begin):
    return round(float(begin) / float(BIN))


def propeller_ids(whale_rows, beat_rows):
    """uneven >= 8 and some beat power >= 6. Both are required. Empty is not a propeller."""
    power = {}
    for beat in beat_rows:
        value = fnum(beat.get("power"), None)
        if value is None:
            continue
        key = (beat["recording"], int(beat["whale"]))
        power[key] = value if key not in power else max(power[key], value)
    out = set()
    for whale in whale_rows:
        uneven = fnum(whale.get("uneven"), None)
        if uneven is None or uneven < 8.0:
            continue
        key = (whale["recording"], int(whale["whale"]))
        if power.get(key, float("-inf")) >= 6.0:
            out.add(key)
    return out


def double_ids(dep, whale_rows, vac_only_16k):
    """interval >= 1.4 and low >= 0.9. Empty is not a double click.

    The click screen passes vac_only_16k False and applies this on every Virginia deployment.
    The examined-case identification passes True and applies it only on VAC_16K.
    """
    allowed = VAC_16K if vac_only_16k else VIRGINIA
    out = set()
    if dep not in allowed:
        return out
    for whale in whale_rows:
        interval = fnum(whale.get("interval"), None)
        low = fnum(whale.get("low"), None)
        if interval is None or low is None:
            continue
        if interval >= 1.4 and low >= 0.9:
            out.add((whale["recording"], int(whale["whale"])))
    return out


def examined_from_rows(dep, place, recordings, slow_rows, whale_rows):
    """design.py kept_last, one deployment. Returns (case_count, begin_map).

    begin_map is recording -> set of slow-row begins that have at least one examined case.
    """
    by_rec_slow = defaultdict(list)
    for row in slow_rows:
        by_rec_slow[row["recording"]].append(row)
    by_rec_whale = defaultdict(list)
    for row in whale_rows:
        by_rec_whale[row["recording"]].append(row)
    doubles = double_ids(dep, whale_rows, vac_only_16k=True)
    meta = {row["stamp"]: row for row in recordings}
    cases = 0
    begins = {}
    for rec, srows in by_rec_slow.items():
        info = meta.get(rec)
        if info is None or info["length"] is None:
            continue
        length = info["length"]
        kept = mins_kept(length)
        ok = design_rec_ok(dep, rec, info["noise"], info["fit"], info["kind"])
        bearings = [float(row["bearing"]) for row in srows]
        candidates = []
        if ok:
            for whale in by_rec_whale.get(rec, []):
                wid = int(whale["whale"])
                if (rec, wid) in doubles:
                    continue
                bearing = float(whale["bearing"])
                if all(apart(bearing, slow_bearing) >= AWAY for slow_bearing in bearings):
                    candidates.append(wid)
        last = -1e9
        hit = set()
        for row in sorted(srows, key=lambda r: float(r["begin"])):
            begin = float(row["begin"])
            spaced = (begin - last) > QUIET
            last = begin
            minute0 = int(begin // 60)
            if not (spaced and kept >= 5 and 1 <= minute0 <= kept - 2):
                continue
            if candidates:
                cases += len(candidates)
                hit.add(begin)
        if hit:
            begins[rec] = hit
    return cases, begins, place


def circular_median(values):
    """Median on a circle. None when the largest gap is strictly under 180 degrees.

    Ties in the largest gap take the gap that starts at the smaller angle.
    An even count is the mean of the two central rotated values.
    """
    if len(values) == 0:
        return None
    angles = np.sort(np.array([wrap180(v) for v in values], dtype=float))
    if len(angles) == 1:
        return float(angles[0])
    gaps = np.diff(angles)
    wrap = (angles[0] + 360.0) - angles[-1]
    candidates = [(float(gap), float(angles[i]), i) for i, gap in enumerate(gaps)]
    candidates.append((float(wrap), float(angles[-1]), len(angles) - 1))
    gap, _start, index = min(candidates, key=lambda item: (-item[0], item[1], item[2]))
    if gap < 180.0:
        return None
    if index == len(angles) - 1 and abs(gap - wrap) <= 1e-9:
        origin = float(angles[0])
    else:
        origin = float(angles[index + 1])
    rotated = np.sort((angles - origin) % 360.0)
    count = len(rotated)
    if count % 2:
        median = float(rotated[count // 2])
    else:
        median = float(rotated[count // 2 - 1] + rotated[count // 2]) / 2.0
    return wrap180(median + origin)


def greedy_pairs(published, rebuilt):
    """One-to-one begins within 2 s. Returns (published bearing, committed bearing).

    published and rebuilt are (stamp, begin, bearing). Sort is (abs(dt), stamp,
    published begin, committed begin), then the row indexes, which only break ties.
    """
    by_pub = defaultdict(list)
    by_reb = defaultdict(list)
    for stamp, begin, bearing in published:
        by_pub[stamp].append((float(begin), float(bearing)))
    for stamp, begin, bearing in rebuilt:
        by_reb[stamp].append((float(begin), float(bearing)))
    pairs = []
    for stamp, pubs in by_pub.items():
        rebs = by_reb.get(stamp)
        if not rebs:
            continue
        for i, (pb, pbr) in enumerate(pubs):
            for j, (rb, rbr) in enumerate(rebs):
                dt = abs(pb - rb)
                if dt <= MATCH_DT:
                    pairs.append((dt, stamp, pb, rb, i, j, pbr, rbr))
    pairs.sort()
    used_p, used_r = set(), set()
    chosen = []
    for _dt, stamp, _pb, _rb, i, j, pbr, rbr in pairs:
        if (stamp, i) in used_p or (stamp, j) in used_r:
            continue
        used_p.add((stamp, i))
        used_r.add((stamp, j))
        chosen.append((pbr, rbr))
    return chosen


def greedy_deltas(published, rebuilt):
    """turn(published bearing − committed bearing) for the greedy pairs."""
    return [wrap180(pbr - rbr) for pbr, rbr in greedy_pairs(published, rebuilt)]


def rule1_reasons(pipeline_pass, weeks, k_null, found10_u):
    """Plan rule 1. k_null is {'R': k, 'U': k} or None when no study can be formed."""
    reasons = []
    if not pipeline_pass:
        reasons.append("pipeline check failed")
    if k_null is None:
        reasons.append("no study")
    else:
        for world in ("R", "U"):
            if k_null[world] >= GENEROUS_K:
                reasons.append(f"F too generous in {world}")
    if weeks < MIN_WEEKS:
        reasons.append("fewer than 8 weeks")
    if found10_u is None or found10_u < SIGHT_FLOOR:
        reasons.append("silence of one listener in ten found in fewer than 1000 of 2000 in U")
    return reasons


def rule2(p_value, found10_u):
    """Plan rule 2, for a set that already has a reading."""
    if p_value <= 0.05 + 1e-12:
        return "found"
    if found10_u is not None and found10_u >= SIGHT_STRONG:
        return "nothing found, and the test speaks against a net silence of one listener in ten"
    return "open"


def jobs_of(n):
    if n < 1:
        sys.exit("jobs must be at least 1")
    return min(8, int(n))


def read_csv(path):
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt", newline="") as handle:
        return list(csv.DictReader(handle))


def metadata():
    """Recorders, lays and day kinds. Cached in this process."""
    global _META
    if _META is None:
        recorders = {row["recorder"]: row for row in read_csv(wm() / "recorders.csv")}
        lays = {row["recorder"]: row for row in read_csv(wm() / "lays.csv")}
        days = {}
        for row in read_csv(wm() / "days.csv"):
            days[(row["recorder"], row["day"])] = row.get("kind") or ""
        _META = {"recorders": recorders, "lays": lays, "days": days}
    return _META


def deployment_rows(dep):
    """Recording metadata with the first failing screen. length None when seconds is empty."""
    meta = metadata()
    lay = meta["lays"].get(dep)
    water_from = lay["water_from"] if lay else None
    water_until = lay["water_until"] if lay else None
    out = []
    for row in read_csv(wm() / "recordings" / f"{dep}.csv.gz"):
        stamp = row["recording"]
        seconds = fnum(row.get("seconds"), None)
        length = None if seconds is None else int(seconds)
        noise = fnum(row.get("noise"), 0.0)
        fit = fnum(row.get("fit"), -1.0)
        kind = meta["days"].get((dep, stamp[:8]), "")
        failure = first_failure(dep, stamp, water_from, water_until, noise, fit, kind)
        if length is None and failure is None:
            failure = "no_length"
        out.append({
            "stamp": stamp,
            "length": length,
            "noise": noise,
            "fit": fit,
            "kind": kind,
            "failure": failure,
            "week": week_of(stamp) if STAMP_RE.match(stamp or "") else None,
        })
    return out


def slow_mod():
    global _SLOW
    if _SLOW is None:
        sys.path.insert(0, str(repo() / "experiments" / "adeon"))
        sys.path.insert(0, str(repo() / "experiments" / "slow-listeners"))
        import slow
        _SLOW = slow
    return _SLOW


def scores():
    """lean.Line and flip's F. Imported only when a score or a made-up study is built."""
    global _SCORES
    if _SCORES is None:
        root = repo()
        for folder in ("onset-flip", "onset-level", "onset-lean", "onset-planted-state", "onset-shared-state", "onset-bench"):
            path = str(root / "experiments" / folder)
            if path not in sys.path:
                sys.path.insert(0, path)
        tools = str(root / "tools")
        if tools not in sys.path:
            sys.path.insert(0, tools)
        import onset_bench
        import lean
        import flip
        _SCORES = (onset_bench, lean, flip)
    return _SCORES


def listed_hashes():
    text = (repo() / "experiments" / "onset-single-clicks" / "plan.md").read_text()
    parquet = dict(re.findall(
        r"^\| `([A-Za-z0-9-]+\.parquet)` \| [0-9,]+ \| `([0-9a-f]{64})` \|$", text, re.M))
    csvs = dict(re.findall(
        r"^\| `(\d{4}-[a-z]+\.csv)` \| `([0-9a-f]{64})` \|$", text, re.M))
    if len(parquet) != 32 or len(csvs) != 9 or "noise.parquet" in parquet:
        sys.exit(f"hash list in the plan has {len(parquet)} parquet files and {len(csvs)} csv files")
    return parquet, csvs


def slow_table_hashes():
    """SHA-256 of the committed slow tables, from the version 2 section only."""
    text = (repo() / "experiments" / "onset-single-clicks" / "plan.md").read_text()
    parts = text.split("## Version 2,", 1)
    if len(parts) != 2:
        sys.exit("version 2 plan section missing")
    found = dict(re.findall(
        r"^\| `([A-Za-z0-9-]+\.csv\.gz)` \| `([0-9a-f]{64})` \|$", parts[1], re.M))
    if len(found) != 32:
        sys.exit(f"slow hash list has {len(found)} files")
    return found


def check_rates():
    """The thirteen primary 16 kHz deployments, and the twelve at 8 kHz, as named in version 2."""
    if set(PRIMARY_16) | set(PRIMARY_8) != set(PRIMARY) or set(PRIMARY_16) & set(PRIMARY_8):
        sys.exit("primary rate lists do not partition the primary set")
    recorders = metadata()["recorders"]
    for dep, rate in ((PRIMARY_16, 16000), (PRIMARY_8, 8000)):
        for name in dep:
            got = int(recorders[name]["samples_per_s"])
            if got != rate:
                sys.exit(f"rate mismatch {name}: recorders.csv has {got}, the plan has {rate}")


def deployment_jobs(deps, data, derived, parquet, slow, compare=False):
    return [
        {
            "deployment": dep,
            "data": str(data),
            "derived": str(derived),
            "sha256": parquet[f"{dep}.parquet"],
            "slow_sha256": slow[f"{dep}.csv.gz"],
            "compare": bool(compare),
        }
        for dep in deps
    ]


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_files(folder, names, hashes):
    lines, bad = [], False
    for name in names:
        path = Path(folder) / name
        if not path.is_file():
            lines.append(f"hash file={name} status=missing")
            bad = True
            continue
        ok = sha256_file(path) == hashes[name]
        lines.append(f"hash file={name} status={'ok' if ok else 'mismatch'}")
        if not ok:
            bad = True
    return lines, bad


def as_strings(column):
    """Recording names. The release stores them as a dictionary, in chunks."""
    import pyarrow as pa
    if pa.types.is_dictionary(column.type):
        column = column.cast(pa.string())
    if isinstance(column, pa.ChunkedArray):
        column = column.combine_chunks()
    return np.asarray(column.to_numpy(zero_copy_only=False), dtype="U32")


def load_clicks(path):
    import pyarrow.parquet as pq
    columns = ["recording", "second", "whale", "echo", "bearing", "loud", "low", "alike", "x", "y", "up"]
    table = pq.read_table(path, columns=columns)
    return {
        "recording": as_strings(table.column("recording")),
        "second": np.asarray(table.column("second").to_numpy(zero_copy_only=False), dtype=float),
        "whale": np.asarray(table.column("whale").to_numpy(zero_copy_only=False), dtype=np.int16),
        "echo": np.asarray(table.column("echo").to_numpy(zero_copy_only=False), dtype=bool),
        "bearing": np.asarray(table.column("bearing").to_numpy(zero_copy_only=False), dtype=float),
        "loud": np.asarray(table.column("loud").to_numpy(zero_copy_only=False), dtype=float),
        "low": np.asarray(table.column("low").to_numpy(zero_copy_only=False), dtype=float),
        "alike": np.asarray(table.column("alike").to_numpy(zero_copy_only=False), dtype=float),
        "x": np.asarray(table.column("x").to_numpy(zero_copy_only=False), dtype=float),
        "y": np.asarray(table.column("y").to_numpy(zero_copy_only=False), dtype=float),
        "up": np.asarray(table.column("up").to_numpy(zero_copy_only=False), dtype=float),
    }


def admit_mask(clicks):
    norm = np.sqrt(clicks["x"] ** 2 + clicks["y"] ** 2 + clicks["up"] ** 2)
    return (
        (clicks["loud"] > 11.8)
        & (clicks["alike"] > 0.4)
        & (np.abs(norm - 1.0) < 0.12)
        & np.isfinite(clicks["bearing"])
    )


def match_begins(committed, rebuilt):
    """Greedy one-to-one begins within 2 s. Both arguments are stamp to list of begins."""
    pairs = []
    for stamp, coms in committed.items():
        for i, cb in enumerate(coms):
            for j, rb in enumerate(rebuilt.get(stamp, ())):
                dt = abs(cb - rb)
                if dt <= MATCH_DT:
                    pairs.append((dt, stamp, cb, rb, i, j))
    pairs.sort()
    used_c, used_r = set(), set()
    matched = 0
    for _dt, stamp, _cb, _rb, i, j in pairs:
        if (stamp, i) in used_c or (stamp, j) in used_r:
            continue
        used_c.add((stamp, i))
        used_r.add((stamp, j))
        matched += 1
    return matched


def rebuilt_against_committed(dep, kept, groups_of, clicks, admitted):
    """Call bouts only to record why the committed rows are the callers. Not the pipeline."""
    committed = defaultdict(list)
    all_committed = 0
    for row in read_csv(wm() / "slow" / f"{dep}.csv.gz"):
        all_committed += 1
        if row["recording"] in kept:
            committed[row["recording"]].append(float(row["begin"]))
    rebuilt = defaultdict(list)
    for stamp in kept:
        group = groups_of.get(stamp)
        if group is None or len(group) == 0:
            continue
        take = admitted[group]
        if int(take.sum()) < 5:
            continue
        idx = group[take]
        packed = slow_mod().bouts(
            clicks["second"][idx], clicks["bearing"][idx], clicks["loud"][idx], clicks["low"][idx],
        )
        if dep in VIRGINIA_SET:
            packed = [row for row in packed if float(row[4]) < STEADY_SCATTER]
        rebuilt[stamp] = [float(row[0]) for row in packed]
    return {
        "all_committed": all_committed,
        "committed": int(sum(len(v) for v in committed.values())),
        "rebuilt": int(sum(len(v) for v in rebuilt.values())),
        "matched": int(match_begins(committed, rebuilt)),
    }


def _id_array(values):
    if not values:
        return np.array([], dtype=np.int16)
    return np.array(sorted(values), dtype=np.int16)


def whale_bearings(whale_rows):
    out = defaultdict(list)
    for row in whale_rows:
        out[row["recording"]].append(float(row["bearing"]))
    return out


def centres_without(heard, whale_bearing):
    """Centres with no whale row of that recording within 6 degrees. Not an outcome."""
    missing = 0
    for centre, _times in heard:
        if not any(apart(centre, bearing) <= LISTENER_MATCH for bearing in whale_bearing):
            missing += 1
    return missing


def process_deployment(job):
    try:
        return _process_deployment(job)
    except Exception:
        return {"deployment": job["deployment"], "error": traceback.format_exc()}


def _process_deployment(job):
    """Committed slow rows, caller screens, and listeners. No residual."""
    dep = job["deployment"]
    apply_screens = dep not in SPENT
    slow_path = wm() / "slow" / f"{dep}.csv.gz"
    digest = sha256_file(slow_path)
    if digest != job["slow_sha256"]:
        return {"deployment": dep, "error": f"slow hash mismatch for {dep}"}
    parquet = Path(job["data"]) / f"{dep}.parquet"
    derived = Path(job["derived"])
    derived.mkdir(parents=True, exist_ok=True)
    meta_rows = deployment_rows(dep)
    by_stamp = {row["stamp"]: row for row in meta_rows}
    whale_rows = read_csv(wm() / "whales" / f"{dep}.csv.gz")
    beat_rows = [row for row in read_csv(wm() / "beats.csv.gz") if row["recorder"] == dep]
    props = propeller_ids(whale_rows, beat_rows)
    doubles = double_ids(dep, whale_rows, vac_only_16k=False) if dep in VIRGINIA_SET else set()
    prop_by, double_by = defaultdict(set), defaultdict(set)
    for rec, wid in props:
        prop_by[rec].add(int(wid))
    for rec, wid in doubles:
        double_by[rec].add(int(wid))
    bearings_of = whale_bearings(whale_rows)
    slow_by = defaultdict(list)
    for row in read_csv(slow_path):
        slow_by[row["recording"]].append(row)
    clicks = load_clicks(parquet)
    names = clicks["recording"]
    _uniq, inverse = np.unique(names, return_inverse=True)
    order = np.lexsort((clicks["second"], inverse))
    clicks = {key: value[order] for key, value in clicks.items()}
    names = clicks["recording"]
    inverse = inverse[order]
    splits = np.flatnonzero(np.diff(inverse)) + 1
    groups = np.split(np.arange(len(names)), splits)
    click_of = defaultdict(int)
    groups_of = {}
    for group in groups:
        if len(group) == 0:
            continue
        stamp = str(names[group[0]])
        click_of[stamp] += int(len(group))
        groups_of[stamp] = group
    screens = {name: {"recordings": 0, "clicks": 0} for name in SCREENS}
    screens["kept"] = {"recordings": 0, "clicks": 0}
    screens["no_metadata"] = {"recordings": 0, "clicks": 0}
    seen = set()
    for row in meta_rows:
        seen.add(row["stamp"])
        n = click_of.get(row["stamp"], 0)
        key = row["failure"] if row["failure"] else "kept"
        screens[key]["recordings"] += 1
        screens[key]["clicks"] += n
    for stamp, n in click_of.items():
        if stamp not in seen:
            screens["no_metadata"]["recordings"] += 1
            screens["no_metadata"]["clicks"] += n
    admitted_mask = admit_mask(clicks)
    low_admitted = int(admitted_mask.sum())
    low_over = int(np.count_nonzero(admitted_mask & (clicks["low"] > 0.55)))
    low_not_one = int(np.count_nonzero(admitted_mask & (clicks["low"] != 1.0)))
    low_lowest = float(np.nanmin(clicks["low"][admitted_mask]))
    low_others = int((~admitted_mask).sum())
    low_others_under = int(np.count_nonzero(~admitted_mask & ~(clicks["low"] > 0.55)))
    rate = int(metadata()["recorders"][dep]["samples_per_s"])
    rec_name, rec_length, rec_week, rec_nlisteners = [], [], [], []
    kept_index = {}
    kept = set()
    for row in meta_rows:
        if row["failure"] is not None or row["length"] is None:
            continue
        kept.add(row["stamp"])
        kept_index[row["stamp"]] = len(rec_name)
        rec_name.append(row["stamp"])
        rec_length.append(int(row["length"]))
        rec_week.append(int(row["week"]))
        rec_nlisteners.append(0)
    row_rec, row_begin, row_end, row_gap = [], [], [], []
    row_scatter, row_bearing = [], []
    row_caller, row_screen = [], []
    frame_shares = []
    exclude_by = {}
    echo_admitted = whale_unassigned = 0
    clicks_admitted = clicks_propeller = clicks_final = 0
    empty_f = np.array([], dtype=float)
    empty_i = np.array([], dtype=np.int16)
    empty_b = np.array([], dtype=bool)
    for stamp in rec_name:
        group = groups_of.get(stamp)
        if group is None:
            second = bearing = empty_f
            whale = empty_i
            adm = empty_b
            echo = empty_b
        else:
            second = clicks["second"][group]
            bearing = clicks["bearing"][group]
            whale = clicks["whale"][group]
            adm = admitted_mask[group]
            echo = clicks["echo"][group]
        if adm.size:
            echo_admitted += int(echo[adm].sum())
            whale_unassigned += int(np.count_nonzero(whale[adm] == -1))
        clicks_admitted += int(adm.sum()) if adm.size else 0
        prop_ids = _id_array(prop_by.get(stamp, ()))
        double_ids_here = _id_array(double_by.get(stamp, ()))
        prop = np.isin(whale, prop_ids) if prop_ids.size and whale.size else np.zeros(whale.shape, dtype=bool)
        after_prop = adm & ~prop
        clicks_propeller += int(after_prop.sum()) if after_prop.size else 0
        drop_double = (
            np.isin(whale, double_ids_here) if double_ids_here.size and whale.size else np.zeros(whale.shape, dtype=bool)
        )
        final = after_prop & ~drop_double
        clicks_final += int(final.sum()) if final.size else 0
        bad_parts = [part for part in (prop_ids, double_ids_here) if part.size]
        bad = np.concatenate(bad_parts) if bad_parts else empty_i
        exclude = []
        ordered = sorted(
            slow_by.get(stamp, ()),
            key=lambda r: (float(r["begin"]), float(r["end"]), float(r["gap"])),
        )
        for row in ordered:
            begin, end = float(row["begin"]), float(row["end"])
            gap, scatter = float(row["gap"]), float(row["scatter"])
            row_bearing_i = float(row["bearing"])
            found, marked = window_counts(second, bearing, whale, adm, begin, end, row_bearing_i, bad)
            frame_shares.append(frame_share(found, int(row["clicks"])))
            screen, caller, excludes = classify_row(dep, scatter, gap, marked, found, apply_screens)
            if excludes:
                exclude.append(row_bearing_i)
            row_rec.append(kept_index[stamp])
            row_begin.append(begin)
            row_end.append(end)
            row_gap.append(gap)
            row_scatter.append(scatter)
            row_bearing.append(row_bearing_i)
            row_caller.append(caller)
            row_screen.append(screen)
        exclude_by[stamp] = exclude
    if frame_shares:
        frame_mean = float(np.mean(np.asarray(frame_shares, dtype=float)))
        frame_ok = int(frame_mean >= FRAME_FLOOR)
    else:
        frame_mean = None
        frame_ok = 1
    hear_rec, hear_bearing, hear_counts = [], [], []
    centres = centres_missing = 0
    if frame_ok:
        for stamp in rec_name:
            info = by_stamp[stamp]
            group = groups_of.get(stamp)
            if group is None:
                times = bearings = empty_f
            else:
                whale = clicks["whale"][group]
                adm = admitted_mask[group]
                prop_ids = _id_array(prop_by.get(stamp, ()))
                double_ids_here = _id_array(double_by.get(stamp, ()))
                prop = np.isin(whale, prop_ids) if prop_ids.size else np.zeros(whale.shape, dtype=bool)
                drop_double = np.isin(whale, double_ids_here) if double_ids_here.size else np.zeros(whale.shape, dtype=bool)
                final = adm & ~prop & ~drop_double
                times = clicks["second"][group][final]
                bearings = clicks["bearing"][group][final]
            heard = []
            if times.size >= 30:
                heard = slow_mod().listeners(times, bearings, exclude_by[stamp])
            rec_i = kept_index[stamp]
            rec_nlisteners[rec_i] = len(heard)
            for centre, click_times in heard:
                hear_rec.append(rec_i)
                hear_bearing.append(float(centre))
                hear_counts.append(step_counts(click_times, info["length"]))
            centres += len(heard)
            centres_missing += centres_without(heard, bearings_of.get(stamp, []))
    hear_ptr = [0]
    flat = []
    for counts in hear_counts:
        flat.extend(int(v) for v in counts)
        hear_ptr.append(len(flat))
    rebuilt = None
    if job.get("compare"):
        rebuilt = rebuilt_against_committed(dep, kept, groups_of, clicks, admitted_mask)
    path = derived / f"{dep}.npz"
    tmp = derived / f".{dep}.{multiprocessing.current_process().pid}.npz"
    np.savez(
        tmp,
        schema=np.int64(SCHEMA),
        sha256=np.array(job["sha256"]),
        slow_sha256=np.array(digest),
        frame_ok=np.int8(frame_ok),
        frame_rows=np.int32(len(frame_shares)),
        frame_mean=np.float64(np.nan if frame_mean is None else frame_mean),
        rec_name=np.array(rec_name, dtype="U32"),
        rec_length=np.array(rec_length, dtype=np.int32),
        rec_week=np.array(rec_week, dtype=np.int32),
        rec_nlisteners=np.array(rec_nlisteners, dtype=np.int32),
        row_rec=np.array(row_rec, dtype=np.int32),
        row_begin=np.array(row_begin, dtype=np.float64),
        row_end=np.array(row_end, dtype=np.float64),
        row_gap=np.array(row_gap, dtype=np.float64),
        row_scatter=np.array(row_scatter, dtype=np.float64),
        row_bearing=np.array(row_bearing, dtype=np.float64),
        row_caller=np.array(row_caller, dtype=np.int8),
        row_screen=np.array(row_screen, dtype=np.int8),
        hear_rec=np.array(hear_rec, dtype=np.int32),
        hear_bearing=np.array(hear_bearing, dtype=np.float64),
        hear_ptr=np.array(hear_ptr, dtype=np.int64),
        counts=np.array(flat, dtype=np.int32),
        centres=np.int64(centres),
        centres_without_whale=np.int64(centres_missing),
    )
    tmp.replace(path)
    print(f"processed {dep}", file=sys.stderr)
    return {
        "deployment": dep,
        "screens": screens,
        "clicks_admitted": clicks_admitted,
        "clicks_propeller": clicks_propeller,
        "clicks_final": clicks_final,
        "echo_admitted": echo_admitted,
        "whale_unassigned": whale_unassigned,
        "centres": centres,
        "centres_without_whale": centres_missing,
        "frame_ok": frame_ok,
        "frame_mean": frame_mean,
        "frame_rows": len(frame_shares),
        "low_admitted": low_admitted,
        "low_over": low_over,
        "low_not_one": low_not_one,
        "low_lowest": low_lowest,
        "low_others": low_others,
        "low_others_under": low_others_under,
        "rate": rate,
        "slow_sha256": digest,
        "rebuilt": rebuilt,
        "screens_applied": int(apply_screens),
    }



def _json_default(obj):
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, np.floating):
        return float(obj)
    raise TypeError(f"not json: {type(obj).__name__}")


def _worker_entry(kind, job_path, out_path):
    """One subprocess worker. Job and result are JSON files, never pickle."""
    try:
        payload = json.loads(Path(job_path).read_text())
        if kind == "deployment":
            result = process_deployment(payload)
        elif kind == "sight":
            _init_sight(payload["spec"])
            result = [sight_batch(batch) for batch in payload["batches"]]
        else:
            result = {"error": f"unknown worker {kind}"}
        Path(out_path).write_text(json.dumps(result, default=_json_default))
    except Exception:
        Path(out_path).write_text(json.dumps({"error": traceback.format_exc()}))
        sys.exit(1)


def _subprocess_map(kind, payloads, n):
    """Run JSON jobs in at most n child interpreters. Used when semaphores are blocked."""
    tmp = Path(tempfile.mkdtemp(prefix="onset-workers-"))
    script = str(Path(__file__).resolve())
    py = sys.executable
    results = [None] * len(payloads)
    next_i = 0
    running = []
    try:
        while next_i < len(payloads) or running:
            while next_i < len(payloads) and len(running) < n:
                i = next_i
                next_i += 1
                job = tmp / f"job-{i}.json"
                out = tmp / f"out-{i}.json"
                job.write_text(json.dumps(payloads[i], default=_json_default))
                proc = subprocess.Popen(
                    [py, "-I", "-B", "-u", script, "--worker", kind, str(job), str(out)],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.PIPE,
                )
                running.append([i, proc, out])
            still = []
            progressed = False
            for item in running:
                i, proc, out = item
                if proc.poll() is None:
                    still.append(item)
                    continue
                progressed = True
                err = proc.stderr.read().decode("utf-8", "replace")
                proc.stderr.close()
                if err:
                    sys.stderr.write(err if err.endswith("\n") else err + "\n")
                if proc.returncode != 0 or not out.is_file():
                    for other in still:
                        other[1].kill()
                    sys.exit(2)
                results[i] = json.loads(out.read_text())
            running = still
            if running and not progressed:
                time.sleep(0.2)
    finally:
        for item in running:
            proc = item[1]
            if proc.poll() is None:
                proc.kill()
                proc.wait(timeout=5)
            if proc.stderr is not None and not proc.stderr.closed:
                proc.stderr.close()
        shutil.rmtree(tmp, ignore_errors=True)
    return results


def run_pool(fn, jobs, n):
    if not jobs:
        return []
    if n == 1 or len(jobs) == 1:
        return [fn(job) for job in jobs]
    try:
        context = multiprocessing.get_context("spawn")
        with context.Pool(n) as pool:
            return list(pool.map(fn, jobs))
    except PermissionError:
        sys.stderr.write("semaphore unavailable; using subprocess workers\n")
        return _subprocess_map("deployment", jobs, n)


def run_sight(spec, batches, n):
    if not batches:
        return []
    if n == 1 or len(batches) == 1:
        _init_sight(spec)
        return [sight_batch(batch) for batch in batches]
    try:
        context = multiprocessing.get_context("spawn")
        with context.Pool(n, initializer=_init_sight, initargs=(spec,)) as pool:
            return list(pool.map(sight_batch, batches))
    except PermissionError:
        sys.stderr.write("semaphore unavailable; using subprocess workers\n")
        indexed = list(enumerate(batches))
        width = min(n, len(indexed))
        groups = [indexed[i::width] for i in range(width) if indexed[i::width]]
        payloads = [{"spec": spec, "batches": [batch for _i, batch in group]} for group in groups]
        grouped = _subprocess_map("sight", payloads, len(payloads))
        out = [None] * len(batches)
        for group, rows in zip(groups, grouped):
            if not isinstance(rows, list) or len(rows) != len(group):
                sys.stderr.write("sight worker returned an unexpected payload\n")
                sys.exit(2)
            for (i, _batch), row in zip(group, rows):
                out[i] = row
        return out


def check_results(results):
    bad = [row for row in results if row.get("error")]
    if bad:
        sys.stderr.write(bad[0]["error"])
        sys.exit(2)
    return results


def _copy_field(archive, key):
    return np.array(archive[key])


def _stored_text(archive, key):
    value = archive[key]
    return str(value.item() if getattr(value, "shape", None) == () else value)


def load_npz(path, full):
    """Copy arrays out of the zip before closing it. count never asks for histograms."""
    archive = np.load(path, allow_pickle=False)
    if int(archive["schema"]) != SCHEMA:
        archive.close()
        sys.exit(f"schema mismatch in {path.name}")
    data = {
        "sha256": _stored_text(archive, "sha256"),
        "slow_sha256": _stored_text(archive, "slow_sha256"),
        "frame_ok": int(archive["frame_ok"]),
        "frame_rows": int(archive["frame_rows"]),
        "frame_mean": float(archive["frame_mean"]),
        "rec_name": _copy_field(archive, "rec_name"),
        "rec_length": _copy_field(archive, "rec_length"),
        "rec_week": _copy_field(archive, "rec_week"),
        "rec_nlisteners": _copy_field(archive, "rec_nlisteners"),
        "row_rec": _copy_field(archive, "row_rec"),
        "row_begin": _copy_field(archive, "row_begin"),
        "row_end": _copy_field(archive, "row_end"),
        "row_gap": _copy_field(archive, "row_gap"),
        "row_caller": _copy_field(archive, "row_caller"),
        "row_screen": _copy_field(archive, "row_screen"),
        "centres": int(archive["centres"]),
        "centres_without_whale": int(archive["centres_without_whale"]),
    }
    if full:
        for key in ("row_bearing", "row_scatter", "hear_rec", "hear_bearing", "hear_ptr", "counts"):
            data[key] = _copy_field(archive, key)
    archive.close()
    return data


def rows_of(data, rec_i):
    """Committed rows of one recording: begin, end, gap, caller flag."""
    which = np.flatnonzero(data["row_rec"] == rec_i)
    return [
        (
            float(data["row_begin"][j]),
            float(data["row_end"][j]),
            float(data["row_gap"][j]),
            int(data["row_caller"][j]),
        )
        for j in which
    ]


def kept_study_rows(data, rec_i, examined_here):
    """Caller rows with examined rows removed, as (begin, end, gap) for a second walk."""
    return [
        (row[0], row[1], row[2])
        for row in rows_of(data, rec_i)
        if row[3] and not is_near(row[0], examined_here)
    ]


def screen_loss(data):
    screen = data["row_screen"]
    return {
        "committed": int(len(screen)),
        "sounder": int(np.count_nonzero(screen == 1)),
        "marked": int(np.count_nonzero(screen == 2)),
        "steady": int(np.count_nonzero(screen == 3)),
        "caller": int(np.count_nonzero(data["row_caller"] == 1)),
    }


def fmt_frame(dep, data):
    if int(data["frame_rows"]) == 0:
        mean = "none"
    else:
        mean = f"{float(data['frame_mean']):.4f}"
    status = "pass" if int(data["frame_ok"]) else "left_out"
    return f"frame deployment={dep} rows={int(data['frame_rows'])} mean={mean} status={status}"


def empty_bucket():
    return {
        "cases": 0, "beginnings": 0, "beginnings_total": 0, "listeners": 0,
        "rows": 0, "recordings": 0, "recordings_with_case": 0, "weeks": set(),
        "centres": 0,
    }


def add_bucket(bucket, cases, beginnings, beginnings_total, listeners, rows, week):
    bucket["cases"] += cases
    bucket["beginnings"] += beginnings
    bucket["beginnings_total"] += beginnings_total
    bucket["listeners"] += listeners
    bucket["rows"] += rows
    bucket["recordings"] += 1
    if cases:
        bucket["recordings_with_case"] += 1
        bucket["weeks"].add(week)


def deployment_readings(data, examined, wil_dates, dep):
    """Three readings from committed rows. Does not read histograms.

    A deployment that fails the frame check contributes nothing. The walk sees every
    committed row; a beginning whose row is not a caller is then removed. The recomputed
    bucket removes those rows, and the examined rows, before the walk.
    """
    readings = {name: empty_bucket() for name in ("all", "unexamined", "deciding")}
    recomputed = empty_bucket()
    night_rows = night_cases = 0
    case_rows = []
    if not int(data["frame_ok"]):
        return readings, recomputed, night_rows, night_cases, case_rows
    place = metadata()["recorders"][dep]["place"]
    rate = int(metadata()["recorders"][dep]["samples_per_s"])
    which_set = set_name(dep)
    for i, stamp in enumerate(data["rec_name"]):
        stamp = str(stamp)
        length = int(data["rec_length"][i])
        week = int(data["rec_week"][i])
        listeners = int(data["rec_nlisteners"][i])
        rows = rows_of(data, i)
        caller_rows = [row for row in rows if row[3]]
        examined_here = examined.get(dep, {}).get(stamp, ())
        wil = dep == "WIL2020-371" and stamp[:8] in wil_dates
        walked = caller_beginnings(rows, length)
        groups = {
            "all": walked,
            "unexamined": [row for row in walked if not is_near(row[0], examined_here)],
        }
        if not wil:
            groups["deciding"] = groups["unexamined"]
        night = hour_of(stamp) in NIGHT_HOURS
        if night:
            night_rows += len(caller_rows)
        for name, begins in groups.items():
            with_listener = begins if listeners else []
            cases = len(with_listener) * listeners
            add_bucket(readings[name], cases, len(with_listener), len(begins), listeners, len(caller_rows), week)
            if name == "deciding" and night:
                night_cases += cases
        if not wil:
            again = recomputed_beginnings(
                [row for row in caller_rows if not is_near(row[0], examined_here)], length, ())
            with_listener = again if listeners else []
            add_bucket(
                recomputed, len(with_listener) * listeners, len(with_listener), len(again),
                listeners, len(caller_rows), week,
            )
        for begin, end, gap, _caller in groups["all"]:
            if not listeners:
                continue
            case_rows.append({
                "deployment": dep,
                "recording": stamp,
                "begin": begin,
                "end": end,
                "gap": gap,
                "week": week,
                "listeners": listeners,
                "examined": int(is_near(begin, examined_here)),
                "wil_shared_date": int(wil),
                "rate": rate,
                "place": place,
                "set": which_set,
            })
    return readings, recomputed, night_rows, night_cases, case_rows


def merge_bucket(total, part):
    for key in ("cases", "beginnings", "beginnings_total", "listeners", "rows", "recordings", "recordings_with_case"):
        total[key] += part[key]
    total["weeks"] |= part["weeks"]


def fmt_bucket(prefix, bucket):
    return (
        f"{prefix} cases={bucket['cases']} beginnings={bucket['beginnings']} "
        f"beginnings_total={bucket['beginnings_total']} listeners={bucket['listeners']} "
        f"rows={bucket['rows']} recordings={bucket['recordings']} "
        f"recordings_with_case={bucket['recordings_with_case']} weeks={len(bucket['weeks'])}"
    )


def shared_dates(deps):
    dates = {}
    for dep in deps:
        dates[dep] = {row["stamp"][:8] for row in deployment_rows(dep) if STAMP_RE.match(row["stamp"] or "")}
    return dates


def wil_dates():
    spent = set()
    for dep in SPENT:
        spent |= {row["stamp"][:8] for row in deployment_rows(dep) if STAMP_RE.match(row["stamp"] or "")}
    wil = {row["stamp"][:8] for row in deployment_rows("WIL2020-371") if STAMP_RE.match(row["stamp"] or "")}
    return spent & wil


def load_examined():
    """Recompute T-5184's second reading from the committed tables. No minute click column."""
    begins = defaultdict(dict)
    counts = {"total": 0, "independent": 0, "outside_virginia": 0}
    places = {dep: metadata()["recorders"][dep]["place"] for dep in OTHER}
    for dep in OTHER:
        slow_rows = read_csv(wm() / "slow" / f"{dep}.csv.gz")
        whale_rows = read_csv(wm() / "whales" / f"{dep}.csv.gz")
        cases, begin_map, place = examined_from_rows(
            dep, places[dep], deployment_rows(dep), slow_rows, whale_rows)
        counts["total"] += cases
        if dep not in UNCERTAIN:
            counts["independent"] += cases
            if place != "Virginia Canyons":
                counts["outside_virginia"] += cases
        if begin_map:
            begins[dep] = begin_map
    return begins, counts


def write_cases(rows, derived):
    import io
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["deployment", "recording", "begin", "end", "gap", "week", "listeners", "examined", "wil_shared_date", "rate", "place", "set"])
    for row in sorted(rows, key=lambda r: (r["set"], r["deployment"], r["recording"], r["begin"])):
        writer.writerow([
            row["deployment"], row["recording"], f"{row['begin']:.6f}", f"{row['end']:.6f}",
            f"{row['gap']:.6f}", row["week"], row["listeners"], row["examined"],
            row["wil_shared_date"], row["rate"], row["place"], row["set"],
        ])
    raw = buffer.getvalue().encode()
    if len(raw) >= 1_000_000:
        (Path(derived) / "cases.csv").write_bytes(raw)
        return "cases_file=derived"
    path = repo() / "experiments" / "onset-single-clicks" / "cases.csv"
    path.write_bytes(raw)
    return "cases_file=cases.csv"


def command_count(data, derived, n_jobs):
    check_rates()
    parquet, _csvs = listed_hashes()
    slow = slow_table_hashes()
    names = [f"{dep}.parquet" for dep in OTHER]
    lines, bad = verify_files(data, names, parquet)
    slow_names = [f"{dep}.csv.gz" for dep in OTHER]
    slow_lines, slow_bad = verify_files(wm() / "slow", slow_names, slow)
    lines.extend(slow_lines)
    if bad or slow_bad:
        print("\n".join(lines))
        sys.exit(2)
    hexes = {name: parquet[name] for name in names}
    jobs = deployment_jobs(OTHER, data, derived, parquet, slow, compare=False)
    results = check_results(run_pool(process_deployment, jobs, n_jobs))
    by_dep = {row["deployment"]: row for row in results}
    examined, examined_counts = load_examined()
    shared = wil_dates()
    lines = [f"hash file={name} status=ok" for name in names + slow_names]
    funnels = {which: {screen: {"recordings": 0, "clicks": 0} for screen in list(SCREENS) + ["kept", "no_metadata"]}
               for which in ("primary", "virginia", "uncertain")}
    loss_totals = {which: {"committed": 0, "sounder": 0, "marked": 0, "steady": 0, "caller": 0} for which in funnels}
    click_totals = {which: defaultdict(int) for which in funnels}
    readings = {
        which: {name: empty_bucket() for name in ("all", "unexamined", "deciding")}
        for which in list(funnels) + ["all_other"]
    }
    recomputed = {which: empty_bucket() for which in list(funnels) + ["all_other"]}
    by_place = defaultdict(lambda: {name: empty_bucket() for name in ("all", "unexamined", "deciding")})
    by_rate = {8000: empty_bucket(), 16000: empty_bucket()}
    centres = defaultdict(lambda: [0, 0])
    case_rows = []
    night_rows = night_cases = night_rows_all = night_cases_all = 0
    for dep in OTHER:
        result = by_dep[dep]
        which = set_name(dep)
        for screen, counts in result["screens"].items():
            funnels[which][screen]["recordings"] += counts["recordings"]
            funnels[which][screen]["clicks"] += counts["clicks"]
        for key in ("clicks_admitted", "clicks_propeller", "clicks_final", "echo_admitted", "whale_unassigned"):
            click_totals[which][key] += result[key]
        centres[which][0] += result["centres"]
        centres[which][1] += result["centres_without_whale"]
        design = load_npz(Path(derived) / f"{dep}.npz", full=False)
        if design["sha256"] != hexes[f"{dep}.parquet"] or design["slow_sha256"] != slow[f"{dep}.csv.gz"]:
            sys.exit(f"stored hash mismatch for {dep}")
        loss = screen_loss(design)
        for key in loss_totals[which]:
            loss_totals[which][key] += loss[key]
        lines.append(
            f"callers deployment={dep} set={which} applied=yes committed={loss['committed']} "
            f"sounder={loss['sounder']} marked={loss['marked']} steady={loss['steady']} caller={loss['caller']}"
        )
        lines.append(fmt_frame(dep, design))
        got, again, nrows, ncases, rows = deployment_readings(design, examined, shared, dep)
        place = metadata()["recorders"][dep]["place"]
        rate = int(metadata()["recorders"][dep]["samples_per_s"])
        for name in ("all", "unexamined", "deciding"):
            merge_bucket(readings[which][name], got[name])
            merge_bucket(readings["all_other"][name], got[name])
            merge_bucket(by_place[place][name], got[name])
        merge_bucket(recomputed[which], again)
        merge_bucket(recomputed["all_other"], again)
        if which == "primary":
            merge_bucket(by_rate[rate], got["deciding"])
        if which == "virginia":
            night_rows += nrows
            night_cases += ncases
            night_rows_all += got["all"]["rows"]
            night_cases_all += got["all"]["cases"]
        case_rows.extend(rows)
        lines.append(fmt_bucket(f"reading deployment={dep} which=deciding", got["deciding"]))
    for which in ("primary", "virginia", "uncertain"):
        for screen in list(SCREENS) + ["kept", "no_metadata"]:
            counts = funnels[which][screen]
            lines.append(
                f"funnel set={which} screen={screen} recordings={counts['recordings']} clicks={counts['clicks']}"
            )
        loss = loss_totals[which]
        lines.append(
            f"callers set={which} committed={loss['committed']} sounder={loss['sounder']} "
            f"marked={loss['marked']} steady={loss['steady']} caller={loss['caller']}"
        )
        clicks = click_totals[which]
        lines.append(
            f"clicks set={which} admitted={clicks['clicks_admitted']} "
            f"propeller_kept={clicks['clicks_propeller']} "
            f"double_kept={clicks['clicks_final']} "
            f"echo_admitted={clicks['echo_admitted']} whale_unassigned_admitted={clicks['whale_unassigned']}"
        )
        lines.append(
            f"centres set={which} without_whale_row={centres[which][1]} of={centres[which][0]}"
        )
        for name in ("all", "unexamined", "deciding"):
            lines.append(fmt_bucket(f"reading set={which} which={name}", readings[which][name]))
        lines.append(fmt_bucket(f"recomputed_beginnings set={which}", recomputed[which]))
    for rate, bucket in by_rate.items():
        lines.append(fmt_bucket(f"reading set=primary which=deciding rate={rate}", bucket))
    for place in sorted(by_place):
        lines.append(fmt_bucket(f"reading place={place} which=deciding", by_place[place]["deciding"]))
        lines.append(fmt_bucket(f"reading place={place} which=all", by_place[place]["all"]))
    lines.append(fmt_bucket("reading set=all_other which=deciding", readings["all_other"]["deciding"]))
    lines.append(
        f"examined_cases total={examined_counts['total']} independent={examined_counts['independent']} "
        f"outside_virginia={examined_counts['outside_virginia']} "
        f"published_83_recovered={'yes' if examined_counts['total'] == 83 else 'no'}"
    )
    dates = shared_dates(OTHER)
    places = defaultdict(list)
    for dep in OTHER:
        places[metadata()["recorders"][dep]["place"]].append(dep)
    for place, deps in sorted(places.items()):
        for i, left in enumerate(sorted(deps)):
            for right in sorted(deps)[i + 1:]:
                both = dates[left] & dates[right]
                if both:
                    lines.append(f"overlap place={place} a={left} b={right} dates={len(both)}")
    ae2 = dates.get("AE22023-705", set())
    dates_2023 = {row["stamp"][:8] for row in deployment_rows("2023") if STAMP_RE.match(row["stamp"] or "")}
    lines.append(f"overlap a=AE22023-705 b=2023 dates={len(ae2 & dates_2023)}")
    lines.append(f"wil2020_shared_dates={len(shared)} wil2020_dates_with_spent={','.join(sorted(shared)) or 'none'}")
    lines.append(
        f"virginia night_rows={night_rows} night_cases_deciding={night_cases} "
        f"rows_all={night_rows_all} cases_all={night_cases_all}"
    )
    lines.append(write_cases(case_rows, derived))
    lines.append("count residual=none")
    print("\n".join(lines))


def published_tables(year):
    folder = repo() / "experiments" / "slow-listeners"
    lengths = {}
    for row in read_csv(folder / f"{year}-recordings.csv"):
        lengths[row["recording"]] = int(float(row["seconds"]))
    bouts = defaultdict(list)
    raw = []
    for row in read_csv(folder / f"{year}-bouts.csv"):
        bouts[row["recording"]].append({"begin": float(row["begin"])})
        raw.append((row["recording"], float(row["begin"]), float(row["bearing"])))
    listeners = defaultdict(list)
    for row in read_csv(folder / f"{year}-listeners.csv"):
        if row["who"] == "listener":
            listeners[row["recording"]].append(float(row["bearing"]))
    return lengths, bouts, listeners, raw


def published_cases(year):
    lengths, bouts, listeners, raw = published_tables(year)
    cases = []
    begins = []
    for name, bout in slow_mod().beginnings(lengths, bouts, WINDOW):
        begins.append((name, float(bout["begin"])))
        for bearing in listeners.get(name, []):
            cases.append((name, float(bout["begin"]), bearing))
    return cases, begins, raw, lengths


def steps_of(data, rec_i):
    which = np.flatnonzero(data["hear_rec"] == rec_i)
    steps = []
    for j in which:
        start, stop = int(data["hear_ptr"][j]), int(data["hear_ptr"][j + 1])
        steps.append(data["counts"][start:stop].astype(int).tolist())
    return steps


def h2_score(records):
    """records: (week, steps, seconds, begins). Points are 100 * T / (12 * K)."""
    onset_bench, lean, flip = scores()
    built = []
    dropped = 0
    for week, steps, seconds, begins in records:
        if not steps:
            continue
        table = onset_bench.Table(steps, int(seconds))
        n = len(steps[0])
        valid = range(MINUTE, n - MINUTE + 1)
        for begin in begins:
            step = onset_step(begin)
            if step not in valid:
                dropped += 1
                continue
            built.append((week, lean.line(table).residuals(step)[1], table.cases))
    if not built:
        return {"points": 0.0, "p": 1.0, "cases": 0, "beginnings": 0, "weeks": 0, "dropped": dropped}
    num, cases = onset_bench.by_weeks(None, built)
    total, count = sum(num), sum(cases)
    return {
        "points": 100.0 * total / (MINUTE * count),
        "p": flip.p_flipped(num),
        "cases": int(count),
        "beginnings": len(built),
        "weeks": len(num),
        "dropped": dropped,
    }


def f_p(num):
    return scores()[2].p_flipped(list(num))


def published_screen_hits(data_d, published_rows):
    """Committed rows that C1 or C2 would drop and that match a published bout within 2 s."""
    by_stamp = defaultdict(list)
    for stamp, begin, _bearing in published_rows:
        by_stamp[stamp].append(float(begin))
    hits = []
    for i in range(len(data_d["row_begin"])):
        screen = int(data_d["row_screen"][i])
        if screen not in (1, 2):
            continue
        stamp = str(data_d["rec_name"][int(data_d["row_rec"][i])])
        begin = float(data_d["row_begin"][i])
        for published_begin in by_stamp.get(stamp, ()):
            if abs(begin - published_begin) <= MATCH_DT:
                hits.append((stamp, begin, screen, published_begin))
                break
    return hits


def command_check(data, derived, n_jobs):
    check_rates()
    parquet, csvs = listed_hashes()
    slow = slow_table_hashes()
    lines, bad = verify_files(data, [f"{dep}.parquet" for dep in list(SPENT) + list(OTHER)], parquet)
    csv_lines, csv_bad = verify_files(repo() / "experiments" / "slow-listeners", list(csvs), csvs)
    slow_names = [f"{dep}.csv.gz" for dep in SPENT]
    slow_lines, slow_bad = verify_files(wm() / "slow", slow_names, slow)
    lines.extend(csv_lines)
    lines.extend(slow_lines)
    if bad or csv_bad or slow_bad:
        print("\n".join(lines))
        sys.exit(2)
    expected = {"2022": None, "2024": None, "2023": None}
    published = {}
    for year in SPENT:
        cases, begins, raw, lengths = published_cases(year)
        published[year] = {"cases": cases, "begins": begins, "raw": raw, "lengths": lengths}
        expected[year] = len(cases)
    pool_test = expected["2022"] + expected["2024"]
    lines.append(f"published_cases pool=2022+2024 cases={pool_test} expected=1047")
    lines.append(f"published_cases pool=2023 cases={expected['2023']} expected=559")
    if pool_test != 1047 or expected["2023"] != 559:
        print("\n".join(lines))
        sys.exit(2)
    jobs = deployment_jobs(SPENT, data, derived, parquet, slow, compare=False)
    check_results(run_pool(process_deployment, jobs, n_jobs))
    rebuilt = {}
    for dep in SPENT:
        rebuilt[dep] = load_npz(Path(derived) / f"{dep}.npz", full=True)
        if rebuilt[dep]["sha256"] != parquet[f"{dep}.parquet"] or rebuilt[dep]["slow_sha256"] != slow[f"{dep}.csv.gz"]:
            sys.exit(f"stored hash mismatch for {dep}")
    recovery = {}
    records = {"2022+2024": [], "2023": []}
    frame_failed = False
    for dep in SPENT:
        data_d = rebuilt[dep]
        meta = {row["stamp"]: row for row in deployment_rows(dep)}
        mismatch = screened = absent = 0
        seen_stamp = set()
        for name, seconds in published[dep]["lengths"].items():
            stamp = name.split(".", 1)[1]
            if stamp in seen_stamp:
                continue
            seen_stamp.add(stamp)
            info = meta.get(stamp)
            if info is not None and info["length"] is not None and info["length"] != int(seconds):
                mismatch += 1
        loss = screen_loss(data_d)
        lines.append(fmt_frame(dep, data_d))
        lines.append(
            f"callers deployment={dep} set=spent applied=no committed={loss['committed']} "
            f"sounder={loss['sounder']} marked={loss['marked']} steady={loss['steady']} caller={loss['caller']}"
        )
        pub_raw = []
        for name, begin, bearing in published[dep]["raw"]:
            pub_raw.append((name.split(".", 1)[1], begin, bearing))
        hits = published_screen_hits(data_d, pub_raw)
        if not hits:
            lines.append(f"published_rows_screened deployment={dep} count=0 kept=yes")
        for stamp, begin, screen, published_begin in hits:
            lines.append(
                f"published_row_screened deployment={dep} recording={stamp} begin={begin:.4f} "
                f"screen={screen} published_begin={published_begin:.4f} kept=yes"
            )
        kind, value = None, None
        if not int(data_d["frame_ok"]):
            frame_failed = True
            lines.append(f"transform deployment={dep} status=left_out recovered=0")
        else:
            reb_raw = []
            for i in range(len(data_d["row_begin"])):
                stamp = str(data_d["rec_name"][int(data_d["row_rec"][i])])
                reb_raw.append((stamp, float(data_d["row_begin"][i]), float(data_d["row_bearing"][i])))
            pairs = greedy_pairs(pub_raw, reb_raw)
            diffs = [wrap180(p - c) for p, c in pairs]
            sums = [wrap180(p + c) for p, c in pairs]
            kind, value = fitted_transform(pairs)
            gap_diff = largest_gap(diffs)
            gap_sum = largest_gap(sums)
            if len(pairs) < MIN_MATCHES:
                status = "few"
            elif kind is None:
                status = "neither"
            else:
                status = kind
            value_text = "" if value is None else f"{value:.4f}"
            lines.append(
                f"transform deployment={dep} pairs={len(pairs)} status={status} value={value_text} "
                f"gap_diff={'' if gap_diff is None else f'{gap_diff:.1f}'} "
                f"gap_sum={'' if gap_sum is None else f'{gap_sum:.1f}'}"
            )
        listeners = defaultdict(list)
        begins = defaultdict(list)
        for i, stamp in enumerate(data_d["rec_name"]):
            stamp = str(stamp)
            if int(data_d["rec_nlisteners"][i]):
                for bearing in data_d["hear_bearing"][data_d["hear_rec"] == i]:
                    listeners[stamp].append(float(bearing))
            begins[stamp] = [row[0] for row in caller_beginnings(rows_of(data_d, i), int(data_d["rec_length"][i]))]
        with_beginning = 0
        recovered = 0
        in_kept = 0
        for name, begin, bearing in published[dep]["cases"]:
            stamp = name.split(".", 1)[1]
            info = meta.get(stamp)
            if info is None:
                absent += 1
            elif info["failure"] is not None:
                screened += 1
            else:
                in_kept += 1
            if not any(abs(begin - other) <= MATCH_DT for other in begins.get(stamp, [])):
                continue
            with_beginning += 1
            if kind is None:
                continue
            shifted = [apply_transform(kind, value, item) for item in listeners.get(stamp, [])]
            if any(apart(bearing, item) <= LISTENER_MATCH for item in shifted):
                recovered += 1
        recovery[dep] = recovered
        lines.append(
            f"beginnings deployment={dep} published_cases_with_beginning={with_beginning} "
            f"of={len(published[dep]['cases'])}"
        )
        lines.append(
            f"coverage deployment={dep} published_cases={len(published[dep]['cases'])} "
            f"in_kept_recordings={in_kept} screened_out={screened} absent={absent} "
            f"length_mismatch={mismatch} recovered={recovered}"
        )
        if not int(data_d["frame_ok"]):
            continue
        for i, stamp in enumerate(data_d["rec_name"]):
            steps = steps_of(data_d, i)
            if not steps:
                continue
            begins_i = [row[0] for row in caller_beginnings(rows_of(data_d, i), int(data_d["rec_length"][i]))]
            if not begins_i:
                continue
            pool = "2023" if dep == "2023" else "2022+2024"
            records[pool].append((int(data_d["rec_week"][i]), steps, int(data_d["rec_length"][i]), begins_i))
    floors = {"2022+2024": 943, "2023": 476}
    bands = {
        "2022+2024": ((-1.16, -0.16), (0.1529, 0.2529)),
        "2023": ((-1.35, -0.35), (0.1327, 0.2327)),
    }
    got = {
        "2022+2024": recovery["2022"] + recovery["2024"],
        "2023": recovery["2023"],
    }
    passed = not frame_failed
    for pool, floor in floors.items():
        score = h2_score(records[pool])
        point_band, p_band = bands[pool]
        rec_ok = got[pool] >= floor
        point_ok = point_band[0] <= score["points"] <= point_band[1]
        p_ok = p_band[0] <= score["p"] <= p_band[1]
        passed = passed and rec_ok and point_ok and p_ok
        lines.append(
            f"recovery pool={pool} recovered={got[pool]} of={1047 if pool == '2022+2024' else 559} "
            f"floor={floor} pass={'yes' if rec_ok else 'no'}"
        )
        lines.append(
            f"h2 pool={pool} points={score['points']:.4f} band={point_band[0]},{point_band[1]} "
            f"pass={'yes' if point_ok else 'no'} cases={score['cases']} beginnings={score['beginnings']} "
            f"weeks={score['weeks']} dropped_onset={score['dropped']}"
        )
        lines.append(
            f"fp pool={pool} p={score['p']:.6f} band={p_band[0]},{p_band[1]} pass={'yes' if p_ok else 'no'}"
        )
    lines.append(f"pipeline pass={'yes' if passed else 'no'}")
    print("\n".join(lines))
    return 0 if passed else 0


def build_study_recordings(derived, deps, examined, wil):
    onset_bench, _lean, _flip = scores()
    recs = {}
    for dep in deps:
        path = Path(derived) / f"{dep}.npz"
        if not path.is_file():
            sys.exit(f"missing derived table for {dep}")
        data = load_npz(path, full=True)
        if not int(data["frame_ok"]):
            continue
        for i, stamp in enumerate(data["rec_name"]):
            stamp = str(stamp)
            if dep == "WIL2020-371" and stamp[:8] in wil:
                continue
            examined_here = examined.get(dep, {}).get(stamp, ())
            rows = kept_study_rows(data, i, examined_here)
            if not rows:
                continue
            name = f"{dep}.{stamp}"
            rec = onset_bench.Recording(name, dep, int(data["rec_length"][i]))
            rec.week = int(data["rec_week"][i])
            rec.bouts = rows
            rec.steps = steps_of(data, i)
            rec.bearings = [float(v) for v in data["hear_bearing"][data["hear_rec"] == i]]
            if rec.steps:
                rec.table = onset_bench.Table(rec.steps, rec.seconds)
            recs[name] = rec
    return recs


def study_shape(derived, deps, examined, wil):
    """Whether a ring can be built. Does not read histograms."""
    recordings = with_listeners = 0
    for dep in deps:
        data = load_npz(Path(derived) / f"{dep}.npz", full=False)
        if not int(data["frame_ok"]):
            continue
        for i, stamp in enumerate(data["rec_name"]):
            stamp = str(stamp)
            if dep == "WIL2020-371" and stamp[:8] in wil:
                continue
            examined_here = examined.get(dep, {}).get(stamp, ())
            rows = kept_study_rows(data, i, examined_here)
            if not rows:
                continue
            recordings += 1
            with_listeners += int(int(data["rec_nlisteners"][i]) > 0)
    return recordings, with_listeners


def deciding_weeks(derived, deps, examined, wil):
    weeks = set()
    cases = 0
    for dep in deps:
        data = load_npz(Path(derived) / f"{dep}.npz", full=False)
        got, _again, _nrows, _ncases, _rows = deployment_readings(data, examined, wil, dep)
        weeks |= got["deciding"]["weeks"]
        cases += got["deciding"]["cases"]
    return len(weeks), cases


def sight_batch(job):
    try:
        onset_bench, _lean, flip = scores()
        recs = sight_batch.recs
        found = 0
        state = None if job["world"] == "R" else ("minute", 0.0)
        for seed in range(job["start"], job["start"] + job["count"]):
            rng = random.Random(seed)
            study = onset_bench.make_study(recs, rng, "redrawn", state=state)
            if job["share"] is not None:
                onset_bench.plant(study, "silence", rng, job["share"], start="floor")
            num, _cases = flip.h2_weeks(study)
            if flip.found_flipped(num):
                found += 1
        return {"found": found, "error": None}
    except Exception:
        return {"found": 0, "error": traceback.format_exc()}


def _init_sight(spec):
    examined = spec["examined"]
    wil = set(spec["wil"])
    sight_batch.recs = build_study_recordings(spec["derived"], spec["deps"], examined, wil)


def command_sight(data, derived, n_jobs):
    check_rates()
    parquet, _csvs = listed_hashes()
    slow = slow_table_hashes()
    groups = {
        "primary": list(PRIMARY),
        "virginia": list(VIRGINIA),
        "primary16": list(PRIMARY_16),
    }
    needed = list(PRIMARY) + list(VIRGINIA)
    names = [f"{dep}.parquet" for dep in needed]
    slow_names = [f"{dep}.csv.gz" for dep in needed]
    lines, bad = verify_files(data, names, parquet)
    slow_lines, slow_bad = verify_files(wm() / "slow", slow_names, slow)
    lines.extend(slow_lines)
    if bad or slow_bad:
        print("\n".join(lines))
        sys.exit(2)
    missing = [dep for dep in needed if not (Path(derived) / f"{dep}.npz").is_file()]
    if missing:
        jobs = deployment_jobs(missing, data, derived, parquet, slow, compare=False)
        check_results(run_pool(process_deployment, jobs, n_jobs))
    frame_out = []
    for dep in needed:
        stored = load_npz(Path(derived) / f"{dep}.npz", full=False)
        if stored["sha256"] != parquet[f"{dep}.parquet"] or stored["slow_sha256"] != slow[f"{dep}.csv.gz"]:
            sys.exit(f"stored hash mismatch for {dep}")
        if not int(stored["frame_ok"]):
            frame_out.append(dep)
    examined, _counts = load_examined()
    # examined maps hold sets; the worker initializer receives them through pickle.
    examined_plain = {
        dep: {rec: sorted(values) for rec, values in recs.items()}
        for dep, recs in examined.items()
    }
    wil = sorted(wil_dates())
    passed, _why = pipeline_from_check()
    lines = [f"hash file={name} status=ok" for name in names + slow_names]
    lines.append(f"pipeline_from_check pass={'yes' if passed else 'no'}")
    if frame_out:
        for dep in frame_out:
            lines.append(f"frame_left_out deployment={dep}")
    else:
        lines.append("frame_left_out count=0")
    cells = []
    no_study = set()
    for which, members in groups.items():
        weeks, cases = deciding_weeks(derived, members, examined, set(wil))
        lines.append(f"deciding set={which} weeks={weeks} cases={cases}")
        if which == "primary16":
            lines.append("side set=primary16 decides=no")
        recordings, with_listeners = study_shape(derived, members, examined, set(wil))
        if recordings == 0 or with_listeners == 0:
            lines.append(f"study set={which} status=no_study")
            no_study.add(which)
            if which != "primary16":
                reasons = rule1_reasons(passed, weeks, None, None)
                lines.append(f"rule1 set={which} reading=no reason={'; '.join(reasons)}")
            continue
        lines.append(f"study set={which} status=ok recordings={recordings} with_listeners={with_listeners}")
        for cell_which, kind, share, count, worlds in SIGHT_CELLS:
            if cell_which != which:
                continue
            for world in worlds:
                cells.append({
                    "which": which, "kind": kind, "world": world, "share": share,
                    "start": SEED_START[(which, kind, world)], "count": count, "deps": members,
                })
    # Run one set at a time so each worker holds one set of tables.
    by_key = {}
    for which, members in groups.items():
        which_cells = [cell for cell in cells if cell["which"] == which]
        batches = []
        for cell in which_cells:
            width = 100 if cell["count"] >= 1000 else 50
            for start in range(cell["start"], cell["start"] + cell["count"], width):
                batches.append({
                    "which": cell["which"], "kind": cell["kind"], "world": cell["world"],
                    "share": cell["share"], "start": start,
                    "count": min(width, cell["start"] + cell["count"] - start),
                })
        if not batches:
            continue
        spec = {"derived": str(derived), "deps": members, "examined": examined_plain, "wil": wil}
        got = run_sight(spec, batches, n_jobs)
        failed = [row for row in got if row.get("error")]
        if failed:
            sys.stderr.write(failed[0]["error"])
            sys.exit(2)
        for batch, row in zip(batches, got):
            key = (batch["which"], batch["kind"], batch["world"])
            by_key[key] = by_key.get(key, 0) + row["found"]
    _onset, _lean, flip = scores()
    for which in groups:
        if which in no_study:
            continue
        k_null = {}
        found10_u = None
        for cell_which, kind, _share, count, worlds in SIGHT_CELLS:
            if cell_which != which:
                continue
            for world in worlds:
                key = (which, kind, world)
                found = by_key[key]
                low, high = flip.wilson995(found, count)
                flag = flip.level_flag(found, count) or "level"
                lines.append(
                    f"level set={which} kind={kind} world={world} found={found} of={count} "
                    f"wilson_low={low:.6f} wilson_high={high:.6f} flag={flag} "
                    f"seeds={SEED_START[(which, kind, world)]}"
                )
                if kind == "nothing":
                    k_null[world] = found
                if kind == "silence10" and world == "U":
                    found10_u = found
        if which == "primary16":
            continue
        weeks = next(int(line.split("weeks=")[1].split()[0]) for line in lines if line.startswith(f"deciding set={which} "))
        reasons = rule1_reasons(passed, weeks, k_null, found10_u)
        if reasons:
            lines.append(f"rule1 set={which} reading=no reason={'; '.join(reasons)}")
        else:
            lines.append(f"rule1 set={which} reading=yes")
    print("\n".join(lines))


def pipeline_from_check():
    path = repo() / "experiments" / "onset-single-clicks" / "check.txt"
    if not path.is_file():
        return False, "missing"
    return "pipeline pass=yes" in path.read_text(), "check.txt"


def plan_text_at(commit):
    try:
        out = subprocess.run(
            ["git", "show", f"{commit}:experiments/onset-single-clicks/plan.md"],
            cwd=repo(), check=False, capture_output=True, text=True,
        )
    except OSError:
        return ""
    if out.returncode != 0:
        return ""
    return out.stdout


def require_plan(commit, confirm):
    if confirm != CONFIRM:
        sys.exit("score refused: the confirmation text does not match")
    if not commit or SENTENCE not in plan_text_at(commit):
        sys.exit("score refused: the plan commit does not contain the frozen rule")


def command_score(data, derived, n_jobs, commit, confirm):
    """Real deciding readings. Refuses unless the plan commit and the confirmation match.

    Not run by the count. A failed pipeline check stops before any histogram is read.
    """
    require_plan(commit, confirm)
    check_rates()
    passed, _why = pipeline_from_check()
    if not passed:
        print("rule1 reading=no reason=pipeline check failed")
        return 0
    parquet, _csvs = listed_hashes()
    names = [f"{dep}.parquet" for dep in list(PRIMARY) + list(VIRGINIA)]
    lines, bad = verify_files(data, names, parquet)
    if bad:
        print("\n".join(lines))
        sys.exit(2)
    examined, _counts = load_examined()
    wil = wil_dates()
    _onset, _lean, _flip = scores()
    for which, members in (("primary", PRIMARY), ("virginia", VIRGINIA)):
        records = []
        for dep in members:
            data_d = load_npz(Path(derived) / f"{dep}.npz", full=True)
            if not int(data_d["frame_ok"]):
                continue
            for i, stamp in enumerate(data_d["rec_name"]):
                stamp = str(stamp)
                if dep == "WIL2020-371" and stamp[:8] in wil:
                    continue
                steps = steps_of(data_d, i)
                if not steps:
                    continue
                examined_here = examined.get(dep, {}).get(stamp, ())
                length = int(data_d["rec_length"][i])
                begins = [
                    row[0] for row in caller_beginnings(rows_of(data_d, i), length)
                    if not is_near(row[0], examined_here)
                ]
                if begins:
                    records.append((int(data_d["rec_week"][i]), steps, length, begins))
        score = h2_score(records)
        print(
            f"score set={which} points={score['points']:.4f} p={score['p']:.6f} "
            f"cases={score['cases']} beginnings={score['beginnings']} weeks={score['weeks']} "
            f"dropped_onset={score['dropped']}"
        )
    return 0


def sounder_class_table():
    """Default row rule against T-4601's recording classes. Not a screen and not a tune."""
    path = repo() / "experiments" / "sounder-beat" / "test.csv"
    classes = {}
    for row in read_csv(path):
        key = (row["recorder"], row["stamp"])
        label = row["class"]
        if key in classes and classes[key] != label:
            sys.exit(f"sounder test.csv has two classes for {key[0]} {key[1]}")
        classes[key] = label
    known = ("beat", "short", "none", "unlisted")
    row_counts = {label: [0, 0] for label in known}
    extra_rows = defaultdict(lambda: [0, 0])
    rec_counts = {label: 0 for label in known}
    extra_recs = defaultdict(int)
    for dep in list(SPENT) + list(OTHER):
        by_rec = defaultdict(int)
        for row in read_csv(wm() / "slow" / f"{dep}.csv.gz"):
            marked = int(is_sounder(row["scatter"], row["gap"]))
            stamp = row["recording"]
            label = classes.get((dep, stamp), "unlisted")
            slot = row_counts[label] if label in row_counts else extra_rows[label]
            slot[0] += marked
            slot[1] += 1 - marked
            by_rec[stamp] += marked
        for stamp, n_marked in by_rec.items():
            if n_marked == 0:
                continue
            label = classes.get((dep, stamp), "unlisted")
            if label in rec_counts:
                rec_counts[label] += 1
            else:
                extra_recs[label] += 1
    lines = []
    labels = list(known) + sorted(extra_rows)
    for label in labels:
        marked, unmarked = row_counts[label] if label in row_counts else extra_rows[label]
        lines.append(f"sounder_cross rows class={label} marked={marked} unmarked={unmarked}")
    rec_labels = list(known) + sorted(extra_recs)
    for label in rec_labels:
        n = rec_counts[label] if label in rec_counts else extra_recs[label]
        lines.append(f"sounder_cross recordings_with_mark class={label} recordings={n}")
    return lines


def share_text(over, admitted):
    if int(admitted) == 0:
        return "none"
    return f"{int(over) / int(admitted):.4f}"


def command_callers(data, derived, n_jobs):
    """Frame check, caller screens, the sounder cross-table, low shares, rebuilt rows.

    No residual and no after-minus-before. The rebuilt rows are not stored.
    """
    check_rates()
    parquet, _csvs = listed_hashes()
    slow = slow_table_hashes()
    deps = list(SPENT) + list(OTHER)
    names = [f"{dep}.parquet" for dep in deps]
    slow_names = [f"{dep}.csv.gz" for dep in deps]
    lines, bad = verify_files(data, names, parquet)
    slow_lines, slow_bad = verify_files(wm() / "slow", slow_names, slow)
    lines.extend(slow_lines)
    if bad or slow_bad:
        print("\n".join(lines))
        sys.exit(2)
    jobs = deployment_jobs(deps, data, derived, parquet, slow, compare=True)
    results = check_results(run_pool(process_deployment, jobs, n_jobs))
    by_dep = {row["deployment"]: row for row in results}
    lines = [f"hash file={name} status=ok" for name in names + slow_names]
    loss_totals = {
        which: {"committed": 0, "sounder": 0, "marked": 0, "steady": 0, "caller": 0}
        for which in ("primary", "virginia", "uncertain", "spent")
    }
    rebuilt_totals = {
        which: {"table_rows": 0, "committed": 0, "rebuilt": 0, "matched": 0}
        for which in loss_totals
    }
    low_by_rate = defaultdict(lambda: [0, 0])
    low_values = defaultdict(lambda: [0, 1.0, 0, 0])
    left_out = []
    for dep in deps:
        result = by_dep[dep]
        which = set_name(dep)
        stored = load_npz(Path(derived) / f"{dep}.npz", full=False)
        if stored["sha256"] != parquet[f"{dep}.parquet"] or stored["slow_sha256"] != slow[f"{dep}.csv.gz"]:
            sys.exit(f"stored hash mismatch for {dep}")
        if not int(stored["frame_ok"]):
            left_out.append(dep)
        loss = screen_loss(stored)
        for key in loss_totals[which]:
            loss_totals[which][key] += loss[key]
        applied = "no" if dep in SPENT else "yes"
        lines.append(fmt_frame(dep, stored))
        lines.append(
            f"callers deployment={dep} set={which} applied={applied} committed={loss['committed']} "
            f"sounder={loss['sounder']} marked={loss['marked']} steady={loss['steady']} caller={loss['caller']}"
        )
        info = result.get("rebuilt")
        if not info:
            sys.exit(f"rebuilt comparison missing for {dep}")
        for key in rebuilt_totals[which]:
            rebuilt_totals[which][key] += int(info["all_committed" if key == "table_rows" else key])
        lines.append(
            f"rebuilt deployment={dep} set={which} table_rows={info['all_committed']} "
            f"committed={info['committed']} rebuilt={info['rebuilt']} matched={info['matched']}"
        )
        rate = int(result["rate"])
        admitted = int(result["low_admitted"])
        over = int(result["low_over"])
        low_by_rate[rate][0] += admitted
        low_by_rate[rate][1] += over
        values = low_values[rate]
        values[0] += int(result["low_not_one"])
        values[1] = min(values[1], float(result["low_lowest"]))
        values[2] += int(result["low_others"])
        values[3] += int(result["low_others_under"])
        lines.append(
            f"low deployment={dep} rate={rate} admitted={admitted} over={over} "
            f"share={share_text(over, admitted)} scope=file"
        )
    if left_out:
        for dep in left_out:
            lines.append(f"frame_left_out deployment={dep}")
    else:
        lines.append("frame_left_out count=0")
    for which in ("primary", "virginia", "uncertain", "spent"):
        loss = loss_totals[which]
        applied = "no" if which == "spent" else "yes"
        lines.append(
            f"callers set={which} applied={applied} committed={loss['committed']} sounder={loss['sounder']} "
            f"marked={loss['marked']} steady={loss['steady']} caller={loss['caller']}"
        )
        got = rebuilt_totals[which]
        lines.append(
            f"rebuilt set={which} table_rows={got['table_rows']} committed={got['committed']} "
            f"rebuilt={got['rebuilt']} matched={got['matched']}"
        )
    lines.extend(sounder_class_table())
    for rate in sorted(low_by_rate):
        admitted, over = low_by_rate[rate]
        lines.append(
            f"low rate={rate} admitted={admitted} over={over} share={share_text(over, admitted)} scope=file"
        )
    for rate in sorted(low_values):
        not_one, lowest, others, under = low_values[rate]
        admitted = low_by_rate[rate][0]
        lines.append(
            f"low_values rate={rate} admitted={admitted} not_1.00={not_one} "
            f"share={share_text(not_one, admitted)} lowest={lowest:.2f} "
            f"not_admitted={others} not_admitted_not_over={under} scope=file"
        )
    print("\n".join(lines))


def main(argv):
    if argv and argv[0] == "--worker":
        if len(argv) != 4:
            sys.exit(2)
        _worker_entry(argv[1], argv[2], argv[3])
        return 0
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("callers", "check", "count", "sight", "score"):
        command = sub.add_parser(name)
        command.add_argument("data")
        command.add_argument("--derived", required=True)
        command.add_argument("--jobs", type=int, default=8)
        if name == "score":
            command.add_argument("--plan-commit", default="")
            command.add_argument("--confirm", default="")
    args = parser.parse_args(argv)
    n_jobs = jobs_of(args.jobs)
    derived = Path(args.derived)
    derived.mkdir(parents=True, exist_ok=True)
    if args.cmd == "callers":
        command_callers(args.data, derived, n_jobs)
        return 0
    if args.cmd == "check":
        return command_check(args.data, derived, n_jobs)
    if args.cmd == "count":
        command_count(args.data, derived, n_jobs)
        return 0
    if args.cmd == "sight":
        command_sight(args.data, derived, n_jobs)
        return 0
    if args.cmd == "score":
        return command_score(args.data, derived, n_jobs, args.plan_commit, args.confirm)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]) or 0)
