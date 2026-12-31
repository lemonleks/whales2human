"""Are rows of clicks at Ocean Station Papa more common in summer than in winter, when the sea is equally loud? The count of plan.md

python3 season.py learn                 what spring and autumn teach: marks at each noise, and how alike neighbouring files are
python3 season.py days FOLDER           monterey.csv: the authors' yes or no for each summer and winter day off Monterey, from two files of theirs in FOLDER
python3 season.py laid                  are laid rows found alike in summer and in winter at equal noise?
python3 season.py wide [OUT]            wide.txt: how much the limits must be widened, from made-up seas with the real noise of summer and winter. Uses no mark of theirs
python3 season.py tell OUT              the count, once. Writes OUT.txt, which must not exist
python3 season.py months                months.csv: every month of the three years, days, pieces, noise, marks and pace. After the count
"""

import hashlib
import pathlib
import sys
import urllib.request

import numpy as np
import pandas as pd
import scipy.io
import scipy.optimize
import scipy.signal
import scipy.stats

HERE = pathlib.Path(__file__).resolve().parent
LEARN, TEST = "02-3-4-5-9-10-11", "02-12-1-2-6-7-8"
SCORE, CLICKS, THUMP = 15, 10, -4  # as in ear5.py: what a row needs, and how strong the low sound under the clicks may be
GOOD = {"nrs_02_2018-2020": ("2018-07-30 03:14", "2020-07-30 21:59"), "nrs_02_2020-2022": ("2020-08-16", "2022-08-24")}  # by the makers' notes
FULL = 1000  # samples of a million at the end of the scale from which on a piece is set aside
OLD, NEW = GOOD
WINTERS = {"winter 2019/20": OLD, "winter 2020/21": NEW, "winter 2021/22": NEW}
SUMMERS = {"summer 2019": OLD, "summer 2020": OLD, "summer 2021": NEW, "summer 2022": NEW}
SHORT = "16 days of August 2020"  # with the new instrument: too few to draw fortnights from
BLOCK, DRAWS = 14, 4000  # days that stay together, draws of them
ALIKE = 10  # points: if with one instrument the ear finds that much more in one season at any height, there is no verdict
QUIET, LOUD = 52, 60  # dB of counts: loud rows are looked at in a sea below the one and arrive above the other
MORE, OPEN = "more in summer, as foretold", "not shown"
LAGS = (1, 2, 3, 4, 5, 6, 9, 12, 18, 24, 30, 42, 60, 84, 126, 180, 252)  # files, four hours each
TIMES = (0.25, 1.0, 4.0, 15.0, 60.0)  # days after which likeness has fallen to 1/e: what `mixture` may mix
SEAS = ("as in spring and autumn", "with long visits")
THEIRS = "https://raw.githubusercontent.com/woestreich/cachalot_seasonal/3b83f194c4cbd3851865e5a922436273975a0b54/"
PRESENCE = ("outputs/files/acoustic_outputs/presence.csv", "3d0ddc8f4825ee1089d56fed65c0bb86d9de4265a2be82ef44f9eb751b67d379")
HOURS = ("data/recording_time.mat", "c40b59c30c65a8d4d04304aaa85a8e53bacca46286df99a0a802141b6779f46c")


def clean(begin):
    """The makers write 60 seconds in some names"""
    return pd.to_datetime(begin.str[:13], format="%Y%m%dT%H%M") + pd.to_timedelta(begin.str[13:].astype(int), unit="s")


def pieces(name, marks=True):
    """The pieces that count, and how many do not. Without `marks` nothing of the rows is read, only noise and time"""
    q = pd.read_csv(HERE / f"pieces-{name}.csv.gz", usecols=None if marks else ["deployment", "begin", "piece", "seconds", "full", "clock", "noise"])
    if q[q.seconds == 200].drop(columns="seconds").isna().any(axis=None):
        raise SystemExit("a whole piece without an answer")
    q["at"] = clean(q.begin)
    whole = q.groupby("begin").seconds.transform("min") == 200
    good = np.any([(q.deployment == d) & q["at"].between(*map(pd.Timestamp, g)) for d, g in GOOD.items()], axis=0)
    said = dict(files=q.begin.nunique(), outside_the_good_dates=q[~good].begin.nunique(), short_files=q[good & ~whole].begin.nunique())
    q = q[good & whole]
    out = dict(at_the_end_of_the_scale=q.full >= FULL, with_a_clock=q.clock > 0) | (dict(with_a_thump=q.thump >= THUMP) if marks else {})
    said |= dict(pieces=len(q)) | {k: int(v.sum()) for k, v in out.items()}
    q = q[~np.any(list(out.values()), axis=0)].copy()
    said["left"] = len(q)
    q["day"], y, m = q["at"].dt.floor("D"), q["at"].dt.year, q["at"].dt.month
    warm, cold, first = m.isin((6, 7, 8)), m.isin((12, 1, 2)), y - (m <= 2)
    q["season"] = np.select([warm & (y == 2020) & (q.deployment == NEW), warm, cold], [SHORT, "summer " + y.astype(str), "winter " + first.astype(str) + "/" + (first + 1).astype(str).str[2:]], "")
    if marks:
        q["mark"] = ((q.score >= SCORE) & (q.clicks >= CLICKS)).astype(float)
        q["loud"] = q.mark * (q.level >= LOUD)
    return q.sort_values(["at", "piece"], ignore_index=True), said


def fortnights(day):
    """Whole fortnights from the first day of a season. A rest of a week or more is one of its own, a shorter one goes to the fortnight before it"""
    d = (day - day.min()).dt.days.to_numpy()
    return np.minimum(d // BLOCK, max(1, int((d.max() + 1) / BLOCK + 0.5)) - 1)


class Count:
    """For each winter: the share of marked pieces in the summers of the same instrument minus its own, in classes of noise of 1 dB, weighted as by Mantel and Haenszel. Then the plain mean of the three winters. For the limits the fortnights of each season are drawn again. A summer that serves two winters is drawn once for both"""

    def __init__(self, q, wide=1.0):
        c = np.floor(q.noise.to_numpy() / wide).astype(int)
        c -= c.min() if len(c) else 0
        self.classes, self.parts = int(c.max()) + 1 if len(c) else 1, {}
        for s in (*WINTERS, *SUMMERS):
            i = np.flatnonzero(q.season.to_numpy() == s)
            if len(i):
                self.parts[s] = i, fortnights(q.day.iloc[i]), c[i]

    def run(self, mark, draws=DRAWS, rng=None):
        """Difference in points, and the logarithm of the ratio: the truth first, then the draws. A column for each winter, and the mean"""
        rng, sums = np.random.default_rng(20261230) if rng is None else rng, {}
        for s, (i, b, c) in self.parts.items():
            n, m = np.zeros((2, b.max() + 1, self.classes))
            np.add.at(n, (b, c), 1)
            np.add.at(m, (b, c), mark[i])
            w = np.vstack([np.ones(len(n)), rng.multinomial(len(n), np.full(len(n), 1 / len(n)), draws)])
            sums[s] = w @ n, w @ m
        none = np.zeros((draws + 1, self.classes)), np.zeros((draws + 1, self.classes))
        points, times = [], []
        with np.errstate(all="ignore"):
            for win, instrument in WINTERS.items():
                n1, m1 = (sum(sums.get(s, none)[j] for s, i in SUMMERS.items() if i == instrument) for j in (0, 1))
                n0, m0 = sums.get(win, none)
                w = np.nan_to_num(n1 * n0 / (n1 + n0))
                points.append(100 * (w * np.nan_to_num(m1 / n1 - m0 / n0)).sum(1) / w.sum(1))
                times.append(np.log(np.nan_to_num(m1 * n0 / (n1 + n0)).sum(1) / np.nan_to_num(m0 * n1 / (n1 + n0)).sum(1)))
            return tuple(np.column_stack([*k, np.mean(k, axis=0)]) for k in (points, times))


def limits(draws, wide):
    """90% limits, widened round the truth: 5% on the side of the prediction"""
    d = draws[0] + (draws[1:] - draws[0]) * wide
    return np.percentile(d, [5, 95], axis=0)


def verdict(d, wide):
    return MORE if limits(d, wide)[0, 3] > 0 and min(d[0, 0], d[0, 1:3].mean()) > 0 else OPEN


def needed(d):
    """The widening from which on these draws no longer say "more in summer\""""
    return d[0, 3] / max(d[0, 3] - limits(d, 1)[0, 3], 1e-9) if min(d[0, 0], d[0, 1:3].mean()) > 0 else 0.0


def curve(q):
    """The share of marked pieces at each noise, by a logistic line for each instrument: height at 50 dB, slope"""
    out = {}
    for d, g in q.groupby("deployment"):
        x, y = g.noise.to_numpy() - 50, g.mark.to_numpy()
        out[d] = scipy.optimize.minimize(lambda v: np.logaddexp(0, v[0] + v[1] * x).sum() - ((v[0] + v[1] * x) * y).sum(), (-1.0, -0.1)).x
    return out


def share(q, line):
    a = np.array([line[d] for d in q.deployment])
    return 1 / (1 + np.exp(-(a[:, 0] + a[:, 1] * (q.noise.to_numpy() - 50))))


def alike(q):
    """How alike two pieces are, beyond their noise: the correlation of two normal numbers that would give as many pairs with two marks as were seen. Within a file, then by the time between two files"""
    q = q.assign(p=share(q, curve(q)), slot=((q["at"] - q["at"].min()) / pd.Timedelta(hours=4)).round().astype(int))
    q["group"] = pd.qcut(q.p, 8, labels=False)
    middle = scipy.stats.norm.ppf(q.groupby("group").p.mean().to_numpy())
    keep = q[["slot", "piece", "group", "mark"]]

    def solve(pairs):
        n = np.zeros((8, 8))
        np.add.at(n, (pairs.group_x, pairs.group_y), 1)
        seen = (pairs.mark_x * pairs.mark_y).sum()

        def gap(r):
            return sum(n[i, j] * scipy.stats.multivariate_normal.cdf([middle[i], middle[j]], cov=[[1, r], [r, 1]]) for i in range(8) for j in range(8) if n[i, j]) - seen

        return scipy.optimize.brentq(gap, -0.5, 0.995, xtol=1e-3) if gap(-0.5) < 0 < gap(0.995) else np.nan

    within = solve(keep.merge(keep, on="slot").query("piece_x < piece_y"))
    return within, {g: solve(keep.merge(keep.assign(slot=keep.slot - g), on="slot")) for g in LAGS}


def mixture(within, by_lag):
    """Shares of slow and fast swings that give this likeness. The last: what a file has for itself"""
    lag, r = np.array(list(by_lag)) / 6, np.array(list(by_lag.values()))
    v, _ = scipy.optimize.nnls(np.exp(-lag[:, None] / np.array(TIMES))[np.isfinite(r)], r[np.isfinite(r)])
    return np.r_[v, max(within - v.sum(), 0)]


def learn():
    q, said = pieces(LEARN)
    print(said)
    half = np.where(q["at"].dt.month < 6, "spring ", "autumn ") + q["at"].dt.year.astype(str)
    print(q.groupby(half).agg(pieces=("mark", "size"), days=("day", "nunique"), noise=("noise", "median"), marked=("mark", "mean"), loud=("loud", "mean")).round(3).to_string())
    print(q.groupby(["deployment", (q.noise // 2 * 2).astype(int)]).mark.agg(["size", "mean"]).unstack(0).round(3).to_string())
    k = q[q.mark == 1]
    print(
        f"{len(k):,} marked pieces in {k.begin.nunique():,} files. Seconds from the first to the last click: {quarters(k.end - k.start, 0)}. From click to click: {quarters(k.interval, 2)} s. Height over the noise: {quarters(k.over, 1)} dB, as it arrives {quarters(k.level, 1)} dB of counts. In {int((k.thump > -40).sum())} low sound swells with the clicks, at most {k.thump.max()} dB against them"
    )
    print("the share over the noise, height at 50 dB and slope:", {d: v.round(3).tolist() for d, v in curve(q).items()})
    within, by_lag = alike(q)
    print(f"alike within a file {within:.2f}, and files so many days apart:", ", ".join(f"{g / 6:.2f}: {r:.2f}" for g, r in by_lag.items()))
    print("shares of the swings by their days:", dict(zip((*TIMES, "one file"), mixture(within, by_lag).round(3).tolist())))
    print(*laid(LEARN)[1], sep="\n")


def quarters(v, digits):
    return " / ".join(f"{x:.{digits}f}" for x in np.percentile(v, [25, 50, 75]))


def days(folder):
    """Oestreich and others 2024: a day with sperm whales by their detector and rule, and the recorded hours of the day"""
    folder = pathlib.Path(folder)
    if folder.resolve().is_relative_to(HERE.parents[1]):
        raise SystemExit(f"{folder} lies in the repository")
    for name, digest in (PRESENCE, HOURS):
        f = folder / pathlib.Path(name).name
        if not f.exists():
            f.write_bytes(urllib.request.urlopen(THEIRS + name, timeout=60).read())
        if hashlib.sha256(f.read_bytes()).hexdigest() != digest:
            raise SystemExit(f"{f} is not the file of the plan")
    m = scipy.io.loadmat(folder / "recording_time.mat")["D"][0, 0]
    hours = pd.Series(m[1][43].sum(axis=1) / 720, pd.to_datetime(m[4].ravel() - 719529, unit="D"))
    q = pd.read_csv(folder / "presence.csv", parse_dates=["date"]).set_index("date").yn
    d = pd.date_range("2019-06-01", "2022-08-31")
    d = d[d.month.isin((12, 1, 2, 6, 7, 8))]
    pd.DataFrame(dict(date=d.strftime("%Y-%m-%d"), hours=hours.reindex(d).round(2), heard=q.reindex(d))).to_csv(HERE / "monterey.csv", index=False)
    print(f"{len(d)} days, {int(q.reindex(d).notna().sum())} with a yes or no, {int((hours.reindex(d) >= 23).sum())} with 23 hours or more")


def laid(name=TEST):
    """Does the ear find laid rows alike in the two seasons, at equal noise, with each instrument? True or False, and the words. In spring and autumn, spring takes the place of summer. Then, without a verdict: how many of them it calls loud in a quiet sea"""
    q, _ = pieces(name, marks=False)
    t = pd.read_csv(HERE / f"laid-{name}.csv.gz").merge(q[["begin", "piece", "season", "deployment", "at"]], on=["begin", "piece"])
    t = t[t.season != SHORT]
    t["found"] = 100.0 * ((t.score >= SCORE) & (t.clicks >= CLICKS) & (t.clock == 0) & (t.thump < THUMP) & (t.own >= 0.5))
    t["loud"] = t.found * (t.arrives >= LOUD)
    t["warm"], t["class"] = t["at"].dt.month.isin((3, 4, 5, 6, 7, 8)), np.floor(t.noise)
    warm, cold = ("summer", "winter") if name == TEST else ("spring", "autumn")
    say, fine = [], True
    for what, k in (("found", t), ("loud", t[t.noise < QUIET])):
        for level in (52, 56, 60, 64):
            g, points = k[k.level == level], []
            for d in GOOD:
                n = g[g.deployment == d].pivot_table(index="class", columns="warm", values=what, aggfunc=["size", "mean"])
                n = n.dropna() if n.shape[1] == 4 else n.iloc[:0]
                w = n["size"][True] * n["size"][False] / (n["size"][True] + n["size"][False]) if len(n) else pd.Series(dtype=float)
                points.append(float((w * (n["mean"][True] - n["mean"][False])).sum() / w.sum()) if len(n) else np.nan)
            if what == "found":
                fine &= all(abs(v) < ALIKE for v in points)  # no noise in common: not a number, so not fine
            say.append(
                f"laid at {level} dB, {'found' if what == 'found' else 'called loud in a quiet sea'}: {g[g.warm][what].mean():.0f}% of {int(g.warm.sum()):,} pieces of {warm} and {g[~g.warm][what].mean():.0f}% of {int((~g.warm).sum()):,} of {cold}. At equal noise {points[0]:+.1f} points with the old instrument and {points[1]:+.1f} with the new one"
            )
    return fine, say


def sea(q, p, parts, rng):
    """Made-up marks in the real noise: every piece has its share p, and neighbours are as alike as `parts` says"""
    slot = ((q["at"] - q["at"].min()) / pd.Timedelta(hours=4)).round().astype(int).to_numpy()
    z, n = np.zeros(slot.max() + 1), slot.max() + 1
    for d, v in zip(TIMES, parts):
        if v > 0:
            keep = np.exp(-1 / (6 * d))
            step = rng.normal(size=n) * np.sqrt(1 - keep**2)
            step[0] = rng.normal()
            z += np.sqrt(v) * scipy.signal.lfilter([1], [1, -keep], step)
    z += np.sqrt(parts[-1]) * rng.normal(size=n)
    z = z[slot] + np.sqrt(max(1 - parts.sum(), 0)) * rng.normal(size=len(slot))
    return (z < scipy.stats.norm.ppf(p)).astype(float)


def wide(out=HERE / "wide", n=500):
    """The limits are widened until no more than 5% of the made-up seas without a season are called "more in summer", in either kind of sea. Then the same with new seas, and with seas that have a season"""
    q, _ = pieces(TEST, marks=False)
    past, _ = pieces(LEARN)
    line, parts = curve(past), mixture(*alike(past))
    long = 0.5 * parts  # half of the likeness within a file lasts for a fortnight and more: visits of weeks
    long[3] += 0.5 * parts.sum()
    count, p, warm = Count(q), share(q, line), q.season.isin(SUMMERS).to_numpy()

    def seas(kind, odds, seed):
        rng = np.random.default_rng([seed, kind, int(10 * odds)])
        return [count.run(sea(q, np.where(warm, odds * p / (1 - p + odds * p), p), (parts, long)[kind], rng), DRAWS, rng)[0] for _ in range(n)]

    first = [np.percentile([needed(d) for d in seas(kind, 1, 1)], 95) for kind in (0, 1)]
    w = float(np.ceil(100 * max(*first, 1)) / 100)
    say = [f"{w} times: the limits are widened by so much. Needed {SEAS[0]}: {first[0]:.2f}, {SEAS[1]}: {first[1]:.2f}"]
    print(say[0], flush=True)
    worst = 0.0
    for kind in (0, 1):
        for odds in (1, 1.5, 2, 3, 0.5):
            d = seas(kind, odds, 2)
            yes, low = np.mean([verdict(k, w) == MORE for k in d]), np.mean([limits(k, w)[1, 3] < 0 for k in d])
            worst = max(worst, yes) if odds == 1 else worst
            say.append(f'{SEAS[kind]}, odds in summer {odds} times those of winter: {np.mean([k[0, 3] for k in d]):+.1f} points in the mean, "{MORE}" in {yes:.1%}, both limits below zero in {low:.1%}')
            print(say[-1], flush=True)
    say.append(f'{"fine" if worst <= 0.08 else "NOT FINE, no verdict"}: new seas without a season are called "{MORE}" in {worst:.1%} at the most, 8% are allowed')
    print(say[-1])
    write(out, say)


def widening():
    say = (HERE / "wide.txt").read_text().splitlines()
    return float(say[0].split()[0]) if say[-1].startswith("fine") else np.inf


def write(out, lines):
    f = pathlib.Path(out).with_suffix(".txt")
    if f.exists():
        raise SystemExit(f"{f} is there, this was done")
    f.write_text("\n".join(lines) + "\n")


def text(name, got, w, ratio=False):
    d, times = got
    low, high = limits(d, w)
    a, b = np.exp(limits(times, w))[:, 3]
    return f"{name}: {d[0, 3]:+.1f} points ({low[3]:+.1f} to {high[3]:+.1f}), the winters {d[0, 0]:+.1f}, {d[0, 1]:+.1f}, {d[0, 2]:+.1f}" + (f". {np.exp(times[0, 3]):.2f} times as many ({a:.2f} to {b:.2f})" if ratio else "")


def tell(out):
    q, said = pieces(TEST)
    w, mark = widening(), q.mark.to_numpy()
    alike_heard, heard = laid()
    near = q[q.noise < QUIET].reset_index(drop=True)
    count = Count(q)
    one, two = count.run(mark), Count(near).run(near.loud.to_numpy())
    say = [f"files and what is left out: {said}", f"the limits are widened {w} times", *heard, "" if alike_heard else "The ear does not hear alike, so there is no verdict", ""]
    say += [f"BY THE PLAN: {verdict(one[0], w) if alike_heard else OPEN}", text("marked pieces, summer minus winter at equal noise", one, w, True), ""]
    say += ["Loud rows in a quiet sea, no verdict:", text("summer minus winter at equal noise", two, w, True), near.groupby("season").loud.agg(["size", "mean"]).round(4).T.to_string(), ""]
    warm = q.season.isin(SUMMERS)
    t = q.groupby("season").agg(days=("day", "nunique"), pieces=("mark", "size"), noise=("noise", "median"), marked=("mark", "mean"))
    t["files_marked"] = q.groupby(["season", "begin"]).mark.max().groupby("season").mean()
    t["days_marked"] = q.groupby(["season", "day"]).agg(files=("begin", "nunique"), mark=("mark", "max")).query("files == 6").groupby("season").mark.mean()
    say += ["By season, nothing held equal:", t.round(3).to_string(), "", "Beside it, no verdict:", f"plain shares: summer {q.mark[warm].mean():.1%}, winter {q.mark[q.season.isin(WINTERS)].mean():.1%}"]
    c = np.floor(q.noise)
    for win, i in WINTERS.items():
        a, b = c[q.season == win], c[q.season.isin([s for s, k in SUMMERS.items() if k == i])]
        say.append(f"{win}: {a.isin(b.unique()).mean():.0%} of its pieces have pieces of equal noise in the summers, {b.isin(a.unique()).mean():.0%} of those of the summers in the winter")
    say += [text(f"classes of {k} dB", Count(q, k).run(mark), w) for k in (0.5, 2.0)]
    say += [text(f"score {k} or more", count.run(((q.score >= k) & (q.clicks >= CLICKS)).to_numpy(float)), w) for k in (12, 20, 30)]
    middle = q.groupby("deployment").noise.transform("median")
    parts = {"the quieter half of each instrument": q.noise <= middle, "the louder half": q.noise > middle} | {f"without {s}": q.season != s for s in SUMMERS}
    for name, k in parts.items():
        g = q[k].reset_index(drop=True)
        say.append(text(name, Count(g).run(g.mark.to_numpy()), w))
    say += ["", "Marked pieces: seconds from click to click (quarters), share under 0.7 s, seconds from the first to the last click, clicks"]
    say += [f"{s}: {quarters(g.interval, 2)}, {(g.interval < 0.7).mean():.0%}, {quarters(g.end - g.start, 0)}, {quarters(g.clicks, 0)}" for s, g in q[q.mark == 1].groupby("season")]
    m = pd.read_csv(HERE / "monterey.csv", parse_dates=["date"]).query("hours >= 23").dropna().set_index("date").heard
    both = q[q.season != SHORT].groupby(["season", "day"]).agg(files=("begin", "nunique"), papa=("mark", "mean")).reset_index().query("files >= 5")
    both = both[both.day.isin(m.index)].assign(monterey=lambda x: m.reindex(x.day).to_numpy())
    g = q[q.day.isin(both.day)].reset_index(drop=True)
    say += ["", f"The same {len(both)} days at both places (five files or more at Papa, 23 hours or more off Monterey). Papa: marked pieces. Monterey: days with sperm whales by Oestreich and others"]
    say += [both.groupby("season").agg(days=("day", "size"), papa=("papa", "mean"), monterey=("monterey", "mean")).round(3).to_string(), text("Papa on these days, summer minus winter at equal noise", Count(g).run(g.mark.to_numpy()), w)]
    say.append(text("Monterey on these days, winter minus summer", [-k for k in Count(both.assign(noise=0.0).reset_index(drop=True)).run(both.monterey.to_numpy())], w))
    write(out, say)
    print("\n".join(say))


def months():
    """What was heard in each month. Days count if all six files are there, so that a day without a mark is one that was listened to. Without 16 August 2020: with 27 to 33 dB of noise the new instrument was hardly at its place yet"""
    q = pd.concat([pieces(n)[0] for n in (LEARN, TEST)]).sort_values("at", ignore_index=True)
    q = q[q.day != "2020-08-16"]
    q["month"] = q["at"].dt.strftime("%Y-%m")
    g = q.groupby(["month", "deployment"])
    t = g.agg(days=("day", "nunique"), pieces=("mark", "size"), noise_db=("noise", "median"), marked_percent=("mark", lambda x: 100 * x.mean()))
    six = q.groupby(["month", "deployment", "day"]).agg(files=("begin", "nunique"), mark=("mark", "max")).query("files == 6").groupby(["month", "deployment"]).mark
    t["whole_days"], t["whole_days_with_a_mark"] = six.size(), six.sum().astype(int)
    quiet = q[q.noise < QUIET].groupby(["month", "deployment"]).mark
    t["quiet_pieces"], t["quiet_marked_percent"] = quiet.size(), 100 * quiet.mean()
    k = q[q.mark == 1].groupby(["month", "deployment"]).interval
    t["seconds_between_clicks"], t["under_0.7_s_percent"] = k.median(), 100 * k.apply(lambda x: (x < 0.7).mean())
    t.round(2).reset_index().to_csv(HERE / "months.csv", index=False)
    print(t.round(1).to_string())


if __name__ == "__main__":
    {"learn": learn, "laid": lambda: print(*laid()[1], sep="\n"), "days": days, "wide": wide, "tell": tell, "months": months}[sys.argv[1]](*sys.argv[2:])
