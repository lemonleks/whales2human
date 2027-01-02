"""Counts the comparison of `place` with the Python of T-4611 from place-port.csv. Standard library: python3 -I check_place.py"""
import csv, os, statistics as st
R = list(csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "place-port.csv"))))
for day in ("2024-01-11", "2023-12-29"):
    r = [q for q in R if q["date"] == day]; tracks = {}
    for q in r: tracks.setdefault(q["track"], []).append(q)
    for k in ("alone", "control", "echoes"):
        a, b = f"miss_{k}_rust", f"miss_{k}_python"
        share = lambda c: st.mean(st.mean(float(q[c]) < 200 for q in v) for v in tracks.values())
        same = sum((float(q[a]) < 200) == (float(q[b]) < 200) for q in r)
        print(f"{day} {k:8} within 200 m: program {share(a):.2f}, Python {share(b):.2f}; same answer {same} of {len(r)}; middle difference {st.median(abs(float(q[a]) - float(q[b])) for q in r):.0f} m")
