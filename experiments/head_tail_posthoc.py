"""POST HOC (after the planned run printed INCONCLUSIVE). Not part of the plan.

The planned tolerance (95th percentile of the max log deviation, 0.531) lets a
last-click loss match the merged-interior candidate I3 as well, so planted
last-click losses were called ambiguous. Here: nearest candidate with a margin,
its planted recall, and a look at what the non-wearer 4-click rows are.

  python3 -I experiments/head_tail_posthoc.py --s19a S19A.csv --may-dir S04_DIR \
      --out experiments/head-tail/posthoc.txt
"""
import argparse
import math
import os
import random
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import head_tail as ht  # noqa: E402

BEST, MARGIN = 0.25, 0.10  # chosen post hoc, before the counts below were printed


def nearest(g, T):
    ds = sorted((ht.dist(g, c), k) for k, c in ht.candidates(T).items())
    (d1, k1), (d2, _) = ds[0], ds[1]
    if d1 > BEST:
        return "unmatched"
    if d2 - d1 < MARGIN:
        return "ambiguous"
    return "I" if k1.startswith("I") else k1


def tally(rows):
    T = ht.templates(rows)
    s = {"wearer": Counter(), "other": Counter()}
    for r in rows:
        if r["date"] not in T:
            continue
        c = s[r["role"]]
        if r["n"] == 5 and r["is113"]:
            c["N5"] += 1
        if r["n"] == 4:
            c["n4"] += 1
            c[nearest(r["gaps"], T[r["date"]])] += 1
    return s, T


def line(name, s):
    out = [f"## {name}"]
    for role in ("wearer", "other"):
        c = s[role]
        n5 = c["N5"] or math.nan
        out.append(f"  {role:6s} N5={c['N5']} n4={c['n4']} H={c['H']} L={c['L']} I={c['I']} "
                   f"ambiguous={c['ambiguous']} unmatched={c['unmatched']} "
                   f"r_H={c['H'] / n5:.4f} r_L={c['L'] / n5:.4f}")
    w, o = s["wearer"], s["other"]
    d = (o["H"] / o["N5"] - w["H"] / w["N5"]) - (o["L"] / o["N5"] - w["L"] / w["N5"])
    out.append(f"  Delta {d:+.4f}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--s19a", required=True)
    ap.add_argument("--may-dir", required=True)
    ap.add_argument("--hashes", default="experiments/inputs.sha256")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows, d = ht.load_s19a(a.s19a)
    L = ["# head_tail_posthoc.py output (POST HOC)",
         f"nearest candidate, best distance <= {BEST}, runner-up at least {MARGIN} farther"]
    s, T = tally(rows)
    L += line("S19A all dates", s)
    days = sorted({r["date"] for r in rows})
    for day in days:
        sd, _ = tally([r for r in rows if r["date"] == day])
        if sd["other"]["n4"] or sd["wearer"]["n4"]:
            L.append(f"  {day}: wearer n4={sd['wearer']['n4']} H={sd['wearer']['H']} L={sd['wearer']['L']} "
                     f"I={sd['wearer']['I']} | other n4={sd['other']['n4']} H={sd['other']['H']} "
                     f"L={sd['other']['L']} I={sd['other']['I']} amb={sd['other']['ambiguous']} "
                     f"unm={sd['other']['unmatched']}")
    # planted recall under the post hoc rule
    rng = random.Random(20261228)
    for which, want in (("last", "H"), ("first", "L")):
        rec = []
        for _ in range(50):
            pr = ht.plant(rows, 61, which, rng)
            Tp = ht.templates(pr)
            rec += [nearest(r["gaps"], Tp[r["date"]]) for r in pr if r.get("planted") and r["date"] in Tp]
        c = Counter(rec)
        if which == "last":
            exp_h = 61 * c["H"] / len(rec)
            L.append(f"if 61 non-wearer 1+1+3 had lost the last click (a third of the excess, as planned), "
                     f"this rule would add about {exp_h:.1f} H rows; observed non-wearer H = {s['other']['H']}")
        L.append(f"planted {which}-click losses (50 x 61): " +
                 ", ".join(f"{k} {v / len(rec):.3f}" for k, v in sorted(c.items())) + f"; want {want}")
    # why the planned rule missed planted last-click losses
    Tall = ht.templates(rows)
    ms = [ht.dist(r["gaps"], Tall[r["date"]]) for r in rows
          if r["is113"] and r["date"] in ht.DEV and r["date"] in Tall]
    tau = float(np.percentile(ms, 95))
    rng = random.Random(20261229)
    cls, near = Counter(), Counter()
    tot = 0
    for _ in range(20):
        pr = ht.plant(rows, 61, "last", rng)
        Tp = ht.templates(pr)
        for r in pr:
            if r.get("planted") and r["date"] in Tp:
                tot += 1
                cls[ht.classify(r["gaps"], Tp[r["date"]], tau)] += 1
                near.update(k for k, c in ht.candidates(Tp[r["date"]]).items() if ht.dist(r["gaps"], c) <= tau)
    L.append(f"planned rule (tau {tau:.4f}) on planted last-click losses (20 x 61): classes " +
             ", ".join(f"{k} {v / tot:.3f}" for k, v in sorted(cls.items())) +
             "; share within tau of each candidate " + ", ".join(f"{k} {near[k] / tot:.3f}" for k in ht.CANDS))
    # what the 4-click rows are: authors' labels and median gaps by assigned class
    L.append("# authors' labels of 4-click rows by role and post hoc class")
    for role in ("wearer", "other"):
        for cls in ("H", "L", "I", "ambiguous", "unmatched"):
            sel = [r for r in rows if r["role"] == role and r["n"] == 4 and r["date"] in T
                   and nearest(r["gaps"], T[r["date"]]) == cls]
            if sel:
                g = np.median(np.array([r["gaps"] for r in sel]), axis=0) * 1000
                L.append(f"  {role} {cls}: n={len(sel)} labels {dict(Counter(r['label'] for r in sel).most_common(4))} "
                         f"median gaps {g[0]:.0f}, {g[1]:.0f}, {g[2]:.0f} ms")
    # 2015-03-02 template vs its non-wearer 4-click rows, by tag
    day = "2015-03-02"
    sel = [r for r in rows if r["date"] == day and r["n"] == 4]
    L.append(f"# {day}: 4-click rows by tag and role: {dict(Counter((r['tag'], r['role']) for r in sel))}")
    L.append(f"  template {', '.join(f'{x * 1000:.0f}' for x in T[day])} ms; candidates " + "; ".join(
        f"{k} " + ", ".join(f"{x * 1000:.0f}" for x in c) for k, c in ht.candidates(T[day]).items()) + " ms")
    # May under the post hoc rule
    may, _ = ht.load_may(a.may_dir, a.hashes)
    sm, _ = tally(may)
    L += line("May 2018", sm)
    with open(a.out, "w") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
