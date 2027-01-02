#!/usr/bin/env python3
"""Independent direct reconstruction of the T-2042 paired contrast."""
from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np
from scipy.io import loadmat


MONTH = {"מרץ": "03", "מאי": "05"}
SUSPECT = {"sw106b", "sw114b", "sw119b"}
LAGS = range(12, 121, 6)


def sha(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def canonical_date(s):
    d, m, y = s.strip().split("-")
    m = MONTH.get(m, m.zfill(2))
    return datetime.strptime(f"{y}-{m}-{d.zfill(2)}", "%Y-%m-%d").date().isoformat()


def rows(path):
    by_tag = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            try:
                tag = r["Tag"].strip().lower()
                t = float(r["TsTo"])
                if not math.isfinite(t) or float(r["nClicks"]) < 2:
                    continue
                row = (canonical_date(r["Date"]), tag, t, line, r.get("REC", ""), r["TsTo"])
                by_tag[tag].append(row)
            except (ValueError, KeyError):
                continue
    for tag in by_tag:
        keep = {}
        for r in by_tag[tag]:
            keep.setdefault((r[4], r[5]), r)
        by_tag[tag] = list(keep.values())
    return by_tag


def q_from_euler(y, p, r):
    # Quaternion (x,y,z,w) for Rz(yaw) Ry(-pitch) Rx(roll).
    cy, sy = math.cos(y / 2), math.sin(y / 2)
    cp, sp = math.cos(-p / 2), math.sin(-p / 2)
    cr, sr = math.cos(r / 2), math.sin(r / 2)
    return np.array([sr * cp * cy - cr * sp * sy,
                     cr * sp * cy + sr * cp * sy,
                     cr * cp * sy - sr * sp * cy,
                     cr * cp * cy + sr * sp * sy])


def read_profile(path):
    d = loadmat(path, squeeze_me=True, variable_names=["p", "head", "pitch", "roll", "fs"])
    fs = float(d["fs"])
    if fs != 10:
        return fs, None
    p = np.asarray(d["p"], float).reshape(-1)
    ang = np.column_stack([np.asarray(d[k], float).reshape(-1) for k in ("head", "pitch", "roll")])
    n = min(len(p), len(ang))
    p, ang = p[:n], ang[:n]
    ok = np.isfinite(p) & np.isfinite(ang).all(axis=1)
    q = np.zeros((n, 4))
    for j in range(n):
        if ok[j]:
            q[j] = q_from_euler(*ang[j])
    ad = np.full(n - 1, np.nan)
    pd = np.full(n - 1, np.nan)
    for j in range(n - 1):
        if ok[j] and ok[j + 1]:
            ad[j] = math.degrees(2 * math.acos(min(1.0, abs(float(np.dot(q[j], q[j + 1]))))))
            pd[j] = abs(p[j + 1] - p[j])
    inside = np.arange(n - 1)
    inside = inside[(inside >= 600) & (inside < n - 601)]
    def threshold(a):
        z = a[inside]
        z = z[np.isfinite(z)]
        m = float(np.median(z))
        return m + 6 * 1.4826 * float(np.median(np.abs(z - m)))
    ac, pc = threshold(ad), threshold(pd)
    ao, po = ad > ac, pd > pc
    ao[~np.isfinite(ad)] = False
    po[~np.isfinite(pd)] = False
    joint = np.zeros(n - 1, bool)
    for j in range(n - 1):
        if ao[j] and any(po[k] for k in (j - 1, j, j + 1) if 0 <= k < n - 1):
            joint[j] = True
    return fs, {"p": p, "a": ang, "ok": ok, "ad": ad, "pd": pd,
                "ao": ao, "po": po, "joint": joint, "n": n, "ath": ac, "pth": pc}


def outcome(x, i):
    if i < 20 or i + 10 >= x["n"]:
        return None
    if not x["ok"][i - 20:i + 11].all():
        return None
    return (int(x["joint"][i:i + 10].any()), int(x["ao"][i:i + 10].any()), int(x["po"][i:i + 10].any()))


def diffpitch(x, y):
    return abs((x - y + math.pi) % (2 * math.pi) - math.pi)


def controls(x, i, starts):
    selected = []
    for lag in LAGS:
        j = i - lag * 10
        if j < 600 or j + 10 >= x["n"] - 600 or any(abs(j - k) <= 40 for k in starts):
            continue
        if outcome(x, j) is None:
            continue
        pi = (x["p"][i], x["a"][i, 1], np.nansum(x["ad"][i - 20:i]), (x["p"][i] - x["p"][i - 20]) / 2)
        pj = (x["p"][j], x["a"][j, 1], np.nansum(x["ad"][j - 20:j]), (x["p"][j] - x["p"][j - 20]) / 2)
        d = abs(pi[0] - pj[0]) / 10 + diffpitch(pi[1], pj[1]) / math.radians(15) + abs(pi[2] - pj[2]) / 5 + abs(pi[3] - pj[3])
        selected.append((round(float(d), 8), lag, j))
    selected.sort(key=lambda z: (z[0], z[1], z[2]))
    return selected[:4] if len(selected) >= 4 else None


def summarize(records, omit=frozenset(), shift=0.0):
    by_tag = defaultdict(list)
    for r in records:
        if r["tag"] in omit:
            continue
        pair = r["outcomes"][str(shift)]
        ey, cy = pair
        if ey is not None and cy is not None:
            by_tag[(r["date"], r["tag"])].append(ey[0] - sum(x[0] for x in cy) / 4)
    by_date = defaultdict(list)
    for (date, tag), vals in by_tag.items():
        by_date[date].append(float(np.mean(vals)))
    scores = {d: float(np.mean(v)) for d, v in sorted(by_date.items())}
    return float(np.mean(list(scores.values()))) if scores else math.nan, scores


def main(root):
    source = root / "S19A" / "retagged.csv"
    if sha(source) != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
        raise ValueError("S19A digest mismatch")
    pins = {}
    for line in (Path(__file__).resolve().parent / "inputs.sha256").read_text().splitlines():
        bits = line.split()
        if len(bits) == 2 and bits[1].startswith("S06/"):
            pins[bits[1][4:]] = bits[0]
    annotations = rows(source)
    records, inventory = [], {}
    for path in sorted((root / "S06").glob("*.mat")):
        if path.name not in pins or sha(path) != pins[path.name]:
            raise ValueError(f"unverified S06 input: {path.name}")
        m = re.match(r"sw\d+_(\w+)prh\d+\.mat", path.name)
        tag = "sw" + m.group(1)
        fs, x = read_profile(path)
        if fs != 10 or tag == "sw133a" or tag not in annotations:
            inventory[tag] = {"file": path.name, "fs": fs, "primary": False}
            continue
        items = annotations[tag]
        times = sorted(set(math.floor(r[2] * fs) for r in items))
        inventory[tag] = {"file": path.name, "fs": fs, "primary": True, "date_groups": sorted({r[0] for r in items})}
        for date, _, ts, line, rec, rawts in items:
            i = math.floor(ts * fs)
            if i < 600 or i + 10 >= x["n"] - 600 or outcome(x, i) is None:
                continue
            cs = controls(x, i, times)
            if cs is None:
                continue
            outcomes = {}
            for shift in (0.0, -.5, -.1, .1, .5):
                delta = int(round(shift * fs))
                ey = outcome(x, i + delta)
                cy = [outcome(x, z[2] + delta) for z in cs]
                outcomes[str(shift)] = (ey, cy) if ey is not None and all(z is not None for z in cy) else (None, None)
            if outcomes["0.0"] == (None, None):
                continue
            records.append({"date": date, "tag": tag, "line": line, "i": i,
                            "ctrl": [z[2] for z in cs], "outcomes": outcomes})
    contrast, dates = summarize(records)
    omit = {d: summarize([r for r in records if r["date"] != d])[0] for d in dates} if len(dates) > 1 else {}
    shifts = {str(s): summarize(records, shift=s)[0] for s in (-.5, -.1, .1, .5)}
    clean = summarize(records, omit=SUSPECT)[0]
    print(json.dumps({"eligible_events": len(records), "date_count": len(dates), "contrast": contrast,
                      "dates": dates, "leave_one_date_out": omit, "timing_perturbations": shifts,
                      "without_suspects": clean, "profile_inventory": inventory,
                      "locators": [{"date": r["date"], "tag": r["tag"], "line": r["line"], "sample": r["i"], "control_samples": r["ctrl"]} for r in records]}, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python3 -I experiments/angular_jump_pressure_check.py DATA")
    main(Path(sys.argv[1]))
