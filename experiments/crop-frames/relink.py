"""Reconstruct links from the two lengths and one relative alignment, ignoring file order."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
from itertools import combinations
from math import floor, ceil
from pathlib import Path
from struct import unpack_from
import sys
import wave

TABLE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
ORDERED = "69315b65931c9075e6c6fc0040f745825bfaf19fcbe0377202300ec74f7571ea"


def read(table, folders):
    assert sha256(table.read_bytes()).hexdigest() == TABLE
    with table.open(encoding="utf8", newline="") as f:
        rows = dict(enumerate(csv.DictReader(f), 2))
    assert len(rows) == 3933
    paths, pins = {}, {}
    formats = defaultdict(dict)
    for k in range(1, 1502):
        name = f"{k}.wav"
        p = next(folder/name for folder in folders if (folder/name).is_file())
        raw = p.read_bytes()
        paths[k] = p
        pins[k] = sha256(raw).digest()
        with wave.open(BytesIO(raw)) as w:
            rate, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
            assert w.getsampwidth() == 2 and w.getcomptype() == "NONE" and ch in (1, 2)
            formats[rate, ch][k] = n
    assert sha256(b"".join(pins.values())).hexdigest() == ORDERED

    @lru_cache(maxsize=16)
    def pcm(k):
        raw = paths[k].read_bytes()
        assert sha256(raw).digest() == pins[k]
        with wave.open(BytesIO(raw)) as w:
            data = w.readframes(w.getnframes())
            assert len(data) == w.getnframes()*w.getnchannels()*2
            return data
    return rows, formats, pcm


def proposals(rows, rate, files, wide):
    inverse = defaultdict(list)
    for k, n in files.items():
        inverse[n].append(k)
    starts, by_rec = {}, defaultdict(list)
    for i, r in rows.items():
        t, d = float(r["TsTo"]), float(r["Duration"])
        assert t >= 0.5 and d >= 0
        starts[i] = floor(((t-0.5)*1000)*(rate/1000))
        stop = floor((((t+d)+0.5)*1000)*(rate/1000))
        sizes = (stop-starts[i],)
        if wide:
            expected = (1+F(r["Duration"]))*rate
            sizes = range(ceil(expected-2), floor(expected+2)+1)
        for n in sizes:
            for k in inverse.get(n, ()):
                by_rec[r["REC"]].append((i, k))
    return starts, by_rec


def identical(a, b, delta, ch, minimum):
    stride = 2*ch
    x, y = stride*max(delta, 0), stride*max(-delta, 0)
    n = min(len(a)-x, len(b)-y)
    if n < minimum*stride or a[x:x+n] != b[y:y+n]:
        return False
    return len({unpack_from("<h", a, j)[0] for j in range(x, x+n, stride)}) >= 16


def recover(rows, formats, pcm, wide):
    print("Mode", "within two frames" if wide else "predicted length")
    print("rate ch clips links eligible exact 50ms supported -1 +1 reverse")
    links, verified = set(), set()
    for (rate, ch), files in sorted(formats.items()):
        start, by_rec = proposals(rows, rate, files, wide)
        candidates = {pair for pairs in by_rec.values() for pair in pairs}
        links.update(candidates)
        supported = set()
        eligible = hits = long = early = late = reverse = 0
        minimum = ceil(rate/1000)
        for group in by_rec.values():
            for (i, k), (j, l) in combinations(group, 2):
                if i == j or k == l:
                    continue
                d = start[j]-start[i]
                n = min(files[k]-max(0, d), files[l]-max(0, -d))
                if n < minimum:
                    continue
                eligible += 1
                a, b = pcm(k), pcm(l)
                offsets = {x for x in (-1, 0, 1) if identical(a, b, d+x, ch, minimum)}
                assert offsets == {-x for x in (-1, 0, 1) if identical(b, a, -d+x, ch, minimum)}
                stride = 2*ch
                backwards = b"".join(b[q:q+stride] for q in range(len(b)-stride, -1, -stride))
                reverse += identical(a, backwards, d, ch, minimum)
                early += -1 in offsets
                late += 1 in offsets
                if 0 in offsets:
                    hits += 1
                    long += n >= ceil(rate/20)
                    supported.update(((i, k), (j, l)))
        print(rate, ch, len(files), len(candidates), eligible, hits, long,
              len(supported), early, late, reverse)
        verified.update(supported)
    for stage, pairs in (("Length", links), ("With overlap", verified)):
        u, v = Counter(i for i, k in pairs), Counter(k for i, k in pairs)
        unique = sum(u[i] == v[k] == 1 for i, k in pairs)
        print(stage, "links, rows, files, mutual singletons", len(pairs), len(u), len(v), unique)
    return links, verified


def compare(rows, results):
    # Only now use the known date block, clip numbers and row ordering.
    rec = {}
    for i in range(2, 220):
        rec.setdefault(rows[i]["REC"], i)
    order = sorted(range(2, 220), key=lambda i: (rec[rows[i]["REC"]], int(rows[i]["Whale"]), i))
    bench = set(zip(order, (k for k in range(1204, 1423) if k != 1390), strict=True))
    for mode, (links, verified) in zip(("exact", "wide"), results, strict=True):
        print(mode, "known lengths, other lengths, known supported, unknown supported, uncovered",
              len(bench & links), len(links-bench), len(bench & verified),
              len(verified-bench), len(bench-verified))


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) < 3 or sys.float_info.mant_dig != 53:
        raise SystemExit("python3 -IB relink.py S19A.csv S07 [additional WAV folders ...]")
    rows, formats, pcm = read(Path(sys.argv[1]), list(map(Path, sys.argv[2:])))
    results = [recover(rows, formats, pcm, wide) for wide in (False, True)]
    compare(rows, results)
