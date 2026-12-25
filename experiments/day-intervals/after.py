#!/usr/bin/env python3
"""Chosen after the score. Needs numpy.

python3 -I after.py            the factor for days that all have one vote, and what it does to #2711, #2713 and #2714
python3 -I after.py TABLE      also the shared course of 2019-2020 from the corrected heading-windows.csv of #2272"""
import csv, hashlib, importlib.util, pathlib, sys
import numpy as np

spec = importlib.util.spec_from_file_location("cover", pathlib.Path(__file__).with_name("cover.py"))
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
MINE = (("#2711 course 2017-2018, every day alike", 26, .466, .165, .791), ("#2711 the same, Blake Escarpment alone", 23, .286, .054, .496),
        ("#2713 depth, three seasons", 87, .290, .130, .443), ("#2714 forecast beside own movement", 37, .560, .341, .775),
        ("#2714 forecast and older course", 37, .310, .060, .561))
for name, n, mean, lo, hi in MINE:
    c = C.factor(np.ones(n))
    print(f"{name:42s}{n:3d} days, x{c:.2f}: {mean:+.3f} ({lo:+.3f} to {hi:+.3f}) becomes ({mean - c * (mean - lo):+.3f} to {mean + c * (hi - mean):+.3f})")
if len(sys.argv) > 1:
    data = pathlib.Path(sys.argv[1]).read_bytes()
    if hashlib.sha256(data).hexdigest() != "e27b557b5d8a9e1a8f9698ca66ad5d2ea6bf81600e83a1adbaffa6476a41426e":
        raise SystemExit("not the corrected table of #2272")
    L = C.module("leverage", C.ADEON / "heading_leverage.py")
    L.rows = lambda what: list(csv.DictReader(data.decode().splitlines())) if what == "windows" else C.table("heading-pairs.csv")
    top, w = np.array([(b, c) for _, b, c in L.totals(L.pair_windows())["common"].values()]).T
    mean, c, (a, b) = top.sum() / w.sum(), C.factor(w), C.drawn((top / w)[None], w, 20_000)
    print(f"course 2019-2020, corrected table: {mean:+.3f} ({a[0]:+.3f} to {b[0]:+.3f}), x{c:.2f} becomes ({mean - c * (mean - a[0]):+.3f} to {mean + c * (b[0] - mean):+.3f})")
