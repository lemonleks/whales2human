"""Infer and check relative crop positions on the sw061b 120 kHz stereo block."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean
import sys
import wave

RATE = 120000
TABLE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
MANIFEST = "1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383"


def checked(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("unexpected release: " + path.name)
    return path


def load(table, folder, manifest):
    pins = {p: h for h, p in map(str.split, checked(manifest, MANIFEST).read_text().splitlines())}
    with checked(table, TABLE).open(newline="", encoding="utf8") as f:
        rows = {i: r for i, r in enumerate(csv.DictReader(f), 2) if 2 <= i <= 219}
    first = {}
    for i, r in rows.items():
        assert r["Tag"] == "sw061b"
        first.setdefault(r["REC"], i)
    order = sorted(rows, key=lambda i: (first[rows[i]["REC"]], int(rows[i]["Whale"]), i))
    # Assign by published order before reading any audio length.
    ids = [k for k in range(1204, 1423) if k != 1390]
    clips = {k: rows[i] for k, i in zip(ids, order, strict=True)}
    pcm = {}
    for k in range(1204, 1423):
        name = f"{k}.wav"
        p = checked(folder / name, pins["S07/" + name])
        with wave.open(str(p), "rb") as fp:
            assert (fp.getframerate(), fp.getnchannels(), fp.getsampwidth()) == (RATE, 2, 2)
            if k in clips:
                raw = fp.readframes(fp.getnframes())
                assert len(raw) == 4 * fp.getnframes()
                assert abs(expected(clips[k]) - fp.getnframes()) <= F(5, 2)
                pcm[k] = raw
    return clips, pcm


def nominal(row):
    start = (F(row["TsTo"]) - F(1, 2)) * RATE
    if start.denominator != 1:
        raise ValueError("off the assumed grid")
    return int(start)


def expected(row):
    return (1 + F(row["Duration"])) * RATE


def start_frame(row, frames):
    """Use only on the mapped sw061b block. The component origin is unverified."""
    return nominal(row) - int(frames > expected(row))


def same(x, y, delta, minimum=1):
    """Complete intersection of two raw stereo PCM16 sequences, y starting delta frames later."""
    i, j = max(delta, 0) * 4, max(-delta, 0) * 4
    n = min(len(x) - i, len(y) - j)
    return n >= 4 * minimum and x[i:i+n] == y[j:j+n]


def locate(clips, pcm):
    starts = {i: nominal(r) for i, r in clips.items()}
    observed = {}
    missing = []
    for i, j in combinations(sorted(clips, key=starts.get), 2):
        d = starts[j] - starts[i]
        if min(expected(clips[i]) - d, expected(clips[j])) < 1:
            continue
        assert clips[i]["REC"] == clips[j]["REC"]
        hits = [u for u in range(d - 3, d + 4) if same(pcm[i], pcm[j], u)]
        if len(hits) == 1:
            observed[i, j] = hits[0] - d
        else:
            missing.append((i, j, len(hits)))
    if missing:
        raise ValueError("zero or multiple matches: " + repr(missing))
    return observed


def rotations(clips, obs, corr, show=False):
    groups = defaultdict(list)
    for i, r in clips.items():
        groups[r["REC"]].append(i)
    total = F()
    if show:
        print("REC suffix, clips, pairs, nominal hits, adjusted hits, shifted mean, shifted best")
    for rec, group in sorted(groups.items()):
        group.sort(key=lambda i: (nominal(clips[i]), i))
        pairs = [(a, b, x) for (a, b), x in obs.items() if a in group]
        if not pairs:
            continue
        counts = []
        for k in range(len(group)):
            donor = dict(zip(group, group[k:] + group[:k]))
            counts.append(sum(corr[donor[b]] - corr[donor[a]] == x for a, b, x in pairs))
        total += F(sum(counts[1:]), len(counts)-1)
        if show:
            print(rec.split("_")[-1], len(group), len(pairs), sum(x == 0 for a, b, x in pairs),
                  counts[0], round(mean(counts[1:]), 4), max(counts[1:]))
    return total


def replay(clips, pcm):
    obs = locate(clips, pcm)
    t = {i: nominal(r) for i, r in clips.items()}
    corr = {i: start_frame(r, len(pcm[i]) // 4) - t[i] for i, r in clips.items()}
    print("mapped, pairs, signed observed minus nominal", len(clips), len(obs), sorted(Counter(obs.values()).items()))
    print("one-frame corrections", -sum(corr.values()))
    print("shifted total", round(float(rotations(clips, obs, corr, True)), 4))
    correct = sum(corr[b] - corr[a] == x for (a, b), x in obs.items())
    opposite = sum(corr[a] - corr[b] == x for (a, b), x in obs.items())
    print("adjusted, opposite adjustment", correct, opposite)
    tests = Counter()
    for a, b in obs:
        d = t[b] - t[a]
        x, y = pcm[a], pcm[b]
        rev = b"".join(y[i:i+4] for i in range(len(y)-4, -1, -4))
        assert min(len(x)//4 - d - 24, len(y)//4) >= 120
        for name, data, delta in [("plain", y, d), ("early", y, d-24), ("late", y, d+24),
                                  ("reversed", rev, d), ("adjusted", y, d+corr[b]-corr[a])]:
            tests[name] += int(same(x, data, delta, minimum=120))
    print("complete PCM comparisons", sorted(tests.items()))


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 4:
        raise SystemExit("python3 -IB align.py S19A.csv S07 stereo-caller-label.sha256")
    replay(*load(*map(Path, sys.argv[1:])))
