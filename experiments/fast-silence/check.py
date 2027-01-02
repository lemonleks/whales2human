"""Second count of part 1, from the words of plan.md. Shares no code with fast.py and draws nothing: for every pair the chance that the two ends lie
together is added up over all moments at which each may end. Python 3.9 or later and numpy.

    python3 check.py"""
import csv
import gzip
from bisect import bisect_left
from collections import defaultdict
from datetime import datetime, timezone
from math import exp, log
from pathlib import Path
from statistics import median

import numpy as np

E = Path(__file__).resolve().parents[1]
rows = lambda p: list(csv.DictReader(gzip.open(p, "rt") if str(p).endswith("gz") else open(p)))
utc = lambda n: datetime.strptime(n, "%Y_%m%d_%H%M%S").replace(tzinfo=timezone.utc).timestamp()


def gulf():
    """six steps of T-5157 on the tables of T-2560. Gives blocks: group, [(begin, end, sine)], may a hunt end at t"""
    begin = defaultdict(list)
    for q in rows(E / "gulf-pace/inputs.csv"):
        d, n = q["file"].rsplit("/", 1)
        begin[d.split("_ngomexpam_")[1].split("/")[0]].append(utc(n[5:-5]))
    rise = {(q["file"][5:-5], round(float(q["end"]))): float(q["after"]) - float(q["before"]) for q in rows(E / "joint-silence/noise.csv")}
    for s, key in (("canyon2018", "shru_2018_canyon"), ("rest2018", "shru_2018_canyon"), ("canyon2019", "shru_2019_canyon"), ("slope2019", "shru_2019_slope")):
        W = {q["whale"]: q for q in rows(E / f"gulf-pace/whales-{s}.csv")}
        for q in W.values():
            q["first"], q["last"], q["sine"] = float(q["first"]), float(q["last"]), float(q["sine"])
        gone = {q["whale"] for q in rows(E / f"gulf-pace/steps-{s}.csv") if not float(q["unevenness"]) < .1}
        echo = set()
        for q in rows(E / f"gulf-pace/pairs-{s}.csv"):
            a, b = W[q["whale"]], W[q["other"]]
            if a["whale"] not in gone and b["whale"] not in gone and (float(q["repeats"]) > .2 or float(q["twin"]) > .25):
                la, lb = a["last"] - a["first"], b["last"] - b["first"]
                echo.add(a["whale"] if la < lb or la == lb and int(a["whale"]) > int(b["whale"]) else b["whale"])
        files = defaultdict(list)
        for w in W.values():
            if w["whale"] not in gone | echo:
                files[w["file"]].append(w)
        for f, T in sorted(files.items()):
            a = utc(f)
            end = min([t for t in begin[key] if t > a + 1] + [a + 13740])
            keep = [(w["first"], w["last"], w["sine"]) for w in T if w["first"] >= a + 60 and w["last"] <= end - 600
                    and not any(w["last"] < o["first"] <= w["last"] + 600 and abs(o["sine"] - w["sine"]) < .05 for o in T if o is not w)
                    and rise.get((f, round(w["last"] - a)), 0) < 3]
            yield datetime.fromtimestamp(a, timezone.utc).strftime("%Y%m%d"), sorted(keep), lambda t, e=end: t <= e - 600


def oregon():
    sound, noise = {}, defaultdict(dict)
    for l in gzip.open(E / "oregon-ends/tracks-moments.csv.gz", "rt"):
        d, a, v = l.rstrip("\n").split(",")
        if a == "ends":
            sound[d] = [float(q) for q in v.split()]
        else:
            for k, q in enumerate(v.split()):
                noise[d][float(a) + 10 * k] = float(np.float32(q))
    days = defaultdict(list)
    for q in rows(E / "oregon-ends/tracks.csv"):
        days[q["date"], q["stay"]].append((float(q["first"]), float(q["last"]), float(q["delay"])))
    for (d, stay), T in sorted(days.items()):
        t = sorted(noise[d])

        def may(y, e=sound[d], t=t, v=noise[d]):
            """not under 600 s before a gap, and no rise of the noise by 3 dB: three values from 120 s before the end, three from 60 s after it"""
            k = bisect_left(e, y)
            if k == len(e) or e[k] - y < 600:
                return False
            a, b = ([bisect_left(t, y + s + 5 + 10 * q) for q in range(3)] for s in (-120, 60))
            if max(b) >= len(t) or abs(t[b[0]] - (y + 65)) >= 30:
                return False
            return median(v[t[q]] for q in b) - median(v[t[q]] for q in a) < 3
        yield stay, sorted(T), may


def norway():
    R = [q for q in rows(E / "who-clicks/voices.csv.gz") if float(q["quality"]) >= 2 and float(q["voice"]) > 5.75 and float(q["share"]) < .3]
    by = defaultdict(list)
    for q in R:
        t = float(q["time"])
        by[int((t + 14400) // 86400) - 1, q["site"]].append((t, float(q["voice"]), float(q["way"])))
    for (n, _), T in sorted(by.items()):
        open_ = []
        for t, v, way in sorted(T):
            c = sorted((round(abs(median(x[1] for x in w[-9:]) - v), 6), k) for k, w in enumerate(open_) if t - w[-1][0] <= 2700)
            if not c or c[0][0] > .12:
                open_.append([(t, v, way)])
            elif open_[c[0][1]][-1][0] < t:
                open_[c[0][1]].append((t, v, way))
        V = [w for w in open_ if len(w) >= 4]
        at = lambda t: 60 * round((t - (n + 1) * 86400) / 60, 1)
        H = [(at(w[0][0]), at(w[-1][0]), median(x[1] for x in w)) for w in V]
        P, low = [], [-1e9] * len(V)
        for i in range(len(V)):
            for j in range(i + 1, len(V)):
                a, b = {at(x[0]): x[2] for x in V[i]}, {at(x[0]): x[2] for x in V[j]}
                both = sorted(a.keys() & b.keys())
                far = max((round(abs((a[k] - b[k] + 180) % 360 - 180), 6) for k in both), default=0)
                if both and round(abs(H[i][2] - H[j][2]), 6) >= .25 and max(H[i][1], H[j][1]) < 11700 and far >= 3:
                    P.append((i, j))
                    low[i], low[j] = max(low[i], both[0]), max(low[j], both[0])
        yield n, H, (lambda y: y < 11700), P, low


def expect(blocks, near, cell, least, apart, step):
    """pairs and near pairs as they are, and what the local chance gives, by group"""
    blocks = [b for b in blocks if len(b[1]) > 1]
    L = [log(y - x) for b in blocks for x, y, _ in b[1]]
    L = np.array(L)
    grid = np.linspace(L.min() - 1, L.max() + 1, 400)
    dens = np.array([np.exp(-.5 * ((g - L) / .25) ** 2).sum() for g in grid])
    f = lambda s: float(np.interp(log(s), grid, dens)) / s
    out = defaultdict(lambda: np.zeros(4))
    for b in blocks:
        g, T, may = b[:3]
        fixed, low = (b[3], b[4]) if len(b) > 3 else (None, None)
        N = range(len(T))
        pairs = fixed if fixed is not None else [(i, j) for i in N for j in N if i < j and abs(T[i][2] - T[j][2]) >= apart - 1e-9]
        seen = [(i, j) for i, j in pairs if fixed is not None or min(T[i][1], T[j][1]) - max(T[i][0], T[j][0]) >= 300]
        out[g][0] += len(seen)
        out[g][1] += sum(abs(T[i][1] - T[j][1]) <= near for i, j in seen)
        span = int(cell // step)
        can = []
        for i, (x, y, _) in enumerate(T):
            c = []
            for k in range(-span, span + 1):
                t = y + k * step
                w = f(t - x) if t - x >= least - 1e-6 and may(t) and (low is None or t >= low[i] - 1e-6) else 0.
                c.append((t, max(w, 1e-12) if k == 0 else w))
            can.append(c)
        for q in range(6):
            phi = q * cell / 6
            D = []
            for (x, y, _), c in zip(T, can):
                k = (y - phi) // cell
                d = [(t, w) for t, w in c if w > 0 and (t - phi) // cell == k]
                s = sum(w for _, w in d)
                D.append((np.array([t for t, _ in d]), np.array([w / s for _, w in d])))
            for i, j in pairs:
                (a, u), (b_, v) = D[i], D[j]
                w = np.outer(u, v)
                ok = np.ones(w.shape, bool) if fixed is not None else np.minimum(a[:, None], b_) - max(T[i][0], T[j][0]) >= 300
                out[g][2] += (w * ok).sum() / 6
                out[g][3] += (w * (ok & (abs(a[:, None] - b_) <= near))).sum() / 6
    return out


if __name__ == "__main__":
    for name, b, k in (("Gulf of Mexico", gulf(), (120, 900, 480, .08, 15)), ("off Oregon", oregon(), (120, 900, 480, .06, 15)), ("off Norway", norway(), (600, 1800, 180, .25, 60))):
        o = expect(list(b), *k)
        t = sum(o.values())
        print(f"{name}: near ends {t[1]:.0f} of {t[0]:.0f} pairs, {t[0] * t[3] / t[2]:.2f} expected, {100 * (t[1] / t[0] - t[3] / t[2]):+.2f} in 100, {sum(v[0] > 0 for v in o.values())} groups")
