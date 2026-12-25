"""Read the whaling logs and list pairs of ship-days that lie close together in place.

A row of the pair table: index ship-day a, other ship-day b (another ship), days from a to b,
north-south band. No sighting is used here to choose a pair.
"""
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import date

import numpy as np

SHA = {
    "log": "11a186efd72cc9d6dc2313c3e40c593ff0d5c0e0d86a57443567a8c62609676e",
}
LOG = "AmericanOffshoreWhalingLogbookData/aowl/AmericanOffshoreWhalingLogbookData/aowl_20250916.txt"
MAURY = "MauryLogbookData/maury_download_20180104.txt"
COML = "CoMLLogbookData/coml_locations_download_20180104.txt"
SPOKEN = "CoMLLogbookData/coml_spoken_download_20180104.txt"

OTHER = {"Finback", "Humpback", "Pilot", "Blackfish", "Grampus", "Killer", "Blue", "Gray", "Right",
         "Bowhead", "Dolphin", "Porpoise"}
EAST_WEST = 150.0                      # km, the loose window: longitude was poorly known
BANDS = (0.0, 50.0, 100.0, 200.0, 400.0)   # km north-south
KM = 111.2                             # km in one degree of latitude
YEARS_OFF = 730                        # two years, so that the half of the years stays the same
LAGS = [k for k in range(-40, 41)] + [s * YEARS_OFF + k for s in (-1, 1) for k in range(-20, 21)]


def rows(path):
    with open(path, encoding="utf8") as f:
        yield from csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)


def day(d):
    return date(int(d["Year"]), int(d["Month"]), int(d["Day"])).toordinal()


def read(base):
    """One line per ship and day: ship, day, lat, lon, sperm whales met, other named kind met."""
    with open(base + LOG, "rb") as f:
        assert hashlib.sha256(f.read()).hexdigest() == SHA["log"], "another version of the log table"
    kind = {}
    for d in rows(base + MAURY):
        kind.setdefault((d["VoyageID"], day(d)), d["PosType"].replace(":", ""))
    for d in rows(base + COML):
        try:
            kind.setdefault((d["VoyageID"], day(d)), d["PosType"])
        except ValueError:
            pass
    pos, met, lost = {}, defaultdict(set), Counter()
    for d in rows(base + LOG):
        if d["Source"] not in ("Maury", "CoML"):
            lost["catch lists and single logs"] += 1
            continue
        k = (d["VoyageID"], day(d))
        pos.setdefault(k, (float(d["Lat"]), float(d["Lon"])))
        if d["Encounter"] in ("Sight", "Strike"):
            met[k].add(d["Species"])
    keep = []
    for k, (la, lo) in pos.items():
        if kind.get(k) not in ("LL", "LI"):   # latitude written down; longitude may be worked out
            lost["latitude not written down that day"] += 1
        elif abs(la) > 50:
            lost["beyond 50 degrees"] += 1
        else:
            keep.append((k[1], k[0], la, lo, "Sperm" in met[k], bool(met[k] & OTHER)))
    keep.sort()
    names = sorted({x[1] for x in keep})
    num = {n: i for i, n in enumerate(names)}
    out = {
        "day": np.array([x[0] for x in keep]),
        "ship": np.array([num[x[1]] for x in keep]),
        "lat": np.array([x[2] for x in keep]),
        "lon": np.array([x[3] for x in keep]),
        "sperm": np.array([x[4] for x in keep]),
        "other": np.array([x[5] for x in keep]),
        "year": np.array([date.fromordinal(x[0]).year for x in keep]),
        "names": names,
    }
    return out, lost


def spoken(base, names):
    """Ship pairs and days on which a log says they met."""
    num = {n: i for i, n in enumerate(names)}
    s = set()
    for d in rows(base + SPOKEN):
        a, b = num.get(d["VoyageID"]), num.get(d["VIDSpo"])
        if a is not None and b is not None and a != b:
            try:
                s.add((min(a, b), max(a, b), day(d)))
            except ValueError:
                pass
    return s


def twins(D):
    """Two copies of one log, or ships side by side: 5 or more days within 2 km both ways."""
    by, n = defaultdict(list), Counter()
    for r, d in enumerate(D["day"]):
        by[d].append(r)
    for r in by.values():
        r = np.array(r)
        ns = np.abs(D["lat"][r][:, None] - D["lat"][r][None]) * KM
        ew = np.abs((D["lon"][r][:, None] - D["lon"][r][None] + 180) % 360 - 180) * KM
        ew = ew * np.cos(np.radians(D["lat"][r]))[:, None]
        for i, j in zip(*np.nonzero((ns < 2) & (ew < 2))):
            p, q = D["ship"][r[i]], D["ship"][r[j]]
            if p < q:
                n[int(p), int(q)] += 1
    return {k for k, v in n.items() if v >= 5}


def pair_table(D, met_days=()):
    """Every ordered pair of ship-days in the window, for the days apart named in LAGS."""
    t, n = D["day"], len(D["names"])
    days, first = np.unique(t, return_index=True)
    edge = list(first) + [len(t)]
    at = {int(d): (edge[i], edge[i + 1]) for i, d in enumerate(days)}
    A, B, L, N = [], [], [], []
    for d, (a0, a1) in at.items():
        for k in LAGS:
            if d + k not in at:
                continue
            b0, b1 = at[d + k]
            la, lb = D["lat"][a0:a1, None], D["lat"][None, b0:b1]
            ns = np.abs(la - lb) * KM
            ew = np.abs((D["lon"][a0:a1, None] - D["lon"][None, b0:b1] + 180) % 360 - 180) * KM
            ew = ew * np.cos(np.radians((la + lb) / 2))
            ok = (ns < BANDS[-1]) & (ew < EAST_WEST)
            i, j = np.nonzero(ok & (D["ship"][a0:a1, None] != D["ship"][None, b0:b1]))
            if len(i):
                A.append((a0 + i).astype(np.int32)); B.append((b0 + j).astype(np.int32))
                L.append(np.full(len(i), k, np.int16)); N.append(ns[i, j].astype(np.float32))
    T = {"a": np.concatenate(A), "b": np.concatenate(B), "lag": np.concatenate(L), "ns": np.concatenate(N)}
    del A, B, L, N
    p, q = D["ship"][T["a"]], D["ship"][T["b"]]
    code = np.minimum(p, q) * n + np.maximum(p, q)
    tw = twins(D)
    twin = np.isin(code, [x * n + y for x, y in tw])
    # a log says the two ships met: drop the pair when either day is within 3 days of the meeting
    w = {(x * n + y, d + s) for x, y, d in met_days for s in range(-3, 4)}
    talk = np.zeros(len(code), bool)
    for r in np.flatnonzero(np.isin(code, list({k for k, _ in w})) & (np.abs(T["lag"]) <= 3)):
        c = int(code[r])
        talk[r] = (c, int(t[T["a"][r]])) in w or (c, int(t[T["b"][r]])) in w
    ok = ~twin & ~talk
    info = {"ordered pairs": len(ok), "pairs from twin logs": int(twin.sum()), "twin ship pairs": len(tw),
            "pairs of ships that met": int(talk.sum())}
    return {k: v[ok] for k, v in T.items()}, info
