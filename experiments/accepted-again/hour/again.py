"""Do whales heard 0.2 to 1.5 hours earlier still foretell the next one, once each
deployment has its own mean (G1) and the clock is taken out (G2)?

Written from ../plan.md, part 2, without reading the author's programs. The verdict is the one of
../amendment.md; the first rule, of the plan, is printed beside it. Rules the plan left open are in notes.md.

    python3 experiments/accepted-again/hour/again.py --reproduce        step 1 only
    python3 experiments/accepted-again/hour/again.py --score --made-up  the whole report on invented values
    python3 experiments/accepted-again/hour/again.py --score            the whole report on the real values
"""
import os
for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ.setdefault(name, "2")
import argparse
import csv
import datetime
import hashlib
from pathlib import Path

import numpy as np

TABLES = Path(__file__).resolve().parents[2] / "moves-together" / "range-fix"
SUMS = {"test": "defa7fa123ee013ddf34aa2dbf2b29340b7adeca9c6b5a44bae33ccd6437d9a0",
        "development": "17777a5458dadcf9440155e10e16b71ed4055f67f5c5d4f2fe4aa5d07e72e801"}
MEASURES = ("course", "depth", "vertical_speed", "pace")
DRAWS = 10_000


# ---------------------------------------------------------------- the tables

def load(name):
    """One table as a dictionary of columns, in file order."""
    path = TABLES / f"{name}-whales.csv"
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == SUMS[name], f"{path} is not the planned table"
    rows = list(csv.DictReader(data.decode().splitlines()))
    column = lambda key: np.array([r[key] for r in rows])
    number = lambda key: np.array([float(r[key]) if r[key] else np.nan for r in rows])
    t = {k: column(k) for k in ("recording", "station", "station_day")}
    t |= {k: number(k) for k in ("hour", "bearing", "range") + MEASURES}
    t["deployment"] = np.array([r["station"] + " " + r["recording"].split(".")[0] for r in rows])
    t["whale"] = np.array([int(r["whale"]) for r in rows])
    t["not_with"] = [set(map(int, r["not_with"].split())) for r in rows]
    dates = [datetime.date.fromisoformat(d[-8:-4] + "-" + d[-4:-2] + "-" + d[-2:]) for d in t["station_day"]]
    t["date"] = np.array([d.toordinal() for d in dates])
    t["week"] = np.array([f"{r['station']} {d.isocalendar()[0]}-{d.isocalendar()[1]:02d}" for r, d in zip(rows, dates)])
    return t


def take(t, keep):
    """The rows `keep` (positions) of a table."""
    return {k: [v[i] for i in keep] if isinstance(v, list) else v[keep] for k, v in t.items()}


# ---------------------------------------------------------------- who goes with whom

def cosines(t):
    return np.cos(np.radians(t["bearing"][:, None] - t["bearing"][None, :]))


def apart(t):
    """True where two bearings are at least 15 degrees apart (wrapped)."""
    d = np.abs((t["bearing"][:, None] - t["bearing"][None, :] + 180) % 360 - 180)
    return d >= 15


def partners(t, far=False):
    """links[i, j]: whale j was heard 0.2 to 1.5 h before whale i and counts for its forecast."""
    wait = t["hour"][:, None] - t["hour"][None, :]
    links = (t["station"][:, None] == t["station"][None, :]) & (wait >= 0.2) & (wait <= 1.5) & apart(t)
    same = t["recording"][:, None] == t["recording"][None, :]
    for i, j in zip(*np.nonzero(links & same)):
        links[i, j] = t["whale"][j] not in t["not_with"][i]
    if far:   # too far away to be the same whale swimming at 7.2 km/h
        a = np.radians(t["bearing"])
        x, y = t["range"] * np.sin(a), t["range"] * np.cos(a)
        links &= np.hypot(x[:, None] - x[None, :], y[:, None] - y[None, :]) >= 7200 * np.maximum(wait, 1 / 3)
    return links


def mean_of(links, factor=None, least=1):
    """Matrix that turns values into the mean over each row's links; 0 where there are fewer than `least`."""
    n = links.sum(1)
    m = links / np.maximum(n, 1)[:, None]
    m[n < least] = 0
    return m if factor is None else m * factor


def velocity_of(links, bearing):
    """Course: matrix that turns values into what each whale would show if it moved with the one steady
    velocity that fits its links best (least squares on their tangents)."""
    a = np.radians(bearing)
    tangent = np.stack([-np.sin(a), np.cos(a)], 1)
    inside = np.einsum("ij,jk,jl->ikl", links.astype(float), tangent, tangent)
    return np.einsum("ik,ikl,jl,ij->ij", tangent, np.linalg.pinv(inside), tangent, links.astype(float))


def other_days(t):
    """same deployment, another station-day"""
    return (t["deployment"][:, None] == t["deployment"][None, :]) & (t["station_day"][:, None] != t["station_day"][None, :])


def clock_links(t):
    """Same deployment, at least 72 h away, within 1 h of the same time of day."""
    gap = t["hour"][:, None] - t["hour"][None, :]
    clock = np.abs((gap + 12) % 24 - 12)
    return (t["deployment"][:, None] == t["deployment"][None, :]) & (np.abs(gap) >= 72) & (clock <= 1)


def slow_links(t):
    """Same deployment, 24 to 240 h earlier."""
    gap = t["hour"][:, None] - t["hour"][None, :]
    return (t["deployment"][:, None] == t["deployment"][None, :]) & (gap >= 24) & (gap <= 240)


# ---------------------------------------------------------------- one measure, one table

class Side:
    """The fixed arithmetic of one measure on one table. Values may come as many worlds at once (columns)."""

    def __init__(self, table, measure, far=False, centre=None, scale=False, slow=False, enough_days=True):
        course = measure == "course"
        self.centre = (not course) if centre is None else centre
        self.scale = scale
        self.course = course
        rows = np.nonzero(np.isfinite(table[measure]))[0]
        self.with_value = len(rows)
        if self.centre and enough_days:   # a deployment needs 5 station-days besides the whale's own
            days = {d: len(set(table["station_day"][rows][table["deployment"][rows] == d])) for d in set(table["deployment"][rows])}
            rows = rows[[days[d] >= 6 for d in table["deployment"][rows]]]
        self.rows = rows
        self.t = t = take(table, rows)
        factor = cosines(t) if course else None
        links = partners(t, far)
        self.links = links
        self.scored = links.any(1)
        self.P = mean_of(links, factor)[self.scored]
        self.others = velocity_of(other_days(t), t["bearing"]) if self.centre == "velocity" else mean_of(other_days(t))
        extra = slow_links(t) if slow else clock_links(t)
        self.C = mean_of(extra, factor, least=10)
        self.has_extra = extra.sum(1) >= 10

    def centred(self, y):
        """Step G1: subtract the mean of the deployment's other station-days."""
        out = y - self.others @ y if self.centre else y
        if self.scale:
            spread = np.sqrt(self.others @ out ** 2)
            out = out / np.where(spread > 0, spread, 1)
        return out


def weight(f, y):
    """Least squares through zero, per world."""
    below = (f * f).sum(0)
    return np.where(below > 0, (f * y).sum(0) / np.where(below > 0, below, 1), 0)


def steps(development, test, y_dev, y_test, forecast=None):
    """Squared errors and squares of the scored test whales for G0, G1, G2, with the weights.

    `forecast(side_name, values)` replaces the normal forecast; the wrongly aligned partners use it."""
    if forecast is None:
        forecast = lambda name, v: (development if name == "development" else test).P @ v
    out = {}

    def one(label, vd, vt):
        w = weight(forecast("development", vd), vd[development.scored])
        y = vt[test.scored]
        out[label] = {"w": w, "error": (y - w * forecast("test", vt)) ** 2, "square": y ** 2}

    one("G0", y_dev, y_test)
    d1, t1 = development.centred(y_dev), test.centred(y_test)
    one("G1", d1, t1)
    cd, ct = development.C @ d1, test.C @ t1
    a = weight(cd, d1)
    one("G2", d1 - a * cd, t1 - a * ct)
    out["a"] = a
    return out


# ---------------------------------------------------------------- gains, intervals, verdicts

def gain(error, square):
    e, s = error.sum(0), square.sum(0)
    return np.where(s > 0, 1 - e / np.where(s > 0, s, 1), np.nan)


def interval(error, square, groups, seed=1, draws=DRAWS):
    """95% bootstrap interval of the gain over whole groups; draws with nothing in the denominator are skipped."""
    names, index = np.unique(groups, return_inverse=True)
    error, square = error.reshape(len(error), -1), square.reshape(len(square), -1)
    e, s = (np.zeros((len(names), error.shape[1])) for _ in range(2))
    np.add.at(e, index, error)
    np.add.at(s, index, square)
    times = np.random.default_rng(seed).multinomial(len(names), np.full(len(names), 1 / len(names)), draws).astype(float)
    low, high = [], []
    for k in range(0, e.shape[1], 250):
        below = times @ s[:, k:k + 250]
        g = np.where(below > 0, 1 - times @ e[:, k:k + 250] / np.where(below > 0, below, 1), np.nan)
        q = (np.nanquantile if np.isnan(g).any() else np.quantile)(g, [0.025, 0.975], axis=0)
        low.append(q[0]), high.append(q[1])
    return np.concatenate(low), np.concatenate(high)


def verdict(g0, g2, low, high):
    """The first rule: the plan's four verdicts. "Excludes 0" is read as wholly above 0; wholly below 0 falls."""
    if low > 0:
        return "stands" if g2 >= g0 / 2 else "weakened"
    return "falls" if high < 0 or high < g0 / 2 else "undecided"


ORDER = ("falls", "undecided", "weakened", "stands")


def repaired(g0, g2, low, high, p):
    """The rule of the amendment (R1): an interval above 0 counts only if G2 also beats partners from wrong days (p < .05)."""
    v = verdict(g0, g2, low, high)
    return v if low <= 0 or p < 0.05 else ("falls" if high < g0 / 2 else "undecided")


def is_standing(g0, g2, low):
    return (low > 0) & (g2 >= g0 / 2)


# ---------------------------------------------------------------- real values, wrong day

class WrongDays:
    """For every scored whale and every other station-day of its deployment (3 or more days away):
    the partners of the whale of that day closest in time of day (within 1 h), 15 degrees apart from
    our whale too. A matching gives each station-day one random order of the other days; each of its
    whales takes the first day in that order that has partners, so neighbours share their strangers."""

    def __init__(self, side):
        t = side.t
        ours = np.nonzero(side.scored)[0]
        self.ours, self.own_day = ours, np.unique(t["station_day"][ours], return_inverse=True)[1]
        self.days, day_of = np.unique(t["station_day"], return_inverse=True)
        gap = (t["hour"][:, None] - t["hour"][None, :] + 12) % 24 - 12
        wide = apart(t)
        self.rows = np.zeros((len(ours), len(self.days)), int) - 1   # row of M, -1 = that day has nobody
        rows = []
        for a, i in enumerate(ours):
            could = ((t["deployment"] == t["deployment"][i]) & (np.abs(t["date"] - t["date"][i]) >= 3)
                     & (np.abs(gap[i]) <= 1) & (side.links & wide[i]).any(1))
            for d in np.unique(day_of[could]):
                stand_in = np.nonzero(could & (day_of == d))[0]
                stand_in = stand_in[np.argmin(np.abs(gap[i][stand_in]))]
                links = side.links[stand_in] & wide[i]
                row = links / links.sum()
                if side.course:
                    row = row * np.cos(np.radians(t["bearing"][i] - t["bearing"]))
                self.rows[a, d] = len(rows)
                rows.append(row)
        self.M = np.array(rows)
        self.usable = (self.rows >= 0).any(1)
        self.choices = (self.rows >= 0).sum(1)

    def draw(self, n, rng):
        """n matchings: for each usable whale the row of M it gets."""
        out = np.empty((self.usable.sum(), n), int)
        rows, day = self.rows[self.usable], self.own_day[self.usable]
        for k in range(n):
            rank = rng.random((self.own_day.max() + 1, len(self.days)))[day]
            rank[rows < 0] = 2
            out[:, k] = rows[np.arange(len(rows)), rank.argmin(1)]
        return out


def stand_ins(development, test):
    return WrongDays(development), WrongDays(test)


def wrong_day_p(development, test, y_dev, y_test, strangers, a, draws, seed=8):
    """R1 of the amendment: does G2 beat the same whales' G2 with partners from wrong days?
    Per world p = (1 + matchings at least as good) / (draws + 1), weights refitted every time."""
    values = []
    for side, y in ((development, y_dev), (test, y_test)):
        v = side.centred(y)
        values.append(v - a * (side.C @ v))
    truth = [v[s.ours[s.usable]] for v, s in zip(values, strangers)]
    aligned = [(side.P @ v)[s.usable] for side, v, s in zip((development, test), values, strangers)]
    wrong = [s.M @ v for v, s in zip(values, strangers)]

    def g2(f_dev, f_test):
        return gain((truth[1] - weight(f_dev, truth[0]) * f_test) ** 2, truth[1] ** 2)

    seen, rng, better, all_wrong = g2(*aligned), np.random.default_rng(seed), 0, []
    for _ in range(draws):
        one = g2(*(w[s.draw(1, rng)[:, 0]] for w, s in zip(wrong, strangers)))
        better = better + (one >= seen)
        all_wrong.append(one[0])
    return (1 + better) / (draws + 1), seen, np.array(all_wrong)


# ---------------------------------------------------------------- reports

def reproduce():
    tables = {n: load(n) for n in SUMS}
    goal = {False: [(.60, 13.4, 865), (.51, 17.9, 797), (.18, 4.5, 797), (.40, 15.4, 1520)],
            True: [(.27, 8.3, 377), (.05, 2.7, 354), (.17, 1.5, 354), (.18, 6.1, 748)]}
    good = True
    print("Step 1, all rows: weight, gain, whales (published in brackets)")
    for far in (False, True):
        print("whales too far away to be the same one" if far else "all partners")
        for m, (w0, g0, n0) in zip(MEASURES, goal[far]):
            dev, test = (Side(tables[n], m, far, enough_days=False) for n in ("development", "test"))
            vd, vt = tables["development"][m][dev.rows], tables["test"][m][test.rows]
            w = weight(dev.P @ vd, vd[dev.scored])
            y = vt[test.scored]
            g = 100 * gain((y - w * (test.P @ vt)) ** 2, y ** 2)
            same = round(float(w), 2) == w0 and round(float(g), 1) == g0 and len(y) == n0
            good &= same
            print(f"  {m:15s} {w:.4f} ({w0:.2f})  {g:6.3f}% ({g0}%)  {len(y)} ({n0})  {'same' if same else 'DIFFERENT'}")
    print("ALL TARGETS CAME BACK" if good else "STOP: a target did not come back")


def show(label, r, test, pick=None, groups="week", numbers_only=False):
    """One line per step for the picked scored whales; returns the numbers of G0 and G2."""
    pick = np.ones(test.scored.sum(), bool) if pick is None else pick
    units = test.t[groups][test.scored][pick]
    line, kept = [], {}
    for s in ("G0", "G1", "G2"):
        e, q = r[s]["error"][pick], r[s]["square"][pick]
        g, (low, high) = float(gain(e, q)[0]) if len(e) else np.nan, interval(e, q, units) if len(e) else ([np.nan], [np.nan])
        kept[s] = (g, float(low[0]), float(high[0]))
        line.append(f"{s} {100 * g:+5.1f}% ({100 * kept[s][1]:+.1f} to {100 * kept[s][2]:+.1f})")
    print(f"  {label:34s} {'  '.join(line)}  [{len(units)} whales, {len(set(units))} {groups}s]")
    if not len(units):
        return "no whales"
    numbers = kept["G0"][0], *kept["G2"]
    return numbers if numbers_only else verdict(*numbers)


def score(made_up):
    tables = {n: load(n) for n in SUMS}
    if made_up:
        import gate
        print("MADE-UP VALUES (the finding world of the gate): nothing below is a result")
        rng = np.random.default_rng(5)
        for t in tables.values():
            for m in MEASURES:
                t[m] = np.where(np.isfinite(t[m]), gate.finding(t, m, 1, rng)[:, 0], np.nan)
    verdicts, firsts = {}, {}
    for far in (False, True):
        print("\nFAR VARIANT: partners too far away to be the same whale (no vote)" if far else "ALL PARTNERS")
        for m in MEASURES:
            def run(**options):
                sides = [Side(tables[n], m, far, **options) for n in ("development", "test")]
                values = [tables[n][m][s.rows][:, None] for n, s in zip(("development", "test"), sides)]
                return *sides, steps(*sides, *values)
            dev, test, r = run()
            t = {k: np.array(v, dtype=object)[test.scored] if isinstance(v, list) else v[test.scored] for k, v in test.t.items()}
            print(f"\n{m}")
            for name, s in (("development", dev), ("test", test)):
                print(f"  {name}: {s.with_value} whales with a value, {s.with_value - len(s.rows)} dropped (fewer than 5 other days), "
                      f"{s.scored.sum()} scored, {(~s.has_extra[s.scored]).sum()} of them without 10 clock whales (c = 0)")
            print(f"  weights G0 {r['G0']['w'][0]:.3f}, G1 {r['G1']['w'][0]:.3f}, G2 {r['G2']['w'][0]:.3f}, clock weight a {r['a'][0]:.3f}")
            first = show("PRIMARY, by site and week", r, test)
            # the amendment: wrong-day rank (R1), and for course the weaker of two readings (R2)
            readings = [("zero kept" if m == "course" else "as above", {})] + ([("steady velocity removed", {"centre": "velocity"})] if m == "course" else [])
            found = []
            for label, options in readings:
                d2, t2, r2 = run(**options)
                strangers = stand_ins(d2, t2)
                p, seen, wrong = wrong_day_p(d2, t2, tables["development"][m][d2.rows][:, None], tables["test"][m][t2.rows][:, None],
                                             strangers, r2["a"], 2000)
                found.append(repaired(*show("  reading: " + label, r2, t2, numbers_only=True), p[0]))
                print(f"    against wrong days, {strangers[1].usable.sum()} of {len(strangers[1].ours)} whales: G2 {100 * seen[0]:+.1f}%, "
                      f"wrong days {100 * np.median(wrong):+.1f}% (95th percentile {100 * np.quantile(wrong, .95):+.1f}%), p = {p[0]:.4f}: {found[-1]}")
            v = min(found, key=ORDER.index)
            print(f"  VERDICT {v.upper()}{'' if not far and m != 'vertical_speed' else ' (no vote)'}; by the first rule: {first}")
            if not far:
                verdicts[m], firsts[m] = v, first
            show("station-days drawn", r, test, groups="station_day")
            # time-ordered halves: the station-days of each deployment, first half and second half
            second = np.zeros(len(t["date"]), bool)
            for d in set(t["deployment"]):
                here = t["deployment"] == d
                days = np.unique(t["date"][here])
                second |= here & (t["date"] >= days[len(days) // 2])
            show("first half of each deployment", r, test, ~second)
            show("second half of each deployment", r, test, second)
            for key in ("station", "deployment"):
                for d in sorted(set(t[key])):
                    show(f"{key} {d} alone", r, test, t[key] == d)
            show("without ble", r, test, t["station"] != "ble")
            # leave one station-day out of the sums
            left = {d: float(gain(*(r["G2"][k][t["station_day"] != d] for k in ("error", "square")))[0]) for d in set(t["station_day"])}
            a, b = min(left, key=left.get), max(left, key=left.get)
            print(f"  G2 with one station-day left out: {100 * left[a]:+.1f}% (without {a}) to {100 * left[b]:+.1f}% (without {b})")
            sensitivities = [("slow term in place of the clock", {"slow": True}), ("scale per deployment too", {"scale": True})]
            if m == "course":
                sensitivities += [("course centred too", {"centre": True})]
            for label, options in sensitivities:
                _, other, r2 = run(**options)
                print(f"  {label}: {show(label, r2, other)} by the first rule (no vote)")
    for rule, found in (("the verdict", verdicts), ("by the first rule", firsts)):
        votes = [found[m] for m in ("course", "depth", "pace")]
        print(f"\nREADME sentence, {rule} (course, depth, pace: {', '.join(votes)}): "
              + ("stands" if votes.count("stands") >= 2 and "falls" not in votes else "does not stand as written"))
    print("\"Falls\" means: at most half of the published gain is left once deployment and clock are taken out. It does not mean \"no memory\".")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--reproduce", action="store_true")
    p.add_argument("--score", action="store_true")
    p.add_argument("--made-up", action="store_true")
    o = p.parse_args()
    if o.score:
        score(o.made_up)
    elif o.reproduce:
        reproduce()
    else:
        p.error("choose --reproduce or --score")
