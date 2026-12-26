"""Are the distances right? What needs no ray model: python3 checks.py distances.csv

Loudness: distance.py never sees how loud the click itself is (only how the later arrivals compare with it), and a far whale must be fainter. Turning: a whale that swims at some speed turns
the slower for the recorder the farther it is, so degrees a minute times distance should not depend on distance. Neighbours: a whale heard again twenty minutes later from the same side
cannot be somewhere else. For each the same with the distances dealt out anew among the whales of the recorder"""

import sys

import numpy as np
import pandas as pd

BINS = [0, 2000, 4000, 6000, 9000, 14000, 45000]  # m
LATER, SIDE, FAST = 25 * 60, 8, 2.0  # s, degrees, m/s


def rank(a, b):
    return pd.Series(a).rank().corr(pd.Series(b).rank())


def dealt(t, rng, columns=("distance", "low", "high")):
    out = t.copy()
    for k in t.groupby("recorder").groups.values():
        out.loc[k, list(columns)] = t.loc[rng.permutation(k), list(columns)].to_numpy()
    return out


def loudness(t):
    """Rank correlation within recorders, weighted by the number of whales"""
    g = [(len(x), rank(x.loud, x.distance)) for _, x in t.groupby("recorder") if len(x) > 9]
    return sum(n * r for n, r in g) / sum(n for n, _ in g)


def neighbours(t):
    """Pairs in recordings that follow each other: could the limits of both belong to one whale? And how far apart are the distances?"""
    out = []
    for _, x in t.groupby("recorder"):
        x = x.sort_values("at")
        at, side, low, high, mid, name = (x[k].to_numpy() for k in ("at", "bearing", "low", "high", "distance", "recording"))
        for i in range(len(x)):
            j = np.flatnonzero((at > at[i]) & (at - at[i] < LATER) & (name != name[i]) & (abs((side - side[i] + 180) % 360 - 180) < SIDE))
            if len(j):
                j = j[abs((side[j] - side[i] + 180) % 360 - 180).argmin()]
                way = FAST * (at[j] - at[i])
                out.append((low[j] - way <= high[i] and low[i] - way <= high[j], abs(np.log(mid[j] / mid[i]))))
    return len(out), np.mean([a for a, _ in out]), np.median([b for _, b in out])


if __name__ == "__main__":
    t = pd.read_csv(sys.argv[1], dtype={"recorder": str})
    t["high"] = t.high.fillna(np.inf)  # no upper limit
    t["at"] = [pd.Timestamp(r).timestamp() + 30 * (a + b) for r, a, b in zip(t.recording, t["from"], t["to"])]
    rng = np.random.default_rng(0)
    for name, some in (("limits less than a factor of two apart", t[t.sure == "yes"]), ("all with a distance", t[t.distance.notna()])):
        print(f"\n{name}: {len(some)} whales")
        g = some.groupby(pd.cut(some.distance, BINS), observed=True)
        sideways = (some.turn_deg_min.abs() * np.pi / 180 * some.distance / 60).rename("sideways")
        print(
            pd.concat(
                [
                    g.size().rename("whales"),
                    g.loud.median().round(1),
                    g.turn_deg_min.apply(lambda v: v.abs().median()).round(2),
                    sideways.groupby(pd.cut(some.distance, BINS), observed=True).median().round(2),
                ],
                axis=1,
            ).to_string()
        )
        r, chance = loudness(some), np.array([loudness(dealt(some, rng)) for _ in range(200)])
        print(f"loudness and distance, rank correlation within recorders {r:+.2f}; dealt out anew {chance.mean():+.2f} ± {chance.std():.2f}")
        s = some[some.turn_deg_min.notna()]
        r, chance = rank(s.turn_deg_min.abs(), s.distance), np.array([rank(s.turn_deg_min.abs(), dealt(s, rng).distance) for _ in range(200)])
        print(f"turning and distance {r:+.2f}; dealt out anew {chance.mean():+.2f} ± {chance.std():.2f}")
        n, fit, apart = neighbours(some)
        chance = np.array([neighbours(dealt(some, rng))[1:] for _ in range(200)])
        print(
            f"neighbouring recordings, same side: {n} pairs, limits allow one whale in {fit:.0%} (dealt out anew {chance[:, 0].mean():.0%} ± {chance[:, 0].std():.0%}); distances differ by a factor of {np.exp(apart):.2f} in the middle (anew {np.exp(chance[:, 1].mean()):.2f})"
        )
