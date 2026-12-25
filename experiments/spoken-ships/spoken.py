"""Did whaling ships see whales sooner after talking to another ship? See plan.md.

python -I spoken.py counts COML ATLAS          structure only
python -I spoken.py trials COML ATLAS N [KIND] made-up whales on the real meeting days
python -I spoken.py dry    COML ATLAS AOWL     every planned row, on made-up whales
python -I spoken.py score  COML ATLAS AOWL     the score

COML   folder with coml_{locations,spoken,whales}_download_20180104.txt
ATLAS  folder with voyages/<id>.json from whaling-logs.rmcentush.com
AOWL   the file aowl_20250916.txt
"""
import csv
import glob
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date

import numpy as np
from scipy.signal import lfilter

HUNTED = {"Sperm", "Right", "Bowhead", "Humpback", "Gray", "Whale"}
FIN = {"Finback", "Blue"}  # too fast for rowed boats
SMALL = {"Pilot", "Grampus", "Killer"}
SHA = {
    "locations": "4e7dabed34ca20c9699f31e31540b957f3db37fd7a876576d71cebff279e9c1f",
    "whales": "e25c47cf55d21d9b4c7f175150ffc8e577073e49058e0fe9e0cca038203534e3",
    "spoken": "28067af69de18cad78a2e91ebbb8020ee720b0b89a0a13efa51256c3fc43a7c6",
}
TALK = re.compile(r"\bgam|\bspoke|on board|aboard|captain|capt\.|report|letters", re.I)
SPOKE = re.compile(r"\bspo[ck]k?e|\bgam|\bmonths? out|\breport|came on ?board|went on ?board", re.I)
HUNTED_ATLAS = {None, "sperm", "right", "bowhead", "humpback", "gray"}
HOT = re.compile(r"boil|cutting|cut in|along ?side|a long side|trying out|\bgot (a|an|one|two|three|\d)|\btook\b|has taken|had taken|today|seen whales|seen a number", re.I)
HOT_TEXT = re.compile(r"\bboiling|cutting in|whales? this season|has taken|had taken|reports? \w* ?whales|seen \w* ?whales|whales? along ?side", re.I)
CLEAN = re.compile(r"\bclean\b|no oil|nothing|no thing|no whales|no new|seen no", re.I)
ATLAS_SHA = "7d85a4e5e44ab8012d5f9abb2ef5ada40a1ea63e4ff06a0dcff4f9550147bdba"  # all voyage files joined in name order
W = 3  # days before and after
STRUCK = .4  # made-up whales only: share of whale days with a harpoon in one
LIMIT = .14  # gain in this measure when whales are met on 25% more of the three days after each talk


def rows(folder, name):
    path = f"{folder}/coml_{name}_download_20180104.txt"
    if SHA[name]:
        assert hashlib.sha256(open(path, "rb").read()).hexdigest() == SHA[name], name
    with open(path, encoding="utf-8", errors="replace") as f:
        yield from csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)


def filled(x):
    return (x or "").strip() not in ("", "NA", "NULL")


def blank(d0, n):
    o = {"d0": d0, "n": n, "set": 0, "partner": defaultdict(list)}
    for k in ("log", "sea", "meet", "talk", "hot", "clean", "struck", "hunted", "sperm", "fin", "small", "nostrike", "LL"):
        o[k] = np.zeros(n, bool)
    o["lat"], o["lon"] = np.full(n, np.nan), np.full(n, np.nan)
    return o


def load(folder, whales=True):
    """One dict per voyage with arrays over its days."""
    loc, V = defaultdict(dict), {}
    for r in rows(folder, "locations"):
        if r["Jul"].isdigit():
            loc[r["VoyageID"]].setdefault(int(r["Jul"]), r)
    for v, days in loc.items():
        d0, n = min(days), max(days) - min(days) + 1
        if n > 3000:
            continue
        o = blank(d0, n)
        for d, r in days.items():
            i = d - d0
            o["log"][i] = True
            o["sea"][i] = r["Location"].startswith("AtSea")
            try:
                o["lat"][i], o["lon"][i] = float(r["Lat"]), float(r["Lon"])
                o["LL"][i] = r["PosType"] == "LL"
            except ValueError:
                pass
        V[v] = o
    for r in rows(folder, "spoken"):
        o = V.get(r["VoyageID"])
        if o is None or not r["Jul"].isdigit() or not 0 <= int(r["Jul"]) - o["d0"] < o["n"]:
            continue
        i, c = int(r["Jul"]) - o["d0"], r["Commentx"] or ""
        o["meet"][i] = True
        said = any(filled(r[k]) for k in ("MonthsSpo", "SpermSpo", "WhaleSpo", "Unspecified"))
        o["talk"][i] |= said or bool(TALK.search(c)) or bool(CLEAN.search(c))
        o["hot"][i] |= bool(HOT.search(c))
        o["clean"][i] |= bool(CLEAN.search(c))
        if r["VIDSpo"].startswith("AV"):
            o["partner"][i].append(r["VIDSpo"])
    if whales:
        for r in rows(folder, "whales"):
            o = V.get(r["VoyageID"])
            if o is None or not r["Jul"].isdigit() or r["Enc"] == "Dead":
                continue
            i = int(r["Jul"]) - o["d0"]
            if not 0 <= i < o["n"]:
                continue
            s = r["Species"]
            o["hunted"][i] |= s in HUNTED
            o["sperm"][i] |= s == "Sperm"
            o["fin"][i] |= s in FIN
            o["small"][i] |= s in SMALL
            o["struck"][i] |= s in HUNTED and r["Enc"] == "Strike"
        for o in V.values():
            o["nostrike"] = o["hunted"] & ~o["struck"]
    return V


def load_atlas(folder, skip, whales=True):
    """The second set: logs read by AI from scans, voyages that the first set does not hold."""
    V, files = {}, sorted(glob.glob(f"{folder}/voyages/*.json"))
    h = hashlib.sha256()
    for path in files:
        h.update(open(path, "rb").read())
    assert h.hexdigest() == ATLAS_SHA, "another version of the atlas"
    for path in files:
        v = json.load(open(path, encoding="utf-8"))
        if v["id"] in skip:
            continue
        num = [date.fromisoformat(x["date"]).toordinal() for x in v["days"]]
        d0, n = min(num), max(num) - min(num) + 1
        o = blank(d0, n)
        for i, x in zip((d - d0 for d in num), v["days"]):
            text = x.get("entry") or ""
            o["log"][i] = bool(text) and not any(k in x for k in ("missing", "covered_by", "through"))
            o["sea"][i] = x.get("where") in ("at sea", "near land")
            if x["lat"] is not None and x["lon"] is not None:
                o["lat"][i], o["lon"][i], o["LL"][i] = x["lat"], x["lon"], bool(x.get("fixed"))
            for m in x.get("moments", []):
                if m["kind"] == "ship":
                    o["meet"][i] = True
                    o["talk"][i] |= m.get("months_out") is not None or bool(SPOKE.search(text))
            if o["meet"][i]:
                o["hot"][i], o["clean"][i] = bool(HOT_TEXT.search(text)), bool(CLEAN.search(text))
            if whales:
                for e in x["events"]:
                    s = e["species"]
                    o["hunted"][i] |= s in HUNTED_ATLAS
                    o["sperm"][i] |= s == "sperm"
                    o["fin"][i] |= s in ("finback", "blue")
                    o["small"][i] |= s in ("pilot", "grampus", "killer")
                    o["struck"][i] |= s in HUNTED_ATLAS and e["outcome"] in ("caught", "lost")
        o["nostrike"] = o["hunted"] & ~o["struck"]
        o["set"] = 1
        V[v["id"]] = o
    return V


def load_both(a, b, whales=True):
    V = load(a, whales)
    V.update(load_atlas(b, set(V), whales))
    return V


def near(x, w):
    """Any True within w days, the day itself left out."""
    y = np.zeros_like(x)
    for k in range(1, w + 1):
        y[k:] |= x[:-k]
        y[:-k] |= x[k:]
    return y


def whole(o, w):
    """Day i with all days i-w..i+w logged and at sea."""
    ok, y = o["log"] & o["sea"], np.zeros(o["n"], bool)
    if o["n"] > 2 * w:
        y[w:-w] = np.lib.stride_tricks.sliding_window_view(ok, 2 * w + 1).all(1)
    return y


def meetings(o, kind="talk", w=W):
    if kind in ("every", "even"):
        t = np.flatnonzero(o["meet"] & o["talk"] & whole(o, w))
        if kind == "even":  # as many days with another ship in the three days before as in the three after
            t = t[sum(o["meet"][t + k].astype(int) - o["meet"][t - k] for k in range(1, W + 1)) == 0]
        return t
    m = o["meet"] & whole(o, w) & ~near(o["meet"], w)
    if kind == "talk":
        m &= o["talk"]
    elif kind == "silent":
        m &= ~o["talk"]
    elif kind != "all":
        m &= o[kind]
    return np.flatnonzero(m)


def gain(x, t, lags):
    """Per meeting: days with whales after, and before."""
    a = sum(x[t + k].astype(float) for k in lags)
    b = sum(x[t - k].astype(float) for k in lags)
    return a, b


def table(V, what, kind="talk", lags=(1, 2, 3), picks=None, w=None):
    """Per voyage: meetings, whale days after, whale days before."""
    T = []
    for v in sorted(V):
        o = V[v]
        t = picks[v] if picks is not None else meetings(o, kind, w or max(W, max(lags)))
        if len(t):
            a, b = gain(o[what], t, lags)
            T.append((len(t), a.sum(), b.sum(), o["set"]))
    return np.array(T, float).reshape(-1, 4)


def flip_p(d, rng, n=9999):
    """Two-sided. Turning a voyage's calendar round swaps before and after."""
    d = d[d != 0]
    if not len(d):
        return 1.0
    s = (rng.integers(0, 2, (n, len(d))) * 2 - 1) @ d
    return (1 + (np.abs(s) >= abs(d.sum()) - 1e-9).sum()) / (n + 1)


def ratio(T):
    a, b = T[:, 1].sum(), T[:, 2].sum()
    return 2 * (a - b) / (a + b) if a + b else np.nan


def boot(T, rng, n=2000):
    """Bootstrap of voyages; relative gain."""
    k = rng.integers(0, len(T), (n, len(T)))
    a, b = T[k, 1].sum(1), T[k, 2].sum(1)
    return 2 * (a - b) / np.maximum(a + b, 1)


def verdict(V, rng, n=9999, nb=2000, kind="every"):
    """The frozen rule. Returns verdict and numbers."""
    T, F, S = (table(V, x, kind) for x in ("hunted", "fin", "nostrike"))
    g, p = ratio(T), flip_p(T[:, 1] - T[:, 2], rng, n)
    # finbacks on the same meetings; same rows, so voyages can be drawn together
    k = rng.integers(0, len(T), (nb, len(T)))
    r = lambda X: 2 * (X[k, 1].sum(1) - X[k, 2].sum(1)) / np.maximum(X[k, 1].sum(1) + X[k, 2].sum(1), 1)
    bt, bf = r(T), r(F)
    lo, hi = np.percentile(bt, [2.5, 97.5])
    g1, g2 = ratio(T[T[:, 3] == 0]), ratio(T[T[:, 3] == 1])
    more = np.mean(bt - bf <= 0)  # one-sided against finbacks
    calm = np.mean(r(S) <= 0)  # one-sided, days with whales but no harpoon in one
    if g > 0 and p < .05:
        out = "not in both sets"
        if g1 > 0 and g2 > 0:
            out = "YES" if more < .10 and calm < .10 else "after, cause open"
    elif g < 0 and p < .05:
        out = "FEWER AFTER"
    else:
        out = "NO" if hi < LIMIT else "undecided"
    return out, dict(g=g, lo=lo, hi=hi, p=p, first=g1, second=g2,
                     fin=ratio(F), fin_lo=np.percentile(bf, 2.5), fin_hi=np.percentile(bf, 97.5),
                     p_more=more, nostrike=ratio(S), p_nostrike=calm, meetings=int(T[:, 0].sum()), voyages=len(T),
                     after=T[:, 1].sum(), before=T[:, 2].sum(), fin_after=F[:, 1].sum(), fin_before=F[:, 2].sum())


# ---------------------------------------------------------------- made-up sightings

def smooth(x, w):
    k = np.ones(2 * w + 1) / (2 * w + 1)
    return np.convolve(x, k, "same") if len(x) > 2 * w else np.full(len(x), x.mean())


def ar(n, tau, rng):
    r = np.exp(-1 / tau)
    e = rng.normal(size=n) * np.sqrt(1 - r * r)
    e[0] = rng.normal()
    return lfilter([1], [1, -r], e)


def fake(V, base, rng, plant="none", size=0.0):
    """Real days, meetings and coverage; made-up whales.

    Whales come in runs (patches of about 6 days) and are commoner around meetings,
    before and after alike: that is the shared ground."""
    for v, o in V.items():
        n = o["n"]
        if plant == "shifted":  # the real whales of the voyage, moved by 60 days at least (a third of a short voyage)
            m = min(60, n // 3)
            k = int(rng.integers(m, max(n - m, m + 1)))
            for what in ("hunted", "fin"):
                o[what] = np.roll(o["real_" + what], k) & o["log"] & o["sea"]
            o["nostrike"] = o["hunted"] & ~np.roll(o["real_struck"], k)
            continue
        for what in ("hunted", "fin"):
            z = 1.0 * ar(n, 6, rng) + 2.5 * smooth(o["meet"].astype(float), 7)
            p = np.exp(z - 0.5 - 2.5 * o["meet"].mean()) * base[v][what]
            t = np.flatnonzero(o["talk"])
            allm = np.flatnonzero(o["meet"])
            if plant == "effect" and what == "hunted":
                f = np.ones(n)
                for k in range(1, W + 1):
                    f[t[t + k < n] + k] = 1 + size
                p = p * f
            if plant == "arrival":  # talk on reaching a ground: every whale commoner after
                f = np.ones(n)
                for k in range(1, W + 1):
                    f[allm[allm + k < n] + k] = 1 + size
                p = p * f
            if plant == "company":  # twice the whales on any day with another ship in the log
                p = p * (1 + size * o["meet"])
            if plant == "careful":  # the keeper writes more around meetings
                p = p * (1 + size * (near(o["meet"], 3) | o["meet"]))
            o[what] = (rng.random(n) < np.minimum(p, .9)) & o["log"] & o["sea"]
            if what == "hunted":
                struck = rng.random(n) < STRUCK
                if plant == "busy":  # fewer visits in the two days after a whale was struck
                    gone = np.zeros(n, bool)
                    for k in (1, 2):
                        gone[allm[allm >= k] - k] = True
                    o[what] &= ~(gone & struck & (rng.random(n) < size))
                o["nostrike"] = o[what] & ~struck


def base_rates(V):
    """Whale days per sea day, only from days at least 8 days from any meeting."""
    pooled, out = defaultdict(lambda: [0, 0]), {}
    for v, o in V.items():
        far = o["log"] & o["sea"] & ~near(o["meet"], 7) & ~o["meet"]
        out[v] = {w: (o[w][far].sum(), far.sum()) for w in ("hunted", "fin")}
        for w in ("hunted", "fin"):
            pooled[w][0] += out[v][w][0]
            pooled[w][1] += out[v][w][1]
    m = {w: a / b for w, (a, b) in pooled.items()}
    return {v: {w: (a + 30 * m[w]) / (b + 30) for w, (a, b) in x.items()} for v, x in out.items()}, m


def counts(A, B):
    V = load_both(A, B, whales=False)
    for g, name in ((0, "first set"), (1, "second set")):
        U = [o for o in V.values() if o["set"] == g]
        print(f"{name}: voyages {len(U)}, days logged {sum(int(o['log'].sum()) for o in U)}, at sea {sum(int((o['log'] & o['sea']).sum()) for o in U)}")
        M = sum(int(o["meet"].sum()) for o in U)
        print("  days with another ship", M, "of them with proof of talk", sum(int((o["talk"] & o["meet"]).sum()) for o in U))
        c = Counter()
        for o in U:
            m, w = np.flatnonzero(o["meet"]), whole(o, W)
            c["not three days each side logged at sea"] += int((~w[m]).sum())
            c["another ship within three days"] += int((w[m] & near(o["meet"], W)[m]).sum())
            c["no proof of talk"] += int((w[m] & ~near(o["meet"], W)[m] & ~o["talk"][m]).sum())
        print("  left out:", dict(c))
        for k in ("every", "even", "all", "talk", "silent", "hot", "clean"):
            x = [len(meetings(o, k)) for o in U]
            print(f"  {k:7s} {sum(x):5d} meetings, {sum(y > 0 for y in x):4d} voyages, largest {max(x)}")


def trials(A, B, n, kind):
    V = load_both(A, B)
    base, m = base_rates(V)
    print("whale days per day at sea, 8 days or more from any meeting:", {k: round(float(x), 3) for k, x in m.items()})
    # runs, from the same far days: chance of whales tomorrow given whales today
    a = b = 0
    for o in V.values():
        far = o["log"] & o["sea"] & ~near(o["meet"], 7) & ~o["meet"]
        h = o["hunted"]
        ok = far[1:] & far[:-1]
        a += int((h[1:] & h[:-1] & ok).sum())
        b += int((h[:-1] & ok).sum())
    print("whales again next day, far from meetings", round(a / b, 3))
    rng = np.random.default_rng(12)
    for o in V.values():
        o["real_hunted"], o["real_fin"] = o["hunted"].copy(), o["fin"].copy()
        o["real_struck"] = o["struck"].copy()
    for plant, size in (("none", 0), ("shifted", 0), ("careful", .5), ("effect", .15), ("effect", .25), ("effect", .35), ("effect", .5), ("busy", .5), ("arrival", .3), ("company", 1.0)):
        c, G, again = Counter(), [], []
        P = 0
        for _ in range(n):
            fake(V, base, rng, plant, size)
            out, q = verdict(V, rng, 999, 400, kind)
            c[out] += 1
            P += q["p"] < .05 and q["g"] > 0
            G.append(q["g"])
            again.append(q["after"] + q["before"])
        print(f"{plant:8s} {size:4.2f}  mean gain {np.mean(G):+.3f}  sd {np.std(G):.3f}  whale days {np.mean(again):.0f}  first step {P}/{n}  {dict(c)}", flush=True)


# ---------------------------------------------------------------- the score and the planned rows

def row(name, T, rng):
    if len(T) < 2 or T[:, 1:3].sum() == 0:
        print(f"{name:46s} too few")
        return
    b = boot(T, rng)
    lo, hi = np.percentile(b[np.isfinite(b)], [2.5, 97.5])
    days = 1.0 * T[:, 0].sum()
    print(f"{name:46s} {int(days):5d} {len(T):4d} {int(T[:, 2].sum()):5d} {int(T[:, 1].sum()):5d}  {ratio(T):+.3f} ({lo:+.3f} to {hi:+.3f})  p {flip_p(T[:, 1] - T[:, 2], rng):.4f}")


def km(o, i, j):
    r = np.pi / 180
    a = np.sin(o["lat"][i] * r) * np.sin(o["lat"][j] * r) + np.cos(o["lat"][i] * r) * np.cos(o["lat"][j] * r) * np.cos((o["lon"][i] - o["lon"][j]) * r)
    return 6371 * np.arccos(np.clip(a, -1, 1))


def quiet(o):
    return np.flatnonzero(whole(o, W) & ~o["meet"] & ~near(o["meet"], W))


def partners(o, t):
    """Days without a ship on the same voyage, 7 to 45 days off and within 500 km."""
    c = quiet(o)
    c = c[(np.abs(c - t) >= 7) & (np.abs(c - t) <= 45)]
    return c[km(o, c, t) <= 500]


def matched(V, rng):
    """The usual test: same number of whale days in the three days before; and its mirror."""
    for name, turn in (("usual matched test: after, matched on before", 1), ("its mirror: before, matched on after", -1)):
        D, n, none = [], 0, 0
        for o in V.values():
            d = []
            for t in meetings(o):
                c = partners(o, t)
                x = o["hunted"]
                same = lambda i: np.minimum(sum(x[i - turn * k].astype(int) for k in (1, 2, 3)), 2)
                out = lambda i: sum(x[i + turn * k].astype(float) for k in (1, 2, 3)) / 3
                c = c[same(c) == same(t)]
                if len(c):
                    d.append((out(t), out(c).mean()))
                else:
                    none += 1
            if d:
                D.append((len(d), sum(q[0] for q in d), sum(q[1] for q in d)))
        D = np.array(D)
        k = rng.integers(0, len(D), (2000, len(D)))
        b = (D[k, 1].sum(1) - D[k, 2].sum(1)) / D[k, 0].sum(1)
        m = D[:, 1:].sum(0) / D[:, 0].sum()
        print(f"{name:46s} {int(D[:, 0].sum()):5d} talks {len(D)} voyages, no match {none}: {m[0]:.4f} against {m[1]:.4f} a day, difference {m[0] - m[1]:+.4f} ({np.percentile(b, 2.5):+.4f} to {np.percentile(b, 97.5):+.4f})")


def waiting(V, rng, cap=30):
    D = []
    for o in V.values():
        x = np.flatnonzero(o["hunted"])
        d = []
        for t in meetings(o):
            if t - cap < 0 or t + cap >= o["n"]:
                continue
            f, g = x[x > t], x[x < t]
            d.append((min(cap, f[0] - t) if len(f) else cap, min(cap, t - g[-1]) if len(g) else cap))
        if d:
            D.append((len(d), sum(q[0] for q in d), sum(q[1] for q in d)))
    D = np.array(D, float)
    print(f"days to the next whales, at most {cap}: {D[:, 1].sum() / D[:, 0].sum():.2f}; days since the last: {D[:, 2].sum() / D[:, 0].sum():.2f}; {int(D[:, 0].sum())} talks, p {flip_p(D[:, 1] - D[:, 2], rng):.4f}")


def turning(V, rng):
    """Turn between the runs of the two days before and the two days after, measured noon places only."""
    def angle(o, i):
        ok = o["LL"][i - 2] & o["LL"][i] & o["LL"][i + 2]
        r = np.pi / 180
        c = np.cos(o["lat"][i] * r)
        wrap = lambda z: (z + 180) % 360 - 180
        x1, y1 = wrap(o["lon"][i] - o["lon"][i - 2]) * c, o["lat"][i] - o["lat"][i - 2]
        x2, y2 = wrap(o["lon"][i + 2] - o["lon"][i]) * c, o["lat"][i + 2] - o["lat"][i]
        ok &= (np.hypot(x1, y1) * 111 >= 40) & (np.hypot(x2, y2) * 111 >= 40)
        a = np.abs(np.degrees(np.arctan2(x1 * y2 - x2 * y1, x1 * x2 + y1 * y2)))
        return np.where(ok, a, np.nan)
    D = []
    for o in V.values():
        d = []
        for t in meetings(o):
            c = partners(o, t)
            if len(c):
                a, b = angle(o, np.array([t]))[0], angle(o, c)
                if np.isfinite(a) and np.isfinite(b).any():
                    d.append((a, np.nanmean(b)))
        if d:
            D.append((len(d), sum(q[0] for q in d), sum(q[1] for q in d)))
    D = np.array(D, float)
    k = rng.integers(0, len(D), (2000, len(D)))
    b = (D[k, 1].sum(1) - D[k, 2].sum(1)) / D[k, 0].sum(1)
    m = D[:, 1:].sum(0) / D[:, 0].sum()
    print(f"turn at a talk {m[0]:.1f} degrees, on days without a ship {m[1]:.1f}; difference {m[0] - m[1]:+.1f} ({np.percentile(b, 2.5):+.1f} to {np.percentile(b, 97.5):+.1f}); {int(D[:, 0].sum())} talks, {len(D)} voyages")


def ground(V, path, rng):
    """How good a place was, by other voyages (Maury's abstracts): share of days with hunted whales in a
    five-degree square and quarter of the year, drawn toward the mean by 50 days."""
    n, k = Counter(), Counter()
    with open(path, encoding="utf-8", errors="replace") as f:
        for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            if r["Source"] != "Maury" or r["VoyageID"] in V:
                continue
            try:
                c = (int(float(r["Lat"]) // 5), int(float(r["Lon"]) // 5), (int(r["Month"]) - 1) // 3)
            except ValueError:
                continue
            n[c] += 1
            k[c] += r["Species"] in HUNTED
    m = sum(k.values()) / sum(n.values())
    T = []
    for v in sorted(V):
        o, a, b, j = V[v], 0.0, 0.0, 0
        for t in meetings(o):
            q = []
            for d in (-3, -2, -1, 1, 2, 3):
                i = t + d
                if not np.isfinite(o["lat"][i]):
                    break
                g = date.fromordinal(o["d0"] + i + (o["set"] == 0) * EPOCH).month
                c = (int(o["lat"][i] // 5), int(o["lon"][i] // 5), (g - 1) // 3)
                q.append((k[c] + 50 * m) / (n[c] + 50))
            if len(q) == 6:
                b, a, j = b + sum(q[:3]), a + sum(q[3:]), j + 1
        if j:
            T.append((j, a, b, o["set"]))
    T = np.array(T, float)
    b = boot(T, rng)
    print(f"known grounds: whale days expected from other voyages {T[:, 2].sum():.1f} before, {T[:, 1].sum():.1f} after, {ratio(T):+.3f} ({np.percentile(b, 2.5):+.3f} to {np.percentile(b, 97.5):+.3f}); {int(T[:, 0].sum())} talks, {len(V)} voyages kept out of the map")


def score(A, B, C, dry=False):
    V = load_both(A, B)
    rng = np.random.default_rng(2026)
    if dry:  # every whale made up, a gain of half planted
        fake(V, base_rates(V)[0], np.random.default_rng(5), "effect", .5)
        for o in V.values():
            o["sperm"], o["small"] = o["hunted"], o["fin"]
    out, q = verdict(V, rng)
    print("VERDICT", out)
    for k, x in q.items():
        print(f"  {k:10s} {x:.4f}")
    print(f"\n{'row':46s} talks voy. before after  gain (95%)")
    sets = [{v: o for v, o in V.items() if o["set"] == g} for g in (0, 1)]
    e = "every"
    row("MAIN hunted whales, days 1 to 3, every talk", table(V, "hunted", e), rng)
    row("  first set", table(sets[0], "hunted", e), rng)
    row("  second set", table(sets[1], "hunted", e), rng)
    row("  finback and blue, not hunted", table(V, "fin", e), rng)
    row("  pilot, killer, grampus", table(V, "small", e), rng)
    row("  sperm whales", table(V, "sperm", e), rng)
    row("  hunted whales, none struck that day", table(V, "nostrike", e), rng)
    for k in (1, 2, 3):
        row(f"  hunted whales, day {k} alone", table(V, "hunted", e, lags=(k,), w=3), rng)
    row("  hunted whales, days 4 to 7", table(V, "hunted", e, lags=(4, 5, 6, 7), w=7), rng)
    row("as many ships before as after the talk", table(V, "hunted", "even"), rng)
    row("  finback and blue", table(V, "fin", "even"), rng)
    row("LONE talks, no ship 3 days before or after", table(V, "hunted"), rng)
    row("  finback and blue", table(V, "fin"), rng)
    row("  sperm whales", table(V, "sperm"), rng)
    row("lone, another ship, no proof of talk", table(V, "hunted", "silent"), rng)
    row("lone, other ship had whales", table(V, "hunted", "hot"), rng)
    row("lone, other ship had none", table(V, "hunted", "clean"), rng)
    print()
    matched(V, rng)
    waiting(V, rng)
    turning(V, rng)
    ground(V, C, rng)


EPOCH = date(1600, 1, 1).toordinal()

if __name__ == "__main__":
    mode, A, B = sys.argv[1:4]
    if mode == "counts":
        counts(A, B)
    elif mode == "trials":
        trials(A, B, int(sys.argv[4]), sys.argv[5] if len(sys.argv) > 5 else "every")
    elif mode == "score":
        score(A, B, sys.argv[4])
    elif mode == "dry":
        score(A, B, sys.argv[4], dry=True)
