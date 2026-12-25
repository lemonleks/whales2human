"""Second reader's recount for "largest-hidden-effect", written from the words of plan.md, not from limit.py or check.py.

  python -I review_check.py CODAS.csv DIR...

Part 1 recounts the plan: seconds, acts, expected acts, ratios and exact limits (without the jackknife over dates).
Part 2 asks what the "goes down" limit rests on. All of part 2 was chosen after the result was public."""
import csv
import math
import re
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from scipy.stats import binom

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import s06  # noqa: E402

ON = {"sw14_106a": 9925, "sw14_114a": 3050, "sw14_119a": 697, "sw15_078b": 642, "sw15_091b": 5373}
YEAR = {"061b": 15, "078a": 15, "078b": 15, "078c": 15, "085a": 15, "090a": 15, "090b": 15, "091a": 15, "091b": 15, "097a": 15, "100a": 15, "100b": 15,
        "103a": 16, "106a": 14, "106b": 14, "114a": 14, "114b": 14, "115b": 16, "119a": 14, "119b": 14, "133a": 16, "133b": 16, "134a": 16}
WINDOW = {"goes down": 120, "comes up": 120, "turns sharply": 30, "swims harder": 30}


def codas(path):
    out = {}
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        short = r["Tag"][2:]
        n = int(float(r["nClicks"]))
        out.setdefault(f"sw{YEAR[short]}_{short}", []).append(dict(
            on=float(r["TsTo"]), end=float(r["TsTo"]) + float(r["Duration"]), own=r["Focal"].strip(), voice=r["Whale"], name=r["Name"],
            gaps=np.array([float(r[f"ICI{i}"] or 0) for i in range(1, min(n, 41))])))
    for v in out.values():
        v.sort(key=lambda c: c["on"])
    return out


def same(a, b):
    return len(a["gaps"]) >= 3 and len(a["gaps"]) == len(b["gaps"]) and np.abs(a["gaps"] - b["gaps"]).max() <= .002


def record(path):
    """depth, direction and effort, one value a second"""
    m = s06.loadmat(path)
    fs = float(np.ravel(m["fs"])[0])
    p, pitch, head = (np.ravel(m[k]).astype(float) for k in ("p", "pitch", "head"))
    acc = np.nan_to_num(np.asarray(m["Aw"], float))
    if np.median(np.sqrt((acc ** 2).sum(1))) > 5:
        acc = acc / 9.81
    n = int(len(p) / fs)
    half = int(round(5 * fs))
    total = np.vstack([np.zeros(3), np.cumsum(acc, 0)])
    lo, hi = np.maximum(np.arange(len(p)) - half, 0), np.minimum(np.arange(len(p)) + half + 1, len(p))
    away = np.abs(acc - (total[hi] - total[lo]) / (hi - lo)[:, None]).sum(1)
    cut = np.ceil(np.arange(n + 1) * fs - 1e-9).astype(int)
    per = lambda x: np.array([x[cut[i]:cut[i + 1]].mean() for i in range(n)])
    pitch, head = np.nan_to_num(pitch), np.nan_to_num(head)
    v = np.stack([per(np.cos(pitch) * np.cos(head)), per(np.cos(pitch) * np.sin(head)), per(np.sin(pitch))], 1)
    return per(p), v / np.linalg.norm(v, axis=1, keepdims=True), per(away)


def since(flag):
    """seconds since the flag was last true, infinite before the first time"""
    out, last = np.full(len(flag), np.inf), None
    for i, f in enumerate(flag):
        if f:
            last = i
        if last is not None:
            out[i] = i - last
    return out


def acts(depth, way, effort, start):
    """for each act: seconds at risk, seconds in which it starts, kind of moment"""
    n = len(depth)
    past = lambda k: np.r_[np.full(k, np.nan), depth[:-k]]
    on = np.arange(n) >= start
    out = {}
    # goes down
    risk = on & (depth <= 10) & (depth - past(10) < 1)
    act = np.zeros(n, bool)
    deep = depth >= 50
    for i in np.flatnonzero(deep & ~np.r_[False, deep[:-1]]):
        top = np.flatnonzero(depth[:i] <= 10)
        if len(top) and not deep[top[-1]:i].any():
            j = np.flatnonzero(risk[:top[-1] + 1])
            if len(j):
                act[j[-1]] = True
    out["goes down"] = risk, act & risk, (depth > 2) * 10 + np.digitize(since(deep), [300, 900 + 1e-9])
    # comes up
    risk = on & (depth >= 100) & (past(60) - depth < 30)
    act = np.zeros(n, bool)
    later = np.r_[depth[60:], np.full(60, np.nan)]
    top = depth <= 10
    for i in np.flatnonzero(top & ~np.r_[True, top[:-1]]):
        before = np.flatnonzero(top[:i])
        a = before[-1] if len(before) else 0
        j = np.flatnonzero((depth[a:i] >= 100) & (depth[a:i] - later[a:i] < 30))
        if len(j):
            act[a + j[-1]] = True
    out["comes up"] = risk, act & risk, (depth > 400) * 100 + (depth - past(60) >= 30) * 10 + np.digitize(since(top), [600, 1500, 2400])
    # turns and effort
    band = np.digitize(depth, [2, 10, 100, 400])
    kind = band * 10 + np.digitize(depth - past(10), [-10, -3, 3, 10])
    turn = np.full(n, np.nan)
    turn[:-10] = np.arccos(np.clip((way[:-10] * way[10:]).sum(1), -1, 1))
    total = np.r_[0, np.cumsum(effort)]
    work = np.full(n, np.nan)
    work[:-10] = (total[11:] - total[1:-10])[:n - 10] / 10
    for name, x in (("turns sharply", turn), ("swims harder", work)):
        big = np.zeros(n, bool)
        for b in range(5):
            here = on & (band == b) & np.isfinite(x)
            if here.any():
                big |= here & (x > np.percentile(x[here], 95))
        quiet = on & np.isfinite(x) & np.isfinite(past(10))
        recent = np.zeros(n, bool)
        for k in range(1, 11):
            recent |= np.r_[np.zeros(k, bool), big[:-k]]
        out[name] = quiet & ~recent, quiet & ~recent & big, kind
    return out


def windows(ends, W, n, back=False):
    w = np.zeros(n, bool)
    for e in ends:
        i = math.ceil(e)
        a, b = (math.floor(e) - W, math.floor(e)) if back else (i, i + W)
        w[max(a, 0):max(b, 0)] = True
    return w


def companion(tag, table):
    """codas of the wearer of another tag of the date which this table lacks, on this tag's clock. And own codas which another tag proves"""
    lacks, known = [], set()
    for other in table:
        if other == tag or other[:-1] != tag[:-1]:
            continue
        pair = [(a["on"], a["on"] - b["on"], i, j) for i, a in enumerate(table[tag]) for j, b in enumerate(table[other]) if same(a, b)]
        if len(pair) < 4:
            continue
        mid = np.median([x[1] for x in pair])
        pair = [x for x in pair if abs(x[1] - mid) <= 15]
        if len(pair) < 4:
            continue
        have = {x[3] for x in pair}
        t, off = np.array([x[0] - x[1] for x in pair]), np.array([x[1] for x in pair])
        known |= {x[2] for x in pair if table[other][x[3]]["own"] == "1.0"}
        for j, b in enumerate(table[other]):
            if b["own"] == "1.0" and j not in have:
                lacks.append(b["end"] + np.median(off[np.argsort(np.abs(t - b["on"]))[:5]]))
    return lacks, known


def tally(cells):
    """cells: (date, seconds after, acts after, other seconds, other acts) -> seen, expected, ratio, exact limits"""
    cells = [c for c in cells if c[1] and c[3]]
    if not cells:
        return dict(seen=0, exp=0., r=math.nan, lo=0., hi=math.inf, sa=0, so=0, other=0, dates=0)
    a, x, o, y = (np.array([c[i] for c in cells], float) for i in (1, 2, 3, 4))
    N, seen = x + y, int(x.sum())
    share = lambda r: r * a / (r * a + o)
    exp = float((N * share(1)).sum())

    def tail(r, up):
        d = np.ones(1)
        for n, q in zip(N.astype(int), share(r)):
            if n:
                d = np.convolve(d, binom.pmf(np.arange(n + 1), n, q))
        return d[seen:].sum() if up else d[:seen + 1].sum()

    def solve(f):
        lo, hi = math.log(1e-4), math.log(1e4)
        return math.exp(brentq(lambda v: f(math.exp(v)), lo, hi)) if f(math.exp(lo)) * f(math.exp(hi)) < 0 else None
    r = 0. if seen == 0 else solve(lambda r: (N * share(r)).sum() - seen) or math.inf
    lo = 0. if seen == 0 else solve(lambda r: tail(r, True) - .025) or 0.
    hi = solve(lambda r: tail(r, False) - .025) or math.inf
    by = {}
    for c, e in zip(cells, N * share(1)):
        by[c[0]] = by.get(c[0], 0) + e
    return dict(seen=seen, exp=exp, r=r, lo=lo, hi=hi, sa=int(a.sum()), so=int(o.sum()), other=int(y.sum()), dates=sum(v > 0 for v in by.values()), by=by)


def cells(name, tags, after, other, group=lambda t: t["tag"][:-1]):
    out = []
    for t in tags:
        risk, act, kind = t["acts"][name]
        A, B = risk & after(t), risk & other(t)
        for k in np.unique(kind[A]):
            a, b = A & (kind == k), B & (kind == k)
            out.append((group(t), a.sum(), (a & act).sum(), b.sum(), (b & act).sum()))
    return out


def show(text, d):
    print(f"  {text:66s} {d['sa']:6d} s after, {d['so']:6d} s like them; {d['seen']:3d} seen, {d['exp']:6.2f} expected, {d['other']} other acts, "
          f"{d['dates']} dates; ratio {d['r']:.2f} ({d['lo']:.2f} to {d['hi']:.2f})")


def main():
    table = codas(sys.argv[1])
    files = {re.search(r"sw\d\d_\d{3}[a-z]", f.name)[0]: f for d in sys.argv[2:] for f in sorted(Path(d).glob("*prh*.mat"))}
    tags = []
    for tag in sorted(files):
        if tag not in table:
            continue
        depth, way, effort = record(files[tag])
        t = dict(tag=tag, n=len(depth), depth=depth, codas=table[tag], acts=acts(depth, way, effort, ON.get(tag, 0)), name=table[tag][0]["name"])
        lacks, known = companion(tag, table)
        t["other"] = [c["end"] for c in table[tag] if (c["own"] == "0.0" if tag != "sw16_133b" else True) and c["end"] < len(depth)]
        t["start"] = [c["on"] for c in table[tag] if (c["own"] == "0.0" if tag != "sw16_133b" else True) and c["end"] < len(depth)]
        t["mine"] = [c["end"] for c in table[tag] if c["own"] == "1.0"]
        t["lacks"] = lacks
        t["known"] = len([i for i in known if table[tag][i]["own"] == "0.0"])
        tags.append(t)
    plan = [t for t in tags if t["tag"] != "sw16_133b"]
    print(f"{len(plan)} tags, {len({t['tag'][:-1] for t in plan})} dates, {sum(len(t['other']) for t in plan)} codas of others, {sum(t['known'] for t in plan)} with a tagged caller")
    named = sorted({t["name"] for t in plan if t["other"]})
    print(f"tags with a coda of another whale: {sum(bool(t['other']) for t in plan)}, on {len(named)} names of whales in the table: {', '.join(named)}")
    at = [t["depth"][int(min(c, t["n"] - 1))] for t in plan for c in t["other"]]
    print("codas of others by depth of the listener, to 2, 10, 100, 400 m and deeper:", np.bincount(np.digitize(at, [2, 10, 100, 400]), minlength=5))
    print("\nPart 1. The plan")
    for name, W in WINDOW.items():
        post = lambda t: windows(t["other"], W, t["n"])
        free = lambda t: ~windows(t["other"], W, t["n"]) & ~windows(t["lacks"], W, t["n"])
        near = lambda t: windows(t["other"], 5 * W, t["n"]) | windows(t["start"], 5 * W, t["n"], True)
        show(f"{name}, day", tally(cells(name, plan, post, free)))
        show(f"{name}, spell", tally(cells(name, plan, post, lambda t: free(t) & near(t))))
        pre = lambda t: windows(t["start"], W, t["n"], True) & ~post(t)
        show(f"{name}, before a coda, day", tally(cells(name, plan, pre, lambda t: free(t) & ~pre(t))))
    print("\nPart 2. What 'goes down' rests on (after the result)")
    name, W = "goes down", 120
    post = lambda t: windows(t["other"], W, t["n"])
    free = lambda t: ~windows(t["other"], W, t["n"]) & ~windows(t["lacks"], W, t["n"])
    near = lambda t: windows(t["other"], 5 * W, t["n"]) | windows(t["start"], 5 * W, t["n"], True)
    pre = lambda t: windows(t["start"], W, t["n"], True)
    show("spell, without the 120 s before a coda", tally(cells(name, plan, post, lambda t: free(t) & near(t) & ~pre(t))))
    show("spell, only the past: 120 to 600 s after the last coda", tally(cells(name, plan, post, lambda t: free(t) & windows(t["other"], 5 * W, t["n"]))))
    show("the same, and no coda within the next 120 s", tally(cells(name, plan, post, lambda t: free(t) & windows(t["other"], 5 * W, t["n"]) & ~pre(t))))
    show("day, without the 120 s before a coda", tally(cells(name, plan, post, lambda t: free(t) & ~pre(t))))
    show("day, one animal is one group", tally(cells(name, plan, post, free, lambda t: t["name"])))
    d = tally(cells(name, plan, post, free, lambda t: t["name"]))
    print("    expected by animal:", ", ".join(f"{k} {v:.2f}" for k, v in sorted(d["by"].items(), key=lambda x: -x[1]) if v > 0))
    for animal in sorted({t["name"] for t in plan}):
        if d["by"].get(animal, 0) > .3:
            show(f"day, without {animal}", tally(cells(name, [t for t in plan if t["name"] != animal], post, free)))
    v = [t for t in tags if t["tag"] == "sw16_133b"]
    if v:
        for t in v:
            t["acts"] = acts(*record(files["sw16_133b"]), 2343)
        for name, W in (("goes down", 120), ("comes up", 120), ("swims harder", 30)):
            post = lambda t: windows(t["other"], W, t["n"])
            free = lambda t: ~windows(t["other"], W, t["n"]) & ~windows(t["lacks"], W, t["n"])
            show(f"{name}, day, 133b added", tally(cells(name, tags, post, free)))


if __name__ == "__main__":
    main()
