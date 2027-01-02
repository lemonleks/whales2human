"""Rational controls on continuous common rotations of one remote clock."""

import itertools
from fractions import Fraction as F

FS = 16000
EXCLUDE = 160


def options(t, pred, rate, span, sign, e=2):
    # Positive displacement moves a remote B forward and a remote A back.
    # Retain times only inside the same block, allow wraparound.
    delta = 16 * F(e) / (F(rate) - F(1, 10**9)) + F(1, 10**6)
    u = F(pred)
    a = max(0, u - delta)
    b = min(span, u + delta)
    if a > b:
        return []
    out = []
    for f in t:
        for period in [-span, 0, span]:
            x = max(-span // 2, a - f - period)
            y = min(span // 2, b - f - period)
            if x <= y:
                out.append((x, y, f) if sign == 1 else (-y, -x, f))
    return out


def common(u, v, min_gap=192):
    for (a, b, f), (c, d, g) in itertools.product(u, v):
        if abs(f - g) < min_gap:
            continue
        lo = max(a, c)
        hi = min(b, d)
        if lo <= hi:
            yield lo, hi


def away(lines):
    for a, b in lines:
        if b >= EXCLUDE:
            yield max(EXCLUDE, a), b
        if a <= -EXCLUDE:
            yield a, min(-EXCLUDE, b)


def peak(lines):
    events = []
    for a, b in lines:
        events.extend([(a, -1), (b, 1)])
    k = best = 0
    t = 0
    for v, z in sorted(events):
        k -= z
        if k > best:
            best = k
            t = v
    assert k == 0 and sum(a <= t <= b for a, b in lines) == best if best else not lines
    return best, float(t) / 16


def controls(data, remote, first, retained, e):
    raw = []
    total = 0
    good = 0
    baseline = 0
    singles = 0
    for r in data:
        if not retained(r) or r["candidate"] != "1":
            continue
        total += 1
        line, lo, s = int(r["line"]), int(r["lo"]), r["station"]
        tag = (line, lo, ("B" if s == "A" else "A"))
        origin = first[tag] + lo * FS
        span = int(r.get("duration", "20")) * FS
        out = []
        for k in ("1", "2"):
            q = remote[tag + (int(r["a" + k]),)]
            out.append(
                options(
                    [f - origin for f in q],
                    F(r["pred" + k]) - origin,
                    r["factor" + k],
                    span,
                    1 if s == "A" else -1,
                    e,
                )
            )
        lines = list(common(*out))
        zero = sum(a <= 0 <= b for a, b in lines)
        if any(a <= 0 <= b for opt in out for a, b, _ in opt):
            singles += 1
        raw.extend(away(lines))
        baseline += zero
        good += int(
            r["verified"] == "1" and float(r["error1"]) <= e and float(r["error2"]) <= e
        )
        if r["verified"] == "1" and max(float(r["error1"]), float(r["error2"])) <= e:
            assert zero > 0
    best, where = peak(raw)
    signed = [k * u for k in [20, 50, 100, 250, 500, 1000] for u in (-1, 1)]
    discrete = [sum(a <= t * 16 <= b for a, b in raw) for t in signed]
    return [total, singles, good, baseline, best, where, *discrete]
