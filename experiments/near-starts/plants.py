"""Real codas of one encounter put, click by click, into the sound after another whale's coda. How often are the two told apart, by the seconds between them?

    python3 plants.py plant CLICKS SOUND PLANTS.csv.gz JOBS NUMBER [NEAR]   SOUND: a folder for the recordings with listed codas
    python3 plants.py single CLICKS SINGLE.txt JOBS                  listed codas alone, one voice each: does the finder make a second one?
    python3 plants.py read PLANTS.csv.gz
    python3 plants.py after CLICKS CASES.csv                         after the score: one coda cut into halves, and which recordings the cases come from"""

import base64
import collections
import csv
import gzip
import hashlib
import multiprocessing
import pathlib
import sys

import numpy as np
import voices

HERE, FS, SEED = pathlib.Path(__file__).resolve().parent, voices.FS, 20261229
TAPER = np.r_[np.hanning(32)[:16], np.ones(432), np.hanning(64)[32:]].astype("f4")  # 2 ms before a click to 28 ms after


def when(stamp):
    import datetime

    return datetime.datetime.strptime(stamp, "%Y%m%dT%H%M%SZ").timestamp()


def encounters(stamps, hours=48):
    """Recordings less than 48 hours apart, both recorders together: stamp -> number"""
    out, last, n = {}, -np.inf, -1
    for s in sorted(set(stamps)):
        n += when(s) - last >= hours * 3600
        last = when(s)
        out[s] = n
    return out


def listed(clicks):
    """The codas that earlier searches found and that show the pulses of a sperm whale (T-3099, T-3213), each once"""
    rows, seen, out = [], collections.defaultdict(list), []
    with (HERE.parent / "coda-listeners/blake-codas.csv").open() as f:
        rows += [r for r in csv.DictReader(f) if r["shown_by"]]
    for name in ("company.csv", "company-open.csv"):
        with (HERE.parent / "blake-calls" / name).open() as f:
            rows += [r for r in csv.DictReader(f) if r["clear"] == "1"]
    for r in rows:
        key, t, b = (r["recorder"], r["recording"]), np.array(r["times"].split(), float), float(r["bearing"])
        if not any(t[0] < v[-1] + 0.02 and v[0] < t[-1] + 0.02 and abs((b - w + 180) % 360 - 180) < 8 for v, w in seen[key]):
            seen[key].append((t, b))
    for key, some in sorted(seen.items()):
        path = pathlib.Path(clicks) / f"{key[0]}_{key[1]}.npz"
        if not path.exists():
            continue
        with np.load(path) as z:
            at, c, u, snr = z["t"], z["c"].astype("f4"), z["u"].astype(float), z["snr"]
        for t, _ in some:
            if not len(at):
                continue
            i = np.abs(t[:, None] - at[None]).argmin(1)
            i = i[np.abs(at[i] - t) < 0.003]
            if len(i) < 5:
                continue
            m = c[i].mean(0)
            s, high = voices.peak(m)
            clean = np.mean([abs(voices.peak(v)[0] - s) < voices.SAME for v in c[i]]) >= voices.SHARE and high >= voices.CLEAN
            z = dict(t=at[i], snr=snr[i], u=u[i], c=c[i])
            out.append(dict(key=key, t=t, spacing=s, high=high, clean=bool(clean), cepstrum=m, alone=z))
    return out


def angle(a, b):
    a, b = (c["alone"]["u"].mean(0) for c in (a, b))
    return np.degrees(np.arccos(np.clip(a @ b / np.linalg.norm(a) / np.linalg.norm(b), -1, 1)))


def found(some, t):
    k = [n for n, r in enumerate(some) if np.mean(np.abs(t[:, None] - r["t"][None]).min(1) < 0.004) >= 0.5]
    return max(k, key=lambda n: len(some[n]["t"])) if k else None


def sound(folder, key, a, b):
    import soundfile

    a = max(0, int(a * FS))
    return soundfile.read(pathlib.Path(folder) / f"{key[0]}_{key[1]}.flac", start=a, stop=int(b * FS), dtype="float32", always_2d=True)[0].T.copy(), a / FS


def mixed(job):
    """For each lag: the lag, the rows found in the mixture, the numbers of the rows that hold the first and the planted coda"""
    import listen

    _, a, b, folder, lags = job
    x0, start = sound(folder, a["key"], a["t"][0] - 2, a["t"][0] + 9)
    y, first = sound(folder, b["key"], b["t"][0] - 0.1, b["t"][-1] + 0.2)
    cal, ta = listen.array(*a["key"]), a["t"] - start
    for lag in lags:
        tb = ta[0] + lag + b["t"] - b["t"][0]
        if tb[-1] + 0.5 > x0.shape[1] / FS:
            continue
        x = x0.copy()
        for t, v in zip(b["t"], tb, strict=True):
            i, j = int(round((t - first) * FS)) - 32, int(round(v * FS)) - 32
            if i >= 0 and i + len(TAPER) <= y.shape[1]:
                x[:, j : j + len(TAPER)] += y[:, i : i + len(TAPER)] * TAPER
        some = voices.rows(voices.table(x, cal))
        yield lag, some, found(some, ta), found(some, tb)


def plant_one(job):
    e, a, b, *_ = job
    out = []
    for lag, some, i, j in mixed(job):
        ok = i is not None and j is not None and i != j and voices.two(some[i], some[j]) and not voices.echo(some[i], some[j])
        gap = some[j]["t"][0] - some[i]["t"][-1] if ok else 0
        out.append((e, f"{lag:.4f}", int(i is not None), int(j is not None), int(ok), int(ok and not 0 <= gap < 0.5), f"{abs(a['spacing'] - b['spacing']):.3f}"))
    return out


def trials(clicks, folder, number, near=None):
    """near: only codas whose directions lie less than so many degrees apart, as the pair rule asks. Added after the score, the plan's plants forgot it"""
    import inputs
    import lander

    codas = [c for c in listed(clicks) if c["clean"] and c["t"][0] > 3]
    of = encounters([c["key"][1] for c in codas])
    choice = collections.defaultdict(list)
    for a in codas:
        for b in codas:
            if a is not b and of[a["key"][1]] == of[b["key"][1]] and voices.two(a, b) and (near is None or angle(a, b) < float(near)):
                choice[of[a["key"][1]]].append((a, b))
    need = {c["key"] for v in choice.values() for p in v for c in p}
    pathlib.Path(folder).mkdir(parents=True, exist_ok=True)
    with (HERE.parent / "start-stop/inputs.csv").open() as f:
        folders = {r["recorder"]: r["folder"] for r in csv.DictReader(f)}
    if any(not (pathlib.Path(folder) / f"{r}_{s}.flac").exists() for r, s in need):
        names = {(r, k.split(".")[1]): v for r in voices.RECORDERS for k, v in inputs.listing(folders[r]).items()}
        for key in sorted(need):
            path = pathlib.Path(folder) / f"{key[0]}_{key[1]}.flac"
            if not path.exists():
                name, md5, _ = next(v for v in names[key] if v[0].endswith(".flac"))
                b = lander.fetch(name)
                if base64.b64encode(hashlib.md5(b).digest()).decode() != md5:
                    sys.exit(f"{name}: not the file of the list")
                path.write_bytes(b)
    rng, work, size = np.random.default_rng(SEED), [], 5
    for _ in range(int(number) // size):  # every encounter as often
        e = sorted(choice)[rng.integers(len(choice))]
        a, b = choice[e][rng.integers(len(choice[e]))]
        work.append((e, a, b, folder, rng.uniform(0, 3, size)))
    print(len(codas), "clean listed codas,", sum(map(len, choice.values())), "pairs of two whales in", len(choice), "encounters", flush=True)
    return work


def plant(clicks, folder, out, jobs, number, near=None):
    work = trials(clicks, folder, number, near)
    with multiprocessing.get_context("fork").Pool(int(jobs)) as pool:
        rows = [r for some in pool.imap(plant_one, work, chunksize=4) for r in some]
    with gzip.open(out, "wt", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("encounter lag earlier_found later_found told_apart split_guard spacing_apart".split())
        w.writerows(rows)
    read(out)


def load(path):
    with gzip.open(path, "rt") as f:
        return np.array([[float(v) for v in r.values()] for r in csv.DictReader(f)])


def recovery(x, column=4):
    """Told apart in the first second, over seconds 1 to 3"""
    a, b = x[x[:, 1] < 1, column], x[x[:, 1] >= 1, column]
    return a.mean() / b.mean() if len(a) and len(b) and b.mean() else np.nan


def draws(x, number, rng, column=4):
    """The recovery with the encounters of the plants drawn again"""
    some = [x[x[:, 0] == e] for e in np.unique(x[:, 0])]
    out = []
    while len(out) < number:
        r = recovery(np.concatenate([some[i] for i in rng.integers(0, len(some), len(some))]), column)
        if np.isfinite(r) and r > 0:
            out.append(r)
    return np.array(out)


def read(path):
    x = load(path)
    print(len(x), "plants in", len(np.unique(x[:, 0])), "encounters")
    for a, b in ((0, 0.5), (0.5, 1), (0, 1), (1, 2), (2, 3), (1, 3)):
        g = x[(x[:, 1] >= a) & (x[:, 1] < b)]
        print(f"  {a} to {b} s: {len(g)} plants, earlier found {g[:, 2].mean():.0%}, later found {g[:, 3].mean():.0%}, told apart {g[:, 4].mean():.1%}")
    lo, hi = np.percentile(draws(x, 2000, np.random.default_rng(SEED)), [2.5, 97.5])
    print(f"recovery, first second over seconds 1 to 3: {recovery(x):.2f} ({lo:.2f} to {hi:.2f})")
    print("GATE 4:", "pass" if len(x) >= 6000 and len(np.unique(x[:, 0])) >= 15 and hi <= 1.10 else "stop")


def single_one(job):
    """One coda alone, then put into two stretches of 20 s without any listed coda. Is a second whale made of it?"""
    n, c, hosts = job
    t, own = c["alone"]["t"], c["alone"]
    some = voices.rows(own)
    k = found(some, t)
    out = [k is not None, k is not None and some[k]["clean"], len(some) > 1, bool(voices.pairs(some))]
    rng = np.random.default_rng([SEED, n])
    for path in hosts:
        with np.load(path) as z:
            z = {v: z[v] for v in ("t", "snr", "u", "c")}
        if len(z["t"]) < 60:
            continue
        a = rng.uniform(0, max(z["t"][-1] - 20, 1))
        g = (z["t"] >= a) & (z["t"] < a + 20)
        host = {v: z[v][g] for v in z}
        if voices.pairs(voices.rows(host)):
            continue
        moved = t - t[0] + a + 8
        both = {v: np.concatenate([host[v], moved if v == "t" else own[v]]) for v in host}
        order = np.argsort(both["t"], kind="stable")
        some = voices.rows({v: both[v][order] for v in both})
        k = found(some, moved)
        out += [(k is not None, k is not None and some[k]["clean"], bool(voices.pairs(some)))]
    return out


def single(clicks, out, jobs):
    """Alone, and among the clicks of other recordings of the same recorder"""
    codas, rng = listed(clicks), np.random.default_rng(SEED)
    taken = {"_".join(c["key"]) for c in codas}
    free = {r: sorted(p for p in pathlib.Path(clicks).glob(f"{r}_*Z.npz") if p.stem not in taken) for r in voices.RECORDERS}
    work = [(n, c, [free[c["key"][0]][i] for i in rng.integers(len(free[c["key"][0]]), size=20)]) for n, c in enumerate(codas)]
    with multiprocessing.get_context("fork").Pool(int(jobs)) as pool:
        got = pool.map(single_one, work, chunksize=8)
    f, clean, split, false = np.sum([g[:4] for g in got], 0)
    text = f"{len(got)} listed codas alone: found {f}, clean {clean}, found as two rows {split}, with a false second voice {false}\n"
    more = np.array([v for g in got for v in g[4:]])
    text += f"put into {len(more)} stretches of other recordings: found {more[:, 0].sum()}, clean {more[:, 1].sum()}, with a pair of two whales {more[:, 2].sum()}\n"
    text += f"GATE 3: {'pass' if not false and clean >= 259 else 'stop'}\n"
    pathlib.Path(out).write_text(text)
    print(text, end="")


def after(clicks, cases):
    codas, told = listed(clicks), []

    def part(c, k):
        v = c["alone"]["c"][k]
        m = v.mean(0)
        s, high = voices.peak(m)
        return dict(spacing=s, high=high, cepstrum=m, clean=np.mean([abs(voices.peak(x)[0] - s) < voices.SAME for x in v]) >= voices.SHARE and high >= voices.CLEAN)

    for c in codas:
        n = len(c["alone"]["t"])
        if n >= 8:
            a, b = part(c, slice(0, n // 2)), part(c, slice(n // 2, n))
            if a["clean"] and b["clean"]:
                told.append(voices.two(a, b))
    print(f"first against second half of one coda of 8 clicks or more: {sum(told)} of {len(told)} called two whales")
    known = {c["key"] for c in codas}
    with open(cases) as f:
        later = {(r["recorder"], r["recording"], r["later"]) for r in csv.DictReader(f)}
    print(f"later codas in the {len(known)} recordings with a listed coda: {sum(k[:2] in known for k in later)}, in all others: {sum(k[:2] not in known for k in later)}")
    print(f"clean among {len(codas)} listed codas: {sum(c['clean'] for c in codas)}")


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    steps = {"plant": (plant, 5), "single": (single, 3), "read": (read, 1), "after": (after, 2)}
    steps[step][0](*rest) if step in steps and len(rest) - steps[step][1] in ((0, 1) if step == "plant" else (0,)) else sys.exit(__doc__)
