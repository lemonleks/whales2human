"""A second count of the main table, written from plan.md with its own reader and plain loops. Shares no code with limit.py except tools/s06.py.

  python check.py CODAS.csv DIR..."""
import csv
import glob
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import s06  # noqa: E402

ON = {r["tag"]: int(r["on_whale_s"]) for r in csv.DictReader(open(Path(__file__).resolve().parents[1] / "behaviour-labels/deployments.csv"))}


def seconds(file):
    m = s06.loadmat(file, variable_names=["p", "pitch", "head", "fs", "Aw", "A"])
    fs = float(m["fs"].ravel()[0])
    p, pi, he = (np.nan_to_num(m[k].ravel().astype(float)) for k in ("p", "pitch", "head"))
    A = np.nan_to_num(np.asarray(m["Aw"] if "Aw" in m else m["A"], float))
    if np.median(np.sqrt((A ** 2).sum(1))) > 5:
        A /= 9.81
    w, n = int(10 * fs) // 2, int(len(p) / fs)
    kernel = np.ones(2 * w + 1)
    count = np.convolve(np.ones(len(A)), kernel, "same")
    dyn = sum(abs(A[:, k] - np.convolve(A[:, k], kernel, "same") / count) for k in range(3))
    v = [np.cos(pi) * np.cos(he), np.cos(pi) * np.sin(he), np.sin(pi)]
    cut = [math.ceil(s * fs - 1e-9) for s in range(n + 1)]
    mean = lambda x: np.array([x[cut[s]:cut[s + 1]].mean() for s in range(n)])
    x = np.array([mean(k) for k in v]).T
    return mean(p), x / np.linalg.norm(x, axis=1)[:, None], mean(dyn)


def band(x, limits):
    return sum(x >= k for k in limits)


def last_before(flag):
    out, last = [], None
    for s, f in enumerate(flag):
        last = s if f else last
        out.append(10 ** 6 if last is None else s - last)
    return out


def moments(p, x, e, start):
    """for each act a list of (second, kind, does it start here)"""
    n = len(p)
    out = {}
    still = [s >= 10 and p[s] <= 10 and p[s] - p[s - 10] < 1 for s in range(n)]
    begin, s = set(), 0
    top, last = False, None
    for s in range(n):
        if still[s]:
            last = s
        if p[s] <= 10:
            top = True
        elif p[s] >= 50:
            if top and last is not None:
                begin.add(last)
            top, last = False, None
    ago = last_before(p >= 50)
    out["goes down"] = [(s, (p[s] > 2, band(ago[s], (300, 900))), s in begin) for s in range(start + 10, n) if still[s]]
    begin, last = set(), None
    for s in range(n):
        if p[s] >= 100 and s + 60 < n and p[s] - p[s + 60] < 30:
            last = s
        if p[s] <= 10 and last is not None:
            begin.add(last)
            last = None
    ago = last_before(p <= 10)
    out["comes up"] = [(s, (p[s] >= 400, p[s] - p[s - 60] >= 30, band(ago[s], (600, 1500, 2400))), s in begin)
                       for s in range(max(start + 10, 60), n) if p[s] >= 100 and p[s - 60] - p[s] < 30]
    good = range(start + 10, n - 40)
    where = [band(p[s], (2, 10, 100, 400)) for s in range(n)]
    for act, y in (("turns sharply", {s: math.acos(max(-1, min(1, float(x[s] @ x[s + 10])))) for s in good}),
                   ("swims harder", {s: float(np.mean(e[s:s + 10])) for s in good})):
        lim = {}
        for k in range(5):
            v = [y[s] for s in good if where[s] == k]
            lim[k] = np.percentile(v, 95) if len(v) > 200 else math.inf
        high = {s for s in good if y[s] > lim[where[s]]}
        out[act] = [(s, (where[s], band(p[s] - p[s - 10], (-10, -3, 3, 10))), s in high)
                    for s in good if not any(s - k in high for k in range(1, 11))]
    return out


def main():
    codas, folders = sys.argv[1], sys.argv[2:]
    month = {"מרץ": "03", "מאי": "05"}
    tags = {}
    for r in csv.DictReader(open(codas, encoding="utf-8")):
        if r["Focal"] == "":
            continue
        d, m, y = r["Date"].split("-")
        t = tags.setdefault(f"sw{y[2:]}_{r['Tag'][2:]}", (f"{y}-{month.get(m, m)}-{d}", []))
        gaps = tuple(float(r[f"ICI{k}"] or 0) for k in range(1, int(float(r["nClicks"]))) if k <= 39)
        t[1].append((float(r["TsTo"]), float(r["Duration"] or 0), float(r["Focal"]), gaps))
    rows = {}
    for tag, (date, list_) in sorted(tags.items()):
        file = [f for d in folders for f in glob.glob(f"{d}/{tag}prh1*.mat")]
        p, x, e = seconds(file[0])
        start, n = ON[tag], len(p)
        ends = [int(a + b) for a, b, own, _ in list_ if not own and start <= a + b < n]
        lone = []
        for other, (day, theirs) in tags.items():
            if other == tag or day != date:
                continue
            pairs = [(a[0], a[0] - b[0]) for a in theirs for b in list_ if len(a[3]) == len(b[3]) >= 3
                     and all(abs(g - h) < .002 for g, h in zip(a[3], b[3]))]
            if len(pairs) < 4:
                continue
            mid = np.median([q[1] for q in pairs])
            pairs = [q for q in pairs if abs(q[1] - mid) < 15]
            for a in theirs:
                if a[2]:
                    here = a[0] - np.median([q[1] for q in sorted(pairs, key=lambda q: abs(q[0] - a[0]))[:5]])
                    if start <= here < n and not any(abs(b[0] - here) < 3 for b in list_):
                        lone.append(int(here + a[1]))
        for act, m in moments(p, x, e, start).items():
            w = 120 if act in ("goes down", "comes up") else 30
            hot, drop, near = set(), set(), set()
            for c in ends:
                hot.update(range(c + 1, c + 1 + w))
                near.update(range(c + 1 - 5 * w, c + 1 + 5 * w))
            for c in lone:
                drop.update(range(c + 1, c + 1 + w))
            for s, kind, starts in m:
                if s in hot or s not in drop:
                    for way in ("day", "spell"):
                        if way == "day" or s in hot or s in near:
                            q = rows.setdefault((act, way), {}).setdefault((date, tag, kind), [0, 0, 0, 0])
                            q[0 if s in hot else 1] += 1
                            q[2 if s in hot else 3] += starts
    for (act, way), k in rows.items():
        q = [v for v in k.values() if v[0] and v[1]]
        seen, exp = sum(v[2] for v in q), sum((v[2] + v[3]) * v[0] / (v[0] + v[1]) for v in q)
        lo, hi = 1e-4, 1e4
        for _ in range(100):
            mid = math.sqrt(lo * hi)
            if sum((v[2] + v[3]) * mid * v[0] / (mid * v[0] + v[1]) for v in q) < seen:
                lo = mid
            else:
                hi = mid
        print(f"{act}, {way}: {sum(v[0] for v in q)} s after calls, {sum(v[1] for v in q)} s like them, {seen} seen, {exp:.2f} expected, ratio {mid:.3f}")


if __name__ == "__main__":
    main()
