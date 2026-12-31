"""Upper bounds if every ±50 ms window edge could supply missing detections."""
import csv
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from xml_check import load, SYSTEMATIC

S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S429C = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
TOL = F(1, 100)
NS = 10**9
PPM = 10**6


def gap(table, tag):
    if sha256(table.read_bytes()).hexdigest() != S19A or sha256(tag.read_bytes()).hexdigest() != S429C:
        raise ValueError("Unexpected source release")
    with table.open(encoding="utf-8") as f:
        row = next(r for n, r in enumerate(csv.DictReader(f), 2) if n == 2163)
    assert row["REC"] == "sw090a004_29065" and int(row["nClicks"]) == 14
    mark = F(row["TsTo"]) + sum(F(row[f"ICI{i}"]) for i in range(1, 13))
    zero = mark + (8*3600+54*60+11) - (10*3600+14*60)
    with tag.open(encoding="utf-8") as f:
        times = [F(line.split()[1])-zero for line in f if '"sw15_090c"' in line]
    z = sorted(t for t in times if -20 <= t <= 30)
    assert len(z) == 110 and all(b-a > 4*TOL for a, b in zip(z, z[1:]))
    return z


def constrained(z, width, r_lo, r_hi, d_lo, d_hi):
    """Outer rectangle from #5232. Inverse times in this file are positive."""
    hits = 0
    for t in z:
        low = (t + d_lo - TOL) / (1+F(r_hi, PPM)) - width
        high = (t + d_hi + TOL) / (1+F(r_lo, PPM)) + width
        assert 0 < low < high
        hits += int(-(-low//10) <= high//10)
    return hits


def phase_bound(z, width):
    """Any clock with 0.996 <= scale <= 1.004. One common phase modulo 10."""
    a, b = F(996, 1000), F(1004, 1000)
    intervals = []
    for t in z:
        lo = min(t/a, t/b) - TOL/a - width
        hi = max(t/a, t/b) + TOL/a + width
        assert 0 < hi-lo < 10
        # For a boundary rescue, -shift/scale mod 10 must be in this arc.
        left = lo % 10
        right = left + hi - lo
        intervals.append((left, right))
        if right >= 10:
            intervals.append((0, right-10))
    return max(sum(lo <= x <= hi for lo, hi in intervals) for x, _ in intervals)


def peak(low, high):
    """Maximum overlap of closed intervals. Keep starts that touch prior ends."""
    start = np.sort(low.ravel())
    end = np.sort(high.ravel())
    active = np.arange(1, len(start)+1) - np.searchsorted(end, start, side="left")
    return int(active.max())


def joint(z, boat, edge_only):
    """Upper bounds for direct hits and direct plus ±50 ms rescues."""
    assert min(boat) >= 0 and max(boat) < 1000 and min(z) >= -20 and max(z) <= 30
    b = np.array([round(t * NS) for t in boat], dtype=np.int64)[:, None]
    t = np.array([round(v * NS) for v in z], dtype=np.int64) * PPM
    # Nanosecond rounding on both sides costs <= 0.5*(1+1.004) ns.
    # Integer units are 10^-15 s. All products stay below 2*10^18.
    pad = (10_000_000 + 2) * PPM
    # At least one direct hit implies shift <= 1000*1.004+20+.01.
    # Thus the latest boat time is < (30+1024.01+.01)/.996 < 1060.
    # Include every 10 s edge from zero through 1100. Without any
    # direct hit the separate, unlimited phase bound applies.
    e = (np.arange(111, dtype=np.int64)[:, None] * 10) * NS
    lower, upper = e-50_000_000, e+50_000_000
    direct = 0
    def bound(a, c):
        low, high = a*b-t-pad, c*b-t+pad
        lo = np.minimum(a*lower, c*lower) - t - pad
        hi = np.maximum(a*upper, c*upper) - t + pad
        return peak(low, high), peak(np.vstack([low, lo]), np.vstack([high, hi]))

    coarse = fine = edge_only
    for a in range(PPM-4000, PPM+4000, 100):
        observed, both = bound(a, a+100)
        direct = max(direct, observed)
        coarse = max(coarse, both)
        if both > 43:
            # Post hoc. Only refine slices capable of beating the prior
            # direct witness. Include common endpoints in both new slices.
            both = max(bound(r, r+10)[1] for r in range(a, a+100, 10))
        fine = max(fine, both)
    return direct, coarse, fine


def main(book, table, tag):
    z = gap(table, tag)
    data, _, _ = load(book)
    boat = {name[-6:]: sorted(values) for (section, name), values in data.items()
            if section == SYSTEMATIC and name.startswith("D15_20150331_")}
    assert len(boat) == 12
    print("Gap marks", len(z), "required", 66)
    print("Guard ms, possible rescues at outside tolerances 10 and 11 ms, free phase upper")
    for ms in (42, 50, 100):
        w = F(ms, 1000)
        # Round the published outer projections outwards to 1 ppm and 1 ms.
        ten = constrained(z, w, -359, -137, F("97.166"), F("97.176"))
        eleven = constrained(z, w, -375, -121, F("97.165"), F("97.177"))
        print(ms, ten, eleven, phase_bound(z, w))
    edge_only = phase_bound(z, F(1, 20))
    example = boat["195623"]
    witness = sum(any(abs(F(b)*F("0.999710") - F("97.171") - t) <= TOL
                      for b in example) for t in z)
    print("Direct witness, 195623 at -290 ppm and 97.171 s", witness)
    print("File, direct upper, direct plus free phase upper, joint upper, refined upper, smaller upper")
    for name in sorted(boat):
        direct, coarse, both = joint(z, boat[name], edge_only)
        print(name, direct, direct+edge_only, coarse, both, min(direct+edge_only, both))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
