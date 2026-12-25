"""Reviewer's own program for T-2745, written from the text of plan.md before reading ape.py.

  python3 -I referee.py xdata.txt

Prints the counts, the main comparison, the mirror, and what changes under other readings.
"""
import collections
import csv
import sys

import numpy as np
from scipy import stats

R = list(csv.reader(open(sys.argv[1], encoding="latin1"), delimiter="\t"))
R = [dict(zip(R[0], r)) for r in R[1:]]
S, K, P = ("Behaviour_audience_2_min_%s_" % w for w in ("Starts", "Keeps", "Stops"))
C, CS, E = "Behaviour_caller_time_voca__", "Behaviour_caller_2_min_Starts_", "External_event_time_call_"
KINDS = ["ye", "py", "hh", "gr", "wi", "other"]
seen_callers = collections.Counter(r["Caller"] for r in R)
frequent = sorted(c for c, n in seen_callers.items() if n >= 10)

for r in R:
    day, clock, _ = r["Recording"].split("-")
    r["day"], r["clock"] = day, clock
    r["min"] = int(clock[:2]) * 60 + int(clock[2:4])
    r["len"] = float(r["Duration_focal_sec"])
    r["kind"] = r["Combination"] if r["Combination"] in ("pe", "ye", "py", "hh", "gr", "wi") else "other"
    any_ = lambda pre, names: float(any(r[pre + n] == "yes" for n in names))
    alls = [c for c in r if c.startswith(S) and c[len(S):] not in ("Starts", "Vocalization")]
    r["change"] = float(any(r[c] == "yes" for c in alls))
    r["move"] = any_(S, ["Any_movement"])
    r["voice"] = any_(S, ["Vocalization"])
    r["own"] = float(any(r[c] == "yes" for c in r if c.startswith(CS)
                         and c[len(CS):] not in ("Starts", "Vocalization")))
    r["ownmove"] = any_(CS, ["Any_movement"])
    r["ok"] = r[K + "Keeps"] == "yes" or r[P + "Stops"] == "yes"
    others = [float(r[K + n] == "yes" or r[P + n] == "yes") for n in
              ("Any_movement", "Feeding", "Resting", "Builds_nest", "Grooming", "Playing", "Mother.infant")]
    others[3] = float(others[3] or r[K + "Resting_nest"] == "yes" or r[P + "Resting_nest"] == "yes")
    act = [any_(C, [n]) for n in ("Any_movement", "Feeding", "Resting", "Builds_nest", "Involved_grooming",
                                  "Any_display", "Receives_agonism", "Gives_agonism", "Gives_affiliation_F",
                                  "Gives_affiliation_M", "Plays", "Mother.infant", "GG.rubbing_F", "Sex",
                                  "Mounting", "Approaches_F")]
    ev = [any_(E, [n]) for n in ("Soft_call_same_party", "Loud_call_same_party", "Loud_call_other_party", "Food",
                                 "Encounter", "Disturbance", "Thunder_rain", "Play_other_ind", "display_other_ind")]
    t = (r["min"] - 660) / 180
    r["length"] = [np.log(r["len"]), np.log(r["len"]) ** 2, float(r["len"] >= 120)]
    r["circ"] = others + [sum(others)] + act + ev + [t, t * t, t ** 3] + \
        [float(r["Group"] == g) for g in ("FKK", "KKL")] + [float(r["Sex"] == "M")]
    r["who"] = [float(r["Caller"] == c) for c in frequent]
    r["k"] = [float(r["kind"] == k) for k in KINDS]


def fit(rows, y, X):
    """gap of each kind against the peep; leave-one-day-out errors; joint F test on the kinds"""
    X = np.array([[1.0] + x for x in X])
    y = np.array(y, float)
    day = np.array([r["day"] for r in rows])
    days = sorted(set(day))
    G = len(days)
    b = np.linalg.lstsq(X, y, rcond=None)[0][1:7]
    L = np.array([np.linalg.lstsq(X[day != d], y[day != d], rcond=None)[0][1:7] for d in days])
    V = (G - 1) / G * (L - b).T @ (L - b)
    se = np.sqrt(np.diag(V))
    q = stats.t.ppf(.975, G - 1)
    W = b @ np.linalg.pinv(V) @ b
    joint = dict(small=stats.f.sf(W / 6 * (G - 6) / (G - 1), 6, G - 6), plain=stats.f.sf(W / 6, 6, G - 1),
                 chi2=stats.chi2.sf(W, 6))
    return [(b[i], b[i] - q * se[i], b[i] + q * se[i], 2 * stats.t.sf(abs(b[i] / se[i]), G - 1)) for i in range(6)], joint


def show(name, rows, y, X):
    g, j = fit(rows, y, X)
    print("  %-46s n %3d yelp %+.3f (%+.3f to %+.3f) p %.3f | peep-yelp %+.3f p %.3f | all kinds p %.3f (F, small "
          "sample) %.3f (F) %.3f (chi2)" % ((name, len(rows)) + g[0] + (g[1][0], g[1][3], j["small"], j["plain"], j["chi2"])))
    return g


A = [r for r in R if r["ok"]]
print("COUNTS")
print("  calls %d, eligible %d, days %d, callers %d, with at least 10 calls %d" % (
    len(R), len(A), len({r["day"] for r in A}), len({r["Caller"] for r in A}), len(frequent)))
for k in ["pe"] + KINDS:
    z = [r for r in A if r["kind"] == k]
    print("  %-5s %3d calls, change %3d, days %d, callers %d, median length %.0f s" % (
        k, len(z), sum(r["change"] for r in z), len({r["day"] for r in z}), len({r["Caller"] for r in z}),
        np.median([r["len"] for r in z])))
print("  " + ", ".join("%s %d" % (o, sum(r[o] for r in A)) for o in ("change", "move", "voice", "own", "ownmove")))

full = lambda r: r["k"] + r["length"] + r["circ"] + r["who"]
print("MAIN COMPARISON")
show("raw", A, [r["change"] for r in A], [r["k"] for r in A])
show("+ length", A, [r["change"] for r in A], [r["k"] + r["length"] for r in A])
show("+ circumstances", A, [r["change"] for r in A], [r["k"] + r["length"] + r["circ"] for r in A])
show("+ caller (planned main number)", A, [r["change"] for r in A], [full(r) for r in A])
for o in ("move", "voice", "own", "ownmove"):
    show(o, A, [r[o] for r in A], [full(r) for r in A])

print("MIRROR")
R.sort(key=lambda r: (r["day"], r["Caller"], r["clock"]))
pairs = [(p, r) for p, r in zip(R, R[1:]) if p["day"] == r["day"] and p["Caller"] == r["Caller"]
         and p["len"] < 120 and abs((r["min"] - p["min"]) * 60 - p["len"]) <= 60]
B = [(p, r) for p, r in pairs if p["ok"]]
print("  pairs %d, scored %d, days %d, peeps %d, yelps %d" % (len(pairs), len(B), len({r["day"] for _, r in B}),
      sum(r["kind"] == "pe" for _, r in B), sum(r["kind"] == "ye" for _, r in B)))
Xb = [r["k"] + p["length"] + p["circ"] + p["k"] for p, r in B]
show("change in the follow this call ended", [r for _, r in B], [p["change"] for p, _ in B], Xb)
show("own change in that follow", [r for _, r in B], [p["own"] for p, _ in B], Xb)

print("OTHER READINGS AND CUTS (chosen by the reviewer after seeing the author's score)")
A.sort(key=lambda r: (r["day"], r["min"], r["clock"]))
Y = [r["change"] for r in A]
na = 8  # columns on the others
act0 = 8 + 6
pooled = lambda r: r["circ"][:act0] + [float(any(r["circ"][act0:act0 + 10]))] + r["circ"][act0 + 10:]
base = lambda r: r["k"] + r["length"] + pooled(r) + r["who"]
show("ten rare acts as one term (as in ape.py)", A, Y, [base(r) for r in A])
show("... without 'Keeps or Stops' of the others", A, Y, [r["k"] + r["length"] + pooled(r)[na:] + r["who"] for r in A])
show("... all 735 calls, no such terms", R, [r["change"] for r in R],
     [r["k"] + r["length"] + pooled(r)[na:] + r["who"] for r in R])
stop = lambda r: float(r[P + "Stops"] == "yes")
z = [r for r in A if stop(r)]
print("  others began something in %d of %d follows in which others also stopped something, %d of %d in which none did" % (
    sum(r["change"] for r in z), len(z), sum(r["change"] for r in A if not stop(r)), len(A) - len(z)))
for k in ("pe", "ye", "py"):
    q = [r for r in A if r["kind"] == k]
    print("    %s: others stopped something in %d of %d" % (k, sum(stop(r) for r in q), len(q)))

bout, n = [], 0
for i, r in enumerate(A):
    if i and (A[i - 1]["day"] != r["day"] or r["min"] - A[i - 1]["min"] > 10):
        n += 1
    bout.append(n)
bout = np.array(bout)


def within(rows, y, X, g):
    X, y = np.array(X, float), np.array(y, float)
    for b in set(g):
        m = g == b
        X[m] -= X[m].mean(0)
        y[m] -= y[m].mean()
    return X, y


Xw, yw = within(A, Y, [base(r) for r in A], bout)
print("  bouts of ten minutes: %d; with both a yelp and a peep: %d" % (n + 1, sum(
    {"ye", "pe"} <= {A[i]["kind"] for i in np.flatnonzero(bout == b)} for b in set(bout))))
show("gaps INSIDE a ten-minute bout (bout held equal)", A, yw, [list(x) for x in Xw])
over = sum(any(abs(q["min"] - r["min"]) * 60 <= max(q["len"], r["len"]) and q["Caller"] != r["Caller"]
               for q in A if q["day"] == r["day"]) for r in A)
print("  calls whose follow may overlap (clock to the minute) with the follow of another caller: %d of %d" % (over, len(A)))
print("  others called in the follow (all calls of the kind): " + ", ".join("%s %d of %d" % (
    k, sum(r["voice"] for r in R if r["kind"] == k), sum(r["kind"] == k for r in R)) for k in ("pe", "ye", "py")))
b, _ = fit(A, Y, [base(r) for r in A])
Xs, ys = np.array([[1.0] + base(r) for r in A]), np.array(Y)
Q = np.linalg.pinv(Xs)
u = ys - Xs @ (Q @ ys)
days = np.array([r["day"] for r in A])
s = np.array([Q[:, days == d] @ u[days == d] for d in sorted(set(days))])
se = np.sqrt((s.T @ s)[1, 1])
print("  yelp gap with sandwich errors by day: se %.3f, p %.3f (t, 60)" % (se, 2 * stats.t.sf(abs(b[0][0]) / se, 60)))
