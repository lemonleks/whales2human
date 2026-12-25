"""Rebuild the panels from the pinned archives. No persistent cache."""
import math
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

EXP = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(EXP / d) for d in ("hunt-clock", "dive-memory-again", ".")]
import runs
import s06_depth_carryover as original
from s06_carryover_audit import release_times, repair
from dive_memory_again import ranks, score, series
from tags import load

REVISED = {"sw15_078c": 36146, "sw16_115b": 3196, "sw16_134a": 13469, "sw14_119a": 33419}


def pressure(root):
    panels = {s: {} for s in ("raw", "mended", "P", "release2")}
    release = release_times()
    for name in sorted(original.EXPECTED):
        tag = name[:9]
        mat = loadmat(root / "S06" / name, variable_names=["p", "fs"])
        p, hz = mat["p"].ravel().astype(float), mat["fs"].item()
        m = repair(p, hz)
        for mode, out in panels.items():
            stop = REVISED.get(tag, release[tag]) if mode == "release2" else release[tag]
            x = {"raw": p, "mended": m}.get(mode, m[:math.ceil(hz * stop)])
            z = median_filter(x, size=5, mode="nearest")
            z[:2] = z[-2:] = np.nan
            edges = np.flatnonzero(np.diff(np.r_[False, z <= 10, False])).reshape(-1, 2)
            bounds = edges[np.diff(edges).ravel() >= math.ceil(5 * hz)]
            rows = []
            for (a, start), (end, b) in zip(bounds, bounds[1:]):
                if not np.isfinite(x[a:b]).all():
                    continue
                v = z[start:end]
                if v.max() >= 200:
                    rows.append((int(start), int(end), v.max(), np.median(v[v >= .8 * v.max()])))
            if [r[2] for r in rows] != original.episodes(x, hz):
                raise ValueError("episode mismatch", mode, tag)
            out[tag] = (hz, rows)
    return panels


def gulf(root):
    with TemporaryDirectory() as d:
        (Path(d) / "accessory.csv.zip").symlink_to((root / "GULF/accessory.csv.zip").resolve())
        data = load(d)
    records, pauses = {}, []
    for tag, (t, z) in data.items():
        edges = np.flatnonzero(np.diff(np.r_[False, z >= 10, False])).reshape(-1, 2)
        dives = []
        for a, b in edges:
            if a > 60 and b < len(z) and z[a:b].max() >= 200:
                peak = z[a:b].max()
                dives.append([t[a], t[b-1]+1, np.median(z[a:b][z[a:b] >= .8*peak]), peak])
        n = 10 * max(0, (len(dives)-1)//10)
        print("G", tag, "complete, used", len(dives), n)
        if n:
            old = series(t, z)
            rows = np.array(dives[1:n+1])
            np.testing.assert_array_equal(rows[:, 2], old["depth"].ravel())
            pauses.append(old["pause"])
            gaps = t[:-1][np.diff(t) > 1.5]
            if gaps.size:
                print("G clock gaps", tag, len(gaps), "earliest minus retained end", gaps.min()-rows[-1, 1])
            records[tag] = rows, np.diff(np.array(dives[:n])[:, :2], axis=1).ravel()
    rng = np.random.default_rng(20261222)
    score(pauses, rng)
    for (tag, (rows, prior)), pause in zip(records.items(), pauses, strict=True):
        z = ranks(rows[:, 2].reshape(-1, 10), rng)
        r = np.rint(z.ravel()*np.sqrt(33)).astype(int)
        records[tag] = np.column_stack((rows, r, pause.ravel(), prior)).tolist()
    return records


def prepare(root):
    if not __debug__:
        raise RuntimeError("reader hash checks require assertions")
    raw, singles = runs.load(root)
    kept = runs.rosters(raw, singles)[0]
    clicks = {t: [(h.start, h.end, h.all, h.linear) for h in v] for t, v in kept.items()}
    if not all(np.isfinite(x).all() for x in clicks.values()):
        raise ValueError("incomplete click spans")
    print("C tags, spans", len(clicks), sum(map(len, clicks.values())))
    return clicks, pressure(root), gulf(root)


def match(pressure_rows, clicks):
    for tag, (hz, rows) in pressure_rows.items():
        c = clicks.get(tag + ("d" if tag == "sw16_134a" else ""))
        if not c or len(rows) < 5:
            continue
        x = np.array(rows[1:])[:, None, :2] / hz
        y = np.array(c)[None, :, :2]
        low, high = np.minimum(x, y), np.maximum(x, y)
        iou = np.maximum(0, low[..., 1]-high[..., 0]) / (high[..., 1]-low[..., 0])
        ok = iou >= .5
        for axis in [0, 1]:
            top = iou == iou.max(axis=axis, keepdims=True)
            ok &= top & (top.sum(axis=axis, keepdims=True) == 1)
        print("overlap", tag, len(rows)-1, len(c), np.argwhere(ok).tolist(),
              "edges", (ok[1:, 1:] & ok[:-1, :-1]).sum())
