"""What foretells the type of a whale's next coda: its own calls, the stage of the dive, or another whale's call? See plan.md.

Usage: python3 -I experiments/next-type/score.py retag.csv S06_DIR --counts | --planted SHARE WORLDS | --score
Needs NumPy and SciPy.
"""
import csv
import hashlib
import math
import pathlib
import re
import sys
from collections import Counter, defaultdict

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
LIST = pathlib.Path(__file__).parent.parent / "memory-or-dive" / "S06.sha256"
OFF = {"106a": 30625}                      # this tag had probably come off by then, T-298
RECENT, FADE, COMMON, LEAST, RIDGE, DRAWS = 30, 60, 30, 15, 2., 10000
STAGES = ("down", "up", "shallow", "deep")


def dives(folder):
    d = {}
    for line in LIST.read_text().splitlines():
        sha, name = line.split()[0], pathlib.PurePosixPath(line.split()[1].lstrip("*")).name
        f = pathlib.Path(folder) / name
        if hashlib.sha256(f.read_bytes()).hexdigest() != sha:
            sys.exit("unexpected depth file " + name)
        m = loadmat(f, variable_names=["p", "pitch", "fs"])
        d[re.search(r"_(\d+[a-z])", name)[1].lstrip("0")] = np.ravel(m["p"]).astype(float), np.ravel(m["pitch"]).astype(float), float(np.squeeze(m["fs"]))
    return d


def stage(d, t):
    """Of the tag wearer, as in T-2265: the ten seconds before the call only."""
    z, tilt, fs = d
    j, w = int(t * fs), int(10 * fs)
    if j < w or j >= len(z) or not np.isfinite(z[[j - w, j]]).all():
        return None
    v, a = (z[j] - z[j - w]) / 10, np.degrees(np.nanmedian(tilt[j - w:j + 1]))
    return 0 if v > .5 and a < -45 else 1 if v < -.5 and a > 45 else 2 if z[j] < 30 else 3


def load(path, folder):
    """Calls by exchange, in order of start. One tag a day, the one with the most calls."""
    raw = pathlib.Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        sys.exit("unexpected input file")
    d, out = dives(folder), defaultdict(list)
    for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        tag, t, n = r["Tag"][2:].lstrip("0"), float(r["TsTo"]), int(float(r["nClicks"]))
        if tag not in d or n < 3 or t >= OFF.get(tag, math.inf):
            continue
        g, s = [float(r[f"ICI{i}"] or 0) for i in range(1, min(n, 41))], stage(d[tag], t)
        if min(g) > 0 and s is not None:
            out[tag].append(dict(t=t, end=t + sum(g), rec=r["REC"], who=r["Whale"], stage=s, type=r["guy_coda_type"], day=r["Tag"][:-1], g=g, own=r["Focal"] == "1.0"))
    best = {}
    for tag, v in out.items():
        if len(v) > len(out.get(best.get(v[0]["day"]), [])):
            best[v[0]["day"]] = tag
    calls = []
    for day in sorted(best):
        last = []
        for c in sorted(out[best[day]], key=lambda c: (c["t"], c["who"])):
            if any(c["t"] - x["t"] < .5 and len(x["g"]) == len(c["g"]) and max(abs(a - b) for a, b in zip(x["g"], c["g"])) < .002 for x in last[-4:]):
                continue                   # one call listed twice
            last.append(c)
        calls += last
    n = Counter(c["type"] for c in calls)
    names = sorted(k for k in n if n[k] >= COMMON) + ["rare"]
    for c in calls:
        c["k"] = names.index(c["type"]) if c["type"] in names else len(names) - 1
    return calls, names


class Layout:
    """For each target the earlier calls of its caller and of others in the same exchange. Types come in later."""

    def __init__(self, calls, K):
        self.K, self.calls = K, calls
        by = defaultdict(list)
        for i, c in enumerate(calls):
            by[c["day"], c["rec"]].append(i)
        self.mine, self.theirs, self.target = {}, {}, []
        for v in by.values():
            for p, i in enumerate(v):
                c = calls[i]
                own = [j for j in v[:p] if calls[j]["who"] == c["who"]]
                other = [j for j in v[:p] if calls[j]["who"] != c["who"] and calls[j]["end"] <= c["t"]]
                self.mine[i], self.theirs[i] = own, other
                if own and other and c["t"] - calls[max(other, key=lambda j: calls[j]["end"])]["t"] <= RECENT:
                    self.target.append(i)
        self.order = [i for v in by.values() for i in v]
        days = sorted({c["day"] for c in calls})
        n = Counter(calls[i]["day"] for i in self.target)
        self.days = [d for d in days if n[d] >= LEAST]
        self.target = np.array([i for i in self.target if calls[i]["day"] in self.days])
        self.day = np.array([self.days.index(calls[i]["day"]) for i in self.target])
        self.stage = np.array([calls[i]["stage"] for i in self.target])
        self.own = np.array([calls[i]["own"] for i in self.target])

    def cue(self, i, js, k):
        """The last type of these calls, and the share of each type among them, fading with time."""
        x = np.zeros((2, self.K))
        if js:
            x[0, k[max(js, key=lambda j: self.calls[j]["end"])]] = 1
            w = np.exp(-(self.calls[i]["t"] - np.array([self.calls[j]["t"] for j in js])) / FADE)
            np.add.at(x[1], [k[j] for j in js], w / w.sum())
        return x

    def features(self, k):
        """[target, feature, type] for the four shared weights, two of the caller and two of the others."""
        return np.array([np.vstack([self.cue(i, self.mine[i], k), self.cue(i, self.theirs[i], k)]) for i in self.target])


def fit(X, st, y, w, use_stage, others, K):
    """Conditional logit: type constants, shared weights, and a table of type by stage held small by a ridge."""
    m = 4 if others else 2
    X = X[:, :m]
    size = K + m + (4 * K if use_stage else 0)
    one = np.eye(K)[y]

    def loss(v):
        u = v[:K] + np.tensordot(X, v[K:K + m], (1, 0))
        if use_stage:
            u = u + v[K + m:].reshape(4, K)[st]
        u = u - u.max(1, keepdims=True)
        p = np.exp(u)
        p /= p.sum(1, keepdims=True)
        r = w[:, None] * (p - one)
        g = np.concatenate([r.sum(0), np.einsum("ik,imk->m", r, X)] + ([np.array([r[st == s].sum(0) for s in range(4)]).ravel()] if use_stage else []))
        pen = np.full(size, RIDGE)
        pen[K:K + m] = .01
        pen[:K] = .1
        return -(w * np.log(p[np.arange(len(y)), y] + 1e-300)).sum() + .5 * (pen * v * v).sum(), g + pen * v
    return minimize(loss, np.zeros(size), jac=True, method="L-BFGS-B", options=dict(maxiter=300)).x


def prob(v, X, st, use_stage, others, K):
    m = 4 if others else 2
    u = v[:K] + np.tensordot(X[:, :m], v[K:K + m], (1, 0))
    if use_stage:
        u = u + v[K + m:].reshape(4, K)[st]
    p = np.exp(u - u.max(1, keepdims=True))
    return p / p.sum(1, keepdims=True)


def held_out(lay, X, y, models):
    """Bits per call by day, each day forecast from the others."""
    D = len(lay.days)
    n = np.bincount(lay.day, minlength=D)
    out = np.zeros((D, len(models)))
    for d in range(D):
        tr = lay.day != d
        w = np.sqrt(n.mean() / n[lay.day[tr]])          # large days weigh more, but not in proportion
        for q, (s, o) in enumerate(models):
            v = fit(X[tr], lay.stage[tr], y[tr], w, s, o, lay.K)
            p = prob(v, X[~tr], lay.stage[~tr], s, o, lay.K)
            out[d, q] = -np.log2(p[np.arange((~tr).sum()), y[~tr]] + 1e-300).mean()
    return out


def band(x, rng):
    b = x[rng.integers(len(x), size=(DRAWS, len(x)))].mean(1)
    return x.mean(), *np.quantile(b, (.025, .975))


def verdict(lo, hi, m):
    return "ADDS" if lo > 0 and m >= .02 else "ADDS UNDER .05 BITS" if hi < .05 else "UNDECIDED"


def main():
    calls, names = load(*sys.argv[1:3])
    lay, mode, K = Layout(calls, len(names)), sys.argv[3], len(names)
    k = np.array([c["k"] for c in calls])
    if mode == "--counts":
        print(f"{len(calls)} calls, one tag on each of {len({c['day'] for c in calls})} days, {len({(c['day'], c['rec']) for c in calls})} exchanges; types: {', '.join(names)}")
        print(f"{len(lay.target)} targets with an own earlier call and one by another caller that ended in time and began within {RECENT} s, on {len(lay.days)} days with {LEAST} or more")
        for q, d in enumerate(lay.days):
            print(f"  {d}: {(lay.day == q).sum()} targets, " + ", ".join(f"{s} {((lay.day == q) & (lay.stage == j)).sum()}" for j, s in enumerate(STAGES)) + f"; by the wearer {(lay.own & (lay.day == q)).sum()}")
        return
    if mode == "--planted":
        # Types made from the own + stage model fitted to the real calls. A share of targets copies the last call of another whale
        share, worlds = float(sys.argv[4]), int(sys.argv[5])
        X = lay.features(k)
        v = fit(X, lay.stage, k[lay.target], np.ones(len(lay.target)), True, False, K)
        rng, words, est, where = np.random.default_rng(int(1000 * share) + 7), Counter(), [], set(lay.target.tolist())
        for _ in range(worlds):
            z = k.copy()
            for i in lay.order:
                if i not in where:
                    continue
                if rng.random() < share:
                    z[i] = z[max(lay.theirs[i], key=lambda j: calls[j]["end"])]
                else:
                    x = np.vstack([lay.cue(i, lay.mine[i], z), np.zeros((2, K))])[None]
                    z[i] = rng.choice(K, p=prob(v, x, np.array([calls[i]["stage"]]), True, False, K)[0])
            b = held_out(lay, lay.features(z), z[lay.target], ((True, False), (True, True)))
            m, lo, hi = band(b[:, 0] - b[:, 1], rng)
            words[verdict(lo, hi, m)] += 1
            est.append(m)
        print(f"copying in {share:.0%} of calls: gain from the other whale, stage known, {np.median(est):+.3f} bits ({min(est):+.3f} to {max(est):+.3f}); " + ", ".join(f"{a} {b}" for a, b in sorted(words.items())) + f" of {worlds}", flush=True)
        return
    models = ((False, False), (True, False), (False, True), (True, True))
    b = held_out(lay, lay.features(k), k[lay.target], models)
    rng = np.random.default_rng(20261225)
    print("bits per call, days equal: own calls {:.3f}; own and stage {:.3f}; own and other whale {:.3f}; all three {:.3f}".format(*b.mean(0)))
    rows = {"stage, beyond own calls": b[:, 0] - b[:, 1], "other whale, stage not known": b[:, 0] - b[:, 2],
            "other whale, stage known": b[:, 1] - b[:, 3], "stage, other whale known": b[:, 2] - b[:, 3], "part of the other whale's gain that the stage takes": b[:, 0] - b[:, 2] - b[:, 1] + b[:, 3]}
    for name, x in rows.items():
        m, lo, hi = band(x, rng)
        print(f"{name}: {m:+.3f} ({lo:+.3f} to {hi:+.3f}), {(x > 0).sum()} of {len(x)} days" + (f" VERDICT {verdict(lo, hi, m)}" if name == "other whale, stage known" else ""))
    for d, r in zip(lay.days, b):
        print(f"  {d}: " + " ".join(f"{x:.3f}" for x in r))


if __name__ == "__main__":
    main()
