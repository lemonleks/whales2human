"""Second program for plan.md, written from its text by an agent (Claude Sonnet) that had not seen beat.py or its output.
Afterwards only the two folders below were changed.

recount.py cases SEASON...    counts only
recount.py score SEASON...    the test on the REAL pairs
recount.py fake SEASON...     the same score with the slow clicks of another day in place of the row's own
recount.py toy                made-up whales, with and without a reaction
"""

import os
import sys
import zlib
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
SCAN = Path(os.environ["WORK"])          # the folder that beat.py clicks filled
sys.path[:0] = [str(REPO / "slow-listeners"), str(REPO / "adeon")]
import json

import lander
import slow

turn = slow.turn
DRAWS, HARM = 400, dict(delay=8, pause=4)


def seed(*what):
    return np.random.default_rng(zlib.crc32(repr(what).encode()))


# ------------------------------------------------------------------ steps 1 to 4
def slow_clicks(t, az, d, row):
    """Step 2: found again by the rule of the row, holes filled with its beat. None if fewer than four found."""
    m = abs(turn(az - row["bearing"])) < 6
    if m.sum() < 4:
        return None
    b, e, _, low, a = slow.events(t[m], d[m, 1], d[m, 9], az[m])
    gap = np.r_[99, b[1:] - e[:-1]]
    ok = (
        (e - b < 0.6)
        & (gap > 2.5)
        & (np.r_[gap[1:], 99] > 2.5)
        & (low > 0.55)
        & (abs(turn(a - row["bearing"])) < 4)
    )
    x = b[ok & (b > row["begin"] - 0.1) & (b < row["end"] + 0.1)]
    if len(x) < 4:
        return None
    anchors = list(x)
    if x[0] - row["begin"] > 0.5:
        anchors.insert(0, row["begin"])
    if row["end"] - x[-1] > 0.5:
        anchors.append(row["end"])
    s = [anchors[0]]
    for p, q in zip(anchors, anchors[1:]):
        s += list(np.linspace(p, q, max(1, int(round((q - p) / row["gap"]))) + 1)[1:])
    return np.array(s), len(x)


def merge(t, snr):
    """Step 3: clicks less than 0.2 s after the one before are one, the first within 6 dB of the strongest."""
    if not len(t):
        return t
    cut = np.r_[0, np.flatnonzero(np.diff(t) >= 0.2) + 1, len(t)]
    return np.array(
        [t[i + np.argmax(snr[i:j] >= snr[i:j].max() - 6)] for i, j in zip(cut, cut[1:])]
    )


def load(seasons):
    rows, cases, present = [], [], {}
    for season in seasons:
        _, B, L = slow.read([str(REPO / "slow-listeners" / season)])
        cal = {
            k: np.array(v)
            for k, v in json.loads(
                (REPO / "slow-listeners" / "array.json").read_text()
            )[season].items()
        }
        names = sorted(n for n in B if (SCAN / season / f"{n}.npz").exists())
        present[season] = (
            len(list((SCAN / season).glob("AMAR*Z.npz"))),
            len(names),
            len(B),
        )
        for name in names:
            d = lander.usable(np.load(SCAN / season / f"{name}.npz")["d"])
            if len(d) < 5:
                continue
            d, u = lander.directions(d, cal, 11.8)
            t, az = d[:, 0].astype(float), lander.azel(u, cal["up"])[0]
            for k, row in enumerate(B[name]):
                got = slow_clicks(t, az, d, row)
                if got is None:
                    continue
                rows.append(
                    dict(
                        season=season,
                        rec=name,
                        day=name.split(".")[1][:8],
                        week=slow.minute(name) // 10080,
                        s=got[0],
                        found=got[1],
                        listed=int(row["clicks"]),
                        snr=row["snr"],
                        key=(name, k),
                    )
                )
                for who, bearing, _, _ in L.get(name, []):
                    if who != "listener":
                        continue
                    m = (abs(turn(az - bearing)) < 6) & (
                        abs(turn(az - row["bearing"])) >= 15
                    )
                    h = merge(t[m], d[m, 1])
                    n = int(((h >= got[0][0]) & (h <= got[0][-1])).sum())
                    if n >= 15:
                        cases.append(
                            dict(row=len(rows) - 1, t=h, n=n, key=(name, k, bearing))
                        )
    return rows, cases, present


# ------------------------------------------------------------------ steps 5 to 7
def values(t):
    """Every interval: log over the median of its neighbours, times over it, begin, end"""
    d = np.diff(t)
    if len(d) < 3:
        return (np.zeros(0),) * 4
    pad = np.r_[
        np.nan, np.nan, np.where((d >= 0.25) & (d <= 1.6), d, np.nan), np.nan, np.nan
    ]
    nb = np.stack([pad[i : i + len(d)] for i in (0, 1, 3, 4)], 1)
    ok = np.isfinite(nb).sum(1) >= 2
    ratio = d[ok] / np.nanmedian(nb[ok], 1)
    return np.log(ratio), ratio, t[:-1][ok], t[1:][ok]


def items(t, s, check=False):
    """The delay values with their times and the pause values with theirs, between the first and last slow click"""
    v, ratio, a, b = values(t)
    inside = lambda x: (x >= s[0]) & (x < s[-1])
    k = (abs(v) <= 0.15) & inside(b)
    p = inside(a)
    if check:
        for x in s:
            k &= ~((a <= x + 1.0) & (b >= x - 0.1))
            p &= ~((a >= x - 1) & (a <= x + 1))
    return dict(
        delay=(v[k], b[k]),
        pause=(((ratio > 3.5) & (ratio < 12)).astype(float)[p], a[p]),
    )


def phase(x, s):
    i = np.clip(np.searchsorted(s, x, "right") - 1, 0, len(s) - 2)
    return (x - s[i]) / (s[i + 1] - s[i])


def laid(other, first, last):
    """Step 9: another row's slow clicks from the same beginning, its intervals repeated until they reach the end"""
    d = np.diff(other)
    d = np.tile(d, int((last - first) / d.sum()) + 1)
    return first + np.r_[0, np.cumsum(d)]


# ------------------------------------------------------------------ step 8
def excess(v, phases, harmonics):
    """phases: one row for each set of slow clicks. Squared sums less their mean over all orders of the values."""
    n = len(v)
    if n < 2 or np.ptp(v) == 0:
        return np.zeros(len(phases))
    z = np.clip((v - v.mean()) / v.std(), -3, 3)
    one = np.exp(2j * np.pi * phases)
    e, out = one.copy(), 0.0
    for _ in range(harmonics):
        total = abs(e.sum(1)) ** 2
        out += abs(e @ z) ** 2 - (
            z.mean() ** 2 * total + z.var(ddof=1) * (n - total / n)
        )
        e *= one
    return out


# ------------------------------------------------------------------ steps 9 and 10
def partners(rows):
    """For every row 400 rows of other days of the same season, with replacement"""
    out = []
    for r in rows:
        pool = [
            i
            for i, o in enumerate(rows)
            if o["season"] == r["season"] and o["day"] != r["day"]
        ]
        if not pool:
            sys.exit(f"no row of another day in season {r['season']}")
        out.append(seed("deaf", r["key"]).choice(pool, DRAWS))
    return out


def plant(t, s, what, size, rng):
    """delay: size in s. pause: share of the slow clicks."""
    at = s + rng.uniform(0, 10)
    if what == "delay":
        return t + size * np.searchsorted(at, t, "left")
    keep = np.ones(len(t), bool)
    for x in at[rng.random(len(at)) < size]:
        keep &= ~((t > x) & (t < x + rng.uniform(1.5, 5)))
    return t[keep]


def table(rows, cases, pool, what, own, planted=None, check=False):
    """For every case: real score, then the 400 deaf ones. own: the slow clicks that count as the row's."""
    out = np.zeros((len(cases), DRAWS + 1))
    for c, case in enumerate(cases):
        s, t = own[case["row"]], case["t"]
        if planted is not None:
            rng = seed("plant", what, case["key"])
            if rng.random() < 0.75:
                t = plant(t, s, what, planted, rng)
        v, x = items(t, s, check)[what]
        if not len(v):
            continue
        phases = np.array(
            [phase(x, s)]
            + [phase(x, laid(rows[j]["s"], s[0], s[-1])) for j in pool[case["row"]]]
        )
        out[c] = excess(v, phases, HARM[what])
    return out


def jack(x, n, week):
    """Sum of x over sum of n, its error leaving out each week"""
    u, i = np.unique(week, return_inverse=True)
    X, N = np.bincount(i, x), np.bincount(i, n)
    g = len(u)
    if g < 2:
        return x.sum() / n.sum(), np.nan
    out = (X.sum() - X) / (N.sum() - N)
    return x.sum() / n.sum(), np.sqrt((g - 1) / g * ((out - out.mean()) ** 2).sum())


def score(rows, cases, own=None, say=print):
    own = own or [r["s"] for r in rows]
    pool = partners(rows)
    n = np.array([c["n"] for c in cases], float)
    week = np.array([rows[c["row"]]["week"] for c in cases])
    less = lambda m: m[:, 0] - m[:, 1:].mean(1)
    said = {}
    for what, size, label in (
        ("delay", 0.02, "20 ms later"),
        ("pause", 0.25, "silent after 1 in 4"),
    ):
        m = table(rows, cases, pool, what, own)
        x = less(m)
        s, e = jack(x, n, week)
        deaf = (m[:, 1:] - m[:, 1:].mean(1)[:, None]).sum(0) / n.sum()
        high = (deaf >= s).mean()
        p = less(table(rows, cases, pool, what, own, planted=size))
        planted, pe = jack(p, n, week)
        adds, ae = jack(p - x, n, week)
        more, me = jack(p - 2 * x, n, week)
        c, ce = jack(less(table(rows, cases, pool, what, own, check=True)), n, week)
        yes = s > 2.24 * e and high <= 0.0125
        no = more > 2.24 * me and adds > 2.24 * ae
        word = "undecided" if yes == no else "yes" if yes else "no"
        holds = c > 1.96 * ce
        if word == "yes" and not holds:
            word = "undecided (yes fails the check)"
        said[what] = word
        say(
            f"{what}: score {s:+.5f} +- {e:.5f} ({s / e:+.2f} errors), deaf sums at least as high {high:.2%}"
        )
        say(
            f"  planted {label}: {planted:+.5f} +- {pe:.5f}; adds {adds:+.5f} +- {ae:.5f} ({adds / ae:+.2f}); adds more than the slow clicks did {more:+.5f} +- {me:.5f} ({more / me:+.2f})"
        )
        say(f"  check of a yes: {c:+.5f} +- {ce:.5f} ({c / ce:+.2f}, limit 1.96)")
        say(f"  -> {word}")
    w = list(said.values())
    verdict = "yes" if "yes" in w else "no" if w == ["no", "no"] else "undecided"
    if verdict == "undecided" and "no" in w:
        verdict += ", no for the " + next(k for k, v in said.items() if v == "no")
    if len(cases) < 300 or len(np.unique(week)) < 25:
        verdict = "no verdict (fewer than 300 cases or 25 weeks)"
    say("verdict: " + verdict)
    return said


def counts(rows, cases, present):
    for season, (files, have, listed) in present.items():
        print(
            f"{season}: {files} click tables, {have} of {listed} recordings with a row"
        )
    used = sorted({c["row"] for c in cases})
    print(
        f"rows with 4 slow clicks or more found: {len(rows)}; all listed clicks found in {sum(r['found'] >= r['listed'] for r in rows)}"
    )
    print(
        f"cases {len(cases)}, rows with a case {len(used)}, recordings {len({rows[i]['rec'] for i in used})}, weeks {len({rows[i]['week'] for i in used})}"
    )
    print(
        f"slow clicks {sum(len(rows[i]['s']) for i in used)} in the rows with a case ({sum(len(rows[c['row']]['s']) for c in cases)} counted for each case), of them filled in "
        f"{sum(len(rows[i]['s']) - rows[i]['found'] for i in used)}; hunting clicks {sum(c['n'] for c in cases)}"
    )


# ------------------------------------------------------------------ tests
def another_day(rows):
    out = []
    for r in rows:
        pool = [o for o in rows if o["season"] == r["season"] and o["day"] != r["day"]]
        out.append(
            laid(
                pool[seed("fake", r["key"]).integers(len(pool))]["s"],
                r["s"][0],
                r["s"][-1],
            )
        )
        out[-1] = out[-1][out[-1] <= r["s"][-1] + 8]
    return out


def toy(kind, k, size=0.0, count=600):
    """Made-up whales: a beat of 0.5 s with 3% jitter and slow drift, lost clicks, rows of 8 slow clicks in 40 weeks"""
    rng = np.random.default_rng(k)
    rows, cases = [], []
    for i in range(count):
        s = 100 + np.cumsum(
            rng.uniform(5, 8) * np.exp(0.04 * rng.standard_normal(rng.integers(5, 14)))
        )
        d = rng.uniform(0.45, 0.6) * np.exp(
            0.03 * rng.standard_normal(400)
            + 0.05 * np.sin(np.arange(400) / 30 + rng.uniform(0, 6))
        )
        d[rng.random(400) < 0.003] *= 6
        t = 90 + np.cumsum(d)
        if kind:
            if rng.random() < 0.75:
                t = plant(t, s, kind, size, rng)
        t = t[rng.random(len(t)) > 0.05]
        rows.append(
            dict(
                season="toy",
                rec=str(i),
                day=str(i % 120),
                week=i % 40,
                s=s,
                key=(str(i), 0),
            )
        )
        cases.append(
            dict(
                row=i,
                t=t,
                n=int(((t >= s[0]) & (t <= s[-1])).sum()),
                key=(str(i), 0, k),
            )
        )
    return rows, cases


def demo():
    assert np.allclose(
        merge(np.array([1.0, 1.1, 1.25, 2.0]), np.array([5.0, 15, 20, 3])), [1.1, 2.0]
    )
    assert np.allclose(
        laid(np.array([0.0, 5, 11]), 100, 125), [100, 105, 111, 116, 122, 127, 133]
    )
    v = np.arange(6.0)
    ph = np.random.default_rng(0).random((1, 6))
    z = (v - v.mean()) / v.std()
    orders = [z[np.random.default_rng(i).permutation(6)] for i in range(20000)]
    by_hand = abs(z @ np.exp(2j * np.pi * ph[0])) ** 2 - np.mean(
        [abs(o @ np.exp(2j * np.pi * ph[0])) ** 2 for o in orders]
    )
    assert abs(excess(v, ph, 1)[0] - by_hand) < 0.1
    for kind, size in ((None, 0), ("delay", 0.02), ("delay", -0.02), ("pause", 0.25)):
        print(f"--- made-up whales, {kind or 'nothing'} {size or ''}")
        score(*toy(kind, 1, size))


if __name__ == "__main__":
    what, *seasons = sys.argv[1:] or ["toy"]
    if what == "toy":
        demo()
    else:
        rows, cases, present = load(seasons)
        counts(rows, cases, present)
        if what == "fake":
            own = another_day(rows)
            score(rows, cases, own)
        elif what == "score":
            score(rows, cases)
