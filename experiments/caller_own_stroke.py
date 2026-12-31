"""Does the wearer's own coda forecast its own tail-stroke intensity over (t+2, t+12]?

Scorer for experiments/caller-own-stroke-plan.md (committed before this file).
Reuses loaders and model code of caller_own_turn.py (T-1938). Prints counts,
scores and locators only; no source rows are written.

    python3 -I experiments/caller_own_stroke.py --retag RETAG.csv --tags S06_DIR --dev
    python3 -I experiments/caller_own_stroke.py --retag RETAG.csv --tags S06_DIR --held [--draws 999]
"""
import argparse
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import caller_own_turn as T  # noqa: E402

STEP, GAP, CUE = 5, 60.0, 5.0
OUT = (2.0, 12.0)
OUT2 = (5.0, 15.0)
PLACEBO = (15.0, 20.0)
SEED = 20261223
FEATS = ["turn0", "turn1", "depth", "vspeed", "pitch", "absroll", "rollsd", "activity", "ownhist",
         "elapsed", "stroke0", "stroke1"]
# Set after the --dev run and committed before the first --held run.
FROZEN_CUE = "C1"


def stroke(pitch, fs, a, b):
    x = pitch[T.sl(fs, a, b)]
    k = np.arange(len(x), dtype=float)
    A = np.column_stack([np.ones_like(k), k])
    coef, *_ = np.linalg.lstsq(A, x, rcond=None)
    r = x - A @ coef
    return math.log(0.5 + math.sqrt(float(np.mean(r ** 2))))


def build(tag, date, codas, rec):
    fs, n = rec["fs"], len(rec["depth"])
    allt = np.array([c[0] for c in codas])
    own = np.array([c[0] for c in codas if c[1] == 1])
    ownfast = np.array([c[0] for c in codas if c[1] == 1 and c[2] == 1])
    heard = np.array([c[0] for c in codas if c[1] == 0])
    bl = T.bouts(allt)
    firsts = np.array([a for a, _ in bl])
    pts, skipped, seen = [], Counter(), set()
    lo, hi = 21.0, max(OUT[1], OUT2[1])
    for (a, b) in bl:
        t = math.floor(a / STEP) * STEP + STEP
        while t <= b + GAP:
            if t in seen:
                t += STEP
                continue
            seen.add(t)
            if T.count_in(allt, t - GAP, t) == 0:
                t += STEP
                continue
            w = T.sl(fs, t - lo, t + hi)
            if w.start < 4 or w.stop > n:
                skipped["edge"] += 1
                t += STEP
                continue
            P, H, R, D = rec["pitch"][w], rec["head"][w], rec["roll"][w], rec["depth"][w]
            if not (np.isfinite(P).all() and np.isfinite(H).all() and np.isfinite(R).all()
                    and np.isfinite(D).all()):
                skipped["missing"] += 1
                t += STEP
                continue
            h = {u: T.cmean_deg(rec["head"][T.sl(fs, u - 1, u)]) for u in (t - 20, t - 10, t)}
            r10 = rec["roll"][T.sl(fs, t - 10, t)]
            Rl = math.hypot(np.mean(np.sin(r10)), np.mean(np.cos(r10)))
            i, i5 = int(math.floor(fs * t)), int(math.floor(fs * (t - 5)))
            k = int(np.searchsorted(firsts, t, "right") - 1)
            pp = rec["pitch"]
            pts.append({
                "tag": tag, "date": date, "t": float(t),
                "y": stroke(pp, fs, t + OUT[0], t + OUT[1]),
                "y2": stroke(pp, fs, t + OUT2[0], t + OUT2[1]),
                "turn0": abs(T.wrap(h[t] - h[t - 10])), "turn1": abs(T.wrap(h[t - 10] - h[t - 20])),
                "depth": float(rec["depth"][i]), "vspeed": float((rec["depth"][i] - rec["depth"][i5]) / 5.0),
                "pitch": float(np.mean(pp[T.sl(fs, t - 2, t)])),
                "absroll": abs(T.cmean_deg(rec["roll"][T.sl(fs, t - 2, t)])),
                "rollsd": math.degrees(math.sqrt(max(0.0, -2 * math.log(max(Rl, 1e-12))))),
                "activity": T.count_in(allt, t - GAP, t), "ownhist": T.count_in(own, t - GAP, t - CUE),
                "elapsed": math.log1p(t - firsts[k]),
                "stroke0": stroke(pp, fs, t - 10, t), "stroke1": stroke(pp, fs, t - 20, t - 10),
                "C1": int(T.count_in(own, t - CUE, t) > 0), "C2": int(T.count_in(ownfast, t - CUE, t) > 0),
                "F1": int(T.count_in(own, t + PLACEBO[0], t + PLACEBO[1]) > 0),
                "F2": int(T.count_in(ownfast, t + PLACEBO[0], t + PLACEBO[1]) > 0),
                "disputed": int(any(len(heard) and np.min(np.abs(heard - x)) <= 1.0
                                    for x in own[(own > t - CUE) & (own <= t)])),
            })
            t += STEP
    cover = [(a, b + GAP) for a, b in bl]
    return pts, cover, skipped


def mat(pts, cue=None):
    X = np.array([[p[f] for f in FEATS] for p in pts], float)
    if cue is not None:
        X = np.column_stack([X, [p[cue] for p in pts]])
    return X


def load_all(a, table):
    codas, names = T.load_retag(a.retag)
    pts, cov, recs = [], {}, {}
    for tag in sorted(table):
        c = codas.get(tag, [])
        nown = sum(x[1] == 1 for x in c)
        if nown == 0:
            print(f"{tag}: excluded (no own codas)")
            continue
        rec = T.load_prh(a.tags, tag)
        if rec is None:
            print(f"{tag}: excluded (no unique prh file)")
            continue
        p, cv, sk = build(tag, table[tag], c, rec)
        pts += p
        cov[tag] = cv
        recs[tag] = c
        nm = ",".join(f"{k}:{v}" for k, v in names[tag].most_common())
        print(f"{tag} {table[tag]} {rec['file']} sha256 ok codas={len(c)} own={nown} "
              f"ownfast={sum(x[1] == 1 and x[2] == 1 for x in c)} points={len(p)} "
              f"C1+={sum(q['C1'] for q in p)} C2+={sum(q['C2'] for q in p)} skipped={dict(sk)} names(own)={nm}")
    print(f"total points {len(pts)}; C1+ {sum(p['C1'] for p in pts)}; C2+ {sum(p['C2'] for p in pts)}; "
          f"mean Y {np.mean([p['y'] for p in pts]):.3f}")
    return pts, cov, recs, names


def models(pts, cue, yk="y"):
    y = np.array([p[yk] for p in pts])
    return T.fit(mat(pts), y), T.fit(mat(pts, cue), y)


def lodo(pts, cue, yk="y"):
    d = np.array([p["date"] for p in pts])
    res = {}
    for date in sorted(set(d)):
        tr = [p for p, x in zip(pts, d) if x != date]
        te = [p for p, x in zip(pts, d) if x == date]
        res[date] = score(models(tr, cue, yk), te, cue, yk)
    return res


def score(ms, q, cue, yk="y"):
    mb, mc = ms
    y = np.array([p[yk] for p in q])
    return {"n": len(q), "cue": int(sum(p[cue] for p in q)),
            "mb": float(np.mean((T.pred(mb, mat(q)) - y) ** 2)),
            "mc": float(np.mean((T.pred(mc, mat(q, cue)) - y) ** 2))}


def by_date(ms, pts, cue, yk="y"):
    return {d: score(ms, [p for p in pts if p["date"] == d], cue, yk)
            for d in sorted({p["date"] for p in pts})}


def summary(res, minc=5):
    s = {k: v for k, v in res.items() if v["cue"] >= minc}
    g = [v["mb"] - v["mc"] for v in s.values()]
    return (float(np.mean(g)) if g else math.nan), sum(x > 0 for x in g), len(g), s


def show(res, label):
    G, npos, nd, s = summary(res)
    for d, v in res.items():
        print(f"  {d}: n={v['n']} cue+={v['cue']} rival={v['mb']:.5f} cue={v['mc']:.5f} "
              f"gain={v['mb'] - v['mc']:+.5f} {'scored' if d in s else 'not scored'}")
    print(f"  {label}: equal-date mean gain {G:+.5f}; positive on {npos}/{nd} scored dates")
    return G, npos, nd, s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    ap.add_argument("--dev", action="store_true")
    ap.add_argument("--held", action="store_true")
    ap.add_argument("--draws", type=int, default=999)
    a = ap.parse_args()

    print("## Development dates")
    dpts, _, _, dnames = load_all(a, T.DEV)
    print("\n## Development selection (leave one development date out)")
    gains = {}
    for cue in ("C1", "C2"):
        print(f" {cue}")
        gains[cue] = show(lodo(dpts, cue), cue)[0]
    best = max(gains, key=lambda k: gains[k] if not math.isnan(gains[k]) else -1e9)
    choice = best if gains[best] > 0 else "C1"
    print(f"selection: C1 {gains['C1']:+.5f}, C2 {gains['C2']:+.5f} -> chosen {choice}"
          f"{'' if gains[best] > 0 else ' (default: neither positive)'}")
    mb, mc = models(dpts, choice)
    print(f"frozen cue model on all {len(dpts)} development points: cue coefficient (per unit cue, "
          f"log-RMS units) {mc[2][-1] / mc[1][-1]:+.4f}; standardized weights "
          + " ".join(f"{f}={w:+.3f}" for f, w in zip(["const"] + FEATS + [choice], mc[2])))
    if not a.held:
        return
    if FROZEN_CUE is None or FROZEN_CUE != choice:
        raise SystemExit(f"FROZEN_CUE ({FROZEN_CUE}) must be committed as {choice} before the held run")

    print("\n## Held-out dates")
    hpts, hcov, hcod, hnames = load_all(a, T.HELD)
    cue = FROZEN_CUE
    print(f"\n## Held-out test, frozen development models, cue {cue}")
    res = by_date((mb, mc), hpts, cue)
    G, npos, nd, sc = show(res, "held")

    print(f"\n## Rotation null ({a.draws} draws; own codas rotated within each tag's covered time)")
    rng = np.random.default_rng(SEED)
    bytag = defaultdict(list)
    for p in hpts:
        bytag[p["tag"]].append(p)
    other = {t: np.array(sorted(c[0] for c in hcod[t] if c[1] != 1)) for t in bytag}
    own0 = {t: (np.array([c[0] for c in hcod[t] if c[1] == 1]),
                np.array([c[2] for c in hcod[t] if c[1] == 1])) for t in bytag}
    saved = [(p[cue], p["ownhist"], p["activity"]) for p in hpts]
    null = []
    for _ in range(a.draws):
        for t, q in bytag.items():
            ot, ol = T.rotate(*own0[t], hcov[t], rng)
            src = ot if cue == "C1" else ot[ol == 1]
            for p in q:
                x = p["t"]
                p[cue] = int(T.count_in(src, x - CUE, x) > 0)
                p["ownhist"] = T.count_in(ot, x - GAP, x - CUE)
                p["activity"] = T.count_in(ot, x - GAP, x) + T.count_in(other[t], x - GAP, x)
        r = by_date((mb, mc), hpts, cue)
        g = [r[d]["mb"] - r[d]["mc"] for d in sc]
        null.append(float(np.mean(g)) if g else math.nan)
    for p, s in zip(hpts, saved):
        p[cue], p["ownhist"], p["activity"] = s
    null = np.array(null)
    pval = (1 + int((null >= G).sum())) / (1 + len(null))
    print(f"null mean {np.nanmean(null):+.5f} 95th pct {np.nanpercentile(null, 95):+.5f} p={pval:.3f}")

    print("\n## Future placebo (own coda starting in (t+15, t+20]), fitted on development")
    fk = "F1" if cue == "C1" else "F2"
    rf = by_date(models(dpts, fk), hpts, fk)
    gf = float(np.mean([rf[d]["mb"] - rf[d]["mc"] for d in sc])) if sc else math.nan
    for d in sc:
        print(f"  {d}: placebo+={rf[d]['cue']} gain={rf[d]['mb'] - rf[d]['mc']:+.5f}")
    print(f"placebo mean gain on scored dates {gf:+.5f} (real {G:+.5f})")

    print("\n## Sensitivities (do not change the verdict)")
    for d in sc:
        g = [sc[k]["mb"] - sc[k]["mc"] for k in sc if k != d]
        print(f"  without {d}: {np.mean(g):+.5f} ({sum(x > 0 for x in g)}/{len(g)})")
    cnt = Counter(p["tag"] for p in hpts)
    keep = {}
    for t, n in cnt.items():
        d = T.HELD[t]
        if d not in keep or n > cnt[keep[d]]:
            keep[d] = t
    G1, p1, n1, _ = summary(by_date((mb, mc), [p for p in hpts if keep[p["date"]] == p["tag"]], cue))
    print(f"  one tag per date {sorted(keep.values())}: {G1:+.5f} ({p1}/{n1})")
    devn = set().union(*[set(dnames[t]) for t in dnames if t in T.DEV]) - {"", "NaN", "nan"}
    shared = sorted(t for t in hnames if t in T.HELD and set(hnames[t]) & devn)
    G2, p2, n2, _ = summary(by_date((mb, mc), [p for p in hpts if p["tag"] not in shared], cue))
    print(f"  drop held tags whose own-coda Name appears in development {shared}: {G2:+.5f} ({p2}/{n2})")
    nd_ = sum(1 for p in hpts if p[cue] and p["disputed"])
    G3, p3, n3, _ = summary(by_date((mb, mc), [p for p in hpts if not (p[cue] and p["disputed"])], cue))
    print(f"  drop cue points with a heard coda within 1 s of the cue coda ({nd_} points): {G3:+.5f} ({p3}/{n3})")
    r2 = by_date(models(dpts, cue, "y2"), hpts, cue, "y2")
    G4, p4, n4, _ = summary(r2)
    print(f"  secondary outcome window (t+5, t+15], refit on development: {G4:+.5f} ({p4}/{n4})")
    print("  descriptive mean Y by cue per held date: " + "; ".join(
        f"{d} {np.mean([p['y'] for p in hpts if p['date'] == d and p[cue]] or [math.nan]):.3f} vs "
        f"{np.mean([p['y'] for p in hpts if p['date'] == d and not p[cue]] or [math.nan]):.3f}" for d in res))

    print("\n## Verdict (plan rule)")
    if nd < 3:
        v = "INCONCLUSIVE (too few dates)"
    elif G > 0 and npos >= math.ceil(2 * nd / 3) and pval <= 0.05 and gf < G / 2:
        v = "HELD"
    elif G <= 0 or pval > 0.20:
        v = "NOT HELD"
    else:
        v = "INCONCLUSIVE"
    print(v)


if __name__ == "__main__":
    main()
