"""Addendum (addendum-plan.md): Pacific-built template and R2, frozen on S02, scored once on S03 2023.

Usage: python3 -I experiments/shape-template/addendum.py <data-dir> --out <file>
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as S  # noqa: E402

S03_SHA = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"


def load_s03(path, out):
    d = pd.read_csv(path, low_memory=False)
    cols = [c for c in d.columns if c.startswith("ICI")]
    ici = d[cols].apply(pd.to_numeric, errors="coerce").to_numpy(float)
    codas, reason = [], {"n<3 or n>10": 0, "gap pattern": 0}
    for i in range(len(d)):
        fin = np.isfinite(ici[i])
        n = int(fin.sum()) + 1
        if n < 3 or n > 10:
            reason["n<3 or n>10"] += 1
            continue
        g = ici[i, : n - 1]
        if not (fin[: n - 1].all() and not fin[n - 1:].any() and (g > 0).all()):
            reason["gap pattern"] += 1
            continue
        codas.append({"row": i + 2, "gaps": g.copy(), "n": n, "date": str(d["date"].iat[i]),
                      "year": "2023", "unit": str(d["date"].iat[i])})
    out.append(f"S03 rows {len(d)}; dropped {reason}; kept {len(codas)}")
    return codas


def knn(pool, codas, opp, K, exclude_same_year):
    pt = np.zeros(len(opp))
    pyears = np.array([c["year"] for c in pool])
    for k in range(3, 10):
        pidx = np.array([j for j, c in enumerate(pool) if c["n"] >= k])
        P = np.log(np.array([pool[j]["gaps"][: k - 1] for j in pidx]))
        pend = np.array([pool[j]["n"] == k for j in pidx], float)
        pyr = pyears[pidx]
        p2 = (P ** 2).sum(1)
        idx = np.where(opp[:, 1] == k)[0]
        for s in range(0, len(idx), 300):
            rr = idx[s: s + 300]
            Q = np.log(np.array([codas[opp[r, 0]]["gaps"][: k - 1] for r in rr]))
            D = (Q ** 2).sum(1)[:, None] + p2[None, :] - 2 * Q @ P.T
            if exclude_same_year:
                qy = np.array([codas[opp[r, 0]]["year"] for r in rr])
                D[qy[:, None] == pyr[None, :]] = np.inf
            order = np.argsort(D, axis=1, kind="stable")[:, :K]
            pt[rr] = (pend[order].sum(1) + 0.5) / (K + 1)
    return pt


def run(dev, test, K, lam, out, label, detail):
    opp = S.opportunities(dev)
    y = opp[:, 2].astype(float)
    X = S.r2_features(dev, opp)
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1
    Xs = (X - mu) / sd
    lt = np.log((p := knn(dev, dev, opp, K, True)) / (1 - p))[:, None]
    tm, ts = lt.mean(), lt.std()
    wR = S.fit_logit(Xs, y, lam)
    wT = S.fit_logit(np.hstack([Xs, (lt - tm) / ts]), y, lam)
    o2 = S.opportunities(test)
    Z = (S.r2_features(test, o2) - mu) / sd
    q = knn(dev, test, o2, K, False)
    T = (np.log(q / (1 - q))[:, None] - tm) / ts
    nc = len(test)
    L = {"R2": S.coda_loss(S.predict(wR, Z), o2, nc),
         "T": S.coda_loss(S.predict(wT, np.hstack([Z, T])), o2, nc),
         "Tonly": S.coda_loss(S.predict(S.fit_logit((lt - tm) / ts, y, lam), T), o2, nc),
         "C": S.coda_loss(S.predict(wR, Z), o2, nc)}  # C not used in the addendum
    return S.summarize(label, test, o2, L, out, detail=detail)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = []
    pac_p = S.find(a.data, ["S02/pacific_coda_data.csv", "pacific_coda_data.csv"])
    s03_p = S.find(a.data, ["S03/codasp.galapagos.20260423.csv"])
    for p, want in ((pac_p, S.SHA["pac"]), (s03_p, S03_SHA)):
        h = S.sha(p)
        out.append(f"sha256 {os.path.basename(p)} {'OK' if h == want else 'MISMATCH ' + h}")
        if h != want:
            sys.exit("\n".join(out))
    pac = S.load_pac(pac_p, out, cap=10)
    s03 = load_s03(s03_p, out)
    out.append(f"S03 dates {len(set(c['date'] for c in s03))}")
    out.append("ADDENDUM (K=50, ridge 1, date clusters; column 'C' is a placeholder equal to R2)")
    G, rel, lo, hi, r2 = run(pac, s03, 50, 1.0, out, "S03 Galapagos 2023", True)
    if G > 0 and rel >= 0.01 and lo > 0:
        v = "PASS"
    elif G <= 0 or hi < 0.01 * r2:
        v = "RIVAL EXPLAINS"
    else:
        v = "INCONCLUSIVE"
    out.append(f"ADDENDUM VERDICT: {v}")
    out.append("Sensitivities (not deciding)")
    for K in (20, 100):
        run(pac, s03, K, 1.0, out, f"S03 K={K}", False)
    with open(a.out, "w") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
