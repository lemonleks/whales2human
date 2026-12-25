"""Checks chosen after the score of T-2766.  python3 -I after.py REPO INPUTS DIVER.csv"""
import collections, csv, importlib.util, math, os, random, statistics as st, sys

spec = importlib.util.spec_from_file_location("dose", os.path.join(os.path.dirname(os.path.abspath(__file__)), "dose.py"))
D = importlib.util.module_from_spec(spec)
spec.loader.exec_module(D)
repo, folder = sys.argv[1], sys.argv[2].rstrip("/")
pages = [D.Lost(repo), D.Passing(repo), D.Sea(repo)]
L, P, N = (p.p for p in pages)
known, pool = D.kinds(N, folder), D.pools(N, folder)
real = {p.name: p.load(N, folder) for p in pages}


def kind(data, old=None):
    f = lambda y, p: p[3] if str(y)[0] == "A" else known.get(tuple(p[:3]), old or "S")
    return {y: {w: [f(y, p) for p in v] for w, v in W.items()} for y, W in data.items()}


def show(name, page, rows):
    r = [x for x in rows if page.keys[0] in x]
    print("  %-7s %-58s" % (page.name, name), " ".join("%s %.2f (%.2f to %.2f)" % (
        k, st.mean(x[k] for x in r), sorted(x[k] for x in r)[int(.05 * len(r))], sorted(x[k] for x in r)[int(.95 * len(r))]) for k in page.keys),
        dict(collections.Counter(x["word"] for x in rows)), flush=True)


print("1. One whale with two tags in the DIVER file, by the rule of T-2418 (only the distance on each date is needed)")
R = collections.defaultdict(lambda: collections.defaultdict(list))
for r in csv.DictReader(open(sys.argv[3])):
    R[r["Tag"][-3:]][math.floor(N.day(r["Date"]))].append((0, float(r["Start_Latitude"]), float(r["Start_Longitude"])))
for t in ("001", "008", "009", "013"):
    obs = [(d, abs(N.shift(*ps))) for d, ps in sorted(R[t].items()) if len(ps) == 2]
    a = L.story(obs)
    print("  tag number %s: %d dates, 'losses' of itself %d, 'meetings' with itself %d, lasting losses %d" % (t, len(obs), a[0], a[1], L.story(obs, *L.STRICT)[0]))

print("2. The real tables made as rough as the DIVER file (16 km more on each axis, every position), 40 tables")
rng = random.Random(3)
for p in pages:
    rough = {y: {w: [16.0] * len(v) for w, v in W.items()} for y, W in real[p.name].items()}
    show("as published", p, [p.score(real[p.name])])
    show("as rough as DIVER", p, [p.score(D.hurt(real[p.name], rough, pool, rng)) for _ in range(40)])

print("3. One more dose, all positions of 2002 to 2005 as bad as class 0, 40 tables")
for p in pages:
    show("2002 to 2005 all class 0", p, [p.score(D.hurt(real[p.name], kind(real[p.name], "0"), pool, rng)) for _ in range(40)])

print("4. The real tables without their coarsest positions: Argos class 0 and GPS with 4 satellites left out")
for p in pages:
    k = kind(real[p.name])
    good = {y: {w: [q for q, c in zip(v, k[y][w]) if c not in ("0", "G4")] for w, v in W.items()} for y, W in real[p.name].items()}
    good = {y: {w: v for w, v in W.items() if v} for y, W in good.items()}
    show("without them", p, [p.score(good, 999 if p.name == "T-2418" else 1000)])

print("5. T-2496: the class of a pair before a step, with and without one more dose. Share of the steps that keep it")
p = pages[1]
R0 = {(x["y"], x["a"], x["b"], round(x["p"][0], 6)): x["c"] for x in P.steps(real["T-2496"])[0]}
c = collections.Counter()
for _ in range(20):
    R1 = {(x["y"], x["a"], x["b"], round(x["p"][0], 6)): x["c"] for x in P.steps(D.hurt(real["T-2496"], kind(real["T-2496"]), pool, rng))[0]}
    for i, a in R0.items():
        if a in ("strangers", "companions"):
            c[a, R1.get(i, "not near, or another start")] += 1
for a in ("strangers", "companions"):
    n = sum(v for k, v in c.items() if k[0] == a)
    print("  %-10s" % a, ", ".join("%s %.0f%%" % (k[1], 100 * v / n) for k, v in c.most_common() if k[0] == a))
