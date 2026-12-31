"""Loader and sanity check for the narwhal call tables (figshare 15050277).

Usage: python3 -I experiments/archive_screen_2/narwhal_check.py DIR

DIR holds Eistla_FS.txt, Freya_FS.txt and Thora_FS.txt (fetch_narwhal.py).
Each file is one row per second: 'm/d/yy H:M:S', depth (m), then one
(Freya) or three call columns. Labels are defined in the figshare
description: contactCall/tonalCall/pulsedCall/mixedCall = tagged whale;
calf* = Eistla's calf; otherWhale = another whale; unknownWhale = either.

Prints, per whale: span, rows, gaps in the 1 s timeline, label counts as
labelled seconds and as runs (consecutive seconds with the same label in
the same column). Then the fixed checks of the plan note (2026-12-23):
  A. Eistla span vs the paper text (24 Aug 13:07 to 28 Aug 19:47).
  B. Eistla contactCall count vs 40, 33 and 7 (pre-stated; Table 1 values).
  C. (post hoc, chosen after seeing 94 labelled seconds) Eistla contactCall
     per date vs the Table 2 type E totals per date: 6, 34, 13, 15, 26.
  D. Record only: calf calls with >= 60 s of the mother's depth on both sides.
"""
import collections
import datetime as dt
import math
import os
import sys

TABLE2_E = {"2016-08-24": 6, "2016-08-25": 34, "2016-08-26": 13, "2016-08-27": 15, "2016-08-28": 26}


def load(path):
    rows = []
    with open(path, encoding="utf-8", errors="replace") as f:
        header = f.readline().rstrip("\n").split("\t")
        for line in f:
            p = line.rstrip("\n").split("\t")
            t = dt.datetime.strptime(p[0].strip(), "%m/%d/%y %H:%M:%S")
            depth = float(p[1]) if p[1].strip() not in ("", "NaN") else math.nan
            calls = [x.strip() for x in p[2:]]
            rows.append((t, depth, calls))
    return header, rows


def summarise(name, rows):
    t0, t1 = rows[0][0], rows[-1][0]
    steps = collections.Counter(int((b[0] - a[0]).total_seconds()) for a, b in zip(rows, rows[1:]))
    nan_depth = sum(1 for r in rows if math.isnan(r[1]))
    print(f"{name}: {t0} .. {t1}  rows {len(rows)}  step counts {dict(steps.most_common(4))}  NaN depth {nan_depth}")
    secs = collections.Counter()
    runs = collections.Counter()
    ncol = len(rows[0][2])
    for c in range(ncol):
        prev = None
        for r in rows:
            lab = r[2][c]
            if lab != "NaN":
                secs[lab] += 1
                if lab != prev:
                    runs[lab] += 1
            prev = lab
    for lab in sorted(secs):
        print(f"   {lab:16s} seconds {secs[lab]:4d}  runs {runs[lab]:4d}")
    return secs, runs


def main():
    d = sys.argv[1]
    data = {}
    for name in ("Eistla", "Freya", "Thora"):
        _, rows = load(os.path.join(d, f"{name}_FS.txt"))
        data[name] = (rows, *summarise(name, rows))
    rows, secs, runs = data["Eistla"]
    print("\nA. Eistla span: file", rows[0][0], "to", rows[-1][0], "| paper 2016-08-24 13:07 to 2016-08-28 19:47")
    n_s, n_r = secs["contactCall"], runs["contactCall"]
    print(f"B. Eistla contactCall: {n_s} labelled seconds, {n_r} runs | pre-stated targets 40 (E+C), 33 (E), 7 (C):",
          "match" if {n_s, n_r} & {40, 33, 7} else "no match")
    per = collections.Counter(r[0].date().isoformat() for r in rows for lab in r[2] if lab == "contactCall")
    print("C. (post hoc) contactCall per date vs Table 2 type E totals:")
    for day in sorted(set(per) | set(TABLE2_E)):
        print(f"   {day}  file {per.get(day, 0):3d}  Table 2 {TABLE2_E.get(day, 0):3d}")
    print(f"   total file {sum(per.values())}  Table 2 {sum(TABLE2_E.values())}")
    # D. calf calls with >= 60 s of valid mother depth before and after (record only, nothing scored)
    idx = {r[0]: i for i, r in enumerate(rows)}
    ok = tot = 0
    for i, r in enumerate(rows):
        if any(lab.startswith("calf") for lab in r[2]):
            tot += 1
            lo, hi = i - 60, i + 60
            if lo >= 0 and hi < len(rows) and (rows[hi][0] - rows[lo][0]).total_seconds() == 120 \
                    and not any(math.isnan(rows[k][1]) for k in range(lo, hi + 1)):
                ok += 1
    print(f"D. calf-call seconds {tot}; with 60 s of the mother's depth on both sides: {ok}")


if __name__ == "__main__":
    main()
