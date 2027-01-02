"""Independent recount for T03 head-tail (written separately from head_tail.py).

Recounts from the raw files: tau, per-role 1+1+3 opportunities, 4-click rows
and their planned classes (H, L, interior, ambiguous, none), Delta and E for
all S19A dates, later dates and May 2018, plus the post hoc nearest-candidate
H and L counts. Checks each against the main output files.

  python3 -I experiments/head_tail_check.py --s19a S19A.csv --may-dir S04_DIR \
      --main experiments/head-tail/results.txt --posthoc experiments/head-tail/posthoc.txt \
      --out experiments/head-tail/check.txt
"""
import argparse
import csv
import math
import os
import re
import statistics

import xlrd

DEV = ("2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31").split()


def iso(s):
    a, b, c = s.split("-")
    b = {"מרץ": "3", "מאי": "5"}.get(b, b)
    return "%s-%02d-%02d" % (c, int(b), int(a))


def pct95(v):
    v = sorted(v)
    k = (len(v) - 1) * 0.95
    f = math.floor(k)
    return v[f] + (v[min(f + 1, len(v) - 1)] - v[f]) * (k - f)


def med(cols):
    return [statistics.median(c) for c in zip(*cols)]


def dev(x, c):
    return max(abs(math.log(p) - math.log(q)) for p, q in zip(x, c))


def cands(t):
    return [("H", t[:3]), ("L", t[1:]), ("I", [t[0] + t[1], t[2], t[3]]),
            ("I", [t[0], t[1] + t[2], t[3]]), ("I", [t[0], t[1], t[2] + t[3]])]


def planned(x, t, tau):
    near = [k for k, c in cands(t) if dev(x, c) <= tau]
    return "none" if not near else ("amb" if len(near) > 1 else near[0])


def posthoc(x, t):
    ds = sorted((dev(x, c), k) for k, c in cands(t))
    if ds[0][0] > 0.25:
        return "none"
    return "amb" if ds[1][0] - ds[0][0] < 0.10 else ds[0][1]


def s19a(path):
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
            out.append((iso(r["Date"]), "w" if float(r["Focal"]) == 1 else "o", g,
                        n == 5 and r["guy_coda_type"] == "1+1+3"))
    return out


def may(d, hashes):
    names = [ln.split()[1][4:] for ln in open(hashes) if ln.split()[1].startswith("S04/")]
    out = []
    for nm in sorted(names):
        sh = xlrd.open_workbook(os.path.join(d, nm)).sheet_by_index(0)
        day = "2018-05-20" if nm.startswith("sw140") else "2018-05-23"
        for i in range(1, sh.nrows):
            v = sh.row_values(i)
            if v[0] == "" or v[1] == "":
                continue
            t = [x for x in v[4:] if x != ""]
            n = int(v[0])
            if n not in (4, 5) or len(t) != n:
                continue
            g = [b - a for a, b in zip(t, t[1:])]
            if any(not (x > 0) for x in g):
                continue
            out.append((day, "w" if int(v[1]) == 1 else "o", g,
                        n == 5 and min(g[0], g[1]) > 1.5 * max(g[2], g[3])))
    return out


def count(rows, tau, days, rule):
    tem = {}
    for day in {r[0] for r in rows}:
        f = [r[2] for r in rows if r[0] == day and r[3]]
        if len(f) >= 5:
            tem[day] = med(f)
    c = {}
    for day, role, g, is5 in rows:
        if day not in days or day not in tem:
            continue
        if is5:
            c[(role, "N5")] = c.get((role, "N5"), 0) + 1
        if len(g) == 3:
            c[(role, "n4")] = c.get((role, "n4"), 0) + 1
            k = planned(g, tem[day], tau) if rule == "p" else posthoc(g, tem[day])
            c[(role, k)] = c.get((role, k), 0) + 1
    r = lambda role, k: c.get((role, k), 0) / c[(role, "N5")]
    delta = (r("o", "H") - r("w", "H")) - (r("o", "L") - r("w", "L"))
    E = r("o", "n4") - r("w", "n4")
    return c, delta, E, tem


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--s19a", required=True)
    ap.add_argument("--may-dir", required=True)
    ap.add_argument("--hashes", default="experiments/inputs.sha256")
    ap.add_argument("--main", required=True)
    ap.add_argument("--posthoc", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = s19a(a.s19a)
    days = sorted({r[0] for r in rows})
    _, _, _, tem = count(rows, 1.0, days, "p")
    tau = pct95([dev(g, tem[d]) for d, _, g, is5 in rows if is5 and d in DEV and d in tem])
    main_txt = open(a.main, encoding="utf-8").read()
    ph_txt = open(a.posthoc, encoding="utf-8").read()
    L = ["# head_tail_check.py output", "tau %.4f  in main: %s" % (tau, ("= %.4f" % tau) in main_txt)]
    ok = ("= %.4f" % tau) in main_txt
    for name, ds, txt, rule in (("PRIMARY S19A all dates", days, main_txt, "p"),
                                ("S19A later dates", [d for d in days if d not in DEV], main_txt, "p"),
                                ("May 2018", ["2018-05-20", "2018-05-23"], main_txt, "p"),
                                ("S19A all dates", days, ph_txt, "q"),
                                ("May 2018", ["2018-05-20", "2018-05-23"], ph_txt, "q")):
        src = rows if not name.startswith("May") else may(a.may_dir, a.hashes)
        c, delta, E, _ = count(src, tau, ds, rule)
        for role, lab in (("w", "wearer"), ("o", "other ")):
            got = "%s N5=%d n4=%d H=%d L=%d I=%d" % (lab, c.get((role, "N5"), 0), c.get((role, "n4"), 0),
                                                       c.get((role, "H"), 0), c.get((role, "L"), 0),
                                                       c.get((role, "I"), 0))
            block = txt.split("## " + name, 1)[1].split("##", 1)[0] if ("## " + name) in txt else ""
            hit = re.sub(r"\s+", " ", got) in re.sub(r"\s+", " ", block)
            ok &= hit
            L.append("%s %s (%s): %s  match=%s" % (name, rule, lab.strip(), got, hit))
        hitd = ("Delta %+.4f" % delta) in txt.split("## " + name, 1)[1].split("##", 1)[0]
        ok &= hitd
        L.append("  Delta %+.4f E %+.4f  match=%s" % (delta, E, hitd))
    L.append("ALL MATCH" if ok else "MISMATCH")
    open(a.out, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
