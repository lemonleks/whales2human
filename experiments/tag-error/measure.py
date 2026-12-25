"""How far off are the satellite positions behind T-2418, T-2496 and T-2551?  Errors only, no two whales are compared
except in part 5, where the errors themselves are.

  python3 -I measure.py REPO INPUTS [DIVER.csv]

REPO is this repository (the programs of the three pages are loaded unchanged), INPUTS the folder of T-2551.
Standard library only.
"""
import bisect, collections, csv, importlib.util, math, random, statistics as st, sys


def program(repo, path, name):
    spec = importlib.util.spec_from_file_location(name, repo.rstrip("/") + "/experiments/" + path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def pct(x, p):
    x = sorted(x)
    return x[min(len(x) - 1, int(p * len(x)))]


def tell(name, x):
    if len(x) < 3:
        print("  %-46s n %d" % (name, len(x)))
        return
    print("  %-46s n %4d  median %5.1f  68%% %5.1f  95%% %5.1f  99%% %5.1f  largest %4.0f km   over 16 km %4.1f%%, over 40 km %4.1f%%" % (
        name, len(x), st.median(x), pct(x, .68), pct(x, .95), pct(x, .99), max(x),
        100 * sum(i > 16 for i in x) / len(x), 100 * sum(i > 40 for i in x) / len(x)))


def gulf(N, folder):
    """{whale + year: {'gps': [...], 'ST15': [...], 'MK10': [...]}} of 2011 and 2013, every class of position"""
    out = collections.defaultdict(lambda: collections.defaultdict(list))
    for key in ("gps", "argos"):
        for r in csv.DictReader(open(folder + "/" + N.FILES[key][0])):
            if r["visible"] != "true" or r["manually-marked-outlier"] == "true" or not r["location-lat"]:
                continue
            w = r["individual-local-identifier"][-5:] + " " + r["timestamp"][:4]
            p = (N.day(r["timestamp"]), float(r["location-lat"]), float(r["location-long"]))
            if key == "gps":
                out[w]["gps"].append(p + (int(r["gps:satellite-count"]),))
            else:
                out[w]["ST15" if "ST15" in r["tag-local-identifier"] else "MK10"].append(p + (r["argos:lc"], r["argos:sat-id"]))
    for d in out.values():
        for v in d.values():
            v.sort()
    return out


def truth(g, tg, t):
    """Place by GPS (5 satellites or more): between two fixes at most an hour apart, else the nearest within 20 minutes."""
    i = bisect.bisect_left(tg, t)
    c = [g[k] for k in (i - 1, i) if 0 <= k < len(g)]
    if len(c) == 2 and 0 < c[1][0] - c[0][0] <= 1 / 24:
        f = (t - c[0][0]) / (c[1][0] - c[0][0])
        return (t, c[0][1] + f * (c[1][1] - c[0][1]), c[0][2] + f * (c[1][2] - c[0][2]))
    c = [x for x in c if abs(x[0] - t) <= 20 / 1440]
    return min(c, key=lambda x: abs(x[0] - t)) if c else None


def errors(N, G):
    """[(whale, tag, class, day, satellite, error east + i north in km)] of every Argos position with GPS beside it"""
    out = []
    for w, d in sorted(G.items()):
        g = [x for x in d["gps"] if x[3] >= 5]
        tg = [x[0] for x in g]
        for tag in ("MK10", "ST15"):
            for a in d.get(tag, []):
                b = truth(g, tg, a[0]) if g else None
                if b:
                    out.append((w, tag, a[3], a[0], a[4], N.shift(b, a)))
    return out


def himself(L, P, name, A, B, show=True):
    """One whale seen by two instruments, treated by the programs as if it were two whales."""
    A, B = sorted(x[:3] for x in A), sorted(x[:3] for x in B)
    obs = L.joint(A, B, [x[0] for x in B])
    loss, met, _, _ = L.story(obs)
    long_, _, _, _ = L.story(obs, *L.STRICT)
    rows, lost = P.steps({0: {"a": [x + (0,) for x in A], "b": [x + (0,) for x in B]}})
    P.real(rows)
    d = [x[1] for x in obs]
    if show and d:
        print("  %-24s %3d joint days, apart median %4.1f km, over 16 km %d, over 40 km %d; 'losses' of itself %d, lasting %d; %d steps, agreement with itself %s" % (
            name, len(d), st.median(d), sum(x > 16 for x in d), sum(x > 40 for x in d), loss, long_, len(rows), "%+.2f" % one(rows) if len(rows) > 2 else "-"))
    return d, loss, long_, rows


def one(rows):
    c = sum((x["u"] * x["v"].conjugate()).real for x in rows)
    n = math.sqrt(sum(abs(x["u"]) ** 2 for x in rows) * sum(abs(x["v"]) ** 2 for x in rows))
    return c / n if n else 0.0


def main():
    repo, folder = sys.argv[1], sys.argv[2].rstrip("/")
    L, P, N = (program(repo, p, n) for p, n in (("lost-and-found/lost.py", "lost"), ("passing-strangers/passing.py", "passing"),
                                                ("next-collection/nextsea.py", "nextsea")))
    G = gulf(N, folder)
    E = errors(N, G)
    print("1. Argos positions against GPS on the same whale at the same time, Gulf of Mexico 2011 and 2013")
    for tag in ("MK10", "ST15"):
        for lc in ("3", "2", "1", "0", "A", "B"):
            tell("%s tag, class %s%s" % (tag, lc, "" if lc in "0123" else " (not used by the pages)"), [abs(e[5]) for e in E if e[1] == tag and e[2] == lc])
        tell("%s tag, classes 0 to 3, as the pages use them" % tag, [abs(e[5]) for e in E if e[1] == tag and e[2] in "0123"])
    used = [e for e in E if e[2] in "0123"]
    x = [e[5] for e in used if abs(e[5]) < 100]
    print("  root mean square per axis, classes 0 to 3: east %.1f, north %.1f km (without %d beyond 100 km)" % (
        math.sqrt(st.mean(z.real ** 2 for z in x)), math.sqrt(st.mean(z.imag ** 2 for z in x)), len(used) - len(x)))
    print("  GPS against GPS less than 20 minutes apart, what is left after 6 km/h of swimming")
    for lo, hi in ((4, 4), (5, 5), (6, 12)):
        j = [max(0.0, abs(N.shift(a, b)) - (b[0] - a[0]) * 144) for d in G.values() for a, b in zip(d["gps"], d["gps"][1:])
             if b[0] - a[0] < 20 / 1440 and lo <= min(a[3], b[3]) <= hi]
        tell("%d to %d satellites" % (lo, hi), j)

    print("2. One whale, two instruments, put through the programs of T-2418 and T-2496 as if it were two whales")
    ok = lambda v: [x for x in v if x[3] in ("0", "1", "2", "3")]
    all_ = [], [], [], []
    for w, d in sorted(G.items()):
        if d.get("ST15"):
            r = himself(L, P, w + " second tag", ok(d["ST15"]), d["gps"] + ok(d["MK10"]))
            for a, b in zip(all_, r):
                a.extend(b if isinstance(b, list) else [b])
    tell("all five whales with two tags", all_[0])
    print("  'losses' %d, lasting %d; agreement with itself %+.2f in %d steps" % (sum(all_[1]), sum(all_[2]), one(all_[3]), len(all_[3])))
    all_ = [], [], [], []
    for w, d in sorted(G.items()):
        r = himself(L, P, w + " Argos, GPS", ok(d["MK10"]), d["gps"], False)
        for a, b in zip(all_, r):
            a.extend(b if isinstance(b, list) else [b])
    tell("Argos beside GPS on one tag, %d whales" % len(G), all_[0])
    print("  'losses' %d, lasting %d; agreement with itself %+.2f in %d steps" % (sum(all_[1]), sum(all_[2]), one(all_[3]), len(all_[3])))

    print("3. Do errors last? Likeness of two errors of one tag, by the time between them (classes 0 to 3, errors below 100 km)")
    by = collections.defaultdict(list)
    for e in used:
        if abs(e[5]) < 100:
            by[e[0], e[1]].append(e)
    for lo, hi in ((0, .5), (.5, 2), (2, 6), (6, 24), (24, 96)):
        z = [(a[5], b[5]) for v in by.values() for i, a in enumerate(v) for b in v[i + 1:] if lo / 24 < b[3] - a[3] <= hi / 24]
        c = sum((a * b.conjugate()).real for a, b in z) / math.sqrt(sum(abs(a) ** 2 for a, _ in z) * sum(abs(b) ** 2 for _, b in z))
        print("  %4.1f to %4.1f hours: %+.2f, %d pairs" % (lo, hi, c, len(z)))

    print("4. Do two whales placed by the same satellite at the same time share an error? Likeness of their errors")
    z = collections.defaultdict(list)
    for i, a in enumerate(used):
        for b in used[i + 1:]:
            if a[0] != b[0] and abs(a[5]) < 100 and abs(b[5]) < 100 and abs(a[3] - b[3]) < 15 / 1440:
                z["same satellite" if a[4] == b[4] else "another satellite"].append((a[5], b[5]))
    rng = random.Random(1)
    for k, v in sorted(z.items()):
        f = lambda v: sum((a * b.conjugate()).real for a, b in v) / math.sqrt(sum(abs(a) ** 2 for a, _ in v) * sum(abs(b) ** 2 for _, b in v))
        b = sorted(f(rng.choices(v, k=len(v))) for _ in range(2000)) if len(v) > 5 else [0] * 2000
        print("  %-20s %+.2f (%+.2f to %+.2f), %d pairs at most 15 minutes apart" % (k, f(v), b[50], b[1949], len(v)))

    print("5. The other tables")
    data = N.load(folder)
    gps = {y: {w: [x for x in v if x[3] == .1] for w, v in data[y].items()} for y in ("M2011", "M2013", "C2007", "C2008")}
    for name, Y in (("Gulf of Mexico 2002 to 2005", ("M2002", "M2003", "M2004", "M2005")), ("Bahamas", tuple(y for y in data if y[0] == "B")),
                    ("Gulf of California", ("C2007", "C2008"))):
        for lo, hi in ((0, 1), (1, 3), (3, 8)):
            v = [abs(N.shift(a, b)) for y in Y for t in data[y].values() for i, a in enumerate(t) for b in t[i + 1:i + 40] if lo / 24 < b[0] - a[0] <= hi / 24]
            tell("%s, way in %d to %d h" % (name, lo, hi), v)
    for lo, hi in ((0, 1), (1, 3), (3, 8)):
        v = [abs(N.shift(a, b)) for y in ("M2011", "M2013") for t in gps[y].values() for i, a in enumerate(t) for b in t[i + 1:i + 40] if lo / 24 < b[0] - a[0] <= hi / 24]
        tell("for comparison: GPS of 2011 and 2013, %d to %d h" % (lo, hi), v)
    for y in ("A2023", "A2024"):
        e = [math.sqrt(2) * x[3] for v in data[y].values() for x in v]
        tell("Azores %s, the model's own error, both axes" % y[1:], e)
    e = []
    for r in csv.DictReader(open(folder + "/" + N.FILES["bahamas"][0], encoding="latin-1")):
        if r["Species"] == "Sperm whale" and r["Class"] in ("0", "1", "2", "3") and r["LastOfSemi.major.axis"] not in ("", "NA"):
            e.append(math.hypot(float(r["LastOfSemi.major.axis"]), float(r["LastOfSemi.minor.axis"])) / 1000)
    tell("Bahamas, the satellite company's error ellipse", e)

    if len(sys.argv) > 3:
        print("6. The DIVER file of 2011: one position a day, no hour. Tag and hour are those that fit the GPS best, so the distances are too small rather than too large")
        diver(N, G, sys.argv[3])


def diver(N, G, path):
    R = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in csv.DictReader(open(path)):
        R[r["Tag"][-3:]][math.floor(N.day(r["Date"]))].append((0, float(r["Start_Latitude"]), float(r["Start_Longitude"])))
    pool = []
    both = {t: [abs(N.shift(*ps)) for ps in days.values() if len(ps) == 2] for t, days in sorted(R.items())}
    for t, v in both.items():
        if len(v) >= 5:
            tell("tag number %s gives two places on one date, apart" % t, v)
    tell("all of these", [x for v in both.values() for x in v if len(v) >= 5])
    known = {"008": "00845 2011", "009": "05921 2011", "013": "05655 2011"}
    tell("008, 009 and 013, two tags by the Movebank archive too", [x for t in known for x in both[t]])
    for t, w in known.items():
        g = sorted([x for x in G[w]["gps"] if x[3] >= 5] + [x for x in G[w]["MK10"] if x[3] in "123"])
        tg, best = [x[0] for x in g], None
        for h in range(-6, 31, 3):
            v = []
            for day, ps in R[t].items():
                i = bisect.bisect_left(tg, day + h / 24)
                c = [x for x in g[max(0, i - 1):i + 1] if abs(x[0] - day - h / 24) <= 3 / 24]
                if len(ps) == 2 and c:
                    q = min(c, key=lambda x: abs(x[0] - day - h / 24))
                    v.append(sorted(abs(N.shift(q, p)) for p in ps))
            m = [st.median(x[i] for x in v) for i in (0, 1)] if len(v) >= 5 else [999, 999]
            if best is None or sum(m) < sum(best[0]):
                best = m, h, len(v)
        print("  tag number %s against GPS and good Argos of whale %s, best hour %+d, %d dates: the nearer place is off by a median of %.1f km, the farther by %.1f km" % (
            t, w, best[1], best[2], *best[0]))
    for w, d in sorted(G.items()):
        if not w.endswith("2011"):
            continue
        g = [x for x in d["gps"] if x[3] >= 5]
        tg = [x[0] for x in g]
        best = None
        for tag, days in R.items():
            for h in range(-6, 31, 3):
                v = []
                for day, ps in days.items():
                    i = bisect.bisect_left(tg, day + h / 24)
                    c = [g[k] for k in (i - 1, i) if 0 <= k < len(g) and abs(g[k][0] - day - h / 24) <= 2 / 24]
                    if c:
                        v += [abs(N.shift(min(c, key=lambda x: abs(x[0] - day - h / 24)), p)) for p in ps]
                if len(v) >= 5 and (best is None or st.median(v) < best[0]):
                    best = (st.median(v), tag, h, v)
        if best:
            print("  whale %s, DIVER tag %s, best hour %+d" % (w, best[1], best[2]))
            tell("    DIVER against GPS", best[3])
            if best[0] < 30:
                pool += best[3]
    tell("all of these below a median of 30 km", pool)
    v = collections.defaultdict(list)
    for d in G.values():
        g = [x for x in d["gps"] if x[3] >= 5]
        for h in (6, 12):
            j = 0
            for a in g:
                while j < len(g) - 1 and g[j][0] < a[0] + h / 24:
                    j += 1
                if abs(g[j][0] - a[0] - h / 24) < .5 / 24:
                    v[h].append(abs(N.shift(a, g[j])))
    for h in v:
        tell("one whale by GPS, its own way in %d hours" % h, v[h])


if __name__ == "__main__":
    main()
