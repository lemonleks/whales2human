#!/usr/bin/env python3
"""The recordings of the test: python3 choose_here.py OUT

In each region with enough whales (look.md), as plan.md says: WHALES recordings with a whale's sound and rhythm (again.csv, more.csv), drawn by lot, but evenly over the weeks of its recorders: first one from each week, then a second one, and so on, at most MOST from one day of a recorder.
Out are those that others here had opened beyond a first look (opened.txt: recorder and time stamp, found by looking for the stamps in every table of the repository), and the one that our rehearsal read.
QUIET recordings by lot, from the same recorders, without one loud low click in the four pieces (looked.csv.gz).
"""
import csv, datetime as dt, gzip, random, sys
from collections import Counter, defaultdict
from look_here import when

WHALES, QUIET, MOST, OUT = 30, 5, 2, ("Tinian", "Line Islands")
opened = {tuple(l.split()) for l in open("opened.txt")} | {("amsam_a_01", "231118_053000")}; D = {r["deployment"]: r for r in csv.DictReader(open("recorders.csv"))}; lot = random.Random(20270101); O = []
rows = lambda *f: [r for q in f for r in csv.DictReader((gzip.open if q.endswith("gz") else open)(q, "rt")) if (r["deployment"], when(r["file"])[:6] + "_" + when(r["file"])[6:]) not in opened and r["region"] not in OUT]
W_, Q_ = [r for r in rows("again.csv", "more.csv") if r["kind"] == "whale"], [r for r in rows("looked.csv.gz") if r["clicks"] and not any(map(int, r["clicks"].split()))]
week = lambda r: (r["deployment"], dt.datetime.strptime(when(r["file"])[:6], "%y%m%d").strftime("%G-%V"))
for g in sorted({r["region"] for r in W_}):
    W = [r for r in W_ if r["region"] == g]; lot.shuffle(W); days, G = Counter(), defaultdict(list); keep = []
    for r in W:
        k = r["deployment"], when(r["file"])[:6]
        if days[k] < MOST: days[k] += 1; G[week(r)].append(r)
    while len(keep) < WHALES and any(G.values()): weeks = [k for k in sorted(G) if G[k]]; lot.shuffle(weeks); keep += [G[k].pop() for k in weeks[:WHALES - len(keep)]]
    Q = lot.sample([r for r in Q_ if r["region"] == g and r["deployment"] in {k["deployment"] for k in keep}], QUIET); O += [(k, r) for k, q in (("whales", keep), ("quiet", Q)) for r in sorted(q, key=lambda r: r["file"])]
    print(g, len(W), "with a whale,", len(keep), "taken, from", len({week(r) for r in keep}), "weeks and", len({(r["deployment"], when(r["file"])[:6]) for r in keep}), "days of", len({r["deployment"] for r in keep}), "recorders")
with open(sys.argv[1], "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow("region place deployment kind file bytes md5".split()); w.writerows([r["region"], D[r["deployment"]]["place"], r["deployment"], k, r["file"], r["bytes"], r["md5"]] for k, r in O)
