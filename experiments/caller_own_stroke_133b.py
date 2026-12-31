"""Post hoc: keep sw133b, the held tag that the scorer left out.

The plan (caller-own-stroke-plan.md) lists sw133b among the held tags. load_all() in
caller_own_stroke.py was copied from T-1938, whose plan lets a tag in only if it has an own
coda. This plan does not state that rule. S19A leaves Focal blank on all 157 codas of sw133b,
so whether its wearer called is unknown; its points are coded here as without the cue and
without own calls. The frozen fit, the t + 15 edge gate and the planned gain are unchanged.

Two readings of sw133b need a choice. (1) load_prh() takes the sign of pitch from the fastest
60 s descent. On sw133b that is a pressure fault in the first seconds
(pressure-faults/faults.csv), before the tag was on the whale, and the pitch comes out upside
down. B reads the file as the scorer would; B1 takes the sign from the fastest descent inside
documented wear (behaviour-labels/deployments.csv), for every tag. (2) The plan calls all
files 10 Hz, but sw133b and sw134a are 12.5 Hz, and the scorer used the rate in the file. B2
indexes both at 10 Hz, with the sign as in B. C and D keep only points whose windows lie
inside documented wear. The rotation null (planned seed) and the future placebo are repeated
for A, B, B1 and B2, so that the plan's verdict rule can be read with sw133b kept.
It cannot change the planned verdict: these dates were scored before this check.

    python3 -I experiments/caller_own_stroke_133b.py --retag RETAG.csv --tags S06_DIR
"""
import argparse
import csv
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import caller_own_stroke as S  # noqa: E402
import caller_own_turn as T  # noqa: E402


COVER, CODAS = {}, {}


def rule(ms, dev, pts, cue, draws=999):
    """The scorer's rotation null, future placebo and verdict rule on the given held points."""
    G, npos, nd, sc = S.summary(S.by_date(ms, pts, cue))
    rng = np.random.default_rng(S.SEED)
    bytag = defaultdict(list)
    for p in pts:
        bytag[p["tag"]].append(p)
    own = {t: [c for c in CODAS[t] if c[1] == 1] for t in bytag}
    other = {t: np.array(sorted(c[0] for c in CODAS[t] if c[1] != 1)) for t in bytag}
    saved = [(p[cue], p["ownhist"], p["activity"]) for p in pts]
    null = []
    for _ in range(draws):
        for t, q in bytag.items():
            if not own[t]:
                continue  # nothing to rotate; no draw is used, so the other tags keep the planned draws
            ot, _ol = T.rotate(np.array([c[0] for c in own[t]]), np.array([c[2] for c in own[t]]), COVER[t], rng)
            for p in q:
                x = p["t"]
                p[cue] = int(T.count_in(ot, x - S.CUE, x) > 0)
                p["ownhist"] = T.count_in(ot, x - S.GAP, x - S.CUE)
                p["activity"] = T.count_in(ot, x - S.GAP, x) + T.count_in(other[t], x - S.GAP, x)
        r = S.by_date(ms, pts, cue)
        null.append(float(np.mean([r[d]["mb"] - r[d]["mc"] for d in sc])))
    for p, s in zip(pts, saved):
        p[cue], p["ownhist"], p["activity"] = s
    pval = (1 + sum(x >= G for x in null)) / (1 + draws)
    rf = S.by_date(S.models(dev, "F1"), pts, "F1")
    gf = float(np.mean([rf[d]["mb"] - rf[d]["mc"] for d in sc]))
    if G > 0 and npos >= math.ceil(2 * nd / 3) and pval <= 0.05 and gf < G / 2:
        v = "HELD"
    elif G <= 0 or pval > 0.20:
        v = "NOT HELD"
    else:
        v = "INCONCLUSIVE"
    print(f"  rotation p={pval:.3f}, future placebo {gf:+.5f}; the plan's rule would read {v}")


def wear_sign(rec, on, off):
    """Flip pitch if the fastest 60 s descent inside documented wear is not nose down."""
    fs, w = rec["fs"], int(60 * rec["fs"])
    i0, i1 = int(on * fs), min(int(off * fs), len(rec["depth"]))
    d = rec["depth"][i0:i1]
    i = i0 + int(np.argmax(np.nan_to_num(d[w:] - d[:-w], nan=-1e9)))
    if np.nanmean(rec["pitch"][i:i + w]) < 0:
        return False
    rec["pitch"] = -rec["pitch"]
    return True


def points(a, table, as_10hz=False, wear=None):
    """load_all() of the scorer without its 'no own codas' exclusion."""
    codas, _ = T.load_retag(a.retag)
    pts, info = [], {}
    for tag in sorted(table):
        c = codas.get(tag, [])
        rec = T.load_prh(a.tags, tag)
        if as_10hz:
            rec["fs"] = 10.0
        flipped = wear is not None and wear_sign(rec, *wear[tag])
        p, cov, skipped = S.build(tag, table[tag], c, rec)
        COVER[tag], CODAS[tag] = cov, c
        pts += p
        info[tag] = (rec["file"], rec["fs"], len(c), sum(x[1] == 1 for x in c), len(p), dict(skipped), flipped)
    return pts, info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    a = ap.parse_args()
    wear = {}
    with open(HERE / "behaviour-labels" / "deployments.csv", newline="") as f:
        for r in csv.DictReader(f):
            wear["sw" + r["tag"].split("_")[1]] = (float(r["on_whale_s"]), float(r["off_whale_s"]))

    dev, dinfo = points(a, T.DEV)
    held, hinfo = points(a, T.HELD)
    print("## Tags: file, sampling rate, codas, own codas, points, skipped, documented wear (s)")
    for split, info in (("dev ", dinfo), ("held", hinfo)):
        for tag, (name, fs, nc, no, np_, sk, _) in info.items():
            print(f"  {split} {tag} {name} fs={fs:g} Hz codas={nc} own={no} points={np_} skipped={sk} "
                  f"wear {wear[tag][0]:.0f} to {wear[tag][1]:.0f}")
    devscored = [p for p in dev if dinfo[p["tag"]][3] > 0]
    print(f"development points {len(devscored)} (tags with an own coda), {len(dev)} with every listed tag")
    cue = S.FROZEN_CUE
    ms = S.models(devscored, cue)

    def out(label, q, m=ms):
        print(f"\n## {label}: {len(q)} points, cue+ {sum(p[cue] for p in q)}")
        S.show(S.by_date(m, q, cue), "held")

    inside = lambda p: p["t"] - 21 >= wear[p["tag"]][0] and p["t"] + 15 <= wear[p["tag"]][1]
    out("A. Planned run (sw133b left out)", [p for p in held if p["tag"] != "sw133b"])
    rule(ms, devscored, [p for p in held if p["tag"] != "sw133b"], cue)
    def alone(pts):
        q = [p for p in pts if p["tag"] == "sw133b"]
        y = np.array([p["y"] for p in q])
        b, c = T.pred(ms[0], S.mat(q)), T.pred(ms[1], S.mat(q, cue))
        print(f"  sw133b alone: {len(q)} points, coded cue 0, mean outcome {y.mean():.3f}, mean forecast rival {b.mean():.3f} "
              f"and cue model {c.mean():.3f}, gain {np.mean((b - y) ** 2) - np.mean((c - y) ** 2):+.5f}")
        r = S.by_date(ms, [p for p in pts if p["date"] != q[0]["date"]], cue)
        g = [r[d]["mb"] - r[d]["mc"] for d in r]
        print(f"  without its date: gain {np.mean(g):+.5f}, positive on {sum(x > 0 for x in g)}/{len(g)}")

    out("B. sw133b kept, read as the scorer would", held)
    rule(ms, devscored, held, cue)
    alone(held)
    held2 = points(a, T.HELD, True)[0]
    out("B2. As B, with the 12.5 Hz files indexed at 10 Hz as the plan's text says", held2)
    rule(ms, devscored, held2, cue)
    dev1, dinfo1 = points(a, T.DEV, wear=wear)
    held, hinfo1 = points(a, T.HELD, wear=wear)
    print("\ntags whose pitch sign changes when it is taken inside documented wear:",
          [t for i in (dinfo1, hinfo1) for t, v in i.items() if v[-1]])
    out("B1. sw133b kept, pitch sign from a descent inside documented wear", held)
    rule(ms, devscored, held, cue)
    alone(held)
    lost = Counter(p["tag"] for p in held if not inside(p))
    print(f"\npoints with a window (t-21, t+15] outside documented wear: held {dict(lost)}, "
          f"development {dict(Counter(p['tag'] for p in devscored if not inside(p)))}")
    out("C. As B1, held points inside documented wear only", [p for p in held if inside(p)])
    out("D. As C, development points inside documented wear only (refit)", [p for p in held if inside(p)],
        S.models([p for p in devscored if inside(p)], cue))
    out("E. sw133b left out, both splits inside documented wear (refit)",
        [p for p in held if inside(p) and p["tag"] != "sw133b"], S.models([p for p in devscored if inside(p)], cue))


if __name__ == "__main__":
    main()
