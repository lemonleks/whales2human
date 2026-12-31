"""Independent frequency-domain replay of the main paired-window scores."""
import csv
import hashlib
import itertools
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path
import sys

import numpy as np
import soundfile as sf


def guard(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError("different input " + path.name)
    return path


def load(table, repairs, wav, checks):
    guard(table, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    guard(repairs, "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494")
    guard(checks, "1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383")
    with repairs.open(encoding="utf-8") as f:
        skipped = {int(r["line"]) for r in csv.DictReader(f)}
    with table.open(encoding="utf-8") as f:
        data = {i: r for i, r in enumerate(csv.DictReader(f), 2) if i <= 219 and r["Tag"] == "sw061b"}
    audio = {}
    for line in checks.read_text().splitlines():
        digest, name = line.split()
        if name.startswith("S07/"):
            path = guard(wav / Path(name).name, digest)
            info = sf.info(path)
            if (info.samplerate, info.channels, info.subtype) != (120000, 2, "PCM_16"):
                raise ValueError(name)
            audio[int(path.stem)] = (path, info.frames)
    assert sorted(data) == list(range(2, 220))
    assert sorted(audio) == list(range(1204, 1423))
    first = {}
    for i, r in data.items():
        first.setdefault(r["REC"], i)
    order = sorted(data, key=lambda i: (first[data[i]["REC"]], int(data[i]["Whale"]), i))
    span = {}
    clips = dict(zip(order, [audio[j] for j in sorted(audio) if j != 1390], strict=True))
    for i, (_, length) in clips.items():
        r = data[i]
        assert abs(length - 120000 - 120000 * F(r["Duration"])) <= 2
        a = F(r["TsTo"]) - F(1, 2)
        span[i] = (a, a + F(length, 120000))
    # Graph connectivity is computed before applying the exclusions.
    group = {i: i for i in data}
    for i, j in itertools.combinations(data, 2):
        if max(span[i][0], span[j][0]) < min(span[i][1], span[j][1]):
            x, y = group[i], group[j]
            if x != y:
                for k in data:
                    if group[k] == y:
                        group[k] = x
    print("clips, joined rows, connected components:", len(audio), len(data), len(set(group.values())))
    return data, clips, group, skipped


def spectra(samples, t):
    # One earlier and one current window. The longest linear lag is 1919.
    if t - 3960 < 0 or t + 1560 > len(samples):
        return None
    u = np.stack([samples[t-b:t-b+1920].T for b in [360, 3960]])
    u -= u.mean(axis=-1, keepdims=True)
    ac = np.fft.irfft(abs(np.fft.rfft(u, n=4096)) ** 2, n=4096)
    if np.min(ac[:, :, 0]) <= 0:
        return None
    return abs(ac[:, :, :1081]) / ac[:, :, :1]


def replay(table, repairs, wav, checks, detail=None):
    data, clips, group, skipped = load(table, repairs, wav, checks)
    groups = defaultdict(lambda: defaultdict(dict))
    pairs, equal = Counter(), Counter()
    for i, r in data.items():
        n = int(r["nClicks"])
        if i in skipped or not 3 <= n <= 40 or F(r["Focal"]) not in (0, 1):
            continue
        gaps = [F(r[f"ICI{k}"]) for k in range(1, n)]
        if min(gaps) < F(15, 1000):
            continue
        f = int(F(r["Focal"]))
        samples, _ = sf.read(clips[i][0], dtype="float64")
        cue = [round(60000 + 120000 * s) for s in itertools.accumulate(gaps, initial=0)]
        ipi = [F(r[f"IPI{k}"]) for k in range(1, n+1)]
        ac = [spectra(samples, t) if 2 <= p <= 9 else None for t, p in zip(cue, ipi)]
        scores = []
        for k, (a, b) in enumerate(zip(ac, ac[1:])):
            if a is None or b is None:
                continue
            x, y = round(120 * ipi[k]), round(120 * ipi[k+1])
            delta = a[:, :, x] + b[:, :, y] - a[:, :, y] - b[:, :, x]
            scores.append(np.where(abs(delta) <= 1e-10, 0.5, (delta > 0).astype(float)))
            if detail is not None:
                detail[f, i, k+1] = scores[-1].ravel().tolist()
            pairs[f] += 1
            equal[f] += (x == y)
        if scores:
            groups[f][group[i]][i] = np.mean(scores, axis=0)
    for f, roster in sorted(groups.items()):
        print("focal, groups, lines, pairs, same lag:", f, len(roster),
              sum(map(len, roster.values())), pairs[f], equal[f])
        means = np.array([np.mean(list(part.values()), axis=0) for part in roster.values()])
        now, earlier = means.mean(axis=0)
        contrast = means[:, 0, :] - means[:, 1, :]
        loo = (contrast.sum(axis=0) - contrast) / (len(roster) - 1)
        for ch in range(2):
            print("ch", ch + 1, "current, earlier, difference, min/max delete one:",
                  *(f"{v:.9f}" for v in (now[ch], earlier[ch], now[ch] - earlier[ch],
                                         loo[:, ch].min(), loo[:, ch].max())))


if __name__ == "__main__":
    args = list(map(Path, sys.argv[1:]))
    decisions = {}
    replay(*args, detail=decisions)
    # Compare only after the two independent algorithms have finished.
    import runpy
    original = runpy.run_path(str(Path(__file__).with_name("order.py")))
    rows = original["read_table"](args[0], original["S19A"])
    omit = {int(v["line"]) for v in original["read_table"](args[1], original["REPAIRS"]).values()}
    roster, component = original["roster"](args[2], args[3], rows)
    first, _, _ = original["audio"](roster, rows, omit)
    reference = {(label, p.line, p.index): list(map(float, p.scores))
                 for label, pairs in first.items() for p in pairs}
    if decisions != reference:
        raise ValueError("pair set or channel decisions differ")
    print(len(reference), "paired scores agree for both windows and channels")
