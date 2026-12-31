"""Read only the two digest-pinned 10 Hz pressure arrays and the two tables."""
import csv
from fractions import Fraction
from hashlib import file_digest
from pathlib import Path
from struct import iter_unpack, unpack_from
import zlib

CODAS = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
CLICKS = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
PRESSURE = {
    "sw15_061b": "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861",
    "sw15_061c": "be609b63d2a8ba9a4d7e23b41a7eacd070009fd6d3e4eaf0a24536f62df9caa2",
}


def pinned(path, expected):
    with open(path, 'rb') as stream:
        if file_digest(stream, 'sha256').hexdigest() != expected:
            raise ValueError("Wrong version. Verify against plan.md")
    return Path(path)


def table(path):
    with pinned(path, CODAS).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def clicks(path, tags):
    # Return exact integer ticks using a common scale across selected tags.
    by_name = {('"' + name + '"').encode(): name for name in tags}
    result = {name: set() for name in tags}
    with pinned(path, CLICKS).open('rb') as stream:
        assert next(stream).split() == [b'"sss"', b'"tag"', b'"z"']
        for row in stream:
            if b'"sw15_0' not in row and b'"sw14_119' not in row:
                continue
            _, t, tag, _ = row.split()
            if tag in by_name:
                result[by_name[tag]].add(Fraction(t.decode()))
    scale = 1000
    while any(scale % t.denominator for ts in result.values() for t in ts):
        scale *= 10
    return scale, {tag: sorted(t.numerator*(scale//t.denominator) for t in ts)
                   for tag, ts in result.items()}


def elements(data, pos=0):
    """MAT-v5 regular, small and compressed data elements, little endian."""
    while pos < len(data):
        k, size = unpack_from("<II", data, pos)
        if k >> 16:
            assert 0 < k >> 16 <= 4
            yield k & 65535, data[pos+4:pos+4+(k >> 16)]
            pos += 8
        else:
            pos += 8
            val = data[pos:pos+size]
            assert len(val) == size
            if k == 15:
                yield from elements(zlib.decompress(val))
                pos += size
            else:
                yield k, val
                pos += (size+7) & -8


def pressure(folder, tag):
    """Read only numeric p and fs. No MATLAB analysis code is executed."""
    path = Path(folder) / (tag + "prh10.mat")
    raw = pinned(path, PRESSURE[tag]).read_bytes()
    assert raw.startswith(b"MATLAB 5.0 MAT-file") and raw[126:128] == b"IM"
    types = {1: "b", 2: "B", 3: "h", 4: "H", 5: "i", 6: "I", 7: "f", 9: "d"}
    arrays = {}
    for dtype, data in elements(memoryview(raw), 128):
        if dtype != 14:
            continue
        records = elements(data)
        _, flags = next(records)
        _, dimensions = next(records)
        _, name = next(records)
        name = bytes(name)
        if name not in (b"p", b"fs"):
            continue
        assert not unpack_from("<I", flags)[0] & 0x800  # real
        x, y = unpack_from("<ii", dimensions)
        kind, vector = next(records)
        values = [v for v, in iter_unpack("<"+types[kind], vector)]
        assert min(x, y) == 1 and len(values) == x*y and name not in arrays
        arrays[name] = values
    assert arrays[b"fs"] == [10]
    return arrays[b"p"]
