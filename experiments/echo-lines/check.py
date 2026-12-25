"""Recount theories/current/echo-lines.md from click times. Python standard library only, about 10 seconds.

Not covered, because it needs the sound: the upside-down check (51%, planted 99.6%). find_lines.py repeats the line search from the sound."""
import csv, gzip, pathlib, random, statistics
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
D = pathlib.Path(__file__).parent
def table(n):
    with (gzip.open(D / n, "rt") if n.endswith("gz") else open(D / n)) as f: yield from csv.DictReader(f)
def report(name, rows, f, seed=0):
    by = defaultdict(list); g = random.Random(seed)
    for r in rows: by[r["day"]].append(r)
    keys = list(by); b = sorted(f([r for d in g.choices(keys, k=len(keys)) for r in by[d]]) for _ in range(2000))
    print(f"  {name}: {100 * f(rows):.2f}%, range over days {100 * b[50]:.2f} to {100 * b[1949]:.2f}%")
s = lambda k, rows: sum(float(r[k]) for r in rows); day = lambda n: n.rsplit("_", 1)[1][:8]

w = [r for r in table("windows.csv") if r["used_for_tuning"] == "0"]; a, b = (int(s(k, w)) for k in ("with_line", "with_line_shaken"))
print(f"Line search, {len(w)} stretches not used for tuning: windows with an echo line {a}, with shaken click times {b} ({100 * b / a:.1f}%)")

# Echo share, from click times and lines
clicks, jump, given, lines = defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(lambda: defaultdict(list))
for r in table("clicks.csv.gz"): n = r["stretch"]; clicks[n].append(float(r["time_s"])); jump[n].append(r["recorder_jump"] == "1"); given[n].append((r["counted"], r["at_echo_delay"]))
for r in table("line_clicks.csv.gz"): lines[r["stretch"]][r["line"]].append((float(r["time_s"]), float(r["delay_s"])))
BESIDE = [x / 1000 for x in (5, 8, 12, 16, 20, 30, 40, -5, -8, -12, -16, -20)]; LIMIT, GATE = .092, 1.5e-3; S = []
for q in table("recordings.csv"):
    if q["counted_here"] == "0": continue
    n = q["stretch"]; t = clicks[n]; row = dict(day=day(n), tuning=q["used_for_tuning"] == "1", taught=q["detector_heard_in_training"] == "1", reports=len(t), lines=len(lines[n]), counted=0, at=0, beside=0., unique=0); S.append(row)
    sep = [bisect_right(t, x - .004) <= bisect_left(t, x - .09) and not j for x, j in zip(t, jump[n])]; m = Counter(int(x // 60) for x, k in zip(t, sep) if k)
    cnt = [k and m[int(x // 60)] >= 20 for x, k in zip(t, sep)]; u = [x for x, k in zip(t, cnt) if k]; row["counted"] = len(u); echo = set()
    for L in lines[n].values():
        T = [x for x, _ in L]; d = [x for _, x in L]; sm = [statistics.median(d[max(0, i - 4):i + 5]) for i in range(len(d))]
        for x in t[bisect_left(t, T[0]):bisect_right(t, T[-1])]:
            i = min(max(bisect_right(T, x), 1), len(T) - 1); p = sm[i - 1] + (sm[i] - sm[i - 1]) * (x - T[i - 1]) / (T[i] - T[i - 1])
            if p < LIMIT: continue
            hit = lambda o: (bisect_left(u, x + p + o - GATE), bisect_left(u, x + p + o + GATE)); lo, hi = hit(0); row["at"] += hi > lo; echo.update(u[lo:hi])
            h = [hit(o) for o in BESIDE if p + o >= LIMIT]; row["beside"] += sum(y > z for z, y in h) / len(h)
    row["unique"] = len(echo); assert given[n] == [(str(int(k)), str(int(k and x in echo))) for x, k in zip(t, cnt)], n
A = [r for r in S if not r["tuning"]]; z = [r for r in A if not r["reports"]]
print(f"Of {len(A)} stretches: no detector report in {len(z)} (echo line in {sum(r['lines'] > 0 for r in z)} of them), no counted click in {sum(not r['counted'] for r in A)}, counted clicks in {sum(r['counted'] > 0 for r in A)}")
share = lambda R: (s("at", R) - s("beside", R)) / max(1, s("counted", R))
for name, R in (("all searched stretches, tuning left out", [r for r in S if not r["tuning"]]), ("only those with a clean line, tuning left out", [r for r in S if not r["tuning"] and r["lines"]]), ("not in the detector's training sound", [r for r in A if not r["taught"]]), ("in its training sound", [r for r in A if r["taught"]]), ("all searched, with tuning", S), ("clean line, with tuning", [r for r in S if r["lines"]])):
    print(f"Echo share, {name}: {len(R)} stretches, counted {s('counted', R):.0f}, matches at the line {s('at', R):.0f} ({s('unique', R):.0f} different clicks), beside {s('beside', R):.0f}"); report("share", R, share)

L = list(table("line_luck.csv")); print(f"Typical line, {len(L)} lines: {100 * statistics.median(float(r['beside_line']) / max(1, float(r['at_line'])) for r in L):.0f}% of matches are luck")
W = [r for r in table("late_windows.csv") if 400 < int(r["water_depth_m"]) < 1000]; print(f"Recorders at 440 to 712 m: {s('later_than_that', W):.0f} of {s('windows_with_line', W):.0f} windows later than a surface echo can be")
P = list(table("line_pairs.csv")); c = sum(r["copy"] == "1" for r in P); print(f"Lines at the same time: {c} of {len(P)} pairs are one click series, shifted ({100 * c / len(P):.0f}%)")
Q = list(table("slices.csv")); print("Real share of matches (days that have such sound)")
for h in ("choose", "confirm", "atlantic"):
    for k in ("quiet_loud", "rest"):
        R = [r for r in Q if r["half"] == h and r["slice"] == k]; report(f"{h} {k}: {len({r['day'] for r in R if float(r['at_line']) > 0})} days, {s('at_line', R):.0f} matches, short gaps {100 * s('short_gaps', R) / s('gaps', R):.1f}%", R, lambda R: 1 - s("beside_line", R) / max(1, s("at_line", R)))
