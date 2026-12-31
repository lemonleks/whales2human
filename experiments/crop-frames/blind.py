"""Find complete stereo overlaps before reading the timing annotations."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
from hashlib import sha256
from itertools import islice
from pathlib import Path
import struct
import sys

RATE = 120000
MIN = RATE // 1000
REF = "1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383"
CSV = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def checked(file, pin):
    buf = file.read_bytes()
    if sha256(buf).hexdigest() != pin:
        raise ValueError("unexpected input " + file.name)
    return buf


def audio(folder, manifest):
    hashes = {name: h for h, name in map(str.split, checked(manifest, REF).decode().splitlines())}
    pcm = {}
    for k in range(1204, 1423):
        p = folder / f"{k}.wav"
        buf = checked(p, hashes["S07/" + p.name])
        fmt = struct.unpack_from("<4sI8sIHHIIHH4sI", buf)
        assert fmt == (b"RIFF", len(buf)-8, b"WAVEfmt ", 16, 1, 2,
                       RATE, 4*RATE, 4, 16, b"data", len(buf)-44)
        assert len(buf) % 4 == 0
        pcm[k] = buf[44:]
    return pcm


def intersection(a, b, d):
    i, j = max(d, 0)*4, max(-d, 0)*4
    size = min(len(a) - i, len(b) - j)
    if size >= 4*MIN and a[i:i+size] == b[j:j+size]:
        return a[i:i+size]
    return b""


def shared(pcm):
    # A complete overlap begins with the prefix of the later clip.
    keys = defaultdict(list)
    for j, s in pcm.items():
        keys[s[:16]].append(j)
    hits = defaultdict(set)
    for i, s in pcm.items():
        for off in range(0, len(s) - 4*MIN + 1, 4):
            for j in keys.get(s[off:off+16], ()):
                if i == j:
                    continue
                match = intersection(s, pcm[j], off//4)
                if len({x[0] for x in struct.iter_unpack("<hh", match)}) < 16:
                    continue
                a, b = sorted((i, j))
                hits[a, b].add(off//4 if i == a else -(off//4))
    if any(len(ds) != 1 for ds in hits.values()):
        raise ValueError("multiple complete alignments for a pair")
    return {k: min(v) for k, v in hits.items()}


def join(lengths, table):
    src = csv.DictReader(checked(table, CSV).decode().splitlines())
    rows = dict(enumerate(islice(src, 218), 2))
    assert len(rows) == 218 and {r["Tag"] for r in rows.values()} == {"sw061b"}
    links = {}
    for i, r in rows.items():
        n = (D(r["Duration"]) + 1)*RATE
        choices = [k for k, length in lengths.items() if abs(length-n) <= D("2.5")]
        assert len(choices) == 1, (i, choices)
        links[i] = choices[0]
    ids = set(links.values())
    print("Unique length links, excluded WAV IDs", len(ids), sorted(set(lengths)-ids))
    assert len(ids) == 218 and set(lengths)-ids == {1390}
    rec = list(dict.fromkeys(r["REC"] for r in rows.values()))
    order = sorted(rows, key=lambda i: (rec.index(rows[i]["REC"]), int(rows[i]["Whale"]), i))
    assert [links[i] for i in order] == sorted(ids)
    return {links[i]: rows[i] for i in rows}


def components(corr, residuals):
    graph = defaultdict(list)
    for (a, b), x in residuals.items():
        graph[a].append((b, x))
        graph[b].append((a, -x))
    todo = set(corr)
    counts = Counter()
    for root in sorted(corr):
        if root not in todo:
            continue
        trace = {root: 0}
        stack = [root]
        while stack:
            a = stack.pop()
            todo.remove(a)
            for b, d in graph[a]:
                if b not in trace:
                    trace[b] = trace[a] + d
                    stack.append(b)
                assert trace[b] == trace[a] + d
        choices = [k for k in (-1, 0) if all(k+v in (-1, 0) for v in trace.values())]
        assert corr[root] in choices and all(corr[root]+v == corr[i] for i, v in trace.items())
        label = "fixed" if len(choices) == 1 else ("isolated" if len(trace) == 1 else "ambiguous")
        counts[label] += 1
        counts[label+" nodes"] += len(trace)
        counts[label+" shifted"] += sum(corr[i] < 0 for i in trace)
    return counts


def exchange(s):
    return b"".join(b+a for a, b in struct.iter_unpack("2s2s", s))


def replay(table, folder, manifest):
    pcm = audio(folder, manifest)
    edges = shared(pcm)
    long = {k for k, d in edges.items()
            if len(intersection(pcm[k[0]], pcm[k[1]], d)) >= 4*(RATE//20)}
    print("Raw pairs at 50 ms, at 1 ms", len(long), len(edges))
    for (i, j), d in edges.items():
        if (i, j) not in long:
            print("Short pair, displacement, span", i, j, d, len(intersection(pcm[i], pcm[j], d))//4)
    lengths = {k: len(v)//4 for k, v in pcm.items()}
    rows = join(lengths, table)
    kept = {(i, j): d for (i, j), d in edges.items() if i in rows and j in rows}
    print("Mapped pairs at 50 ms, at 1 ms", len(long & kept.keys()), len(kept))
    t, c = {}, {}
    for k, r in rows.items():
        pos = D(r["TsTo"])*RATE - RATE//2
        assert pos == int(pos)
        t[k] = int(pos)
        c[k] = -int(lengths[k] > (1 + D(r["Duration"]))*RATE)
    tests = Counter()
    residuals = {}
    for (i, j), d in kept.items():
        assert rows[i]["REC"] == rows[j]["REC"]
        residuals[i, j] = d - t[j] + t[i]
        delta = t[j] + c[j] - t[i] - c[i]
        for shift in (-1, 0, 1):
            tests[shift] += bool(intersection(pcm[i], pcm[j], delta+shift))
        tests["swap"] += bool(intersection(pcm[i], exchange(pcm[j]), delta))
    print("Direct comparisons at adjusted, -1, +1, swapped", *[tests[k] for k in (0, -1, 1, "swap")])
    stats = components(c, residuals)
    print("Binary model", sorted(stats.items()))
    print("log2 assignments", stats["ambiguous"] + stats["isolated"])


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 4:
        raise SystemExit("python3 -IB blind.py S19A.csv S07 stereo-caller-label.sha256")
    replay(*map(Path, sys.argv[1:]))
