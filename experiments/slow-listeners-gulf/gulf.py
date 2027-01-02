"""Do hunting whales go on hunting when slow clicks begin, at the 13 recorders inside the Gulf of Maine? See plan.md.

    python3 gulf.py supply            cases, weeks and groups, from committed tables, no outcome
    python3 gulf.py power             made-up studies on the case list, listeners drawn from the entrance tables of T-2038
    python3 gulf.py clicks WORK       from the audio, about 10 GB streamed and not kept
    python3 gulf.py table WORK        cases.csv: every listener at every beginning
    python3 gulf.py score             the rule of plan.md

The clicks, bouts and listeners are those of ../slow-listeners/slow.py, unchanged. Needs numpy; clicks and table also scipy, numba, soundfile."""
import csv
import gzip
import json
import re
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
NEAR = HERE.parent / "near-quiet"
OLD = HERE.parent / "slow-listeners"
BIN, WINDOW, QUIET, AWAY = 5, 60, 90, 15
STEADY, BEAT = 0.06, 0.10                      # limits of T-2859: scatter of the gaps of a row, share of clicks in a chain beyond chance
WIDE, NARROW = 0.08, 0.04                      # limits for the two parts, and for all
turn = lambda x: (x + 180) % 360 - 180


def minute(name):
    d, t = re.search(r"(\d{8})T(\d{6})", name).groups()
    return int(np.datetime64(f"{d[:4]}-{d[4:6]}-{d[6:]}T{t[:2]}:{t[2:4]}").astype("datetime64[m]").astype(int))


def rows():
    B = defaultdict(list)
    for r in csv.DictReader(open(NEAR / "rows.csv")):
        B[r["recorder"], r["recording"]].append({k: float(v) for k, v in r.items() if k not in ("recorder", "recording")})
    return B


def beginnings(b, seconds, window=WINDOW):
    """As in slow.py: at least a window from both ends, and 90 s after the beginning of the row before"""
    last = -1e9
    for v in sorted(b, key=lambda v: v["begin"]):
        if v["begin"] - last > QUIET and window <= v["begin"] <= seconds - window:
            yield v
        last = v["begin"]


def beats():
    return {(r["recorder"], r["recording"], float(r["bearing"])): (float(r["in_chain"]) - float(r["in_chain_moved"])) / float(r["clicks"])
            for r in csv.DictReader(gzip.open(NEAR / "beats.csv.gz", "rt"))}


def listed():
    """The case list from committed tables: recorder, recording, week, steady row, listener with a beat"""
    B, K, out = rows(), beats(), []
    for r in csv.DictReader(gzip.open(NEAR / "whales.csv.gz", "rt")):
        k = r["recorder"], r["recording"]
        for v in beginnings(B.get(k, []), int(r["seconds"])):
            for c in map(float, r["bearings"].split()):
                if all(abs(turn(c - q["bearing"])) > AWAY for q in B[k]):
                    out.append((*k, v["begin"], minute(k[1]) // 10080, v["scatter"] < STEADY, K[(*k, c)] >= BEAT))
    return out


def groups(steady, beat):
    steady, beat = np.asarray(steady, bool), np.asarray(beat, bool)
    return {"all": np.ones(len(beat), bool), "steady row": steady, "listener with a beat": beat, "both": steady & beat}


def supply():
    L = listed()
    day = np.array([minute(x[1]) // 1440 for x in L])
    week = np.array([x[3] for x in L])
    for n, m in groups([x[4] for x in L], [x[5] for x in L]).items():
        I = [L[i] for i in np.flatnonzero(m)]
        print(f"{n:22s} {len(I):4d} listeners at {len({x[:3] for x in I})} beginnings, {len(set(day[m]))} days, {len(set(week[m]))} weeks")
    entrance = {minute(r["recording"]) for s in ("2022", "2023", "2024") for r in csv.DictReader(open(OLD / f"{s}-bouts.csv"))}
    own = {x[:2] for x in L}
    print(f"{len(own)} recordings. On a date with a listed row at the entrance: {sum(any(e // 1440 == minute(n) // 1440 for e in entrance) for _, n in own)}, within 30 minutes of one: {sum(any(abs(e - minute(n)) <= 30 for e in entrance) for _, n in own)}")


# ------------------------------------------------------------------ the rule
def interval(week, x, reps=4000):
    u, i = np.unique(week, return_inverse=True)
    N, M = np.bincount(i, x), np.bincount(i).astype(float)
    k = np.random.default_rng(0).integers(0, len(u), (reps, len(u)))
    return x.mean(), np.percentile(N[k].sum(1) / M[k].sum(1), [2.5, 97.5])


def inside(c, limit):
    return c[0] > -limit and c[1] < limit


def judge(c, band=None, s=None):
    """c: intervals of all, steady row, listener with a beat"""
    if band is not None and (c[0][0] > 0 or c[0][1] < 0) and not band[0] <= s <= band[1]:
        return "THEY REACT" + (", by less than 0.04" if inside(c[0], NARROW) else "")
    if not inside(c[0], NARROW):
        return "OPEN"
    return "THEY GO ON HUNTING HERE TOO" if inside(c[1], WIDE) and inside(c[2], WIDE) else "NO AVERAGE CHANGE IN THE LIST, OPEN FOR SPERM WHALES"


def power(trials=1000):
    P = defaultdict(list)                      # entrance: change and time after of each listener, by week, in order of time
    for s in ("2022", "2023", "2024"):
        sec = {r["recording"]: int(r["seconds"]) for r in csv.DictReader(open(OLD / f"{s}-recordings.csv"))}
        B, H = defaultdict(list), defaultdict(list)
        for r in csv.DictReader(open(OLD / f"{s}-bouts.csv")):
            B[r["recording"]].append({"begin": float(r["begin"])})
        for r in csv.DictReader(open(OLD / f"{s}-listeners.csv")):
            if r["who"] == "listener":
                H[r["recording"]].append(np.array([int(c, 36) >= 2 for c in r["clicks_in_5s"]], float))
        for n in sorted(B):
            for v in beginnings(B[n], sec[n]):
                i = int(round(v["begin"] / BIN))
                P[minute(n) // 10080] += [(h[i - 12:i].mean(), h[i:i + 12].mean()) for h in H[n]]
    P = [np.array(v) for v in P.values() if v]
    off = np.concatenate(P)
    off = (off[:, 1] - off[:, 0]).mean()
    L = listed()
    week, steady = np.array([x[3] for x in L]), np.array([x[4] for x in L])
    g = list(groups(steady, [x[5] for x in L]).values())[:3]
    size = np.array([len(v) for v in P], float)
    print("Listeners drawn week by week from the entrance, their mean change taken off. Silence for the whole minute after. 1000 studies a row")
    print("silent, in whom                                   go on here too | no average change only | interval of all below 0 | steady below 0 | beat below 0")
    for share, who in ((0, "all"), (0.05, "all"), (0.1, "all"), (0.2, "all"), (0.3, "all"), (0.2, "steady rows only"), (0.3, "steady rows only"), (0.3, "listeners with a beat only")):
        rng, out = np.random.default_rng(int(share * 100) + len(who)), []
        for _ in range(trials):
            x = np.zeros((len(L), 2))
            for w in np.unique(week):
                m = np.flatnonzero(week == w)
                v = P[rng.choice(len(P), p=size / size.sum())]
                x[m] = v[(rng.integers(len(v)) + np.arange(len(m))) % len(v)]
            hit = (rng.random(len(L)) < share) & {"a": np.ones(len(L), bool), "s": g[1], "l": g[2]}[who[0]]
            d = x[:, 1] * ~hit - x[:, 0] - off
            c = [interval(week[m], d[m], 500)[1] for m in g]
            out.append((judge(c) == "THEY GO ON HUNTING HERE TOO", judge(c).startswith("NO AV"), *[q[1] < 0 for q in c]))
        r = np.mean(out, 0)
        print(f"{share:4.0%} {who:43s} {r[0]:9.1%} {r[1]:20.1%} {r[2]:24.1%} {r[3]:20.1%} {r[4]:14.1%}", flush=True)


# ------------------------------------------------------------------ from the audio
def slow():
    sys.path.insert(0, str(OLD))
    import slow as s
    return s


def fetch(a):
    path, target = a
    if not target.exists():
        s = slow()
        x = s.lander.load(path)
        silent, nf = s.lander.quiet(x, s.lander.SOS)
        d = np.zeros((0, 10))
        if not silent:
            d, nf = s.lander.detect(x)
            d = s.lander.usable(d)
        np.savez(target, d=d.astype("f4"), noise=(10 * np.log10(nf + 1e-20)).astype("f4"))


def clicks(work):
    A, jobs = json.loads((NEAR / "arrays.json").read_text()), []
    for r, n in sorted({x[:2] for x in listed()}):
        (Path(work) / r).mkdir(parents=True, exist_ok=True)
        jobs.append((f"{A[r]['folder']}/{n}.{A[r]['kind']}", Path(work) / r / f"{n}.npz"))
    with Pool(4) as p:
        p.map(fetch, jobs, chunksize=2)


def one(a):
    path, cal = a
    return path.parent.name, slow().recording((path, cal, None))


def table(work):
    A, B, K = json.loads((NEAR / "arrays.json").read_text()), rows(), beats()
    jobs = [(p, {k: np.array(A[p.parent.name][k]) for k in ("T", "up")}) for p in sorted(Path(work).glob("*/*.npz"))]
    wrong = 0
    with Pool(4) as p, open(HERE / "cases.csv", "w") as f:
        f.write("recorder,recording,seconds,begin,scatter,snr,who,bearing,beat,clicks_in_5s\n")
        for rec, (n, seconds, b, heard, _, _) in p.map(one, jobs, chunksize=4):
            old = sorted((v["begin"], v["bearing"]) for v in B[rec, n])
            wrong += old != sorted((round(v[0], 2), round(float(v[5]), 1)) for v in b)
            for v in beginnings([dict(begin=q[0], scatter=q[4], bearing=q[5], snr=q[6]) for q in b], seconds):
                for who, c, s, _ in heard:
                    if who == "caller" and abs(turn(c - v["bearing"])) > 0.1:
                        continue
                    near = [(abs(turn(c - x[2])), q) for x, q in ((k, K[k]) for k in KEYS.get((rec, n), []))] if who == "listener" else []
                    near = min(near) if near else (99, 0)
                    f.write(f"{rec},{n},{seconds},{v['begin']:.2f},{v['scatter']:.3f},{v['snr']:.1f},{who},{c:.1f},{f'{near[1]:.3f}' if near[0] < 6 else ''},{s}\n")
    print(f"{len(jobs)} recordings, rows unlike the committed ones in {wrong}")


KEYS = defaultdict(list)


# ------------------------------------------------------------------ the score
def cases(who="listener", window=WINDOW):
    k, out = window // BIN, []
    for r in csv.DictReader(open(HERE / "cases.csv")):
        t, sec = float(r["begin"]), int(r["seconds"])
        if r["who"] == who and window <= t <= sec - window:
            on = np.array([int(c, 36) >= 2 for c in r["clicks_in_5s"]], float)
            i = int(round(t / BIN))
            out.append(dict(r, on=on, week=minute(r["recording"]) // 10080, before=on[i - k:i].mean(), after=on[i:i + k].mean()))
    return out


def moments(C, draws=200, window=WINDOW):
    """The same listeners around a random moment of their recording, one moment for all listeners of a beginning"""
    rng, k, out = np.random.default_rng(1), window // BIN, []
    keys = [(c["recorder"], c["recording"], c["begin"]) for c in C]
    for _ in range(draws):
        at = {q: int(round(rng.uniform(window, int(c["seconds"]) - window) / BIN)) for q, c in zip(keys, C)}
        out.append([c["on"][at[q]:at[q] + k].mean() - c["on"][at[q] - k:at[q]].mean() for q, c in zip(keys, C)])
    return np.array(out)


def score():
    C = cases()
    d, week = np.array([c["after"] - c["before"] for c in C]), np.array([c["week"] for c in C])
    G = groups([float(c["scatter"]) < STEADY for c in C], [float(c["beat"] or 0) >= BEAT for c in C])
    R, res = moments(C), {}
    for n, m in G.items():
        s, c = interval(week[m], d[m])
        band = np.percentile(R[:, m].mean(1), [2.5, 97.5])
        res[n] = s, c, band
        print(f"{n:22s} {s:+.3f}  95% [{c[0]:+.3f}, {c[1]:+.3f}]  random moments {R[:, m].mean():+.3f} [{band[0]:+.3f}, {band[1]:+.3f}]  {m.sum()} listeners, {len(set(week[m]))} weeks, clicking {np.mean([C[i]['before'] for i in np.flatnonzero(m)]):.3f} of the time before")
    print("->", judge([res[n][1] for n in list(G)[:3]], res["all"][2], res["all"][0]))
    print("Without a vote")
    for n, who, w in (("the caller's own usual clicks", "caller", 60), ("30 s before and after", "listener", 30), ("120 s before and after", "listener", 120)):
        Q = cases(who, w)
        s, c = interval(np.array([q["week"] for q in Q]), np.array([q["after"] - q["before"] for q in Q]))
        print(f"  {n:30s} {s:+.3f}  95% [{c[0]:+.3f}, {c[1]:+.3f}]  {len(Q)} cases")
    for r in sorted({c["recorder"] for c in C}):
        m = np.array([c["recorder"] == r for c in C])
        s, c = interval(week[~m], d[~m])
        print(f"  without {r:22s} {s:+.3f}  95% [{c[0]:+.3f}, {c[1]:+.3f}]  {m.sum()} left out")


if __name__ == "__main__":
    what, *a = sys.argv[1:]
    if what == "table":
        for q in beats():
            KEYS[q[:2]].append(q)
    dict(supply=supply, power=power, clicks=clicks, table=table, score=score)[what](*a)
