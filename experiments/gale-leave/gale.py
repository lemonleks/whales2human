"""Are sperm whales heard less than usual in the calm hours of the three days after a gale?

python3 -I gale.py TABLES WIND count            structure only: nothing about whales after a gale
python3 -I gale.py TABLES WIND trials N SEED    the whale record moved by weeks or years against the wind, planted changes
python3 -I gale.py TABLES WIND score            the one score
TABLES: folder with the CSV files of https://zenodo.org/records/10017459
WIND: folder with one ERA5 file per recorder (HZ.json ... HAT.json). Rules: plan.md
"""
import json
import os
import sys

import numpy as np

SITES = "HZ OC NC BC WC NFC HAT".split()          # the seven northern recorders, columns 1 to 7
DOLPHINS = ["ShortBeakedCommonDolphin", "RissoGg1", "RissoGg2", "ShortFinnedPilotWhale"]
BEAKED = ["Cuvier", "Gervais", "Sowerby", "True"]
GALE, STRONG = 15.0, 17.2     # wind at 10 m height, m/s
EDGES = [5.0, 7.5, 10.0]      # wind classes; hours of 10 m/s or more are not scored
JOIN = 24                     # gale hours up to 24 h apart are one gale
SPAN = 72                     # calm hours up to 72 h from a gale are "before" or "after"
REACH = 30                    # usual value: calm hours within 30 days on both sides
LEAST = 72                    # pieces (6 h) needed after a gale
USUAL_LEAST = 144             # pieces (12 h) needed for a usual value
DRAWS = 2000
H = 1095 * 24
WINTERS = [(0, 426), (426, 791), (791, 1095)]     # days: to 30 June 2017, to 30 June 2018, to the end


def table(folder, name):
    rows = np.full((H * 12, 7), np.nan, np.float32)
    with open(os.path.join(folder, name + "_5minBin.csv")) as f:
        f.readline()
        for i, line in enumerate(f):
            rows[i] = [float(c) if c not in ("", "NaN") else np.nan for c in line.rstrip("\r\n").split(",")[1:8]]
    return rows.T


def hourly(x):
    return x.reshape(7, H, 12).sum(2).astype(float)


class Whales:
    """Pieces per hour that can be scored (n) and that hold a kind of click."""

    def __init__(self, folder):
        sperm = table(folder, "SpermWhale")
        dolphins = [table(folder, k) for k in DOLPHINS]
        beaked = [table(folder, k) for k in BEAKED]
        rec = ~np.isnan(sperm)
        for k in dolphins + beaked:
            rec &= ~np.isnan(k)
        dol = sum(np.nan_to_num(k) for k in dolphins) > 0
        near = dol.copy()
        near[:, 1:] |= dol[:, :-1]
        near[:, :-1] |= dol[:, 1:]
        free = rec & ~near
        s = np.nan_to_num(sperm)
        half = np.array([np.median(r[r > 0]) for r in s])[:, None]
        self.rec_share, self.free_share = rec.mean(1), free.sum(1) / rec.sum(1)
        self.n = hourly(free)
        self.kinds = {
            "sperm": hourly(free & (s > 0)),
            "loud": hourly(free & (s >= half)),
            "faint": hourly(free & (s > 0) & (s < half)),
            "beaked": hourly(free & (sum(np.nan_to_num(k) for k in beaked) > 0)),
        }
        self.nrec, self.dolphin = hourly(rec), hourly(rec & dol)


def winds(folder):
    out = []
    for s in SITES:
        with open(os.path.join(folder, s + ".json")) as f:
            out.append(json.load(f)["hourly"]["wind_speed_10m"])
    w = np.array(out, float)
    assert w.shape == (7, H) and not np.isnan(w).any()
    return w


class Calendar:
    """Gales, the hours around them and the usual hours. Uses the wind alone."""

    def __init__(self, wind, limit=GALE):
        self.wind, self.cls = wind, np.digitize(wind, EDGES)
        t = np.arange(H)
        rows, inside = [], np.zeros((7, H), bool)
        since, till = np.full((7, H), 10 ** 6), np.full((7, H), 10 ** 6)
        for j in range(7):
            g = np.flatnonzero(wind[j] >= limit)
            cut = np.flatnonzero(np.diff(g) > JOIN)
            first, last = g[np.r_[0, cut + 1]], g[np.r_[cut, len(g) - 1]]
            i = np.searchsorted(last, t, "left") - 1
            since[j, i >= 0] = t[i >= 0] - last[i[i >= 0]]
            i = np.searchsorted(first, t, "right")
            ok = i < len(first)
            till[j, ok] = first[i[ok]] - t[ok]
            for a, z in zip(first, last):
                inside[j, a:z + 1] = True
                rows.append((j, a, z))
        self.gales = np.array(sorted(rows, key=lambda r: (r[1], r[0])))
        order = {(r[0], r[1]): i for i, r in enumerate(sorted(rows, key=lambda r: (r[1], r[0])))}
        self.last, self.next = np.zeros((7, H), int), np.zeros((7, H), int)     # number of the gale before / after
        for j in range(7):
            mine = [r for r in rows if r[0] == j]
            for r in mine:
                self.last[j, r[1]:] = order[j, r[1]]
            for r in mine[::-1]:
                self.next[j, :r[1]] = order[j, r[1]]
        self.calm = (self.cls < 3) & ~inside
        self.since, self.till, self.inside = since, till, inside
        self.usual_hours = self.calm & (since > SPAN)                  # for the hours after a gale
        self.far_hours = self.usual_hours & (till > SPAN)              # for the hours before a gale
        # one weather event: starts at any recorders with no gap over 48 h
        a = self.gales[:, 1]
        self.event = np.r_[0, np.cumsum(np.diff(a) > 48)]

    def usual(self, n, k, hours):
        """Share of pieces with clicks in usual hours of the same recorder and wind class within 30 days."""
        t = np.arange(H)
        lo, hi = np.maximum(t - REACH * 24, 0), np.minimum(t + REACH * 24 + 1, H)
        u = np.full((7, H), np.nan)
        for c in range(4):                          # class 3 (10 m/s and more) takes the value of all calm hours
            m = hours & ((self.cls == c) if c < 3 else True)
            cn = np.cumsum(np.pad(n * m, ((0, 0), (1, 0))), 1)
            ck = np.cumsum(np.pad(k * m, ((0, 0), (1, 0))), 1)
            nn, kk = cn[:, hi] - cn[:, lo], ck[:, hi] - ck[:, lo]
            q = self.cls == c
            u[q] = np.where(nn >= USUAL_LEAST, kk / np.maximum(nn, 1), np.nan)[q]
        return u


BEFORE, AFTER, DAY1, LATER, EVE, DURING = range(6)


def measure(cal, n, k):
    """Table gale x stretch x (pieces with clicks, usual number, pieces scored)."""
    u, f = cal.usual(n, k, cal.usual_hours), cal.usual(n, k, cal.far_hours)
    after = cal.calm & (cal.since <= SPAN)
    before = cal.calm & (cal.since > SPAN) & (cal.till <= SPAN)
    masks = [(before, f), (after, u), (after & (cal.since <= 24), u), (after & (cal.since > 24), u),
             (before & (cal.till <= 24), f), (cal.inside & (cal.wind >= GALE), u)]
    x = np.zeros((len(cal.gales), 6, 3))
    for i, (m, v) in enumerate(masks):
        m = m & ~np.isnan(v)
        own = (cal.next if i in (BEFORE, EVE) else cal.last)[m]
        for c, q in enumerate((k, n * np.nan_to_num(v), n)):
            x[:, i, c] = np.bincount(own, q[m], len(cal.gales))
    return x, x[:, AFTER, 2] >= LEAST


def ratios(t):
    """t: summed table (stretch, value). Loss = 1 - heard / usual number."""
    r = t[..., 0] / np.where(t[..., 1] > 0, t[..., 1], np.nan)
    return np.stack([1 - r[..., AFTER], 1 - r[..., BEFORE], 1 - r[..., AFTER] / r[..., BEFORE],
                     1 - r[..., DAY1], 1 - r[..., LATER], 1 - r[..., EVE], 1 - r[..., DURING]], -1)


NAMES = ["72 h after, against usual (main)", "72 h before, against usual (mirror)", "after against before",
         "first 24 h after", "24 to 72 h after", "last 24 h before", "during the gale hours"]


def draws(cal, x, keep, seed, times=DRAWS):
    """Whole weather events drawn again."""
    ids, idx = np.unique(cal.event[keep], return_inverse=True)
    s = np.zeros((len(ids),) + x.shape[1:])
    np.add.at(s, idx, x[keep])
    w = np.random.default_rng(seed).multinomial(len(ids), np.full(len(ids), 1 / len(ids)), times).astype(float)
    return ratios(np.tensordot(w, s, 1))


def drop_one(cal, x, keep):
    j, d = cal.gales[:, 0], cal.gales[:, 1] // 24
    sets = [j != i for i in range(7)] + [~((d >= a) & (d < b)) for a, b in WINTERS]
    return np.array([ratios(x[keep & m].sum(0))[0] for m in sets])


LABELS = ["fewer after", "fewer, but already before the gale", "fewer, mostly on the first day",
          "fewer, only faint clicks", "more after", "no loss of a fifth", "undecided"]


def verdict(point, lo, hi, worst, mirror, day1, later, loud):
    """Frozen order, see plan.md. point, lo, hi: main loss and its 95% range."""
    if point >= .10 and lo > 0:
        if worst < .05:
            return LABELS[6]
        if mirror >= point / 2:
            return LABELS[1]
        if later < max(.05, day1 / 2):
            return LABELS[2]
        if loud < .05:
            return LABELS[3]
        return LABELS[0]
    if point <= -.10 and hi < 0:
        return LABELS[4]
    return LABELS[5] if hi < .20 else LABELS[6]


def moved(whales, cal):
    """Losses with the whale record moved against the wind: what chance alone gives."""
    out = []
    for d in shifts():
        x, keep = measure(cal, np.roll(whales.n, d * 24, 1), np.roll(whales.kinds["sperm"], d * 24, 1))
        out.append(ratios(x[keep].sum(0)))
    return np.array(out)


def judge(cal, n, kinds, seed, spread, times=DRAWS):
    """spread: standard deviations of the losses over the moved records. The wider of two ranges counts."""
    x, keep = measure(cal, n, kinds["sperm"])
    p = ratios(x[keep].sum(0))
    b = np.nanpercentile(draws(cal, x, keep, seed, times), [2.5, 97.5], axis=0)
    rng = np.array([np.minimum(b[0], p - 1.96 * spread), np.maximum(b[1], p + 1.96 * spread)])
    xl, kl = measure(cal, n, kinds["loud"])
    loud = ratios(xl[kl].sum(0))[0]
    v = verdict(p[0], rng[0, 0], rng[1, 0], drop_one(cal, x, keep).min(), p[1], p[3], p[4], loud)
    return p, rng, b, v, loud, x, keep


# ---------------------------------------------------------------- made-up worlds

def shifts():
    """Whole-day moves of the whale record: 14 to 60 days, or one or two years give or take 60 days."""
    d = [y + e for y in (0, 365, 730) for e in range(-60, 61)]
    return np.array([v for v in d if 14 <= min(v % 1095, 1095 - v % 1095)])


def lose(rng, kinds, p, faint=1.0):
    """Take away whole hours of sperm whale clicks with chance p (hour by hour array). faint: times more for faint ones."""
    r = rng.random((7, H))
    loud = np.where(r < p / faint, 0, kinds["loud"])
    weak = np.where(r < p, 0, kinds["faint"])
    return {**kinds, "loud": loud, "faint": weak, "sperm": loud + weak}


def plant(name, rng, cal, kinds):
    by_event = rng.random(cal.event.max() + 1)
    lucky = by_event[cal.event][cal.last]   # draw of the weather event that came last
    after = (cal.since <= SPAN) | cal.inside
    one = (cal.since <= 24) | cal.inside
    eve = cal.till <= 24
    w = cal.wind
    p = np.zeros((7, H))
    if name.startswith("silent hours"):
        p = after * float(name.split()[-1][:-1]) / 100
    elif name.startswith("all gone after"):
        p = (after & (lucky < float(name.split()[-1][:-1]) / 100)) * 1.0
    elif name == "fewer for one day only, 40%":
        p = one * .4
    elif name == "more after, 25% of hours before and usual lost":
        p = ~after * .2
    elif name == "noise hides by the wind of the hour":
        p = np.interp(w, [4, 10, 15, 20], [0, .3, .7, .95])
        return lose(rng, kinds, p, 2)
    elif name == "noise lingers 12 h, faint clicks lost":
        top = np.max([np.roll(w, i, 1) for i in range(13)], 0)
        return lose(rng, kinds, np.interp(top, [8, 15, 20], [0, .6, .9]), 1.5)
    elif name == "noise lingers 72 h, faint clicks lost":
        return lose(rng, kinds, after * .3, 10)
    elif name == "fewer from the day before to 72 h after, 25%":
        p = (after | eve) * .25
    elif name == "fewer from 72 h before to 72 h after, 25%":
        p = (after | (cal.till <= 72)) * .25
    elif name == "fewer in stormy months":
        g = np.cumsum(np.pad((cal.inside & (w >= GALE)) * 1.0, ((0, 0), (1, 0))), 1)
        t = np.arange(H)
        lo, hi = np.maximum(t - 360, 0), np.minimum(t + 361, H)
        p = np.clip((g[:, hi] - g[:, lo]) / (hi - lo) * 5, 0, .8)
    return lose(rng, kinds, p)


WORLDS = ["nothing", "noise hides by the wind of the hour", "noise lingers 12 h, faint clicks lost",
          "noise lingers 72 h, faint clicks lost", "fewer in stormy months",
          "fewer from 72 h before to 72 h after, 25%", "fewer from the day before to 72 h after, 25%",
          "silent hours after 10%", "silent hours after 15%", "silent hours after 20%", "silent hours after 25%",
          "all gone after 10%", "all gone after 20%", "all gone after 30%",
          "fewer for one day only, 40%", "more after, 25% of hours before and usual lost"]


def trials(whales, cal, times, seed):
    pool = shifts()
    base = moved(whales, cal)
    spread = base.std(0)
    print(len(pool), "moves of the record, nothing planted: loss, mean and spread")
    for i, name in enumerate(NAMES):
        print(f"  {name:38s} {base[:, i].mean():+.3f} {spread[i]:.3f}")
    print(times, "a row, seed", seed, "- columns:", "; ".join(LABELS))
    print("then main loss, mean and spread; share of ranges that hold this mean; means of: before, after against before,"
          " first 24 h, 24 to 72 h, last day before, loud, during")
    for row, name in enumerate(WORLDS):
        rng = np.random.default_rng([seed, row])
        got, val = [], []
        for i, d in enumerate(rng.permutation(pool)[:times]):
            n = np.roll(whales.n, d * 24, 1)
            kinds = plant(name, rng, cal, {k: np.roll(v, d * 24, 1) for k, v in whales.kinds.items()})
            p, r, _, v, loud, _, _ = judge(cal, n, kinds, i, spread, 400)
            got.append(v)
            val.append([p[0], r[0, 0], r[1, 0], p[1], p[2], p[3], p[4], p[5], loud, p[6]])
        val = np.array(val)
        m = val[:, 0].mean()
        print(f"{name:50s}", *[f"{got.count(x):4d}" for x in LABELS],
              f"| {m:+.3f} {val[:, 0].std():.3f} {np.mean((val[:, 1] <= m) & (m <= val[:, 2])):.2f} |",
              " ".join(f"{v:+.3f}" for v in val[:, 3:].mean(0)), flush=True)


def count(whales, wind):
    print("recorder            ", *[f"{s:>6s}" for s in SITES])
    print("recorded share      ", *[f"{v:6.3f}" for v in whales.rec_share])
    print("free of dolphins    ", *[f"{v:6.3f}" for v in whales.free_share])
    for limit in (GALE, STRONG):
        cal = Calendar(wind, limit)
        x, keep = measure(cal, whales.n, whales.kinds["sperm"])
        j = cal.gales[:, 0]
        print(f"\nlimit {limit} m/s: gales {len(j)}, scored {keep.sum()}, weather events {len(set(cal.event))},"
              f" with a scored gale {len(set(cal.event[keep]))}")
        print("gales, by recorder  ", *[f"{v:6d}" for v in np.bincount(j, minlength=7)])
        print("scored, by recorder ", *[f"{v:6d}" for v in np.bincount(j[keep], minlength=7)])
        print("usual hours         ", *[f"{v:6d}" for v in cal.usual_hours.sum(1)])
        print("  far from any gale ", *[f"{v:6d}" for v in cal.far_hours.sum(1)])
        d = cal.gales[:, 1] // 24
        print("scored, by winter   ", *[int((keep & (d >= a) & (d < b)).sum()) for a, b in WINTERS])
        big = np.bincount(cal.event[keep])
        print("scored gales in one weather event: median", np.median(big[big > 0]), "most", big.max())
        size = np.array([len(set(j[(cal.event == e)])) for e in set(cal.event)])
        print("weather events at 1, 2, ... 7 recorders", np.bincount(size, minlength=8)[1:])
        x2 = x[keep]
        print("scored hours a gale, median: before %.1f after %.1f, first 24 h %.1f, last 24 h before %.1f, during %.1f" %
              tuple(np.median(x2[:, p, 2]) / 12 for p in (BEFORE, AFTER, DAY1, EVE, DURING)))
        print("scored gales with 6 h or more before:", int((x2[:, BEFORE, 2] >= LEAST).sum()))
        print("scored pieces: before %d after %d during %d" % tuple(x2[:, p, 2].sum() for p in (BEFORE, AFTER, DURING)))
        for lab, m in (("usual", cal.usual_hours), ("far", cal.far_hours), ("before", cal.calm & (cal.since > SPAN) & (cal.till <= SPAN)),
                       ("after", cal.calm & (cal.since <= SPAN))):
            v = cal.wind[m]
            print(f"hours, {lab:6s} {m.sum():6d}, mean wind {v.mean():.2f} m/s, under 5, to 7.5, to 10:",
                  *[f"{q:.2f}" for q in np.bincount(np.digitize(v, EDGES), minlength=3) / len(v)])


def score(whales, wind):
    for limit in (GALE, STRONG):
        cal = Calendar(wind, limit)
        base = moved(whales, cal)
        spread = base.std(0)
        p, b, only, v, loud, x, keep = judge(cal, whales.n, whales.kinds, 1, spread)
        print(f"\n=== wind {limit} m/s or more: {keep.sum()} gales, {len(set(cal.event[keep]))} weather events"
              + (f"   VERDICT: {v}" if limit == GALE else "   (second reading, no verdict)"))
        s = x[keep].sum(0)
        for name, i in (("before", BEFORE), ("after", AFTER), ("during", DURING)):
            print(f"{name:8s} pieces {s[i, 2]:.0f} with sperm whales {s[i, 0]:.0f} usual {s[i, 1]:.1f}")
        for i, name in enumerate(NAMES):
            print(f"{name:38s} loss {p[i]:+.3f} ({b[0, i]:+.3f} to {b[1, i]:+.3f})")
        sets = [(k, whales.n, whales.kinds[k]) for k in ("loud", "faint", "beaked")] + [("dolphins", whales.nrec, whales.dolphin)]
        for k, n, v2 in sets:
            y, ky = measure(cal, n, v2)
            q, r = ratios(y[ky].sum(0)), np.nanpercentile(draws(cal, y, ky, 1), [2.5, 97.5], axis=0)
            print(f"{k:8s}", " ".join(f"{lab} {q[i]:+.3f} ({r[0, i]:+.3f} to {r[1, i]:+.3f})"
                                      for lab, i in (("after", 0), ("before", 1), ("during", 6))))
        one = drop_one(cal, x, keep)
        print("without", *[f"{s} {o:+.3f}" for s, o in zip(SITES + ["to June 2017", "to June 2018", "from July 2018"], one)])
        print(f"main range from weather events alone: {only[0, 0]:+.3f} to {only[1, 0]:+.3f}")
        far = np.mean(np.abs(base[:, 0] - base[:, 0].mean()) >= abs(p[0] - base[:, 0].mean()))
        print(f"moved records ({len(base)}): mean {base[:, 0].mean():+.3f}, spread {spread[0]:.3f}, share as far off as the real one {far:.3f}")


if __name__ == "__main__":
    whales, wind = Whales(sys.argv[1]), winds(sys.argv[2])
    if sys.argv[3] == "count":
        count(whales, wind)
    elif sys.argv[3] == "trials":
        trials(whales, Calendar(wind), int(sys.argv[4]), int(sys.argv[5]))
    elif sys.argv[3] == "score":
        score(whales, wind)
