"""Checks made after the review of T-2766.  python3 -I mixed.py REPO INPUTS PART...    parts: rule jag ovals

The plan took every position of 2002 to 2005 below class 1 for class 0. The report of that project does not say so: its
"low quality" group is classes 0, A, B, Z and X together. MIX draws these from classes 0, A and B in the shares that the
same kind of tag, ST15, had in 2011 (72, 21 and 59 positions), class B errors from the ST15 tags only.

rule   the planned rule once more for T-2418 and T-2496, with MIX
jag    how far does a position of 2002 to 2005 stick out from the line between its two neighbours? Beside it GPS tracks of
       2011 and 2013 read at the same gaps, with the errors of the plan and with MIX
ovals  T-2551, errors off the Bahamas from the satellite company's own ellipses, carried back to no error
Standard library only.
"""
import bisect, collections, csv, importlib.util, math, os, random, statistics as st, sys

spec = importlib.util.spec_from_file_location("dose", os.path.join(os.path.dirname(os.path.abspath(__file__)), "dose.py"))
D = importlib.util.module_from_spec(spec)
spec.loader.exec_module(D)
repo, folder, parts = sys.argv[1], sys.argv[2].rstrip("/"), sys.argv[3:]
pages = [D.Lost(repo), D.Passing(repo), D.Sea(repo)]
L, P, N = (p.p for p in pages)
known, pool = D.kinds(N, folder), D.pools(N, folder)
G = D.M.gulf(N, folder)
E = [e for e in D.M.errors(N, G) if abs(e[5]) < 100]
of = {c: [e[5] for e in E if e[2] == c and (c != "B" or e[1] == "ST15")] for c in "0AB"}
rng = random.Random(9)
pool["mix"] = [rng.choice(of[c]) for c in rng.choices("0AB", (72, 21, 59), k=20000)]
mild = dict(of, B=[e[5] for e in E if e[2] == "B" and e[1] == "MK10"])      # class B of the better tag, for comparison only
pool["mild"] = [rng.choice(mild[c]) for c in rng.choices("0AB", (72, 21, 59), k=20000)]
plain, oval = D.draw, {}


def draw(kind, pool, rng):
    """As in dose.py, and two kinds more: MIX for 2002 to 2005, and an ellipse (half axes in km, direction) off the Bahamas."""
    if kind == "MIX":
        return rng.choice(pool["good"] if rng.random() < .5 else pool["mix"])
    if isinstance(kind, tuple):
        a, b, o = kind
        x, z = rng.gauss(0, a / 2 ** .5), rng.gauss(0, b / 2 ** .5)      # the half axes are 1.41 standard deviations
        return complex(x * math.sin(o) + z * math.cos(o), x * math.cos(o) - z * math.sin(o))
    return plain(kind, pool, rng)


D.draw = draw                                         # the engine of the planned score, only this step replaced


def kind(data, old="MIX"):
    f = lambda y, p: p[3] if str(y)[0] == "A" else oval.get(tuple(p[:3])) or known.get(tuple(p[:3]), old)
    return {y: {w: [f(y, p) for p in v] for w, v in W.items()} for y, W in data.items()}


def report(page, R, limits, made):
    for k, row in zip((0,) + D.DOSES, R):
        print("  %d more doses say %s" % (k, dict(collections.Counter(r["word"] for r in row))))
    for k in limits:
        q, v = D.means(R, k), sorted(r[k] for r in R[1] if k in r)
        print("  %-10s with 0 to 3 more doses %s, one more dose %.2f to %.2f (90%% of tables, standard error of the mean %.3f), carried back %.2f and %.2f" % (
            k, " ".join("%.2f" % x for x in q), v[int(.05 * len(v))], v[int(.95 * len(v))], st.pstdev(v) / len(v) ** .5, D.back(q, False), D.back(q)))
        if made:
            a, b, x = made[k], q[1] - q[0], limits[k]
            print("  RULE %-10s made-up %+.3f, one more dose %+.3f, limit %.2f: %s" % (k, a, b, x,
                "STANDS" if abs(a) <= x and abs(b) <= x else "INFLATED BY ERROR" if a > 0 and b > 0 else "WEAKENED BY ERROR" if a < 0 and b < 0 else "CANNOT TELL"), flush=True)


if "rule" in parts:
    x = [abs(draw("MIX", pool, rng)) for _ in range(20000)]
    print("MIX: errors behind it by class", {c: len(v) for c, v in of.items()}, "median %.1f km, over 16 km %.0f%%, over 40 km %.1f%%" % (
        st.median(x), 100 * sum(i > 16 for i in x) / len(x), 100 * sum(i > 40 for i in x) / len(x)))
    bold = {"T-2418": D.WORLDS["T-2418"][:2], "T-2496": D.WORLDS["T-2496"][3:4]}
    for page, limits, n in ((pages[0], dict(ratio=.15), 60), (pages[1], dict(strangers=.10, gap=.10), 40)):
        real = page.load(N, folder)
        kd, eff = kind(real), collections.defaultdict(list)
        print("\n" + page.name)
        for name, kw, _ in bold[page.name]:
            r, one = random.Random(7), collections.defaultdict(list)
            for _ in range(n):
                exact = (D.world if page.name == "T-2418" else D.herd)(L, r, real, **kw)
                a, b = page.score(exact), page.score(D.hurt(exact, kd, pool, r))
                for k in limits:
                    if k in a and k in b and math.isfinite(a[k]) and math.isfinite(b[k]):
                        one[k].append((a[k], b[k]))
            for k, v in one.items():
                print("  made up, %s: %s %.2f, with error %.2f" % (name, k, st.mean(x[0] for x in v), st.mean(x[1] for x in v)), flush=True)
                eff[k].append(st.mean(x[1] - x[0] for x in v))
        report(page, D.doses(page, real, kd, pool, random.Random(5), 100, 999 if page.name == "T-2418" else 1000), limits, {k: st.mean(v) for k, v in eff.items()})

if "jag" in parts:
    print("\nHOW FAR A POSITION STICKS OUT from the line between its neighbours, both 4 to 36 hours away")
    off = lambda a, b, c: abs(N.shift((0, a[1] + (c[1] - a[1]) * (b[0] - a[0]) / (c[0] - a[0]), a[2] + (c[2] - a[2]) * (b[0] - a[0]) / (c[0] - a[0])), b))
    near = lambda g: 4 / 24 <= g <= 36 / 24
    old = {}
    for y, W in pages[0].load(N, folder).items():
        if int(y) < 2006:
            for w, v in W.items():
                t = [(a, b, c) for a, b, c in zip(v, v[1:], v[2:]) if near(b[0] - a[0]) and near(c[0] - b[0])]
                if t:
                    old[w] = t
    gaps = [(b[0] - a[0], c[0] - b[0]) for t in old.values() for a, b, c in t]
    tracks = {w: [x for x in d["gps"] if x[3] >= 5] for w, d in G.items()}
    tracks = {w: (v, [x[0] for x in v]) for w, v in tracks.items() if len(v) > 50}

    def passes(a, b, ra, rb):                         # the report's speed limit, with its circles of 11.5 and 1 km
        h, d = (b[0] - a[0]) * 24, abs(N.shift(a, b))
        return min(d, max(0, d - ra - rb)) / h < (6 if h < 12 else 3.5)

    def at(w, t):
        v, ts = tracks[w]
        i = bisect.bisect_left(ts, t)
        c = [v[k] for k in (i - 1, i) if 0 <= k < len(v) and abs(v[k][0] - t) <= 1 / 24]
        return min(c, key=lambda x: abs(x[0] - t)) if c else None

    def copy(model, r, n=20000):
        out = collections.defaultdict(list)
        while sum(map(len, out.values())) < n:
            g, w = r.choice(gaps), r.choice(sorted(tracks))
            t = r.choice(tracks[w][1])
            p = [at(w, t), at(w, t + g[0]), at(w, t + g[0] + g[1])]
            if None in p or len({x[0] for x in p}) < 3:
                continue
            q, ring = [], []
            for x in p:
                low = model and r.random() < .5
                e = r.choice(pool[model if low else "good"]) if model else 0j
                ring.append(11.5 if low else 1)
                q.append((x[0], x[1] + e.imag / 111.2, x[2] + e.real / 111.2 / math.cos(math.radians(x[1]))))
            if not model or passes(q[0], q[1], *ring[:2]) and passes(q[1], q[2], *ring[1:]):
                out[w].append(off(*q))
        return out

    def told(name, by, r):
        cut = (("median", None), (16, 16), (30, 30), (40, 40))
        f = lambda v, c: st.median(v) if c is None else 100 * sum(x > c for x in v) / len(v)
        boot = []
        for _ in range(400):                          # whole whales drawn again
            v = [x for w in r.choices(sorted(by), k=len(by)) for x in by[w]]
            boot.append([f(v, c) for _, c in cut])
        v = [x for u in by.values() for x in u]
        print("  %-52s whales %2d, median %4.1f km (%.1f to %.1f), " % ((name, len(by), f(v, None)) + tuple(sorted(b[0] for b in boot)[i] for i in (10, 389))) + ", ".join(
            "over %d km %.1f%% (%.1f to %.1f)" % ((c, f(v, c)) + tuple(sorted(b[i] for b in boot)[j] for j in (10, 389))) for i, (_, c) in enumerate(cut) if c), flush=True)
    r = random.Random(2)
    told("2002 to 2005, %d positions" % len(gaps), {w: [off(*x) for x in t] for w, t in old.items()}, r)
    told("GPS tracks, no error", copy(None, r), r)
    told("GPS tracks, low positions are class 0 (plan)", copy("0", r), r)
    told("GPS tracks, low positions are 0, A and B (MIX)", copy("mix", r), r)
    told("GPS tracks, the same, class B of the Mk10 tag", copy("mild", r), r)

if "ovals" in parts:
    page, true, size = pages[2], collections.defaultdict(list), collections.defaultdict(list)
    for e in E:
        true[e[2]].append(abs(e[5]))
    for r in csv.DictReader(open(folder + "/" + N.FILES["argos"][0])):
        if r["visible"] == "true" and r["manually-marked-outlier"] != "true" and r["argos:semi-major"]:
            size[r["argos:lc"]].append(math.hypot(float(r["argos:semi-major"]), float(r["argos:semi-minor"])) / 1000)
    fit = {c: st.median(true[c]) / st.median(size[c]) for c in "0123"}
    real = page.load(N, folder)
    print("\nT-2551, BAHAMAS FROM ELLIPSES. True error against the size of the ellipse in the Gulf of Mexico, by class", {c: round(v, 2) for c, v in fit.items()})
    for name, shrink in (("ellipses as given", False), ("ellipses times the figures above", True)):
        oval.clear()
        for r in csv.DictReader(open(folder + "/" + N.FILES["bahamas"][0], encoding="latin-1")):
            if r["Class"] in fit and r["LastOfSemi.major.axis"] not in ("", "NA"):
                f = fit[r["Class"]] if shrink else 1
                oval[N.day(r["Date"], "%m/%d/%y %H:%M"), float(r["LastOfLatitude"]), float(r["LastOfLongitude"])] = (
                    f * float(r["LastOfSemi.major.axis"]) / 1000, f * float(r["LastOfSemi.minor.axis"]) / 1000, math.radians(float(r["LastOfEllipse.orientation"])))
        kd = kind(real, "S")
        print(" %s, %d positions" % (name, sum(isinstance(k, tuple) for W in kd.values() for v in W.values() for k in v)))
        report(page, D.doses(page, real, kd, pool, random.Random(5), 100, None), dict(average=.05), None)
