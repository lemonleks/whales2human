"""POST HOC diagnostics, written after the frozen verdict (score.txt). Decide nothing.

1. Where the gain sits: per click k, H1 and H2 (bits per coda, date-weighted share).
2. H1 by final coda type label (descriptive; type is known only after the coda ends).
3. H2 recalibrated: the same Dominica-built features (R2 features, Dominica template
   logit) with combination weights refitted on the Pacific, leave one S02 year out.
   Asks whether the H2 failure is a calibration/transfer problem or absent information.

Usage: python3 -I experiments/shape-template/posthoc.py <data-dir> --out <file>
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as S  # noqa: E402


def per_opp_bits(p, y):
    p = np.clip(p, 1e-12, 1 - 1e-12)
    return -(y * np.log2(p) + (1 - y) * np.log2(1 - p))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = ["POST HOC (after the frozen verdict; nothing here decides)"]
    junk = []
    dom_p = S.find(a.data, ["S01/DominicaCodas.csv"])
    pac_p = S.find(a.data, ["S02/pacific_coda_data.csv", "pacific_coda_data.csv"])
    dom = S.load_dom(dom_p, junk)
    pac = S.load_pac(pac_p, junk, cap=10)
    dev = [c for c in dom if c["year"] in (2005, 2007, 2008, 2009)]
    h1 = [c for c in dom if c["year"] in (2010, 2011, 2012)]
    M = S.Model(dev, 50, 1.0)
    types = pd.read_csv(dom_p)["CodaType"].to_numpy()

    for name, cs in (("H1", h1), ("H2", pac)):
        opp = S.opportunities(cs)
        X = (S.r2_features(cs, opp) - M.mu) / M.sd
        pt = S.template_p(dev, cs, opp, 50)
        T = (np.log(pt / (1 - pt))[:, None] - M.tmu) / M.tsd
        y = opp[:, 2].astype(float)
        br = per_opp_bits(S.predict(M.w_r2, X), y)
        bt = per_opp_bits(S.predict(M.w_t, np.hstack([X, T])), y)
        ncodas = len(set(opp[:, 0]))
        out.append(f"\n1. {name}: gain by click k (bits summed over opportunities / codas; coda-weighted)")
        for k in range(3, 10):
            m = opp[:, 1] == k
            out.append(f"   k={k}: opps {m.sum():6d} ends {int(y[m].sum()):6d} "
                       f"R2 {br[m].sum()/ncodas:.4f} T {bt[m].sum()/ncodas:.4f} gain {(br[m]-bt[m]).sum()/ncodas:+.4f}")
        if name == "H1":
            out.append("\n2. H1 gain by final CodaType label (coda-weighted, types with >= 40 codas)")
            g = np.bincount(opp[:, 0], weights=br - bt, minlength=len(cs))
            lab = np.array([types[c["row"] - 2] for c in cs])
            tot = g.sum()
            for t in pd.Series(lab).value_counts().index:
                m = lab == t
                if m.sum() >= 40:
                    out.append(f"   {t:8s} codas {m.sum():5d} mean gain {g[m].mean():+.4f} share of total {g[m].sum()/tot:+.3f}")
        else:
            out.append("\n3. H2 recalibrated (weights refitted on S02, leave one year out; features built on Dominica)")
            years = np.array([cs[ci]["year"] for ci in opp[:, 0]])
            pr = np.zeros(len(y))
            ptt = np.zeros(len(y))
            for yr in sorted(set(years)):
                tr, te = years != yr, years == yr
                wr = S.fit_logit(X[tr], y[tr], 1.0)
                wt = S.fit_logit(np.hstack([X, T])[tr], y[tr], 1.0)
                pr[te] = S.predict(wr, X[te])
                ptt[te] = S.predict(wt, np.hstack([X, T])[te])
            lr = np.bincount(opp[:, 0], weights=per_opp_bits(pr, y), minlength=len(cs))
            lt = np.bincount(opp[:, 0], weights=per_opp_bits(ptt, y), minlength=len(cs))
            for cl in ("date", "year"):
                keys = [cs[i][cl] for i in range(len(cs))]
                ks, r = S.cluster_means(lr, keys)
                _, t = S.cluster_means(lt, keys)
                gain = r - t
                rng = np.random.default_rng(S.SEED)
                b = gain[rng.integers(0, len(ks), size=(S.NBOOT, len(ks)))].mean(1)
                lo, hi = np.percentile(b, [2.5, 97.5])
                out.append(f"   [{cl}] clusters {len(ks)} R2' {r.mean():.5f} T' {t.mean():.5f} gain {gain.mean():+.5f} "
                           f"({100*gain.mean()/r.mean():+.2f}%) 95% {lo:+.5f} to {hi:+.5f} won/lost {(gain>0).sum()}/{(gain<0).sum()}")
    out.append("\n4. H2 with a PACIFIC template: pool = S02 codas of other years (leave own year out, K=50);")
    out.append("   R2 and T weights refitted leave one year out. Training rows' template values may use")
    out.append("   neighbours from the held-out year (small leak into the weights only).")
    opp = S.opportunities(pac)
    X = (S.r2_features(pac, opp) - M.mu) / M.sd
    y = opp[:, 2].astype(float)
    years_c = np.array([c["year"] for c in pac])
    years = years_c[opp[:, 0]]
    pt = np.zeros(len(opp))
    for k in range(3, 10):
        pidx = np.array([j for j, c in enumerate(pac) if c["n"] >= k])
        P = np.log(np.array([pac[j]["gaps"][: k - 1] for j in pidx]))
        pend = np.array([pac[j]["n"] == k for j in pidx], float)
        pyr = years_c[pidx]
        p2 = (P ** 2).sum(1)
        idx = np.where(opp[:, 1] == k)[0]
        for s in range(0, len(idx), 300):
            rr = idx[s: s + 300]
            Q = np.log(np.array([pac[opp[r, 0]]["gaps"][: k - 1] for r in rr]))
            D = (Q ** 2).sum(1)[:, None] + p2[None, :] - 2 * Q @ P.T
            D[years[rr][:, None] == pyr[None, :]] = np.inf
            order = np.argsort(D, axis=1, kind="stable")[:, :50]
            pt[rr] = (pend[order].sum(1) + 0.5) / 51
    lt = np.log(pt / (1 - pt))[:, None]
    pr = np.zeros(len(y))
    ptt = np.zeros(len(y))
    for yr in sorted(set(years)):
        tr, te = years != yr, years == yr
        mu_t, sd_t = lt[tr].mean(), lt[tr].std()
        XT = np.hstack([X, (lt - mu_t) / sd_t])
        pr[te] = S.predict(S.fit_logit(X[tr], y[tr], 1.0), X[te])
        ptt[te] = S.predict(S.fit_logit(XT[tr], y[tr], 1.0), XT[te])
    lr = np.bincount(opp[:, 0], weights=per_opp_bits(pr, y), minlength=len(pac))
    ltt = np.bincount(opp[:, 0], weights=per_opp_bits(ptt, y), minlength=len(pac))
    for cl in ("date", "year"):
        keys = [c[cl] for c in pac]
        ks, r = S.cluster_means(lr, keys)
        _, t = S.cluster_means(ltt, keys)
        gain = r - t
        rng = np.random.default_rng(S.SEED)
        b = gain[rng.integers(0, len(ks), size=(S.NBOOT, len(ks)))].mean(1)
        lo, hi = np.percentile(b, [2.5, 97.5])
        out.append(f"   [{cl}] clusters {len(ks)} R2' {r.mean():.5f} T' {t.mean():.5f} gain {gain.mean():+.5f} "
                   f"({100*gain.mean()/r.mean():+.2f}%) 95% {lo:+.5f} to {hi:+.5f} won/lost {(gain>0).sum()}/{(gain<0).sum()}")
    with open(a.out, "w") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
