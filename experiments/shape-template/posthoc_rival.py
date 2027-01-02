"""POST HOC, written after the frozen verdict, extended after two reviews. Decides nothing.

Question: is the template's gain over R2 due to gaps that R2 does not see, or to R2 being a
stiff additive formula? R2 holds log g1, log E(k-1), log E(k), log g(k-2) and the log mean of
up to three earlier gaps.

A. Which gaps, and which sums of neighbouring gaps, those five inputs fix at each click.
B. The template's nearest-coda step on what R2 knows, in two versions, next to the template:
     R2    the frozen rival
     T     R2 + template on all gaps so far (the frozen model)
     F     R2 + the same K-nearest share, distance on R2's five inputs (each scaled by its
           development mean and SD at that click)
     M     R2 + the same K-nearest share, distance on log gaps as in T, but gaps that R2
           knows only as a sum are replaced by their mean. M is a function of R2's inputs.
     F+T   both added
   on H1, H2, S03 and inside S02. Ridge, smoothing, K and date weights as in plan.md.
   M was added after the second review of this program's first version.
C. H1 by social unit (present in or absent from development) and by year.
D. H3 with dates in one format, near-repeats and three gaps near zero; exact repeats in S02.

It reuses the loaders, features and fit of score.py and addendum.py, so it is not a recount.

Usage: python3 -I experiments/shape-template/posthoc_rival.py <data-dir> --out <file>
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import addendum as A  # noqa: E402
import score as S  # noqa: E402

CLICKS = range(3, S.KMAX + 1)
NAMES = ("R2", "T", "F", "M", "F+T")
# Gaps R2 knows only as a sum at click k (section A checks this); all others it knows singly.
SUMS = {3: (), 4: (), 5: (), 6: ((2, 3),), 7: ((3, 4),), 8: ((2, 3), (4, 5)), 9: ((2, 3, 4), (5, 6))}


def inputs(codas, opp):
    """R2's five continuous inputs (its columns after the six click indicators)."""
    return S.r2_features(codas, opp)[:, 6:]


def all_gaps(codas, opp):
    X = np.zeros((len(opp), S.KMAX - 1))
    for r, (ci, k, _) in enumerate(opp):
        X[r, : k - 1] = np.log(codas[ci]["gaps"][: k - 1])
    return X


def merged_gaps(codas, opp):
    """Log gaps so far, with gaps that R2 knows only as a sum replaced by their mean."""
    X = np.zeros((len(opp), S.KMAX - 1))
    for r, (ci, k, _) in enumerate(opp):
        g = codas[ci]["gaps"][: k - 1].copy()
        for grp in SUMS[k]:
            ix = [j - 1 for j in grp]
            g[ix] = np.round(sum(g[j] for j in ix), 12) / len(ix)
        X[r, : k - 1] = np.log(g)
    return X


def scale(X, k, ref=None):
    """Per-click z-scores with development means and SDs."""
    if ref is None:
        ref = {j: (X[k == j].mean(0), X[k == j].std(0)) for j in CLICKS}
    Z = np.zeros_like(X)
    for j in CLICKS:
        m = k == j
        Z[m] = (X[m] - ref[j][0]) / ref[j][1]
    return Z, ref


def share(P, pk, pend, pgrp, Q, qk, qgrp, K):
    """Smoothed share of the K nearest pool rows (same click) that end there; ties by file
    order. qgrp None: whole pool. Otherwise pool rows of the same group are left out.
    As in score.py, when fewer than K such rows exist the left-out rows fill the places."""
    p = np.zeros(len(Q))
    for k in CLICKS:
        pi, qi = np.where(pk == k)[0], np.where(qk == k)[0]
        n = min(K, len(pi))
        for s in range(0, len(qi), 400):
            q = qi[s: s + 400]
            D = np.zeros((len(q), len(pi)))
            for j in range(P.shape[1]):
                D += (Q[q, j][:, None] - P[pi, j][None, :]) ** 2
            if qgrp is not None:
                D[qgrp[q][:, None] == pgrp[pi][None, :]] = np.inf
            kth = np.partition(D, n - 1, axis=1)[:, n - 1][:, None]
            near = D < kth
            tie = D == kth
            near |= tie & (np.cumsum(tie, 1) <= n - near.sum(1)[:, None])
            p[q] = ((near * pend[pi][None, :]).sum(1) + 0.5) / (K + 1)
    return np.log(p / (1 - p))


def four_models(dev, test, group, K=50, lam=1.0):
    """Fit on dev, score test. Development rows take neighbours from other `group` values."""
    od, ot = S.opportunities(dev), S.opportunities(test)
    y = od[:, 2].astype(float)
    kd, kt = od[:, 1], ot[:, 1]
    gd = np.array([dev[c][group] for c in od[:, 0]])
    X = S.r2_features(dev, od)
    mu, sd = X.mean(0), X.std(0)
    Xs, Zs = (X - mu) / sd, (S.r2_features(test, ot) - mu) / sd
    G, H = all_gaps(dev, od), all_gaps(test, ot)
    I, ref = scale(inputs(dev, od), kd)
    J, _ = scale(inputs(test, ot), kt, ref)
    extra = {}
    for name, P, Q in (("T", G, H), ("F", I, J), ("M", merged_gaps(dev, od), merged_gaps(test, ot))):
        a = share(P, kd, y, gd, P, kd, gd, K)
        b = share(P, kd, y, gd, Q, kt, None, K)
        extra[name] = (((a - a.mean()) / a.std())[:, None], ((b - a.mean()) / a.std())[:, None])
    bits = {}
    for name in NAMES:
        parts = [] if name == "R2" else name.split("+")
        w = S.fit_logit(np.hstack([Xs] + [extra[p][0] for p in parts]), y, lam)
        p = np.clip(S.predict(w, np.hstack([Zs] + [extra[q][1] for q in parts])), 1e-12, 1 - 1e-12)
        bits[name] = -np.log2(np.where(ot[:, 2] == 1, p, 1 - p))
    return ot, bits


def inside(codas, opp, dev, K=50, lam=1.0):
    """Leave-one-year-out weights on one collection; neighbour shares made once. R2's inputs
    keep the Dominica scaling, as in posthoc.py, so that R2 and T repeat its section 4."""
    y, k = opp[:, 2].astype(float), opp[:, 1]
    yr = np.array([codas[c]["year"] for c in opp[:, 0]])
    D = S.r2_features(dev, S.opportunities(dev))
    X = (S.r2_features(codas, opp) - D.mean(0)) / D.std(0)
    extra = {}
    for name, P in (("T", all_gaps(codas, opp)), ("F", scale(inputs(codas, opp), k)[0]),
                    ("M", merged_gaps(codas, opp))):
        extra[name] = share(P, k, y, yr, P, k, yr, K)[:, None]
    bits = {}
    for name in NAMES:
        parts = [] if name == "R2" else name.split("+")
        p = np.zeros(len(y))
        for g in sorted(set(yr)):
            Z = np.hstack([X] + [(extra[q] - extra[q][yr != g].mean()) / extra[q][yr != g].std()
                                 for q in parts])
            p[yr == g] = S.predict(S.fit_logit(Z[yr != g], y[yr != g], lam), Z[yr == g])
        p = np.clip(p, 1e-12, 1 - 1e-12)
        bits[name] = -np.log2(np.where(y == 1, p, 1 - p))
    return bits


def interval(gain):
    b = np.random.default_rng(S.SEED).integers(0, len(gain), size=(S.NBOOT, len(gain)))
    return np.percentile(gain[b].mean(1), [2.5, 97.5])


def compare(out, label, codas, opp, bits, pairs, cluster="date", keep=None, clicks=None):
    """Mean of cluster means of bits(a) - bits(b); positive favours b."""
    sel = np.ones(len(codas), bool) if keep is None else keep
    m = np.ones(len(opp), bool) if clicks is None else np.isin(opp[:, 1], clicks)
    keys = [c[cluster] for c, s in zip(codas, sel) if s]
    L = {n: np.bincount(opp[m, 0], weights=v[m], minlength=len(codas))[sel] for n, v in bits.items()}
    for a, b in pairs:
        ks, g = S.cluster_means(L[a] - L[b], keys)
        lo, hi = interval(g)
        out.append(f"   {label:34s} {a:>3s} - {b:<3s} {g.mean():+.5f}  95% {lo:+.5f} to {hi:+.5f}  "
                   f"{cluster}s {len(ks)} won/lost {(g > 1e-12).sum()}/{(g < -1e-12).sum()}")


def losses(out, label, codas, bits, opp, cluster="date"):
    keys = [c[cluster] for c in codas]
    vals = []
    for n in NAMES:
        v = np.bincount(opp[:, 0], weights=bits[n], minlength=len(codas))
        vals.append(f"{n} {S.cluster_means(v, keys)[1].mean():.5f}")
    out.append(f"   {label:34s} loss  " + "  ".join(vals))


MAIN = (("R2", "T"), ("R2", "F"), ("R2", "M"), ("F", "T"), ("M", "T"))
PAIRS = MAIN + (("F", "F+T"),)


def near_repeats(codas, tol=0.002):
    """Drop rows whose gaps all lie within tol of an earlier kept row, same date and count."""
    kept, seen = [], {}
    for c in codas:
        old = seen.setdefault((c["date"], c["n"]), [])
        if any(np.abs(c["gaps"] - o).max() <= tol + 1e-9 for o in old):
            continue
        old.append(c["gaps"])
        kept.append(c)
    return kept


def section_a(out, dev):
    out.append("A. What R2's five inputs fix, rebuilt from those inputs alone on the development rows")
    opp = S.opportunities(dev)
    X = np.exp(inputs(dev, opp))
    for k in CLICKS:
        r = np.where(opp[:, 1] == k)[0]
        g = np.array([dev[c]["gaps"][: k - 1] for c in opp[r, 0]])
        g1, before, now, prev, recent = X[r].T
        lo = max(1, k - 4)
        late = recent * (k - 1 - lo) - prev  # g(lo)..g(k-3)
        known = {(1,): g1, (k - 2,): prev, (k - 1,): now - before}
        if k >= 5:
            first = tuple(range(2, lo)) if lo > 2 else ()
            if first:
                known[first] = before - g1 - prev - late
            known[tuple(range(max(2, lo), k - 2))] = late if lo > 1 else late - g1
        assert {q for q in known if len(q) > 1} == set(SUMS[k])  # M uses exactly these sums
        assert {j for q in known for j in q} == set(range(1, k))
        err = max(np.abs(v - g[:, [j - 1 for j in q]].sum(1)).max() for q, v in known.items()) * 1000
        one = ", ".join(f"g{q[0]}" for q in sorted(known) if len(q) == 1)
        sums = " and ".join("+".join(f"g{j}" for j in q) for q in sorted(known) if len(q) > 1)
        out.append(f"   click {k}: one by one {one}; " + (f"only as sums {sums}" if sums else "that is every gap")
                   + f"; largest error {err:.6f} ms")


def short_pools(out, dev, K):
    """Development rows with fewer than K neighbours on other dates (score.py fills up)."""
    opp = S.opportunities(dev)
    day = np.array([dev[c]["date"] for c in opp[:, 0]])
    text = []
    for k in CLICKS:
        d = day[opp[:, 1] == k]
        n = sum(int((d != x).sum()) < K for x in d)
        if n:
            text.append(f"click {k}: {n} of {len(d)}")
    out.append(f"   K={K}, development rows with fewer than K neighbours on other dates: {'; '.join(text) or 'none'}")


def section_c(out, dev, h1, opp, bits):
    units = {c["unit"] for c in dev}
    out.append("")
    out.append("C. H1 by social unit. Development units: " + ", ".join(sorted(units)))
    new = np.array([c["unit"] not in units for c in h1])
    for label, keep in (("units in development", ~new), ("units absent from development", new)):
        n = int(keep.sum())
        out.append(f"   {label}: {n} of {len(h1)} codas ({100 * n / len(h1):.1f}%), "
                   f"units {', '.join(sorted({c['unit'] for c, s in zip(h1, keep) if s}))}")
        compare(out, label, h1, opp, bits, MAIN, keep=keep)
    for u in sorted({c["unit"] for c in h1}):
        keep = np.array([c["unit"] == u for c in h1])
        d = [c["date"] for c, s in zip(h1, keep) if s]
        L = np.bincount(opp[:, 0], weights=bits["R2"] - bits["T"], minlength=len(h1))[keep]
        out.append(f"   unit {u:3s} {'absent ' if u not in units else 'present'} codas {keep.sum():4d} "
                   f"dates {len(set(d)):2d} R2 - T {S.cluster_means(L, d)[1].mean():+.5f}")
    compare(out, "development units without F", h1, opp, bits, MAIN,
            keep=~new & np.array([c["unit"] != "F" for c in h1]))
    out.append("   H1 by year")
    for label, years in (("2010", (2010,)), ("2011 and 2012", (2011, 2012))):
        keep = np.array([c["year"] in years for c in h1])
        some = [c for c, s in zip(h1, keep) if s]
        out.append(f"   {label}: {len(some)} codas ({100 * len(some) / len(h1):.1f}%), "
                   f"{len({c['date'] for c in some})} dates, units {', '.join(sorted({c['unit'] for c in some}))}")
        compare(out, label, h1, opp, bits, MAIN, keep=keep)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = ["POST HOC (after the frozen verdict and a second review; nothing here decides)"]
    dom_p = S.find(a.data, ["S01/DominicaCodas.csv", "DominicaCodas.csv"])
    pac_p = S.find(a.data, ["S02/pacific_coda_data.csv", "pacific_coda_data.csv"])
    s03_p = S.find(a.data, ["S03/codasp.galapagos.20260423.csv"])
    for p, want in ((dom_p, S.SHA["dom"]), (pac_p, S.SHA["pac"]), (s03_p, A.S03_SHA)):
        if S.sha(p) != want:
            sys.exit("checksum mismatch: " + os.path.basename(p))
        out.append(f"sha256 {os.path.basename(p)} OK")
    dom, pac, s03 = S.load_dom(dom_p, out), S.load_pac(pac_p, out), A.load_s03(s03_p, out)
    dev = [c for c in dom if c["year"] in (2005, 2007, 2008, 2009)]
    h1 = [c for c in dom if c["year"] in (2010, 2011, 2012)]
    h3 = [c for c in dom if c["year"] in (2014, 2015, 2016)]

    out.append("")
    section_a(out, dev)

    out.append("")
    out.append("B. Same neighbour step on all gaps (T) and on what R2 knows (F and M). Bits per coda;")
    out.append("   x - y is the loss of x minus the loss of y, so a positive number favours y.")
    out.append("   R2 and T repeat score.txt, addendum.txt and posthoc.txt up to ties at the last neighbour.")
    out.append("   K = 50 unless named. At clicks 3-5 all hold the same information (section A), and the")
    out.append("   neighbour shares of M and T are the same number. F: distance on R2's five inputs.")
    out.append("   M: distance on log gaps as in T, gaps known only as a sum replaced by their mean.")
    o1, b1 = four_models(dev, h1, "date")
    o2, b2 = four_models(dev, pac, "date")
    o3, b3 = four_models(pac, s03, "year")
    for label, cs, o, b in (("H1 Dominica 2010-2012", h1, o1, b1), ("H2 Pacific", pac, o2, b2),
                            ("S03, built on S02", s03, o3, b3)):
        losses(out, label, cs, b, o)
        compare(out, label, cs, o, b, PAIRS)
        for lo, hi in ((3, 5), (6, 9)):
            compare(out, f"  clicks {lo}-{hi} only", cs, o, b, MAIN, clicks=list(range(lo, hi + 1)))
    for K in (20, 50, 100):
        short_pools(out, dev, K)
    out.append("   Other K (not chosen by score; the plan's sensitivity values):")
    for K in (20, 100):
        for label, d, cs, grp in (("H1", dev, h1, "date"), ("H2", dev, pac, "date"), ("S03", pac, s03, "year")):
            o, b = four_models(d, cs, grp, K=K)
            compare(out, f"{label} K={K}", cs, o, b, MAIN)

    out.append("")
    out.append("   Inside S02, in the design of posthoc.py section 4: neighbours from other years, weights")
    out.append("   refitted leaving one year out (training rows may use neighbours of the left-out year).")
    bits = inside(pac, o2, dev)
    for cl in ("date", "year"):
        losses(out, f"S02 by {cl}", pac, bits, o2, cl)
        compare(out, f"S02 by {cl}", pac, o2, bits, PAIRS, cluster=cl)
        for lo, hi in ((3, 5), (6, 9)):
            compare(out, f"  clicks {lo}-{hi} only", pac, o2, bits, MAIN, cluster=cl,
                    clicks=list(range(lo, hi + 1)))

    section_c(out, dev, h1, o1, b1)

    out.append("")
    out.append("D. Dates and repeats")
    one = [dict(c, date=c["date"].replace("-", "/")) for c in h3]
    twice = sorted({c["date"].replace("-", "/") for c in h3 if "-" in c["date"]}
                   & {c["date"] for c in h3 if "/" in c["date"]})
    out.append(f"   H3 date strings {len({c['date'] for c in h3})}, real dates {len({c['date'] for c in one})}; "
               f"written both ways: {', '.join(twice)}")
    out.append(f"   dash dates in 2005-2012 rows: {sum('-' in c['date'] for c in dev + h1)}")
    slim = near_repeats(one)
    out.append(f"   H3 rows within 2 ms on every gap of an earlier row, same date and count: "
               f"{len(one) - len(slim)} of {len(one)} (raw date strings: {len(h3) - len(near_repeats(h3))})")
    tiny = [c for c in one if c["gaps"].min() < 1e-5]
    out.append(f"   H3 rows with a gap below 0.01 ms: {len(tiny)}")
    clean = [c for c in one if c["gaps"].min() >= 1e-5]
    out.append(f"   the same in development, H1, S02 and S03: "
               f"{sum(c['gaps'].min() < 1e-5 for c in dev + h1 + pac + s03)}")
    for label, cs in (("H3 as scored", h3), ("H3 one date format", one), ("H3 without near-repeats", slim),
                      ("H3 without the tiny gaps", clean)):
        o, b = four_models(dev, cs, "date")
        compare(out, label, cs, o, b, MAIN)
    d2, t2 = near_repeats(dev), near_repeats(h1)
    out.append(f"   near-repeats: development {len(dev) - len(d2)}, H1 {len(h1) - len(t2)}")
    o, b = four_models(d2, t2, "date")
    compare(out, "H1 without near-repeats", t2, o, b, MAIN)
    seen, uniq, three = set(), [], 0
    for c in pac:
        key = (c["date"], c["n"]) + tuple(c["gaps"])
        if key in seen:
            three += c["n"] == 3
            continue
        seen.add(key)
        uniq.append(c)
    out.append(f"   S02 rows repeating an earlier row's date, click count and gaps: {len(pac) - len(uniq)} "
               f"({three} have three clicks)")
    o, b = four_models(dev, uniq, "date")
    compare(out, "H2 without those rows", uniq, o, b, MAIN)
    with open(a.out, "w") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
