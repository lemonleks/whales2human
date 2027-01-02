#!/usr/bin/env python3
"""Step 4 without the half-minutes of ships, and the dates of the recordings: python3 waves_clean.py test.csv new

Made after the count. plan.md takes half-minutes with the beat of a ship out for both versions, count_six.py did not do so for the waves. Everything else is its own count, unchanged.
"""
import csv, gzip, pathlib, sys, tempfile
import count_six as s

c = s.c; c.RUNS = s.RUNS; F = pathlib.Path(sys.argv[2]); key = lambda r: tuple(r[k] for k in ("recording", "finder", "mid", "ms")); out = {key(r) for r in c.table(F / "islands-said.csv.gz") if s.ship(r)}
T = list(csv.DictReader(open(sys.argv[1]))); name = lambda r: "p_" + r["deployment"] + "_20" + "_".join(r["file"].split("/")[-1].split(".")[0].split("_")[-2:]); day = lambda r: name(r).split("_")[-2]; say = lambda d: f"{d[:4]}-{d[4:6]}-{d[6:]}"
with tempfile.TemporaryDirectory() as D:
    D = pathlib.Path(D); [(D / q.name).symlink_to(q.resolve()) for q in F.iterdir() if q.name != "islands-tails.csv.gz"]; A = c.table(F / "islands-tails.csv.gz"); R = [r for r in A if key(r) not in out]
    with gzip.open(D / "islands-tails.csv.gz", "wt", newline="") as f: w = csv.DictWriter(f, list(A[0])); w.writeheader(); w.writerows(R)
    N = lambda q, f: sum(r["finder"] == f for r in q); print(f"lines with a tail: version 3 {N(A, 'old')}, without ships {N(R, 'old')}; newest {N(A, 'new')}, without ships {N(R, 'new')}")
    print("4 WAVES without the half-minutes of ships"); V = c.waves(D, {name(r) for r in T if r["kind"] == "whales"}); print("   passed:", V)
print("\nDATES")
for kind in ("whales", "quiet"):
    for g in (None, *sorted({r["region"] for r in T})):
        q = [r for r in T if r["kind"] == kind and g in (None, r["region"])]; d = sorted({day(r) for r in q}); both = {(r["deployment"], day(r)) for r in q}; print(f"   {kind}, {g or 'all regions'}: {len(q)} recordings of {len({r['deployment'] for r in q})} recorders, {len(both)} recorder-days on {len(d)} different dates, {say(d[0])} to {say(d[-1])}")
d = {(r["deployment"], day(r)) for r in T}; print(f"   both together: {len(d)} recorder-days on {len({x[1] for x in d})} different dates")
