"""POST HOC AFTER REVIEW (2026-12-26). Earlier outputs are kept unchanged.

Uses only the separately written recount code (head_tail_check.py), not the
main scorer. Adds:
  1. the extended recount the review asked for: E and E/3 per split, the
     date-bootstrap bound (own resampler), the planted clause of the verdict
     (own plants), the size-matched sensitivity (reads the IPI columns), the
     duplicate-view count and the share of one tag-day;
  2. E without sw061b on 2015-03-02;
  3. an upper bound on how many non-wearer 1+1+3 calls could have lost a last
     click that the post hoc rule would see (exact Poisson, one-sided 95%).

  python3 -I experiments/head_tail_review.py --s19a S19A.csv --out experiments/head-tail/review.txt
"""
import argparse
import csv
import math
import os
import sys

import numpy as np
from scipy.stats import chi2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import head_tail_check as hc  # noqa: E402


def rows_full(path):
    out = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["Focal"] not in ("0.0", "1.0", "0", "1"):
                continue
            n = int(float(r["nClicks"]))
            if n not in (4, 5):
                continue
            try:
                g = [float(r["ICI%d" % i]) for i in range(1, n)]
            except ValueError:
                continue
            if any(not (v > 0) for v in g):
                continue
            ip = []
            for i in range(1, 41):
                try:
                    v = float(r["IPI%d" % i])
                except (ValueError, KeyError):
                    continue
                if v > 0 and math.isfinite(v):
                    ip.append(v)
            out.append(dict(day=hc.iso(r["Date"]), tag=r["Tag"], role="w" if float(r["Focal"]) == 1 else "o",
                            g=g, is5=(n == 5 and r["guy_coda_type"] == "1+1+3"),
                            ipi=sum(ip) / len(ip) if ip else math.nan))
    return out


def as_tuples(rows):
    return [(r["day"], r["role"], r["g"], r["is5"]) for r in rows]


def per_day(rows, tau, rule):
    tem = {}
    for day in {r[0] for r in rows}:
        f = [r[2] for r in rows if r[0] == day and r[3]]
        if len(f) >= 5:
            tem[day] = hc.med(f)
    out = {}
    for day, role, g, is5 in rows:
        if day not in tem:
            continue
        c = out.setdefault(day, {})
        if is5:
            c[(role, "N5")] = c.get((role, "N5"), 0) + 1
        if len(g) == 3:
            c[(role, "n4")] = c.get((role, "n4"), 0) + 1
            k = hc.planned(g, tem[day], tau) if rule == "p" else hc.posthoc(g, tem[day])
            c[(role, k)] = c.get((role, k), 0) + 1
    return out


def pooled(per, days):
    tot = {}
    for d in days:
        for k, v in per.get(d, {}).items():
            tot[k] = tot.get(k, 0) + v
    r = lambda role, k: tot.get((role, k), 0) / tot[(role, "N5")] if tot.get((role, "N5")) else float("nan")
    return (r("o", "H") - r("w", "H")) - (r("o", "L") - r("w", "L")), r("o", "n4") - r("w", "n4"), tot


def boot(per, days, draws, rng):
    ds = []
    for _ in range(draws):
        smp = list(rng.choice(days, size=len(days), replace=True))
        tot = {}
        for d in smp:
            for k, v in per.get(d, {}).items():
                tot[k] = tot.get(k, 0) + v
        if tot.get(("o", "N5")) and tot.get(("w", "N5")):
            r = lambda role, k: tot.get((role, k), 0) / tot[(role, "N5")]
            ds.append((r("o", "H") - r("w", "H")) - (r("o", "L") - r("w", "L")))
    return float(np.percentile(ds, 2.5)), float(np.percentile(ds, 97.5))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--s19a", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    full = rows_full(a.s19a)
    rows = as_tuples(full)
    days = sorted({r[0] for r in rows})
    _, _, _, tem = hc.count(rows, 1.0, days, "p")
    tau = hc.pct95([hc.dev(g, tem[d]) for d, _, g, is5 in rows if is5 and d in hc.DEV and d in tem])
    L = ["# head_tail_review.py output (POST HOC AFTER REVIEW, separate code)", "tau %.4f" % tau]
    rng = np.random.default_rng(7)

    # 1. recount of E, bound and verdict clauses
    per = per_day(rows, tau, "p")
    later = [d for d in days if d not in hc.DEV]
    for name, ds in (("all dates", days), ("later dates", later), ("development dates", [d for d in days if d in hc.DEV])):
        delta, E, tot = pooled(per, ds)
        lo, hi = boot(per, ds, 2000, rng)
        L.append("%s: Delta %+.4f [%+.4f, %+.4f]  E %+.4f  E/3 %+.4f  upper<E/3 %s  point<E/3 %s" %
                 (name, delta, lo, hi, E, E / 3, hi < E / 3, delta < E / 3))
    d_all, E_all, tot_all = pooled(per, days)
    K = round(E_all / 3 * tot_all[("o", "N5")])
    met, rec = 0, []
    src = [list(r) for r in rows]
    idx = [i for i, r in enumerate(src) if r[1] == "o" and r[3]]
    for b in range(50):
        pick = set(rng.choice(idx, size=K, replace=False).tolist())
        pr = [(r[0], r[1], r[2][:3], False) if i in pick else tuple(r) for i, r in enumerate(src)]
        pp = per_day(pr, tau, "p")
        dl, E2, _ = pooled(pp, days)
        lo, hi = boot(pp, days, 200, rng)
        met += hi < E2 / 3
        _, _, _, tp = hc.count(pr, tau, days, "p")
        rec += [hc.planned(pr[i][2], tp[pr[i][0]], tau) == "H" for i in pick if pr[i][0] in tp]
    L.append("own plants (50 x %d lost last clicks): share classed H %.3f; plants still 'ruled out' %d/50" %
             (K, sum(rec) / len(rec), met))

    # size-matched sensitivity
    rng_ipi = {}
    for r in full:
        if r["role"] == "w" and not math.isnan(r["ipi"]):
            lo_, hi_ = rng_ipi.get(r["tag"], (math.inf, -math.inf))
            rng_ipi[r["tag"]] = (min(lo_, r["ipi"]), max(hi_, r["ipi"]))
    keep = [r for r in full if r["role"] == "w" or (r["tag"] in rng_ipi and not math.isnan(r["ipi"])
                                                   and rng_ipi[r["tag"]][0] <= r["ipi"] <= rng_ipi[r["tag"]][1])]
    ps = per_day(as_tuples(keep), tau, "p")
    dS, ES, _ = pooled(ps, days)
    lo, hi = boot(ps, days, 2000, rng)
    L.append("size-matched: keeps %d of %d non-wearer rows; Delta %+.4f [%+.4f, %+.4f]; E %+.4f" %
             (sum(r["role"] == "o" for r in keep), sum(r["role"] == "o" for r in full), dS, lo, hi, ES))

    # duplicates and the tag-day
    four = [r for r in full if len(r["g"]) == 3]
    dup = sum(any(q["day"] == r["day"] and q["tag"] != r["tag"] and
                  max(abs(x - y) for x, y in zip(q["g"], r["g"])) <= 0.002 for q in four) for r in four)
    L.append("4-click rows matching a 4-click row on another tag of the day within 2 ms: %d of %d" % (dup, len(four)))
    td = sum(1 for r in four if r["role"] == "o" and r["tag"] == "sw061b" and r["day"] == "2015-03-02")
    L.append("non-wearer 4-click rows on sw061b 2015-03-02: %d of %d" % (td, sum(r["role"] == "o" for r in four)))

    # 2. E without the tag-day
    rest = as_tuples([r for r in full if not (r["tag"] == "sw061b" and r["day"] == "2015-03-02")])
    pr_ = per_day(rest, tau, "p")
    _, E_rest, tot_r = pooled(pr_, days)
    L.append("without sw061b 2015-03-02: non-wearer 4-click %d per %d 1+1+3, wearer %d per %d; E %+.4f" %
             (tot_r.get(("o", "n4"), 0), tot_r[("o", "N5")], tot_r.get(("w", "n4"), 0), tot_r[("w", "N5")], E_rest))

    # 3. bound on lost last clicks under the post hoc rule
    pq = per_day(rows, tau, "q")
    _, _, tq = pooled(pq, days)
    k = tq.get(("o", "H"), 0)
    up = chi2.ppf(0.95, 2 * (k + 1)) / 2
    recall = 0.580  # post hoc rule, posthoc.txt line 17 (planted, no added timing noise)
    L.append("post hoc rule: non-wearer H = %d; one-sided 95%% Poisson upper bound %.2f; / recall %.3f = %.1f calls, "
             "%.2f%% of %d non-wearer 1+1+3 (an optimistic recall makes this bound too low)" %
             (k, up, recall, up / recall, 100 * up / recall / tq[("o", "N5")], tq[("o", "N5")]))
    open(a.out, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
