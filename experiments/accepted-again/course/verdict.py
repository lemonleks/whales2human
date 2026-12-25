"""Step 9 of the plan and the tests of part 1: score, intervals, strangers, twins, verdict.

Only functions. score.py runs them on the real trains, gate_audio.py and
gate_tracks.py on made-up worlds, so that all three pass through the same code.
"""
import math
import numpy as np
import trains as T

DRAWS, BOOT, CHUNK = 2000, 10000, 500
NEAR, HOUR, DAY_LOW, DAY_HIGH = 20.0, 1.5, 3, 15
PUBLISHED = 0.33
DAY_CUT = 0.025                       # for both forms of p_day; set on made-up worlds only


def ratio(a, b):
    """a / b, and not-a-number where b is 0."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    return np.divide(a, b, out=np.full(np.broadcast(a, b).shape, np.nan), where=b > 0)


def clip(slope, se):
    return np.clip(slope / se, -T.CLIP, T.CLIP)


# ---------- twins (rival R1) ----------

def steady_share(a, b, how):
    """Share of a's clicks whose lag to b is within 3 ms of the median of the 20 lags before."""
    if len(a) < 40 or len(b) < 2:
        return 0.0
    k = np.searchsorted(b, a); left = np.where(k > 0, a - b[np.maximum(k - 1, 0)], np.inf)
    right = np.where(k < len(b), b[np.minimum(k, len(b) - 1)] - a, np.inf)
    lag = dict(nearest=np.where(left < right, -left, right), next=right, before=-left)[how]
    good = np.abs(lag) <= 1.5
    lag = lag[good]
    if len(lag) < 40:
        return 0.0
    middle = np.median(np.lib.stride_tricks.sliding_window_view(lag, 20)[:-1], axis=1)
    return float((np.abs(lag[20:] - middle) <= 0.003).sum() / (len(a) - 20))


def twin(a, b, ways=("nearest", "next", "before")):
    """T and its control (b moved by 37 s), each the largest over the ways of choosing b's click."""
    lo, hi = max(a[0], b[0]), min(a[-1], b[-1])
    aa, bb = a[(a >= lo) & (a <= hi)], b[(b >= lo - 1.5) & (b <= hi + 1.5)]
    moved = b + 37.0
    ac = a[(a >= max(a[0], moved[0])) & (a <= min(a[-1], moved[-1]))]
    return max(steady_share(aa, bb, w) for w in ways), max(steady_share(ac, moved, w) for w in ways)


# ---------- strangers (rival R2) ----------

def strangers(trains, rows, same_hour=True, block=T.BLOCK, apart=T.APART):
    """For every pair the trains that may stand in for whale b.

    Flat table: pair, train, cosine to whale a, slope, error. The stand-in's drift
    is measured over a stretch as long as the pair's overlap, in the middle of it.
    """
    mid = np.array([(x["t"][0] + x["t"][-1]) / 2 for x in trains]); n = len(trains)
    az = np.array([T.at(x, m) for x, m in zip(trains, mid)])
    when = np.array([x["start"] for x in trains]) + mid
    date = np.array([math.floor(x["start"] / 86400) for x in trains])
    recorder = np.array([x["recorder"] for x in trains]); out = []; seen = {}
    for p, r in enumerate(rows):
        i, j = int(r[0]), int(r[1]); centre = (r[7] + r[8]) / 2; long = r[8] - r[7]
        a, b = T.at(trains[i], centre), T.at(trains[j], centre)
        away = np.abs(date - date[j])
        ok = (recorder == recorder[j]) & (np.abs(T.wrap(az - b)) <= NEAR) & (np.abs(T.wrap(az - a)) >= apart)
        if same_hour:
            gap = np.abs((when - trains[j]["start"] - centre + 43200) % 86400 - 43200)
            ok &= (away >= DAY_LOW) & (away <= DAY_HIGH) & (gap <= HOUR * 3600)
        else:
            ok &= away >= 1
        for k in np.flatnonzero(ok):
            key = (k, round(long, 3))
            if key not in seen:
                x = trains[k]; half = min(long, x["t"][-1] - x["t"][0]) / 2
                seen[key] = T.drift(x["t"], x["az"], mid[k] - half, mid[k] + half, block)
            if seen[key] is not None:
                out.append((p, k, math.cos(math.radians(az[k] - a)), *seen[key]))
    return np.array(out).reshape(-1, 5)


class Draws:
    """Which stand-in each pair gets in each draw.

    by_day=False: every pair draws on its own.
    by_day=True: all pairs of a station-day draw their stand-ins from one and the
    same other day (where that day has one for them), because whales of one day
    are not independent of each other.
    """
    def __init__(self, table, day_of_pair, day_of_train, seed, draws=DRAWS, by_day=True):
        rng = np.random.default_rng(seed)
        pair = table[:, 0].astype(int)
        self.use = np.unique(pair)                      # pairs with at least one stand-in
        self.pick = np.empty((draws, len(self.use)), np.int32)
        first = np.searchsorted(pair, self.use); many = np.searchsorted(pair, self.use, "right") - first
        self.pick[:] = first + (rng.random(self.pick.shape) * many).astype(int)
        if by_day and len(self.use):
            other = np.asarray(day_of_train)[table[:, 1].astype(int)]
            days = np.asarray(day_of_pair)[self.use]
            for d in np.unique(days):
                cols = np.flatnonzero(days == d)
                rows = np.concatenate([np.arange(first[c], first[c] + many[c]) for c in cols])
                choices = np.unique(other[rows]); chosen = choices[rng.integers(len(choices), size=draws)]
                for c in cols:
                    span = np.arange(first[c], first[c] + many[c])
                    for x in np.unique(other[span]):
                        have = span[other[span] == x]; at = np.flatnonzero(chosen == x)
                        self.pick[at, c] = have[rng.integers(len(have), size=len(at))]

    def scores(self, za, table_cos, table_z):
        """za: clipped z of whale a per pair; table_*: cosine and clipped z per row of the table."""
        term = table_cos * table_z
        t = term[self.pick] * za[self.use]
        return ratio(t.sum(1), np.abs(t).sum(1))


def p_of(observed, drawn):
    """Never below 1 / (draws + 1); a draw without a score counts against us."""
    return (1 + int(np.sum(~(drawn < observed)))) / (len(drawn) + 1)


def swapped(rows):
    """The same pairs with a and b exchanged, to replace the other whale as well."""
    return rows[:, [1, 0, 2, 5, 6, 3, 4, 7, 8]]


def expected(table, z_kept, table_z, pairs):
    """Per pair: mean term and mean absolute term over all its stand-ins; 0 where it has none."""
    p = table[:, 0].astype(int); term = z_kept[p] * table[:, 2] * table_z; many = np.bincount(p, minlength=pairs)
    f = lambda x: np.nan_to_num(ratio(np.bincount(p, x, pairs), many))
    return f(term), f(np.abs(term))


def day_difference(term, strange, strange_size, day, n, weights):
    """Is S larger than the score with strangers, when whole station-days are redrawn?

    Returns the difference, its 95% interval and p = share of redraws at or below 0.
    This was added because the plan's p treats the days we happen to have as fixed (see notes.md).
    """
    top, low = day_sums(term, day, n); a, b = np.bincount(day, strange, n), np.bincount(day, strange_size, n)
    d = ratio(weights @ top, weights @ low) - ratio(weights @ a, weights @ b); d = d[np.isfinite(d)]
    if len(d) < len(weights) / 2 or not b.sum() > 0:
        return np.nan, (np.nan, np.nan), 1.0
    return float(ratio(top.sum(), low.sum()) - ratio(a.sum(), b.sum())), tuple(np.percentile(d, [2.5, 97.5])), (1 + int(np.sum(d <= 0))) / (len(d) + 1)


def against_strangers(cos, za, zb, table, zt, other, zo, day, n, weights):
    """The two forms of the added test, each as day_difference gives it. Both whales of a pair are replaced in turn.

    First: S of all pairs against the strangers' score of the pairs that have one.
    Second (amendment): on the same pairs; a pair's own term counts once for each of its whales that has a stranger.
    """
    m = len(za); term = cos * za * zb
    a, size_a = expected(table, za, zt, m); b, size_b = expected(other, zb, zo, m)
    has = lambda t: (np.bincount(t[:, 0].astype(int), minlength=m) > 0).astype(float)
    return (day_difference(term, a + b, size_a + size_b, day, n, weights),
            day_difference(term * (has(table) + has(other)), a + b, size_a + size_b, day, n, weights))


# ---------- score and interval ----------

def day_sums(term, day, n):
    return np.bincount(day, term, n), np.bincount(day, np.abs(term), n)


def boot_weights(n, seed=1, draws=BOOT):
    """How often each station-day is drawn, one row per draw."""
    rng = np.random.default_rng(seed)
    pick = rng.integers(n, size=(draws, n)); w = np.zeros((draws, n))
    np.add.at(w, (np.arange(draws)[:, None], pick), 1.0)
    return w


def interval(top, low, weights):
    """Percentile interval of the ratio; draws whose denominator is 0 are left out."""
    s = ratio(weights @ top, weights @ low); s = s[np.isfinite(s)]
    return tuple(np.percentile(s, [2.5, 97.5])) if len(s) else (np.nan, np.nan)


def tests(cos, za, zb, day, n, twins, weights, cache):
    """Everything the verdict needs, except the strangers. day: number in date order, 0 .. n-1."""
    term = cos * za * zb; got = {}
    top, low = day_sums(term, day, n)
    got["S"] = float(ratio(top.sum(), low.sum())); got["ci"] = interval(top, low, weights)
    plain = za * zb
    for name, side in (("same", cos > 0.5), ("opposite", cos < -0.5)):
        a, b = day_sums(plain[side], day[side], n)
        got[name] = float(ratio(a.sum(), b.sum()))
        got[name + "_sums"] = (a, b)
    a, b = day_sums(term[~twins], day[~twins], n)
    got["S_no_twins"] = float(ratio(a.sum(), b.sum())); got["ci_no_twins"] = interval(a, b, weights)
    half = (n + 1) // 2                                    # time-ordered halves of the station-days with pairs
    got["halves"] = float(ratio(top[:half].sum(), low[:half].sum())), float(ratio(top[half:].sum(), low[half:].sum()))
    heavy = np.sort(np.argsort(-low)[:2]); rest = np.delete(np.arange(n), heavy)
    if len(rest) not in cache:
        cache[len(rest)] = boot_weights(len(rest), 2)
    got["heavy"] = heavy; got["ci_no_two"] = interval(top[rest], low[rest], cache[len(rest)])
    got["S_no_two"] = float(ratio(top[rest].sum(), low[rest].sum()))
    got["top"], got["low"] = top, low
    return got


def verdict_a(got):
    """Does the measurement come back from separate code? (amendment, question A)

    The one rule that needs the author's table, enough trains, is checked in compare.py after the score.
    """
    half = PUBLISHED / 2
    if (got["ci"][0] > 0 and got["S"] >= half and got["opposite"] < 0 and got["ci_no_twins"][0] > 0
            and min(got["halves"]) > 0):
        return "reproduced"
    return "not reproduced" if got["ci"][1] < half else "undecided"


def verdict_b(got, p, p_day, p_same, twin_share):
    """Do whales of one recording beat strangers of the same hour? (amendment, question B)

    The rules of the plan, with both forms of p_day beside its p. It never says 'falls'.
    'stands' asks for its own five conditions AND none of the marks of 'weakened'.
    The second value says whether the five conditions alone are met.
    """
    first = got["ci"][0] > 0; third = got["ci_no_twins"][0] > 0
    second = p < 0.05 and p_day < DAY_CUT and p_same < DAY_CUT
    five = first and second and third and got["opposite"] < 0 and min(got["halves"]) > 0
    # opposite < 0: a lander that turns makes S beat strangers too, but not this (second amendment)
    if not (first and second and third and got["opposite"] < 0):
        return "undecided", five
    weak = (got["S"] < PUBLISHED / 2 or not got["ci_no_two"][0] > 0 or not min(got["halves"]) > 0
            or twin_share >= 0.20)
    return ("weakened" if weak else "stands"), five


def row(a, b):
    """What the README row becomes."""
    if a == "reproduced":
        return {"stands": "the row stands", "weakened": "weakened"}.get(
            b, "measured again by separate code; not shown to beat strangers of the same hour, "
               "in a test that would miss a true finding about half the time")
    return "the row falls" if a == "not reproduced" else "undecided"
