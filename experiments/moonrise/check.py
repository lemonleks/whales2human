"""Second count of sperm whales from the source files, written from plan.md. Shares no code with moonrise.py and sky.py: standard
library only, another formula for the moon (Schlyter), plain loops.

python3 -I check.py ATLANTIC_DIR GULF_SPERM_ZIP
"""
import csv
import math
import re
import sys
import zipfile
from datetime import datetime, timedelta

rad, deg = math.radians, math.degrees
PLACE = dict(HZ=(41.06, -66.35), OC=(40.23, -67.98), NC=(39.83, -69.98), BC=(39.19, -72.23), WC=(38.37, -73.37), NFC=(37.16, -74.47),
             HAT=(35.30, -74.88), GS=(33.67, -76.0), BP=(32.11, -77.09), BS=(30.58, -77.39), JAX=(30.28, -80.22),
             MC=(28.85, -88.47), GC=(27.56, -91.17), DT=(25.53, -84.64))


def heights(t, la, lo):
    """sun, moon (upper edge, from the ground, with refraction) in degrees, lit share"""
    d = (t - datetime(1999, 12, 31)).total_seconds() / 86400
    ut = (t - datetime(t.year, t.month, t.day)).total_seconds() / 3600
    ecl = rad(23.4393 - 3.563e-7 * d)
    ws, es, Ms = 282.9404 + 4.70935e-5 * d, 0.016709 - 1.151e-9 * d, (356.0470 + 0.9856002585 * d) % 360
    E = Ms + deg(es) * math.sin(rad(Ms)) * (1 + es * math.cos(rad(Ms)))
    xv, yv = math.cos(rad(E)) - es, math.sqrt(1 - es * es) * math.sin(rad(E))
    ls = (deg(math.atan2(yv, xv)) + ws) % 360
    N, i, w, a, e, M = 125.1228 - 0.0529538083 * d, 5.1454, 318.0634 + 0.1643573223 * d, 60.2666, 0.0549, (115.3654 + 13.0649929509 * d) % 360
    E = M + deg(e) * math.sin(rad(M)) * (1 + e * math.cos(rad(M)))
    for _ in range(4):
        E -= (E - deg(e) * math.sin(rad(E)) - M) / (1 - e * math.cos(rad(E)))
    xv, yv = a * (math.cos(rad(E)) - e), a * math.sqrt(1 - e * e) * math.sin(rad(E))
    v, r = math.atan2(yv, xv), math.hypot(xv, yv)
    u, n = v + rad(w), rad(N)
    x = r * (math.cos(n) * math.cos(u) - math.sin(n) * math.sin(u) * math.cos(rad(i)))
    y = r * (math.sin(n) * math.cos(u) + math.cos(n) * math.sin(u) * math.cos(rad(i)))
    z = r * math.sin(u) * math.sin(rad(i))
    lon, lat = deg(math.atan2(y, x)), deg(math.asin(z / r))
    Ls, Lm = Ms + ws, M + w + N
    D, F = Lm - Ls, Lm - N
    s = lambda q: math.sin(rad(q))
    lon += (-1.274 * s(M - 2 * D) + .658 * s(2 * D) - .186 * s(Ms) - .059 * s(2 * M - 2 * D) - .057 * s(M - 2 * D + Ms) + .053 * s(M + 2 * D)
            + .046 * s(2 * D - Ms) + .041 * s(M - Ms) - .035 * s(D) - .031 * s(M + Ms) - .015 * s(2 * F - 2 * D) + .011 * s(M - 4 * D))
    lat += -.173 * s(F - 2 * D) - .055 * s(M - F - 2 * D) - .046 * s(M + F - 2 * D) + .033 * s(F + 2 * D) + .017 * s(2 * M + F)
    r += -.58 * math.cos(rad(M - 2 * D)) - .46 * math.cos(rad(2 * D))
    lst = Ls + 180 + ut * 15 + lo

    def up(lo_, la_):
        X, Y, Z = math.cos(rad(la_)) * math.cos(rad(lo_)), math.cos(rad(la_)) * math.sin(rad(lo_)), math.sin(rad(la_))
        Y, Z = Y * math.cos(ecl) - Z * math.sin(ecl), Y * math.sin(ecl) + Z * math.cos(ecl)
        ra, de = math.atan2(Y, X), math.asin(Z)
        return deg(math.asin(math.sin(rad(la)) * math.sin(de) + math.cos(rad(la)) * math.cos(de) * math.cos(rad(lst) - ra)))
    hs, hm, p = up(ls, 0), up(lon, lat), deg(math.asin(1 / r))
    lit = (1 - math.cos(rad(lat)) * math.cos(rad(lon - ls))) / 2
    return hs, hm - p * math.cos(rad(hm)) + .2725 * p + .5667, lit


def study(name, zero, seen):
    """seen: list by piece, None = no record, else True or False"""
    la, lo = PLACE[name]
    n = len(seen)
    sky = [heights(zero + timedelta(minutes=5 * i), la, lo) if i % 3 == 0 or i == n else None for i in range(n + 3)]
    H = []
    for i in range(n + 1):                                                      # every 15 minutes, straight lines between
        j = i - i % 3
        a, b, f = sky[j], sky[j + 3] if j + 3 < len(sky) and sky[j + 3] else sky[j], (i % 3) / 3
        H.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2]))
    cross, events = [0] * (n + 1), {"rise": [], "set": []}
    for i in range(n):
        p, q = H[i][1], H[i + 1][1]
        if (p < 0) != (q < 0):
            cross[i] = 1
            events["rise" if p < 0 else "set"].append(i + int(p / (p - q) + .5))
    kind = lambda b: 0 if b < 3 else 1 if b < 6 else 2 if b < 9 else 3 if b < 12 else 4
    memo = {}

    def look(t):
        """class before and share after, or None if the window cannot be used"""
        if t not in memo:
            if t < 12 or t + 24 > n or any(seen[j] is None or H[j][0] >= -15 for j in range(t - 12, t + 24)):
                memo[t] = None
            else:
                memo[t] = kind(sum(seen[t - 12:t])), sum(seen[t:t + 24]) / 24
        return memo[t]
    out = {"rise": [0, 0, 0, 0], "set": [0, 0, 0, 0]}
    for k, E in events.items():
        for t in E:
            w = look(t)
            if not w or not w[0] or H[min(t, n)][2] < .3:
                continue
            out[k][0] += 1
            means = []
            for side in (range(-45, 0), range(1, 46)):
                v = []
                for q in side:
                    c = t + 288 * q
                    if c >= 24 and c + 24 <= n and not any(cross[c - 24:c + 24]):
                        x = look(c)
                        if x and x[0] == w[0]:
                            v.append(x[1])
                if v:
                    means.append(sum(v) / len(v))
            if means:
                out[k][1] += 1
                out[k][2] += w[1]
                out[k][3] += sum(means) / len(means)
    return out


def tell(name, o):
    r, s = (o[k][2] / o[k][3] - 1 if o[k][3] else float("nan") for k in ("rise", "set"))
    print(f"{name:9s} moonrise: there before {o['rise'][0]}, compared {o['rise'][1]}, change {100 * r:+.1f}% | moonset: {o['set'][0]}, {o['set'][1]}, {100 * s:+.1f}% | turn {50 * (r - s):+.1f}%", flush=True)


def main(folder, archive):
    total = {}
    with open(folder + "/SpermWhale_5minBin.csv") as f:
        rows = csv.reader(f)
        names = [x.split("_")[-1] for x in next(rows)[1:]]
        cols = [[] for _ in names]
        first = None
        for r in rows:
            first = first or r[0]
            for c, x in zip(cols, r[1:]):
                c.append(None if x in ("NaN", "nan", "") else float(x) > 0)
    jobs = [("atlantic", nm, datetime.strptime(first, "%d-%b-%Y %H:%M:%S"), c) for nm, c in zip(names, cols)]
    Z = zipfile.ZipFile(archive)
    zero = datetime(2010, 5, 1)
    for nm in ("MC", "GC", "DT"):
        c = [None] * (2680 * 288)
        for f in Z.namelist():
            if f.startswith(nm + "_"):
                for t, k, sec in re.findall(r"<Start>([^<]+)Z</Start>\s*<Count>([^<]*)<.*?<Bin_Effort_sec>([^<]*)<", Z.read(f).decode(), re.S):
                    if float(sec) >= 240:
                        c[round((datetime.fromisoformat(t[:19]) - zero).total_seconds() / 300)] = float(k) > 0
        jobs.append(("gulf", nm, zero, c))
    for sea, nm, z, c in jobs:
        o = study(nm, z, c)
        tell(nm, o)
        for key in (sea, "both"):
            t = total.setdefault(key, {"rise": [0] * 4, "set": [0] * 4})
            for k in o:
                t[k] = [a + b for a, b in zip(t[k], o[k])]
    for key in ("atlantic", "gulf", "both"):
        tell(key, total[key])


if __name__ == "__main__":
    main(*sys.argv[1:3])
