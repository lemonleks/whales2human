"""Could these tags tell if a whale makes the same types at the same stage on another date? No score, only supply and made-up worlds. Uses score.py.

Usage: python3 -I experiments/next-type/supply.py retag.csv S06_DIR"""
import csv
import hashlib
import importlib.util
import math
import pathlib
import sys
from collections import defaultdict

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)
LEAST, DEALS, WORLDS = 5, 300, 200


def load(path, folder):
    """The wearer's own calls. A call credited to the wearers of two tags of one day is left out on both."""
    raw = pathlib.Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != F.SHA:
        sys.exit("unexpected input file")
    d, out = F.dives(folder), []
    for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        tag, t, n = r["Tag"][2:].lstrip("0"), float(r["TsTo"]), int(float(r["nClicks"]))
        if r["Focal"] != "1.0" or tag not in d or n < 3 or t >= F.OFF.get(tag, math.inf):
            continue
        g, s = [float(r[f"ICI{i}"] or 0) for i in range(1, min(n, 41))], F.stage(d[tag], t)
        if min(g) > 0 and s is not None:
            out.append(dict(tag=tag, day=r["Tag"][:-1], who=r["Name"], t=t, g=g, stage=F.STAGES[s], type=r["guy_coda_type"]))
    day = defaultdict(list)
    for i, c in enumerate(out):
        day[c["day"], len(c["g"])].append(i)
    twice = {k for v in day.values() for i in v for j in v if out[i]["tag"] != out[j]["tag"] and max(abs(a - b) for a, b in zip(out[i]["g"], out[j]["g"])) < .003 for k in (i, j)}
    return [c for i, c in enumerate(out) if i not in twice], len(twice)


class Tags:
    def __init__(self, calls, stage):
        v = defaultdict(list)
        for c in calls:
            if c["stage"] == stage:
                v[c["tag"]].append(c)
        self.v = {k: sorted(x, key=lambda c: c["t"]) for k, x in sorted(v.items()) if len(x) >= LEAST}
        self.tags = list(self.v)
        first = [self.v[k][0] for k in self.tags]
        self.who, self.day = np.array([c["who"] for c in first]), np.array([c["day"] for c in first])
        self.pair = np.triu(self.day[:, None] != self.day, 1)       # tags of one date are never compared

    def overlap(self, types):
        names = sorted({x for v in types.values() for x in v})
        p = np.array([[types[k].count(n) / len(types[k]) for n in names] for k in self.tags])
        return np.minimum(p[:, None], p[None]).sum(2)

    def score(self, o, who):
        same = who[:, None] == who
        return o[self.pair & same].mean() - o[self.pair & ~same].mean() if (self.pair & same).any() else np.nan


def world(T, share, rng):
    """A stretch of calls less than 5 min apart has one main type for 80% of its calls, from the mix of the whale or of the tag."""
    base = rng.dirichlet(np.full(8, .8))
    mix = {w: rng.dirichlet(base * 1.5 + .02) for w in sorted(set(T.who))}
    types = {}
    for k, w in zip(T.tags, T.who):
        own, x, last, main = rng.dirichlet(base * 1.5 + .02), [], -1e9, 0
        for c in T.v[k]:
            if c["t"] - last > 300:
                use = mix[w] if rng.random() < share else own
                main = rng.choice(8, p=use)
            x.append(main if rng.random() < .8 else rng.choice(8, p=use))
            last = c["t"]
        types[k] = x
    return T.overlap(types)


def main():
    calls, twice = load(*sys.argv[1:3])
    print(f"{len(calls)} calls of wearers, {twice} left out as credited to two wearers")
    both = [Tags(calls, s) for s in ("down", "shallow")]
    for stage, T in zip(("down", "shallow"), both):
        same = T.pair & (T.who[:, None] == T.who)
        print(f"{stage}: {len(T.tags)} tags with {LEAST} calls or more, {len(set(T.who))} whales; pairs of tags of different dates {T.pair.sum()}, of one whale {same.sum()}: " + ", ".join(f"{T.who[i]} {T.tags[i]} and {T.tags[j]}" for i, j in zip(*np.nonzero(same))))
    who = {k: w for T in both for k, w in zip(T.tags, T.who)}
    tags = sorted(who)
    names, at = np.array([who[k] for k in tags]), [np.array([tags.index(k) for k in T.tags]) for T in both]
    for word, share in (("each date its own mix", 0.), ("half of the stretches from the whale's own mix", .5), ("all from the whale's own mix", 1.)):
        rng, hit = np.random.default_rng(5), 0
        for _ in range(WORLDS):
            o = [world(T, share, rng) for T in both]
            f = lambda w: np.mean([T.score(x, w[a]) for T, x, a in zip(both, o, at)])
            real, null = f(names), np.array([f(rng.permutation(names)) for _ in range(DEALS)])
            null = null[np.isfinite(null)]
            hit += (1 + (null >= real - 1e-12).sum()) / (1 + len(null)) <= .05
        print(f"both stages together, {word}: p at .05 or less in {hit / WORLDS:.2f} of {WORLDS} worlds", flush=True)


if __name__ == "__main__":
    main()
