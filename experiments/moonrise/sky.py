"""Where the sun and the moon stand. NumPy only.

Moon: the largest terms of Meeus, Astronomical Algorithms (1998), chapter 47. Sun: chapter 25, low precision.
python3 -I sky.py almanac FILE..    compares rises and sets with tables of JPL Horizons
"""
import re
import sys

import numpy as np

R = np.pi / 180
J2000 = np.datetime64("2000-01-01T12:00:00")
# D, M, M', F, coefficient of sin (longitude, 1e-6 degree), coefficient of cos (distance, km)
LON = np.array([
    [0, 0, 1, 0, 6288774, -20905.355], [2, 0, -1, 0, 1274027, -3699.111], [2, 0, 0, 0, 658314, -2955.968],
    [0, 0, 2, 0, 213618, -569.925], [0, 1, 0, 0, -185116, 48.888], [0, 0, 0, 2, -114332, -3.149],
    [2, 0, -2, 0, 58793, 246.158], [2, -1, -1, 0, 57066, -152.138], [2, 0, 1, 0, 53322, -170.733],
    [2, -1, 0, 0, 45758, -204.586], [0, 1, -1, 0, -40923, -129.620], [1, 0, 0, 0, -34720, 108.743],
    [0, 1, 1, 0, -30383, 104.755], [2, 0, 0, -2, 15327, 10.321], [0, 0, 1, -2, 10980, 79.661],
    [4, 0, -1, 0, 10675, -34.782], [0, 0, 3, 0, 10034, -23.210], [4, 0, -2, 0, 8548, -21.636]])
LAT = np.array([
    [0, 0, 0, 1, 5128122], [0, 0, 1, 1, 280602], [0, 0, 1, -1, 277693], [2, 0, 0, -1, 173237], [2, 0, -1, 1, 55413],
    [2, 0, -1, -1, 46271], [2, 0, 0, 1, 32573], [0, 0, 2, 1, 17198], [2, 0, 1, -1, 9266], [0, 0, 2, -1, 8822],
    [2, -1, 0, -1, 8216], [2, 0, -2, -1, 4324], [2, 0, 1, 1, 4200]])


def days(t):
    """days since noon 1 January 2000, universal time"""
    return (t - J2000) / np.timedelta64(1, "D")


def equatorial(lon, lat, T):
    e = (23.439291 - 0.0130042 * T) * R
    x, y, z = np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)
    return np.arctan2(np.cos(e) * y - np.sin(e) * z, x), np.arcsin(np.sin(e) * y + np.cos(e) * z)


def height(ra, dec, d, la, lo):
    st = (280.46061837 + 360.98564736629 * d + lo) * R
    return np.arcsin(np.sin(la * R) * np.sin(dec) + np.cos(la * R) * np.cos(dec) * np.cos(st - ra)) / R


def sky(d, la, lo):
    """d: days (UT). Returns height of the sun's centre, height of the moon's upper edge with refraction, lit share, hour angle of the moon (radians)."""
    T = (d + 70 / 86400) / 36525
    g = (357.52911 + 35999.05029 * T) * R
    sun = (280.46646 + 36000.76983 * T + (1.914602 - 0.004817 * T) * np.sin(g) + 0.019993 * np.sin(2 * g)) * R
    ra, dec = equatorial(sun, 0 * sun, T)
    hs = height(ra, dec, d, la, lo)
    L = 218.3164477 + 481267.88123421 * T
    D = (297.8501921 + 445267.1114034 * T) * R
    A = (134.9633964 + 477198.8675055 * T) * R
    F = (93.2720950 + 483202.0175233 * T) * R
    E = 1 - 0.002516 * T
    lon, lat, r = np.zeros_like(d), np.zeros_like(d), np.full_like(d, 385000.56)
    for a, b, c, f, s, k in LON:
        x = a * D + b * g + c * A + f * F
        w = E ** abs(b)
        lon += s * w * np.sin(x)
        r += k * w * np.cos(x)
    for a, b, c, f, s in LAT:
        lat += s * E ** abs(b) * np.sin(a * D + b * g + c * A + f * F)
    lon, lat = (L + lon * 1e-6) * R, lat * 1e-6 * R
    ra, dec = equatorial(lon, lat, T)
    h = height(ra, dec, d, la, lo)
    par = np.arcsin(6378.14 / r) / R
    hm = h - par * np.cos(h * R) + 0.2725 * par + 0.5667        # seen from the ground, upper edge, refraction at the horizon
    elong = np.arccos(np.cos(lat) * np.cos(lon - sun))
    return hs, hm, (1 - np.cos(elong)) / 2, (280.46061837 + 360.98564736629 * d + lo) * R - ra


def crossings(up, d, h):
    """numbers of the step before each crossing and its time"""
    i = np.flatnonzero((h[:-1] < 0) & (h[1:] >= 0)) if up else np.flatnonzero((h[:-1] >= 0) & (h[1:] < 0))
    return i, d[i] + (d[i + 1] - d[i]) * h[i] / (h[i] - h[i + 1])


def almanac(files):
    """each file: rises and sets of the moon at one place by JPL Horizons (observer table, quantities 4 and 10, TVH marks only, CSV)"""
    off, lit = [], []
    for name in files:
        text = open(name).read()
        lo, la = map(float, re.search(r"Center geodetic *: *([-\d.]+), *([-\d.]+)", text).groups())
        lo = (lo + 180) % 360 - 180
        for row in text.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines():
            f = [x.strip() for x in row.split(",")]
            if f[2] not in ("r", "s"):
                continue
            y, m, rest = f[0].split("-")
            t = np.datetime64(f"{y}-{1 + 'JanFebMarAprMayJunJulAugSepOctNovDec'.index(m) // 3:02d}-{rest.replace(' ', 'T')}:00")
            d = days(t) + np.arange(-60, 61) / 1440
            _, hm, ill, _ = sky(d, la, lo)
            x = crossings(f[2] == "r", d, hm)[1]
            off.append((x[0] - d[60]) * 1440 if len(x) else np.nan)
            lit.append(100 * ill[60] - float(f[5]))
    off = np.array(off)
    print(f"files {len(files)}, rises and sets {len(off)}, not matched {np.isnan(off).sum()}")
    print(f"ours minus almanac, minutes: mean {np.nanmean(off):+.2f}, largest {np.nanmax(abs(off)):.2f}")
    print(f"lit share, points: mean {np.mean(lit):+.2f}, largest {np.max(np.abs(lit)):.2f}")


if __name__ == "__main__":
    almanac(sys.argv[2:])
