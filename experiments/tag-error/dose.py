"""Do errors of the satellite positions make, hide or shrink the results of T-2418, T-2496 and T-2551?

  python3 -I dose.py test  REPO INPUTS N   made-up whales on the real timetable, no real movement is used
  python3 -I dose.py score REPO INPUTS     the real tables with one, two and three further doses of the same error

The programs of the three pages are loaded unchanged. Rules and constants are explained in plan.md.
Standard library only.
"""
import collections, csv, math, os, random, statistics as st, sys

DOSES, REPS_TEST, REPS = (1, 2, 3), 5, 100
LIMIT = dict(ratio=.15, strangers=.10, companions=.10, gap=.10, average=.05)   # a change smaller than this does not matter


def here(name):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M = here("measure")


# ---------------------------------------------------------------- the measured errors
def kinds(N, folder):
    """{(day, lat, lon): kind of position}: G4, G5, G6 for GPS with that many satellites (6 = six or more), Argos class 0 to 3"""
    k = {}
    for key in ("gps", "argos", "goc"):
        for r in csv.DictReader(open(folder + "/" + N.FILES[key][0])):
            if r["location-lat"]:
                p = (N.day(r["timestamp"]), float(r["location-lat"]), float(r["location-long"]))
                k[p] = r["argos:lc"] if key == "argos" else "G%d" % max(4, min(6, int(r["gps:satellite-count"] or 4)))
    for r in csv.DictReader(open(folder + "/" + N.FILES["bahamas"][0], encoding="latin-1")):
        k[N.day(r["Date"], "%m/%d/%y %H:%M"), float(r["LastOfLatitude"]), float(r["LastOfLongitude"])] = r["Class"]
    return k


def pools(N, folder):
    G = M.gulf(N, folder)
    E = M.errors(N, G)
    out = {c: [e[5] for e in E if e[2] == c] for c in "0123"}
    out["good"] = [z for c in "123" for z in out[c] if abs(z) < 100]
    for lo, hi in ((4, 4), (5, 5), (6, 12)):
        out["G%d" % lo] = [max(0.0, abs(N.shift(a, b)) - (b[0] - a[0]) * 144) for d in G.values() for a, b in zip(d["gps"], d["gps"][1:])
                           if b[0] - a[0] < 20 / 1440 and lo <= min(a[3], b[3]) <= hi]
    return out


def draw(kind, pool, rng):
    """One error, east + i north in km. S = the filtered Argos positions of 2002 to 2005: half class 1 to 3, half class 0."""
    if isinstance(kind, float):                       # Azores: the model's own error per axis
        return complex(rng.gauss(0, kind), rng.gauss(0, kind))
    if kind == "S":
        return rng.choice(pool["good"] if rng.random() < .5 else pool["0"])
    if kind[0] == "G":                                # a jump between two fixes belongs to one of them
        r = rng.choice(pool[kind]) if rng.random() < .5 else 0.0
        a = rng.random() * 2 * math.pi
        return complex(r * math.cos(a), r * math.sin(a))
    return rng.choice(pool[kind])


def hurt(data, kind, pool, rng, times=1, last=0.0, common=0.0, jump=0.0):
    """The same tracks with `times` further errors on every position.
    last: errors of one whale stay the same for this many days. common: km of an error shared by all whales in one hour.
    jump: share of positions thrown off by about 50 km."""
    out, C = {}, {}
    for y, W in data.items():
        out[y] = {}
        for w, v in W.items():
            new, keep = [], {}
            for i, p in enumerate(v):
                e = 0j
                for n in range(times):
                    if last:
                        k = (n, int(p[0] // last))
                        if k not in keep:
                            keep[k] = draw(kind[y][w][i], pool, rng)
                        e += keep[k]
                    else:
                        e += draw(kind[y][w][i], pool, rng)
                if common:
                    k = (y, int(p[0] * 24))
                    if k not in C:
                        C[k] = complex(rng.gauss(0, common), rng.gauss(0, common))
                    e += C[k]
                if jump and rng.random() < jump:
                    e += complex(rng.gauss(0, 50), rng.gauss(0, 50))
                new.append((p[0], p[1] + e.imag / 111.2, p[2] + e.real / 111.2 / math.cos(math.radians(p[1]))) + tuple(p[3:]))
            out[y][w] = new
    return out


# ---------------------------------------------------------------- the three pages
class Lost:
    name, keys = "T-2418", ("ratio", "lasting")

    def __init__(self, repo):
        self.p = M.program(repo, "lost-and-found/lost.py", "lost")

    def load(self, N, folder):
        return self.p.load(*(folder + "/" + N.FILES[k][0] for k in ("swss", "gps", "argos")))

    def score(self, data, draws=199):
        L = self.p
        tb = {(y, k): [x[0] for x in v] for y in data for k, v in data[y].items()}
        t, s = {}, {}
        for y, a, b in L.pairs(data):                 # L.tables, twice, with the joint days found once
            t[y, a, b], s[y, a, b] = {}, {}
            for d in range(1 - L.STEPS, L.STEPS):
                j = L.joint(data[y][a], data[y][b], tb[y, b], d * L.STEP)
                t[y, a, b][d], s[y, a, b][d] = L.story(j), L.story(j, *L.STRICT)
        v, u = L.verdict(data, draws, t=t), L.verdict(data, draws, t=s)
        return dict(ratio=v["ratio"], lasting=u["ratio"], losses=v["loss"], meetings=v["meet"], accident=v["expected"], p=v["p"], word=L.word(v, u))


class Passing:
    name, keys = "T-2496", ("strangers", "companions", "gap")

    def __init__(self, repo):
        self.p = M.program(repo, "passing-strangers/passing.py", "passing")

    def load(self, N, folder):
        return self.p.load(*(folder + "/" + N.FILES[k][0] for k in ("swss", "gps", "argos")))

    def score(self, data, draws=200):
        P = self.p
        _, S, C, _ = P.prepare(data)
        if len({x["unit"] for x in S}) < 5 or len({x["unit"] for x in C}) < 5:
            return dict(word="TOO FEW")
        P.real(S + C)
        d = P.decide(S, C, random.Random(1), draws)
        return dict(strangers=d["strangers"], companions=d["companions"], gap=d["companions"] - d["strangers"], days=len({x["unit"] for x in S}), word=d["verdict"])


class Sea:
    name, keys = "T-2551", ("average",)

    def __init__(self, repo):
        self.p = M.program(repo, "next-collection/nextsea.py", "nextsea")

    def load(self, N, folder):
        return self.p.load(folder)

    def score(self, data, draws=None):
        N = self.p
        rows, _, _ = N.steps(data)
        col = N.collect(N.meetings(rows), N.comparison(data)[0])
        v, a, _ = N.decide(col)
        if a is None:
            return dict(word=v)
        out = dict(average=math.tanh(a[0]), lower=math.tanh(a[0] - a[3]), word=v)
        out.update({y: c[0] for y, c in col.items()})
        return out


# ---------------------------------------------------------------- made-up whales
def wander(rng, t0, t1, step, pull=.3):
    x, path = 0j, []
    for _ in range(int(t1 - t0) + 3):
        path.append(x)
        x = (1 - pull) * x + complex(rng.gauss(0, step), rng.gauss(0, step))
    return lambda t: path[int(t - t0)] * (1 - (t - t0) % 1) + path[int(t - t0) + 1] * ((t - t0) % 1)


def world(L, rng, real, **kw):
    """T-2418: exact positions of made-up whales at the real times. Groups, leaving and finding back: lost.py, unchanged."""
    times = {y: {w: [p[0] for p in v] for w, v in W.items()} for y, W in real.items()}
    return L.made_up(rng, times, **kw)


def herd(L, rng, real, group=5, own=3.0, place=0.0, speed=28.0, pull=.15):
    """T-2496 and T-2551: exact positions of made-up whales at the real times. Whales go in groups that never break up,
    and groups pass each other by accident. A group moves `speed` km a day on each axis, new every day, and is drawn back
    to the middle by `pull` a day, so whales of different groups come near each other. place: share of that movement
    that is common to all whales of the season. own: km a day on each axis by which a whale strays around its group."""
    out = {}
    for y, W in real.items():
        names = sorted(W)
        rng.shuffle(names)
        a, b = min(v[0][0] for v in W.values()), max(v[-1][0] for v in W.values())
        la, lo = (st.mean(v[0][i] for v in W.values()) for i in (1, 2))
        sea = wander(rng, a, b, speed * math.sqrt(place), pull)
        out[y] = {}
        for g in range(0, len(names), group):
            lead = wander(rng, a, b, speed * math.sqrt(1 - place), pull)
            for w in names[g:g + group]:
                me = wander(rng, a, b, own)
                z = [(p, sea(p[0]) + lead(p[0]) + me(p[0])) for p in W[w]]
                out[y][w] = [(p[0], la + e.imag / 111.2, lo + e.real / 111.2 / math.cos(math.radians(la))) + tuple(p[3:]) for p, e in z]
    return out


def back(q, inverse=True):
    """Values with 0, 1, 2, 3 further doses, carried back to no error at all (dose -1) on a straight line, least squares.
    inverse: the line is laid through 1 / value. Independent error adds the same to the squared movements with each dose
    and leaves their product, so 1 / agreement grows on a line."""
    if inverse:
        return 1 / back([1 / v for v in q], False) if min(q) > .05 else float("nan")
    n = 2
    X = [[k ** i for i in range(n)] for k in range(len(q))]
    A = [[sum(r[i] * r[j] for r in X) for j in range(n)] + [sum(r[i] * v for r, v in zip(X, q))] for i in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j:
                f = A[j][i] / A[i][i]
                A[j] = [a - f * b for a, b in zip(A[j], A[i])]
    return sum((-1) ** i * A[i][n] / A[i][i] for i in range(n))


def doses(page, data, kind, pool, rng, reps, draws, **kw):
    """Scores of the data as they are, and of `reps` copies with each number of further doses."""
    out = [[page.score(data, draws)]]
    for k in DOSES:
        out.append([page.score(hurt(data, kind, pool, rng, k, **kw), draws) for _ in range(reps)])
    return out


def means(D, key):
    q = []
    for row in D:
        v = [r[key] for r in row if key in r and math.isfinite(r[key])]
        if len(v) < max(1, len(row) / 2):
            return None
        q.append(st.mean(v))
    return q


WORLDS = {
    "T-2418": (("lost whales meet by accident only", {}, {}),
               ("on 1 day in 20 a lost whale turns back to its group", dict(finds=.05), {}),
               ("groups never part, every loss is an error", dict(stays=True), {}),
               ("ARTEFACT groups never part, and 5% of positions are 50 km off, which we did not measure", dict(stays=True), dict(jump=.05)),
               ("ARTEFACT accident only, errors stay the same for three days", {}, dict(last=3.0))),
    "T-2496": (("no link at all", dict(group=1, speed=15, pull=.25), {}),
               ("company only", dict(), {}),
               ("place only", dict(group=1, place=.7), {}),
               ("company and place", dict(place=.6), {}),
               ("ARTEFACT no link, all whales share an error of 8 km each hour", dict(group=1, speed=15, pull=.25), dict(common=8.0))),
    "T-2551": (("no link at all", dict(group=1, speed=15, pull=.25), {}),
               ("near whales move alike, strongly", dict(own=3), {}),
               ("near whales move alike, less", dict(own=8), {}),
               ("ARTEFACT no link, all whales share an error of 8 km each hour", dict(group=1, speed=15, pull=.25), dict(common=8.0))),
}


def test(pages, N, L, folder, kind, pool, n):
    for page in pages:
        real = page.load(N, folder)
        kd = kind(real)
        print("\n" + page.name, "%d made-up worlds each" % n)
        for name, kw, bad in WORLDS[page.name]:
            rng = random.Random(7)
            w0, w1, w2, flip = collections.Counter(), collections.Counter(), collections.Counter(), 0
            eff, miss, line, grow, true, saw = (collections.defaultdict(list) for _ in range(6))
            for _ in range(n):
                exact = (world if page.name == "T-2418" else herd)(L, rng, real, **kw)
                seen = hurt(exact, kd, pool, rng, 1, **bad)
                a, D = page.score(exact), doses(page, seen, kd, pool, rng, REPS_TEST, 199)
                w0[a["word"]] += 1
                w1[D[0][0]["word"]] += 1
                same = sum(r["word"] == D[0][0]["word"] for r in D[1]) / REPS_TEST
                w2["same in 80%"] += same >= .8
                for k in page.keys:
                    q = means(D, k)
                    if q and k in a and math.isfinite(a[k]):
                        eff[k].append(q[0] - a[k])
                        true[k].append(a[k])
                        saw[k].append(q[0])
                        line[k].append(back(q, False) - a[k])
                        if math.isfinite(back(q)):
                            miss[k].append(back(q) - a[k])
                        grow[k].append(q[1] - q[0])
            print(" " + name)
            print("    says without error", dict(w0), "| with error", dict(w1), "| same word in 80%% of tables with one more dose: %d" % w2["same in 80%"])
            for k in page.keys:
                if len(eff[k]) < n / 2:
                    print("    %-11s too few" % k)
                    continue
                f = lambda v: "%+.2f (%+.2f to %+.2f)" % (st.mean(v), sorted(v)[int(.05 * len(v))], sorted(v)[int(.95 * len(v))]) if len(v) > 2 else "-"
                print("    %-11s true %+.2f, seen %+.2f: error changes it by %s, error of the mean %.2f | one more dose by %s | carried back, miss by line %s, by line through 1/x %s" % (
                    k, st.mean(true[k]), st.mean(saw[k]), f(eff[k]), st.pstdev(eff[k]) / math.sqrt(len(eff[k])), f(grow[k]), f(line[k]), f(miss[k])), flush=True)


DECIDES = {"T-2418": ("ratio",), "T-2496": ("strangers", "gap"), "T-2551": ("average",)}
MADE_UP = {("T-2418", "ratio"): -.03, ("T-2496", "strangers"): -.07, ("T-2496", "gap"): -.02, ("T-2551", "average"): -.12}
# mean effect of the error in the made-up worlds that resemble the page (bold in plan.md), from test.txt, before the score


def judge(page, D):
    """The rule of plan.md. a: effect in the made-up worlds, b: change of the real table by one more dose."""
    same = sum(r["word"] == D[0][0]["word"] for r in D[1]) / len(D[1])
    for k in DECIDES[page.name]:
        a, q, x = MADE_UP[page.name, k], means(D, k), LIMIT[k]
        b = q[1] - q[0]
        if abs(a) <= x and abs(b) <= x:
            v = "STANDS"
        elif a > 0 and b > 0:
            v = "INFLATED BY ERROR"
        elif a < 0 and b < 0:
            v = "WEAKENED BY ERROR"
        else:
            v = "CANNOT TELL"
        print("  RULE %-10s made-up %+.2f, one more dose %+.2f, limit %.2f: %s" % (k, a, b, x, v))
    print("  RULE the page's own word stays the same in %.0f%% of tables with one more dose: %s" % (100 * same, "firm" if same >= .8 else "SHAKY"))


def score(pages, N, folder, kind, pool):
    for page in pages:
        real = page.load(N, folder)
        kd = kind(real)
        for name, kw in (("PLANNED", {}), ("variant: errors stay the same for a day", dict(last=1.0))):
            D = doses(page, real, kd, pool, random.Random(1), REPS, 999 if page.name == "T-2418" else 1000, **kw)
            print("\n" + page.name, name)
            print("  as published:", {k: round(v, 3) if isinstance(v, float) else v for k, v in D[0][0].items()})
            for k, row in zip((0,) + DOSES, D):
                print("  %d more dose%s says %s" % (k, "s" if k != 1 else " ", dict(collections.Counter(r["word"] for r in row))))
            for k in [k for k in D[0][0] if k != "word"]:
                q = means(D, k)
                if q:
                    v = sorted(r[k] for r in D[1] if k in r)
                    print("  %-10s with 0 to 3 more doses %s   one more dose, 90%% of tables %.2f to %.2f   carried back to no error: line %.2f, line through 1/x %.2f" % (
                        k, " ".join("%.2f" % x for x in q), v[int(.05 * len(v))], v[int(.95 * len(v))], back(q, False), back(q)))
            judge(page, D)
            sys.stdout.flush()


def main():
    mode, repo, folder = sys.argv[1], sys.argv[2], sys.argv[3].rstrip("/")
    pages = [Lost(repo), Passing(repo), Sea(repo)]
    N, L = pages[2].p, pages[0].p
    known, pool = kinds(N, folder), pools(N, folder)

    def kind(data):
        f = lambda y, p: p[3] if str(y)[0] == "A" else known.get(tuple(p[:3]), "S")
        return {y: {w: [f(y, p) for p in v] for w, v in W.items()} for y, W in data.items()}
    if mode == "kinds":
        for page in pages:
            c = collections.defaultdict(collections.Counter)
            for y, W in kind(page.load(N, folder)).items():
                for v in W.values():
                    c[y].update("Azores" if isinstance(k, float) else k for k in v)
            print(page.name, {y: dict(sorted(k.items())) for y, k in sorted(c.items(), key=str)})
    if mode == "test":
        only = sys.argv[5] if len(sys.argv) > 5 else ""
        test([p for p in pages if only in p.name], N, L, folder, kind, pool, int(sys.argv[4]))
    if mode == "rehearse":                            # the whole score on made-up whales, few tables
        global REPS
        REPS = 3
        for p in pages:
            p.load = lambda N, folder, load=p.load, f=world if p.name == "T-2418" else herd: f(L, random.Random(3), load(N, folder))
        score(pages, N, folder, kind, pool)
    if mode == "score":
        score(pages, N, folder, kind, pool)


if __name__ == "__main__":
    main()
