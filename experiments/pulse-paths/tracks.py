"""T-5046. Find candidates on side microphones and link without Top."""
from collections import Counter
from itertools import combinations
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt

from fetch import CHANNELS, FILES, PINS, RATE, check_manifest

SOS = butter(4, (2000, 20000), btype="bandpass", fs=RATE, output="sos")
FREQ = np.fft.rfftfreq(1024, 1 / RATE)
LOW = (2000 <= FREQ) & (FREQ <= 16000)
HIGH = (20000 <= FREQ) & (FREQ <= 42000)
HANN = np.hanning(200)
SIDES = tuple(combinations(range(1, 4), 2))
FULL = tuple(combinations(range(4), 2))


def verify(folder):
    """Validate *all* inputs first, including decoded hashes on a replay."""
    check_manifest(folder)
    lines = []
    for name, start, _ in FILES:
        base = folder / name[:10]
        nav = (base / 'nav.f64').read_bytes()
        digest = sha256(nav).hexdigest()
        assert digest in PINS
        lines.append(f"{digest}  {base.name}/nav.f64")
        for receiver in "AB":
            for ch in CHANNELS:
                path = base / f"{receiver}-{ch}.f32"
                raw = path.read_bytes()
                x = np.frombuffer(raw, dtype="<f4")
                assert len(x) == 60 * RATE and np.isfinite(x).all()
                assert np.std(x, dtype=np.float64) >= 1e-9
                lines.append(f"{sha256(raw).hexdigest()}  {base.name}/{path.name}")
    report = "\n".join(lines) + "\n"
    (folder / "decoded.sha256").write_text(report)
    assert report == Path(__file__).with_name("decoded.sha256").read_text(), "Input mismatch"


def load(base, letter):
    x = [np.fromfile(base / f"{letter}-{ch}.f32", dtype="<f4").astype(float)
         for ch in CHANNELS]
    y = [sosfiltfilt(SOS, a) for a in x]
    return x[1], y


def angle(y, t, full=False):
    """Return maximizing lags and admissible bounds, or the reason to abstain."""
    edges = FULL if full else SIDES
    peak, bounds = {}, []
    for i, j in edges:
        a = y[i][t - 50:t + 51]
        b = y[j][t - 78:t + 79]
        denom = np.linalg.norm(a) * np.sqrt(np.correlate(b * b, np.ones(101)))
        if not np.all(denom > 0):
            return "norm", None
        corr = np.correlate(b, a) / denom
        k = np.argmax(corr)
        if corr[k] < 0.55:
            return "weak", None
        peak[i, j] = int(k) - 28
        if full:
            obs = np.flatnonzero(corr >= max(0.55, corr[k] - 0.05)) - 28
            bounds.append((int(obs[0]), int(obs[-1])))
    for i, j, k in combinations(range(0 if full else 1, 4), 3):
        if abs(peak[i, k] - peak[i, j] - peak[j, k]) > 2:
            return "closure", None
    return "ok", np.array(bounds) if full else np.array([peak[1, 2], peak[1, 3]])


def power(x, t):
    spec = abs(np.fft.rfft(x[t - 100:t + 100] * HANN, 1024)) ** 2
    return 10 * np.log10((spec[LOW].mean() + 1e-30) / (spec[HIGH].mean() + 1e-30))


def tracks(x, y):
    a = y[1]
    rms = np.sqrt((a.reshape(-1, 50) ** 2).mean(axis=1))
    marks = 50 * find_peaks(rms, height=10**(13 / 20) * np.median(rms), distance=30)[0]
    counts = Counter(candidates=len(marks))
    series, means = [], []
    for m in marks:
        lo = max(0, m - 250)
        t = int(lo + np.argmax(abs(a[lo:m + 250])))
        if min(t, len(a) - t) < RATE // 10:
            counts["edge"] += 1
            continue
        status, lag = angle(y, t)
        counts[status] += 1
        if lag is None:
            continue
        possible = [i for i, tr in enumerate(series)
                    if 15000 <= t - tr[-1] <= 250000 and
                    np.linalg.norm(means[i] - lag) <= 4]
        if not possible:
            series.append([t])
            means.append(lag)
        elif len(possible) == 1:
            i = possible[0]
            series[i].append(t)
            means[i] = .85 * means[i] + .15 * lag
        else:
            counts["ambiguous"] += 1
    accepted = []
    counts["tracks"] = len(series)
    for tr in series:
        if len(tr) < 10:
            counts["small"] += 1
            continue
        gaps = np.diff(tr)
        if not (25000 <= np.median(gaps) <= 200000 and
                np.mean((20000 <= gaps) & (gaps <= 250000)) >= .5):
            counts["tempo"] += 1
            continue
        if np.median([power(x, t) for t in tr]) < 6:
            counts["band"] += 1
            continue
        accepted.append(tr)
    counts["retained"] = len(accepted)
    counts["marks"] = sum(map(len, accepted))
    return accepted, counts


def separation(nav, a, b):
    return np.linalg.norm(nav[round(a / RATE), :2] - nav[round(b / RATE), 3:5])


def eligible(nodes):
    """A node belongs to an eight-pair chain iff left + right - 1 >= 8."""
    before = [1] * len(nodes)
    after = [1] * len(nodes)
    edges = []
    for i, (a, b) in enumerate(nodes):
        for j in range(i - 1, -1, -1):
            da, db = a - nodes[j][0], b - nodes[j][1]
            if da > 250000:
                break
            if 15000 <= da and 15000 <= db <= 250000 and (
                    1000 * abs(da - db) <= 300000 + 15 * max(da, db)):
                before[i] = max(before[i], 1 + before[j])
                edges.append((j, i))
    for j, i in reversed(edges):
        after[j] = max(after[j], after[i] + 1)
    return [pair for pair, left, right in zip(nodes, before, after) if left + right >= 9]


def links(tracks_a, tracks_b, nav, shift):
    all_groups = []
    counts = Counter()
    for tr in tracks_a:
        for other in tracks_b:
            nodes = [(a, b) for a in tr for b in other
                     if abs(a + shift * RATE - b) / RATE <=
                     (separation(nav, a, b) + 30) / 1450 + .002]
            counts["possible"] += len(nodes)
            all_groups.append(eligible(nodes))
    freq = [Counter(p[k] for g in all_groups for p in g) for k in (0, 1)]
    groups = []
    for chain in all_groups:
        unique = sorted([(a, b) for a, b in chain if freq[0][a] == freq[1][b] == 1],
                        key=lambda pair: pair[1])
        counts["on_chain"] += len(chain)
        counts["ambiguous_pairs"] += len(chain) - len(unique)
        if len(unique) >= 8:
            groups.append(unique)
        else:
            counts["too_few_pairs"] += len(unique)
    counts["groups"] = len(groups)
    counts["pairs"] = sum(map(len, groups))
    return groups, counts


def positions(folder, name, start):
    data = np.fromfile(folder / name[:10] / 'nav.f64', dtype='<f8').reshape(-1, 12)
    nav = data[start:start+61, :6]
    assert nav.shape == (61, 6) and np.isfinite(nav).all()
    return nav
