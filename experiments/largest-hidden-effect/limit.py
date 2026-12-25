"""How large an effect of one whale's coda on another whale's next move can the open Dominica tags still hide?

  python limit.py structure CODAS.csv DIR...           counts only: calls, minutes, acts. Never an act beside a real call
  python limit.py made-up   CODAS.csv DIR... [tries]   intervals tried on calls moved to other times, with planted answers
  python limit.py more      CODAS.csv DIR... [tries]   the same without an answer, with these tags 1, 2, 4 and 8 times over
  python limit.py score     CODAS.csv DIR...           the real calls, once
DIR: folders with the prh files of S06. The rules are in plan.md."""
import collections
import csv
import glob
import sys
from pathlib import Path

import numpy as np
from scipy.stats import t as student

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import s06  # noqa: E402

MONTH = {"מרץ": "03", "מאי": "05"}
# seconds before which the tag was not yet on the whale: experiments/behaviour-labels/deployments.csv
START = {"sw14_106a": 9925, "sw14_114a": 3050, "sw14_119a": 697, "sw15_078b": 642, "sw15_091b": 5373}
SHARE = ((2, .35), (200, .91), (400, .82), (9999, 0.))  # share of calls listed by depth, T-1653
ACTS = ("goes down", "comes up", "turns sharply", "swims harder")
WINDOW = {"goes down": 120, "comes up": 120, "turns sharply": 30, "swims harder": 30}
OTHER = {"goes down": 300, "comes up": 300, "turns sharply": 10, "swims harder": 10}
SPELL, BOUT = 5, 120   # a calling spell reaches five windows to each side of a call


def smooth(x, w):
    c = np.cumsum(np.vstack([np.zeros((1, x.shape[1])), x]), 0)
    i, h, n = np.arange(len(x)), w // 2, len(x)
    a, b = np.clip(i - h, 0, n), np.clip(i + h + 1, 0, n)
    return (c[b] - c[a]) / (b - a)[:, None]


def movement(file):
    """one value a second: depth, direction of the body, effort"""
    m = s06.loadmat(file, variable_names=["p", "pitch", "head", "fs", "Aw", "A"])
    fs, p = float(np.ravel(m["fs"])[0]), np.ravel(m["p"]).astype(float)
    n, A = int(len(p) / fs), np.nan_to_num(np.asarray(m["Aw"] if "Aw" in m else m["A"], float))
    if np.median(np.linalg.norm(A, axis=1)) > 5:
        A = A / 9.81
    pitch, head = np.nan_to_num(np.ravel(m["pitch"])), np.nan_to_num(np.ravel(m["head"]))
    effort = np.abs(A - smooth(A, int(10 * fs))).sum(1)
    sec = (np.arange(len(p)) / fs).astype(int)
    ok = sec < n
    size = np.bincount(sec[ok], minlength=n)
    mean = lambda v: np.bincount(sec[ok], v[ok], n) / size
    axis = np.c_[mean(np.cos(pitch) * np.cos(head)), mean(np.cos(pitch) * np.sin(head)), mean(np.sin(pitch))]
    return mean(p), axis / np.maximum(np.linalg.norm(axis, axis=1, keepdims=True), 1e-9), mean(effort)


def ahead(x, k, fill):
    return np.r_[x[k:], np.full(k, fill)]


def back(x, k, fill):
    return np.r_[np.full(k, fill), x[:-k]]


def since(flag):
    """seconds since flag was last true; a large number before the first time"""
    i = np.arange(len(flag))
    last = np.maximum.accumulate(np.where(flag, i, -10**6))
    return i - last


def acts(p, axis, effort, start):
    """for each act: seconds at risk, seconds at which it starts, and the kind of moment (stratum) of each second"""
    n, out = len(p), {}
    i = np.arange(n)
    on = i >= start + 10
    drop10, rise60 = p - back(p, 10, np.nan), back(p, 60, np.nan) - p
    up, deep = p <= 10, p >= 50
    # goes down: the last second of "not sinking" before it leaves the top 10 m for 50 m or more
    still = up & (drop10 < 1)
    ev = np.zeros(n, bool)
    state, last = None, None                      # last still second in this stay
    for s in range(n):
        if still[s]:
            last = s
        if up[s]:
            state = "up"
        elif deep[s] and state == "up":
            if last is not None:
                ev[last] = True
            state, last = "down", None
    stay = since(deep)                            # time since it was last at 50 m or deeper
    out["goes down"] = (on & still, ev, (p > 2) * 1 + 2 * np.digitize(stay, (300, 900)))
    # comes up: the last second at 100 m or deeper with less than 30 m of rise in the next minute, before it reaches 10 m
    level = (p >= 100) & (p - ahead(p, 60, np.inf) < 30)
    ev = np.zeros(n, bool)
    state, last = None, None
    for s in range(n):
        if level[s]:
            last, state = s, "down"
        elif up[s] and state == "down":
            ev[last], state = True, None
    risk = on & (p >= 100) & (rise60 < 30)
    out["comes up"] = (risk, ev, (p >= 400) * 1 + 2 * (rise60 <= -30) + 4 * np.digitize(since(up), (600, 1500, 2400)))
    # turns sharply, swims harder: the next 10 s are among the top 5% of this whale at this depth
    turn = np.degrees(np.arccos(np.clip((axis * np.vstack([axis[10:], np.tile(axis[-1], (10, 1))])).sum(1), -1, 1)))
    c = np.r_[0, np.cumsum(effort)]
    hard = (c[np.minimum(i + 10, n)] - c[i]) / 10
    good = on & (i < n - 40)
    place = np.digitize(p, (2, 10, 100, 400))
    trend = np.digitize(np.nan_to_num(drop10), (-10, -3, 3, 10))
    for name, x in (("turns sharply", turn), ("swims harder", hard)):
        high = np.zeros(n, bool)
        for k in range(5):
            j = good & (place == k)
            if j.sum() > 200:
                high[j] = x[j] > np.quantile(x[j], .95)
        calm = since(high) > 0
        quiet = back(since(high), 1, 0) >= 10     # the ten seconds before held no such moment
        out[name] = (good & quiet, high & quiet & ~(calm), place + 5 * trend)
    return out


def load(codas, folders):
    files = {s06.tag_of(f): f for d in folders for f in sorted(glob.glob(d + "/*prh1*.mat"))}
    T = {}
    for r in csv.DictReader(open(codas, encoding="utf-8")):
        if not r["Focal"]:                        # sw16_133b: the table does not say which calls are the wearer's
            continue
        d = r["Date"].split("-")
        tag = f"sw{d[2][2:]}_{r['Tag'][2:]}"
        n = int(float(r["nClicks"]))
        t = T.setdefault(tag, dict(tag=tag, date=f"{d[2]}-{MONTH.get(d[1], d[1])}-{d[0]}", codas=[]))
        t["codas"].append((float(r["TsTo"]), float(r["Duration"] or 0), float(r["Focal"]) == 1, n,
                           [float(r[f"ICI{k}"] or 0) for k in range(1, min(n, 40))]))
    out = []
    for tag in sorted(T):
        t = T[tag]
        if tag not in files:
            print("no movement file:", tag)
            continue
        p, axis, effort = movement(files[tag])
        t["n"], t["start"], t["p"] = len(p), START.get(tag, 0), p
        t["acts"] = acts(p, axis, effort, t["start"])
        t["calls"] = np.array(sorted(a + b for a, b, own, *_ in t["codas"] if not own and t["start"] <= a + b < len(p)))
        out.append(t)
    named(out)
    return out


def named(tags):
    """codas of a companion that wears a tag, on this tag's clock: listed here too (same gaps), or only there"""
    for b in tags:
        b["known"], b["unlisted"] = [], []
        for a in tags:
            if a is b or a["date"] != b["date"]:
                continue
            same = [(x[0], x[0] - y[0], x[2], y[2]) for x in a["codas"] for y in b["codas"] if x[3] == y[3] >= 4
                    and max(abs(g - h) for g, h in zip(x[4], y[4])) < .002]
            if len(same) < 4:
                continue
            s = np.array([(x[0], x[1]) for x in same])
            s = s[abs(s[:, 1] - np.median(s[:, 1])) < 15]     # 15 s: the record of 091a skips 11 s
            for t0, dur, own, *_ in a["codas"]:
                if own:
                    near = s[np.argsort(abs(s[:, 0] - t0))[:5], 1]
                    here = t0 - np.median(near)
                    if not b["start"] <= here < b["n"]:
                        continue
                    hit = [y for y in b["codas"] if abs(y[0] - here) < 3]
                    if any(not y[2] for y in hit):
                        b["known"].append((here + dur, a["tag"], t0))
                    elif not hit:
                        b["unlisted"].append(here + dur)


def after(calls, n, w):
    """true for the w seconds after the end of any call"""
    d = np.zeros(n + w + 3, int)
    c = np.floor(np.asarray(calls, float)).astype(int) + 1
    c = c[(c >= 0) & (c < n)]
    np.add.at(d, c, 1)
    np.add.at(d, c + w, -1)
    return np.cumsum(d)[:n] > 0


def table(tags, act, w, calls=None, mirror=False, spell=False, extra=None):
    """rows (date, exposed seconds, other seconds, acts exposed, other acts), one for each whale and kind of moment"""
    rows = []
    for k, t in enumerate(tags):
        if act not in t["acts"]:
            continue
        risk, ev, kind = t["acts"][act]
        n = t["n"]
        c = t["calls"] if calls is None else calls[k]
        if mirror:
            ex = after(n - 1 - np.asarray(c, float), n, w)[::-1]
        else:
            ex = after(c, n, w)
        use = risk.copy()
        if calls is None:
            use &= ex | ~after(t["unlisted"], n, w)
        if spell:
            use &= ex | after(c, n, SPELL * w) | after(n - 1 - np.asarray(c, float), n, SPELL * w)[::-1]
        m = kind.max() + 1
        ev = ev & use if extra is None else ((ev | extra[k][0]) & ~extra[k][1]) & use
        e, u = np.bincount(kind[use & ex], minlength=m), np.bincount(kind[use & ~ex], minlength=m)
        a, b = np.bincount(kind[ev & ex], minlength=m), np.bincount(kind[ev & ~ex], minlength=m)
        for j in np.flatnonzero((e > 0) & (u > 0)):
            rows.append((t["date"], e[j], u[j], a[j], b[j]))
    return rows


def ratio(rows):
    """how many times as often: estimate, 95% limits, acts seen after calls, acts expected, dates"""
    rows = [r for r in rows if r[3] + r[4] > 0]
    if not rows:
        return dict(est=np.nan, low=0., high=np.inf, seen=0, expected=0., dates=0)
    date = np.array([r[0] for r in rows])
    e, u, a, b = np.array([r[1:] for r in rows], float).T
    N, seen = a + b, a.sum()
    prob = lambda th, k=slice(None): th * e[k] / (th * e[k] + u[k])

    def solve(f, lo=1e-4, hi=1e4):
        """f rises with the ratio; where does it cross zero?"""
        if f(lo) > 0:
            return 0.
        if f(hi) < 0:
            return np.inf
        for _ in range(60):
            mid = np.sqrt(lo * hi)
            lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
        return np.sqrt(lo * hi)

    def tail(th):
        """chance of at most, and of at least, the acts seen"""
        q = prob(th)
        if N.sum() > 300 and seen > 30:
            m, s = (N * q).sum(), np.sqrt((N * q * (1 - q)).sum())
            from scipy.stats import norm
            return norm.cdf((seen + .5 - m) / s), norm.sf((seen - .5 - m) / s)
        d = np.ones(1)
        for size, x in zip(N.astype(int), q):
            for _ in range(size):
                d = np.r_[d * (1 - x), 0] + np.r_[0, d * x]
        k = int(seen)
        return d[:k + 1].sum(), d[k:].sum()

    est = solve(lambda th: (N * prob(th)).sum() - seen)
    high = solve(lambda th: .025 - tail(th)[0])
    low = 0. if seen == 0 else solve(lambda th: tail(th)[1] - .025)
    expected = N * e / (e + u)
    days = [d for d in np.unique(date) if expected[date == d].sum() > 0]
    # whole dates left out in turn, when there is enough to do so
    if seen >= 10 and len(days) >= 5 and 0 < est < np.inf:
        logs = []
        for d in days:
            k = date != d
            x = solve(lambda th: (N[k] * prob(th, k)).sum() - a[k].sum())
            logs.append(np.log(min(max(x, 1e-3), 1e3)))
        logs, g = np.array(logs), len(days)
        half = student.ppf(.975, g - 1) * np.sqrt((g - 1) / g * ((logs - logs.mean()) ** 2).sum())
        low, high = min(low, est * np.exp(-half)), max(high, est * np.exp(half))
    return dict(est=est, low=low, high=high, seen=int(seen), expected=expected.sum(), dates=len(days))


def show(r):
    return f"{r['est']:5.2f} ({r['low']:.2f} to {r['high']:.2f}), {r['seen']} seen, {r['expected']:.1f} expected, {r['dates']} dates"


def bouts(c):
    c = np.sort(c)
    return np.split(c, np.flatnonzero(np.diff(c) > BOUT) + 1) if len(c) else []


def move(t, rng):
    """each bout of calls goes to another moment of the same whale at a like depth, 10 minutes away or more"""
    n, p, new = t["n"], t["p"], []
    group = np.digitize(p, (2, 10, 100, 400))
    for b in bouts(t["calls"]):
        s = int(b[0])
        ok = np.flatnonzero(group == group[min(s, n - 1)])
        ok = ok[(ok >= t["start"]) & (abs(ok - s) >= 600)]
        if len(ok):
            new.append(b - b[0] + rng.choice(ok))
    c = np.concatenate(new) if new else np.zeros(0)
    return np.sort(c[c < n])


def made_up(tags, tries, seed=20261224):
    """calls moved in time cannot be answered. An answer of known size is planted. Does the interval hold it?"""
    cases = [("no answer", 1, {}), ("twice", 2, {}), ("three times", 3, {}), ("five times", 5, {}),
             ("three times on half of the dates", 3, dict(half=True)),
             ("three times, calls near the surface not listed", 3, dict(hide=True)),
             ("no answer, but acts 3 times as often for 10 min around calls", 1, dict(mood=3)),
             ("no answer, but acts 3 times rarer for 10 min around calls", 1, dict(mood=1 / 3))]
    for act in ACTS:
        w = WINDOW[act]
        print(f"\n{act}, {w} s. Comparison: D whole day, S same calling spell. Limits as in the plan")
        for name, size, how in cases:
            rng = np.random.default_rng(seed)
            got = collections.defaultdict(list)
            truth = []
            for _ in range(tries):
                calls = [move(t, rng) for t in tags]
                days = sorted({t["date"] for t in tags})
                answer = set(rng.permutation(days)[:len(days) // 2]) if how.get("half") else set(days)
                extra, w1, w0 = [], 0, 0
                for t, c in zip(tags, calls):
                    n = t["n"]
                    add, cut = np.zeros(n, bool), np.zeros(n, bool)
                    if act in t["acts"]:
                        risk, ev, kind = t["acts"][act]
                        ex = after(c, n, w)
                        rate = np.bincount(kind[risk & ev]) if (risk & ev).any() else np.zeros(1)
                        rate = np.r_[rate, np.zeros(kind.max() + 1 - len(rate))] / np.maximum(np.bincount(kind[risk], minlength=kind.max() + 1), 1)
                        th = size if t["date"] in answer else 1
                        if th > 1:
                            add |= ex & risk & (rng.random(n) < (th - 1) * rate[kind])
                        w1 += (rate[kind] * (ex & risk)).sum() * th
                        w0 += (rate[kind] * (ex & risk)).sum()
                        if "mood" in how:
                            near = after(c, n, 600) | after(n - 1 - c, n, 600)[::-1]
                            if how["mood"] > 1:
                                add |= near & risk & (rng.random(n) < (how["mood"] - 1) * rate[kind])
                            else:
                                cut |= near & (rng.random(n) > how["mood"])
                    extra.append((add, cut))
                truth.append(w1 / w0 if w0 else size)
                if how.get("hide"):
                    kept = []
                    for t, c in zip(tags, calls):
                        b = [x for x in bouts(c) if rng.random() < next(s for z, s in SHARE if t["p"][int(x[0])] <= z) or t["p"][int(x[0])] > 400]
                        kept.append(np.concatenate(b) if b else np.zeros(0))
                    calls = kept
                for key, spell in (("D", False), ("S", True)):
                    got[key].append(ratio(table(tags, act, w, calls, spell=spell, extra=extra)))
            line = f"  {name:62s} true {np.mean(truth):.2f}"
            for key in "DS":
                g, tr = got[key], np.array(truth)
                lo, hi = np.array([x["low"] for x in g]), np.array([x["high"] for x in g])
                line += (f" | {key}: ratio {np.median([x["est"] for x in g]):.2f}, holds {np.mean((lo <= tr) & (tr <= hi)):.0%}, too low {np.mean(hi < tr):.0%}, low>1 {np.mean(lo > 1):.0%}, "
                         f"upper {np.median(hi):.1f} ({np.sort(hi)[len(hi) // 10]:.1f}-{np.sort(hi)[-1 - len(hi) // 10]:.1f}), <2 {np.mean(hi < 2):.0%}, <5 {np.mean(hi < 5):.0%}")
            g = [max(a["high"], b["high"]) for a, b in zip(got["D"], got["S"])]
            rise = np.mean([min(a["low"], b["low"]) > 1 for a, b in zip(got["D"], got["S"])])
            line += f" | both low>1 {rise:.0%}, larger upper {np.median(g):.1f}, too low {np.mean(np.array(g) < truth):.0%}, <2 {np.mean(np.array(g) < 2):.0%}, <5 {np.mean(np.array(g) < 5):.0%}"
            print(line, flush=True)


def more(tags, tries, seed=7):
    """how far down could the upper limit go with more days like these, if nobody answers?"""
    for act in ACTS:
        for k in (1, 2, 4, 8):
            rng, top = np.random.default_rng(seed), []
            herd = [dict(t, date=f"{t['date']}#{j}") for j in range(k) for t in tags]
            for _ in range(tries):
                calls, none = [move(t, rng) for t in herd], [(False, np.zeros(t["n"], bool)) for t in herd]
                top.append(max(ratio(table(herd, act, WINDOW[act], calls, spell=s, extra=none))["high"] for s in (False, True)))
            top = np.sort(top)
            print(f"{act}, {k} x the tags ({k * len({t['date'] for t in tags})} dates): middle upper limit {np.median(top):.2f}, "
                  f"<2 {np.mean(top < 2):.0%}, <5 {np.mean(top < 5):.0%}", flush=True)


def structure(tags):
    print("tag, date, hours on the whale, codas of others, companion with a tag listed here / only there")
    for t in tags:
        print(f"{t['tag']} {t['date']} {(t['n'] - t['start']) / 3600:.1f} h, {len(t['calls'])} calls, {len(bouts(t['calls']))} bouts, "
              f"{len(t['known'])} known, {len(t['unlisted'])} only there; acts at risk:",
              {a: int((t["acts"][a][0] & t["acts"][a][1]).sum()) for a in t["acts"]})
    for act in ACTS:
        for spell in (False, True):
            rows = table(tags, act, WINDOW[act], spell=spell)
            day = collections.Counter()
            for d, e, u, a, b in rows:
                day[d] += (a + b) * e / (e + u)
            tot = sum(day.values())
            x = np.array(list(day.values()))
            print(f"{act}, {'spell' if spell else 'day'}: {sum(r[1] for r in rows) / 60:.0f} min after calls, {sum(r[2] for r in rows) / 60:.0f} min like them, "
                  f"{sum(r[3] + r[4] for r in rows)} acts in all, expected after calls {tot:.1f}, {sum(v > 0 for v in day.values())} dates, "
                  f"worth {tot ** 2 / max((x ** 2).sum(), 1e-9):.1f} equal dates, largest {max(day, key=day.get)} {max(x) / tot if tot else 0:.0%}")


def score(tags):
    for act in ACTS:
        w = WINDOW[act]
        print(f"\n{act}, {w} s after a call")
        a, b = ratio(table(tags, act, w)), ratio(table(tags, act, w, spell=True))
        print("  like moments of the day    ", show(a))
        print("  like moments of the spell  ", show(b))
        top = max(a["high"], b["high"])
        few = min(a["dates"], b["dates"]) < 5
        word = "the recordings cannot tell (fewer than five dates)" if few else "a doubling is excluded" if top < 2 else "five times is excluded, a doubling is not" if top < 5 else "the recordings cannot tell"
        print(f"  UPPER LIMIT {top:.2f}: {word}. Rise shown: {'yes' if min(a['low'], b['low']) > 1 else 'no'}")
        used = sum(r[1] for r in table(tags, act, w) if r[3] + r[4] > 0)
        usual = a["expected"] / used * w if used else np.nan
        print(f"  usual: {100 * usual:.1f} in 100 windows of {w} s. The limit leaves room for {100 * usual * (top - 1):.1f} more in 100 windows")
        print("  the time before a call     ", show(ratio(table(tags, act, w, mirror=True))))
        print(f"  {OTHER[act]:3d} s after               ", show(ratio(table(tags, act, OTHER[act]))))
        known = [np.array([x[0] for x in t["known"]]) for t in tags]
        print("  caller wears a tag         ", show(ratio(table(tags, act, w, known))))
        mine = {t["tag"]: t for t in tags}

        def busy(name, t0):
            """did the caller start the same act itself, within one window of its call?"""
            ev = mine[name]["acts"][act][1]
            return ev[max(0, int(t0) - w):int(t0) + w + 1].any()
        still = [np.array([x[0] for x in t["known"] if not busy(x[1], x[2])]) for t in tags]
        print(f"  and did not do the same    ", show(ratio(table(tags, act, w, still))), f"; {sum(map(len, still))} of {sum(map(len, known))} calls")
        for d in sorted({t["date"] for t in tags}):
            rows = [r for r in table(tags, act, w) if r[0] == d]
            print(f"    {d}: {sum(r[3] for r in rows)} seen, {sum((r[3] + r[4]) * r[1] / (r[1] + r[2]) for r in rows):.2f} expected; "
                  f"without it {show(ratio([r for r in table(tags, act, w) if r[0] != d]))}")


def main():
    what, codas = sys.argv[1:3]
    rest = sys.argv[3:]
    tries = int(rest.pop()) if rest[-1].isdigit() else 200
    tags = load(codas, rest)
    {"structure": structure, "made-up": lambda t: made_up(t, tries), "more": lambda t: more(t, tries), "score": score}[what](tags)


if __name__ == "__main__":
    main()
