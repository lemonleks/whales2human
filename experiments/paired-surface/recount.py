"""Independent check from published day counts and uncompressed MATLAB v5 elements."""
import csv
import hashlib
import struct
import sys
from decimal import Decimal as D, ROUND_CEILING
from pathlib import Path


def ceiling(x):
    return int(x.to_integral_value(rounding=ROUND_CEILING))


def parts(buf):
    pos = 0
    while pos < len(buf):
        head, size = struct.unpack_from("<II", buf, pos)
        if head >> 16:
            yield head & 65535, buf[pos+4:pos+4+(head >> 16)]
            pos += 8
        else:
            assert pos+8+size <= len(buf)
            yield head, buf[pos+8:pos+8+size]
            pos += 8+((size+7)//8)*8


def state(folder, tag, begin, end):
    pin = {
        "090a": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
        "090b": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
        "091a": "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
        "091b": "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
    }
    data = (folder/f"sw15_{tag}prh10.mat").read_bytes()
    assert hashlib.sha256(data).hexdigest() == pin[tag] and data[126:128] == b"IM"
    signals = {}
    for kind, buffer in parts(memoryview(data)[128:]):
        assert kind == 14
        cells = parts(buffer)
        next(cells)
        _, dims = next(cells)
        _, key = next(cells)
        if bytes(key) in (b"p", b"fs"):
            assert struct.unpack_from("<ii", dims)[1] == 1
            signals[bytes(key)] = next(cells)
    code, dt = signals[b"fs"]
    assert struct.unpack("<"+{1:"b", 2:"B", 3:"h", 4:"H", 5:"i", 6:"I", 9:"d"}[code], dt)[0] == 10
    code, raw = signals[b"p"]
    assert code == 9
    first = {"090b": 21, "091b": 22}.get(tag, 0)
    def value(sample):
        return struct.unpack_from("<d", raw, 8*max(first, sample))[0]
    stop = ceiling(end)*10
    assert all(value(k) > 22.5 for k in range(stop, ceiling(begin*10)-1, -1))
    return any(value(t) >= 200 for t in range(stop, -1, -10)), value(stop) <= 22.5


def main(table, folder):
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    root = Path(__file__).resolve().parents[2]
    quota = dict(zip("061 085 090 091 100 103 133".split(), [3, 1, 8, 3, 2, 2, 2]))
    pairs = root/"tools/coda-pairs.csv"
    assert hashlib.sha256(table.read_bytes()).hexdigest() == "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    assert hashlib.sha256(pairs.read_bytes()).hexdigest() == "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
    with table.open(encoding="utf-8-sig", newline="") as f:
        next(f)
        row = {i: (r[0].strip()[2:], D(r[1]), D(r[1])+D(r[2]), r[4].strip())
               for i, r in enumerate(csv.reader(f), 2)}
    with pairs.open() as f:
        edges = {frozenset((int(r[2]), int(r[4]))) for r in csv.reader(f) if r[0] == "S19A"}
    wear = root/"experiments/behaviour-labels/deployments.csv"
    assert hashlib.sha256(wear.read_bytes()).hexdigest() == "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
    with wear.open() as f:
        next(f)
        limits = {r[0][5:]: (int(r[1]), int(r[2])) for r in csv.reader(f)}
    own = {i for i in row if row[i][3] == '1.0'}
    other = {i for i in row if row[i][3] == '0.0'}
    matches = {(next(iter(e & other)), next(iter(e & own))) for e in edges if e & own and e & other}
    print("All links, directed / both credited / neither / blank:", len(matches),
          sum(e <= own for e in edges), sum(e <= other for e in edges),
          sum(bool(e - own - other) for e in edges))
    print("Directed dates before screening:", len({row[i][0][:3] for i, j in matches}))
    print("Second views of the two included blank labels:", sum(bool(e & {3753,3827}) for e in edges))
    possible = []
    for i, j in matches:
        tag, t, z, _ = row[i]
        if tag[:3] not in quota or t < 1800:
            continue
        if not any(g == tag and a < t and t-1800 < b <= z for g, a, b, _ in row.values()):
            assert sum(g == tag and a == t for g, a, _, _ in row.values()) == 1
            possible.append((i,j))
    print("day, published entries, candidate ceiling")
    for day, n in quota.items():
        print(day, n, min(n, len({i for i,j in possible if row[i][0][:3] == day})))
    print("day, both worn, full wear, skip in window, B reached 200, B shallow, A shallow")
    eligible = {}
    for i, j in sorted(possible):
        a, b = row[j], row[i]
        worn = all(t >= limits[g][0] and ceiling(z) < limits[g][1] for g,t,z,_ in [a,b])
        full = all(t-limits[g][0] >= 1800 and limits[g][1]-ceiling(z) > 1080 for g,t,z,_ in [a,b])
        gap = any(g == "091a" and t-1800 <= 6432 <= ceiling(z)+1080 for g,t,z,_ in [a,b])
        assert all(g != "091a" or t > 6432 or ceiling(z) < 6432 for g,t,z,_ in [a,b])
        prior, shallow = state(folder, *b[:3])
        print(b[0][:3], worn, full, gap, prior, shallow, state(folder, *a[:3])[1])
        if prior:
            eligible[i] = shallow
    assert set(eligible) == {2150} and (2150, 2438) in possible
    print(f"Credited links in receiver sample: {len(eligible)}/21. In surface subset: {sum(eligible.values())}/9.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
