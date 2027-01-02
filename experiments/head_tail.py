"""T03 head or tail: are non-wearer 4-click calls 1+1+3 calls missing their last click?

Plan: experiments/head-tail/plan.md (committed before scoring).
Usage:
  python3 -I experiments/head_tail.py --s19a S19A.csv --may-dir S04_DIR \
      --hashes experiments/inputs.sha256 --out experiments/head-tail/results.txt
"""
import argparse
import hashlib
import math
import os
import random
import re

import numpy as np
import pandas as pd
import xlrd

DEV = {"2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02",
       "2015-03-19", "2015-03-26", "2015-03-31"}
MONTH = {"מרץ": "03", "מאי": "05"}
CANDS = ("H", "L", "I2", "I3", "I4")
BAD = []  # 4/5-click rows with a missing or non-positive gap (coding note 2026-12-26)


def parse_date(s):
    d, m, y = str(s).split("-")
    m = MONTH.get(m, m)
    return f"{y}-{int(m):02d}-{int(d):02d}"


def load_s19a(path):
    d = pd.read_csv(path)
    d = d[d.Focal.isin([0, 1])].copy()
    d["date"] = d.Date.map(parse_date)
    d["role"] = np.where(d.Focal == 1, "wearer", "other")
    ipi = d[[f"IPI{i}" for i in range(1, 41)]].apply(pd.to_numeric, errors="coerce")
    ipi = ipi.where((ipi > 0) & np.isfinite(ipi))
    d["ipi"] = ipi.mean(axis=1)
    rows = []
    for r in d.itertuples(index=False):
        n = int(r.nClicks)
        if n not in (4, 5):
            continue
        g = tuple(float(getattr(r, f"ICI{i}")) for i in range(1, n))
        if not all(math.isfinite(x) and x > 0 for x in g):
            BAD.append((r.Tag, n))
            continue
        rows.append(dict(date=r.date, tag=r.Tag, role=r.role, n=n, gaps=g,
                         is113=(n == 5 and r.guy_coda_type == "1+1+3"),
                         label=r.guy_coda_type, ipi=r.ipi))
    return rows, d


def is113_shape(g):
    return min(g[0], g[1]) > 1.5 * max(g[2], g[3])


def load_may(dirpath, hashes):
    want = {}
    for line in open(hashes):
        h, name = line.split()
        if name.startswith("S04/"):
            want[name[4:]] = h
    rows, files = [], []
    for name in sorted(want):
        p = os.path.join(dirpath, name)
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        if h != want[name]:
            raise SystemExit(f"checksum mismatch {name}")
        files.append(name)
        s = xlrd.open_workbook(p).sheet_by_index(0)
        tag = name.split("_")[0]
        date = "2018-05-20" if tag.startswith("sw140") else "2018-05-23"
        for i in range(1, s.nrows):
            v = s.row_values(i)
            if v[1] == "" or v[0] == "":
                continue
            n = int(v[0])
            toa = [float(x) for x in v[4:] if x != ""]
            if len(toa) != n or n not in (4, 5):
                continue
            g = tuple(float(x) for x in np.diff(toa))
            if not all(math.isfinite(x) and x > 0 for x in g):
                BAD.append((tag, n))
                continue
            rows.append(dict(date=date, tag=tag, role="wearer" if int(v[1]) == 1 else "other",
                             n=n, gaps=g, is113=(n == 5 and is113_shape(g)),
                             label=None, ipi=float(v[3]) if v[3] != "" else math.nan,
                             level=float(v[2]) if v[2] != "" else math.nan, file=name))
    return rows, files


def templates(rows, key="date", minimum=5):
    out = {}
    groups = {}
    for r in rows:
        if r["is113"]:
            groups.setdefault(r[key], []).append(r["gaps"])
    for k, gs in groups.items():
        if len(gs) >= minimum:
            out[k] = tuple(np.median(np.array(gs), axis=0))
    return out


def dist(x, c):
    return max(abs(math.log(a / b)) for a, b in zip(x, c))


def candidates(T):
    t1, t2, t3, t4 = T
    return {"H": (t1, t2, t3), "L": (t2, t3, t4), "I2": (t1 + t2, t3, t4),
            "I3": (t1, t2 + t3, t4), "I4": (t1, t2, t3 + t4)}


def classify(g, T, tau):
    if min(g) <= 0:
        return "unmatched"
    ds = {k: dist(g, c) for k, c in candidates(T).items()}
    hit = [k for k, v in ds.items() if v <= tau]
    if len(hit) == 0:
        return "unmatched"
    if len(hit) > 1:
        return "ambiguous"
    return "I" if hit[0].startswith("I") else hit[0]


def tally(rows, tau, key="date"):
    """Per-date counts: dict date -> {role -> Counter}."""
    T = templates(rows, key)
    per = {}
    skipped = set()
    for r in rows:
        if r[key] not in T:
            skipped.add(r[key])
            continue
        c = per.setdefault(r["date"], {"wearer": {}, "other": {}})[r["role"]]
        if r["n"] == 5 and r["is113"]:
            c["N5"] = c.get("N5", 0) + 1
        if r["n"] == 4:
            c["n4"] = c.get("n4", 0) + 1
            k = classify(r["gaps"], T[r[key]], tau)
            c[k] = c.get(k, 0) + 1
    return per, skipped


def stats(per, dates):
    s = {role: {} for role in ("wearer", "other")}
    for d in dates:
        for role in s:
            for k, v in per.get(d, {}).get(role, {}).items():
                s[role][k] = s[role].get(k, 0) + v
    out = {}
    for role in s:
        n5 = s[role].get("N5", 0)
        out[role] = dict(s[role])
        for k in ("H", "L", "I", "n4"):
            out[role]["r_" + k] = s[role].get(k, 0) / n5 if n5 else math.nan
    w, o = out["wearer"], out["other"]
    out["delta"] = (o["r_H"] - w["r_H"]) - (o["r_L"] - w["r_L"])
    out["E"] = o["r_n4"] - w["r_n4"]
    out["exH"] = o["r_H"] - w["r_H"]
    out["exL"] = o["r_L"] - w["r_L"]
    return out


def boot(per, dates, draws, seed):
    rng = random.Random(seed)
    dates = sorted(dates)
    ds, es = [], []
    for _ in range(draws):
        smp = [rng.choice(dates) for _ in dates]
        # duplicates allowed: count a date as many times as drawn
        s = stats_multi(per, smp)
        if not math.isnan(s["delta"]):
            ds.append(s["delta"])
            es.append(s["E"])
    q = lambda a, p: float(np.percentile(a, p))
    return (q(ds, 2.5), q(ds, 97.5)), (q(es, 2.5), q(es, 97.5))


def stats_multi(per, smp):
    merged = {}
    for i, d in enumerate(smp):
        merged[(d, i)] = per.get(d, {})
    return stats(merged, list(merged))


def fmt(x):
    return f"{x:+.4f}" if isinstance(x, float) else str(x)


def report_split(lines, name, per, dates, draws, seed):
    s = stats(per, dates)
    (dl, dh), (el, eh) = boot(per, dates, draws, seed)
    lines.append(f"## {name}: dates {len(dates)}")
    for role in ("wearer", "other"):
        r = s[role]
        lines.append(f"  {role:6s} N5={r.get('N5', 0)} n4={r.get('n4', 0)} H={r.get('H', 0)} "
                     f"L={r.get('L', 0)} I={r.get('I', 0)} ambiguous={r.get('ambiguous', 0)} "
                     f"unmatched={r.get('unmatched', 0)} r_H={r['r_H']:.4f} r_L={r['r_L']:.4f} "
                     f"r_I={r['r_I']:.4f} r_4={r['r_n4']:.4f}")
    lines.append(f"  excess H {fmt(s['exH'])}  excess L {fmt(s['exL'])}  "
                 f"Delta {fmt(s['delta'])} [{dl:+.4f}, {dh:+.4f}]  "
                 f"E {fmt(s['E'])} [{el:+.4f}, {eh:+.4f}]  E/3 {s['E'] / 3:+.4f}")
    return s, (dl, dh)


def plant(rows, k, which, rng):
    idx = [i for i, r in enumerate(rows) if r["role"] == "other" and r["n"] == 5 and r["is113"]]
    pick = set(rng.sample(idx, k))
    out = []
    for i, r in enumerate(rows):
        if i in pick:
            r = dict(r)
            r["gaps"] = r["gaps"][:3] if which == "last" else r["gaps"][1:]
            r["n"], r["is113"], r["planted"] = 4, False, True
        out.append(r)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--s19a", required=True)
    ap.add_argument("--may-dir", required=True)
    ap.add_argument("--hashes", default="experiments/inputs.sha256")
    ap.add_argument("--out", required=True)
    ap.add_argument("--plants", type=int, default=200)
    a = ap.parse_args()

    h = hashlib.sha256(open(a.s19a, "rb").read()).hexdigest()
    lines = [f"# head_tail.py output", f"S19A sha256 {h}"]
    if h != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
        raise SystemExit("S19A checksum mismatch")
    rows, d = load_s19a(a.s19a)
    alld = sorted({r["date"] for r in rows})
    later = [x for x in alld if x not in DEV]
    dev = [x for x in alld if x in DEV]
    lines.append(f"S19A rows with Focal 0/1: {len(d)}; 4- or 5-click rows used: {len(rows)}; "
                 f"left out for a missing or non-positive gap: {len(BAD)} {sorted(set(BAD))}")
    lines.append(f"dates: dev {dev}; later {later}")

    # label vs shape definition (for May)
    five = [r for r in rows if r["n"] == 5]
    agree = sum(r["is113"] == is113_shape(r["gaps"]) for r in five)
    lines.append(f"shape rule vs guy_coda_type 1+1+3 on S19A 5-click rows: agree {agree}/{len(five)}; "
                 f"labelled {sum(r['is113'] for r in five)}, shape {sum(is113_shape(r['gaps']) for r in five)}")

    # tolerance from dev dates only
    T = templates(rows)
    ms = [dist(r["gaps"], T[r["date"]]) for r in rows
          if r["is113"] and r["date"] in DEV and r["date"] in T]
    tau = float(np.percentile(ms, 95))
    lines.append(f"tau (95th pct of dev 1+1+3 deviations, n={len(ms)}) = {tau:.4f}")
    for dte in alld:
        if dte in T:
            lines.append(f"  template {dte}: " + ", ".join(f"{x * 1000:.1f}" for x in T[dte]) + " ms")

    per, skipped = tally(rows, tau)
    lines.append(f"dates without a template: {sorted(skipped)}")
    lines.append("")
    lines.append("# Per-date counts (role: N5 n4 H L I ambiguous unmatched)")
    for dte in alld:
        p = per.get(dte, {})
        lines.append(f"  {dte} " + " | ".join(
            f"{role}: {p.get(role, {}).get('N5', 0)} {p.get(role, {}).get('n4', 0)} "
            f"{p.get(role, {}).get('H', 0)} {p.get(role, {}).get('L', 0)} {p.get(role, {}).get('I', 0)} "
            f"{p.get(role, {}).get('ambiguous', 0)} {p.get(role, {}).get('unmatched', 0)}"
            for role in ("wearer", "other")))
    lines.append("")
    s_all, (dl, dh) = report_split(lines, "PRIMARY S19A all dates", per, alld, 2000, 20261226)
    s_lat, _ = report_split(lines, "S19A later dates", per, later, 2000, 20261226)
    s_dev, _ = report_split(lines, "S19A development dates", per, dev, 2000, 20261226)
    loo = [stats(per, [x for x in alld if x != y])["delta"] for y in alld]
    lines.append(f"  leave-one-date-out Delta range {min(loo):+.4f} to {max(loo):+.4f}")

    # planted check
    E = s_all["E"]
    n5o = s_all["other"]["N5"]
    K = round(E / 3 * n5o)
    rng = random.Random(20261227)
    met, recH, recL = 0, [], []
    for b in range(a.plants):
        pr = plant(rows, K, "last", rng)
        pp, _ = tally(pr, tau)
        sp = stats(pp, alld)
        (pl, ph), _ = boot(pp, alld, 200, 1000 + b)
        if ph < sp["E"] / 3:
            met += 1
        Tp = templates(pr)
        recH.append(np.mean([classify(r["gaps"], Tp[r["date"]], tau) == "H"
                             for r in pr if r.get("planted") and r["date"] in Tp]))
    for b in range(min(a.plants, 50)):
        pr = plant(rows, K, "first", rng)
        Tp = templates(pr)
        recL.append(np.mean([classify(r["gaps"], Tp[r["date"]], tau) == "L"
                             for r in pr if r.get("planted") and r["date"] in Tp]))
    lines.append("")
    lines.append(f"# Planted check: K={K} last clicks deleted per plant, {a.plants} plants")
    lines.append(f"  planted rows assigned to H: mean {np.mean(recH):.3f}")
    lines.append(f"  plants still meeting 'ruled out' (upper bound < E/3): {met}/{a.plants}")
    lines.append(f"  first-click plants assigned to L: mean {np.mean(recL):.3f} ({len(recL)} plants)")

    # verdict
    planted_ok = met <= 0.2 * a.plants
    if dl > 0:
        verdict = "RIVAL SUPPORTED"
    elif dh < E / 3 and s_lat["delta"] < s_lat["E"] / 3 and planted_ok:
        verdict = "RIVAL RULED OUT HERE"
    else:
        verdict = "INCONCLUSIVE"
    lines.append("")
    lines.append(f"VERDICT (plan): {verdict}  [Delta upper {dh:+.4f} vs E/3 {E / 3:+.4f}; "
                 f"later Delta {s_lat['delta']:+.4f} vs E_later/3 {s_lat['E'] / 3:+.4f}; "
                 f"planted ok {planted_ok}]")

    # sensitivities
    lines.append("")
    lines.append("# Sensitivities (not verdict)")
    pt, _ = tally(rows, tau, key="tag")
    report_split(lines, "S1 per-tag templates", pt, alld, 2000, 20261226)
    rng_ipi = {}
    for r in rows:
        if r["role"] == "wearer" and not math.isnan(r["ipi"]):
            lo, hi = rng_ipi.get(r["tag"], (math.inf, -math.inf))
            rng_ipi[r["tag"]] = (min(lo, r["ipi"]), max(hi, r["ipi"]))
    sm = [r for r in rows if r["role"] == "wearer" or (
        r["tag"] in rng_ipi and not math.isnan(r["ipi"])
        and rng_ipi[r["tag"]][0] <= r["ipi"] <= rng_ipi[r["tag"]][1])]
    lines.append(f"  S2 keeps {sum(r['role'] == 'other' for r in sm)} of "
                 f"{sum(r['role'] == 'other' for r in rows)} non-wearer 4/5-click rows")
    ps, _ = tally(sm, tau)
    report_split(lines, "S2 size-matched non-wearers", ps, alld, 2000, 20261226)
    first_tag = {}
    for r in rows:
        first_tag[r["date"]] = min(first_tag.get(r["date"], r["tag"]), r["tag"])
    ot = [r for r in rows if r["tag"] == first_tag[r["date"]]]
    po, _ = tally(ot, tau)
    report_split(lines, "S3 one tag per date " + str(sorted(set(first_tag.values()))), po, alld, 2000, 20261226)
    dup = 0
    four = [r for r in rows if r["n"] == 4]
    for i, r in enumerate(four):
        if any(q["date"] == r["date"] and q["tag"] != r["tag"]
               and max(abs(x - y) for x, y in zip(q["gaps"], r["gaps"])) <= 0.002
               for q in four):
            dup += 1
    lines.append(f"  S4 4-click rows matching a 4-click row on another tag of the same date (2 ms): {dup} of {len(four)}")

    # May 2018
    may, files = load_may(a.may_dir, a.hashes)
    lines.append("")
    lines.append(f"# May 2018 (S04), {len(files)} checksummed sheets, {len(may)} 4/5-click rows with a role")
    pm, sk = tally(may, tau)
    lines.append(f"  dates without a template: {sorted(sk)}")
    mdates = sorted(pm)
    sm_, _ = report_split(lines, "May 2018", pm, mdates, 2000, 20261226)
    nHL = sm_["other"].get("H", 0) + sm_["other"].get("L", 0)
    if nHL < 10:
        lines.append(f"  May: {nHL} non-wearer rows assigned to H or L (<10): no information")
    else:
        lines.append(f"  May: {nHL} non-wearer rows assigned to H or L; contradicts 'ruled out': "
                     f"{sm_['delta'] >= sm_['E'] / 3}")
    Tm = templates(may)
    for role in ("wearer", "other"):
        lvH = [r["level"] for r in may if r["role"] == role and r["n"] == 4 and r["date"] in Tm
               and classify(r["gaps"], Tm[r["date"]], tau) == "H"]
        lv5 = [r["level"] for r in may if r["role"] == role and r["is113"]]
        lines.append(f"  S5 May {role}: median Intensity H-assigned 4-click {np.nanmedian(lvH) if lvH else math.nan:.3f} "
                     f"(n={len(lvH)}) vs 5-click 1+1+3 {np.nanmedian(lv5) if lv5 else math.nan:.3f} (n={len(lv5)})")

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
