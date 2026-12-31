"""Read one stereo int16 WAV. No packages, clock table, filenames or fitted model."""

import array
import math
import sys
import wave
from dataclasses import dataclass
from statistics import median


@dataclass(frozen=True)
class Settings:
    floor_db: int = 22
    suppress_ms: int = 20
    coherence: float = 0.70
    span_us: float = 20.0
    min_ms: int = 10
    max_ms: int = 450
    rate_per_mille: int = 17
    pick_us: int = 2000


def read(path):
    with wave.open(str(path), "rb") as w:
        if (
            w.getnchannels() != 2
            or w.getsampwidth() != 2
            or w.getframerate() not in (96000, 120000)
        ):
            raise ValueError("Expect stereo 16-bit PCM at 96 or 120 kHz")
        both = array.array("h", w.readframes(w.getnframes()))
        assert len(both) == 2 * w.getnframes()
        if sys.byteorder != "little":
            both.byteswap()
        return w.getframerate(), both[::2], both[1::2]


def energy(audio):
    fs, a, b = audio
    k = round(fs / 4000)  # 61 samples at 120 kHz
    n = len(a)
    if n < 2 * k + 4:
        raise ValueError("Shorter than one measurement")
    e = [0] * n
    sums = [0] * n
    tot = 0
    for i in range(1, n):
        x = a[i] - a[i - 1]
        y = b[i] - b[i - 1]
        e[i] = x * x + y * y
        tot += e[i]
        if i >= 2 * k + 1:
            tot -= e[i - (2 * k + 1)]
            sums[i - k] = tot
    return sums, k + 1, n - 1 - k  # inclusive full support


def lag(audio, i):
    fs, a, b = audio
    h = round(fs * 58 / 120000)
    lim = max(2, round(fs / 20000))
    bad = (None, None, "edge")
    if i - h - lim < 0 or i + h + lim >= len(a):
        return bad
    x = a[i - h : i + h + 1]
    y = b[i - h - lim : i + h + lim + 1]
    if min(min(x), min(y)) <= -32768 or max(max(x), max(y)) >= 32767:
        return None, None, "rail"
    n = len(x)
    sa = sum(x)
    va = n * sum(v * v for v in x) - sa * sa
    cc = []
    for j in range(2 * lim + 1):
        segment = y[j : j + n]
        t = sum(segment)
        vb = n * sum(v * v for v in segment) - t * t
        if not va * vb:
            return None, None, "flat"
        cov = n * sum(u * v for u, v in zip(x, segment)) - sa * t
        cc.append(cov / math.sqrt(va * vb))
    z = max(cc)
    j = cc.index(z)
    if j in (0, 2 * lim) or cc.count(z) > 1:
        return None, z, "boundary"
    left, right = cc[j - 1], cc[j + 1]
    delta = (left - right) / (2 * (left + right - 2 * z))
    return (j - lim + delta) * 1e6 / fs, z, ""


def detect(audio, power, cfg):
    """Integer energy, local maximum with first tie. Suppress before lag screening."""
    s, left, right = power
    peak = max(s)
    mid2 = int(2 * median(s[left : right + 1]))
    if peak == 0:
        return []

    # Energy thresholds including equality, exact powers at the cut.
    def threshold(num, den, db):
        lo, hi = 0, peak + 1
        while hi - lo > 1:
            v = (lo + hi) // 2
            if (den * v) ** 10 * 10 ** max(0, db) >= num**10 * 10 ** max(0, -db):
                hi = v
            else:
                lo = v
        return hi

    cutoff = max(1, threshold(peak, 1, cfg.floor_db), threshold(mid2, 2, -18))
    cand = [
        i
        for i in range(left, right + 1)
        if s[i] >= cutoff and s[i - 1] < s[i] >= s[i + 1]
    ]
    marks = []
    for i in sorted(cand, key=lambda j: -s[j]):
        if any(abs(i - r["frame"]) * 1000 <= cfg.suppress_ms * audio[0] for r in marks):
            continue
        us, cc, fail = lag(audio, i)
        if not fail and cc < cfg.coherence:
            fail = "weak"
        marks.append({"frame": i, "energy": s[i], "lag": us, "cc": cc, "fail": fail})
    return sorted(marks, key=lambda r: r["frame"])


def orientations(events, span):
    """The two extremes form an edge iff there is at least one conflict.
    Isolated events may be early, since no early event needs a later observation.
    """
    if not events:
        return "open", ()
    lo = min(r["lag"] for r in events)
    hi = max(r["lag"] for r in events)
    if hi - lo <= span:
        return "open", ()
    small = [i for i, r in enumerate(events) if hi - r["lag"] > span]
    big = [i for i, r in enumerate(events) if r["lag"] - lo > span]
    if set(small) & set(big):
        return "lag", ()
    return "test", (tuple(small), tuple(big))


def merge(rows):
    out = []
    for a, b in rows:
        if b < a:
            continue
        if out and a <= out[-1][1]:
            if b > out[-1][1]:
                out[-1] = (out[-1][0], b)
        else:
            out.append((a, b))
    return out


def allowed(power, mark, ratio, fs, cfg):
    """Union of all continuous delays that could reach earlier energy ≥ marked / ratio."""
    s, first, last = power
    u = mark["frame"]
    low = cfg.min_ms * fs // 1000
    high = (cfg.max_ms * fs + 999) // 1000
    pad = ((2 * cfg.pick_us + 500) * fs + 999999) // 1000000 + 1
    k = (mark["energy"] * ratio.denominator + ratio.numerator - 1) // ratio.numerator
    intervals = []
    # Scan integer centers from last to first. Equality is allowed at both ends.
    a = b = None
    for j in range(u - low + pad, u - high - pad - 1, -1):
        if first <= j <= last and s[j] < k:
            continue
        start = max(low, u - j - pad)
        if a is None:
            a = start
        elif start > b:
            intervals.append((a, b))
            a = start
        b = min(u - j + pad, high)
    if a is not None:
        intervals.append((a, b))
    return intervals


def intersect(a, b):
    out = []
    i = j = 0
    while i < len(a) and j < len(b):
        l = max(a[i][0], b[j][0])
        r = min(a[i][1], b[j][1])
        if l <= r:
            out.append((l, r))
        if a[i][1] < b[j][1]:
            i += 1
        else:
            j += 1
    return out


def drift(u, v, fs, cfg):
    # Ceiling to a whole sample. u and v are observed later-packet positions.
    return (
        (v - u) * 1000000 * cfg.rate_per_mille
        + 2 * cfg.pick_us * fs * cfg.rate_per_mille
        + 999999999
    ) // 1000000000


def witness(power, events, late, ratio, fs, cfg, complete=False):
    remaining = None
    last = None
    trace = []
    for i in late:
        mark = events[i]
        u = mark["frame"]
        ok = allowed(power, mark, ratio, fs, cfg)
        pad = 0 if last is None else drift(last, u, fs, cfg)
        if remaining is None:
            remaining = ok
        else:
            remaining = intersect(merge((a - pad, b + pad) for a, b in remaining), ok)
        trace.append((u, pad, ok, remaining))
        if not remaining and not complete:
            break
        last = u
    return bool(remaining), trace


def score(power, events, fs, cfg, ratios=tuple(10**k for k in range(7))):
    status, choices = orientations(events, cfg.span_us)
    n = len(events)
    summary = {
        "n": n,
        "status": status,
        "small": "",
        "big": "",
        "small_db": None,
        "big_db": None,
        "reject_db": None,
    }
    if status != "test":
        return summary
    last_failures = []
    for label, late in zip(("small", "big"), choices):
        failed = None
        summary[label] = ",".join(str(i + 1) for i in late)
        for q in ratios:
            if witness(power, events, late, q, fs, cfg)[0]:
                break
            failed = round(10 * math.log10(q), 6)
        summary[label + "_db"] = failed
        last_failures.append(failed)
    if None not in last_failures:
        summary["reject_db"] = min(last_failures)
    return summary
