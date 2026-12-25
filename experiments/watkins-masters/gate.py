"""Do the whole Watkins tapes hold enough cases? Implements plan.md.

python3 -I gate.py OUT separate MASTERS TAPE...   both pairs of each tape, the shifted control and the mains hum: OUT/TAPE_AB.npz
python3 -I gate.py OUT count tapes.csv            W01 openings per tape and date, clicks one to nine only
python3 -I gate.py OUT confirm tapes.csv MASTERS  how many openings the other pair of the tape also gives to one direction
python3 -I gate.py OUT score tapes.csv            W01 forecasts at click 12 or later; refuses unless the count says GO
python3 -I gate.py OUT listener tapes.csv         expected bouts for the rule of #1415 (codas moved by minutes, no score)

tapes.csv: tape,date,role (role: development or scoring)."""
import csv
import sys
from collections import defaultdict
from pathlib import Path
from types import SimpleNamespace

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "w01-watkins-gap")]
import separate as S

SHIFTS = (20, 47, 133)      # s by which the second channel is shifted in the control
OFFSET, SAME, AGREE = 6.0, .002, 7   # second pair: s between the clocks, s between matching clicks, clicks of nine
DOUBLE = 1.6
GO, DATES, EACH = 45, 4, 5  # clean openings, dates, clean openings on each of them


def pairs(folder, tape):
    ch = {int(p.stem[-1]): p for p in folder.glob(f"*{tape}*[1-4].wav")}
    want = ((1, 2), (3, 4)) if len(ch) == 4 else [(a, b) for a in ch for b in ch if a < b]
    return [(f"{a}{b}", ch[a], ch[b]) for a, b in sorted(want)]


def hum(files):
    """Mains hum of a tape in Hz: blocks of the unchanged hum.py of #1680; NaN if no channel has half its blocks within 0.5% of their median."""
    import hum as h
    h.sf = SimpleNamespace(info=lambda p: SimpleNamespace(samplerate=S.pcm(p)[0]), read=lambda p, always_2d: (S.pcm(p)[1][:, None] / 32768, None))
    f = []
    for p in files:                                      # the masters' headers state no length, so S.pcm reads them
        _, _, res = h.blocks_f0(p); k = np.array([r[1] for r in res if r[2] >= h.MINSCORE])
        if len(k) and np.sum(np.abs(k - np.median(k)) <= .005 * np.median(k)) >= len(res) / 2:
            f.append(np.median(k))
    return float(np.median(f)) if f else np.nan


def table(R):
    lab, d = np.full(len(R["t"]), -1), np.full(len(R["t"]), np.nan)
    for j, (q, x) in enumerate(R["tracks"]):
        lab[q], d[q] = j, x
    return lab, d


def separate(out, masters, tapes):
    for tape in tapes:
        f0 = hum(sorted({p for _, *ab in pairs(masters / tape, tape) for p in ab})); print(tape, f"mains hum {f0:.3f} Hz", flush=True)
        for name, pa, pb in pairs(masters / tape, tape):
            fs, xa = S.pcm(pa); _, xb = S.pcm(pb); n = min(len(xa), len(xb)); xa, xb = np.asarray(xa[:n]), np.asarray(xb[:n])
            R = S.separate(xa, xb, fs); lab, d = table(R); extra = {}
            for k in SHIFTS:
                Q = S.separate(xa, np.roll(xb, k * fs), fs); extra[f"t{k}"], extra[f"lab{k}"] = Q["t"], table(Q)[0]
            np.savez_compressed(out / f"{tape}_{name}.npz", t=R["t"], amp=R["amp"], lab=lab, d=-d if R["ref"] else d, ref=R["ref"],
                                fs=fs, hum=f0, minutes=n / fs / 60, buzz_s=R["buzz_s"], **extra)
            print(tape, name, f"{n / fs / 60:.1f} min at {fs} Hz, mains pulses {R['buzz_s']} s, clicks {len(lab)}, given to a source {np.mean(lab >= 0):.2f}", flush=True)


def openings(t, lab):
    """Trains with nine or more clicks that pass the W01 opening rule: click times, and whether clicks 1-9 are clean."""
    n, out = np.bincount(lab[lab >= 0], minlength=1), []
    for j, q, _ in S.trains(t, [(np.flatnonzero(lab == j), np.zeros(np.sum(lab == j))) for j in range(lab.max() + 1)]):
        if len(q) >= 9 and S.w01_opening(list(np.diff(t[q[:9]]))):
            o = lab[(t >= t[q[0]] - .005) & (t <= t[q[8]] + .005)]
            out.append((t[q], q, not np.any((o >= 0) & (o != j) & (n[o] >= S.MINTR))))
    return out


def best(out, tape):
    """The pair in which the larger share of the clicks could be given to a source."""
    return max(sorted(out.glob(f"{tape}_*.npz")), key=lambda p: np.mean(np.load(p)["lab"] >= 0))


def collect(out, rows, corrected):
    """Openings of every tape on tape time, or on time corrected by the mains hum where the tape has one."""
    rec, seen = [], defaultdict(list)
    for r in rows:
        f = best(out, r["tape"]); z = np.load(f); k = z["hum"] / 60 if corrected and z["hum"] > 0 else 1.0; found = openings(z["t"] * k, z["lab"])
        chance = [len(openings(z[f"t{s}"] * k, z[f"lab{s}"])) for s in SHIFTS]
        ok = np.mean(chance) <= .1 * len(found); own = []
        for t, q, clean in found:
            g = np.diff(t[:9]); copy = any(np.max(np.abs(g - h)) <= .001 for h in seen[r["date"]])
            own.append(dict(tape=r["tape"], date=r["date"], role=r["role"], t=t, delay=float(np.median(z["d"][q[:9]])), clean=bool(clean), copy=copy, ok=bool(ok)))
        seen[r["date"]] += [np.diff(o["t"][:9]) for o in own]
        rec.append((r, f.stem[-2:], z, own, chance, ok))
    return rec


def usable(rec):
    return [o for *_, own, _, _ in rec for o in own if o["role"] == "scoring" and o["ok"] and o["clean"] and not o["copy"]]


def verdict(rec):
    n = defaultdict(int)
    for o in usable(rec):
        n[o["date"]] += 1
    return sum(n.values()) >= GO and sum(v >= EACH for v in n.values()) >= DATES, dict(n)


def count(out, rows):
    go = []
    for corrected in (False, True):
        rec = collect(out, rows, corrected); print("time corrected by mains hum" if corrected else "tape time")
        for r, pair, z, own, chance, ok in rec:
            print(f"  {r['tape']} {r['date']} {r['role']:11s} pair {pair} {float(z['minutes']):5.1f} min, hum {float(z['hum']):.2f} Hz, clicks {len(z['t'])}, given to a source {np.mean(z['lab'] >= 0):.2f}; "
                  f"openings {len(own)}, clean {sum(o['clean'] for o in own)}, copies {sum(o['copy'] for o in own)}; shifted {chance}{'' if ok else ' LEFT OUT'}")
        g, n = verdict(rec); go.append(g); print("  clean on scoring dates:", sum(n.values()), n)
        if not corrected:
            with open(out / "openings.csv", "w", newline="") as f:
                w = csv.writer(f, lineterminator="\n"); w.writerow(["tape", "date", "role", "start_s", "delay_ms", "clean", *[f"gap{i}_ms" for i in range(1, 9)]])
                for _, _, _, own, _, _ in rec:
                    for o in own:
                        w.writerow([o["tape"], o["date"], o["role"], f"{o['t'][0]:.3f}", f"{1e3 * o['delay']:.2f}", int(o["clean"]), *[f"{1e3 * x:.1f}" for x in np.diff(o["t"][:9])]])
    print("GO" if all(go) else "NO-GO"); return all(go)


def one_direction(t, u, x, fs, ref):
    """Of nine clicks at times t: how many the other pair detects (times u) at one common offset, and how many of those reach it
    from one direction. x: the two channels of the other pair."""
    a, b = np.searchsorted(u, [t[0] - OFFSET, t[-1] + OFFSET]); v = u[a:b]
    if not len(v):
        return 0, 0
    off = (v[None, :] - t[:, None]).ravel(); off = off[np.abs(off) <= OFFSET]
    miss = lambda o: np.min(np.abs(v[None, :] - (t + o)[:, None]), 1)
    n = [np.sum(miss(o) <= SAME) for o in off]; o = off[int(np.argmax(n))]
    w = v[np.argmin(np.abs(v[None, :] - (t + o)[:, None]), 1)][miss(o) <= SAME]
    lo = max(int((w[0] - 1) * fs), 0); y = [S.band(np.asarray(c[lo:int((w[-1] + 1) * fs)]), fs) for c in x]
    D = [(d, i) for i, c in enumerate(S.delays(y[ref], y[1 - ref], np.rint(w * fs).astype(int) - lo, fs)) for d, h in c if h >= S.HR]
    return len(w), max((len({i for e, i in D if abs(e - d) <= S.TOLR}) for d, _ in D), default=0)


def confirm(out, rows, masters):
    """Openings that the other pair also hears as one source, against nine clicks in a row taken at random moments."""
    rng = np.random.default_rng(0)
    for r in rows:
        f = best(out, r["tape"]); z = np.load(f); mine = openings(z["t"], z["lab"])
        for name, pa, pb in pairs(Path(masters) / r["tape"], r["tape"]):
            if name == f.stem[-2:] or not mine:
                continue
            y = np.load(out / f"{r['tape']}_{name}.npz"); x = [S.pcm(p)[1] for p in (pa, pb)]; fs, ref = int(y["fs"]), int(y["ref"])
            ask = lambda t: min(one_direction(t, y["t"], x, fs, ref)) >= AGREE
            row = [("clean", [t for t, _, c in mine if c]), ("not clean", [t for t, _, c in mine if not c]),
                   ("random", [z["t"][i:i + 9] for i in rng.integers(0, len(z["t"]) - 9, 40)])]
            got = {k: [ask(t[:9]) for t in v] for k, v in row}
            print(r["tape"], r["role"], f"{f.stem[-2:]} asked of {name}:", ", ".join(f"{k} {sum(v)}/{len(v)}" for k, v in got.items()), flush=True)
            print("   clean openings at", [f"{t[0]:.1f} {'yes' if g else 'no'}" for (_, v), g_ in zip(row[:1], [got["clean"]]) for t, g in zip(v, g_)])


def forecasts(calls):
    """W01 on clean trains, issued at click 12 or later, against up to three peers of the same date."""
    out = []
    for i, a in enumerate(calls):
        g = np.diff(a["t"]); late = np.flatnonzero(g[7:] >= .1)
        if not len(late):
            continue
        c = late[0] + 9; peers = []         # click that ends the first gap of 100 ms from click nine on
        if c < 12:
            continue
        for j, b in enumerate(calls):
            h = np.diff(b["t"])
            if j != i and b["date"] == a["date"] and len(b["t"]) >= c and np.all(h[7:c - 1] < .1):
                e, p = abs((b["t"][c - 1] - b["t"][0]) - (a["t"][c - 1] - a["t"][0])), abs(pace(h) - pace(g))
                if e <= .1 and p <= .01:
                    peers.append((e + 4 * p, j))
        near = [len(calls[j]["t"]) - c <= 2 for _, j in sorted(peers)[:3]]
        out.append((a["date"], int(c), len(a["t"]) - c <= 2, float(np.mean(near)) if near else None, float(g[c - 2] / g[c - 3])))
    return out


def pace(g):
    k = 1 if g[1] > g[0] else 0
    return float(np.median(g[k + 1:k + 7] if g[k] >= .1 - 1e-10 else g[:6]))


def reading(f):
    """The planned reading, and the excess left without forecasts whose long gap could be one missed click (DOUBLE times the gap before)."""
    m = [x for x in f if x[3] is not None]; rest = [x[2] - x[3] for x in m if x[4] < DOUBLE]; by = defaultdict(float)
    for d, _, hit, e, _ in m:
        by[d] += hit - e
    n, o, e = len(m), sum(x[2] for x in m), sum(x[3] for x in m); v = sorted(by.values())
    ok = n >= 20 and len(by) >= 4
    good = ok and o - e >= max(3, .15 * n) and sum(v[:-1]) > 0 and sum(x > 0 for x in v) > sum(x < 0 for x in v) and sum(rest) > 0
    return f"{len(f)} forecasts, {n} matched on {len(by)} dates, ended within two clicks {o}, expected {e:.2f}, excess without possible missed clicks {sum(rest):.2f} on {len(rest)}: " + ("holds" if good else "fails" if ok else "too few cases")


def score(out, rows):
    if not count(out, rows):
        sys.exit("NO-GO: nothing is scored")
    for corrected in (False, True):
        f = forecasts(usable(collect(out, rows, corrected))); print("corrected" if corrected else "tape time", reading(f)); print("  ", f)


def listener(out, rows, moves=199):
    import hawaii_coda_effect as h
    rec = defaultdict(list)
    for r in rows:
        z = np.load(best(out, r["tape"])); k = z["lab"] >= 0
        t, d = np.rint(z["t"][k] * 1e5) / 1e5, np.rint(z["d"][k] * 1e7) / 1e4
        found = h.runs(t, d); calls = h.codas(found, d)
        rec[r["role"]].append({"date": r["date"], "tracks": h.tracks(t, d), "calls": calls, "codas": h.first(calls)})
    for role, x in rec.items():
        print(role); h.gate(x, 8, moves)


if __name__ == "__main__":
    out, what, rest = Path(sys.argv[1]), sys.argv[2], sys.argv[3:]; out.mkdir(parents=True, exist_ok=True)
    if what == "separate":
        separate(out, Path(rest[0]), rest[1:])
    else:
        dict(count=count, confirm=confirm, score=score, listener=listener)[what](out, list(csv.DictReader(open(rest[0]))), *rest[1:])
