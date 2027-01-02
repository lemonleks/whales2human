"""The checks under "Added after the score" in plan.md.

    python3 after.py oregon               check 1 and the two slips, from tables alone
    python3 after.py read OUT.csv         checks 2 and 3: fetches the sound around the confirmed Gulf ends again. No sound is kept
    python3 after.py score OUT.csv        checks 2 to 5
    python3 after.py readall OUT.csv      check 6: fetches the sound around all Gulf ends that are in a pair
    python3 after.py noise OUT.csv        checks 6 and 7"""
import csv
import importlib.util
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ARGS, sys.argv = sys.argv[1:], [sys.argv[0], "none"]
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("sound", HERE / "sound.py")
sound = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sound)
fast, js, E = sound.fast, sound.js, sound.E
say = lambda S, **k: fast.text(fast.result(*fast.count_local(S, **k)[1:]))


def cut(S, keep):
    """the collection with some hunts left out. keep: a yes or no for each hunt, block by block"""
    out = []
    for b, k in zip(S.blocks, keep):
        k = np.asarray(k, bool)
        if k.sum() > 1:
            c = fast.Block(b.group, b.x[k], b.y[k], b.z[k], b.ok)
            if hasattr(b, "four"):
                c.four, c.day = b.four[k], b.day
            out.append(c)
    return fast.Set(S.name, out, S.near, S.cell, S.least, S.apart, S.step, S.deal)


def oregon():
    S = fast.gulf()
    S.step = 30.
    print("Gulf, ends drawn on their own grid of 30 s:", say(S))
    _, O, D = fast.count_local(S)
    print(f"  and chance added up over all days, with a pair or not: {O[:, 0].sum() * fast.share(D.mean(2).sum(0)):.1f} expected")
    S = fast.oregon()
    ends = {(q["date"], f"{float(q['last']):.1f}", f"{float(q['delay']):.3f}"): int(q["after_1_60"]) / max(int(q["before_60_0"]), 1) for q in csv.DictReader(open(E / "oregon-ends" / "ends.csv"))}
    for most in (.5, .3):
        T = cut(S, [[ends[b.day, f"{y:.1f}", f"{z:.3f}"] < most for y, z in zip(b.y, b.z)] for b in S.blocks])
        print(f"Oregon, without tracks whose clicks go on at {most:.0%} of the rate or more, {sum(len(b.x) for b in T.blocks)} tracks: {say(T)}")


def gulf_ends(path=HERE / "ends-sound.csv"):
    """blocks of the Gulf with the label of each end: True, False, None (cannot be told) or 'alone' (in no pair)"""
    Q = {(q["site"], q["whale"]): sound.confirmed(q) for q in csv.DictReader(open(path))}
    F, _ = fast.slope.old(E / "gulf-pace", E / "joint-silence" / "noise.csv")
    return F, [[Q.get((f[0].split("/")[0], k), "alone") for k in f[5]] for f in F]


def moments():
    """joint: confirmed pairs within 2 minutes. single: confirmed ends without any other end within 5 minutes"""
    F, lab = gulf_ends()
    size = {t[:2]: t[2:4] for t in sound.ends()}
    out = []
    for (f, day, x, y, z, ids), c in zip(F, lab):
        site, name = f.split("/")
        a = js.start(name)
        for i in range(len(x)):
            if c[i] is not True:
                continue
            if all(abs(y[i] - y[j]) > 300 for j in range(len(x)) if j != i):
                out.append(("single", site, name, *size[site, name], y[i] - a, y[i] - a, z[i], z[i]))
            for j in range(i):
                if c[j] is True and abs(z[i] - z[j]) >= js.APART and min(y[i], y[j]) - max(x[i], x[j]) >= 300 and abs(y[i] - y[j]) <= 120:
                    p, q = (i, j) if y[i] <= y[j] else (j, i)
                    out.append(("joint", site, name, *size[site, name], y[p] - a, y[q] - a, z[p], z[q]))
    return out


def one(m):
    import soundfile as sf
    vla, tracks, noise = (fast.module(n, E / p) for n, p in (("vla", "gulf-pace/vla.py"), ("tracks", "gulf-pace/tracks.py"), ("noise", "joint-silence/noise.py")))
    kind, site, name, path, size, t1, t2, s1, s2 = m
    fs, far = int(vla.FS), noise.Far(noise.URL + path, size)
    f = sf.SoundFile(far)
    else_, back, copy, moved = [[], []], [[], []], [], []
    for side, start in ((0, t1 - 360), (1, t2 + 60)):
        for k in range(5):
            try:
                f.seek(int((start + 60 * k) * fs))
                x = f.read(60 * fs, dtype="float32", always_2d=True)
            except sf.LibsndfileError:
                far.seek(0)
                f = sf.SoundFile(far)
                continue
            d, n = vla.clicks(x)
            s = tracks.sine(d) if len(d) else np.zeros(0)
            else_[side].append(int(((abs(s - s1) >= .05) & (abs(s - s2) >= .05)).sum()))
            back[side].append(float(20 * np.log10(np.median(n[:, 1]))))
            if kind == "joint" and side == 0 and len(d):
                p, q = (np.sort(d[abs(s - c) <= .03, 0].astype(float)) for c in (s1, s2))
                if min(len(p), len(q)) >= 10:
                    share = lambda u, v: max(tracks.most(u, v), tracks.most(v, u)) / min(len(u), len(v))
                    copy.append(share(p, q))
                    moved.append(np.mean([share(p, np.sort((q + h) % 60)) for h in (20, 30, 40, 50)]))
    mid = lambda v: f"{np.median(v):.3f}" if len(v) else ""
    return [kind, site, name, f"{t1:.0f}", f"{t2:.0f}", f"{s1:.3f}", f"{s2:.3f}", mid(else_[0]), mid(else_[1]), mid(back[0]), mid(back[1]), mid(copy), mid(moved)]


def read(path):
    M = moments()
    print(len(M), "moments", flush=True)
    with ProcessPoolExecutor(2) as p, open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["kind", "site", "file", "first_end", "second_end", "sine_1", "sine_2", "elsewhere_before", "elsewhere_after", "background_before", "background_after", "repeats", "repeats_moved"])
        for r in p.map(one, M):
            w.writerow(r)
            f.flush()


def readall(path):
    T = [("end", s, n, p, z, e, e, a, a) for s, n, p, z, _, e, a, _ in sound.ends()]
    with ProcessPoolExecutor(2) as p, open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["site", "file", "whale", "end", "elsewhere_before", "elsewhere_after", "background_before", "background_after"])
        for t, r in zip(sound.ends(), p.map(one, T)):
            w.writerow([t[0], t[1], t[4], r[3], *r[7:11]])
            f.flush()


def without(S, rise, lab=None, name="", times=300):
    """the count without ends in a rise of the background, and without as many ends at random"""
    print(f"  {name} all: {say(S)}")
    near = []
    for b in S.blocks:
        i, j = np.triu_indices(len(b.x), 1)
        m = (abs(b.z[i] - b.z[j]) >= S.apart - 1e-9) & (np.minimum(b.y[i], b.y[j]) - np.maximum(b.x[i], b.x[j]) >= 300)
        c = m & (abs(b.y[i] - b.y[j]) <= S.near)
        k = np.zeros(len(b.x), int)                                                # 0 in no pair, 1 in a pair, 2 with a near end
        k[np.r_[i[m], j[m]]] = 1
        k[np.r_[i[c], j[c]]] = 2
        near.append(k)
    flat, up = np.concatenate(near), np.concatenate(rise)
    told = ~np.isnan(up)
    for q, text in ((2, "with another end within 2 minutes"), (1, "other ends of pairs")):
        v = up[(flat == q) & told]
        print(f"    {text}: {len(v)}, background {np.median(v):+.2f} dB in the middle, up by 1 dB or more at {np.mean(v >= 1):.0%}, by 2 at {np.mean(v >= 2):.0%}, by 3 at {np.mean(v >= 3):.0%}")
    rng = np.random.default_rng(5)
    for dB in (1, 2, 3):
        gone = np.where(told, up, -99) >= dB
        part = lambda g: [~g[a:a + len(b.x)] for a, b in zip(np.cumsum([0] + [len(b.x) for b in S.blocks]), S.blocks)]
        r = fast.result(*fast.count_local(cut(S, part(gone)))[1:])
        ran = []
        for _ in range(times):
            g = np.zeros(len(flat), bool)
            for q in (0, 1, 2):
                k = np.flatnonzero(flat == q)
                g[rng.choice(k, (gone & (flat == q)).sum(), replace=False)] = True
            ran.append(fast.result(*fast.count_local(cut(S, part(g)), draws=120)[1:], boot=10)["e"])
        print(f"    without {gone.sum()} ends in a rise of {dB} dB or more: {fast.text(r)}; as many at random {np.median(ran):+.1f} ({np.percentile(ran, 2.5):+.1f} to {np.percentile(ran, 97.5):+.1f})")


def noise(path):
    R = {(q["site"], q["whale"]): float(q["background_after"]) - float(q["background_before"]) if q["background_after"] and q["background_before"] else np.nan for q in csv.DictReader(open(path))}
    F, lab = gulf_ends()
    S = fast.gulf()
    S.step = 30.
    rise = [np.array([R.get((f[0].split("/")[0], k), np.nan) for k in f[5]]) for f in F]
    print("6. GULF")
    without(S, rise, name="ends,")
    keep = [[c is True or c == "alone" for c in k] for k in lab]
    T = cut(S, keep)
    without(T, [r[np.array(k)] for r, k in zip(rise, keep) if sum(k) > 1], name="confirmed ends,")
    S = fast.oregon()
    sc = sys.modules.get("oregon_score") or fast.module("oregon_score", E / "oregon-ends" / "score.py")
    M, up = sc.moments(str(E / "oregon-ends" / "tracks")), []
    for b in S.blocks:
        _, t, v = M[b.day]
        mid = lambda a, c: np.median(v[(t >= a) & (t < c)]) if ((t >= a) & (t < c)).sum() >= 15 else np.nan
        up.append(np.array([mid(y + 60, y + 360) - mid(y - 360, y - 60) for y in b.y]))
    print("7. OREGON")
    without(S, up, name="ends,", times=60)


def score(path):
    R = list(csv.DictReader(open(path)))
    v = lambda q, k: float(q[k]) if q[k] else np.nan
    for kind in ("joint", "single"):
        T = [q for q in R if q["kind"] == kind]
        left = [v(q, "elsewhere_after") / v(q, "elsewhere_before") for q in T if v(q, "elsewhere_before") >= 10]
        rise = [v(q, "background_after") - v(q, "background_before") for q in T]
        print(f"3. {kind}: {len(T)}, clicks elsewhere afterwards, as a share of before: middle {np.nanmedian(left):.2f} (quartiles {np.nanpercentile(left, 25):.2f} to {np.nanpercentile(left, 75):.2f}, {len(left)} with 10 a minute or more before), background {np.nanmedian(rise):+.2f} dB")
    J = [q for q in R if q["kind"] == "joint"]
    for q in J:
        print(f"   {q['site']}/{q['file']} {q['first_end']} and {q['second_end']} s, sines {q['sine_1']} and {q['sine_2']}: elsewhere {q['elsewhere_before']} to {q['elsewhere_after']}, background {v(q, 'background_after') - v(q, 'background_before'):+.1f} dB, repeats {q['repeats']}, moved {q['repeats_moved']}")
    echo = [q for q in J if v(q, "repeats") - v(q, "repeats_moved") >= .15]
    print(f"2. may be a whale and its echo: {len(echo)} of {len(J)}")
    t = sorted({(js.start(q["file"]) + float(q["first_end"])) for q in J})
    print(f"4. separate moments: {1 + sum(b - a > 300 for a, b in zip(t, t[1:]))}")
    S = fast.gulf()
    S.step = 30.
    _, lab = gulf_ends()
    keep = [[c is True or c == "alone" for c in k] for k in lab]
    T = cut(S, keep)
    print("   confirmed ends alone, drawn on 30 s:", say(T))
    G = sorted({b.group for b in T.blocks})
    L = []
    for g in G:
        U = cut(S, [[c and b.group != g for c in k] for b, k in zip(S.blocks, keep)])
        r = fast.result(*fast.count_local(U, draws=1200)[1:])
        L.append((r["e"], r["lo"], g))
    print(f"   one day left out: {min(L)[0]:+.1f} ({min(L)[1]:+.1f}) without {min(L)[2]} to {max(L)[0]:+.1f}, lower end above 0 in {sum(q[1] > 0 for q in L)} of {len(L)}")
    rng = np.random.default_rng(11)
    day = np.array([b.group for b, k in zip(S.blocks, lab) for c in k if c != "alone"])
    flat = np.array([c is True for k in lab for c in k if c != "alone"])
    real, more = fast.result(*fast.count_local(T, draws=300)[1:])["e"], []
    for _ in range(int(ARGS[2]) if len(ARGS) > 2 else 2000):
        new = flat.copy()
        for g in np.unique(day):
            new[day == g] = rng.permutation(new[day == g])
        it = iter(new)
        U = cut(S, [[True if c == "alone" else next(it) for c in k] for k in lab])
        O = np.sum([np.array(fast.tab(U, b, b.y[None]))[:, 0] for b in U.blocks], 0)
        more.append((O[1], O[0]))
    O = np.sum([np.array(fast.tab(T, b, b.y[None]))[:, 0] for b in T.blocks], 0)
    s = np.array([a / max(b, 1) for a, b in more])
    print(f"5. labels dealt anew within days: near share {s.mean():.0%} in the middle of {np.mean([b for _, b in more]):.0f} pairs, as high as {O[1]:.0f} of {O[0]:.0f} in {np.mean(s >= O[1] / O[0]):.1%} of {len(s)}")


if __name__ == "__main__":
    {"oregon": lambda: oregon(), "read": lambda: read(ARGS[1]), "score": lambda: score(ARGS[1]), "readall": lambda: readall(ARGS[1]), "noise": lambda: noise(ARGS[1])}[ARGS[0]]()
