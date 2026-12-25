"""Review of T-2766 by a second agent. Written from plan.md. Nothing is taken from measure.py, dose.py, after.py or check.py.
The score of T-2418 is written anew here (and tested against the published 117 losses, 38 meetings, 719 watched days).
T-2496 and T-2551 are scored with the pages' own programs, as the plan says.

  python3 -I review_check.py REPO INPUTS DIVER.csv PART...    parts: errors dose st15 low bahamas wild diver

Standard library only.
"""
import bisect, collections, csv, datetime as dt, glob, importlib.util, itertools, math, random, statistics as st, sys

repo, folder, diver_csv, parts = sys.argv[1], sys.argv[2].rstrip("/"), sys.argv[3], sys.argv[4:]
GPS, ARGOS = (glob.glob(folder + "/irvine-gom*/*" + n)[0] for n in ("GPS_data.csv", "Argos_data.csv"))
SWSS, GOC, BAH = (folder + p for p in ("/swss-obis/swss.csv", "/irvine-goc-gps/gps.csv", "/joyce-bahamas-4989990/ARGOS.csv"))


def module(path):
    s = importlib.util.spec_from_file_location(path.split("/")[-1][:-3], repo + "/experiments/" + path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def when(text, fmt=None):
    d = dt.datetime.strptime(text, fmt) if fmt else dt.datetime.fromisoformat(text[:19])
    return d.replace(tzinfo=dt.timezone.utc).timestamp() / 86400


def rows(path):
    return list(csv.DictReader(open(path, encoding="latin-1")))


def way(a, b):
    """km east, km north from a to b, both (lat, lon)"""
    k = 6371 * math.pi / 180
    return k * (b[1] - a[1]) * math.cos(math.radians((a[0] + b[0]) / 2)), k * (b[0] - a[0])


def km(a, b):
    return math.hypot(*way(a, b))


def share(v, x):
    return 100 * sum(i > x for i in v) / len(v)


# ------------------------------------------------------------------ errors against GPS
usable = lambda r: r["visible"] == "true" and r["manually-marked-outlier"] != "true" and r["location-lat"]
fixes = collections.defaultdict(list)                       # whale, year -> (day, place, satellites)
for r in rows(GPS):
    if usable(r):
        fixes[r["individual-local-identifier"], r["timestamp"][:4]].append((when(r["timestamp"]), (float(r["location-lat"]), float(r["location-long"])), int(r["gps:satellite-count"])))
found = []                                                  # tag kind, class, (east, north)
second = collections.defaultdict(lambda: collections.defaultdict(list))
for v in fixes.values():
    v.sort()
good = {w: [f for f in v if f[2] >= 5] for w, v in fixes.items()}
times = {w: [f[0] for f in v] for w, v in good.items()}
for r in rows(ARGOS):
    if not usable(r):
        continue
    w, t, p = (r["individual-local-identifier"], r["timestamp"][:4]), when(r["timestamp"]), (float(r["location-lat"]), float(r["location-long"]))
    tag = "ST15" if "ST15" in r["tag-local-identifier"] else "MK10"
    if r["argos:lc"] in "0123":
        second[w][tag].append((t, p))
    g = good.get(w)
    if not g:
        continue
    i = bisect.bisect_left(times[w], t)
    around = g[max(0, i - 1):i + 1]
    if len(around) == 2 and around[1][0] - around[0][0] <= 1 / 24:
        f = (t - around[0][0]) / (around[1][0] - around[0][0])
        q = tuple(a + f * (b - a) for a, b in zip(around[0][1], around[1][1]))
    else:
        n = min(around, key=lambda x: abs(x[0] - t))
        if abs(n[0] - t) > 20 / 1440:
            continue
        q = n[1]
    found.append((tag, r["argos:lc"], way(q, p)))
size = lambda e: math.hypot(*e)


def pools(keep=("MK10", "ST15")):
    P = {c: [e for k, l, e in found if l == c and k in keep] for c in "0123"}
    P["S+"] = [e for c in "123" for e in P[c] if size(e) < 100]
    P["S-"] = P["0"]
    for n in (4, 5, 6):
        P["G%d" % n] = [max(0.0, km(a[1], b[1]) - 144 * (b[0] - a[0])) for v in fixes.values() for a, b in zip(v, v[1:])
                        if b[0] - a[0] < 20 / 1440 and (min(a[2], b[2]) == n or n == 6 and min(a[2], b[2]) > 6)]
    return P


def error(kind, P, rng):
    if isinstance(kind, float):
        return rng.gauss(0, kind), rng.gauss(0, kind)
    if kind == "S":
        return rng.choice(P["S+" if rng.random() < .5 else "S-"])
    if kind[0] == "G":
        if rng.random() < .5:
            return 0.0, 0.0
        r, a = rng.choice(P[kind]), rng.uniform(0, 2 * math.pi)
        return r * math.cos(a), r * math.sin(a)
    return rng.choice(P[kind])


kind_of = {}                                                # (day, lat, lon) -> kind
for path in (GPS, GOC, ARGOS):
    for r in rows(path):
        if r["location-lat"]:
            kind_of[when(r["timestamp"]), float(r["location-lat"]), float(r["location-long"])] = r["argos:lc"] if path == ARGOS else "G%d" % max(4, min(6, int(r["gps:satellite-count"] or 4)))
for r in rows(BAH):
    kind_of[when(r["Date"], "%m/%d/%y %H:%M"), float(r["LastOfLatitude"]), float(r["LastOfLongitude"])] = r["Class"]


def blur(data, P, rng, wild=0.0, flat=None, measured=True):
    """Every position with one further error. wild: share of positions thrown off by 50 km on each axis. flat: km on each axis instead."""
    out = {}
    for y, W in data.items():
        out[y] = {}
        for w, v in W.items():
            new = []
            for p in v:
                e, n = 0.0, 0.0
                if flat:
                    e, n = rng.gauss(0, flat), rng.gauss(0, flat)
                elif measured:
                    e, n = error(p[3] if str(y)[0] == "A" else kind_of.get(tuple(p[:3]), "S"), P, rng)
                if wild and rng.random() < wild:
                    e, n = e + rng.gauss(0, 50), n + rng.gauss(0, 50)
                new.append((p[0], p[1] + n / 111.2, p[2] + e / 111.2 / math.cos(math.radians(p[1]))) + tuple(p[3:]))
            out[y][w] = new
    return out


# ------------------------------------------------------------------ T-2418, written anew
class Lost:
    """Which two positions make a joint day depends on the times only, so it is found once."""

    def __init__(self, data):
        self.pairs = [(y, a, b) for y in sorted(data) for a, b in itertools.combinations(sorted(data[y]), 2)]
        self.days = {}
        for y, a, b in self.pairs:
            A, B = [p[0] for p in data[y][a]], [p[0] for p in data[y][b]]
            for d in range(-6, 7):
                best = {}
                for i, t in enumerate(A):
                    k = bisect.bisect_left(B, t - 12 * d)
                    for j in (k - 1, k):
                        if 0 <= j < len(B):
                            gap = abs(B[j] - t + 12 * d)
                            if gap <= 2.5 / 24 and (math.floor(t) not in best or gap < best[math.floor(t)][0]):
                                best[math.floor(t)] = gap, t, i, j
                self.days[y, a, b, d] = [best[k][1:] for k in sorted(best)]

    @staticmethod
    def follow(obs, need, span):
        lost = met = watched = close = 0
        together, since, far, before = False, None, [], None
        for t, d in obs:
            if before is not None and t - before > 30:
                together, since, far = False, None, []
            before = t
            if since is not None and t - since > 60:
                since = None
            if since is not None:
                watched += 1
                met += d <= 16
            if d <= 16:
                together, since, far = True, None, []
                close += 1
            elif together:
                far = far + [t] if d > 40 else []
                if len(far) >= need and t - far[0] >= span:
                    lost, together, since, far = lost + 1, False, t, []
        return lost, met, watched, close

    def score(self, data, draws=199, seed=1):
        T, U = {}, {}
        for y, a, b in self.pairs:
            A, B = data[y][a], data[y][b]
            for d in range(-6, 7):
                obs = [(t, km(A[i][1:3], B[j][1:3])) for t, i, j in self.days[y, a, b, d]]
                T[y, a, b, d], U[y, a, b, d] = self.follow(obs, 2, 0), self.follow(obs, 4, 14)
        out = []
        for X in (T, U):
            true = [sum(X[p + (0,)][i] for p in self.pairs) for i in range(4)]
            rng, m, w, rates = random.Random(seed), 0, 0, []
            for _ in range(draws):
                c = collections.defaultdict(lambda: rng.randrange(7))
                q = [X[y, a, b, c[y, a] - c[y, b]][1:3] for y, a, b in self.pairs if c[y, a] != c[y, b]]
                i, j = sum(x[0] for x in q), sum(x[1] for x in q)
                m, w = m + i, w + j
                rates.append(i / j if j else 0)
            rate = true[1] / true[2] if true[2] else 0
            out.append((rate / (m / w), (1 + sum(r >= rate for r in rates)) / (1 + draws), true, m / w * true[2]))
        (r, p, true, by), (r2, p2, _, _) = out
        word = ("YES" if p2 <= .05 else "ONLY SHORT") if p <= .025 else "NO" if r <= 1.25 and by >= 10 else "UNDECIDED"
        return dict(ratio=r, word=word, true=true, by=by)


def told(name, S, keys):
    f = lambda v: "%.2f (%.2f to %.2f)" % (st.mean(v), sorted(v)[int(.05 * len(v))], sorted(v)[int(.95 * len(v))])
    print("  %-46s" % name, "; ".join("%s %s" % (k, f([s[k] for s in S if k in s])) for k in keys), dict(collections.Counter(s["word"] for s in S)), flush=True)


L, P2, N3 = module("lost-and-found/lost.py"), module("passing-strangers/passing.py"), module("next-collection/nextsea.py")
gulf = P2.load(SWSS, GPS, ARGOS)
seas = N3.load(folder)
lost = Lost(gulf)


def page2(data, draws=1000):
    _, S, C, _ = P2.prepare(data)
    P2.real(S + C)
    d = P2.decide(S, C, random.Random(1), draws)
    return dict(strangers=d["strangers"], companions=d["companions"], gap=d["companions"] - d["strangers"], word=d["verdict"])


def page3(data):
    R, _, _ = N3.steps(data)
    v, a, _ = N3.decide(N3.collect(N3.meetings(R), N3.comparison(data)[0]))
    return dict(average=math.tanh(a[0]), word=v) if a else dict(word=v)


PAGES = (("T-2418", gulf, lambda d: lost.score(d, 999), ("ratio",)), ("T-2496", gulf, page2, ("strangers", "companions", "gap")), ("T-2551", seas, page3, ("average",)))
P = pools()

if "errors" in parts:
    print("ERRORS")
    for tag in ("MK10", "ST15"):
        v = [size(e) for k, c, e in found if k == tag and c in "0123"]
        print("  %s classes 0 to 3: %d, median %.1f, 95%% %.1f, over 16 km %.1f%%, over 40 km %.1f%%" % (tag, len(v), st.median(v), sorted(v)[int(.95 * len(v))], share(v, 16), share(v, 40)))
    for name, c in (("the half drawn from classes 1 to 3", "123"), ("the half drawn from class 0", "0")):
        n = collections.Counter(k for k, l, e in found if l in c and size(e) < 100)
        print("  pool for 2002 to 2005, %s: %s, so ST15 makes %.0f%% of it" % (name, dict(n), 100 * n["ST15"] / sum(n.values())))
    apart = []
    for w, d in sorted(second.items()):
        if d["ST15"]:
            B = sorted([f[:2] for f in fixes[w]] + d["MK10"])
            tb, best = [b[0] for b in B], {}
            for t, p in sorted(d["ST15"]):
                i = bisect.bisect_left(tb, t)
                for b in B[max(0, i - 1):i + 1]:
                    if abs(b[0] - t) <= 2.5 / 24 and (int(t) not in best or abs(b[0] - t) < best[int(t)][0]):
                        best[int(t)] = abs(b[0] - t), km(p, b[1])
            apart += [x[1] for x in best.values()]
    print("  two tags on one whale: %d days, median %.1f km, over 16 km %.1f%%, over 40 km %.1f%%" % (len(apart), st.median(apart), share(apart, 16), share(apart, 40)))
    real = lost.score(gulf, 999)
    print("  T-2418 as published: ratio %.2f, losses, meetings, watched, days together %s" % (real["ratio"], real["true"]))
    print("  no false loss in %d days: up to %.1f%% of days are possible (95%%). On %d days together that would be up to %.0f of the %d losses" % (
        len(apart), 100 * (1 - .05 ** (1 / len(apart))), real["true"][3], (1 - .05 ** (1 / len(apart))) * real["true"][3], real["true"][0]))
    v = []
    for y in range(2002, 2006):
        for t in gulf[y].values():
            v += [km(a[1:3], b[1:3]) for i, a in enumerate(t) for b in t[i + 1:i + 40] if 0 < b[0] - a[0] <= 3 / 24]
    print("  2002 to 2005, two positions of one whale within 3 hours: %d pairs, %d over 16 km. This says nothing about the rough classes:" % (len(v), sum(x > 16 for x in v)))
    print("    the team kept only one of two positions within 4 hours if one was below class 1 (report of 2008, page 103, step 3)")
    n = collections.Counter(r["argos:lc"] for r in rows(ARGOS) if usable(r) and "ST15" in r["tag-local-identifier"])
    low = n["0"] + n["A"] + n["B"]
    print("  all positions of the ST15 tags of 2011 by class:", dict(sorted(n.items())), "- of those below class 1, class 0 is %.0f%%, A %.0f%%, B %.0f%%" % tuple(100 * n[c] / low for c in "0AB"))

if "dose" in parts:
    print("ONE MORE DOSE, 100 tables, other seed")
    for name, data, f, keys in PAGES:
        rng = random.Random(20261225)
        told(name + " as published", [f(data)], keys)
        S = [f(blur(data, P, rng)) for _ in range(100)]
        told(name + " one more dose", S, keys)

if "st15" in parts:
    print("2002 TO 2005 FROM THE 35 ST15 POSITIONS ALONE, 60 tables")
    Q = pools(("ST15",))
    Q = dict(P, **{"S+": Q["S+"], "S-": Q["S-"]})
    for name, data, f, keys in PAGES[:2]:
        rng = random.Random(3)
        told(name, [f(blur(data, Q, rng)) for _ in range(60)], keys)

# The report of 2008 (pages 103 and 104) calls classes 0, A, B, Z and X "low quality", filters them together by speed, and names
# no class that was left out. Half of the kept positions were below class 1. The plan takes all of these for class 0.
def low_pool(b_from):
    Q = {c: [e for k, l, e in found if l == c and size(e) < 100 and (c != "B" or k == b_from)] for c in "0AB"}
    rng = random.Random(9)
    return dict(P, **{"S-": [rng.choice(Q[c]) for c in rng.choices("0AB", (72, 21, 59), k=20000)]})


if "low" in parts:
    print("IF THE POSITIONS OF 2002 TO 2005 BELOW CLASS 1 WERE CLASSES 0, A AND B IN THE SHARES OF THE ST15 TAGS OF 2011 (72, 21, 59)")
    clock = {y: {w: [p[0] for p in v] for w, v in W.items()} for y, W in gulf.items()}
    for b_from in ("ST15", "MK10"):
        Q = low_pool(b_from)
        x = [size(error("S", Q, random.Random(i))) for i in range(20000)]
        print("  class B errors from the %s tags. Drawn errors: median %.1f km, over 16 km %.0f%%, over 40 km %.1f%%" % (b_from, st.median(x), share(x, 16), share(x, 40)))
        for name, kw in (("groups never part", dict(stays=True)), ("whales part and meet by accident", {})):
            rng, true, seen = random.Random(11), [], []
            for _ in range(60):
                w = L.made_up(rng, clock, **kw)
                true.append(lost.score(w))
                seen.append(lost.score(blur(w, Q, rng)))
            told("made up, %s, exact" % name, true, ("ratio",))
            told("  the same with one dose", seen, ("ratio",))
            print("     losses %.0f, with one dose %.0f" % tuple(st.mean(s["true"][0] for s in z) for z in (true, seen)), flush=True)
        for name, data, f, keys in PAGES:
            rng = random.Random(3)
            told(name + ", real table, one more dose", [f(blur(data, Q, rng)) for _ in range(60)], keys)

if "bahamas" in parts:
    # point 2 of @DenisSergeevitch's review of 24 December: errors off the Bahamas from the satellite company's own ellipses
    print("BAHAMAS: ERRORS FROM THE SATELLITE COMPANY'S OWN ELLIPSES, beside the same ellipses in the Gulf of Mexico")
    half = lambda a, b: math.hypot(float(a), float(b)) / 1000
    G, B, true, oval = collections.defaultdict(list), collections.defaultdict(list), collections.defaultdict(list), {}
    for r in rows(ARGOS):
        if usable(r) and r["argos:lc"] in "0123" and r["argos:semi-major"]:
            G[r["argos:lc"]].append(half(r["argos:semi-major"], r["argos:semi-minor"]))
    for k, c, e in found:
        if c in "0123" and size(e) < 100:
            true[c].append(size(e))
    for r in rows(BAH):
        if r["Species"] == "Sperm whale" and r["Class"] in ("0", "1", "2", "3") and r["LastOfSemi.major.axis"] not in ("", "NA"):
            B[r["Class"]].append(half(r["LastOfSemi.major.axis"], r["LastOfSemi.minor.axis"]))
            oval[when(r["Date"], "%m/%d/%y %H:%M"), float(r["LastOfLatitude"]), float(r["LastOfLongitude"])] = (
                float(r["LastOfSemi.major.axis"]) / 1000, float(r["LastOfSemi.minor.axis"]) / 1000, math.radians(float(r["LastOfEllipse.orientation"])), r["Class"])
    allb = [x for v in B.values() for x in v]
    print("  Bahamas, all classes: over 16 km %.0f%%, over 40 km %.0f%%" % (share(allb, 16), share(allb, 40)))
    for c in "3210":
        print("  class %s, median size of the ellipse: Bahamas %.1f km, Gulf %.1f km. True error in the Gulf against GPS: %.1f km" % (c, st.median(B[c]), st.median(G[c]), st.median(true[c])))
    fit = {c: st.median(true[c]) / st.median(G[c]) for c in "0123"}

    def ovals(data, rng, scale):
        out = {y: W for y, W in blur(data, P, rng).items()}
        for y in out:
            if y[0] == "B":
                out[y] = {}
                for w, v in data[y].items():
                    new = []
                    for p in v:
                        if tuple(p[:3]) in oval:
                            a, b, o, c = oval[tuple(p[:3])]
                            f = (fit[c] if scale else 1) / 2 ** .5             # the axes of the ellipse are 1.41 standard deviations
                            x, z = rng.gauss(0, a * f), rng.gauss(0, b * f)
                            e, n = x * math.sin(o) + z * math.cos(o), x * math.cos(o) - z * math.sin(o)
                        else:
                            e, n = error(kind_of[tuple(p[:3])], P, rng)
                        new.append((p[0], p[1] + n / 111.2, p[2] + e / 111.2 / math.cos(math.radians(p[1]))) + tuple(p[3:]))
                    out[y][w] = new
        return out
    for name, scale in (("ellipses as given", False), ("ellipses shrunk to the true errors of their class in the Gulf", True)):
        rng = random.Random(3)
        told("T-2551, one more dose, " + name, [page3(ovals(seas, rng, scale)) for _ in range(100)], ("average",))

if "wild" in parts:
    print("HOW MANY WILD POSITIONS (50 km on each axis) DOES IT TAKE?  60 made-up tables each, ratio of T-2418")
    clock = {y: {w: [p[0] for p in v] for w, v in W.items()} for y, W in gulf.items()}
    for name, kw in (("groups never part", dict(stays=True)), ("whales part and meet by accident", {})):
        for wild in (0, .01, .02, .05):
            rng, S, passed = random.Random(11), [], 0
            for _ in range(60):
                seen = blur(L.made_up(rng, clock, **kw), P, rng, wild)
                S.append(lost.score(seen))
                if wild == .05:
                    b = st.mean(lost.score(blur(seen, P, rng))["ratio"] for _ in range(20)) - S[-1]["ratio"]
                    passed += abs(b) <= .15
            told("%s, %.0f%% wild" % (name, 100 * wild), S, ("ratio",))
            if wild == .05:
                print("     the planned rule (one more dose changes the ratio by 0.15 at most) calls the number good in %d of 60" % passed, flush=True)

if "diver" in parts:
    print("DIVER: IS ONE OF THE TWO TAGS FAIR AND THE OTHER ROUGH?")
    D = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows(diver_csv):
        D[r["Tag"][-3:]][int(when(r["Date"]))].append((float(r["Start_Latitude"]), float(r["Start_Longitude"])))
    raw = collections.defaultdict(list)
    for r in rows(ARGOS):
        if usable(r) and r["argos:lc"] in "123" and "MK10" in r["tag-local-identifier"]:
            raw[r["individual-local-identifier"], r["timestamp"][:4]].append((when(r["timestamp"]), (float(r["location-lat"]), float(r["location-long"]))))
    for tag, whale, hour in (("008", "00845", 3), ("009", "05921", 0), ("013", "05655", -6)):
        w = next(k for k in good if k[0].endswith(whale) and k[1] == "2011")
        track = sorted([f[:2] for f in good[w]] + raw[w])

        def off(place, day, h):
            c = min(track, key=lambda f: abs(f[0] - day - h / 24))
            return km(c[1], place) if abs(c[0] - day - h / 24) <= 3 / 24 else None
        V = [[off(p, d, hour) for p in ps] for d, ps in D[tag].items() if len(ps) == 2 and off(ps[0], d, hour) is not None]
        flat, rng, sim = [x for v in V for x in v], random.Random(1), []
        for _ in range(4000):
            rng.shuffle(flat)
            q = list(zip(flat[::2], flat[1::2]))
            sim.append((st.median(map(min, q)), st.median(map(max, q))))
        f = lambda i: "%.0f (%.0f to %.0f)" % tuple(sorted(s[i] for s in sim)[k] for k in (2000, 200, 3799))
        print("  %s, %d dates: nearer %.0f, farther %.0f km. The same distances dealt into pairs at random: nearer %s, farther %s" % (
            tag, len(V), st.median(map(min, V)), st.median(map(max, V)), f(0), f(1)))
    w = next(k for k in good if k[0].endswith("05921") and k[1] == "2011")
    track = sorted([f[:2] for f in good[w]] + raw[w])
    A, B = {}, {}
    for d, ps in D["009"].items():
        if len(ps) == 2 and d in D["039"]:
            A[d], B[d] = sorted(ps, key=lambda p: km(p, D["039"][d][0]))
    for name, X in (("the tag also listed as 039", A), ("the other tag", B)):
        v = [km(c[1], p) for d, p in X.items() for c in [min(track, key=lambda f: abs(f[0] - d))] if abs(c[0] - d) <= 3 / 24]
        print("  009, told apart by number 039: %s is off by a median of %.0f km (%d dates)" % (name, st.median(v), len(v)))
    rng, v = random.Random(1), []
    for w, g in good.items():
        by = collections.defaultdict(list)
        for f in g:
            by[int(f[0])].append(f[1])
        v += [km(*rng.sample(x, 2)) for x in by.values() if len(x) > 1]
    print("  one whale by GPS, two moments of one date drawn at random: %d dates, median %.0f km apart, over 16 km %.0f%%" % (len(v), st.median(v), share(v, 16)))
    for sd in (14, 16):
        rng = random.Random(4)
        x = [math.hypot(rng.gauss(0, sd * 2 ** .5), rng.gauss(0, sd * 2 ** .5)) for _ in range(20000)]
        S = [lost.score(blur(gulf, P, rng, flat=sd)) for _ in range(40)]
        told("T-2418, %d km more on each axis (two tags then lie %.0f km apart)" % (sd, st.median(x)), S, ("ratio",))
