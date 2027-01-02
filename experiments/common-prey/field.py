"""T-5551. Reconstruct coverage and score the field forecasts. No R code is run."""
import hashlib
import itertools
import math
from pathlib import Path
import sys
import warnings

import numpy as np
import pandas as pd
import rdata

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "buzz-key"))
from sources import archive, ARCHIVE, OLD, NEW, check

M = 60_000
BLOCKS = ("05_199a 05_199b 05_199c", "17_182a 17_182b", "17_186a 17_186b",
          "19_241a 19_241b", "19_244a 19_245a", "19_254a 19_255b 19_255c",
          "19_259a 19_259b")
GROUP = {"sw"+t: i for i, block in enumerate(BLOCKS) for t in block.split()}
YEARS = np.array([int(b[:2]) for b in BLOCKS])


def pin(path, sha):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != sha:
            raise ValueError(f"Unexpected {path.name}")


def ms(s):
    v = np.asarray(s, float)
    assert np.isfinite(v).all()
    return np.rint(v * 1000).astype("i8")


class Tag:
    def __init__(self, g, starts):
        self.t, self.z = ms(g.time), g.depth_first.to_numpy(float)
        self.starts = np.sort(ms(starts))
        assert np.all(np.diff(self.t) >= M)
        self.finite = np.isfinite(g.flag.to_numpy(float))
        self.base = self.finite & g.base.to_numpy(bool)
        self.before = self.base & g.before.to_numpy(bool)
        self.keep = self.base.copy()
        self.flag = g.flag.to_numpy(float) > 0

        self.strict = self.base.copy()

    def buzz(self, t):
        k = self.starts.searchsorted
        return (k(t+M) > k(t)).astype(int)

    def at(self, t, mode):
        """Full coverage of [t,t+M), plus latest native depth at or before t."""
        good = getattr(self, mode)
        j = self.t.searchsorted(t, side="right")-1
        left = np.maximum(0, j)
        right = (left+1).clip(max=len(self.t)-1)
        valid = (j >= 0) & good[left] & ((self.t[left] == t) |
                ((t < self.t[left]+M) & (self.t[right] == self.t[left]+M) & good[right]))
        return valid, self.z[left]


def inputs(folder):
    pin(folder/OLD, "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb")
    check(folder/NEW, NEW)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        a = rdata.read_rda(folder/OLD)["mtab"].rename(
            columns={"Start_UTC":"time", "Tag_ID":"tag", "nBUZZ":"flag"})
        bundle = rdata.read_rda(folder/NEW)
    a["base"] = a.Session == "Baseline"
    a["before"] = True
    b = bundle["mtab"].rename(columns={"ind":"tag", "datetime":"time", "BUZZ_pres":"flag"})
    b["base"] = np.asarray(bundle["fitBool_baseline"], bool)
    b["before"] = ~((b.SEL_max_incr > 0) | (b.NS == 1)).fillna(False).groupby(
        b.tag, observed=True).cummax()
    events, _ = archive(folder/ARCHIVE, all_years=True)
    assert (len(a), len(b), len(events)) == (26165, 17710, 53567)
    tags = {}
    print("tag valid baseline repairs repaired_baseline")
    for name in GROUP:
        data = a if name.startswith(("sw05", "sw17")) else b
        g = data[data.tag == name].sort_values("time")
        e = events[events.Deploy == name]
        assert np.ptp(ms(e.GMTtime - e.sfromtot)) <= 1
        tag = Tag(g, e.loc[e.label == "BUZZ", "GMTtime"])
        tags[name] = tag
        diff = (tag.buzz(tag.t) != tag.flag) & tag.finite
        assert not tag.flag[diff].any()
        assert diff.sum() == {"sw19_244a":140, "sw19_255b":117}.get(name, 0)
        # Reconstruct the T-2964 dive deletion from the actual event discrepancies.
        down = np.diff(np.r_[False, ~(tag.z < 15), False].astype(int))
        hit = 0
        for i, j in zip(np.flatnonzero(down == 1), np.flatnonzero(down == -1), strict=True):
            if diff[i:j].any():
                tag.strict[i:j] = False
            if diff[i:j].sum() >= 5:
                tag.keep[i:j] = False
                hit += 1
        tag.strict[diff] = False
        if diff.any():
            print("dives>=5, remaining baseline repairs", hit, (tag.keep & diff).sum())
        assert not (diff & tag.strict).any()
        print(name, tag.finite.sum(), tag.base.sum(), diff.sum(), (diff & tag.base).sum())
    return tags


def observations(tags, mode="base", offset=0, matched=False):
    chunks = []
    for (a, i), (b, j) in itertools.permutations(GROUP.items(), 2):
        if i != j:
            continue
        A, B = tags[a], tags[b]
        t = B.t
        use = np.logical_and.reduce([B.at(t+d, mode)[0] for d in (-M, 0, M)])
        ok, z = A.at(t, mode)
        use &= ok & np.isfinite(z+B.z)
        if matched:
            use &= A.at(t-5*M, mode)[0]
        if offset:
            use &= A.at(t+offset, mode)[0]
        u = t[use]
        chunks.append(pd.DataFrame(dict(group=i, pair=a+"/"+b, utc=u,
            history=2*B.buzz(u-M)+B.buzz(u), cue=A.buzz(u+offset),
            target=B.buzz(u+M), dz=np.abs(z[use]-B.z[use]))))
    return pd.concat(chunks, ignore_index=True)


def score(d, threshold=0, year=False, detail=False):
    g = d.group.to_numpy()
    strata = YEARS[g] if year else g
    x, y = d.cue.to_numpy(), d.target.to_numpy()
    k = d.history.to_numpy() + 4*((d.dz.to_numpy() <= threshold) & (threshold > 0))
    loss = np.full((len(d), 2), np.nan)
    fallback = 0
    for fold in np.unique(strata):
        test = strata == fold
        cells = 2*k+x
        n = np.bincount(cells[~test], minlength=16).reshape(8, 2)
        r = np.bincount(cells[~test], weights=y[~test], minlength=16).reshape(8, 2)
        p = (r.sum(1)+1)/(n.sum(1)+2)
        q = (r+1)/(n+2)
        low = n.min(1) < 5
        q[low] = p[low, None]
        fallback += low[k[test]].sum()
        loss[test, 0] = (y[test]-p[k[test]])**2
        loss[test, 1] = (y[test]-q[k[test], x[test]])**2
    assert np.isfinite(loss).all()
    per = d[["group", "pair"]].copy()
    per["U"], per["V"] = loss.T
    per = per.groupby(["group", "pair"]).mean().groupby(level=0).mean()
    gains = per.U-per.V
    if detail:
        print("first_tag rows targets cues close unsplit split gain")
        for i, pair in per.iterrows():
            rows = d.loc[g == i]
            print("sw"+BLOCKS[i].split()[0], len(rows), rows.target.sum(), rows.cue.sum(),
                  (rows.dz <= threshold).sum() if threshold else 0,
                  "%.12f %.12f %+.12f" % (pair.U, pair.V, gains[i]))
    return (len(d), len(per), d.pair.nunique(), fallback, int((gains > 0).sum()),
            per.U.mean(), per.V.mean(), gains.mean(), (loss[:,0]-loss[:,1]).mean())


def report(tags, d):
    assert (len(d), d.target.sum(), d.cue.sum(), d.pair.nunique()) == (11082, 2836, 2822, 22)
    print("unique B minutes", len(set(zip(d.pair.str.split("/").str[1], d.utc))))
    print("mode depth rows blocks directions fallback improved U V gain row_gain")
    def show(label, data, depth, **kw):
        s = score(data, depth, **kw)
        print(label, depth, *s[:5], *("%.12f" % f for f in s[5:]))
        return s[7]
    lag = observations(tags, offset=-5*M, matched=True)
    now = observations(tags, matched=True)
    assert lag.drop(columns="cue").equals(now.drop(columns="cue"))
    extra = [("omit-dives", observations(tags, "keep")),
             ("omit-any", observations(tags, "strict")),
             ("all-finite", observations(tags, "finite")),
             ("2019-before-first", observations(tags, "before")),
             ("without-254a", d[~d.pair.str.contains("254a")]),
             ("same-rows", now), ("5-min-earlier", lag)]
    for depth in (0, 100):
        show("primary", d, depth, detail=True)
        for label, other in extra:
            show(label, other, depth)
        show("hold-years", d, depth, year=True)
        omit = [show("omit-"+b[:6], d[d.group != i], depth) for i,b in enumerate(BLOCKS)]
        print("delete-one range and jackknife SE", *("%.12f" % f for f in
              [min(omit), max(omit), np.std(omit)*math.sqrt(len(omit)-1)]))
    for depth in (50, 200):
        show("depth", d, depth)
    # Exploratory clock sensitivity on the identical intersection, no future A.
    back = observations(tags, offset=-1000)
    key = ["pair", "utc"]
    then = d.merge(back[key+["cue"]], on=key, validate="1:1", suffixes=("", "_earlier"))
    print("1 s earlier changes", (then.cue != then.cue_earlier).sum())
    for depth in (0, 100):
        show("clock-common", then, depth)
        show("1s-earlier", then.assign(cue=then.cue_earlier), depth)


if __name__ == "__main__":
    data = inputs(Path(sys.argv[1]))
    report(data, observations(data))
