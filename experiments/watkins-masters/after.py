"""Checks written after the count (README.md, "After the count"). None of them changes the verdict.

python3 -I after.py scorer sperm-whale-dialogues.csv     the scorer on W01's own table, and 400 made-up sets without W01 (plan, "After a GO")
python3 -I after.py strict OUT tapes.csv                 clean openings under two stricter readings of "clean"
python3 -I after.py planted OUT MASTERS TAPE...          trains that never slow down, through separator and scorer
python3 -I after.py clocks MASTERS TAPE...               offset between any two channels, from the loudness of the clicks
python3 -I after.py lines clocks.csv                      the straight line through those offsets that most windows fit
python3 -I after.py clicks OUT tapes.csv FOLDER          click tables
python3 -I after.py recount FOLDER tapes.csv clicks.csv   the count again from those tables, without sound

OUT is the folder that `gate.py OUT separate` wrote."""
import csv
import gzip
import itertools
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "w01-watkins-gap")]
import gate as G
import separate as S

RATE, SPAN, LAG, STRONG = 5000, 20, 8, 9   # clocks: envelope Hz, window s, largest offset s, peak over the median in MAD
CAP = 40


def scorer(path):
    import s01_ratio as r
    seen, calls = defaultdict(list), []
    for x in csv.DictReader(open(path, encoding="utf-8-sig")):
        tag, n = x["REC"][:6], int(x["nClicks"])
        if tag not in r.DATES or n < 9:
            continue
        q, d = [float(x[f"ICI{i}"]) for i in range(1, n)], r.DATES[tag]
        if any(tag != o and max(abs(a - b) for a, b in zip(q, old)) < .002 for o, old in seen[d, n]):
            continue
        seen[d, n].append((tag, q))
        if S.w01_opening(q[:8]):
            calls.append(dict(date=d, t=np.r_[0, np.cumsum(q)]))
    print(f"W01's table: {len(calls)} openings;", G.reading(G.forecasts(calls)))
    rng, got = np.random.default_rng(7), Counter()
    for _ in range(400):                   # six dates of twelve trains; each gap from the eighth on is 130 ms with chance 0.08, wherever the train ends
        calls = []
        for d in "ABCDEF":
            for _ in range(12):
                q = rng.normal(.05, .003, rng.integers(9, 28)); q[7:][rng.random(len(q) - 7) < .08] = .13
                calls.append(dict(date=d, t=np.r_[0, np.cumsum(q)]))
        f = G.forecasts(calls); got["planned rule", G.reading(f).split(": ")[1]] += 1
        got["rule of #1680", G.reading([(*x[:4], 0.) for x in f]).split(": ")[1]] += 1     # no long gap counts as a missed click
    print("400 made-up sets without W01:", {": ".join(k): v for k, v in sorted(got.items())})


def strict(out, rows):
    total = Counter()
    for r in rows:
        f = G.best(out, r["tape"]); z = np.load(f); t, lab = z["t"], z["lab"]; n = Counter()
        for tt, q, clean in G.openings(t, lab):
            o = lab[(t >= tt[0] - .005) & (t <= tt[8] + .005)]; j = lab[q[0]]
            n["openings"] += 1; n["plan"] += bool(clean); n["any source"] += not np.any((o >= 0) & (o != j)); n["any click"] += bool(np.all(o == j))
        ok = np.mean([len(G.openings(z[f"t{s}"], z[f"lab{s}"])) for s in G.SHIFTS]) <= .1 * n["openings"]
        print(r["tape"], r["date"], r["role"], f.stem[-2:], *(f"{k} {n[k]}" for k in ("openings", "plan", "any source", "any click")), "" if ok else "LEFT OUT")
        for k in ("openings", "plan", "any source", "any click"):
            total[r["role"], k] += n[k] * ok
    print({" ".join(k): int(v) for k, v in total.items()})


def plant(job):
    """As inject.py, but a train has 9 to 30 clicks and no gap of 100 ms or more, and it keeps its loudness or falls to a quarter of it."""
    out, masters, tape = job; f = G.best(out, tape); z = np.load(f); name = f.stem[-2:]; back = {}
    fs, r = int(z["fs"]), int(z["ref"]); files = {k: (a, b) for k, a, b in G.pairs(masters / tape, tape)}[name]
    X = [np.asarray(S.pcm(p)[1], float) for p in files]; n = min(map(len, X)); X = [x[:n] for x in X]
    lab, size = z["lab"], np.bincount(z["lab"][z["lab"] >= 0]); own = np.flatnonzero((lab >= 0) & (size[lab] >= 5)); own = own[np.argsort(-z["amp"][own])][5:45]
    pre, post = int(.002 * fs), int(.006 * fs); W = []
    for i in own:
        d = float(-z["d"][i] if r else z["d"][i]); p = [0, 0]; p[r] = int(round(z["t"][i] * fs)); p[1 - r] = p[r] + int(round(d * fs))
        if min(p) > pre and max(p) + post < n:
            W.append(([X[c][p[c] - pre:p[c] + post] * np.hanning(pre + post) for c in (0, 1)], d))
    for kind in ("steady", "fading"):
        g = np.random.default_rng(int(tape)); Y = [x.copy() for x in X]; T = []
        for s in np.arange(3, n / fs - 5, 6.0):
            w, d = W[g.integers(len(W))]; d = np.clip(d + g.uniform(-.015, .015), -.055, .055); m = g.integers(9, 31)
            ts = s + g.uniform(0, 2) + np.r_[0, np.cumsum(np.clip(g.uniform(.032, .058) * (1 + .05 * g.standard_normal(m - 1)), .016, .09))]
            for u, a in zip(ts, np.exp(g.uniform(np.log(.5), 0)) * (np.linspace(1, .25, m) if kind == "fading" else np.ones(m))):
                for c in (0, 1):
                    p = int(round((u + (d if c != r else 0)) * fs)) - pre
                    if 0 <= p and p + pre + post < n:
                        Y[c][p:p + pre + post] += a * w[c]
            T.append(ts)
        R = S.separate(*Y, fs, r); t = R["t"]; found = G.openings(t, G.table(R)[0]); first = np.array([o[0][0] for o in found]); c = Counter(planted=len(T)); calls = []
        tr = [t[q] for _, q, _ in S.trains(t, R["tracks"])]; begin = np.array([x[0] for x in tr])
        hit = lambda x, ts: np.sum(np.min(np.abs(x[:, None] - ts[None, :]), 0) <= .0065)
        for ts in T:
            c["whole"] += any(len(tr[k]) == len(ts) == hit(tr[k], ts) for k in np.flatnonzero(np.abs(begin - ts[0]) <= .0065))
            for k in np.flatnonzero((first >= ts[0] - .0065) & (first <= ts[-1])):
                x, _, clean = found[k]
                if hit(x, ts) >= .7 * min(len(x), len(ts)):
                    c["openings"] += 1; c["clean"] += bool(clean); calls.append(dict(date=tape, t=x, clean=clean))
        back[kind] = c, calls
    return tape, name, back


def planted(out, masters, tapes):
    from multiprocessing import Pool
    with Pool(3, maxtasksperchild=1) as p:         # a tape takes several GB
        got = p.map(plant, [(out, masters, t) for t in tapes], 1)
    print("tape,pair,loudness,planted,found whole,openings,clean")
    for tape, name, back in got:
        for kind, (c, _) in back.items():
            print(tape, name, kind, *(c[k] for k in ("planted", "whole", "openings", "clean")), sep=",")
    for kind in ("steady", "fading"):
        x = [o for *_, back in got for o in back[kind][1]]
        for what, y in (("all", x), ("clean", [o for o in x if o["clean"]])):       # peers come from the same tape
            f = G.forecasts(y); print(f"{kind}, {what} openings, planned rule:", G.reading(f)); print(f"{kind}, {what} openings, rule of #1680:", G.reading([(*q[:4], 0.) for q in f]).replace("excess without possible missed clicks", "excess"))


def envelope(x, fs):
    y = S.band(np.asarray(x), fs); e = np.sqrt(np.clip(y[1:-1].astype(float) ** 2 - y[:-2].astype(float) * y[2:], 0, None))
    e = np.add.reduceat(e, np.rint(np.arange(0, len(e) / fs * RATE - 1) * fs / RATE).astype(int))[:-1]; out = np.empty(len(e))
    for a in range(0, len(e), 2 * RATE):
        g = e[a:a + 2 * RATE]; m = np.median(g); out[a:a + 2 * RATE] = np.clip((g - m) / (np.median(np.abs(g - m)) + 1e-12), 0, CAP)
    return out


def clocks(masters, tapes):
    print("tape,channels,start_s,offset_ms,strength")
    for tape in tapes:
        ch = {}
        for p in sorted((masters / tape).glob("*.wav")):
            fs, x = S.pcm(p); ch[p.stem[-1]] = envelope(x, fs)
        n, w, lag = min(map(len, ch.values())), SPAN * RATE, LAG * RATE
        for a, b in itertools.combinations(sorted(ch), 2):
            for s in range(lag, n - w - lag, w):
                u, v = ch[a][s:s + w], ch[b][s - lag:s + w + lag]; u, v = u - u.mean(), v - v.mean(); m = 1 << int(np.ceil(np.log2(len(u) + len(v))))
                c = np.fft.irfft(np.fft.rfft(v, m) * np.conj(np.fft.rfft(u, m)), m)[:2 * lag + 1]; k = int(np.argmax(c)); mid = np.median(c)
                z = (c[k] - mid) / (np.median(np.abs(c - mid)) + 1e-12)
                if z >= STRONG:
                    print(f"{tape},{a}-{b},{s / RATE:.0f},{(k - lag) / RATE * 1e3:.1f},{z:.0f}", flush=True)


def lines(path):
    at = defaultdict(list)
    for r in csv.DictReader(open(path)):
        at[r["tape"], r["channels"]].append((float(r["start_s"]) / 60, float(r["offset_ms"])))
    print("tape,channels,windows,offset_at_start_ms,drift_ms_per_min,windows_within_50ms")
    for (tape, pair), x in at.items():
        x = np.array(x); near = lambda k, m: np.abs(x[:, 1] - m - k * x[:, 0]) <= 50
        fits = [((v - u) / (b - a), u - (v - u) / (b - a) * a) for (a, u), (b, v) in itertools.combinations(x, 2) if b - a >= 5]
        best = max((near(*f) for f in fits), key=np.sum, default=np.zeros(len(x), bool))
        if best.sum() < 10:
            print(f"{tape},{pair},{len(x)},,,"); continue
        k, m = np.polyfit(*x[best].T, 1); print(f"{tape},{pair},{len(x)},{m:.0f},{k:.1f},{near(k, m).sum()}")


def clicks(out, rows, folder):
    """The pair counted on each tape, and any other pair in which at least a tenth of the clicks got a source, three times as many as with the second channel shifted."""
    folder.mkdir(parents=True, exist_ok=True); print("table,date,given_to_a_source,with_channel_shifted,counted,trusted")
    for r in rows:
        best = G.best(out, r["tape"])
        for f in sorted(out.glob(f"{r['tape']}_*.npz")):
            z = np.load(f); lab = z["lab"]; real = np.mean(lab >= 0); chance = np.mean([np.mean(z[f"lab{s}"] >= 0) for s in G.SHIFTS]); keep = real >= .1 and real >= 3 * chance; used = f == best
            print(f"{f.stem},{r['date']},{real:.3f},{chance:.3f},{'yes' if used else 'no'},{'yes' if keep else 'no'}")
            if keep or used:
                n = np.bincount(lab[lab >= 0]); k = (lab >= 0) & (n[lab] >= S.MINTR); amp = 20 * np.log10(z["amp"][k] / np.median(z["amp"]))
                with open(folder / f"{f.stem}.csv.gz", "wb") as h, gzip.GzipFile(filename="", mode="wb", fileobj=h, mtime=0) as g:
                    g.write("t_s,delay_ms,source,level_db\n".encode())
                    g.write("".join(f"{a:.5f},{1e3 * b:.3f},{c},{e:.1f}\n" for a, b, c, e in zip(z["t"][k], z["d"][k], lab[k], amp)).encode())


def recount(folder, rows, index):
    """The count of the plan from the published tables, without sound."""
    used = {r["table"][:5]: r["table"] for r in csv.DictReader(open(index)) if r["counted"] == "yes"}
    for r in rows:
        with gzip.open(folder / f"{used[r['tape']]}.csv.gz", "rt") as h:
            x = np.loadtxt(h, delimiter=",", skiprows=1)
        found = G.openings(x[:, 0], np.unique(x[:, 2], return_inverse=True)[1]); print(r["tape"], r["date"], r["role"], used[r["tape"]][-2:], f"openings {len(found)}, clean {sum(bool(c) for *_, c in found)}")


if __name__ == "__main__":
    what, *rest = sys.argv[1:]; rows = lambda p: list(csv.DictReader(open(p)))
    if what == "scorer":
        scorer(rest[0])
    elif what == "strict":
        strict(Path(rest[0]), rows(rest[1]))
    elif what == "planted":
        planted(Path(rest[0]), Path(rest[1]), rest[2:])
    elif what == "clocks":
        clocks(Path(rest[0]), rest[1:])
    elif what == "lines":
        lines(rest[0])
    elif what == "clicks":
        clicks(Path(rest[0]), rows(rest[1]), Path(rest[2]))
    elif what == "recount":
        recount(Path(rest[0]), rows(rest[1]), rest[2])
