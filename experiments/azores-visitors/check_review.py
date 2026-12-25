"""Reviewer's recount for T-2777. The counting part was written from plan.md before visitors.py and check.py were read.
After reading them two readings of the plan were changed to the author's: the mirror keeps the same arrivals (first version:
days after which the visitor stayed away), and comparison days for dolphins are also free of the main visitors.
The first version is still shown as "last days of visits". The section on the zero point was added after the score was known.

python3 -I check_review.py MONICET_FOLDER FUTURISMO_FOLDER
Each folder holds event.txt and occurrence.txt. Needs the standard library only.
"""
import csv, math, random, sys
from bisect import bisect_left
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta

csv.field_size_limit(10 ** 9)
ZERO = 1.035            # plan: all expected numbers raised by 3.5%
SPERM = "Physeter macrocephalus"


def table(folder, name):
    with open(f"{folder}/{name}.txt", encoding="utf8", newline="") as f:
        yield from csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)


def place(lon):
    return "Sao Miguel" if lon > -26.4 else "Terceira" if lon > -27.7 else "Pico and Faial"


def km(a, b):
    y = (a[0] - b[0]) * 111.2
    x = (a[1] - b[1]) * 111.2 * math.cos(math.radians((a[0] + b[0]) / 2))
    return math.hypot(x, y)


def trips(folder):
    """trip number -> dates, places, encounters (time, position), kinds, firms. The trip is taken from the encounter's number."""
    out = defaultdict(lambda: dict(dates=set(), places=set(), enc=[], kinds=set(), firms=set()))
    for e in table(folder, "event"):
        t = out[e["eventID"].split(":")[0]]
        parts = e["eventDate"].split("/")
        t["dates"] |= {p[:10] for p in parts}
        t["places"].add(place(float(e["decimalLongitude"])))
        if ":" in e["eventID"]:
            clock = datetime.fromisoformat(parts[0]) if "T" in parts[0] else None
            t["enc"].append((parts[0][:10], clock, (float(e["decimalLatitude"]), float(e["decimalLongitude"]))))
    for o in table(folder, "occurrence"):
        t = out[o["eventID"].split(":")[0]]
        t["kinds"].add(o["scientificName"])
        t["firms"].add(o["recordedBy"])
    return out


def load(mon, fut):
    m, f = trips(mon), trips(fut)
    by_date = defaultdict(list)
    for t in f.values():
        for d, c, p in t["enc"]:
            if c: by_date[d].append((c, p))
    firm = {k for k, t in m.items() if any("Futurismo" in x for x in t["firms"])}
    double = {k for k in firm if any(c and abs((c - c2).total_seconds()) <= 600 and km(p, p2) <= 2
                                     for d, c, p in m[k]["enc"] for c2, p2 in by_date[d])}
    print(f"trips: MONICET {len(m)}, Futurismo {len(f)}; MONICET trips of the firm Futurismo {len(firm)}, doubles {len(double)}")
    days, bad = defaultdict(list), 0
    for src in (m, f):
        for k, t in src.items():
            if src is m and k in double: continue
            if len(t["dates"]) > 1 or len(t["places"]) > 1:
                bad += 1; continue
            days[next(iter(t["places"])), date.fromisoformat(next(iter(t["dates"])))].append(t["kinds"])
    print(f"left out for two dates or places {bad}; days with trips",
          dict(Counter(p for p, _ in days)))
    return days


def is_pilot(k): return k.startswith("Globicephala")
def is_false(k): return k == "Pseudorca crassidens"
def is_main(k): return is_pilot(k) or is_false(k)


class Study:
    def __init__(self, days):
        self.n = {k: len(v) for k, v in days.items()}
        self.pm = {k: any(SPERM in t for t in v) for k, v in days.items()}
        self.kinds = {k: set().union(*v) for k, v in days.items()}
        self.places = sorted({p for p, _ in days})
        self.dates = {p: sorted(d for q, d in days if q == p) for p in self.places}

    def window(self, p, d, sign, n=3):
        return [(p, d + timedelta(sign * i)) for i in range(1, n + 1) if (p, d + timedelta(sign * i)) in self.n]

    def cls(self, p, d, sign):
        w = self.window(p, d, sign)
        if not w: return None
        s = sum(self.pm[x] for x in w) / len(w)
        return 0 if s == 0 else 1 if s <= .5 else 2

    def setup(self, visitor, other=None, last=False):
        """days with the visitor; arrivals; days that can serve as comparison. last: days after which the visitor stayed away 3 days"""
        met = {k for k, s in self.kinds.items() if any(map(visitor, s))}
        block = {k for k, s in self.kinds.items() if other and any(map(other, s))}
        side = 1 if last else -1
        ok = {k for k in self.n if not any(x in met or x in block for x in self.window(*k, side)) and k not in block}
        return met, ok & met, ok - met

    def pool(self, comp, p, d, c, back, on, near, far):
        """comparison days: same class of before; if under 5, any with sperm whales before"""
        near_by = [(p, d + timedelta(i)) for i in range(-far, far + 1) if abs(i) >= near]
        q = [x for x in near_by if x in comp and self.window(*x, on)]
        like = [x for x in q if self.cls(*x, back) == c]
        if len(like) < 5: like = [x for x in q if self.cls(*x, back)]
        return like

    def score(self, visitor, other=None, mirror=False, last=False, zero=ZERO, near=7, far=30, drop_visitor=False, tail=True):
        """Rows: place, day, expected, seen."""
        met, arr, comp = self.setup(visitor, other, last)
        back, on = (1, -1) if mirror else (-1, 1)
        count, rows = Counter(), []
        for p, d in sorted(arr):
            count["arrivals"] += 1
            c = self.cls(p, d, back)
            if c is None: count["no trip before"] += 1; continue
            if c == 0: count["no sperm whale before"] += 1; continue
            after = [x for x in self.window(p, d, on) if not (drop_visitor and x in met)]
            if not after: count["no trip after"] += 1; continue
            like = self.pool(comp, p, d, c, back, on, near, far)
            if len(like) < 5: count["under 5 comparison days"] += 1; continue
            rows.append((p, d, after, like))
        weight = self.weights(comp, tail)
        out = []
        for p, d, after, like in rows:
            seen_c = wt_c = 0
            for q in like:
                for x in self.window(*q, on):
                    if drop_visitor and x in met: continue
                    seen_c += self.pm[x]; wt_c += weight(x)
            exp = zero * sum(weight(x) for x in after) * seen_c / wt_c if wt_c else 0.
            out.append((p, d, exp, sum(self.pm[x] for x in after)))
        count["scored"] = len(out)
        return out, count

    def weights(self, comp, tail=True):
        """Share of comparison days at a place, by number of trips, that had sperm whales; a tail under 30 days joins its neighbour."""
        lut = {}
        for p in self.places:
            tot, hit = Counter(), Counter()
            for x in comp:
                if x[0] == p: tot[self.n[x]] += 1; hit[self.n[x]] += self.pm[x]
            bins, a, h = [], 0, 0
            for n in range(1, max(tot, default=1) + 1):
                a += tot[n]; h += hit[n]
                if a >= 30: bins.append([n, a, h]); a = h = 0
            if a and bins and tail: bins[-1][1] += a; bins[-1][2] += h; bins[-1][0] = 99
            elif a: bins.append([99, a, h])
            bins[-1][0] = 99
            lut[p] = ([b[0] for b in bins], [max(b[2] / b[1], 1e-6) for b in bins])
        return lambda x: lut[x[0]][1][bisect_left(lut[x[0]][0], self.n[x])]


def missing(rows):
    e = sum(r[2] for r in rows)
    return 1 - sum(r[3] for r in rows) / e if e else float("nan")


def months(rows):
    g = defaultdict(lambda: [0., 0.])
    for p, d, e, s in rows: g[d.year, d.month][0] += e; g[d.year, d.month][1] += s
    return g


def draws(sets, n=4000, seed=5):
    """The same drawn months for every set of rows; returns a list of missing shares for each set."""
    r, gs = random.Random(seed), [months(x) for x in sets]
    keys = sorted(set().union(*gs)); out = [[] for _ in gs]
    for _ in range(n):
        pick = r.choices(keys, k=len(keys))
        for g, o in zip(gs, out):
            e = sum(g[k][0] for k in pick if k in g); s = sum(g[k][1] for k in pick if k in g)
            o.append(1 - s / e if e else float("nan"))
    return out


def q(v, p):
    v = sorted(x for x in v if x == x); return v[min(len(v) - 1, max(0, round(p * (len(v) - 1))))]


def show(name, rows, count=None):
    d = draws([rows])[0]
    print(f"{name:46s} arrivals {len(rows):3d} expected {sum(r[2] for r in rows):6.1f} seen {sum(r[3] for r in rows):3d}"
          f" missing {missing(rows):+.3f} ({q(d,.025):+.3f}, {q(d,.975):+.3f})")
    if count: print("   ", dict(sorted(count.items())))


def zero_point(st, name, visitor, other=None, n=2000, seed=7):
    """Made-up arrivals, expected numbers NOT raised. Each day that could be drawn has a fixed expected and seen number.
    any: a random comparison day 7 to 30 days from each arrival, the way that gave 3.5%.
    alike: the same, but with the class (after: of the days before; mirror: of the days after) of a scored arrival."""
    met, arr, comp = st.setup(visitor, other); weight = st.weights(comp); r = random.Random(seed)
    for label, back, on in (("after", -1, 1), ("mirror", 1, -1)):
        val = {}
        def value(x):
            if x not in val:
                val[x] = None; c = st.cls(*x, back)
                if c and st.window(*x, on):
                    like = st.pool(comp, *x, c, back, on, 7, 30)
                    if len(like) >= 5:
                        w = [y for q in like for y in st.window(*q, on)]
                        val[x] = (sum(map(weight, st.window(*x, on))) * sum(st.pm[y] for y in w) / sum(map(weight, w)), sum(st.pm[y] for y in st.window(*x, on)))
            return val[x]
        obs = missing(st.score(visitor, other, mirror=on < 0, zero=1.)[0])
        for way in ("any", "alike"):
            menus = []
            for p, d in sorted(arr):
                q = [(p, d + timedelta(i)) for i in range(-30, 31) if abs(i) >= 7 and (p, d + timedelta(i)) in comp]
                if way == "alike":
                    c = st.cls(p, d, back)
                    if not c or not value((p, d)): continue
                    q = [x for x in q if st.cls(*x, back) == c and value(x)]
                if q: menus.append(q)
            out, zero_out, size = [], 0, 0
            for k in range(n):
                rows = [(x[0], x[1], *value(x)) for x in {r.choice(m) for m in menus} if value(x)]
                out.append(missing(rows)); size += len(rows) / n
                if k < 300:
                    b = draws([rows], 500, k)[0]; zero_out += (q_(b, .025) > 0 or q_(b, .975) < 0) / 300
            mean = sum(out) / n; sd = (sum((x - mean) ** 2 for x in out) / n) ** .5
            print(f"  {name:28s} {label:6s} {way:5s} sets of {size:4.0f}  mean missing {mean:+.3f} sd {sd:.3f}; real {obs:+.3f}, less the mean {obs - mean:+.3f};"
                  f" as far from the mean, either side {sum(abs(x - mean) >= abs(obs - mean) for x in out) / n:.3f}; 95% range leaves out 0 in {zero_out:.2f}")


q_ = q

if __name__ == "__main__":
    st = Study(load(*sys.argv[1:3]))
    main, c = st.score(is_main); show("pilot or false killer whales, after", main, c)
    print("    by place", dict(Counter(r[0] for r in main)), "months", len(months(main)),
          "days looked at", sum(len(st.window(p, d, 1)) for p, d, _, _ in main))
    back, c = st.score(is_main, mirror=True); show("  mirror, before", back, c)
    a, b = draws([main, back]); diff = [x - y for x, y in zip(a, b)]
    print(f"    after minus mirror {missing(main)-missing(back):+.3f} (90% {q(diff,.05):+.3f}, {q(diff,.95):+.3f})")
    loo = [missing([r for r in main if r[0] != p]) for p in st.places] + [missing([r for r in main if r[1].year != y]) for y in {r[1].year for r in main}]
    print(f"    without one place or year {min(loo):+.3f} to {max(loo):+.3f}")
    show("  visitor days not counted", st.score(is_main, drop_visitor=True)[0])
    show("  without the 3.5% zero point", st.score(is_main, zero=1.)[0])
    show("pilot whales alone", st.score(is_pilot)[0]); show("false killer whales alone", st.score(is_false)[0])
    show("last days of visits, before them (first version)", st.score(is_main, mirror=True, last=True)[0])
    risso, striped = (lambda k: k == "Grampus griseus"), (lambda k: k == "Stenella coeruleoalba")
    baleen = lambda k: k in ("Balaenoptera physalus", "Balaenoptera musculus", "Balaenoptera borealis")
    ris, c = st.score(risso, is_main); show("Risso's dolphins, after", ris, c)
    show("  mirror, before", st.score(risso, is_main, mirror=True)[0])
    a, b = draws([main, ris]); diff = [x - y for x, y in zip(a, b)]
    print(f"    main visitors minus Risso's {missing(main)-missing(ris):+.3f} (90% {q(diff,.05):+.3f}, {q(diff,.95):+.3f})")
    show("striped dolphins, after", st.score(striped, is_main)[0])
    show("fin, blue or sei whales, after", st.score(baleen, is_main)[0])
    print("\nADDED AFTER THE SCORE WAS KNOWN")
    show("last trip numbers not joined (plan as written)", st.score(is_main, tail=False)[0])
    rb = st.score(risso, is_main, mirror=True)[0]; ba = st.score(baleen, is_main)[0]
    a, b, x, y, z = draws([main, back, ris, rb, ba])
    for name, v, w in (("main minus Risso's, before the arrival", missing(back) - missing(rb), [i - j for i, j in zip(b, y)]),
                       ("main minus Risso's, after less before", missing(main) - missing(back) - missing(ris) + missing(rb), [i - j - k + l for i, j, k, l in zip(a, b, x, y)]),
                       ("main minus fin, blue or sei whales, after", missing(main) - missing(ba), [i - j for i, j in zip(a, z)])):
        print(f"{name:46s} {v:+.3f} (90% {q(w,.05):+.3f}, {q(w,.95):+.3f})")
    print("\nTHE ZERO POINT (added after the score was known)")
    for name, v, o in (("pilot or false killer whales", is_main, None), ("Risso's dolphins", risso, is_main), ("striped dolphins", striped, is_main), ("fin, blue or sei whales", baleen, is_main)):
        zero_point(st, name, v, o)
