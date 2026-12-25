"""Steps 5-8 of the plan: directions, trains, pairs and drifts.

    python trains.py CLICK_DIR GEOMETRY.json TRAINS.npz --recorder AMAR705 [--db 14] [--gate 4]

Prints counts only. No product of two drifts is formed here.
"""
import argparse, csv, json, math, pathlib, re
from datetime import datetime, timezone
import numpy as np
import geometry as G

GATE, OPEN, LAST = 4.0, 20.0, 15          # degrees, s, clicks
SPAN, CLICKS, LOW, HIGH, STEADY = 120.0, 100, 0.35, 2.0, 0.5        # the plan had 180 s and 150 clicks, see notes.md
ONCE = 0.2                                # s; a whale clicks at most once in this time; 0 = off as in the plan, see notes.md
CENTROID = 4600.0                         # Hz, only for 16 kHz sound
TOGETHER, APART, BLOCK, PER_BLOCK, BLOCKS, CLIP = 120.0, 12.0, 30.0, 8, 4, 3.0

PLANNED = dict(apart=0.0, span=180.0, clicks=150)      # the constants as first written in the plan


def start_of(name):
    s = datetime.strptime(name.split(".")[1], "%Y%m%dT%H%M%S").replace(tzinfo=timezone.utc)
    return s.timestamp()


def join(t, u, gate=GATE):
    """Give every click a train number. t sorted, u unit directions."""
    label = np.full(len(t), -1)
    near = math.cos(math.radians(gate))
    middle, last, recent, ids, n = np.zeros((0, 3)), np.zeros(0), [], [], 0
    for k in range(len(t)):
        alive = t[k] - last < OPEN
        if not alive.all():
            middle, last = middle[alive], last[alive]
            recent = [r for r, a in zip(recent, alive) if a]; ids = [r for r, a in zip(ids, alive) if a]
        if len(ids):
            c = middle @ u[k]; j = int(c.argmax())
        if len(ids) and c[j] > near:
            r = recent[j]; r.append(u[k]); del r[:-LAST]
            m = np.sort(np.array(r), 0); h = len(r)
            m = (m[h // 2] + m[(h - 1) // 2]) / 2
            middle[j] = m / math.sqrt(m @ m); last[j] = t[k]; label[k] = ids[j]
        else:
            middle = np.vstack([middle, u[k]]); last = np.append(last, t[k]); recent.append([u[k]]); ids.append(n)
            label[k] = n; n += 1
    return label


def rhythm(t):
    """Median interval, share of intervals within 20% of the one before."""
    gap = np.diff(t)
    if len(gap) < 2:
        return float("nan"), 0.0
    return float(np.median(gap)), float(np.mean(np.abs(gap[1:] - gap[:-1]) <= 0.2 * gap[:-1]))


def once(t, db, apart):
    """Keep the loudest click and drop the others within `apart` seconds of it, then the next loudest, and so on."""
    keep, done = np.ones(len(t), bool), np.zeros(len(t), bool)
    for q in np.argsort(-db, kind="stable"):
        if not done[q]:
            a, b = np.searchsorted(t, [t[q] - apart, t[q] + apart])
            keep[a:b] = False; done[a:b] = True; keep[q] = True
    return keep


def trains_of(z, A, fs, db=14.0, gate=GATE, centroid=CENTROID, count=None, apart=None, span=None, clicks=None):
    """All kept trains of one recording: list of dicts with t, azimuth (degrees, unwrapped), elevation ..."""
    ok = G.good(z, db)
    v = z["d"][ok] @ A.T; size = np.linalg.norm(v, axis=1)
    flat = np.abs(size - 1) < 0.10               # not a flat wavefront from one source: dropped
    apart, span, clicks = ONCE if apart is None else apart, span or SPAN, clicks or CLICKS
    t, u, hz, loud = z["t"][ok][flat], v[flat] / size[flat, None], z["centroid"][ok][flat], z["db"][ok][flat]
    label = join(t, u, gate); kept = []
    names, sizes = np.unique(label, return_counts=True)
    c = count if count is not None else {}
    c["clicks"] = c.get("clicks", 0) + int(ok.sum()); c["flat"] = c.get("flat", 0) + len(t)
    for k in names[sizes >= clicks]:
        i = np.flatnonzero(label == k)
        if apart > 0:
            i = i[once(t[i], loud[i], apart)]
        ti = t[i]
        if len(ti) < clicks or ti[-1] - ti[0] < span:
            continue
        c["long"] = c.get("long", 0) + 1
        gap, steady = rhythm(ti)
        if not LOW <= gap <= HIGH:
            c["interval"] = c.get("interval", 0) + 1; continue
        if steady < STEADY:
            c["uneven"] = c.get("uneven", 0) + 1; continue
        hertz = float(np.median(hz[i]))
        if fs == 16000 and hertz >= centroid:
            c["dolphin"] = c.get("dolphin", 0) + 1; continue
        az = np.degrees(np.unwrap(np.arctan2(u[i, 1], u[i, 0])))
        kept.append(dict(t=ti, az=az, el=float(np.degrees(np.median(np.arcsin(np.clip(u[i, 2], -1, 1))))),
                         gap=gap, steady=steady, hz=hertz))
    c["kept"] = c.get("kept", 0) + len(kept)
    return kept


def drift(t, az, begin, end, block=BLOCK):
    """Slope (degrees/s) of block means and its standard error; None where the plan's minimum is missed."""
    n = int(math.floor((end - begin) / block + 1e-9))
    if n < BLOCKS:
        return None
    a, b = np.searchsorted(t, [begin, begin + n * block])
    k = np.minimum(((t[a:b] - begin) / block).astype(int), n - 1)
    many = np.bincount(k, minlength=n); use = many >= PER_BLOCK
    if use.sum() < BLOCKS:
        return None
    x = np.flatnonzero(use) * block
    y = (np.bincount(k, az[a:b], n)[use]) / many[use]
    x = x - x.mean(); sxx = x @ x
    slope = float(x @ (y - y.mean()) / sxx)
    rest = y - y.mean() - slope * x
    se = math.sqrt(float(rest @ rest) / (len(x) - 2) / sxx)
    return (slope, se) if np.isfinite(slope) and np.isfinite(se) and se > 0 else None


def wrap(a):
    return (np.asarray(a) + 180.0) % 360.0 - 180.0


def at(train, when):
    return float(np.interp(when, train["t"], train["az"]))


def collect(tables, A, only=None, **how):
    """Trains of all recordings, as one flat list, with name, start and station-day."""
    out, count = [], {}
    for name in sorted(tables):
        if only is not None and name.split(".")[1][:8] not in only:
            continue
        z = tables[name]
        for tr in trains_of(z, A, int(z["fs"]), count=count, **how):
            tr.update(name=name, start=start_of(name), day=name.split(".")[0] + "." + name.split(".")[1][:8],
                      recorder=name.split(".")[0]); out.append(tr)
    return out, count


def pairs_of(trains, apart=APART, block=BLOCK):
    """Step 7 and 8. Rows: i, j, cosine, slope_i, se_i, slope_j, se_j, begin, end."""
    rows, skipped, by = [], 0, {}
    for k, tr in enumerate(trains):
        by.setdefault(tr["name"], []).append(k)
    for members in by.values():
        for p, i in enumerate(members):
            for j in members[p + 1:]:
                a, b = trains[i], trains[j]
                lo, hi = max(a["t"][0], b["t"][0]), min(a["t"][-1], b["t"][-1])
                if hi - lo < TOGETHER:
                    continue
                gap = float(wrap(at(a, (lo + hi) / 2) - at(b, (lo + hi) / 2)))
                if abs(gap) < apart:
                    continue
                da, db = drift(a["t"], a["az"], lo, hi, block), drift(b["t"], b["az"], lo, hi, block)
                if da is None or db is None:
                    skipped += 1; continue
                rows.append((i, j, math.cos(math.radians(gap)), *da, *db, lo, hi))
    return np.array(rows).reshape(-1, 9), skipped


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("clicks"); p.add_argument("geometry"); p.add_argument("--recorder", required=True)
    p.add_argument("--db", type=float, default=14.0); p.add_argument("--gate", type=float, default=GATE)
    p.add_argument("--as-planned", action="store_true", help="180 s, 150 clicks, no joining of double detections")
    p.add_argument("--empty", help="write the names of recordings without a train here")
    a = p.parse_args(); how = PLANNED if a.as_planned else {}
    tables = G.read(a.clicks, a.recorder)
    A = np.array(json.loads(pathlib.Path(a.geometry).read_text())["A"])
    tr, count = collect(tables, A, db=a.db, gate=a.gate, **how)
    rows, skipped = pairs_of(tr)
    print("recordings", len(tables), count)
    print("recordings with a train", len({x["name"] for x in tr}), "station-days with a train", len({x["day"] for x in tr}))
    print("pairs", len(rows), "skipped for missing blocks or error", skipped,
          "recordings", len({tr[int(i)]["name"] for i in rows[:, 0]}), "station-days", len({tr[int(i)]["day"] for i in rows[:, 0]}))
    print("same side", int((rows[:, 2] > 0.5).sum()), "opposite", int((rows[:, 2] < -0.5).sum()))
    size = np.abs(np.r_[rows[:, 3], rows[:, 5]]) * 60
    print("median absolute drift, degrees per minute", round(float(np.median(size)), 3),
          "median error", round(float(np.median(np.r_[rows[:, 4], rows[:, 6]])) * 60, 3))
    print("elevation of trains, 5/50/95%", np.round(np.percentile([x["el"] for x in tr], [5, 50, 95]), 1))
    if a.empty:
        none = sorted(set(tables) - {x["name"] for x in tr})
        pathlib.Path(a.empty).write_text("".join(n + "\n" for n in none) or "# none: every recording has a train\n"); print(len(none), "recordings without a train")
