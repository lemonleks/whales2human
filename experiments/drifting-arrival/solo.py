"""Select a lag on one prefix, with no detections from the other recorder."""

from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.signal import sosfilt
import soundfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import predict as p  # noqa: E402

HZ = p.HZ


def choose(y, t, origin):
    if not len(t):
        return None
    integral = np.r_[0, np.cumsum(y**2)]

    def energy(k):
        return integral[k + 120] - integral[k - 120]

    floor = np.median(energy(t + np.arange(20, 281)[:, None] * 60), axis=0)
    slopes, centres = np.mgrid[-30:31, 40:241].reshape(2, -1)
    endpoints = (
        centres[:, None] + slopes[:, None] * (np.array([1, origin / HZ]) - 23) / 10
    )
    ok = np.all((endpoints >= 30) & (endpoints <= 260), axis=1)
    s, m = slopes[ok], centres[ok]
    k = np.rint(t + m[:, None] * 60 + s[:, None] * (t - 23 * HZ) / 10000).astype(int)
    z = energy(k)
    hit = (z > 0) & (z >= 4 * floor)
    count = hit.sum(1)
    j = np.lexsort((s, m, abs(s), -count))[0]
    left = sum(hit[j] & (t < 23 * HZ))
    right = count[j] - left
    print("prefix m s hits left right", m[j], s[j] / 10, count[j], left, right)
    if len(t) >= 20 and count[j] >= max(15, 0.3 * len(t)) and min(left, right) >= 4:
        return m[j], s[j]


def rollout(y, t, m, slope):
    base = t + 60 * m + slope * (t - 23 * HZ) / 10000
    fixed = np.rint(base).astype(int)
    own = []
    adjustment = 0
    for i, b, f in zip(t, base, fixed, strict=True):
        k = round(b + adjustment)
        if min(k, f) < i + 600 or max(k, f) > i + 14400:
            break
        assert not own or i > own[-1] + 539
        own.append(k)
        adjustment = np.clip(adjustment + p.feedback(y, k), -3600, 3600)
    return fixed[: len(own)], np.array(own, dtype=int)


def results(y, raw, origin, t, fixed, own):
    h = p.measure(y, own)
    f = p.measure(y, fixed)[:, 8]
    moved = np.column_stack([p.measure(y, own + dt)[:, 8] for dt in (-24000, 24000)])
    gap = np.diff(t)
    good = (gap >= 15000) & (gap <= 36000)
    mid = np.diff(gap) / 2
    e = good[:-1] & good[1:] & (abs(mid) >= 480)
    n = int(e.sum())
    a = h[1:-1, 8][e]
    b = p.measure(y, own[1:-1][e] + np.rint(mid[e]).astype(int))[:, 8] if n else a
    print(
        "midpoint eligible actual displaced wins losses",
        n,
        sum(a),
        sum(b),
        sum(a & ~b),
        sum(~a & b),
    )
    clipped = (abs(raw[own[:, None] + np.arange(-240, 240)]) >= 0.999).any(1)
    print("clipped total and hits", sum(clipped), sum(clipped & h[:, 8]))
    outcomes = []
    early = t < origin + 52 * HZ
    for label, keep in [
        ("early", early),
        ("late", ~early),
        ("all", np.ones(len(t), bool)),
    ]:
        total = h[keep].sum(0)
        best = np.delete(total, 8).max()
        hit = total[8]
        cycle = moved[keep].sum(0)
        line = sum(f[keep])
        print(label, sum(keep), "own line shift cycles", hit, line, best, *cycle)
        outcomes.append(
            hit >= max(25, 0.3 * sum(keep)) and hit > max(line, best, max(cycle))
        )
    pooled = (
        outcomes[-1]
        and 10 * (sum(h[:, 8]) - sum(f)) >= len(t)
        and n >= 20
        and sum(a) > sum(b)
    )
    return pooled, pooled and all(outcomes)


def run(raw, origin, primary):
    end = min(origin + 80 * HZ, len(raw) - HZ)
    if end - origin < 20 * HZ:
        print("short")
        return False
    y = sosfilt(p.tag.bandpass(HZ), raw)
    prefix = p.triggers(y, HZ, origin - 24000)
    t = p.triggers(y, origin, end)
    print("triggers prefix future", len(prefix), len(t))
    fit = choose(y[:origin], prefix, origin)
    if fit is None or not len(t):
        print("abstain")
        return False
    fixed, own = rollout(y, t, *fit)
    n = len(own)
    print("scored stopped", n, len(t) - n)
    if not n:
        return False
    pooled, both = results(y, raw, origin, t[:n], fixed, own)
    return n == len(t) and (both if primary else pooled)


def main(folder):
    manifest = p.ROOT / "may-audio.sha256"
    assert (
        sha256(manifest.read_bytes()).hexdigest()
        == "79b905ad4ea01a7eb9f2bc1d3777592b3ef12242848f2f08089458058c8f8a86"
    )
    hashes = {
        Path(n).name: h for h, n in map(str.split, manifest.read_text().splitlines())
    }
    hashes[p.FILES[1]] = (
        "9066371a27f38d9aceedba0a9815ae30a6c04ac57f4dcf89d163ae49fe1817c1"
    )
    tests = [f"sw143a_Coda_{i}.flac" for i in range(1, 10)]
    passed = []
    for name in p.FILES + tests:
        f = folder / name
        assert sha256(f.read_bytes()).hexdigest() == hashes[name]
        x, rate = soundfile.read(f)
        assert rate == HZ and x.ndim == 1
        print(name, len(x))
        ok = run(x, p.START + (p.SHIFT if name == p.FILES[1] else 0), name in p.FILES)
        passed.append(bool(ok))
        print("pass", bool(ok))
    print("May20 A B", *passed[:2], "May23 count", sum(passed[2:]))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
