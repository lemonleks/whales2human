"""POST HOC after a second independent review, caller-own-stroke.

Written after the held result, after the first post hoc round
(caller_own_stroke_posthoc.py) and after a second, independent review. None of this
changes the planned verdict (NOT HELD). Points, features, models and the rotation null
are the scorer's (caller_own_stroke.py as run: 3,189 development and 1,042 held points).

  R1  Power of the planned score. b = cue coefficient of the frozen cue model, p = share
      of held points with the cue. If the true held effect of the cue (outcome after the
      rival, cue minus no cue) is beta log units, the expected gain is about
      p(1-p)(2 beta b - b^2): zero at beta = b/2 and rising by about 2|b|p(1-p) per log
      unit beyond it. p*b^2 (first post hoc round, section D) is the gain when beta = b,
      not a ceiling. Simulation: beta * C1 is added to every held outcome; the planned
      held score, the rotation null (999 draws, seed 20261223, exactly the scorer's) and
      the future placebo are recomputed and the plan rule applied. beta = 0 must reproduce
      the planned run.
  R2  Disputed credits. Own codas credited to both wearers of one date leave the cue, the
      own-history count and the disputed flag (they still count as codas). Rule of
      caller_own_turn_review.py R5 (T-1938): same click count, every ICI within 2 ms, and
      a tag-to-tag offset within 1 s of another such pair. It flags the 51 pairs that
      T-1335 removed. The development selection is rerun, both models refitted and the
      held dates scored.
  R3  What the outcome tracks. Over (t+2, t+12] of every development and held point:
      the share of detrended pitch variance below 0.12 Hz, in a 0.12-0.30 Hz stroke band
      (it contains the 0.155-0.235 Hz stroke rates T-1335 measured on these tags) and
      above 0.30 Hz; Spearman correlations of the outcome with stroke-band pitch RMS and
      stroke-band dorso-ventral acceleration (Aw z) RMS; and the free held effect of the
      cue on each measure. Filters: 4th-order Butterworth, forward and backward, on the
      whole record with gaps filled by linear interpolation.
  R4  Tags whose published posture is in doubt (added on 25 December 2026, after the
      runs above): the ten S06 files whose whale frame drifts within dives
      (discoveries/drifting-posture.md, #2647; nine of them are scored here), sw115b,
      whose frame is off by about 74 degrees throughout (same page), and the three
      April 2014 "b" tags with one wrong axis sign, which corrupts heading
      (discoveries/compass-repair.md, #1613). They are left out of development and held
      points; the selection is rerun, both models refitted and the held dates scored.
      R3's figures are also printed for the remaining tags.

    python3 -I experiments/caller_own_stroke_review.py --retag RETAG.csv --tags S06_DIR
"""
import argparse
import contextlib
import io
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy import stats
from scipy.io import loadmat
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import caller_own_turn as T  # noqa: E402
import caller_own_turn_review as R  # noqa: E402
import caller_own_stroke as S  # noqa: E402

# drifting-posture.md (#2647): the ten files with more than one frame turn in its
# experiments/nose-axis/corners.csv, minus sw15_061c (not used here); sw16_133b is not
# one of the ten and is not scored here
DRIFT = {"sw106b", "sw114b", "sw061b", "sw090a", "sw091a", "sw100a", "sw103a", "sw133a", "sw134a"}
OFFSET = {"sw115b"}  # same page: off by about 74 degrees, no repair
SIGN = {"sw106b", "sw114b", "sw119b"}  # compass-repair.md (#1613)
DOUBT = DRIFT | OFFSET | SIGN
BETAS = [0.0, -0.025, -0.05, -0.06, -0.07, -0.075, -0.08, -0.10, -0.15, 0.05]
BAND = (0.12, 0.30)


def load_points(a, table, codas, recs):
    pts, cov = [], {}
    for tag in sorted(table):
        c = codas.get(tag, [])
        if not any(x[1] == 1 for x in c):
            continue
        if tag not in recs:
            with contextlib.redirect_stdout(io.StringIO()):
                recs[tag] = T.load_prh(a.tags, tag)
        if recs[tag] is None:
            print(f"{tag}: no unique prh file")
            continue
        p, cv, _ = S.build(tag, table[tag], c, recs[tag])
        pts += p
        cov[tag] = cv
    return pts, cov


def preds(ms, pts, cue):
    return T.pred(ms[0], S.mat(pts)), T.pred(ms[1], S.mat(pts, cue))


def gains(pr, pc, y, masks):
    return [float(np.mean((pr[m] - y[m]) ** 2) - np.mean((pc[m] - y[m]) ** 2)) for m in masks]


def rotated_preds(ms, hpts, hcov, hcod, cue, draws, seed):
    """the scorer's rotation loop, keeping the rival and cue-model predictions of each draw"""
    rng = np.random.default_rng(seed)
    bytag = defaultdict(list)
    for p in hpts:
        bytag[p["tag"]].append(p)
    other = {t: np.array(sorted(c[0] for c in hcod[t] if c[1] != 1)) for t in bytag}
    own0 = {t: (np.array([c[0] for c in hcod[t] if c[1] == 1]),
                np.array([c[2] for c in hcod[t] if c[1] == 1])) for t in bytag}
    saved = [(p[cue], p["ownhist"], p["activity"]) for p in hpts]
    out = []
    for _ in range(draws):
        for t, q in bytag.items():
            ot, ol = T.rotate(*own0[t], hcov[t], rng)
            src = ot if cue == "C1" else ot[ol == 1]
            for p in q:
                x = p["t"]
                p[cue] = int(T.count_in(src, x - S.CUE, x) > 0)
                p["ownhist"] = T.count_in(ot, x - S.GAP, x - S.CUE)
                p["activity"] = T.count_in(ot, x - S.GAP, x) + T.count_in(other[t], x - S.GAP, x)
        out.append(preds(ms, hpts, cue))
    for p, s in zip(hpts, saved):
        p[cue], p["ownhist"], p["activity"] = s
    return out


def verdict(G, npos, nd, pval, gf):
    if nd < 3:
        return "INCONCLUSIVE (too few dates)"
    if G > 0 and npos >= math.ceil(2 * nd / 3) and pval <= 0.05 and gf < G / 2:
        return "HELD"
    if G <= 0 or pval > 0.20:
        return "NOT HELD"
    return "INCONCLUSIVE"


def free_effect(dev, held, key, feats, cue="C1"):
    """residual of a development-fitted rival on held points: cue minus no cue, per date"""
    X = lambda q: np.array([[p[f] for f in feats] for p in q], float)
    m = T.fit(X(dev), np.array([p[key] for p in dev]))
    r = np.array([p[key] for p in held]) - T.pred(m, X(held))
    c = np.array([p[cue] for p in held])
    dd = np.array([p["date"] for p in held])
    diffs = []
    for d in sorted(set(dd)):
        k = dd == d
        if c[k].sum() >= 5:
            diffs.append(r[k & (c == 1)].mean() - r[k & (c == 0)].mean())
    diffs = np.array(diffs)
    mu, se = diffs.mean(), diffs.std(ddof=1) / math.sqrt(len(diffs))
    tq = stats.t.ppf(0.975, len(diffs) - 1)
    return mu, mu - tq * se, mu + tq * se, int((diffs < 0).sum()), len(diffs)


def filled(x):
    x = np.asarray(x, float).copy()
    ok = np.isfinite(x)
    x[~ok] = np.interp(np.flatnonzero(~ok), np.flatnonzero(ok), x[ok])
    return x


def detrend(x):
    k = np.arange(len(x), dtype=float)
    A = np.column_stack([np.ones_like(k), k])
    coef, *_ = np.linalg.lstsq(A, x, rcond=None)
    return x - A @ coef


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    ap.add_argument("--draws", type=int, default=999)
    a = ap.parse_args()

    codas, _ = T.load_retag(a.retag)
    recs = {}
    dpts, _ = load_points(a, T.DEV, codas, recs)
    hpts, hcov = load_points(a, T.HELD, codas, recs)
    cue = S.FROZEN_CUE
    print(f"## Points (scorer as run)\ndevelopment {len(dpts)} (cue {sum(p[cue] for p in dpts)}), "
          f"held {len(hpts)} (cue {sum(p[cue] for p in hpts)}), prh files read {len(recs)}")

    # ---------------------------------------------------------------- R1
    ms = S.models(dpts, cue)
    b = ms[1][2][-1] / ms[1][1][-1]
    y0 = np.array([p["y"] for p in hpts])
    c = np.array([p[cue] for p in hpts], float)
    dates = sorted({p["date"] for p in hpts})
    sc = [d for d in dates if sum(p[cue] for p in hpts if p["date"] == d) >= 5]
    masks = [np.array([p["date"] == d for p in hpts]) for d in sc]
    p_all = c.mean()
    p_d = np.array([c[m].mean() for m in masks])
    pr0, pc0 = preds(ms, hpts, cue)
    slope = float(np.mean([2 * np.mean(c[m] * (pc0[m] - pr0[m])) for m in masks]))
    rot = rotated_preds(ms, hpts, hcov, {t: codas[t] for t in hcov}, cue, a.draws, S.SEED)
    mf = S.models(dpts, "F1")
    prf, pcf = preds(mf, hpts, "F1")
    print("\n## R1 Power of the planned score")
    print(f"  frozen cue coefficient b = {b:+.5f} (log units per cue); held cue share p = {p_all:.3f}, "
          f"p(1-p) = {p_all * (1 - p_all):.4f}; per-date mean p(1-p) = {np.mean(p_d * (1 - p_d)):.4f}")
    print(f"  expected gain for a true held effect beta: about p(1-p)(2*beta*b - b^2); zero at beta = b/2 = "
          f"{b / 2:+.4f}; slope 2|b|p(1-p) = {2 * abs(b) * p_all * (1 - p_all):.5f} per log unit "
          f"(exact slope of the frozen models on these points: {abs(slope):.5f})")
    print(f"  gain if beta = b: p(1-p)b^2 = {p_all * (1 - p_all) * b * b:.6f}")
    print(f"  simulation: beta*C1 added to held outcomes; rotation null {a.draws} draws, seed {S.SEED}; "
          "free = equal-date mean residual difference of the frozen rival (cue minus no cue)")
    G0 = float(np.mean(gains(pr0, pc0, y0, masks)))
    for beta in BETAS:
        y = y0 + beta * c
        g = gains(pr0, pc0, y, masks)
        G, npos = float(np.mean(g)), sum(x > 0 for x in g)
        null = np.array([np.mean(gains(r0, r1, y, masks)) for r0, r1 in rot])
        pval = (1 + int((null >= G).sum())) / (1 + len(null))
        gf = float(np.mean(gains(prf, pcf, y, masks)))
        rb = y - pr0
        free = np.mean([rb[m & (c == 1)].mean() - rb[m & (c == 0)].mean() for m in masks])
        print(f"  beta {beta:+.3f}: G {G:+.5f} ({npos}/{len(sc)}; G(0) + beta*slope {G0 + beta * slope:+.5f}); "
              f"null mean {null.mean():+.5f} 95th pct {np.percentile(null, 95):+.5f} p {pval:.3f}; "
              f"placebo {gf:+.5f}; free {free:+.4f} -> {verdict(G, npos, len(sc), pval, gf)}")

    # ---------------------------------------------------------------- R2
    print("\n## R2 Without own codas credited to both wearers of a date (T-1938 R5 rule)")
    codas2, flagged, report = R.load_shared_offset(a.retag)
    print(f"  {len(flagged)} own codas flagged ({len(flagged) // 2} pairs)")
    print("\n".join("  " + line.strip() for line in report))
    d2, _ = load_points(a, T.DEV, codas2, recs)
    h2, hcov2 = load_points(a, T.HELD, codas2, recs)
    ch_d = sum(p[cue] != q[cue] for p, q in zip(dpts, d2)) if len(d2) == len(dpts) else math.nan
    ch_h = sum(p[cue] != q[cue] for p, q in zip(hpts, h2)) if len(h2) == len(hpts) else math.nan
    print(f"  development {len(d2)} points (cue {sum(p[cue] for p in d2)}; {ch_d} cue labels changed), "
          f"held {len(h2)} (cue {sum(p[cue] for p in h2)}; {ch_h} changed)")
    sel = {k: S.summary(S.lodo(d2, k))[0] for k in ("C1", "C2")}
    best = max(sel, key=sel.get)
    cue2 = best if sel[best] > 0 else "C1"
    print(f"  development selection: C1 {sel['C1']:+.5f}, C2 {sel['C2']:+.5f} -> {cue2}")
    ms2 = S.models(d2, cue2)
    print(f"  cue coefficient {ms2[1][2][-1] / ms2[1][1][-1]:+.4f}")
    res2 = S.by_date(ms2, h2, cue2)
    G2, np2, nd2, sc2 = S.summary(res2)
    for d, v in res2.items():
        print(f"  {d}: n={v['n']} cue+={v['cue']} gain={v['mb'] - v['mc']:+.5f}")
    print(f"  held: equal-date mean gain {G2:+.5f}; positive on {np2}/{nd2} scored dates")
    if G2 <= 0:
        print("  G <= 0: NOT HELD under the plan rule whatever the rotation null gives (not run)")
    else:
        rot2 = rotated_preds(ms2, h2, hcov2, {t: codas2[t] for t in hcov2}, cue2, a.draws, S.SEED)
        y2 = np.array([p["y"] for p in h2])
        m2 = [np.array([p["date"] == d for p in h2]) for d in sc2]
        null2 = np.array([np.mean(gains(r0, r1, y2, m2)) for r0, r1 in rot2])
        pv2 = (1 + int((null2 >= G2).sum())) / (1 + len(null2))
        fk = "F1" if cue2 == "C1" else "F2"
        gf2 = float(np.mean(gains(*preds(S.models(d2, fk), h2, fk), y2, m2)))
        print(f"  rotation p {pv2:.3f}; placebo {gf2:+.5f} -> {verdict(G2, np2, nd2, pv2, gf2)}")

    # ---------------------------------------------------------------- R3
    print("\n## R3 What the outcome tracks, over (t+2, t+12], all development and held points")
    allp = dpts + hpts
    noaw = 0
    for tag in sorted({p["tag"] for p in allp}):
        rec = recs[tag]
        fs = rec["fs"]
        sos_b = butter(4, BAND, btype="band", fs=fs, output="sos")
        sos_l = butter(4, BAND[0], btype="low", fs=fs, output="sos")
        sos_h = butter(4, BAND[1], btype="high", fs=fs, output="sos")
        pit = filled(rec["pitch"])
        pb, pl, ph = (sosfiltfilt(s, pit) for s in (sos_b, sos_l, sos_h))
        aw = loadmat(Path(a.tags) / rec["file"], squeeze_me=True, variable_names=["Aw"])["Aw"]
        az_raw = np.asarray(aw, float)[: len(rec["depth"]), 2]
        ab = sosfiltfilt(sos_b, filled(az_raw))
        for p in allp:
            if p["tag"] != tag:
                continue
            t = p["t"]
            o = T.sl(fs, t + 2, t + 12)
            v = float(np.mean(detrend(rec["pitch"][o]) ** 2))
            p["sh_lo"] = float(np.mean(detrend(pl[o]) ** 2)) / v
            p["sh_band"] = float(np.mean(pb[o] ** 2)) / v
            p["sh_hi"] = float(np.mean(ph[o] ** 2)) / v
            for key, lo, hi in (("", 2, 12), ("0", -10, 0), ("1", -20, -10)):
                w = T.sl(fs, t + lo, t + hi)
                p["zp" + key] = math.log(0.5 + math.sqrt(float(np.mean(pb[w] ** 2))))
                p["za" + key] = math.log(math.sqrt(float(np.mean(ab[w] ** 2))))
            p["aw_ok"] = bool(np.isfinite(az_raw[T.sl(fs, t - 21, t + 12)]).all())
            noaw += not p["aw_ok"]
    dep = np.array([p["depth"] for p in allp])
    Y = np.array([p["y"] for p in allp])
    ZP = np.array([p["zp"] for p in allp])
    ZA = np.array([p["za"] for p in allp])
    ok = np.array([p["aw_ok"] for p in allp])
    print(f"  {len(allp)} points; {int((dep < 10).sum())} shallower than 10 m; {noaw} with a gap in Aw z "
          f"(left out of the Aw z figures)")
    print("  median share of detrended pitch variance: below 0.12 Hz | 0.12-0.30 Hz | above 0.30 Hz")
    sound = np.array([p["tag"] not in DOUBT for p in allp])
    for lab, m in (("all", np.ones(len(allp), bool)), ("depth < 10 m", dep < 10), ("depth >= 10 m", dep >= 10),
                   ("tags without posture doubts (R4)", sound)):
        sh = [np.median([p[k] for p, mm in zip(allp, m) if mm]) for k in ("sh_lo", "sh_band", "sh_hi")]
        r_p = stats.spearmanr(Y[m], ZP[m])[0]
        r_a = stats.spearmanr(Y[m & ok], ZA[m & ok])[0]
        r_pa = stats.spearmanr(ZP[m & ok], ZA[m & ok])[0]
        print(f"  {lab} (n={int(m.sum())}): {sh[0]:.2f} | {sh[1]:.2f} | {sh[2]:.2f}; Spearman of the outcome with "
              f"stroke-band pitch RMS {r_p:+.2f}, with stroke-band Aw z RMS {r_a:+.2f}; "
              f"stroke-band pitch with Aw z {r_pa:+.2f}")
    print("  free held effect of C1 (log units, cue minus no cue after a rival refitted on development):")
    print("   rival a = the 12 scorer features, whose two prior windows are measured the same way as the outcome;")
    print("   rival b = the 12 scorer features unchanged (prior windows = planned pitch measure)")
    base = [f for f in S.FEATS if f not in ("stroke0", "stroke1")]
    for key, lab, pre, keep in (("y", "planned outcome", ("stroke0", "stroke1"), lambda p: True),
                                ("zp", "ln(0.5 + stroke-band pitch RMS)", ("zp0", "zp1"), lambda p: True),
                                ("za", "ln(stroke-band Aw z RMS)", ("za0", "za1"), lambda p: p["aw_ok"])):
        dv = [p for p in dpts if keep(p)]
        hv = [p for p in hpts if keep(p)]
        for rl, feats in (("a", base + list(pre)), ("b", list(S.FEATS))):
            if key == "y" and rl == "b":
                continue
            mu, lo, hi, nneg, nd = free_effect(dv, hv, key, feats)
            print(f"   {lab}, rival {rl}: {mu:+.4f} (95% t-interval {lo:+.4f} to {hi:+.4f}), negative on "
                  f"{nneg}/{nd} dates [{len(dv)} development, {len(hv)} held points]")

    # ---------------------------------------------------------------- R4
    print("\n## R4 Without tags whose published posture is in doubt (added 25 December 2026)")
    print(f"  left out: drifting frame {sorted(DRIFT)}; offset frame {sorted(OFFSET)}; wrong axis sign {sorted(SIGN)}")
    d4 = [p for p in dpts if p["tag"] not in DOUBT]
    h4 = [p for p in hpts if p["tag"] not in DOUBT]
    print(f"  development {len(d4)} points (cue {sum(p[cue] for p in d4)}) on {len({p['date'] for p in d4})} dates, "
          f"tags {sorted({p['tag'] for p in d4})}")
    print(f"  held {len(h4)} points (cue {sum(p[cue] for p in h4)}) on {len({p['date'] for p in h4})} dates, "
          f"tags {sorted({p['tag'] for p in h4})}")
    sel4 = {k: S.summary(S.lodo(d4, k))[0] for k in ("C1", "C2")}
    best4 = max(sel4, key=sel4.get)
    cue4 = best4 if sel4[best4] > 0 else "C1"
    print(f"  development selection: C1 {sel4['C1']:+.5f}, C2 {sel4['C2']:+.5f} -> {cue4}")
    ms4 = S.models(d4, cue4)
    print(f"  cue coefficient {ms4[1][2][-1] / ms4[1][1][-1]:+.4f}")
    res4 = S.by_date(ms4, h4, cue4)
    G4, np4, nd4, sc4 = S.summary(res4)
    for d, v in res4.items():
        print(f"  {d}: n={v['n']} cue+={v['cue']} gain={v['mb'] - v['mc']:+.5f}")
    print(f"  held: equal-date mean gain {G4:+.5f}; positive on {np4}/{nd4} scored dates")
    if nd4 < 3:
        print("  fewer than 3 scored dates: INCONCLUSIVE under the plan rule")
    elif G4 <= 0:
        print("  G <= 0: NOT HELD under the plan rule whatever the rotation null gives (not run)")
    else:
        hc4 = {t: hcov[t] for t in {p["tag"] for p in h4}}
        rot4 = rotated_preds(ms4, h4, hc4, {t: codas[t] for t in hc4}, cue4, a.draws, S.SEED)
        y4 = np.array([p["y"] for p in h4])
        m4 = [np.array([p["date"] == d for p in h4]) for d in sc4]
        null4 = np.array([np.mean(gains(r0, r1, y4, m4)) for r0, r1 in rot4])
        pv4 = (1 + int((null4 >= G4).sum())) / (1 + len(null4))
        fk = "F1" if cue4 == "C1" else "F2"
        gf4 = float(np.mean(gains(*preds(S.models(d4, fk), h4, fk), y4, m4)))
        print(f"  rotation p {pv4:.3f}; placebo {gf4:+.5f} -> {verdict(G4, np4, nd4, pv4, gf4)}")
    mu, lo, hi, nneg, nd = free_effect(d4, h4, "y", list(S.FEATS), cue4)
    print(f"  free held effect: {mu:+.4f} (95% t-interval {lo:+.4f} to {hi:+.4f}), negative on {nneg}/{nd} dates")


if __name__ == "__main__":
    main()
