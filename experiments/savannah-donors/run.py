"""Plant every donor of T-4957 in every host with T-3944's unchanged search. Start in the root of the repository.

    python3 experiments/savannah-donors/run.py check   CLICKS
    python3 experiments/savannah-donors/run.py pick    CLICKS WORK
    python3 experiments/savannah-donors/run.py cut     WORK JOBS
    python3 experiments/savannah-donors/run.py rebuild WORK OUT JOBS
    python3 experiments/savannah-donors/run.py cross   WORK OUT JOBS

CLICKS holds SAV2019-679.parquet. WORK and OUT are folders outside the repository."""
import csv, gzip, hashlib, json, multiprocessing, pathlib, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "turn-to-starter")]
import train
train.RECORDER = NAME = "SAV2019-679"
import gate, inputs
from tracks import mean, recordings
gate.NAME = NAME
OLD = HERE.parent / "savannah-later"
HALVES = ("even", "odd")
LEVEL = 5.8


def found(r):
    return float(r["score"]) >= gate.LIMIT and float(r["off"]) <= gate.SPOT


def ident(d):
    return f"{d['recording']}-{d['whale']}"


def check(clicks):
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, path = line.split("  ")
        p = pathlib.Path(clicks) / path[7:] if path.startswith("CLICKS/") else pathlib.Path(path)
        if hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            sys.exit(f"changed input: {path}")
    row = next(r for r in csv.DictReader(open("experiments/start-stop/inputs.csv")) if r["recorder"] == NAME)
    wanted = [x.split()[1] for x in gzip.open("experiments/start-stop/inputs-recordings.txt.gz", "rt") if x.split()[0] == NAME]
    n, size, h, missing = inputs.digest(row["folder"], wanted)
    if (str(n), str(size), h, missing) != (row["files"], row["bytes"], row["sha256_of_name_md5_size"], 0):
        sys.exit("the archive listing changed")
    print("inputs as in the plan;", n, "files in the archive listing")


def busy(t, u, w):
    """Busy directions of a host recording, copied from gate.pick."""
    X = [mean(u[(w == i) & (t // 60 == m)]) for i in np.unique(w[w >= 0]) for m in np.unique(t[w == i] // 60)]
    for a in np.arange(0, t[-1], 60):
        v = u[(t >= a) & (t < a + 60)]
        if len(v): X += list(v[(v @ v.T > gate.cosine(4)).sum(1) >= gate.BUNCH])
    return np.array(X).reshape(-1, 3)


def pick(clicks, work):
    work = pathlib.Path(work); work.mkdir(parents=True, exist_ok=True)
    hosts, donors = [], []
    for h in HALVES:
        gate.pick(clicks, "experiments/turn-to-starter/begin.csv.gz", h, 75, work / f"{h}.json")
        L = json.load(open(work / f"{h}.json"))
        mine = [(r["recording"], ident(L["donors"][r["donor"]])) for r in L["hosts"]]
        old = [(r["recording"], r["donor"]) for r in gate.rows(OLD / "results" / h / "planted.csv.gz") if r["level"] == "5.8"]
        if mine != old: sys.exit(f"{h}: hosts or donors differ from T-4957")
        hosts += [dict(recording=r["recording"], begin=r["begin"], half=h, donor=d) for r, (_, d) in zip(L["hosts"], mine)]
        donors += [d | {"half": h} for d in L["donors"]]
    want = {r["recording"] for r in hosts}
    B = {n: busy(t, u, w) for n, t, u, w, *_ in recordings(pathlib.Path(clicks), NAME) if n in want}
    pairs = []
    for r in sorted(hosts, key=lambda r: r["recording"]):
        n = r["recording"]
        for d in sorted(donors, key=ident):
            v = train.table(train.axes(np.array(d["direction"]), d["recording"]), n)
            if d["recording"][:8] == n[:8]: why = "same day"
            elif len(B[n]) and not (B[n] @ v).max() < gate.cosine(gate.FREE): why = "busy"
            else: why = ""
            original = int(ident(d) == r["donor"])
            if original and why: sys.exit(f"original pair {n} {ident(d)} is excluded: {why}")
            pairs.append(dict(recording=n, donor=ident(d), original=original, excluded=why))
    json.dump(dict(hosts=hosts, donors=donors, pairs=pairs), open(work / "crossed.json", "w"))
    print(len(hosts), "hosts and", len(donors), "donors as in T-4957;", sum(not p["excluded"] for p in pairs), "of", len(pairs), "pairs kept")


def cut(work, jobs):
    work = pathlib.Path(work); L = json.load(open(work / "crossed.json"))
    sound = work / "sound"; sound.mkdir(exist_ok=True); need = {}
    for r in L["hosts"]:
        need.setdefault(r["recording"], []).append((f"b-{r['recording']}-{r['begin']:.2f}", r["begin"] - 62, r["begin"] + 1))
    for d in L["donors"]:
        need.setdefault(d["recording"], []).append((f"d-{ident(d)}", d["start"] - 1, d["start"] + 61))
    F = {r["recording"]: (r["object"], r["md5"], int(r["bytes"])) for r in gate.rows(OLD / "files.csv.gz")}
    todo = [(n, F[n], c, sound) for n, c in sorted(need.items())]
    print(len(todo), "recordings", round(sum(j[1][2] for j in todo) / 1e9, 2), "GB", flush=True)
    for attempt in range(3):
        with multiprocessing.Pool(int(jobs)) as p:
            bad = [x for x in p.imap_unordered(gate.fetch, todo) if x]
        if not bad: return
        print("problems", len(bad), bad[:3], flush=True)
    sys.exit(f"{len(bad)} recordings missing")


def rebuild(work, out, jobs):
    work, out = pathlib.Path(work), pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    total = differ = 0
    for h in HALVES:
        L = json.load(open(work / f"{h}.json")); old = gate.rows(OLD / "results" / h / "planted.csv.gz")
        loud = {int(r["host"]): float(r["loudest"]) for r in old}
        J = [(i, r, L["donors"][r["donor"]], work / "sound", loud[i]) for i, r in enumerate(L["hosts"])]
        with multiprocessing.Pool(int(jobs)) as pool:
            gate.write(out / f"rebuilt-{h}.csv.gz", [r for x in pool.map(gate.host, J, chunksize=2) for r in x])
        new = gate.rows(out / f"rebuilt-{h}.csv.gz")
        differ += sum(a != b for a, b in zip(new, old))
        total += sum(found(r) for r in new if r["level"] == "5.8")
    print(f"rebuilt: {total} of 126 found at 5.8 dB; {differ} of 504 rows differ from the published tables")
    if total != 106: sys.exit("the rebuild does not give 106 of 126")


def one(a):
    r, pairs, donors = a
    y, rows = gate.before(SOUND, r), []
    for p in pairs:
        row = dict(p)
        if not p["excluded"]:
            d, P, v = donors[p["donor"]]
            hit, empty = gate.answer(gate.planted(y, P, LEVEL), v, d["pace"]), gate.answer(y, v, d["pace"])
            row |= dict(score=hit["score"], off=hit["off"], clicks=hit["clicks"], empty_score=empty["score"], empty_off=empty["off"])
        rows.append({k: row.get(k, "") for k in FIELDS})
    return rows


FIELDS = "recording donor original excluded score off clicks empty_score empty_off".split()
SOUND = None


def cross(work, out, jobs):
    global SOUND
    work, out = pathlib.Path(work), pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    SOUND = work / "sound"; L = json.load(open(work / "crossed.json"))
    donors, table = {}, []
    for d in sorted(L["donors"], key=ident):
        g = np.array(d["direction"]); P = gate.pieces(SOUND, d)
        donors[ident(d)] = d, P, train.axes(g, d["recording"])
        table.append(dict(donor=ident(d), half=d["half"], start=d["start"], pace=round(d["pace"], 3),
                          bearing=round(float(np.degrees(np.arctan2(g[1], g[0]))), 1), height=round(float(np.degrees(np.arcsin(g[2]))), 1),
                          clicks=len(P), clicks_50s=sum(t < 50 for t, _ in P)))
    with open(out / "donors.csv", "w") as f:
        w = csv.DictWriter(f, table[0], lineterminator="\n"); w.writeheader(); w.writerows(table)
    by = {}
    for p in L["pairs"]: by.setdefault(p["recording"], []).append(p)
    J = [(r, by[r["recording"]], donors) for r in sorted(L["hosts"], key=lambda r: r["recording"])]
    rows = []
    with multiprocessing.get_context("fork").Pool(int(jobs)) as pool:
        for i, x in enumerate(pool.imap(one, J), 1):
            rows += x
            if i % 10 == 0: print(i, "hosts done", flush=True)
    gate.write(out / "pairs.csv.gz", rows)


if __name__ == "__main__":
    steps = dict(check=check, pick=pick, cut=cut, rebuild=rebuild, cross=cross)
    if len(sys.argv) < 2 or sys.argv[1] not in steps: sys.exit(__doc__)
    steps[sys.argv[1]](*sys.argv[2:])
