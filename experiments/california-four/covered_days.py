#!/usr/bin/env python3
"""How many recordings, days and dates the test covers. Written after the review of 30 December 2026, it changes no result.

    python3 covered_days.py test.csv new > coverage.txt

A recorder-day is one recorder on one date. A date is one day of the calendar (UTC, by the start of the recording), at however many places. A recorder-week is one recorder in one week of the calendar.
"""
import csv, datetime, pathlib, re, sys
from collections import defaultdict
import count_here as c


def date(name):
    d = re.search(r"_(\d{6}|\d{8})_\d{6}\.", name)[1]; return datetime.datetime.strptime(d[-6:], "%y%m%d").date()


def tell(title, S):
    """S: (recorder, place, date) of every recording"""
    P = defaultdict(set); [P[d].add(p) for _, p, d in S]; many = {d: sorted(p) for d, p in sorted(P.items()) if len(p) > 1}
    print(f"{title}: {len(S)} recordings, {min(P)} to {max(P)}, {len({r for r, _, _ in S})} recorders at {len({p for _, p, _ in S})} places\n   {len({(r, d) for r, _, d in S})} recorder-days on {len(P)} different dates; {len({(r, d.isocalendar()[:2]) for r, _, d in S})} recorder-weeks in {len({d.isocalendar()[:2] for d in P})} different weeks\n   dates with more than one place: {len(many)}")
    for d, p in many.items(): print(f"      {d}  {', '.join(p)}")


def main(L, F):
    R = [(r["kind"], r["deployment"], r["place"], date(r["file"])) for r in csv.DictReader(open(L))]
    tell("With a whale's rhythm (they vote)", [r[1:] for r in R if r[0] == "whales"]); tell("Quiet control", [r[1:] for r in R if r[0] == "quiet"]); tell("All", [r[1:] for r in R])
    F = pathlib.Path(F) / "mended"; W = {r["call"] for r in c.table(F / "weather.csv")}; keep = {f"p_{r['deployment']}_20{stamp(r['file'])}" for r in csv.DictReader(open(L)) if r["kind"] == "whales"}
    print("Step 4, waves, all lines:")
    for f in ("old", "new"):
        T = [r for r in c.table(F / "islands-tails.csv.gz") if r["recording"] in keep and r["finder"] == f and float(r["out"]) >= 8 and .35 < float(r["tail_ms"]) < 25]
        D = {c.parts(v[0]) for k, v in c.group(T, lambda r: r["recording"]).items() if len(v) >= c.TAILS and k in W}; n = defaultdict(int)
        for k in D: n[k[0]] += 1
        D = [k for k in D if n[k[0]] > 1]; print(f"   {f}: {len(D)} recorder-days of {len({k[0] for k in D})} recorders on {len({k[1] for k in D})} different dates")


def stamp(name): return "_".join((lambda m: (m[1][-6:], m[2]))(re.search(r"_(\d{6}|\d{8})_(\d{6})\.", name)))


if __name__ == "__main__": main(*sys.argv[1:3])
