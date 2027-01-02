#!/usr/bin/env python3
"""Which minutes of a known whale does one microphone find? Counted again on 1 January 2027 for T-4607 and T-4255, with the rule of the plans and with the right one.

    python3 right_line.py > right_line.txt        needs four.csv.gz and version4.csv.gz (echo_times.py), writes minutes-version4.csv.gz and minutes-four.csv.gz

A line is a delay with a slope: at the time t it says  delay + slope x (t - middle of the line), 1 ms above the whale's own.
Old rule    the line's delay at the middle of the minute lies within 4 ms of the MIDDLE OF ALL DELAYS of the whale in that minute.
            If the delay moves and the clicks are not spread evenly, that middle belongs to another moment, and a line that runs through every echo counts as missed.
Right rule  the line is laid beside every known echo of the whale in that minute, at that echo's own time, and the middle of these differences is under 4 ms.
Same in both: the line's middle lies at most 20 s away, 4 ms, a whale-minute is 30 s on each side with 8 echoes or more, only delays of 26 ms and more.
"40 ms aside" is chance: the whale's delays moved up or down by 40 ms, where no line should be.
Ranges: 10,000 draws of days of a recorder, 95 of 100, as on the two pages. The rule was found after both tests, so nothing here has a vote.
"""
import collections, csv, gzip, pathlib, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent; UP = HERE.parent; [sys.path.insert(1, str(UP / k)) for k in ("one-against-four", "echo-version-4")]
import count4 as c4, count_four as cf, blind_four as bf

NEAR, SIDE = 4., 20.


def rows(p): p = str(p); return list(csv.DictReader(gzip.open(p, "rt") if p.endswith(".gz") else open(p)))
def echoes(which):
    o = collections.defaultdict(list); [o[r["recording"], r["whale"]].append((float(r["t"]), float(r["ms"]))) for r in rows(HERE / f"{which}.csv.gz")]; return {k: np.array(v).T for k, v in o.items()}


def fit(L, E, r, more=0.):
    """L: lines (mid, ms, way, score) of the recording, E: times and delays of the whale's echoes. -> lines by the old rule, by the right one: score, delay"""
    m, ms = float(r["mid"]), float(r["ms"]) + more; k = np.abs(E[0] - m) < 30; t, g = E[0][k], E[1][k] + more; near = [u for u in L if abs(u[0] - m) <= SIDE]; at = [u[1] + u[2] * (t - u[0]) for u in near]
    return [(u[3], u[1] + u[2] * (m - u[0])) for u in near if abs(u[1] + u[2] * (m - u[0]) - 1 - ms) < NEAR], [(u[3], float(np.median(a))) for u, a in zip(near, at) if np.median(np.abs(a - 1 - g)) < NEAR]


def mark(M, L, E, name):
    """writes to each minute: found by the old rule (o), the right one (r), 40 ms up and down (ou, ru, od, rd), best score (so, sr) and the delay of the best line (do, dr)"""
    for r in M:
        e, l = E[r["recording"], r["whale"]], L[r["recording"]]
        for more, a in ((0, ""), (40, "u"), (-40, "d")):
            q = fit(l, e, r, more)
            for k, v in zip("or", q): r[name, k + a] = float(bool(v)); r[name, k + a + "best"] = max(v, default=(-np.inf, np.nan))


def mixed(E, r):
    """True if no straight line with a slope up to 2 ms a second comes within 4 ms of more than half of these echoes: then they are hardly those of one whale.
    All slopes are checked, not only steps (review of #5447). For a fixed half of the echoes the best line has the slope between two of them or lies at the end of the range, so these slopes are enough. Steps of .05 come first because they settle most minutes."""
    k = np.abs(E[0] - float(r["mid"])) < 30; t, g = E[0][k] - float(r["mid"]), E[1][k]; n = len(g) // 2 + 1; i, j = np.triu_indices(len(g), 1); d = t[j] - t[i]; q = (g[j] - g[i])[d != 0] / d[d != 0]
    def width(A): q = np.sort(g[None] - A[:, None] * t[None], axis=1); return (q[:, n - 1:] - q[:, :len(g) - n + 1]).min() / 2
    return width(np.arange(-2, 2.01, .05)) >= NEAR and width(np.r_[-2., 2., q[np.abs(q) <= 2]]) >= NEAR


def lines(R, finder): o = collections.defaultdict(list); [o[r["recording"]].append(tuple(float(r[k]) for k in ("mid", "ms", "way", "score"))) for r in R if r["finder"] == finder]; return o


def equal(M, L, name, rule):
    """as in ../mended-finder/whole_scores.py, "whole": the limit of the new finder is raised until its lines are backed as often as those of version 3, in every draw. A limit stands only where a score ends."""
    days = sorted({c4.day(r) for r in M} | {c4.day(r) for q in L.values() for r in q}); at = {d: i for i, d in enumerate(days)}; m = np.array([at[c4.day(r)] for r in M]); Q = {}
    for f in L: q = sorted(((float(r["score"]), float(c4.backed(r) == "1"), at[c4.day(r)]) for r in L[f] if c4.backed(r) != "-1"), reverse=True); Q[f] = np.array(q); Q[f] = Q[f][:, 0], Q[f][:, 1], Q[f][:, 2].astype(int)
    b3, b = (np.array([r[f, rule + "best"][0] for r in M]) for f in ("version 3", name)); S, B, D = Q[name]; ends = np.flatnonzero(np.r_[S[1:] != S[:-1], True])
    def two(n):
        w = n[Q["version 3"][2]]; goal = (w * Q["version 3"][1]).sum() / max(w.sum(), 1e-9); every = max(n[m].sum(), 1e-9); a = 100 * (n[m] * np.isfinite(b3)).sum() / every; w = n[D]; x, good = np.cumsum(w)[ends], np.cumsum(w * B)[ends]; k = np.flatnonzero((good / np.maximum(x, 1e-9) >= goal - 1e-12) & (x >= 20))
        if not len(k): return a, 0., -a
        v = 100 * (n[m] * (b >= S[ends[k[-1]]])).sum() / every; return a, v, v - a
    one = np.ones(len(days)); v = two(one); T = np.quantile([two(n) for n in np.random.default_rng(0).multinomial(len(days), one / len(days), c4.RUNS)], (.025, .975), axis=0); return [(v[i], T[0, i], T[1, i]) for i in range(3)]


def version4():
    A, B = UP / "echo-version-4" / "new", UP / "mended-finder" / "mended"; M, E = rows(A / "atlantic-minutes.csv.gz"), echoes("version4"); a, b = rows(A / "atlantic-lines.csv.gz"), rows(B / "atlantic-lines.csv.gz"); T = {"version 3": [r for r in a if r["finder"] == "old"], "version 4": [r for r in a if r["finder"] == "new"], "mended": [r for r in b if r["finder"] == "new"]}
    for n, R in T.items(): mark(M, lines(R, R[0]["finder"]), E, n)
    old = {(r["recording"], r["whale"], r["mid"]): r for r in rows(B / "atlantic-minutes.csv.gz")}; print("old rule beside the published tables, minutes that differ:", ", ".join(f"{n} {sum(bool(q[f]) != bool(r[n, 'o']) for r in M for q in [old[r['recording'], r['whale'], r['mid']] if n == 'mended' else r])}" for n, f in (("version 3", "old"), ("version 4", "new"), ("mended", "new"))))
    with gzip.GzipFile(HERE / "minutes-version4.csv.gz", "wb", 9, mtime=0) as f:
        f.write(("recording,whale,mid," + ",".join(f"{n}_{k}".replace("version ", "v") for n in T for k in ("old", "right")) + "\n").encode())
        for r in M: f.write((f"{r['recording']},{r['whale']},{r['mid']}," + ",".join(f"{r[n, k]:.0f}" for n in T for k in "or") + "\n").encode())
    M = [r for r in M if float(r["ms"]) >= c4.EARLY]; V = [r for r in M if c4.place(r) in c4.VOTE]; one = lambda r: 1.; H = lambda n, k: lambda r: r[n, k]; N = list(T)
    def tell(title, R):
        print(f" {title}, {len(R)} minutes, {len({c4.day(r) for r in R})} days")
        for n in N: U = c4.Units(R, H(n, "o"), H(n, "r"), H("version 3", "o"), H("version 3", "r"), one); r = lambda i: U.get(c4.ratio(i, 4)); print(f"   {n:9s} old rule {U.all[0]:3.0f} = {c4.say(r(0))} | right rule {U.all[1]:3.0f} = {c4.say(r(1))}" + ("" if n == "version 3" else f" | more than version 3: old rule {c4.say(U.get(c4.less(c4.ratio(0, 4), c4.ratio(2, 4))), True)}, right rule {c4.say(U.get(c4.less(c4.ratio(1, 4), c4.ratio(3, 4))), True)}"))
        U = c4.Units(R, H("mended", "o"), H("mended", "r"), H("version 4", "o"), H("version 4", "r"), one); print(f"   mended less version 4: old rule {c4.say(U.get(c4.less(c4.ratio(0, 4), c4.ratio(2, 4))), True)}, right rule {c4.say(U.get(c4.less(c4.ratio(1, 4), c4.ratio(3, 4))), True)}")
    print("\nT-4607 FIND, US Atlantic"); tell("places that voted", V); tell("faint, middle under 21 dB", [r for r in V if r["level"] and float(r["level"]) < c4.FAINT]); tell("several whales at once", [r for r in V if int(r["whales"]) > 1]); tell("Gulf of Maine", [r for r in M if c4.place(r) not in c4.VOTE])
    for p in sorted({c4.place(r) for r in M}): tell(p, [r for r in M if c4.place(r) == p])
    print(" minutes that the old rule found and the right one does not: " + ", ".join(f"{n} {sum(r[n, 'o'] > r[n, 'r'] for r in V)}" for n in N))
    for n in N: print(f" chance, {n}, a line 40 ms aside, voted places: up old rule {sum(r[n, 'ou'] for r in V):.0f}, right rule {sum(r[n, 'ru'] for r in V):.0f}; down {sum(r[n, 'od'] for r in V):.0f}, {sum(r[n, 'rd'] for r in V):.0f}")
    for n in N[1:]:
        for t, k in (("old", "o"), ("right", "r")): U = c4.Units(V, H(n, k), H(n, k + "u"), H("version 3", k), H("version 3", k + "u"), one); print(f" {n}, more found than version 3 less those 40 ms up, {t} rule: {c4.say(U.get(lambda x: 100 * (x[0] - x[1] - x[2] + x[3]) / np.maximum(x[4], 1e-9)), True)}")
    for t, R in (("places that voted", V), ("Gulf of Maine", [r for r in M if c4.place(r) not in c4.VOTE])):
        X = [r for r in R if mixed(E[r["recording"], r["whale"]], r)]; print(f" {t}: in {len(X)} of {len(R)} minutes no straight line, whatever its slope up to 2 ms a second, comes within 4 ms of more than half of the echoes that the four give to one whale, so they are most likely from several. Found there: " + ", ".join(f"{n} old rule {sum(r[n, 'o'] for r in X):.0f}, right rule {sum(r[n, 'r'] for r in X):.0f}" for n in N))
        Y = [r for r in R if r not in X]; print(f"   in the other {len(Y)}: " + ", ".join(f"{n} old rule {sum(r[n, 'o'] for r in Y):.0f} = {100 * np.mean([r[n, 'o'] for r in Y]):.1f}, right rule {sum(r[n, 'r'] for r in Y):.0f} = {100 * np.mean([r[n, 'r'] for r in Y]):.1f}" for n in N))
    print("\nT-4607 THE SAME RELIABILITY")
    for t, keep in (("places that voted", lambda p: p in c4.VOTE), ("Gulf of Maine", lambda p: p not in c4.VOTE)):
        R = [r for r in M if keep(c4.place(r))]; L = {n: [r for r in q if keep(c4.place(r))] for n, q in T.items()}
        for n in N[1:]:
            for s, k in (("old", "o"), ("right", "r")): q = equal(R, L, n, k); print(f" {t}, {n}, {s} rule: version 3 {c4.say(q[0])}, {n} {c4.say(q[1])}, difference {c4.say(q[2], True)}")
    print("\nT-4607 DISTANCE, Blake, Savannah, Wilmington, places that voted"); H = {r["recording"]: float(r["depth"]) for r in rows(A / "atlantic-recordings.csv.gz") if not r["error"]}; W = c4.group([r for r in V if c4.place(r) in c4.DEEP], lambda r: (r["recording"], r["whale"])); near = lambda k: lambda r: float(2 / 3 <= r[k] / r["four"] <= 1.5)
    for n in N:
        for s, k in (("old", "obest"), ("right", "rbest")):
            R = []
            for (rec, _), v in W.items():
                q = [(c4.alone(r[n, k][1], H[rec]), float(r["range"]) / 1e3) for r in v if np.isfinite(r[n, k][0]) and c4.alone(r[n, k][1], H[rec]) > 0]
                if q: a, b = np.median(q, 0); R.append(dict(recording=rec, assumed=a, learned=c4.KM * a ** c4.POWER, fixed=c4.FIXED, four=b))
            t = lambda R: c4.tie([r["learned"] for r in R], [r["four"] for r in R], np.array([c4.place(r) for r in R])); G = list(c4.group(R, c4.day).values()); g = np.random.default_rng(0); D = np.quantile([t([r for i in g.integers(0, len(G), len(G)) for r in G[i]]) for _ in range(2000)], (.025, .975)); U = c4.Units(R, near("assumed"), near("learned"), near("fixed"), one)
            print(f" {n}, {s} rule: {len(R)} of {len(W)} whales; rank tie {t(R):+.2f} ({D[0]:+.2f} to {D[1]:+.2f}, 2,000 draws); within a factor of 1.5: assumed depth {c4.say(U.get(c4.ratio(0, 3)))}, learned {c4.say(U.get(c4.ratio(1, 3)))}, always {c4.FIXED} km {c4.say(U.get(c4.ratio(2, 3)))}; learned less assumed {c4.say(U.get(c4.less(c4.ratio(1, 3), c4.ratio(0, 3))), True)}, learned less always {c4.say(U.get(c4.less(c4.ratio(1, 3), c4.ratio(2, 3))), True)}")


def four():
    F = UP / "one-against-four" / "new"; d = cf.Tables(F); E = echoes("four"); L = collections.defaultdict(list); [L[f"{r['recorder']}_{r['stamp']}"].append(tuple(float(r[k]) for k in ("mid", "ms", "way", "score"))) for r in d.lines if r["look"] == "2"]; M = d.minutes; one = lambda r: 1
    for r in M: r["recording"] = f"{r['recorder']}_{r['stamp']}"
    mark(M, L, E, "two"); print("\nT-4255, version 3 of that day, both looks; old rule beside the published table, minutes that differ:", sum(int(r["found_twice"]) != r["two", "o"] for r in M))
    with gzip.GzipFile(HERE / "minutes-four.csv.gz", "wb", 9, mtime=0) as f: f.write(b"recording,whale,mid,old,right\n"); [f.write(f"{r['recording']},{r['whale']},{r['mid']},{r['two', 'o']:.0f},{r['two', 'r']:.0f}\n".encode()) for r in M]
    K = [r for r in M if float(r["ms"]) >= 26]; o, r_ = (lambda r: r["two", "o"]), (lambda r: r["two", "r"]); X = [r for r in K if mixed(E[r['recording'], r['whale']], r)]; print(f" in {len(X)} of {len(K)} minutes no straight line, whatever its slope up to 2 ms a second, comes within 4 ms of more than half of the echoes; found there: old rule {sum(o(r) for r in X):.0f}, right rule {sum(r_(r) for r in X):.0f}"); both = lambda t, R: R and print(f" {t}: old rule {cf.say(cf.share(R, o, one))} | right rule {cf.say(cf.share(R, r_, one))}")
    both("whale-minutes found", K); [both(f"40 ms {t}", [dict(r, **{}) | {("two", "o"): r["two", "o" + a], ("two", "r"): r["two", "r" + a]} for r in K]) for t, a in (("up", "u"), ("down", "d"))]
    print(f" of all {len(M)} minutes, those with an early echo as missed: right rule {sum(r['two', 'r'] for r in K):.0f} = {100 * sum(r['two', 'r'] for r in K) / len(M):.1f} of 100")
    for lo, hi in ((1, 1), (2, 3), (4, 6), (7, 99)): both(f"{lo} to {hi} whales at once", [r for r in K if lo <= int(r["whales"]) <= hi])
    for lo, hi in ((26, 50), (50, 100), (100, 200), (200, 900)): both(f"{lo} to {hi} ms", [r for r in K if lo <= float(r["ms"]) < hi])
    for lo, hi in ((8, 15), (15, 30), (30, 60), (60, 999)): both(f"{lo} to {hi - 1} clicks", [r for r in K if lo <= int(r["pairs"]) < hi])
    for p in sorted({cf.place(r) for r in K}): both(p, [r for r in K if cf.place(r) == p])
    H = {cf.rec(r): float(r["depth"]) for r in d.recordings}; keep = [r for r in M if cf.rec(r) in d.clean and cf.place(r) in cf.ASKED]; print("\nT-4255 DISTANCE with help")
    for s, k in (("old", "obest"), ("right", "rbest")):
        W = [];
        for (R, t, w), v in cf.group(keep, lambda r: (*cf.rec(r), r["whale"])).items():
            q = [(bf.alone(r["two", k][1], H[R, t]) / 1e3, float(r["range"]) / 1e3) for r in v if np.isfinite(r["two", k][0]) and bf.alone(r["two", k][1], H[R, t]) > 0]
            if q: W.append(dict(recorder=R, stamp=t, alone=np.median([x[0] for x in q]), four=np.median([x[1] for x in q])))
        for t, X in (("all", W), ("one says up to 3 km", [r for r in W if r["alone"] <= 3]), ("one says beyond 3 km", [r for r in W if r["alone"] > 3])): e = cf.far(X); print(f" {s} rule, {t}: {len(X)} whales, tie {e[0]:+.2f} ({e[1]:+.2f} to {e[2]:+.2f}), middle of one over four {e[3]:.2f} ({e[4]:.2f} to {e[5]:.2f}), within a factor of 1.5: {sum(2 / 3 <= r['alone'] / r['four'] <= 1.5 for r in X)}, always 2.31 km: {sum(2 / 3 <= 2.31 / r['four'] <= 1.5 for r in X)}")
    print("\nT-4255 WITHOUT HELP: is the strongest line that of the right whale? The distances do not hang on this rule and stay")
    for t, single in (("minutes with one whale", True), ("minutes with one whale or more", False)):
        n = [0, 0, 0, 0]
        for (R, s, m), v in cf.group(keep, lambda r: (*cf.rec(r), r["mid"])).items():
            if single and int(v[0]["whales"]) != 1: continue
            w = max(v, key=lambda r: int(r["pairs"])); near = [u for u in L[f"{R}_{s}"] if abs(u[0] - float(m)) <= SIDE]; n[0] += 1
            if near: a, b = fit([max(near, key=lambda u: u[3])], E[w["recording"], w["whale"]], w); n[1] += 1; n[2] += bool(a); n[3] += bool(b)
        print(f" {t}: {n[0]}, a line in {n[1]}, the right whale: old rule {n[2]} = {100 * n[2] / n[1]:.1f}, right rule {n[3]} = {100 * n[3] / n[1]:.1f} of 100 lines, {100 * n[3] / n[0]:.1f} of 100 minutes")


if __name__ == "__main__": version4(); four()
