"""How much hangs on small things? Added after the count, most of it asked for by a reviewer (GPT-6.3 Astra), the ranges and the look at all recordings with a whale by @cheack. It changes no verdict

python3 after.py                 from the tables in this folder
python3 after.py rhythm OUT [winter]    strict.csv, or winter-strict.csv for the recordings of plan-winter.md: every stretch of a train with eight gaps in a row or more that differ by less than 0.5 ms, as a machine's do. OUT is what measure.py run has written
"""

import pathlib
import sys

import numpy as np
import pandas as pd

import pilot
import tell
from fetch import save

HERE = tell.HERE


def points(q, w, part=None):
    """Spring less autumn in the three pairs. w: the ears of autumn. part: what the judges leave"""
    a = tell.shares(q) * (1 if part is None else part)
    return np.array([w[y] * a[y] - a[x] for x, y in tell.PAIRS])


def said(name, d):
    print(f"{name}: {', '.join(f'{v:+.1f}' for v in d)}, mean {np.mean(d):.2f}")


def redrawn(r, v, draws=20000, block=7):
    """A season's share again and again, from its own days in blocks of seven that follow each other in the count (days without a recording are passed over), the first after the last"""
    n = len(v)
    return 100 * v[(r.integers(n, size=(draws, -(-n // block), 1)) + np.arange(block)).reshape(draws, -1)[:, :n] % n].mean(1)


def spread(name, w, a, part):
    d = np.array([w[y] * a[y] * part[y] - a[x] * part[x] for x, y in tell.PAIRS])
    m = d.mean(0)
    print(f"{name}: mean {np.quantile(m, 0.025):.1f} to {np.quantile(m, 0.975):.1f} in 95% of the draws, above {tell.MORE} in {np.mean(m > tell.MORE):.0%}, all three pairs above 0 in {np.mean((d > 0).all(0)):.0%}, the mean above 0 in {np.mean(m > 0):.2%}")


def ranges(q, w, k):
    """The days redrawn, the confirmed part of a season's pictures drawn from a beta distribution, and both. The three pairs of years and the ears stay as they are"""
    r, one = np.random.default_rng(7), dict.fromkeys(w | dict(tell.PAIRS), 1)
    a = {s: redrawn(r, v.to_numpy()) for s, v in q.groupby(["season", "date"]).yes.mean().groupby("season")}
    g = k.groupby("season").both.agg(["sum", "size"])
    p = {s: r.beta(n + 0.5, m - n + 0.5, 20000) for s, n, m in g.itertuples()}
    spread("as counted, the days redrawn", dict.fromkeys(w, 1), a, one)
    spread("after both, only the days redrawn", w, a, tell.confirmed(q))
    spread("after both, only the pictures redrawn", w, tell.shares(q), p)
    spread("after both, days and pictures redrawn", w, a, p)


def all_seen(q, w, k):
    """Every recording with a whale looked at by both, not ten of a season"""
    rest = pd.read_csv(HERE / "judged-rest.csv")
    rest["both"] = (rest.a == "sperm whale") & (rest.b == "sperm whale")
    full = pd.concat([k, rest[rest.yes == 1]])[["season", "date", "time", "both"]]
    whales = q[q.yes == 1]
    assert not full.duplicated(["date", "time"]).any() and set(zip(full.date, full.time)) == set(zip(whales.date, whales.time)), "not every recording with a whale was looked at once"
    print(f"\nall {len(full)} recordings with a whale looked at. Of {(rest.yes == 0).sum()} others mixed in both call {(rest.both & (rest.yes == 0)).sum()} sperm whale")
    g = full.groupby("season").both.agg(["sum", "size"])
    print("both call sperm whale:", ", ".join(f"{s} {n} of {m}" for s, n, m in g.itertuples()))
    said("each season's share times this part of it, as in the plan, with the ears of autumn", points(q, w, g["sum"] / g["size"]))
    ok = set(zip(full.date[full.both], full.time[full.both]))
    seen = q.assign(yes=[int(x in ok) for x in zip(q.date, q.time)])
    a = tell.shares(seen)
    print("percent of the recordings that both call sperm whale:", ", ".join(f"{s} {v:.1f}" for s, v in a.items()))
    alone = dict.fromkeys(w, 1)
    said("only these, as counted", points(seen, alone))
    said("only these, with the ears of autumn", points(seen, w))
    r, one = np.random.default_rng(7), dict.fromkeys(a.index, 1)
    spread("the same, the days redrawn", w, {s: redrawn(r, v.to_numpy()) for s, v in seen.groupby(["season", "date"]).yes.mean().groupby("season")}, one)


def rhythm(out, winter="", name="strict.csv"):
    if winter:
        import winter  # noqa: F401  it puts its own lists into pilot and tell

        name = "winter-strict.csv"
    rows = []
    for r in tell.heard()[1].query("yes == 1").itertuples():
        z = np.load(pathlib.Path(out) / f"{r.date}T{r.time[:5].replace(':', '')}.npz")
        for k in range(z["train"].max() + 1):
            at = z["sample"][z["train"] == k] / pilot.FS
            gap, first = np.diff(at), 0
            while first + 8 <= len(gap):
                last = first + 8
                while last <= len(gap) and np.ptp(gap[first:last]) < 0.0005:
                    last += 1
                n = last - 1 - first  # the longest stretch from here on
                if n >= 8:
                    rows.append((r.season, r.date, r.time, k, round(float(at[first]), 1), n, round(float(gap[first : first + n].mean()), 4)))
                first += n if n >= 8 else 1
    save(pd.DataFrame(rows, columns=["season", "date", "time", "train", "from_s", "gaps", "gap_s"]), name)


def pictures(every):
    """What the two reviewers said of the 99 pictures, and how loud the trains are that they confirm"""
    k = pd.read_csv(HERE / tell.JUDGED).merge(every[["date", "time", "loudest_db"]], on=["date", "time"])
    k["both"] = (k.a == "sperm whale") & (k.b == "sperm whale")
    kind = np.where(k.yes == 1, np.where(k.season.str.endswith("autumn"), "a whale by the rule, autumn", "a whale by the rule, spring"), np.where(k.odd == 1, "rejected, knocking or many clicks", "no train"))
    for name, g in k.groupby(kind):
        print(f"{name}: {len(g)} pictures, both say sperm whale in {g.both.sum()}")
    loud = k[k.yes == 1].groupby("both").loudest_db.median()
    print(f"loudest train, middle: {loud[True]:.1f} dB of a count if both say sperm whale, {loud[False]:.1f} if not")
    back = every[every.back > 0]
    print(f"recordings whose packets all carry one time: {len(back)}, from {back.date.min()} to {back.date.max()}")


def main():
    every, q = tell.heard()
    w = pilot.ears(lambda *_: None)
    pictures(every)
    alone, part = {y: 1 for _, y in tell.PAIRS}, tell.confirmed(q)
    said("as counted", points(q, alone))
    said("with the ears of autumn", points(q, w))
    said("after the judges, without the ears", points(q, alone, part))
    said("after both, the last step of the plan", points(q, w, part))
    k = pd.read_csv(HERE / tell.JUDGED).query("yes == 1").merge(q[["date", "time"]].assign(of=q.groupby("date").yes.transform("size")), on=["date", "time"])
    k["both"] = (k.a == "sperm whale") & (k.b == "sperm whale")
    weighted = k.assign(n=k.both / k.of, d=1 / k.of).groupby("season")[["n", "d"]].sum()
    said("the same, each judged file weighted like its day in the count", points(q, w, weighted.n / weighted.d))
    size = k.groupby("season").size()
    for s in part.index:
        for more in (-1, 1):
            p = part.copy()
            p[s] += more / size[s]
            m = points(q, w, p).mean()
            if m <= tell.MORE:
                print(f"one picture {'more' if more > 0 else 'less'} confirmed in {s}: mean {m:.2f}")
    v = pilot.laid_in()
    left = []
    for plant in sorted(v["plant"].unique()):
        u = v[v["plant"] != plant].groupby(["season", "level"]).found.mean().unstack()
        e = {y: min([1, u.loc[x].mean() / u.loc[y].mean(), *(u.loc[x, c] / u.loc[y, c] for c in u if u.loc[y, c] >= 0.5)]) for x, y in tell.PAIRS}
        left.append(points(q, e, part).mean())
    print("without one of the eight trains that were laid in, mean:", ", ".join(f"{m:.2f}" for m in left))
    strict = pd.read_csv(HERE / "strict.csv")
    odd = pd.Series(list(zip(q.date, q.time))).isin(set(zip(strict.date, strict.time))).to_numpy()
    fewer = q.assign(yes=q.yes * ~odd)
    said(f"without a whale in the {strict.groupby(['date', 'time']).ngroups} files of {len(q[q.yes == 1])} with a rhythm like a machine's, as counted", points(fewer, alone))
    said("the same, after both, the judges' share of each season kept", points(fewer, w, part))
    other = k[~pd.Series(list(zip(k.date, k.time)), k.index).isin(set(zip(strict.date, strict.time)))].groupby("season").both.mean()
    said(f"the same, but these files are left out of the judges' share too ({len(k) - len(k[~pd.Series(list(zip(k.date, k.time)), k.index).isin(set(zip(strict.date, strict.time)))])} of their pictures)", points(fewer, w, other))
    for name, d in (("as counted", points(q, alone)), ("after both", points(q, w, part))):
        print(f"without one pair of seasons, {name}: mean", ", ".join(f"{np.delete(d, i).mean():.1f}" for i in range(3)))
    m = pd.read_csv(HERE / "monterey.csv").set_index("date").yes
    r = q[~q.date.str[5:7].isin(["05", "11"])]
    days = r.drop_duplicates("date").set_index("date").season
    b = 100 * m[days.index].groupby(days).mean()
    said("without May and November, Oregon", points(r, alone))
    said("without May and November, Monterey", [b[y] - b[x] for x, y in tell.PAIRS])
    ranges(q, w, k)
    if (HERE / "judged-rest.csv").exists():
        all_seen(q, w, k)


if __name__ == "__main__":
    rhythm(*sys.argv[2:]) if len(sys.argv) > 1 else main()
