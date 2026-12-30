"""Do sperm whales fall silent when air guns begin to fire? See plan.md.

  python3 starts.py scan OUT K N        shots and clicks of the recordings that T-2565 left out, every Nth from K on (220 GB in all)
  python3 starts.py table TABLES SCAN   NAME.csv.gz: for each recording the shots, the minutes with a whale and how loud the sea was
  python3 starts.py made                how often the rule is right about whales that do nothing, or lose a part of their minutes
  python3 starts.py tell                the count

TABLES is the folder with the tables of T-2565 (gh release download air-gun-pause-tables -R lemonleks/whales2human), SCAN the one with the lines of `scan`.
"""

import csv
import datetime
import gzip
import io
import pathlib
import re
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.append(str(HERE.parent / "air-gun-pause"))
import air_gun_pause as g  # finds the shots and the whales, as in T-2565

STATIONS, DEVELOPMENT, SHALLOW = ("stn13", "stn15", "stn17", "stn19"), ("stn14", "stn16"), ("stn7",)
SEASONS = g.a.SEASONS
DAY = 72  # recordings of 11 minutes, one every 20 minutes
NONE, SHOTS, UNCLEAR = 0.0, 1.0, 2.0
QUIET = 13.0  # dB: a recording without regular shots whose low sound swings by more than this is unclear
BRIDGE = 2  # as many unclear recordings between two of the same kind count as that kind
BETWEEN = 3  # and as many may lie between the two sides of a change
SIDE = 6  # recordings: two hours
FIFTH = 0.2  # the smallest loss that we look for
HEIGHTS = (11.0, 13.0, 16.0)  # dB over the background: four classes of whales, the last one is loud
Z = 2.24  # one-sided 1.25%, as in T-2565
AWAY = 3  # days: a turn is at least as far from the truth
MISTAKES = 0.025  # an answer that comes up by mistake more often than this does not count
ENOUGH = (10, 5)  # starts and weeks that the shallow station must have
SEED = 20261230

LOW, HIGH = ("40Hz", "50Hz", "63Hz", "80Hz", "100Hz", "125Hz", "160Hz"), ("2000Hz", "2500Hz", "3150Hz")
LEVELS = "jasco/products/sound_level_metrics/jasco-esrf/"


# ---------------------------------------------------------------- the table


def left_out():
    """The long recordings in the survey seasons that T-2565 did not take: the test stations on days without sperm whales on the authors' list, and all of the shallow one."""
    out, have = [], {j[2] for j in g.choose("test")}
    for station in STATIONS + SHALLOW:
        for folder in g.a.listing(f"jasco/audio/jasco-esrf/{station}/", True):
            if ".1.8000." in folder:
                for name in sorted(g.a.listing(folder + "audio/")):
                    m = re.search(r"\.(\d{4})(\d\d)(\d\d)T\d{6}Z\.flac$", name)
                    if m and name not in have and any(a <= "-".join(m.groups()) <= b for a, b in SEASONS):
                        out.append((station, "-".join(m.groups()), name))
    return out


def slot(day, clock):
    """Number of the 20 minutes since the first day of the season, and the season."""
    k = next(k for k, (a, b) in enumerate(SEASONS) if a <= day <= b)
    return (datetime.date.fromisoformat(day) - datetime.date.fromisoformat(SEASONS[k][0])).days * DAY + int(clock[:2]) * 3 + int(clock[2:4]) // 20, k


def levels(station):
    """JASCO's levels of each minute in dB re 1 micropascal, in the band of the shots and in that of the clicks, by recorder: when each minute begins, and the two levels."""
    out = {}
    for folder in g.a.listing(LEVELS, True):
        if re.fullmatch(station + "[ab]?", folder.split("/")[-2]):
            for name in g.a.listing(folder):
                recorder = re.search(r"_(AMAR\d+)\.1\.8000\..*secondMeans\.csv$", name)
                if recorder:
                    head, *rows = csv.reader(io.StringIO(g.a.fetch(name).decode("utf-8-sig")))
                    low, high = ([head.index("Ddec" + b) for b in band] for band in (LOW, HIGH))
                    rows = [r for r in rows if any(a <= r[0][:10] <= b for a, b in SEASONS)]
                    at = np.array([np.datetime64(r[0].replace(" ", "T")) for r in rows])
                    out[recorder[1]] = at, np.array([[10 * np.log10(sum(10 ** (float(r[i]) / 10) for i in band)) for band in (low, high)] for r in rows])
    return out


def of(sea, recorder, day, clock):
    """The median over the minutes of one recording. A minute belongs to it if it begins while it runs."""
    if recorder in sea:
        at, v = sea[recorder]
        begin = np.datetime64(f"{day}T{clock[:2]}:{clock[2:4]}:{clock[4:]}")
        a, b = np.searchsorted(at, [begin - np.timedelta64(30, "s"), begin + np.timedelta64(660, "s")])
        if b - a >= 6:
            return [f"{x:.1f}" for x in np.median(v[a:b], axis=0)]
    return ["", ""]


def table(*folders):
    """One row for each recording. `whale` counts its minutes with a whale, `h0` to `h3` how many of these are below 11, 13 and 16 dB and above, `new` says that T-2565 left the recording out."""
    rows, files = {}, set()
    for new, folder in enumerate(folders):
        for r in g.lines(folder):
            files.add(r["file"])
            if "pieces" in r:
                recorder, clock = re.search(r"/(AMAR\d+)\.1\.\d{8}T(\d{6})Z", r["file"]).groups()
                state = SHOTS if g.has_shots(r) else NONE if len(r["shots"]) < g.FEW else UNCLEAR
                height = [int(np.searchsorted(HEIGHTS, np.median(p["q"]), "right")) for p in r["pieces"] if p]
                rows.setdefault(r["station"], []).append([recorder, r["day"], clock, int(state), r["loud"], r["leak"], len(height), len(r["pieces"]), *(height.count(k) for k in range(4)), new])
    if set(rows) != set(DEVELOPMENT) and files != {j[2] for j in g.choose("test") + left_out()}:
        raise SystemExit("these are not all recordings, or others, no table is written")
    for station, v in sorted(rows.items()):
        sea = levels(station)
        with gzip.GzipFile(HERE / f"{station}.csv.gz", "wb", mtime=0) as f, io.TextIOWrapper(f, newline="") as text:
            w = csv.writer(text, lineterminator="\n")
            w.writerow("recorder day clock shots loud leak whale pieces h0 h1 h2 h3 new low high".split())
            w.writerows(r + of(sea, *r[:3]) for r in sorted(v))
        print(station, len(v), "recordings")


# ---------------------------------------------------------------- the changes


def bridged(state, most):
    """A few unclear recordings between two of the same kind count as that kind."""
    s, i = state.copy(), 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] == UNCLEAR:
            j += 1
        if i < j <= i + most and 0 < i and j < len(s) and s[i - 1] == s[j]:
            s[i:j] = s[j]
        i = max(j, i + 1)
    return s


def changes(state, between, after=SIDE):
    """Where two hours in one state are followed by `after` recordings in the other: +1 for a start and -1 for a stop, the end of the one, the begin of the other."""
    out = []
    for a in range(SIDE, len(state)):
        old = state[a - 1]
        if old in (NONE, SHOTS) and state[a] != old and np.all(state[a - SIDE : a] == old):
            b = a
            while b < min(a + between, len(state) - 1) and state[b] == UNCLEAR:
                b += 1
            if b + after <= len(state) and np.all(state[b : b + after] == 1 - old):
                out.append((1 if old == NONE else -1, a, b))
    return np.array(out, int).reshape(-1, 3)


class Stretch:
    """One recorder in one season, on a grid of 20 minutes. Nothing is joined over its ends."""

    def __init__(self, station, recorder, season, rows):
        self.station, self.recorder, self.season = station, recorder, season
        at = np.array([slot(r["day"], r["clock"])[0] for r in rows])
        self.first = at.min() // DAY * DAY  # whole days
        n = (at.max() // DAY + 1) * DAY - self.first
        self.day0 = datetime.date.fromisoformat(SEASONS[season][0]).toordinal() + self.first // DAY
        if len(set(at)) != len(at):
            raise SystemExit("two recordings in the same 20 minutes")
        for c in ("shots", "loud", "leak", "low", "high", "new"):
            v = np.full(n, np.nan)
            v[at - self.first] = [float(r[c] or "nan") for r in rows]
            setattr(self, c, v)
        self.whale = np.full(n, np.nan)
        self.whale[at - self.first] = [int(r["whale"]) / int(r["pieces"]) for r in rows]
        self.heights = np.zeros((n, 4))
        self.heights[at - self.first] = [[int(r[f"h{k}"]) for k in range(4)] for r in rows]
        self.shots[(self.shots == NONE) & (self.loud > QUIET)] = UNCLEAR

    def week(self, i):
        return (self.day0 + i // DAY) // 7


def stretches(stations):
    out = []
    for s in stations:
        with gzip.open(HERE / f"{s}.csv.gz", "rt") as f:
            rows = list(csv.DictReader(f))
        for key in sorted({(r["recorder"], slot(r["day"], r["clock"])[1]) for r in rows}):
            out.append(Stretch(s, *key, [r for r in rows if (r["recorder"], slot(r["day"], r["clock"])[1]) == key]))
    return out


# ---------------------------------------------------------------- the count


class Look:
    """The changes of some stretches, and what the whales do on their two sides."""

    def __init__(self, parts, bridge=BRIDGE, between=BETWEEN):
        self.parts, rows = parts, []
        for i, p in enumerate(parts):
            p.state = bridged(p.shots, bridge)
            rows += [(i, *c, p.week(c[2])) for c in changes(p.state, between)]
        self.part, self.kind, self.a, self.b, self.week = np.array(rows, int).reshape(-1, 5).T

    def side(self, values, begin, n=SIDE, turn=None):
        """Mean of n recordings from `begin` on, for each change. None if one of them is missing. The whales can be taken `turn` days later than the shots."""
        out = np.full(len(begin), np.nan)
        for i, p in enumerate(self.parts):
            here = np.flatnonzero(self.part == i)
            v, at = values[i], begin[here][:, None] + np.arange(n) + (turn[p.season] * DAY if turn is not None else 0)
            inside = (at >= 0) & (at < len(v))
            out[here] = np.where(inside, v[np.clip(at, 0, len(v) - 1)], np.nan).mean(axis=1)
        return out

    def sides(self, values, turn=None, later=0, n=SIDE):
        """Without shots, with shots: the two hours before the change, and those after it (or `later`)."""
        old, new = self.side(values, self.a - SIDE, SIDE, turn), self.side(values, self.b + later, n, turn)
        return np.where(self.kind > 0, old, new), np.where(self.kind > 0, new, old)


def spread(left):
    """The error of a number from its values without each calendar week, at all stations at once."""
    return float(np.sqrt((len(left) - 1) / len(left) * ((left - left.mean()) ** 2).sum()))


def without(v, week):
    """The mean without each week."""
    _, i = np.unique(week, return_inverse=True)
    n, s = np.bincount(i), np.bincount(i, v)
    return (s.sum() - s) / (n.sum() - n)


def error(v, week):
    return float(np.mean(v)), spread(without(v, week))


def says(off, on, week, like=None, false=(0.0, 0.0), shift=0.0):
    """The rule: a loss? no loss of a fifth? `like`: the factor that makes the minutes with shots comparable with those without, and the same without each week, see `laid`.
    `false`: what false whales can take from the difference and add to it, in shares of the minutes. `shift`: the mean with the whales of other days."""
    factor = np.ones(len(set(week)) + 1) if like is None else np.array([like[w] for w in (None, *np.unique(week))])
    a, b, out = without(on, week), without(off, week), []
    for part, more in ((1.0, false[0]), (1 - FIFTH, false[1])):
        out.append((float(factor[0] * np.mean(on) - part * np.mean(off) - more - shift), Z * spread(factor[1:] * a - part * b)))
    return out[0][0] + out[0][1] < 0, out[1][0] - out[1][1] > 0


def answer(loss, kept):
    return {(True, True): "a loss, of less than a fifth", (True, False): "a loss", (False, True): "no loss of a fifth", (False, False): "undecided"}[loss, kept]


def turns(rng):
    """For each season the days by which the whales are taken later than the shots, 3 to 30 either way. The same at all stations."""
    return rng.integers(AWAY, 31, len(SEASONS)) * rng.choice((-1, 1), len(SEASONS))


def turned(look, values, rng, n, starts=True):
    out = []
    for _ in range(n):
        off, on = look.sides(values, turns(rng))
        ok = np.isfinite(off + on) & (look.kind > 0 if starts else True)
        out.append((np.mean(on[ok] - off[ok]), ok.sum()))
    return np.array(out)


def blocks(look, values):
    """The slow way: two hours after at least four hours of shooting, against two hours after at least eight without. In the same week, at the same recorder and time of day. One difference for each such group, and its week."""
    groups = {}
    for p, v in zip(look.parts, values):
        for i in range(0, len(v) - SIDE + 1, SIDE):
            for state, before in ((SHOTS, 12), (NONE, 24)):
                if i >= before and np.all(p.state[i - before : i + SIDE] == state):
                    groups.setdefault((p.station, p.recorder, p.week(i), i % DAY), {}).setdefault(state, []).append(v[i : i + SIDE].mean())
    both = [(k[2], np.mean(x[NONE]), np.mean(x[SHOTS])) for k, x in groups.items() if len(x) == 2]
    return [np.array(c) for c in zip(*both)] if both else None


def laid(stations, weights):
    """Which part of what the program finds on one side of a start would it find on both sides? From the whales of laid.py, as strong as over the background of this side.
    `weights`: how often each of the four classes of height comes on it. The part without shots, the part with them, and the second over the first: with all weeks (None)
    and without each of them. With this factor only whales that are loud enough for both sides are compared. Nothing if a class or the weeks cannot tell."""
    with open(HERE / ("laid.csv" if stations == STATIONS else "laid-development.csv")) as f:
        rows = list(csv.DictReader(f))
    weeks, parts = sorted({int(r["week"]) for r in rows}), []
    for here, there in (("off", "on"), ("on", "off")):
        n = np.zeros((2, len(weeks), 4))
        for r in rows:
            if r["anchor"] == here:
                n[:, weeks.index(int(r["week"])), int(r["class"])] += int(r[here]), int(r[there])
        n = np.concatenate([n.sum(axis=1, keepdims=True), n.sum(axis=1, keepdims=True) - n], axis=1)  # all weeks, then without each of them
        if len(weeks) < ENOUGH[1] or (n[0][:, weights[here] > 0] == 0).any():
            return None
        parts.append((weights[here] * n[1] / np.maximum(n[0], 1)).sum(axis=1))
    if (parts[0] <= 0).any():
        return None
    return float(parts[0][0]), float(parts[1][0]), dict(zip((None, *weeks), parts[1] / parts[0]))


def whales(parts):
    return [p.whale for p in parts]


def feigned():
    """What the program takes for whales at the starts of the shallow station: how many starts and weeks, the share of the minutes on both sides, the least that
    shots take away and the most that they add, against the whole share without shots and against 80% of it."""
    look = Look(stretches(SHALLOW))
    off, on = (x[look.kind > 0] for x in look.sides(whales(look.parts)))
    week = look.week[look.kind > 0]
    if len(off) < ENOUGH[0] or len(set(week)) < ENOUGH[1]:
        return len(off), len(set(week)), 0.0, 0.0, None
    (a, e), (b, f) = error(on - off, week), error(on - (1 - FIFTH) * off, week)
    return len(off), len(set(week)), off.mean(), on.mean(), (min(a - Z * e, 0.0), max(b + Z * f, 0.0))


def one(name, off, on, week, say=print):
    v, e = error(on - off, week)
    say(
        f"{name}: {len(off)} changes in {len(set(week))} weeks, {100 * off.mean():.1f}% of the minutes without shots and {100 * on.mean():.1f}% with them, {100 * v:+.1f} points ({100 * (v - Z * e):+.1f} to {100 * (v + Z * e):+.1f}), {v / off.mean():+.0%} of them ({(v - Z * e) / off.mean():+.0%} to {(v + Z * e) / off.mean():+.0%})"
    )
    return v, e


def tell(stations=STATIONS, say=print):
    parts = stretches(stations)
    look, w = Look(parts), whales(parts)
    say(f"{sum(int(np.isfinite(p.shots).sum()) for p in parts)} recordings of {len(parts)} stretches: " + ", ".join(f"{sum(int((p.shots == s).sum()) for p in parts)} {n}" for s, n in ((SHOTS, "with shots"), (NONE, "without"), (UNCLEAR, "unclear"))))
    off, on = look.sides(w)
    start = look.kind > 0
    v, e = one("THE COUNT, starts", off[start], on[start], look.week[start], say)
    s = off[start], on[start], look.week[start]
    plain = says(*s)
    say(f"  by itself: {answer(*plain)}")
    t = turned(look, w, np.random.default_rng(SEED), 4000)
    say(f"  the whales of other days: {100 * t[:, 0].mean():+.2f} points, spread {100 * t[:, 0].std():.2f}, {t[:, 1].mean():.0f} starts on average, {np.mean(t[:, 0] <= v):.1%} of them as low as the count")
    heights = {n: np.sum([parts[i].heights[x : x + SIDE].sum(axis=0) for i, k, x in zip(look.part, look.kind, at) if k > 0], axis=0) for n, at in (("off", look.a - SIDE), ("on", look.b))}
    heights = {n: x / x.sum() for n, x in heights.items()}
    for here, name in (("off", "without"), ("on", "with")):
        say(f"  heights of the minutes with a whale {name} shots: " + ", ".join(f"{x:.0%} {n}" for x, n in zip(heights[here], ("below 11 dB", "11 to 13", "13 to 16", "from 16 on"))))
    r = laid(stations, heights)
    if r:
        e = Z * spread(np.array([x for w, x in r[2].items() if w]))
        say(f"  laid whales: of those found without shots {r[0]:.1%} are found on both sides, of those found with shots {r[1]:.1%}. So the minutes with shots count {r[2][None]:.3f} times ({r[2][None] - e:.3f} to {r[2][None] + e:.3f})")
    else:
        say("  laid whales: too few to say anything")
    n, weeks, share, more, false = feigned() if stations == STATIONS else (0, 0, 0.0, 0.0, (0.0, 0.0))
    say(
        f"  shallow station: {n} starts in {weeks} weeks, {100 * share:.2f}% of the minutes without shots and {100 * more:.2f}% with them"
        + (", too few to say anything" if false is None else f". False whales can take {-100 * false[0]:.2f} points away and add {100 * false[1]:.2f}")
    )
    hard = says(*s, r[2], false, t[:, 0].mean()) if r and false else (False, False)
    say(f"  with all of this at once: {answer(*hard)}")
    wrong = made(stations, say=lambda _: None)
    good = wrong[0.0][0] <= MISTAKES, wrong[FIFTH][1] <= MISTAKES
    say(f"  mistakes of the rule on whales of other days: a loss without one in {wrong[0.0][0]:.2%} of the trials, no loss of a fifth where a fifth is lost in {wrong[FIFTH][1]:.2%}")
    say("ANSWER: " + answer(*(all(x) for x in zip(plain, hard, good))))

    say("\nBeside it, no verdict")
    one("stops", off[~start], on[~start], look.week[~start], say)
    b = blocks(look, w)
    one("slow: after four hours of shooting, against eight without, blocks of two hours", b[1], b[2], b[0], say)
    late_off, late_on = look.sides(w, later=SIDE, n=12)
    long = np.array([k > 0 and np.all(parts[i].state[b : b + 18] == SHOTS) for i, k, b in zip(look.part, look.kind, look.b)])
    one("hours two to six after a start, against the two before it", late_off[long], late_on[long], look.week[long], say)
    quiet = np.array([k > 0 and a >= 24 and np.all(parts[i].state[a - 24 : a] == NONE) for i, k, a in zip(look.part, look.kind, look.a)])
    one("starts after eight hours or more without shots", off[quiet], on[quiet], look.week[quiet], say)
    for name, key in (("station", [p.station for p in parts]), ("year", [SEASONS[p.season][0][:4] for p in parts])):
        for x in sorted(set(key)):
            here = start & np.array([key[i] == x for i in look.part])
            if here.any():
                one(f"starts, {name} {x.removeprefix('stn')}", off[here], on[here], look.week[here], say)

    def shots(values):
        return look.side(values, look.b)

    loud, leak = shots([p.loud for p in parts]), shots([(p.leak > g.LEAK).astype(float) for p in parts])
    sea = look.sides([p.high for p in parts])
    half = np.median(loud[start])
    one(f"starts, the louder half (shots {half:.0f} dB and more over the background)", *(x[start & (loud >= half)] for x in (off, on, look.week)), say)
    one("starts, the fainter half", *(x[start & (loud < half)] for x in (off, on, look.week)), say)
    one("starts, no shot heard in the click band", *(x[start & (leak == 0)] for x in (off, on, look.week)), say)
    one("starts, the click band within 1 dB of before", *(x[start & (np.abs(sea[1] - sea[0]) < 1)] for x in (off, on, look.week)), say)
    for name, band in (("click band, 2 to 3.15 kHz,", sea), ("band of the shots, 40 to 160 Hz,", look.sides([p.low for p in parts]))):
        a, b = band[0][start], band[1][start]
        say(
            f"the {name} at the starts: {np.nanmedian(a):.1f} dB re 1 uPa in the middle without shots, {np.nanmedian(b):.1f} with them. The difference at each start: {np.nanmedian(b - a):+.1f} dB (quarters {np.nanpercentile(b - a, 25):+.1f} and {np.nanpercentile(b - a, 75):+.1f})"
        )
    for name, other in (("no unclear recording bridged", Look(parts, 0)), ("no unclear recording between the sides", Look(parts, BRIDGE, 0))):
        o, w2, s2 = other.sides(w), other.week, other.kind > 0
        one("starts, " + name, o[0][s2], o[1][s2], w2[s2], say)
    Look(parts)  # the states as in the count again
    old = [np.where(p.new == 1, np.nan, p.whale) for p in parts]
    o = look.sides(old)
    ok = start & np.isfinite(o[0] + o[1])
    one("starts, only days that T-2565 has", o[0][ok], o[1][ok], look.week[ok], say)


def made(stations=STATIONS, trials=2000, say=print):
    """The rule on whales of other days, which cannot know the shots, and on the same whales when a part of the recordings with shots falls silent. How often it says a loss, and no loss of a fifth."""
    parts = stretches(stations)
    look, w, rng, out = Look(parts), whales(parts), np.random.default_rng([SEED, 1]), {}
    start = look.kind > 0
    say("silent recordings | says a loss | says no loss of a fifth | starts")
    for lost in (0.0, 0.05, 0.1, 0.15, FIFTH, 0.25, 0.3, 0.4):
        got, n = [], []
        for _ in range(trials):
            turn = turns(rng)
            v = []
            for p, x in zip(parts, w):
                back = turn[p.season] * DAY
                at = np.flatnonzero(p.state == SHOTS) + back
                at = at[(at >= 0) & (at < len(x))]
                y = x.copy()
                y[at[rng.random(len(at)) < lost]] *= 0  # what is missing stays missing
                v.append(y)
            off, on = look.sides(v, turn)
            ok = start & np.isfinite(off + on)
            got.append(says(off[ok], on[ok], look.week[ok]))
            n.append(ok.sum())
        out[lost] = tuple(np.mean(got, axis=0))
        say(f"{lost:4.0%} | {out[lost][0]:6.2%} | {out[lost][1]:6.2%} | {np.mean(n):.0f}")
    return out


def main(step="", *rest):
    if step == "scan" and len(rest) == 3:
        k, n = int(rest[1]), int(rest[2])
        g.each(g.work, [(j[2], j) for j in left_out()[k::n]], rest[0])
    elif step == "table" and rest:
        table(*rest)
    elif step in ("made", "tell") and rest in ((), ("development",)):
        {"made": made, "tell": tell}[step](DEVELOPMENT if rest else STATIONS)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(*sys.argv[1:])
