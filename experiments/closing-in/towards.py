"""Does a sperm whale turn towards a neighbour that has just buzzed? (plan-towards.md)

    python3 towards.py rehearse OUT FOLDER     minutes in which no buzz of A is heard: how exact is a bearing, what would turns look like, and what does the count say of made-up buzzes put
                                               into them. Of the real ones only the number is read
    python3 towards.py cases OUT FOLDER        writes towards-cases.csv: who, when and on which side, not what B did
    python3 towards.py count OUT FOLDER        the answer, once

OUT: click lists of ../whale-minutes/listen.py, FOLDER: outputs of hear.py. Buzzes and whose they are: buzz-sides.csv"""

import collections
import csv
import datetime
import gzip
import pathlib
import sys

import numpy as np

import buzz_sides

HERE = pathlib.Path(__file__).resolve().parent
listen, lander = buzz_sides.listen, buzz_sides.lander
AWAY = 5, 95  # s before and after the start of the buzz in which B's way is read
LEAST, LONG = 12, 50  # clicks in each half, s that they span
APART = 15, 120  # degrees between A and B seen from the recorder
QUIET = 100, 190  # s to the next row of any whale, and since the end of the last one: so B's way in a calm minute shares nothing with its way after a buzz
LISTED = {"AMAR384": "BLE2018-384", "AMAR705": "BLE2019-705", "AMAR509": "SAV2018-509", "AMAR679": "SAV2019-679"}  # T-3287
SPEED, TURN = 1.4, 10  # m/s, s until a planted turn is made
FEW = .2  # of a full turn of every neighbour
EARLY, CLOSE = 210, 45  # calm minutes are taken from the same part of a recording, s, and the same distance between A and B, degrees
WIDER = 1.28  # intervals by days are too narrow where a few days hold most cases (T-2716, ../day-intervals)
PLACES = ("BLE", "SAV", "HAT", "JAX", "VAC", "WIL")


def rows():
    """Every buzz with a known whale, those less than 15 s apart once. And from when to when any row begins or ends, whosoever it is, with the buzzes that T-3287 lists"""
    known, any_ = collections.defaultdict(list), collections.defaultdict(list)
    sure = {(r["recorder"], r["recording"], round(float(r["second"]), 1)) for r in csv.DictReader(open(HERE / "look-south.csv")) if r["one"] + r["two"] == "BB"}
    for name in ("series.csv", "second/series.csv"):
        for r in csv.DictReader(open(HERE.parent / "buzz-ends-in-sound" / name)):
            unit, stamp = r["recording"].split(".")[:2]
            any_[LISTED[unit], stamp].append((float(r["start_s"]), float(r["end_s"])))
    for r in csv.DictReader(open(HERE / "buzz-sides.csv")):
        if r["recorder"].startswith(PLACES):
            key, t = (r["recorder"], r["recording"]), float(r["second"])
            any_[key].append((t, t + float(r["lasts"])))
            if r["owner"]:
                known[key].append((t, r["owner"], float(r["goes_on"]) if r["goes_on"] else np.nan, any((*key, round(t + k, 1)) in sure for k in (-.1, 0, .1))))
    for key, k in known.items():
        kept = []
        for t, w, g, c in sorted(k):
            if not any(w == w2 and t - t2 < 15 for t2, w2, *_ in kept):
                kept.append((t, w, g, c))
        known[key] = kept
    return known, any_


def ranges():
    """How far the whales are, m, from the minutes that have a range"""
    out, of = collections.defaultdict(list), {}
    for path in sorted((HERE.parent / "whale-minutes" / "whales").glob("*.csv.gz")):
        rec = path.name.removesuffix(".csv.gz")
        for r in csv.DictReader(gzip.open(path, "rt")):
            if r["range"]:
                out[rec].append(float(r["range"]))
                of[rec, r["recording"], r["bearing"]] = float(r["range"])
    return {k: np.array(v) for k, v in out.items()}, of


def followed(folder, out, rec, stamp):
    """Every whale of a recording: name, clicks, bearing of each click in degrees"""
    path = next((pathlib.Path(folder) / rec).glob(f"*.{stamp}.npz"))
    lists = list((pathlib.Path(out) / rec).glob(f"*.{stamp}*.npz"))
    if not lists:
        return []
    cal = listen.array(rec, stamp)
    with np.load(path) as z, np.load(lists[0]) as q:
        where, clicks, d = z["where"], z["clicks"], q["d"]
    d, u = lander.directions(d, cal, 11.8)
    t = d[:, 0].astype(float)
    found = []
    for whale in np.unique(where[:, 0]):
        c = clicks[clicks[:, 0] == whale, 1]
        if not len(c) or not len(t):
            continue
        k = np.clip(np.searchsorted(t, c), 1, len(t) - 1)
        k = np.where(np.abs(t[k - 1] - c) < np.abs(t[k] - c), k - 1, k)
        ok = np.abs(t[k] - c) < .002
        w = where[where[:, 0] == whale]
        at = np.stack([np.interp(c, w[:, 1], w[:, a]) for a in (2, 3, 4)], 1)
        ok &= (u[k] * at).sum(1) > np.cos(np.radians(3.5)) * np.linalg.norm(at, axis=1)
        a = np.degrees(np.unwrap(np.radians(lander.azel(u[k[ok]], cal["up"])[0]))) if ok.any() else np.array([])
        found.append((buzz_sides.bearing({"where": where}, whale, cal), c[ok], a))
    return found


def slope(t, a):
    """Degrees a minute"""
    x = t - t.mean()
    s = (x * a).sum() / (x * x).sum()
    r = a - a.mean() - s * x
    ok = np.abs(r) < 3 * max(np.median(np.abs(r)) / .6745, .1)
    x = t[ok] - t[ok].mean()
    return 60 * (x * a[ok]).sum() / (x * x).sum()


def halves(b, t):
    return (b[1] >= t - AWAY[1]) & (b[1] <= t - AWAY[0]), (b[1] >= t + AWAY[0]) & (b[1] <= t + AWAY[1])


def readable(b, t):
    """Are there clicks enough before and after t? Looks at no bearing"""
    return all(k.sum() >= LEAST and np.ptp(b[1][k]) >= LONG for k in halves(b, t))


def ways(b, t):
    """Slope of B's bearing before and after t"""
    return tuple(slope(b[1][k], b[2][k]) for k in halves(b, t))


def at(w, t):
    """Bearing of a whale at t, from its clicks of the 40 s around, else the nearest"""
    _, c, a = w
    k = np.abs(c - t) < 20
    return np.median(a[k]) if k.sum() >= 3 else a[np.abs(c - t).argmin()]


def apart(a, b, t):
    return (at(a, t) - at(b, t) + 180) % 360 - 180


def planted(b, t, side, before, rb, ra, draw):
    """How the slope after t would change if B, so far on its way, turned straight to where A is"""
    v = np.clip(np.radians(before) / 60 * rb, -SPEED, SPEED)  # across the line to the recorder, m/s
    along = draw.choice((-1, 1)) * np.sqrt(SPEED ** 2 - v ** 2)
    s = np.arange(0, AWAY[1] + 1.)
    x, y = rb + along * s, v * s  # B at (rb, 0), the recorder at 0
    d = np.radians(side)
    to = np.array([ra * np.cos(d), ra * np.sin(d)]) - (x[TURN], y[TURN])
    to = to / np.linalg.norm(to) * SPEED
    x2, y2 = np.r_[x[:TURN], x[TURN] + to[0] * (s[TURN:] - TURN)], np.r_[y[:TURN], y[TURN] + to[1] * (s[TURN:] - TURN)]
    change = np.degrees(np.unwrap(np.arctan2(y2, x2)) - np.unwrap(np.arctan2(y, x)))
    _, c, a = b
    k = (c >= t + AWAY[0]) & (c <= t + AWAY[1])
    return slope(c[k], a[k] + np.interp(c[k] - t, s, change))


def read(out, folder, real):
    """Calm minutes: one line for each A, B and time without a row of any whale near in which A clicks on: day, side of A, B's slopes before and after, after a planted turn, metres. The same where A falls silent for
    10 to 40 s and no row is near. And the buzzes of A in the same way, without the slopes unless `real`"""
    known, any_ = rows()
    far, of = ranges()
    draw = np.random.default_rng(3)
    calm, silent, buzzes = [], [], []
    for path in sorted(pathlib.Path(folder).glob("*/*.npz")):
        rec, stamp = path.parent.name, path.name.split(".")[1]
        if not rec.startswith(PLACES):
            continue
        whales = followed(folder, out, rec, stamp)
        day, busy = f"{rec} {stamp[:8]}", any_.get((rec, stamp), [])

        def calm_at(t):
            return not any(s - QUIET[0] < t < e + QUIET[1] for s, e in busy)

        def line(a, b, t, look=True):
            side = apart(a, b, t)
            if not APART[0] <= abs(side) <= APART[1] or not readable(b, t):
                return None
            rb, ra = (of.get((rec, stamp, w[0]), draw.choice(far[rec])) for w in (b, a))
            metres = np.sqrt(ra ** 2 + rb ** 2 - 2 * ra * rb * np.cos(np.radians(side)))
            found = dict(day=day, recording=stamp, a=a[0], b=b[0], t=t, side=side, metres=metres, sure=all((rec, stamp, w[0]) in of for w in (a, b)), rb=rb)
            if look:  # not for a real buzz before the count
                one, two = ways(b, t)
                found |= dict(one=one, two=two, turned=planted(b, t, side, one, rb, ra, draw))
            return found
        for a in whales:
            gap = np.diff(a[1])
            mute = [t for t in a[1][:-1][(gap >= 10) & (gap <= 40)] if calm_at(t) and np.sum((a[1] > t - 20) & (a[1] <= t)) >= 5]
            for b in whales:
                if a is b or not len(a[1]) or not len(b[1]):
                    continue
                for t in np.arange(max(a[1][0], b[1][0]) + 60, min(a[1][-1], b[1][-1]) - 59, 30):
                    if calm_at(t) and np.sum(np.abs(a[1] - t) < 20) >= 5:
                        calm.append(line(a, b, t))
                silent += [line(a, b, t) for t in mute]
                for t, w, stops, certain in known.get((rec, stamp), []):
                    if w == a[0]:
                        got = line(a, b, t, real)
                        buzzes.append(got and got | dict(stops=stops, certain=certain, first=not any(s < t - 1.5 and e >= t - AWAY[1] for s, e in busy)))
    return [r for r in calm if r], [r for r in silent if r], [r for r in buzzes if r]


def of(lines, name):
    return np.array([r[name] for r in lines], float)


def toward(lines, keep, after="two"):
    """What B's bearing does after t, positive towards A, degrees a minute, in two ways: less what it did before, and less the part of it that is kept in calm minutes. A whale that goes on towards A as
    before gives nothing in the first but something in the second, one whose way before was read wrong by chance the other way round"""
    side, one, two = np.sign(of(lines, "side")), of(lines, "one"), of(lines, after)
    return np.c_[side * (two - one), side * (two - keep * one)]


def kind(lines):
    """Four kinds of minutes: early or late in the recording, A and B close or far"""
    return 2 * (of(lines, "t") >= EARLY) + (np.abs(of(lines, "side")) > CLOSE)


def less_calm(h, c):
    """h: sums of the hits by kind (values, number), c: those of the calm minutes. Mean of the hits less that of calm minutes of the same kind"""
    n, m = h[..., 2], c[..., 2]
    everywhere = c[..., :2].sum(-2, keepdims=True) / m.sum(-1)[..., None, None]
    mean = np.where(m[..., None] > 0, c[..., :2] / np.maximum(m, 1)[..., None], everywhere)
    return (h[..., :2].sum(-2) - (n[..., None] * mean).sum(-2)) / n.sum(-1)[..., None]


def judge(hits, calm, full, draw, times=4000):
    """hits, calm: days, kinds, and degrees a minute in the two ways. As a share of a full turn, 95% by drawing days, made wider: a line for each way"""
    days = sorted({*hits[0], *calm[0]})
    number = {d: k for k, d in enumerate(days)}
    s = np.zeros((len(days), 2, 4, 3))
    for k, (names, what, x) in enumerate((hits, calm)):
        np.add.at(s, ([number[d] for d in names], k, np.asarray(what, int)), np.c_[x, np.ones(len(x))])
    b = s[draw.integers(len(days), size=(times, len(days)))].sum(1)
    b = b[b[:, 0, :, 2].sum(1) > 0]
    middle = less_calm(*s.sum(0)) / full
    low, high = np.percentile(less_calm(b[:, 0], b[:, 1]), [2.5, 97.5], axis=0) / full
    return np.c_[middle, middle - WIDER * (middle - low), middle + WIDER * (high - middle)]


def words(v, *pure):
    """Both ways must agree, and a turn must keep its sign in the purest cases"""
    low, high, sign = v[:, 1].min(), v[:, 2].max(), np.array([x[:, 0] for x in pure])
    if low > 0 and (sign > 0).all():
        return "on balance they turn towards it"
    if high < 0 and (sign < 0).all():
        return "on balance they turn away from it"
    return "no prompt turning towards it on balance" if high < FEW else "cannot be told"


def main(what, out, folder):
    calm, silent, buzzes = read(out, folder, what == "count")
    if what == "cases":
        with open(HERE / "towards-cases.csv", "w", newline="") as f:
            o = csv.writer(f, lineterminator="\n")
            o.writerow("recorder recording a b second side metres_known metres a_stops".split())
            o.writerows([r["day"].split()[0], r["recording"], r["a"], r["b"], f"{r['t']:.1f}", f"{r['side']:.0f}", "yes" if r["sure"] else "by lot", f"{r['metres']:.0f}", "" if np.isnan(r["stops"]) else "yes" if r["stops"] <= .25 else "no"] for r in buzzes)
        return print(len(buzzes), "cases,", len({(r["day"], r["recording"], r["a"], round(r["t"], 1)) for r in buzzes}), "buzzes")
    draw = np.random.default_rng(1)
    keep = np.sum(of(calm, "one") * of(calm, "two")) / np.sum(of(calm, "one") ** 2)
    plain, turned = toward(calm, keep), toward(calm, keep, "turned")
    full = (turned - plain)[:, 0].mean()  # the same in both ways
    names = np.array([r["day"] for r in calm])
    base = names, kind(calm), plain
    print(f"Calm minutes, A clicks on, no row of any whale from {QUIET[1]} s before to {QUIET[0]} s after: {len(calm)} on {len(set(names))} days, {len({(r['day'], r['recording']) for r in calm})} recordings")
    print(f"   B's bearing changes by {np.median(np.abs(of(calm, 'one'))):.1f} degrees a minute (middle), {keep:.0%} of it is kept. What is left scatters by {plain[:, 1].std():.2f}, the difference of both halves by {plain[:, 0].std():.2f}")
    print(f"   had every B turned straight to A at {SPEED} m/s: {full:+.2f} degrees a minute more. B is {', '.join(f'{x:.0f}' for x in np.percentile(of(calm, 'rb'), [10, 50, 90]))} m from the recorder (10, 50, 90%)")
    print(f"Buzzes of A with a neighbour B: {len(buzzes)} on {len({r['day'] for r in buzzes})} days, {np.mean([r['day'].startswith('BLE') for r in buzzes]):.0%} at Blake Escarpment. A's usual clicks stop in {sum(r['stops'] <= .25 for r in buzzes)}, both readers call it certain in {sum(r['certain'] for r in buzzes)}")
    print(f"   metres from A to B, where both are known ({sum(r['sure'] for r in buzzes)}): " + ", ".join(f"{x:.0f}" for x in np.percentile([r["metres"] for r in buzzes if r["sure"]], [10, 50, 90])))

    def say(name, lines, values):
        if len(lines) < 30:
            return print(f"   {name}: {len(lines)}, too few")
        v = judge(([r["day"] for r in lines], kind(lines), values), base, full, draw)
        print(f"   {name}: {len(lines)} on {len({r['day'] for r in lines})} days. After less before {v[0, 0]:.0%} of a full turn towards A ({v[0, 1]:.0%} to {v[0, 2]:.0%}), beyond what is kept {v[1, 0]:.0%} ({v[1, 1]:.0%} to {v[1, 2]:.0%})")
        return v
    say("A falls silent for 10 to 40 s without a row", silent, toward(silent, keep))
    if what == "rehearse":
        many = collections.Counter(r["day"] for r in buzzes)
        by = {d: np.flatnonzero(names == d) for d in set(names)}
        coming = np.sign(of(calm, "side")) * of(calm, "one") > .5
        for share in (0, .1, .15, .2, .3, .5, "already on their way to A, none turns"):
            said, middle = collections.Counter(), []
            for _ in range(200):
                days, hits, what_ = [], [], []
                for d, n in many.items():
                    some = by.get(d, by[names[draw.integers(len(names))]])
                    if isinstance(share, str):
                        some = some[coming[some]] if coming[some].any() else np.flatnonzero(coming)
                    for k in draw.choice(some, n):
                        days.append(d)
                        what_.append(base[1][k])
                        hits.append((turned if not isinstance(share, str) and draw.random() < share else plain)[k])
                days, what_, hits = np.array(days), np.array(what_), np.array(hits)
                v = judge((days, what_, hits), base, full, draw, 400)
                pure = [judge((days[k], what_[k], hits[k]), base, full, draw, 2) for k in (draw.permutation(len(days))[:n] for n in (sum(r["first"] for r in buzzes), sum(r["certain"] and r["stops"] <= .25 for r in buzzes)))]
                said[words(v, *pure)] += 1
                middle.append(v)
            m = np.mean(middle, 0)
            print(f"   made-up buzzes, {share if isinstance(share, str) else f'{share:.0%} of the neighbours turn'}: read as {m[0, 0]:.0%} and {m[1, 0]:.0%}. " + ", ".join(f"{w} {n / 2:.0f}%" for w, n in said.most_common()))
        return
    hits, got = toward(buzzes, keep), {}
    for name, ok in (("All buzzes with a neighbour", lambda r: True), ("no buzz of any whale in the 95 s before", lambda r: r["first"]), ("both readers call it certain, and A's usual clicks stop", lambda r: r["certain"] and r["stops"] <= .25), ("both readers call it certain", lambda r: r["certain"]), ("15 to 45 degrees apart", lambda r: abs(r["side"]) <= CLOSE), ("45 to 120 degrees apart", lambda r: abs(r["side"]) > CLOSE), ("both distances known, 1,000 m apart or less", lambda r: r["sure"] and r["metres"] <= 1000), ("both distances known, more than 1,000 m", lambda r: r["sure"] and r["metres"] > 1000), ("Blake Escarpment", lambda r: r["day"].startswith("BLE")), ("elsewhere", lambda r: not r["day"].startswith("BLE"))):
        k = np.array([ok(r) for r in buzzes])
        got[name] = say(name, [r for r, x in zip(buzzes, k) if x], hits[k])
    first, *pure = list(got.values())[:3]
    print("VERDICT: " + words(first, *pure))
    side = [np.sign(of(k, "side")) * of(k, "one") for k in (buzzes, calm)]
    v = judge(([r["day"] for r in buzzes], kind(buzzes), np.c_[side[0], side[0]]), (names, base[1], np.c_[side[1], side[1]]), full, draw)[0]
    print(f"   the 90 s BEFORE the buzz: B moves towards A by {v[0]:.0%} of a full turn more than in calm minutes ({v[1]:.0%} to {v[2]:.0%})")
    print(f"   scatter of after less before: {hits[:, 0].std():.2f} after a buzz, {plain[:, 0].std():.2f} in calm minutes")
    visit, last = {}, None  # days no more than 3 apart
    for d in sorted({r["day"] for r in buzzes}):
        rec, date = d.split()
        now = datetime.date(int(date[:4]), int(date[4:6]), int(date[6:]))
        visit[d] = visit[last[0]] if last and last[1] == rec and (now - last[2]).days <= 3 else len(set(visit.values()))
        last = d, rec, now
    without = []
    for n in set(visit.values()):
        k = np.array([visit[r["day"]] != n for r in buzzes])
        without.append(judge(([r["day"] for r, x in zip(buzzes, k) if x], kind(buzzes)[k], hits[k]), base, full, draw, 2)[:, 0])
    without = np.array(without)
    print(f"   without any one of {len(without)} visits: {without[:, 0].min():.0%} to {without[:, 0].max():.0%}, and {without[:, 1].min():.0%} to {without[:, 1].max():.0%}")


if __name__ == "__main__":
    main(*sys.argv[1:])
