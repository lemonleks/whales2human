"""Offline paired date splits. Supply the directory containing S04/."""

import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from s04_biff import read_first_sheet


def symbol(t):
    g = np.diff(t)
    if len(t) != 5:
        return {4: 1, 6: 5, 7: 6}.get(len(t), 7 if len(t) >= 8 else 0)
    if max(g) <= 1.4 * min(g):
        return 2
    return 3 if min(g[:2]) > 1.4 * max(g[2:]) else 4


def acoustic(raw, sr, t):
    left, right = round((t[0] - 0.025) * sr), round((t[-1] + 0.012) * sr)
    if left < 0 or right > len(raw) or min(np.diff(t)) < 0.025:
        return
    y = sosfiltfilt(
        butter(3, [2000, 10000], fs=sr, btype="band", output="sos"), raw[left:right]
    )
    ix = np.rint(t * sr).astype(int) - left

    def window(ms):
        n = round(ms * sr / 1000)
        return np.arange(-n, n)

    clipped = np.any(abs(raw[left:right][ix[:, None] + window(4)]) >= 0.99)
    peak = ix + window(3)[abs(y[ix[:, None] + window(3)]).argmax(axis=1)]
    pulse = y[peak[:, None] + window(1)]
    level = (pulse**2).mean(1)
    noise = np.median(
        [
            (y[ix[:, None] + window(1) - round(ms * sr / 1000)] ** 2).mean(1)
            for ms in (8, 11, 14, 17)
        ],
        axis=0,
    )
    if np.any(level < 4 * np.maximum(noise, 1e-18)):
        return
    spec = abs(np.fft.rfft(pulse * np.hanning(pulse.shape[1]), axis=1)) ** 2
    freq = np.fft.rfftfreq(pulse.shape[1], 1 / sr)
    band = (freq >= 2000) & (freq <= 10000)
    centre = spec[:, band] @ freq[band] / spec[:, band].sum(1)
    p = np.median(level[:-1])
    c = np.median(centre[:-1])
    return (
        [10 * np.log10(p), c, int(clipped)],
        10 * np.log10(level[-1] / p),
        centre[-1] - c,
        centre[0] - np.median(centre[1:]),
    )


def one(k):
    return [int(k == i) for i in range(8)]


def example(file, date, events, i, sound):
    # Events contain onset-ordered click trains and local roles.
    t, r = events[i]
    u, s = events[i + 1]
    k = symbol(t)
    g = np.diff(t)
    base = [r, *one(k), len(t), t[-1] - t[0], np.median(g[:-1])]
    recent = 0
    hist = np.zeros(8)
    for role in (r, 1 - r):
        past = sorted(
            (v[-1], symbol(v)) for v, q in events[:i] if q == role and v[-1] <= t[0]
        )
        lag = t[0] - past[-1][0] if past else 10
        base.extend([len(past), min(lag, 10), *one(past[-1][1] if past else -1)])
        if role == r:
            for _, b in past:
                hist[b] += 1
        else:
            recent = int(lag <= 5)
    source, level, bright, first = sound
    return {
        "file": file,
        "date": date,
        "r": r,
        "k": k,
        "base": base + source,
        "hist": hist,
        "recent": recent,
        "gap": np.log(g[-1] / np.median(g[:-1])),
        "level": level,
        "bright": bright,
        "first": first,
        "rail": source[-1],
        "switch": int(s != r),
        "delay": u[0] - t[-1],
        "rhythm": symbol(u),
    }


def inputs(root):
    paths = []
    for manifest in ("inputs.sha256", "may-audio.sha256"):
        for line in (ROOT / manifest).read_text().splitlines():
            digest, name = line.split(maxsplit=1)
            if not name.startswith("S04/"):
                continue
            path = root / name
            if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError(name)
            paths.append(path)
    sheets = sorted(p for p in paths if p.suffix == ".xls")
    if len(sheets) != 27 or set(paths) != {
        q for p in sheets for q in (p, p.with_suffix(".flac"))
    }:
        raise ValueError("manifest")
    return sheets


def extract(root):
    rows = []
    counts = Counter()
    for p in inputs(root):
        cells = read_first_sheet(p)
        events = []
        for j in sorted({r for r, c in cells if r}):
            n = int(cells[j, 0])
            t = np.array([cells[j, c + 4] for c in range(n)])
            if not np.all(np.diff(t) > 0):
                raise ValueError(p.name)
            events.append((t, cells.get((j, 1))))
        events.sort(key=lambda e: e[0][0])
        raw, sr = sf.read(p.with_suffix(".flac"))
        for i, (t, r) in enumerate(events[:-1]):
            u, s = events[i + 1]
            if r not in (0, 1) or s not in (0, 1):
                counts["unknown"] += 1
            elif len(t) < 4:
                counts["short"] += 1
            elif u[0] - t[0] > 5:
                counts["late"] += 1
            elif u[0] - t[-1] < 0.15:
                counts["early"] += 1
            elif (sound := acoustic(raw, sr, t)) is None:
                counts["audio"] += 1
            else:
                counts["kept"] += 1
                rows.append(example(p.stem, p.name[2:5], events, i, sound))
    print(counts)
    return rows


def design(rows, train, arm):
    prior = np.bincount([rows[i]["k"] for i in train], minlength=8) + 0.5
    prior /= prior.sum()
    groups = defaultdict(list)
    for i, x in enumerate(rows):
        groups[x["file"], x["r"]].append(i)
    shifted = {
        i: rows[j]["bright"]
        for ids in groups.values()
        for i, j in zip(ids, ids[-1:] + ids[:-1])
    }
    matrix = []
    for i, x in enumerate(rows):
        k = x["k"]
        surprise = -np.log2((x["hist"][k] + 8 * prior[k]) / (sum(x["hist"]) + 8))
        extra = [x["recent"], surprise, x["gap"]]
        if arm != "timing":
            extra.append(x["level"])
        if arm in ("base", "bright"):
            extra = []
        if arm in ("full", "bright"):
            extra.append(x["bright"])
        if arm == "first":
            extra.append(x["first"])
        if arm == "shift":
            extra.append(shifted[i])
        matrix.append(x["base"] + extra)
    return np.array(matrix)


def score(rows, target, train, test, arm):
    y = np.array([x[target] for x in rows])
    X = design(rows, train, arm)
    X = StandardScaler().fit(X[train]).transform(X)
    if target == "delay":
        pred = (
            np.full(len(test), np.median(y[train]))
            if arm == "constant"
            else Ridge(alpha=1).fit(X[train], y[train]).predict(X[test])
        )
        return abs(pred - y[test]), pred
    n = 2 if target == "switch" else 8
    prob = np.zeros((len(test), n))
    if arm == "constant" or len(set(y[train])) == 1:
        prob[:] = np.bincount(y[train], minlength=n) / len(train)
    else:
        model = LogisticRegression(C=1, max_iter=2000, tol=1e-8).fit(X[train], y[train])
        prob[:, model.classes_] = model.predict_proba(X[test])
    prob = np.maximum(prob, 1e-6)
    prob /= prob.sum(axis=1, keepdims=True)
    return -np.log(prob[np.arange(len(test)), y[test]]), prob.argmax(1)


def evaluate(rows, arms, targets=("switch", "delay", "rhythm"), split=True):
    for target in targets:
        use = np.array([target == "switch" or bool(x["switch"]) for x in rows])
        dates = np.array([x["date"] for x in rows])
        for d in sorted(set(dates[use])):
            train = np.flatnonzero(use & (dates != d))
            test = np.flatnonzero(use & (dates == d))
            if not len(train):
                continue
            for arm in arms:
                loss, pred = score(rows, target, train, test, arm)
                for role in ["all", 0, 1] if split else ["all"]:
                    mask = np.array(
                        [role == "all" or rows[i]["r"] == role for i in test]
                    )
                    if not mask.any():
                        continue
                    y = np.array([rows[i][target] for i in test])[mask]
                    yield {
                        "target": target,
                        "date": d,
                        "role": role,
                        "arm": arm,
                        "n": len(y),
                        "loss": loss[mask].mean(),
                        "correct": int(sum(pred[mask] == y))
                        if target != "delay"
                        else "-",
                        "switches": int(sum(y)) if target == "switch" else "-",
                    }


if __name__ == "__main__":
    data = extract(Path(sys.argv[1]))
    for subset, rows in [("all", data), ("clean", [x for x in data if not x["rail"]])]:
        for r in evaluate(
            rows, ["constant", "base", "bright", "four", "full", "first", "shift"]
        ):
            print(
                subset,
                *[round(float(v), 6) if k == "loss" else v for k, v in r.items()],
            )
