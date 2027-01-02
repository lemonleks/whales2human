"""Rhythm-shape template vs the counting rival R2 (plan: plan.md, committed first).

Usage: python3 -I experiments/shape-template/score.py <data-dir> --out <file>
<data-dir> holds S01/DominicaCodas.csv and pacific_coda_data.csv (or S02/...).
"""
import argparse
import hashlib
import os
import sys

import numpy as np
import pandas as pd

SHA = {
    "dom": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "pac": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
}
K_DEFAULT = 50
LAM_DEFAULT = 1.0
SEED = 20261226
NBOOT = 9999
KMAX = 9  # last opportunity click


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def find(d, names):
    for n in names:
        p = os.path.join(d, n)
        if os.path.exists(p):
            return p
    sys.exit("missing " + names[0])


def load_dom(path, out):
    d = pd.read_csv(path)
    ici = d[[f"ICI{i}" for i in range(1, 10)]].to_numpy(float)
    n = d["nClicks"].to_numpy(int)
    keep, reason = [], {"n<3 or n>10": 0, "gap pattern": 0, "NOISE": 0, "duplicate": 0}
    seen = set()
    for i in range(len(d)):
        if n[i] < 3 or n[i] > 10:
            reason["n<3 or n>10"] += 1
            continue
        g = ici[i]
        if not (np.all(g[: n[i] - 1] > 0) and np.all(g[n[i] - 1:] == 0)):
            reason["gap pattern"] += 1
            continue
        if "NOISE" in str(d["CodaType"].iat[i]):
            reason["NOISE"] += 1
            continue
        key = (d["Date"].iat[i],) + tuple(g)
        if key in seen:
            reason["duplicate"] += 1
            continue
        seen.add(key)
        keep.append(i)
    out.append(f"DominicaCodas rows {len(d)}; dropped {reason}; kept {len(keep)}")
    codas = []
    for i in keep:
        codas.append({
            "row": i + 2, "gaps": ici[i, : n[i] - 1].copy(), "n": int(n[i]),
            "date": d["Date"].iat[i], "year": int(d["Date"].iat[i][-4:]),
            "unit": str(d["Unit"].iat[i]),
        })
    return codas


def load_pac(path, out, cap=10):
    d = pd.read_csv(path, low_memory=False)
    cols = [c for c in d.columns if c.startswith("ICI")]
    ici = d[cols].apply(pd.to_numeric, errors="coerce").to_numpy(float)
    n = pd.to_numeric(d["nclicks"], errors="coerce").to_numpy()
    codas, reason = [], {"n<3 or n>cap": 0, "gap pattern": 0}
    for i in range(len(d)):
        if not np.isfinite(n[i]) or n[i] < 3 or (cap and n[i] > cap) or n[i] - 1 > len(cols):
            reason["n<3 or n>cap"] += 1
            continue
        ni = int(n[i])
        g = ici[i, : ni - 1]
        if not (np.all(np.isfinite(g)) and np.all(g > 0)):
            reason["gap pattern"] += 1
            continue
        codas.append({"row": i + 2, "gaps": g.copy(), "n": ni, "date": str(d["date"].iat[i]),
                      "year": str(d["year"].iat[i]), "unit": str(d["year"].iat[i])})
    out.append(f"S02 rows {len(d)} (cap {cap}); dropped {reason}; kept {len(codas)}")
    return codas


def opportunities(codas):
    """One row per coda x click k = 3..min(n, 9)."""
    rows = []
    for ci, c in enumerate(codas):
        g = c["gaps"]
        for k in range(3, min(c["n"], KMAX) + 1):
            rows.append((ci, k, int(k == c["n"])))
    return np.array(rows, dtype=int)


def r2_features(codas, opp):
    X = np.zeros((len(opp), 6 + 5))
    for r, (ci, k, _) in enumerate(opp):
        g = codas[ci]["gaps"]  # g[0] = g1 ; gap ending at click j is g[j-2]
        if k >= 4:
            X[r, k - 4] = 1.0  # indicators k=4..9 -> cols 0..5
        e_prev = g[: k - 2].sum()  # E(k-1) = g1..g(k-2)
        e_now = g[: k - 1].sum()   # E(k)
        prev = g[k - 3]            # g(k-2)
        lo = max(1, k - 4)
        recent = g[lo - 1: k - 2].mean()  # g(lo)..g(k-2)
        X[r, 6:] = [np.log(g[0]), np.log(e_prev), np.log(e_now), np.log(prev), np.log(recent)]
    return X


def logc(codas, opp):
    """log of the current gap g(k-1) (diagnostic model C)."""
    return np.log(np.array([codas[ci]["gaps"][k - 2] for ci, k, _ in opp]))[:, None]


def template_p(pool, codas, opp, K, loo_dates=False):
    """Share of K nearest pool codas (n >= k, Euclidean on log g1..g(k-1)) ending at k."""
    p = np.zeros(len(opp))
    for k in range(3, KMAX + 1):
        idx = np.where(opp[:, 1] == k)[0]
        if len(idx) == 0:
            continue
        pidx = [j for j, c in enumerate(pool) if c["n"] >= k]
        P = np.log(np.array([pool[j]["gaps"][: k - 1] for j in pidx]))
        pend = np.array([pool[j]["n"] == k for j in pidx], dtype=float)
        pdate = np.array([pool[j]["date"] for j in pidx])
        Q = np.log(np.array([codas[opp[r, 0]]["gaps"][: k - 1] for r in idx]))
        for s in range(0, len(idx), 2000):
            q = Q[s: s + 2000]
            D = ((q[:, None, :] - P[None, :, :]) ** 2).sum(-1)
            if loo_dates:
                qd = np.array([codas[opp[r, 0]]["date"] for r in idx[s: s + 2000]])
                D[qd[:, None] == pdate[None, :]] = np.inf
            order = np.argsort(D, axis=1, kind="stable")[:, :K]
            m = pend[order].sum(1)
            p[idx[s: s + 2000]] = (m + 0.5) / (K + 1)
    return p


def fit_logit(X, y, lam):
    n, d = X.shape
    A = np.hstack([np.ones((n, 1)), X])
    w = np.zeros(d + 1)
    pen = np.full(d + 1, lam)
    pen[0] = 0.0
    for _ in range(100):
        z = A @ w
        p = 1 / (1 + np.exp(-z))
        grad = A.T @ (p - y) + 2 * pen * w
        H = (A * (p * (1 - p))[:, None]).T @ A + np.diag(2 * pen)
        step = np.linalg.solve(H, grad)
        w -= step
        if np.max(np.abs(step)) < 1e-10:
            break
    return w


def predict(w, X):
    z = np.hstack([np.ones((len(X), 1)), X]) @ w
    return 1 / (1 + np.exp(-z))


def coda_loss(p, opp, ncodas):
    y = opp[:, 2]
    eps = 1e-12
    l = -(y * np.log2(np.clip(p, eps, 1)) + (1 - y) * np.log2(np.clip(1 - p, eps, 1)))
    return np.bincount(opp[:, 0], weights=l, minlength=ncodas)


def cluster_means(vals, keys):
    ks = sorted(set(keys))
    pos = {k: i for i, k in enumerate(ks)}
    ix = np.array([pos[k] for k in keys])
    s = np.bincount(ix, weights=vals, minlength=len(ks))
    c = np.bincount(ix, minlength=len(ks))
    return ks, s / c


class Model:
    def __init__(self, dev, K, lam):
        self.dev, self.K, self.lam = dev, K, lam
        opp = opportunities(dev)
        self.opp = opp
        X = r2_features(dev, opp)
        self.mu, self.sd = X.mean(0), X.std(0)
        self.sd[self.sd == 0] = 1
        y = opp[:, 2].astype(float)
        pt = template_p(dev, dev, opp, K, loo_dates=True)
        lt = np.log(pt / (1 - pt))[:, None]
        self.tmu, self.tsd = lt.mean(), lt.std()
        Xs = (X - self.mu) / self.sd
        Ts = (lt - self.tmu) / self.tsd
        self.w_r2 = fit_logit(Xs, y, lam)
        self.w_t = fit_logit(np.hstack([Xs, Ts]), y, lam)
        self.w_tonly = fit_logit(Ts, y, lam)
        lc = logc(dev, opp)
        self.cmu, self.csd = lc.mean(), lc.std()
        self.w_c = fit_logit(np.hstack([Xs, (lc - self.cmu) / self.csd]), y, lam)

    def score(self, codas):
        opp = opportunities(codas)
        X = (r2_features(codas, opp) - self.mu) / self.sd
        pt = template_p(self.dev, codas, opp, self.K)
        T = (np.log(pt / (1 - pt))[:, None] - self.tmu) / self.tsd
        nc = len(codas)
        C = (logc(codas, opp) - self.cmu) / self.csd
        return opp, {
            "C": coda_loss(predict(self.w_c, np.hstack([X, C])), opp, nc),
            "R2": coda_loss(predict(self.w_r2, X), opp, nc),
            "T": coda_loss(predict(self.w_t, np.hstack([X, T])), opp, nc),
            "Tonly": coda_loss(predict(self.w_tonly, T), opp, nc),
        }


def summarize(name, codas, opp, L, out, cluster="date", boot=True, detail=True):
    used = np.zeros(len(codas), bool)
    used[np.unique(opp[:, 0])] = True
    keys = [codas[i][cluster] for i in range(len(codas)) if used[i]]
    sel = np.where(used)[0]
    ks, r2 = cluster_means(L["R2"][sel], keys)
    _, t = cluster_means(L["T"][sel], keys)
    _, to = cluster_means(L["Tonly"][sel], keys)
    _, cc = cluster_means(L["C"][sel], keys)
    gain = r2 - t
    G = gain.mean()
    rel = G / r2.mean()
    line = (f"{name} [{cluster}]: codas {len(sel)} opps {len(opp)} ends {int(opp[:, 2].sum())} clusters {len(ks)} | "
            f"R2 {r2.mean():.5f} T {t.mean():.5f} Tonly {to.mean():.5f} C {cc.mean():.5f} | "
            f"gain {G:+.5f} ({100*rel:+.2f}% of R2)")
    lo = hi = None
    if boot:
        rng = np.random.default_rng(SEED)
        b = rng.integers(0, len(ks), size=(NBOOT, len(ks)))
        gb = gain[b].mean(1)
        lo, hi = np.percentile(gb, [2.5, 97.5])
        line += f" | 95% {lo:+.5f} to {hi:+.5f}"
    out.append(line)
    if detail:
        cw = (L["R2"][sel] - L["T"][sel]).mean()
        loo = [(gain.sum() - gain[i]) / (len(ks) - 1) for i in range(len(ks))] if len(ks) > 1 else [G]
        out.append(f"   coda-weighted gain {cw:+.5f}; leave-one-cluster-out {min(loo):+.5f} to {max(loo):+.5f}; "
                   f"clusters won/lost/tied {(gain > 1e-12).sum()}/{(gain < -1e-12).sum()}/{(np.abs(gain) <= 1e-12).sum()}")
    return G, rel, lo, hi, r2.mean()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = []
    dom_p = find(a.data, ["S01/DominicaCodas.csv", "DominicaCodas.csv"])
    pac_p = find(a.data, ["S02/pacific_coda_data.csv", "pacific_coda_data.csv"])
    for tag, p in (("dom", dom_p), ("pac", pac_p)):
        h = sha(p)
        out.append(f"sha256 {os.path.basename(p)} {'OK' if h == SHA[tag] else 'MISMATCH ' + h}")
        if h != SHA[tag]:
            sys.exit("\n".join(out))
    dom = load_dom(dom_p, out)
    pac = load_pac(pac_p, out, cap=10)
    dev = [c for c in dom if c["year"] in (2005, 2007, 2008, 2009)]
    h1 = [c for c in dom if c["year"] in (2010, 2011, 2012)]
    h3 = [c for c in dom if c["year"] in (2014, 2015, 2016)]
    out.append(f"dev codas {len(dev)} dates {len(set(c['date'] for c in dev))}; "
               f"H1 {len(h1)} dates {len(set(c['date'] for c in h1))}; "
               f"H2 {len(pac)} dates {len(set(c['date'] for c in pac))}; "
               f"H3 {len(h3)} dates {len(set(c['date'] for c in h3))}")
    M = Model(dev, K_DEFAULT, LAM_DEFAULT)
    out.append(f"dev opportunities {len(M.opp)}, ends {int(M.opp[:,2].sum())}")
    out.append(f"weights R2 {np.round(M.w_r2, 4).tolist()}")
    out.append(f"weights T  {np.round(M.w_t, 4).tolist()}")
    out.append("")
    out.append("PRIMARY (K=50, ridge 1, date clusters, 9,999 bootstraps, seed 20261226)")
    res = {}
    for name, cs in (("H1 Dominica 2010-2012", h1), ("H2 Pacific n<=10", pac)):
        opp, L = M.score(cs)
        res[name] = summarize(name, cs, opp, L, out)
    passes = all(G > 0 and rel >= 0.01 and lo > 0 for G, rel, lo, hi, _ in res.values())
    rival = all(G <= 0 or hi < 0.01 * r2 for G, rel, lo, hi, r2 in res.values())
    verdict = "PASS" if passes else ("RIVAL EXPLAINS" if rival else "INCONCLUSIVE")
    out.append(f"VERDICT: {verdict}")
    out.append("")
    out.append("SENSITIVITIES (not deciding)")
    opp1, L1 = M.score(h1)
    summarize("H1 Dominica 2010-2012", h1, opp1, L1, out, cluster="unit")
    opp2, L2 = M.score(pac)
    summarize("H2 Pacific n<=10", pac, opp2, L2, out, cluster="year")
    opp3, L3 = M.score(h3)
    summarize("H3 Dominica 2014-2016", h3, opp3, L3, out)
    pac_all = load_pac(pac_p, out, cap=0)
    oppa, La = M.score(pac_all)
    summarize("H2 Pacific no cap", pac_all, oppa, La, out)
    for K, lam in ((20, 1.0), (100, 1.0), (50, 0.1), (50, 10.0)):
        Ms = Model(dev, K, lam)
        for name, cs in (("H1", h1), ("H2", pac)):
            opp, L = Ms.score(cs)
            summarize(f"{name} K={K} ridge={lam}", cs, opp, L, out, boot=True, detail=False)
    with open(a.out, "w") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
