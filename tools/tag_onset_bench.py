"""How often an onset comparison on tag records says "found" when nothing is there.

    python3 -I tools/tag_onset_bench.py            the table, after the stopping checks
    python3 -I tools/tag_onset_bench.py --quick    40 null studies and 20 planted, 40 chance sets
    python3 -I tools/tag_onset_bench.py --checks   the three stopping checks at full size
    python3 -I tools/tag_onset_bench.py --jobs 4   processes (default: all cores)

The rules are in experiments/tag-onset-bench/plan.md. Numpy builds the score arrays and the
chance sets. A pure Python loop over the full table would take more than about 30 minutes.
The counts, the hashes, the binomial test and the Wilson limits are the standard library.

Nothing in the result depends on the number of processes: each study is a function of its
seed. Progress goes to stderr. The table goes to stdout.

Your own comparison, on the same studies:

    import sys; sys.path.insert(0, "tools")
    from tag_onset_bench import false_alarm

    def my_test(study, rng):
        # study.rows: one per encounter. row.cues, row.buzz, row.click, row.length, row.tag
        return p

    print(false_alarm(my_test, world="W0", size=7, studies=200))
"""

import os

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import argparse
import csv
import datetime as _dt
import gzip
import hashlib
import math
import random
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from multiprocessing import get_context
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
EXTRACT = ROOT / "experiments" / "dc-blackfish-audit" / "extract"
AUDIT_SHA = "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d"
MTAB_SHA = "e4277e3ffa4b596f8182f6c03256f9ea474e1e279bdf199ca0366647d6e74c77"

WINDOW = 120
NEAR = 60
SLIDE_2 = 120
SLIDE_20 = 1200
CLOCK_LO = 120
CLOCK_HI = 1200
HUNT_GAP = 480.0
HUNT_MIN = 600.0
MIN_BUZZ = 50
START_WITHIN = 12 * 3600
DAY = 86400
SETS = 200
BOOT = 1000
FLIP_MC = 999
NULL_N = 2000
PLANT_N = 1000
BUSY_CUES = 40
COMPS = ("Zb", "Zf", "Zs", "Ta", "Tn", "S2", "S20", "Ck", "In", "Me", "Mp", "Oh", "Rf")
LISTENERS = (
    "sw05_196a", "sw05_199c", "sw09_141a", "sw09_142a", "sw09_153a", "sw09_160a",
    "sw10_147a", "sw10_149a", "sw10_150a", "sw16_126a", "sw16_130a", "sw16_134b",
    "sw16_135a", "sw16_136a", "sw17_179a", "sw17_180a", "sw17_182a", "sw17_184a",
    "sw17_186b", "sw17_188a", "sw17_191a", "sw19_241a", "sw19_243a", "sw19_244a",
    "sw19_248b", "sw19_250a", "sw19_253c", "sw19_254a", "sw19_259b",
)

DATA = None
_BOOT = {}
_FLIPS = {}


def mix(seed, branch):
    """Stream seed. Branch 0 is the draw and the plant. Branches 1 to 13 are the comparisons."""
    return (int(seed) * 1000003 + int(branch) * 9176) % 2**32


def generator(seed, branch):
    return np.random.Generator(np.random.PCG64(mix(seed, branch)))


def isec(t):
    """Nearest integer second. Halves go up for these positive times."""
    return int(math.floor(float(t) + 0.5))


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def band_p(observed, sets):
    """p = (k + 1) / (n + 1). A missing score, and a tie, count as far from zero."""
    if observed is None or (isinstance(observed, float) and math.isnan(observed)):
        return 1.0
    values = np.asarray(sets, dtype=np.float64).ravel()
    if values.size == 0:
        return 1.0
    far = np.isnan(values) | (np.abs(values) >= abs(float(observed)) - 1e-12)
    return (int(np.count_nonzero(far)) + 1) / (values.size + 1)


def wilson(k, n, z=1.96):
    """95% Wilson limits of k successes in n trials."""
    if n <= 0:
        return (float("nan"), float("nan"))
    p = k / n
    mid = p + z * z / (2 * n)
    half = z * math.sqrt(p * (1 - p) / n + (z / (2 * n)) ** 2)
    den = 1 + z * z / n
    return (mid - half) / den, (mid + half) / den


def honest_cut(null_ps, planted_ps):
    """Planted share at the largest null p that still finds at most 5%, and that p."""
    if not null_ps or not planted_ps:
        return None, None
    cuts = [c for c in sorted(set(null_ps)) if sum(p <= c + 1e-12 for p in null_ps) / len(null_ps) <= 0.05]
    if not cuts:
        return None, None
    cut = cuts[-1]
    share = sum(p <= cut + 1e-12 for p in planted_ps) / len(planted_ps)
    return share, cut


def sign_p(means):
    """Two-sided sign test. Exact zeros are dropped. Probabilities are ratios of comb."""
    kept = [m for m in means if abs(m) > 1e-12]
    n = len(kept)
    if n == 0:
        return 1.0
    k = sum(m > 0 for m in kept)
    left = sum(math.comb(n, i) for i in range(k + 1))
    right = sum(math.comb(n, i) for i in range(k, n + 1))
    return min(1.0, 2 * min(left, right) / 2**n)


def boot_index(m):
    """1,000 resamples, fixed by random.Random(0) for this m."""
    if m not in _BOOT:
        rng = random.Random(0)
        _BOOT[m] = [[rng.randrange(m) for _ in range(m)] for _ in range(BOOT)]
    return _BOOT[m]


def flip_index(m):
    """999 sign patterns, fixed by random.Random(1). Used when m > 12."""
    if m not in _FLIPS:
        rng = random.Random(1)
        _FLIPS[m] = [[rng.choice((-1, 1)) for _ in range(m)] for _ in range(FLIP_MC)]
    return _FLIPS[m]


def boot_p(means):
    """Bootstrap of the encounter mean against zero. A draw of exactly 0 counts on both sides."""
    m = len(means)
    if m == 0:
        return 1.0
    values = np.asarray(means, dtype=np.float64)
    draws = values[np.asarray(boot_index(m), dtype=np.int64)].mean(axis=1)
    below = int(np.count_nonzero(draws <= 0.0))
    above = int(np.count_nonzero(draws >= 0.0))
    return min(1.0, 2 * min(below, above) / BOOT)


def flip_p(means):
    """Sign flips of whole encounters. At m <= 12 every pattern is counted, the observed one too."""
    m = len(means)
    if m == 0:
        return 1.0
    values = np.asarray(means, dtype=np.float64)
    observed = abs(float(values.sum()))
    if m <= 12:
        far = 0
        bits = np.arange(m)
        for mask in range(1 << m):
            signs = np.where((mask >> bits) & 1, 1.0, -1.0)
            if abs(float((values * signs).sum())) >= observed - 1e-12:
                far += 1
        return far / (1 << m)
    patterns = np.asarray(flip_index(m), dtype=np.float64)
    sums = np.abs(patterns @ values)
    return (1 + int(np.count_nonzero(sums >= observed - 1e-12))) / (FLIP_MC + 1)


def score_arrays(buzz_count, click_count):
    """After minus before at every second. Only indices WINDOW .. length-WINDOW-1 are used."""
    length = len(buzz_count)
    out_b = np.zeros(length, dtype=np.float64)
    out_c = np.zeros(length, dtype=np.float64)
    if length <= 2 * WINDOW:
        return out_b, out_c
    pref_b = np.empty(length + 1, dtype=np.float64)
    pref_c = np.empty(length + 1, dtype=np.float64)
    pref_b[0] = 0.0
    pref_c[0] = 0.0
    np.cumsum(buzz_count, out=pref_b[1:])
    np.cumsum(click_count, out=pref_c[1:])
    js = np.arange(WINDOW, length - WINDOW)
    out_b[js] = (pref_b[js + WINDOW + 1] - pref_b[js + 1]) - (pref_b[js] - pref_b[js - WINDOW])
    out_c[js] = (pref_c[js + WINDOW + 1] - pref_c[js + 1]) - (pref_c[js] - pref_c[js - WINDOW])
    return out_b, out_c


def window_ok(idx, length):
    return WINDOW <= int(idx) <= length - WINDOW - 1


def _merge_intervals(pairs):
    """Union of [start, end) pieces. Touching or overlapping pieces become one."""
    merged = []
    for start, end in sorted(pairs):
        if end <= start:
            continue
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged


def _paint(count, start, end, g0, length):
    """Add the overlap of [start, end) onto each integer second."""
    if end <= start:
        return
    first = int(math.floor(start))
    last = int(math.floor(end - 1e-12))
    for second in range(first, last + 1):
        left = start if start > second else second
        right = end if end < second + 1 else second + 1
        idx = second - g0
        if right > left and 0 <= idx < length:
            count[idx] += right - left


def coverage(intervals, g0, length):
    """Clicking in each integer second: the union of the intervals, capped at 1."""
    count = np.zeros(length, dtype=np.float64)
    for start, end in _merge_intervals(intervals):
        _paint(count, start, end, g0, length)
    np.minimum(count, 1.0, out=count)
    return count


class Tag:
    """One wearer on a grid of integer seconds."""

    def __init__(self, name, g0, buzz_count, click_count, hunts, t0):
        self.name = name
        self.g0 = int(g0)
        self.t0 = float(t0)
        self.buzz_count = np.asarray(buzz_count, dtype=np.float64)
        self.click_count = np.asarray(click_count, dtype=np.float64)
        self.length = len(self.buzz_count)
        self.g1 = self.g0 + self.length - 1
        self.buzz, self.click = score_arrays(self.buzz_count, self.click_count)
        self.hunts = [(float(a), float(b)) for a, b in hunts]
        self.hunt_start = np.array([h[0] for h in self.hunts], dtype=np.float64)
        self.hunt_end = np.array([h[1] for h in self.hunts], dtype=np.float64)
        self.segments = []
        self.seg_of = np.full(self.length, -1, dtype=np.int16)
        self.hunt_index = np.full(self.length, -1, dtype=np.int16)
        self.hunt_hi = {}
        self.events = []
        self._index_hunts()

    def _index_hunts(self):
        spans = []
        for kid, (hs, he) in enumerate(self.hunts):
            lo = max(0, isec(hs) - self.g0)
            hi = min(self.length - 1, isec(he) - self.g0)
            if lo <= hi:
                self.hunt_hi[kid] = hi
                self.hunt_index[lo:hi + 1] = kid
                spans.append((lo, hi))
        spans.sort()
        pieces = []
        cursor = 0
        for lo, hi in spans:
            if lo > cursor:
                pieces.append((cursor, lo - 1))
            if hi >= lo:
                pieces.append((lo, hi))
            cursor = max(cursor, hi + 1)
        if self.length and cursor <= self.length - 1:
            pieces.append((cursor, self.length - 1))
        self.segments = pieces
        for sid, (lo, hi) in enumerate(pieces):
            if hi >= lo:
                self.seg_of[lo:hi + 1] = sid


def prefix_tag(tag, cut):
    """The same wearer, on the seconds that start strictly before cut. Hunts keep their numbers."""
    last = min(tag.g1, int(math.floor(cut - 1e-9)))
    length = max(1, last - tag.g0 + 1)
    length = min(length, tag.length)
    short = Tag(tag.name, tag.g0, tag.buzz_count[:length].copy(), tag.click_count[:length].copy(), tag.hunts, tag.t0)
    short.events = tag.events
    return short


def _hunts_of(intervals):
    """Merge overlapping intervals, including a point of zero length. A gap over 480 s starts a hunt.

    A zero-length row is kept. It can sit in a gap and join two trains under the 480 s rule.
    The hunt count in the plan was made with those rows included. Click coverage does not use them:
    a point adds no time.
    """
    segs = sorted((a, b) for a, b, _lab in intervals)
    if not segs:
        return []
    merged = [[segs[0][0], segs[0][1]]]
    for start, end in segs[1:]:
        if start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    hunts = []
    hs, he = merged[0]
    for start, end in merged[1:]:
        if start - he <= HUNT_GAP:
            he = end
        else:
            hunts.append((hs, he))
            hs, he = start, end
    hunts.append((hs, he))
    return [(a, b) for a, b in hunts if b - a >= HUNT_MIN]


def choose_listener(members, buzz_n):
    """The qualifying tag with the most buzzes. A tie breaks by name."""
    eligible = [name for name in members if buzz_n.get(name, 0) >= MIN_BUZZ]
    if not eligible:
        return None
    return sorted(eligible, key=lambda name: (-buzz_n[name], name))[0]


def components(names, spans):
    """Encounters and the number of overlapping pairs. spans[name] = (t0, t1)."""
    parent = {name: name for name in names}

    def find(name):
        while parent[name] != name:
            parent[name] = parent[parent[name]]
            name = parent[name]
        return name

    pairs = 0
    ordered = list(names)
    for i, left in enumerate(ordered):
        a0, a1 = spans[left]
        for right in ordered[i + 1:]:
            b0, b1 = spans[right]
            overlaps = a0 < b1 and b0 < a1
            if overlaps:
                pairs += 1
            if overlaps or abs(a0 - b0) <= START_WITHIN:
                ra, rb = find(left), find(right)
                if ra != rb:
                    parent[rb] = ra
    groups = defaultdict(list)
    for name in ordered:
        groups[find(name)].append(name)
    return list(groups.values()), pairs


def _check_census(census, listeners):
    expect = {
        "rows": 37663, "rc": 27606, "buzz": 10057, "tags": 44, "ge50": 41,
        "dates": 33, "years": 7, "hours": 701.53, "hmin": 4.12, "hmax": 31.84,
        "pairs": 15, "components": 31, "qualifying": 29, "hunts": 686,
        "buzz_in": 10038, "buzz_out": 19,
    }
    bad = [f"{key} got {census[key]} wanted {expect[key]}" for key in expect if census[key] != expect[key]]
    if tuple(listeners) != LISTENERS:
        bad.append("listeners differ from the plan")
    if bad:
        for line in bad:
            print("COUNT " + line, file=sys.stderr)
        raise SystemExit("counts do not match the plan")


def load():
    """Read the extract, check the hashes and the counts, and build every tag."""
    audit = EXTRACT / "s2648r_audit_rc_buzz.csv.gz"
    mtab = EXTRACT / "s2648r_mtabs_c2b.csv.gz"
    if sha256(audit) != AUDIT_SHA or sha256(mtab) != MTAB_SHA:
        raise SystemExit("SHA-256 mismatch on the extract")
    raw = defaultdict(list)
    offsets = {}
    with gzip.open(audit, "rt", newline="") as handle:
        for row in csv.DictReader(handle):
            name = row["ind"]
            start = float(row["GMTtime"])
            dur = float(row["duration"])
            label = row["label"]
            if label not in ("RC", "BUZZ"):
                raise SystemExit("unexpected label " + label)
            off = start - float(row["sfromtot"])
            if name in offsets and abs(off - offsets[name]) > 0.05:
                raise SystemExit("clock offset is not constant for " + name)
            offsets[name] = off
            raw[name].append((start, start + dur, label))

    tags = {}
    rows = rc = buzz = 0
    years, dates, spans_h = set(), set(), []
    buzz_n = {}
    hunts_n = buzz_in = buzz_out = 0
    ends = {}
    for name, intervals in raw.items():
        rows += len(intervals)
        t0 = min(a for a, _b, _l in intervals)
        t1 = max(b for _a, b, _l in intervals)
        ends[name] = (t0, t1)
        spans_h.append((t1 - t0) / 3600)
        stamp = _dt.datetime.fromtimestamp(t0, _dt.timezone.utc)
        years.add(stamp.year)
        dates.add(stamp.strftime("%Y-%m-%d"))
        n_buzz = sum(lab == "BUZZ" for _a, _b, lab in intervals)
        buzz_n[name] = n_buzz
        buzz += n_buzz
        rc += sum(lab == "RC" for _a, _b, lab in intervals)
        hunts = _hunts_of(intervals)
        hunts_n += len(hunts)
        g0 = isec(t0)
        length = isec(t1) - g0 + 1
        bcount = np.zeros(length, dtype=np.float64)
        ev = []
        for start, end, lab in intervals:
            if lab != "BUZZ":
                continue
            idx = isec(start) - g0
            if 0 <= idx < length:
                bcount[idx] += 1
            hunt = -1
            for kid, (hs, he) in enumerate(hunts):
                if hs <= start <= he:
                    hunt = kid
                    break
            if hunt >= 0:
                buzz_in += 1
            else:
                buzz_out += 1
            ev.append((start, isec(start), hunt))
        ccount = coverage([(a, b) for a, b, lab in intervals if lab == "RC"], g0, length)
        tag = Tag(name, g0, bcount, ccount, hunts, t0)
        tag.events = ev
        tags[name] = tag

    groups, pairs = components(sorted(tags), ends)
    qualifying = []
    for members in groups:
        listener = choose_listener(members, buzz_n)
        if listener is None:
            continue
        qualifying.append((tags[listener].t0, listener, tuple(sorted(members))))
    qualifying.sort()
    listeners = [listener for _t, listener, _m in qualifying]
    census = {
        "rows": rows, "rc": rc, "buzz": buzz, "tags": len(tags),
        "ge50": sum(n >= MIN_BUZZ for n in buzz_n.values()),
        "dates": len(dates), "years": len(years),
        "hours": round(sum(spans_h), 2), "hmin": round(min(spans_h), 2), "hmax": round(max(spans_h), 2),
        "hunts": hunts_n, "buzz_in": buzz_in, "buzz_out": buzz_out,
        "pairs": pairs, "components": len(groups), "qualifying": len(qualifying),
    }
    _check_census(census, listeners)
    pool = {}
    eligible_names = sorted(name for name, n in buzz_n.items() if n >= MIN_BUZZ)
    for _t, listener, members in qualifying:
        blocked = set(members)
        pool[listener] = [name for name in eligible_names if name not in blocked]
        if blocked & set(pool[listener]):
            raise SystemExit("stranger pool meets the encounter of " + listener)
    first = {}
    with gzip.open(mtab, "rt", newline="") as handle:
        for row in csv.DictReader(handle):
            name = row["ind"]
            if name not in tags or row["Session"] == "Baseline":
                continue
            second = float(row["sfromtot"])
            if name not in first or second < first[name]:
                first[name] = second
    cuts = {name: offsets[name] + second for name, second in first.items()}
    return {
        "tags": tags, "encounters": qualifying, "pool": pool, "cuts": cuts,
        "census": census, "prefix": {}, "cache": {}, "means": {}, "busy": {},
    }


def cue_indices(stranger, listener, mapping, kind):
    """Listener grid indices for one kind of cue, in time order."""
    if kind == "end":
        events = [(he, isec(he), k) for k, (_hs, he) in enumerate(stranger.hunts)]
    else:
        events = stranger.events
    out = []
    for raw, second, hunt in events:
        if kind == "buzz" and hunt < 0:
            continue
        idx = _place(mapping, raw, second, hunt, stranger, listener)
        if idx is not None:
            out.append(idx)
    if not out:
        return np.zeros(0, dtype=np.int32)
    arr = np.asarray(out, dtype=np.int32)
    return arr[np.argsort(arr, kind="stable")]


def _place(mapping, raw, second, hunt, stranger, listener):
    if mapping == "W0":
        return place_clock(second, listener)
    if mapping == "W0s":
        idx = int(second) - stranger.g0
        return idx if window_ok(idx, listener.length) else None
    if mapping == "W1":
        return place_hunt(raw, hunt, stranger, listener)
    raise ValueError(mapping)


def place_clock(second, tag):
    """Grid index of this UTC time of day, the one closest to the middle of the record."""
    sod = int(second) % DAY
    day0 = tag.g0 - (tag.g0 % DAY)
    mid = (tag.g0 + tag.g1) / 2.0
    best = None
    for step in range(-1, 4):
        cand = day0 + sod + DAY * step
        idx = cand - tag.g0
        if window_ok(idx, tag.length):
            dist = abs(cand - mid)
            if best is None or dist < best[0] - 1e-9 or (abs(dist - best[0]) <= 1e-9 and cand < best[1]):
                best = (dist, cand, idx)
    return None if best is None else best[2]


def place_hunt(raw_time, hunt_index, stranger, listener):
    """Grid index after mapping hunt k onto hunt k, keeping the fraction along the hunt."""
    if hunt_index < 0 or hunt_index >= len(listener.hunts) or hunt_index >= len(stranger.hunts):
        return None
    hs, he = stranger.hunts[hunt_index]
    if he <= hs:
        return None
    ls, le = listener.hunts[hunt_index]
    rel = (float(raw_time) - hs) / (he - hs)
    image = ls + rel * (le - ls)
    idx = isec(image) - listener.g0
    return idx if window_ok(idx, listener.length) else None


def _mean_or_nan(arr, cues):
    if len(cues) == 0:
        return np.nan
    return float(arr[np.asarray(cues, dtype=np.int64)].mean())


def busy_index(tag):
    """Seconds whose previous 120 s hold at least 60 of clicking and whose next 120 hold at most 10."""
    length = tag.length
    if length <= 2 * WINDOW:
        return np.zeros(0, dtype=np.int64)
    pref = np.empty(length + 1, dtype=np.float64)
    pref[0] = 0.0
    np.cumsum(tag.click_count, out=pref[1:])
    js = np.arange(WINDOW, length - WINDOW)
    before = pref[js] - pref[js - WINDOW]
    after = pref[js + WINDOW + 1] - pref[js + 1]
    return js[(before >= 60.0) & (after <= 10.0)].astype(np.int64)


def prepare(data):
    """Prefix tags, cue indices, the reference means, and the busy seconds."""
    for name, cut in data["cuts"].items():
        data["prefix"][name] = prefix_tag(data["tags"][name], cut)
    cache = {}
    for _t, listener, _m in data["encounters"]:
        full = data["tags"][listener]
        short = data["prefix"].get(listener, full)
        for stranger in data["pool"][listener]:
            other = data["tags"][stranger]
            for mapping in ("W0", "W1", "W0s"):
                for kind in ("buzz", "end"):
                    cache[(listener, stranger, mapping, kind, False)] = cue_indices(other, full, mapping, kind)
                    cache[(listener, stranger, mapping, kind, True)] = cue_indices(other, short, mapping, kind)
    data["cache"] = cache
    means = {}
    for _t, listener, _m in data["encounters"]:
        pool = data["pool"][listener]
        for mapping in ("W0", "W1", "W0s"):
            for kind in ("buzz", "end"):
                for exposure in (False, True):
                    tag = data["prefix"].get(listener, data["tags"][listener]) if exposure else data["tags"][listener]
                    buzz_m = np.empty(len(pool), dtype=np.float64)
                    click_m = np.empty(len(pool), dtype=np.float64)
                    for i, stranger in enumerate(pool):
                        cues = cache[(listener, stranger, mapping, kind, exposure)]
                        buzz_m[i] = _mean_or_nan(tag.buzz, cues)
                        click_m[i] = _mean_or_nan(tag.click, cues)
                    means[(listener, mapping, kind, exposure)] = {"buzz": buzz_m, "click": click_m}
    data["means"] = means
    busy = {name: busy_index(tag) for name, tag in data["tags"].items()}
    data["busy"] = busy
    data["census"]["busy_min"] = int(min(len(v) for v in busy.values()))
    # Every study reads these arrays and none may write them. A test handed to false_alarm
    # that edits one in place now raises, where it would have changed every later study.
    shared = []
    for made in list(data["tags"].values()) + list(data["prefix"].values()):
        shared += [made.buzz, made.click, made.buzz_count, made.click_count]
    for block in means.values():
        shared += [block["buzz"], block["click"]]
    shared += list(cache.values()) + list(busy.values())
    for arr in shared:
        if isinstance(arr, np.ndarray):
            arr.flags.writeable = False
    return data


def ensure():
    global DATA
    if DATA is None:
        print("loading extract", file=sys.stderr, flush=True)
        DATA = prepare(load())
        print("extract ready", file=sys.stderr, flush=True)
    return DATA


def _worker_init():
    ensure()


# ---------------------------------------------------------------- chance sets


def _mean_at(arr, idx, valid):
    """Mean of arr at idx where valid, per row. idx and valid have shape (sets, cues)."""
    safe = np.clip(idx, 0, len(arr) - 1)
    vals = np.where(valid, arr[safe], np.nan)
    counts = valid.sum(axis=1)
    sums = np.nansum(vals, axis=1)
    out = np.full(idx.shape[0], np.nan, dtype=np.float64)
    np.divide(sums, counts, out=out, where=counts > 0)
    return out


def shift_means(arr, cues, offsets, circular):
    """Encounter means after moving every cue by offsets. One offset per chance set."""
    n_sets = len(offsets)
    if len(cues) == 0:
        return np.full(n_sets, np.nan)
    length = len(arr)
    cues = np.asarray(cues, dtype=np.int64)
    offsets = np.asarray(offsets, dtype=np.int64)
    if circular:
        idx = (cues[None, :] + offsets[:, None]) % length
    else:
        idx = cues[None, :] + offsets[:, None]
    valid = (idx >= WINDOW) & (idx <= length - WINDOW - 1)
    return _mean_at(arr, idx, valid)


def draw_circular(rng, length, n_sets, min_dist):
    """Uniform offsets on the circle. Refuse those whose shorter way to 0 is under min_dist.

    The first draw always happens, so a tag with no legal offset still advances the stream
    by n_sets. Real records are long enough that S20 has a legal offset.
    """
    if length <= 0:
        return None
    off = rng.integers(0, length, size=n_sets)
    if min_dist <= 0:
        return off
    if min_dist > length // 2:
        return None
    bad = np.minimum(off, (length - off) % length) < min_dist
    guard = 0
    while bool(bad.any()):
        n_bad = int(bad.sum())
        off[bad] = rng.integers(0, length, size=n_bad)
        bad = np.minimum(off, (length - off) % length) < min_dist
        guard += 1
        if guard > 10000:
            return None
    return off


def draw_clock(rng, n_sets):
    """A clock error of 2 to 20 minutes, either way, one error per chance set."""
    signs = rng.integers(0, 2, size=n_sets) * 2 - 1
    mags = rng.integers(CLOCK_LO, CLOCK_HI + 1, size=n_sets)
    return signs * mags


def _combine(columns):
    """Mean across encounters of a (sets,) column, skipping encounters that abstain."""
    if not columns:
        return np.zeros(0, dtype=np.float64)
    mat = np.vstack(columns)
    counts = np.sum(~np.isnan(mat), axis=0)
    sums = np.nansum(mat, axis=0)
    out = np.full(mat.shape[1], np.nan)
    np.divide(sums, counts, out=out, where=counts > 0)
    return out


def _observed_mean(values):
    kept = [v for v in values if v is not None and not (isinstance(v, float) and math.isnan(v))]
    if not kept:
        return None
    return float(sum(kept) / len(kept))


def _nan_sets(n_sets):
    return np.full(n_sets, np.nan, dtype=np.float64)


def within_means(arr, cues, tag, rng, n_sets):
    """Turn the cues around inside the segment that holds them. One offset per segment."""
    nseg = len(tag.segments)
    if nseg == 0:
        return _nan_sets(n_sets)
    bounds = np.asarray(tag.segments, dtype=np.int64)
    slens = bounds[:, 1] - bounds[:, 0] + 1
    off = np.minimum((rng.random((n_sets, nseg)) * slens).astype(np.int64), slens - 1)
    if len(cues) == 0:
        return _nan_sets(n_sets)
    cues = np.asarray(cues, dtype=np.int64)
    inside = (cues >= 0) & (cues < tag.length)
    seg = np.full(len(cues), -1, dtype=np.int64)
    seg[inside] = tag.seg_of[cues[inside]]
    keep = seg >= 0
    if not np.any(keep):
        return _nan_sets(n_sets)
    cues = cues[keep]
    seg = seg[keep]
    lo = bounds[seg, 0]
    slen = slens[seg]
    pos = cues - lo
    idx = lo[None, :] + (pos[None, :] + off[:, seg]) % slen[None, :]
    valid = (idx >= WINDOW) & (idx <= tag.length - WINDOW - 1)
    return _mean_at(arr, idx, valid)


def _control_bounds(tag, cues):
    """Up to two integer intervals of matched seconds for each cue. Ends are exclusive."""
    cues = np.asarray(cues, dtype=np.int64)
    n = len(cues)
    a1 = np.zeros(n, dtype=np.int64)
    b1 = np.zeros(n, dtype=np.int64)
    a2 = np.zeros(n, dtype=np.int64)
    b2 = np.zeros(n, dtype=np.int64)
    if n == 0 or not tag.segments:
        return a1, b1, a2, b2
    bounds = np.asarray(tag.segments, dtype=np.int64)
    vlo, vhi = WINDOW, tag.length - WINDOW
    for i, cue in enumerate(cues.tolist()):
        if not window_ok(cue, tag.length):
            continue
        sid = int(tag.seg_of[cue])
        if sid < 0:
            continue
        lo, hi = int(bounds[sid, 0]), int(bounds[sid, 1])
        length = hi - lo + 1
        t1 = lo + length // 3
        t2 = lo + 2 * (length // 3)
        if cue < t1:
            span = (lo, t1)
        elif cue < t2:
            span = (t1, t2)
        else:
            span = (t2, hi + 1)
        intervals = _cut_span(span, cue, vlo, vhi)
        if not intervals:
            intervals = _cut_span((lo, hi + 1), cue, vlo, vhi)
        if intervals:
            a1[i], b1[i] = intervals[0]
        if len(intervals) > 1:
            a2[i], b2[i] = intervals[1]
    return a1, b1, a2, b2


def _cut_span(span, cue, vlo, vhi):
    """span is [start, end). Drop seconds within 119 of the cue, and seconds off the grid."""
    start, end = span
    start = max(start, vlo)
    end = min(end, vhi)
    if end <= start:
        return []
    left_end = min(end, cue - WINDOW + 1)
    right_start = max(start, cue + WINDOW)
    out = []
    if left_end > start:
        out.append((start, left_end))
    if end > right_start:
        out.append((right_start, end))
    return out


def sample_controls(tag, cues, rng, n_sets):
    """Kept cue indices, and one matched second per chance set. Shape (sets, kept).

    Each remaining second of the matched intervals is equally likely.
    """
    a1, b1, a2, b2 = _control_bounds(tag, cues)
    len1 = np.maximum(b1 - a1, 0)
    len2 = np.maximum(b2 - a2, 0)
    total = len1 + len2
    keep = total > 0
    if len(cues) == 0 or not np.any(keep):
        return np.zeros(0, dtype=np.int64), np.zeros((n_sets, 0), dtype=np.int64)
    cues = np.asarray(cues, dtype=np.int64)[keep]
    a1, a2, len1, total = a1[keep], a2[keep], len1[keep], total[keep]
    slot = np.floor(rng.random((n_sets, len(cues))) * total).astype(np.int64)
    np.minimum(slot, total - 1, out=slot)
    left = slot < len1
    idx = np.where(left, a1 + slot, a2 + (slot - len1))
    return cues, idx.astype(np.int64)


def other_means(arr, cues, tag, rng, n_sets, ends=False):
    """The same fraction of one other hunt, drawn uniformly for each cue."""
    empty = np.zeros(0, dtype=np.int64)
    if len(cues) == 0 or len(tag.hunts) < 2:
        return _nan_sets(n_sets), empty
    cues = np.asarray(cues, dtype=np.int64)
    kid = np.full(len(cues), -1, dtype=np.int64)
    inside = (cues >= 0) & (cues < tag.length)
    kid[inside] = tag.hunt_index[cues[inside]]
    ok = inside & (kid >= 0) & (cues >= WINDOW) & (cues <= tag.length - WINDOW - 1)
    if not np.any(ok):
        return _nan_sets(n_sets), empty
    cues = cues[ok]
    kid = kid[ok]
    n_h = len(tag.hunts)
    if ends:
        rel = np.ones(len(cues), dtype=np.float64)
    else:
        span = tag.hunt_end[kid] - tag.hunt_start[kid]
        rel = np.ones(len(cues), dtype=np.float64)
        good = span > 0
        rel[good] = (tag.g0 + cues[good] - tag.hunt_start[kid[good]]) / span[good]
        rel = np.clip(rel, 0.0, 1.0)
    image = tag.hunt_start[:, None] + rel[None, :] * (tag.hunt_end - tag.hunt_start)[:, None]
    idx = np.floor(image + 0.5).astype(np.int64) - tag.g0
    same = np.arange(n_h)[:, None] == kid[None, :]
    valid = (idx >= WINDOW) & (idx <= tag.length - WINDOW - 1) & ~same
    counts = valid.sum(axis=0)
    keep = counts > 0
    if not np.any(keep):
        return _nan_sets(n_sets), empty
    cues = cues[keep]
    idx = idx[:, keep]
    valid = valid[:, keep]
    counts = counts[keep].astype(np.int64)
    slot = np.floor(rng.random((n_sets, len(cues))) * counts).astype(np.int64)
    np.minimum(slot, counts - 1, out=slot)
    chosen = np.zeros((n_sets, len(cues)), dtype=np.int64)
    filled = np.zeros((n_sets, len(cues)), dtype=bool)
    running = np.zeros(len(cues), dtype=np.int64)
    for hunt in range(n_h):
        running += valid[hunt].astype(np.int64)
        hit = ~filled & (running[None, :] > slot)
        chosen[hit] = hunt
        filled |= hit
    gathered = idx[chosen, np.arange(len(cues))[None, :]]
    return arr[gathered].mean(axis=1), cues


def alt_means_of(arr, alt_cues):
    out = np.empty(len(alt_cues), dtype=np.float64)
    for i, cues in enumerate(alt_cues):
        out[i] = _mean_or_nan(arr, cues)
    return out


class Row:
    """One encounter in a study: a listener grid and the cue indices on it."""

    def __init__(self, tag, cues, buzz, click, alt_cues, alt_mean, cue_kind, stranger):
        self.tag = tag
        self.name = tag.name
        self.stranger = stranger
        self.cues = np.asarray(cues, dtype=np.int64)
        self.buzz = buzz
        self.click = click
        self.length = len(buzz)
        self.alt_cues = alt_cues
        self.alt_mean = alt_mean
        self.cue_kind = cue_kind

    def mean(self, which, cues=None):
        arr = self.buzz if which == "buzz" else self.click
        use = self.cues if cues is None else cues
        if len(use) == 0:
            return None
        return float(arr[np.asarray(use, dtype=np.int64)].mean())


class Study:
    """What false_alarm hands to another person's comparison."""

    def __init__(self, rows, score="buzz"):
        self.rows = rows
        self.score = score

    def means(self, which=None):
        """Encounter means of the study's score, or of the score named."""
        which = self.score if which is None else which
        return [row.mean(which) for row in self.rows if row.mean(which) is not None]


def plant_counts(tag, cues, rng, how, share):
    """Copy the counts and delete the planted buzzes, or the rest of the hunt. Return score arrays."""
    buzz = tag.buzz_count.copy()
    click = tag.click_count.copy()
    order = np.argsort(np.asarray(cues, dtype=np.int64), kind="stable")
    for cue in np.asarray(cues, dtype=np.int64)[order].tolist():
        if float(rng.random()) >= share:
            continue
        if how == "silence":
            lo = cue + 1
            hi = min(len(buzz), cue + WINDOW + 1)
            if lo < hi:
                buzz[lo:hi] = 0.0
        elif how == "end":
            if cue < 0 or cue >= len(tag.hunt_index):
                continue
            kid = int(tag.hunt_index[cue])
            if kid < 0:
                continue
            hi = tag.hunt_hi.get(kid, -1)
            if hi >= cue:
                buzz[cue:hi + 1] = 0.0
                click[cue:hi + 1] = 0.0
        else:
            raise ValueError(how)
    return score_arrays(buzz, click)


def _pack(p, mean, entered):
    return {
        "p": float(p),
        "mean": None if mean is None else float(mean),
        "entered": int(entered),
    }


def _evaluate_score(rows, seed, n_sets, which):
    """Every comparison for one score. The stream restarts, so both scores share the draws."""
    arrs = [(row.buzz if which == "buzz" else row.click) for row in rows]
    means = []
    for row in rows:
        value = row.mean(which)
        if value is not None:
            means.append(value)
    obs = _observed_mean(means)
    entered = len(means)
    out = {}
    out["Zb"] = _pack(boot_p(means), obs, entered)
    out["Zf"] = _pack(flip_p(means), obs, entered)
    out["Zs"] = _pack(sign_p(means), obs, entered)

    def shift_block(branch, kind):
        rng = generator(seed, branch)
        columns = []
        for row, arr in zip(rows, arrs):
            if kind == "clock":
                offsets = draw_clock(rng, n_sets)
                circular = False
            else:
                min_dist = {"Ta": 0, "Tn": NEAR, "S2": SLIDE_2, "S20": SLIDE_20}[kind]
                offsets = draw_circular(rng, row.length, n_sets, min_dist)
                circular = True
            if offsets is None or len(row.cues) == 0:
                columns.append(_nan_sets(n_sets))
            else:
                columns.append(shift_means(arr, row.cues, offsets, circular))
        return band_p(obs, _combine(columns))

    for name, branch, kind in (
        ("Ta", 4, "Ta"), ("Tn", 5, "Tn"), ("S2", 6, "S2"), ("S20", 7, "S20"), ("Ck", 8, "clock"),
    ):
        out[name] = _pack(shift_block(branch, kind), obs, entered)

    rng = generator(seed, 9)
    columns = []
    for row, arr in zip(rows, arrs):
        columns.append(within_means(arr, row.cues, row.tag, rng, n_sets))
    out["In"] = _pack(band_p(obs, _combine(columns)), obs, entered)

    # Me and Mp share this draw. Branch 11 is reserved and unused, so Oh stays on 12.
    rng = generator(seed, 10)
    me_cols = []
    me_obs = []
    pool_chunks = []
    pool_sum = np.zeros(n_sets, dtype=np.float64)
    pool_n = np.zeros(n_sets, dtype=np.float64)
    n_pool = 0
    for row, arr in zip(rows, arrs):
        kept, idx = sample_controls(row.tag, row.cues, rng, n_sets)
        if len(kept) == 0:
            me_cols.append(_nan_sets(n_sets))
            continue
        values = arr[idx]
        me_cols.append(values.mean(axis=1))
        me_obs.append(float(arr[kept].mean()))
        pool_chunks.append(arr[kept])
        pool_sum += values.sum(axis=1)
        pool_n += values.shape[1]
        n_pool += values.shape[1]
    generator(seed, 11)
    me_mean = _observed_mean(me_obs)
    out["Me"] = _pack(band_p(me_mean, _combine(me_cols)), me_mean, len(me_obs))
    if pool_chunks:
        pooled = float(np.concatenate(pool_chunks).mean())
        pooled_sets = np.full(n_sets, np.nan)
        np.divide(pool_sum, pool_n, out=pooled_sets, where=pool_n > 0)
        out["Mp"] = _pack(band_p(pooled, pooled_sets), pooled, n_pool)
    else:
        out["Mp"] = _pack(1.0, None, 0)

    rng = generator(seed, 12)
    oh_cols = []
    oh_obs = []
    for row, arr in zip(rows, arrs):
        sets, kept = other_means(arr, row.cues, row.tag, rng, n_sets, ends=(row.cue_kind == "end"))
        oh_cols.append(sets)
        if len(kept):
            oh_obs.append(float(arr[kept].mean()))
    oh_mean = _observed_mean(oh_obs)
    out["Oh"] = _pack(band_p(oh_mean, _combine(oh_cols)), oh_mean, len(oh_obs))

    rng = generator(seed, 13)
    rf_cols = []
    for row, arr in zip(rows, arrs):
        if row.alt_mean is not None:
            means_alt = row.alt_mean[which]
        else:
            means_alt = alt_means_of(arr, row.alt_cues)
        if len(means_alt) == 0:
            rf_cols.append(_nan_sets(n_sets))
            continue
        pick = rng.integers(0, len(means_alt), size=n_sets)
        rf_cols.append(np.asarray(means_alt, dtype=np.float64)[pick])
    out["Rf"] = _pack(band_p(obs, _combine(rf_cols)), obs, entered)
    return out


def evaluate(rows, seed, n_sets):
    """Both scores. A pure function of the rows and the seed."""
    return {which: _evaluate_score(rows, seed, n_sets, which) for which in ("buzz", "click")}


def evaluate_busy(rows):
    """Against zero only. The click score is the check. The buzz score is printed beside it."""
    out = {}
    for which in ("buzz", "click"):
        means = [row.mean(which) for row in rows if row.mean(which) is not None]
        obs = _observed_mean(means)
        out[which] = {"Zb": _pack(boot_p(means), obs, len(means))}
    return out


def _picks(rng, n_enc, size):
    if size == 7:
        return [int(i) for i in rng.integers(0, n_enc, size=7)]
    if size == n_enc:
        return list(range(n_enc))
    raise ValueError("size must be 7 or the number of encounters")


def build_study(data, spec):
    """Listeners, strangers and, when asked, a planted record. Stream 0 only."""
    rng = generator(spec["seed"], 0)
    enc = data["encounters"]
    picks = _picks(rng, len(enc), spec["size"])
    chosen = []
    for i in picks:
        listener = enc[i][1]
        pool = data["pool"][listener]
        stranger = pool[int(rng.integers(0, len(pool)))]
        chosen.append((listener, stranger, pool))
    rows = []
    how, share = spec["how"], spec["share"]
    world, kind, exposure = spec["world"], spec["cue"], spec["exposure"]
    for listener, stranger, pool in chosen:
        tag = data["prefix"][listener] if exposure and listener in data["prefix"] else data["tags"][listener]
        cues = data["cache"][(listener, stranger, world, kind, exposure)]
        alt_cues = [data["cache"][(listener, other, world, kind, exposure)] for other in pool]
        if how:
            buzz, click = plant_counts(tag, cues, rng, how, share)
            alt_mean = None
        else:
            buzz, click = tag.buzz, tag.click
            alt_mean = data["means"][(listener, world, kind, exposure)]
        rows.append(Row(tag, cues, buzz, click, alt_cues, alt_mean, kind, stranger))
    return rows


def build_busy(data, spec):
    """Forty seconds just after a busy minute of clicking. No stranger."""
    rng = generator(spec["seed"], 0)
    enc = data["encounters"]
    picks = _picks(rng, len(enc), spec["size"])
    rows = []
    for i in picks:
        listener = enc[i][1]
        tag = data["tags"][listener]
        eligible = data["busy"][listener]
        if len(eligible) < BUSY_CUES:
            raise SystemExit(f"COUNT busy seconds {len(eligible)} on {listener}")
        cues = rng.choice(eligible, size=BUSY_CUES, replace=False)
        rows.append(Row(tag, cues, tag.buzz, tag.click, [], None, "buzz", None))
    return rows


def run_spec(spec):
    data = ensure()
    if spec["busy"]:
        rows = build_busy(data, spec)
        result = evaluate_busy(rows)
    else:
        rows = build_study(data, spec)
        result = evaluate(rows, spec["seed"], spec["n_sets"])
    return {"result": result, "cues": int(sum(len(row.cues) for row in rows))}


def _run(spec):
    return spec["seed"], run_spec(spec)


def false_alarm(test, world="W0", size=7, studies=200, score="buzz", cue="buzz", seed=0, how=None, share=None, exposure=False):
    """Share of studies your test finds at .05 and at .10.

    test(study, rng) returns one p, a finite number from 0 to 1. Study seeds are seed,
    seed+1, ... . The built-in table does not go through this function: it uses the seed
    list in the plan.

    score is "buzz" or "click". It is what study.score holds and what study.means() returns
    when no score is named. It does not choose the cues.

    how and share go together: how="silence" or how="end" with a share from 0 to 1. One
    without the other is refused, because with share alone nothing would be planted and the
    rate of false alarms would come back as a sight.

    Returns {"p05": (share, low, high), "p10": (share, low, high), "entered": mean number of
    encounters that had a cue}, with the 95% Wilson limits of each share.
    """
    if score not in ("buzz", "click"):
        raise ValueError(f"score is 'buzz' or 'click', not {score!r}")
    if (how is None) != (share is None):
        raise ValueError("how and share go together: how='silence' or 'end' with a share from 0 to 1")
    if how is not None and how not in ("silence", "end"):
        raise ValueError(f"how is 'silence' or 'end', not {how!r}")
    if share is not None and not 0.0 <= float(share) <= 1.0:
        raise ValueError(f"share lies from 0 to 1, not {share!r}")
    data = ensure()
    hits05 = hits10 = 0
    entered = []
    for i in range(studies):
        spec = {
            "seed": seed + i, "world": world, "size": size, "cue": cue,
            "how": how, "share": share, "exposure": exposure, "n_sets": SETS, "busy": False,
        }
        rows = build_study(data, spec)
        p = float(test(Study(rows, score), generator(seed + i, 99)))
        if not (math.isfinite(p) and 0.0 <= p <= 1.0):
            raise ValueError(f"the test returned p = {p!r} for study {i} (seed {seed + i}); a p is a finite number from 0 to 1")
        hits05 += p <= 0.05
        hits10 += p <= 0.10
        entered.append(sum(len(row.cues) > 0 for row in rows))

    def pack(k):
        lo, hi = wilson(k, studies)
        return (k / studies, lo, hi)

    mean_entered = sum(entered) / studies if studies else float("nan")
    return {"p05": pack(hits05), "p10": pack(hits10), "entered": mean_entered}


# ---------------------------------------------------------------- the table


def _plant_cells():
    cells = []
    c = 0
    for how, share in (("silence", 0.2), ("silence", 0.5), ("end", 0.2), ("end", 0.5)):
        for world in ("W0", "W1"):
            for size in (7, 29):
                cells.append((how, share, world, size, 100000 + 2000 * c))
                c += 1
    return cells


def cell_list(mode):
    """Cells in the order they are printed. Counts follow the plan, or the quick cut."""
    quick = mode == "quick"
    n_null = 40 if quick else NULL_N
    n_plant = 20 if quick else PLANT_N
    n_sets = 40 if quick else SETS
    raw = [
        ("null", "W0", 7, "buzz", 0, False, None, None),
        ("null", "W0", 29, "buzz", 2000, False, None, None),
        ("null", "W1", 7, "buzz", 4000, False, None, None),
        ("null", "W1", 29, "buzz", 6000, False, None, None),
        ("null", "W0s", 7, "buzz", 8000, False, None, None),
        ("null", "W0s", 29, "buzz", 10000, False, None, None),
        ("exposure", "W0", 29, "buzz", 12000, True, None, None),
        ("exposure", "W1", 29, "buzz", 14000, True, None, None),
        ("hunt-end", "W0", 7, "end", 16000, False, None, None),
        ("hunt-end", "W0", 29, "end", 18000, False, None, None),
        ("hunt-end", "W1", 7, "end", 20000, False, None, None),
        ("hunt-end", "W1", 29, "end", 22000, False, None, None),
        ("busy", "-", 7, "busy", 24000, False, None, None),
        ("busy", "-", 29, "busy", 26000, False, None, None),
    ]
    cells = []
    for name, world, size, cue, base, exposure, how, share in raw:
        count = n_null
        cells.append({
            "name": name, "world": world, "size": size, "cue": cue, "base": base,
            "count": count, "n_sets": n_sets, "exposure": exposure, "how": how,
            "share": share, "busy": name == "busy",
        })
    for how, share, world, size, base in _plant_cells():
        cells.append({
            "name": "plant", "world": world, "size": size, "cue": "buzz", "base": base,
            "count": n_plant, "n_sets": n_sets, "exposure": False, "how": how,
            "share": share, "busy": False,
        })
    return cells


def check_cells():
    """Full-size cells the stopping checks read. Rf is the W0 buzz null. Busy is its own cell."""
    wanted = {("null", "W0", 7), ("null", "W0", 29), ("busy", "-", 7), ("busy", "-", 29)}
    return [c for c in cell_list("full") if (c["name"], c["world"], c["size"]) in wanted]


def _specs(cell):
    out = []
    for i in range(cell["count"]):
        out.append({
            "seed": cell["base"] + i,
            "world": cworld(cell),
            "size": cell["size"],
            "cue": "buzz" if cell["busy"] else cell["cue"],
            "how": cell["how"],
            "share": cell["share"],
            "exposure": cell["exposure"],
            "n_sets": cell["n_sets"],
            "busy": cell["busy"],
        })
    return out


def cworld(cell):
    return "W0" if cell["world"] == "-" else cell["world"]


def _key(cell):
    share = "-" if cell["share"] is None else f"{cell['share']:.1f}"
    how = cell["how"] or "-"
    return (cell["name"], cell["world"], cell["size"], cell["cue"], cell["exposure"], how, share)


def run_cells(cells, jobs):
    """Run every study. Return one accumulator per cell, in the same order."""
    acc = { _key(cell): Acc() for cell in cells }
    specs = []
    owners = []
    for cell in cells:
        for spec in _specs(cell):
            specs.append(spec)
            owners.append(_key(cell))
    if not specs:
        return acc
    # Fill the fixed bootstrap and sign-flip lists once. Later readers only look them up.
    for m in range(1, 30):
        boot_index(m)
        flip_index(m)
    print(f"running {len(specs)} studies on {jobs} workers", file=sys.stderr, flush=True)

    def take(seed, owner, payload):
        acc[owner].add(payload)

    def consume(mapper):
        done = 0
        for payload in mapper:
            take(payload[0], owners[done], payload[1])
            done += 1
            if done % 100 == 0 or done == len(specs):
                print(f"progress {done}/{len(specs)}", file=sys.stderr, flush=True)

    if jobs <= 1:
        consume(_run(spec) for spec in specs)
        return acc
    ensure()
    try:
        pool = ProcessPoolExecutor(max_workers=jobs, mp_context=get_context("fork"), initializer=_worker_init)
    except (PermissionError, OSError) as exc:
        # Some sandboxes refuse the semaphore a process pool needs. Threads run the same
        # pure functions of the seeds. They do not change a p.
        print(f"process pool unavailable ({exc.__class__.__name__}); using threads", file=sys.stderr, flush=True)
        pool = ThreadPoolExecutor(max_workers=jobs)
    with pool:
        consume(pool.map(_run, specs, chunksize=8))
    return acc


class Acc:
    def __init__(self):
        self.p = {score: {comp: [] for comp in COMPS} for score in ("buzz", "click")}
        self.mean = {score: {comp: [] for comp in COMPS} for score in ("buzz", "click")}
        self.entered = {score: {comp: [] for comp in COMPS} for score in ("buzz", "click")}
        self.cues = []

    def add(self, payload):
        self.cues.append(payload["cues"])
        for score, block in payload["result"].items():
            for comp, rec in block.items():
                self.p[score][comp].append(rec["p"])
                self.entered[score][comp].append(rec["entered"])
                if rec["mean"] is not None:
                    self.mean[score][comp].append(rec["mean"])


def _rate_word(k, n, rate):
    lo, hi = wilson(k, n)
    if lo > rate:
        word = "too-generous"
    elif hi < rate:
        word = "too-strict"
    else:
        word = "holds"
    return lo, hi, word


def _fmt_rate(k, n, rate):
    lo, hi, word = _rate_word(k, n, rate)
    pct = 100.0 * k / n if n else float("nan")
    return f"{k}/{n} {pct:6.2f}% Wilson {100 * lo:7.4f}-{100 * hi:7.4f} {word}"


def _fmt_mean(values):
    if not values:
        return "missing"
    return f"{sum(values) / len(values):+.6f}"


def _fmt_entered(values):
    if not values:
        return "0"
    return f"{sum(values) / len(values):.3f}"


def format_cell(cell, acc, null_acc=None):
    share = "-" if cell["share"] is None else f"{cell['share']:.1f}"
    cues = sum(acc.cues) / len(acc.cues) if acc.cues else 0.0
    shown_sets = 0 if cell["busy"] else cell["n_sets"]
    lines = [
        "CELL name={name} world={world} size={size} cue={cue} exposure={exposure} how={how} share={share} "
        "studies={count} sets={n_sets} seeds={base}-{last} cues={cues:.1f}".format(
            name=cell["name"], world=cell["world"], size=cell["size"], cue=cell["cue"],
            exposure="yes" if cell["exposure"] else "no", how=cell["how"] or "-", share=share,
            count=cell["count"], n_sets=shown_sets, base=cell["base"],
            last=cell["base"] + cell["count"] - 1, cues=cues,
        )
    ]
    comps = ("Zb",) if cell["busy"] else COMPS
    for score in ("buzz", "click"):
        lines.append("SCORE " + score)
        for comp in comps:
            ps = acc.p[score][comp]
            n = len(ps)
            k05 = sum(p <= 0.05 + 1e-12 for p in ps)
            k10 = sum(p <= 0.10 + 1e-12 for p in ps)
            line = f"{comp} at05 {_fmt_rate(k05, n, 0.05)} at10 {_fmt_rate(k10, n, 0.10)} mean={_fmt_mean(acc.mean[score][comp])} entered={_fmt_entered(acc.entered[score][comp])}"
            if null_acc is not None:
                share_h, cut = honest_cut(null_acc.p[score][comp], ps)
                if share_h is None:
                    line += " honest=missing"
                else:
                    line += f" honest={100 * share_h:6.2f}% cut={cut:.6f}"
            lines.append(line)
    return lines


def format_checks(census, acc, mode):
    lines = ["CHECK census PASS rows={rows} rc={rc} buzz={buzz} tags={tags} ge50={ge50} dates={dates} years={years} hours={hours} hmin={hmin} hmax={hmax} pairs={pairs} components={components} qualifying={qualifying} hunts={hunts} buzz_in={buzz_in} buzz_out={buzz_out} busy_min={busy_min}".format(**census)]
    if mode == "quick":
        lines.append("CHECK Rf not-decided")
        lines.append("CHECK busy not-decided")
        return lines, True
    ok = True
    for size in (7, 29):
        cell_acc = acc[("null", "W0", size, "buzz", False, "-", "-")]
        ps = cell_acc.p["buzz"]["Rf"]
        k = sum(p <= 0.05 + 1e-12 for p in ps)
        lo, hi, word = _rate_word(k, len(ps), 0.05)
        passed = lo <= 0.05 <= hi
        ok = ok and passed
        lines.append(
            f"CHECK Rf W0 size={size} score=buzz {_fmt_rate(k, len(ps), 0.05)} {'PASS' if passed else 'FAIL'}"
        )
    for size in (7, 29):
        cell_acc = acc[("busy", "-", size, "busy", False, "-", "-")]
        ps = cell_acc.p["click"]["Zb"]
        k = sum(p <= 0.05 + 1e-12 for p in ps)
        lo, hi, word = _rate_word(k, len(ps), 0.05)
        passed = lo > 0.05
        ok = ok and passed
        lines.append(
            f"CHECK busy size={size} score=click Zb {_fmt_rate(k, len(ps), 0.05)} {'PASS' if passed else 'FAIL'}"
        )
    return lines, ok


def _print_lines(lines):
    for line in lines:
        print(line, flush=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Onset comparisons on tag records, where nothing is there.")
    parser.add_argument("--quick", action="store_true", help="40 null and 20 planted studies, 40 chance sets")
    parser.add_argument("--checks", action="store_true", help="the three stopping checks at full size, then stop")
    parser.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    args = parser.parse_args(argv)
    jobs = max(1, args.jobs)
    mode = "quick" if args.quick else "checks" if args.checks else "full"
    data = ensure()
    print(f"tag-onset-bench mode={mode}", flush=True)
    if mode == "quick":
        cells = cell_list("quick")
        acc = run_cells(cells, jobs)
        lines, _ok = format_checks(data["census"], acc, "quick")
        _print_lines(lines)
        for cell in cells:
            _print_lines(format_cell(cell, acc[_key(cell)]))
        return 0
    checks = check_cells()
    acc = run_cells(checks, jobs)
    lines, ok = format_checks(data["census"], acc, "full")
    _print_lines(lines)
    if not ok:
        for cell in checks:
            _print_lines(format_cell(cell, acc[_key(cell)]))
        print("STOP a stopping check failed; the main table was not run", flush=True)
        return 2
    if mode == "checks":
        for cell in checks:
            _print_lines(format_cell(cell, acc[_key(cell)]))
        return 0
    # Print in plan order. A cell that is not a stopping check is run just before it is printed,
    # so a stopped run still leaves a finished prefix of the table.
    nulls = {}
    for cell in cell_list("full"):
        key = _key(cell)
        if key not in acc:
            acc.update(run_cells([cell], jobs))
        if cell["name"] == "null" and cell["cue"] == "buzz" and not cell["exposure"] and cell["world"] in ("W0", "W1"):
            nulls[(cell["world"], cell["size"])] = acc[key]
        null_acc = nulls.get((cell["world"], cell["size"])) if cell["name"] == "plant" else None
        _print_lines(format_cell(cell, acc[key], null_acc))
    return 0


if __name__ == "__main__":
    sys.exit(main())
