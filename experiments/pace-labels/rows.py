"""Reconstruct the T-4429 comparison and the two conditional pace panels."""
from collections import Counter
import csv
from datetime import datetime
import gzip
import hashlib
from pathlib import Path
from typing import NamedTuple

import numpy as np

HERE = Path(__file__).resolve().parent
W = HERE.parent / "whale-minutes"
GULF = {"2022", "2023", "2024", "AE22023-705"}
EPOCH = datetime(2017, 1, 1)


def verify(root=W, pins=HERE / "inputs.sha256"):
    paths = []
    for line in pins.read_text().splitlines():
        want, name = line.split()
        with (root / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != want:
                raise ValueError("checksum mismatch: " + name)
        paths.append(name)
    return paths


def read(path):
    with (gzip.open(W / path, "rt") if path.endswith(".gz") else (W / path).open()) as f:
        yield from csv.DictReader(f)


def steady(r):
    return float(r["steady"] or 0) >= 60 and 0.5 <= float(r["uneven"] or 0) < 10


class Track(NamedTuple):
    index: int
    time: int
    pace: float
    pulse: float
    bearing: float
    loud: float
    noise: float
    sperm: bool
    double: bool
    half1: bool
    half2: bool


def load():
    paths = verify()
    days = {(r["recorder"], r["day"]): r["kind"] for r in read("days.csv")}
    halves = {(r["recorder"], r["recording"], r["whale"], r["half"])
              for r in read("halved.csv.gz") if r["found"] == "yes" and steady(r)}
    panels, counts = [{}, {}], [Counter(), Counter()]
    for path in sorted(f for f in paths if f.startswith("whales/")):
        key = Path(path).name[:-7]
        group = int(key in GULF)
        stats = counts[group]
        files = {r["recording"]: r for r in read(path.replace("whales/", "recordings/"))}
        data = []
        for j, r in enumerate(read(path)):
            stats["all"] += 1
            stamp = r["recording"]
            f, day = files[stamp], days.get((key, stamp[:8]), "")
            if day == "other":
                stats["other day"] += 1
            elif float(f["fit"] or 0) < 70:
                stats["fit"] += 1
            elif not steady(r) or not r["interval"]:
                stats["pace"] += 1
            else:
                time = int((datetime.strptime(stamp, "%Y%m%dT%H%M%SZ") - EPOCH).total_seconds())
                interval = float(r["interval"])
                double = (key in {"VAC2018-510", "VAC2019-510"} and interval >= 1.4
                          and float(r["low"] or 0) >= 0.9)
                half = [interval > 0.66 or (key, stamp, r["whale"], h) in halves for h in "12"]
                data.append(Track(j, time, np.log(interval), float(r["pulses"] or "nan"),
                                  float(r["bearing"]), float(r["loud"] or "nan"),
                                  float(f["noise"] or "nan"), day == "sperm", double, *half))
        if data:
            panels[group][key] = data
    return panels, counts


def match(lag, gap, turn, shift=0):
    early = (lag > 720+shift) & (lag < 5400+shift) & np.isfinite(gap)
    distance = np.round(np.abs(gap), 6)
    own = early & (distance < 0.1) & (np.abs((turn+180) % 360 - 180) <= 10)
    far = early & (distance > 0.3)
    return own, far, early & ~own


def masked(time, values, far, pool):
    # The expected total if each file contributes the same number of tracks
    # but all subsets of that size among its non-own tracks are equally likely.
    files, counts = np.unique(time[far], return_counts=True)
    total, possible = 0., False
    for f, n in zip(files, counts):
        eligible = pool & (time == f)
        total += n * values[eligible].mean()
        possible |= int(eligible.sum()) > n
    return total / counts.sum(), bool(possible)


class Case(NamedTuple):
    key: str
    index: int
    day: int
    target: float
    own: float
    far: float
    mask: float
    switch: bool
    older: float


def prepare(panel, screen="", center=False):
    cases, counts = [], Counter()
    for key, tracks in panel.items():
        if screen == "no Blake" and key.startswith("BLE"):
            continue
        if screen == "equipment" and (key.startswith("VAC") or key in ("BLE2018-384", "HAT2019-378")):
            continue
        keep = {"sperm": lambda r: r.sperm, "loud": lambda r: r.loud >= 20,
                "half1": lambda r: r.half1, "half2": lambda r: r.half2,
                "double": lambda r: not r.double}.get(screen, lambda r: True)
        rows = [r for r in tracks if keep(r)]
        if not rows:
            continue
        t, y, p, b, noise = [np.array([getattr(r, k) for r in rows])
                              for k in ("time", "pace", "pulse", "bearing", "noise")]
        if center:
            y = y - np.array([y[np.abs(t-s) < 648000].mean() for s in t])
        counts["kept"] += len(rows)
        counts["no pulse"] += int(np.isnan(p).sum())
        for i in np.flatnonzero(np.isfinite(p)):
            lag = t[i] - t
            if screen == "noise":
                lag = np.where(np.abs(noise-noise[i]) <= 3, lag, 0)
            gap, turn = p-p[i], b-b[i]
            own, far, pool = match(lag, gap, turn)
            if not own.any() or not far.any():
                counts["own only" if own.any() else "far only" if far.any() else "neither"] += 1
                continue
            m, switch = masked(t, y, far, pool)
            old, distant, available = match(lag, gap, turn, 4680)
            earlier = np.nan
            if old.any() and distant.any():
                earlier = y[distant].mean() - masked(t, y, distant, available)[0]
            cases.append(Case(key, rows[i].index, int(t[i]//86400), y[i],
                              y[own].mean(), y[far].mean(), m, switch, earlier))
    return cases, counts


def reproduce(panel):
    cases, _ = prepare(panel, center=True)
    nweek = len({(r.key, r.day//7) for r in cases})
    print("Retrospective ADEON targets and recorder-weeks", len(cases), nweek)
    assert (len(cases), nweek) == (501, 61)
    for term in ("far", "mask"):
        x = [[r.own, getattr(r, term)] for r in cases]
        b = np.linalg.lstsq(x, [r.target for r in cases], rcond=None)[0]
        print("T-4429 slopes own and", term, *(f"{v:.6f}" for v in b))
        if term == "far":
            assert [f"{v:.2f}" for v in b] == ["0.51", "0.17"]
