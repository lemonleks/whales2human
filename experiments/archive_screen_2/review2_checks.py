"""Post hoc after the second independent review (2026-12-23). Not in the plan.

Usage: python3 -I experiments/archive_screen_2/review2_checks.py CALLS_DIR CLICKS_DIR SCREEN_DIR

CALLS_DIR   Eistla_FS.txt, Freya_FS.txt, Thora_FS.txt (S-NARWHAL-CALLS, figshare 15050277)
CLICKS_DIR  originaldata.txt (S-NARWHAL-CLICKS, Zenodo 7991775)
SCREEN_DIR  the raw replies of query.py: q2/hits.tsv (catalogues) and q3/hits.tsv (Dryad)

Python 3 standard library only. Prints four checks:

1. The call labels against the totals stated in the Results text of
   Ames et al. 2021 (PLOS One 16: e0254393). figshare defines each label as
   one call started in that second, so a call is one label (a second can hold
   up to three). Depth is the tagged whale's depth in the same row; SD is the
   sample SD. A count matches if equal; a depth figure matches if it equals the
   file value rounded to the paper's decimals; a duration if within 0.05 h.
   Also: Table 2 column sums, to show they are not call counts (the paper's
   Methods say a signal can sit in more than one column).
2. Series starts of the paired whales in originaldata.txt (file clocks) and
   the gap between the two starts of each pair. Rows whose time is not
   'm/d/yy H:M:S' are skipped (107,702 Balder rows, as in narwhal_pairs.py).
3. Labelled calls of Eistla and Thora that fall inside the pair overlaps
   (file clocks, as given).
4. Catalogue queries that reached the one-page cap (50 results; 25 for
   Zenodo), from the saved hits.tsv files, and the terms or catalogues that
   are not in the plan's fixed list.
"""
import collections
import datetime as dt
import math
import os
import statistics
import sys

CALF = ("calfContactCall", "calfTonalCall", "calfPulsedCall", "calfMixedCall")
OWN = ("contactCall", "tonalCall", "pulsedCall", "mixedCall")
PAIRS = [("Mara", "Thora"), ("Balder", "Eistla"), ("Jonas", "Mutti")]
PLAN_TERMS = ["sperm whale tag", "DTAG", "acoustic tag whale", "Acousonde", "narwhal acoustic",
              "beluga tag", "pilot whale tag", "beaked whale tag", "dolphin tag acoustic", "Risso",
              "simultaneous tags whale"]
PLAN_CATALOGUES = {"figshare", "pangaea", "movebank", "dataone", "zenodo", "ncei", "osf"}
CAP = {"zenodo": 25}  # all others: 50


def load_calls(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        f.readline()
        for line in f:
            p = line.rstrip("\n").split("\t")
            t = dt.datetime.strptime(p[0].strip(), "%m/%d/%y %H:%M:%S")
            z = p[1].strip()
            labs = [x.strip() for x in p[2:] if x.strip() not in ("", "NaN")]
            rows.append((t, float(z) if z not in ("", "NaN") else math.nan, labs))
    return rows


def count(rows, names=None):
    return sum(1 for _, _, labs in rows for x in labs if names is None or x in names)


def depths(rows, name):
    return [z for _, z, labs in rows for x in labs if x == name]


def line(what, paper, file, ok):
    print(f"   {what:58s} paper {paper:>16s}   file {file:>16s}   {'match' if ok else 'NO MATCH'}")


def depth_check(rows, name, label, n, mean, sd, lo, hi, dec_range):
    v = depths(rows, name)
    nn = [x for x in v if not math.isnan(x)]
    m, s, a, b = statistics.mean(nn), statistics.stdev(nn), min(nn), max(nn)
    ok = (len(v) == n and round(m, 1) == mean and round(s, 1) == sd
          and round(a, dec_range) == lo and round(b, dec_range) == hi)
    line(f"{label} depth n, mean +- SD, range (m)", f"{n} {mean}+-{sd} {lo}-{hi}",
         f"{len(v)} {m:.2f}+-{s:.2f} {a:g}-{b:g}", ok)


def hours(a, b):
    return (b - a).total_seconds() / 3600


def part1(d):
    print("1. Call labels against the Results text of Ames et al. 2021 (post hoc)")
    E = load_calls(os.path.join(d, "Eistla_FS.txt"))
    T = load_calls(os.path.join(d, "Thora_FS.txt"))
    F = load_calls(os.path.join(d, "Freya_FS.txt"))
    c = collections.Counter(x for _, _, labs in E for x in labs)
    tot = sum(c.values())
    print(" Eistla 2016 (labels: " + ", ".join(f"{k} {v}" for k, v in sorted(c.items())) + ")")
    checks = [
        ("all non-echolocation sounds in Eistla's record", 500, tot),
        ("the two call types, type E + type C", 148, c["contactCall"] + c["calfContactCall"]),
        ("remaining sounds (all minus the two call types)", 352, tot - c["contactCall"] - c["calfContactCall"]),
        ("unstereotyped sounds of Eistla (pulsed + mixed)", 116, c["pulsedCall"] + c["mixedCall"]),
        ("   of which pulsed", 98, c["pulsedCall"]),
        ("   of which mixed", 18, c["mixedCall"]),
        ("further sounds likely by the calf (tonal, pulsed, mixed)", 50,
         c["calfTonalCall"] + c["calfPulsedCall"] + c["calfMixedCall"]),
        ("type E (contactCall)", 94, c["contactCall"]),
        ("all sounds believed produced by Eistla", 210, sum(c[k] for k in OWN)),
        ("type C (calfContactCall)", 54, c["calfContactCall"]),
        ("possible calf sounds (all calf labels)", 104, sum(c[k] for k in CALF)),
        ("whistles of the type C contour (calfTonalCall)", 21, c["calfTonalCall"]),
    ]
    for what, p, f in checks:
        line(what, str(p), str(f), p == f)
    pct = [("type E, % of all sounds", 18.8, 100 * c["contactCall"] / tot),
           ("type E, % of Eistla's sounds", 44.8, 100 * c["contactCall"] / sum(c[k] for k in OWN)),
           ("type C, % of all sounds", 10.8, 100 * c["calfContactCall"] / tot),
           ("type C, % of possible calf sounds", 51.9, 100 * c["calfContactCall"] / sum(c[k] for k in CALF))]
    for what, p, f in pct:
        line(what, f"{p}", f"{f:.2f}", round(f, 1) == p)
    days = sorted({t.date().isoformat() for t, _, labs in E for x in labs if x == "calfContactCall"})
    per = collections.Counter(t.date().isoformat() for t, _, labs in E for x in labs if x == "calfContactCall")
    line("days with type C", "25, 26, 28 Aug", ", ".join(x[-2:] for x in days) + " Aug",
         days == ["2016-08-25", "2016-08-26", "2016-08-28"])
    print("      type C per day in the file:", dict(sorted(per.items())), "(the text gives no per-day counts)")
    depth_check(E, "contactCall", "type E", 94, 66.0, 111.1, 0, 539, 0)
    depth_check(E, "calfContactCall", "type C", 54, 3.1, 5.3, 0, 18, 0)
    depth_check(E, "pulsedCall", "Eistla pulsed", 98, 21.7, 68.1, 0, 509.3, 1)
    depth_check(E, "mixedCall", "Eistla mixed", 18, 22.4, 17.8, 0, 61.6, 1)
    p0, p1 = dt.datetime(2016, 8, 24, 13, 7), dt.datetime(2016, 8, 28, 19, 47)
    line("record span (Methods: 24 Aug 13:07 to 28 Aug 19:47)", f"{hours(p0, p1):.2f} h",
         f"{hours(E[0][0], E[-1][0]):.2f} h", abs(hours(p0, p1) - hours(E[0][0], E[-1][0])) < 0.05)
    print(f"      file {E[0][0]} to {E[-1][0]}; it ends {(p1 - E[-1][0]).total_seconds() / 60:.0f} min"
          " before the stated end")
    print(" Table 2 column sums (the Methods say one signal can count in several columns):")
    t2e = {"24": (0, 0, 1, 5, 4), "25": (3, 1, 8, 22, 0), "26": (2, 0, 9, 2, 1),
           "27": (0, 0, 11, 4, 1), "28": (4, 5, 11, 6, 0)}  # calls, responses, independent, in series, in bouts
    perE = collections.Counter(t.strftime("%d") for t, _, labs in E for x in labs if x == "contactCall")
    print("      day  type E file | calls+resp+indep+series | ... + in bouts")
    for day, v in t2e.items():
        print(f"      {day} Aug  {perE[day]:3d}        | {sum(v[:4]):3d}                     | {sum(v):3d}")
    print(f"      total  {sum(perE.values()):3d}        | {sum(sum(v[:4]) for v in t2e.values()):3d}"
          f"                     | {sum(sum(v) for v in t2e.values()):3d}")
    print("      type C: calls 7 + responses 20 + in series 46 =", 7 + 20 + 46, "; + in bouts 6 =", 7 + 20 + 46 + 6,
          "; file", c["calfContactCall"])
    print("      the text's own shares use 94 and 54 as denominators: type E in series 39 ->",
          f"{100 * 39 / 94:.1f}% (text 41.5%), independent 40 -> {100 * 40 / 94:.1f}% (text 42.6%);",
          f"type C in series 46 -> {100 * 46 / 54:.1f}% (text 85.2%), responses 20 -> {100 * 20 / 54:.1f}% (text 37.0%)")

    c = collections.Counter(x for _, _, labs in T for x in labs)
    tot = sum(c.values())
    print(" Thora 2014 (labels: " + ", ".join(f"{k} {v}" for k, v in sorted(c.items())) + ")")
    line("all signals in Thora's record", "586", str(tot), tot == 586)
    line("type T (contactCall)", "426", str(c["contactCall"]), c["contactCall"] == 426)
    line("type T, % of signals", "72.7", f"{100 * c['contactCall'] / tot:.2f}", round(100 * c["contactCall"] / tot, 1) == 72.7)
    first = next(t for t, _, labs in T if "contactCall" in labs)
    line("first type T after release (file start taken as release)", "4.4 h",
         f"{hours(T[0][0], first):.2f} h", abs(hours(T[0][0], first) - 4.4) < 0.05)
    line("record from the first type T call", "101.0 h", f"{hours(first, T[-1][0]):.2f} h",
         abs(hours(first, T[-1][0]) - 101.0) < 0.05)
    print(f"      file {T[0][0]} to {T[-1][0]} ({hours(T[0][0], T[-1][0]):.2f} h); first type T {first}")

    c = collections.Counter(x for _, _, labs in F for x in labs)
    tot = sum(c.values())
    print(" Freya 2013 (labels: " + ", ".join(f"{k} {v}" for k, v in sorted(c.items())) + ")")
    line("all signals in Freya's record", "26", str(tot), tot == 26)
    line("type F (contactCall)", "7", str(c["contactCall"]), c["contactCall"] == 7)
    first = next(t for t, _, labs in F if labs)
    line("silent before any sounds", "36.8 h", f"{hours(F[0][0], first):.2f} h", abs(hours(F[0][0], first) - 36.8) < 0.05)
    line("record without the initial silent period", "31.4 h", f"{hours(first, F[-1][0]):.2f} h",
         abs(hours(first, F[-1][0]) - 31.4) < 0.05)
    line("sum of the two", "68.2 h", f"{hours(F[0][0], F[-1][0]):.2f} h", abs(hours(F[0][0], F[-1][0]) - 68.2) < 0.05)
    print("      the text's second stereotyped signal of another whale (n = 7) is not separable:"
          f" the file has otherWhale {c['otherWhale']}")
    return E, T


def fast_time(s):
    """'m/d/yy H:M:S' -> datetime, anything else -> None."""
    try:
        date, clock = s.split(" ")
        m, d, y = date.split("/")
        hh, mm, ss = clock.split(":")
    except ValueError:
        return None
    if len(y) != 2:
        return None
    return dt.datetime(2000 + int(y), int(m), int(d), int(hh), int(mm), int(ss))


def series_spans(d):
    want = {w for p in PAIRS for w in p}
    span, bad = {}, collections.Counter()
    with open(os.path.join(d, "originaldata.txt"), encoding="utf-8", errors="replace") as f:
        f.readline()
        for ln in f:
            # row: "m/d/yy H:M:S" depth clicking buzzing "whale"
            w = ln.rstrip().rsplit(" ", 1)[1].strip('"')
            if w not in want:
                continue
            t = fast_time(ln[1:ln.index('"', 1)])
            if t is None:
                bad[w] += 1
                continue
            lo, hi = span.get(w, (t, t))
            span[w] = (min(lo, t), max(hi, t))
    return span, bad


def main():
    calls, clicks, screen = sys.argv[1], sys.argv[2], sys.argv[3]
    E, T = part1(calls)

    span, bad = series_spans(clicks)
    print("\n2. Series starts of the paired whales (originaldata.txt, file clocks)")
    for w, n in sorted(bad.items()):
        print(f"   skipped rows without 'm/d/yy H:M:S': {w} {n}")
    for a, b in PAIRS:
        (a0, a1), (b0, b1) = span[a], span[b]
        gap = abs((b0 - a0).total_seconds())
        print(f"   {a} {a0} .. {a1} | {b} {b0} .. {b1} | starts {int(gap // 3600)} h {int(gap % 3600 // 60):02d} min"
              f" {int(gap % 60):02d} s apart | overlap {max(a0, b0)} .. {min(a1, b1)}"
              f" ({hours(max(a0, b0), min(a1, b1)):.2f} h)")

    print("\n3. Labelled calls inside the pair overlaps (file clocks)")
    for who, rows, partner in (("Thora", T, "Mara"), ("Eistla", E, "Balder")):
        p0, p1 = span[partner]
        w0, w1 = span[who]
        lo, hi = max(p0, w0), min(p1, w1)
        inside = collections.Counter(x for t, _, labs in rows if lo <= t <= hi for x in labs)
        partner_span = collections.Counter(x for t, _, labs in rows if p0 <= t <= p1 for x in labs)
        print(f"   {who} with {partner}: overlap of the two click series {lo} .. {hi}:"
              f" {sum(inside.values())} labels {dict(sorted(inside.items()))}")
        print(f"      inside {partner}'s series alone ({p0} .. {p1}): {sum(partner_span.values())} labels"
              f" (call file starts {rows[0][0]})")

    print("\n4. Catalogue queries at the one-page cap (saved replies of the reported runs)")
    n = collections.Counter()
    ids = collections.defaultdict(set)
    for sub in ("q2", "q3"):
        with open(os.path.join(screen, sub, "hits.tsv"), encoding="utf-8") as f:
            for ln in f:
                p = ln.rstrip("\n").split("\t")
                n[(p[0], p[1])] += 1
                ids[p[0]].add(p[2])
    per = collections.Counter()
    for (cat, term), k in n.items():
        per[cat] += k
    print("   hits per catalogue:", dict(sorted(per.items())))
    print("   distinct identifiers without Dryad:", len(set().union(*(v for c, v in ids.items() if c != "dryad"))),
          "| in Dryad:", len(ids["dryad"]))
    capped = sorted((cat, term, k) for (cat, term), k in n.items() if k >= CAP.get(cat, 50))
    for cat, term, k in capped:
        print(f"   capped: {cat:8s} {term!r:36s} {k}")
    print("   capped queries:", len(capped))
    off = sorted({(cat, term) for (cat, term) in n if cat != "zenodo" and term not in PLAN_TERMS})
    print("   catalogues not in the plan's list:", sorted({c for c, _ in n} - PLAN_CATALOGUES))
    print("   terms not in the plan's fixed list (Zenodo has its own species terms):",
          ", ".join(f"{c} {t!r}" for c, t in off))
    print("   Zenodo terms used:", ", ".join(sorted({t for c, t in n if c == "zenodo"})))


if __name__ == "__main__":
    main()
