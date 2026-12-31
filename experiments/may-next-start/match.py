"""One-sided nominations, receiver-blind pressure matching."""

from pathlib import Path
import numpy as np
from scipy import signal, ndimage
import soundfile as sf
import csv
import hashlib
import sys

HERE = Path(__file__).resolve().parent
D = Path(sys.argv[1]) if len(sys.argv) > 1 else None
F = 60000
pairs = [("a15", "b19", 1.19), ("a16", "b21", -18.28)]
shifts = [0] + [
    s * x
    for x in (
        25,
        50,
        100,
        150,
        200,
        300,
        400,
        500,
        700,
        1000,
        1500,
        2000,
        3000,
        4000,
        5000,
    )
    for s in (-1, 1)
]


def source(k):
    return D / f"sw140{k[0]}_Coda_{k[1:]}"


def marks(k):
    import xlrd

    s = xlrd.open_workbook(str(source(k).with_suffix(".xls"))).sheet_by_index(0)
    return {
        i + 1: np.array([float(y) for y in s.row_values(i)[4:] if y != ""])
        for i in range(1, s.nrows)
        if s.cell_value(i, 0) != ""
    }


def db(a, b=1):
    return 20 * np.log10(np.maximum(a, 1.0e-6) / np.maximum(b, 1.0e-6))


def rail(x):
    return int(x.min() <= -32760 or x.max() >= 32760)


class Audio:
    def __init__(self, k, high=False):
        self.k = k
        self.x, f = sf.read(source(k).with_suffix(".flac"), dtype="int16")
        assert self.x.ndim == 1 and f == F
        self.y = signal.sosfiltfilt(
            signal.butter(
                4,
                (5000, 16000) if high else (2000, 20000),
                btype="bandpass",
                fs=f,
                output="sos",
            ),
            self.x,
        )
        self.p = np.sqrt(np.maximum(ndimage.uniform_filter1d(self.y**2, 24), 0.0))

    def edge(self, t):
        return not (3300 <= t <= len(self.x) - 3300)

    def core(self, j):
        if self.edge(j):
            return None
        t = j - 120 + np.argmax(self.p[j - 120 : j + 121])
        if self.edge(t):
            return None
        w = self.y[t - 30 : t + 30]
        rms = np.linalg.norm(w) / np.sqrt(60)
        return (
            t,
            w / (60 * max(rms, 1.0e-9)),
            rms,
            self.noise(t),
            rail(self.x[t - 30 : t + 30]),
        )

    def noise(self, t):
        return max(
            1.0,
            np.median(
                np.sqrt(
                    np.mean(self.y[t - 3000 : t + 3000].reshape(100, 60) ** 2, axis=1)
                )
            ),
        )

    def receiver(self, c, off, template=None):
        if c is None:
            return
        t, w, level, ref, r = c
        q = t + off
        if self.edge(q):
            return
        y = self.y[q - 750 : q + 750]
        rms = np.sqrt(
            np.maximum(np.convolve(y * y, np.ones(60) / 60, "valid"), 1.0e-10)
        )
        pr = np.correlate(y, w if template is None else template, "valid")
        rho = pr / rms
        bg = self.noise(q)
        ok = (abs(rho) >= 0.55) & (rms >= bg * 10**0.6) & (level >= ref * 10**0.6)
        score = np.where(ok, abs(pr) / bg, 0.0)
        return (q, rms, rho, score, bg)


def best31(c, rc, radius):
    # For exact maxima, grouped maxima covering every corridor center with the same winner.
    if rc is None:
        return
    q, rms, rho, score, bg = rc
    peaks = ndimage.maximum_filter1d(score, 2 * radius + 1, mode="constant", cval=0.0)
    strong = (rms >= 1000) | (c[2] >= 1000)
    big = ndimage.maximum_filter1d(
        np.where(strong, score, 0), 2 * radius + 1, mode="constant", cval=0.0
    )
    return np.stack(
        (peaks > 0, (peaks > 0) & (big == peaks), np.log2(np.maximum(1.0, peaks)))
    )


def rank(c, rec, radius=15, sweep=None):
    if any(v is None for v in rec):
        return dict(opening=0, n=0, score=0, valid=0, inside=0), None
    if sweep is None:
        sweep = [best31(u, v, radius) for u, v in zip(c, rec)]
    y = np.array(sweep)
    p = y[:3, 0].sum(0)
    n = y[:, 0].sum(0)
    s = y[:, 2].sum(0)
    good = (p == 3) & (y[:3, 1].sum(0) >= 2) & (n * 2 >= len(rec))
    # Restrict to full-width corridors within ±12 ms.
    index = np.arange(radius, len(s) - radius)
    kval = good[index] * (len(rec) + 1) + n[index] + s[index] / 10000.0
    j = index[np.argmax(kval)]
    return dict(
        opening=int(p[j]), n=int(n[j]), score=s[j], valid=int(good[j]), inside=1
    ), j


def unpack(u, v, rec, j, c, radius):
    q, rms, rho, score, bg = rec
    t, w, level, ref, r = c
    a = j - radius
    b = j + radius + 1
    k = a + np.argmax(score[a:b])
    ok = int(score[k] > 0)
    if not ok:
        k = a + np.argmax(abs(rho[a:b]))
    time = q + k - 720
    la = u.p[t - 720 : t + 721].max()
    lb = v.p[q - 720 : q + 721].max()
    return dict(
        src=t / F,
        dst=time / F,
        offset=(k - 720) / 60,
        source=level,
        receiver=rms[k],
        cos=rho[k],
        snS=db(level, ref),
        snR=db(rms[k], bg),
        clipS=r,
        clipR=rail(v.x[time - 30 : time + 30]),
        ok=ok,
        side=(1 if u.k[0] == "a" else -1) * db(level, rms[k]),
        broad=(1 if u.k[0] == "a" else -1) * db(la, lb),
    )


def key(d):
    return d["valid"], d["n"], d["score"]


def judge(allres):
    actual = allres[0]
    other = [v for v in allres[1:] if v["inside"]]
    eligible = [v for v in other if v["valid"]]
    ge = sum(key(q) >= key(actual) for q in eligible)
    return dict(
        controls=len(other),
        passing=len(eligible),
        tie_n=sum(v["n"] >= actual["n"] for v in eligible),
        ge=ge,
        confirm=int(actual["valid"] and not ge and len(other) > 0),
    )


def level(v, ix, p):
    if v.edge(p):
        return
    j = ix[np.searchsorted(ix, p - 720) : np.searchsorted(ix, p + 721)]
    r = v.p[j]
    return (j - p, r, v.noise(p) * 10**0.6, v.p[p - 720 : p + 721].max())


def test(links, c):
    if any(v is None for v in links):
        return
    hist = []
    for z, r, floor, peak in links:
        dp = np.zeros(1441)
        dp[720 + z[(r >= floor) & (r >= c * peak)]] = 1
        hist.append(ndimage.maximum_filter1d(dp, 31)[15:-15])
    x = np.array(hist)
    ok = x[:3].sum(0) == 3
    n = x.sum(0)
    j = np.argmax(n + len(links) * ok)
    return dict(
        valid=int(ok[j] and n[j] * 2 >= len(links)), n=int(n[j]), lag=(j - 705) / 60
    )


def validate(folder):
    pins = (HERE / "inputs.sha256").read_text().splitlines()
    assert len(pins) == 8
    for line in pins:
        digest, name = line.split()
        with (folder / name).open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == digest, name


def directions(u, v, offset):
    peaks = signal.find_peaks(v.p, distance=60)[0]
    off = round(offset * F)
    for line, times in marks(u.k).items():
        cs = [u.core(round(t * F)) for t in times]
        rows = []
        for d in shifts:
            rec = [v.receiver(c, off + 60 * d) for c in cs]
            info, j = rank(cs, rec)
            rows.append(info)
            if d == 0 and j is not None:
                if (u.k, line) in (("a15", 9), ("a15", 16), ("b21", 5)):
                    swaps = 0
                    for shift in range(1, len(cs)):
                        rec_alt = [
                            v.receiver(c, off, cs[(i + shift) % len(cs)][1])
                            for i, c in enumerate(cs)
                        ]
                        alt, _ = rank(cs, rec_alt)
                        swaps += int(alt["valid"] and key(alt) >= key(info))
                    print(
                        u.k,
                        line,
                        "lag ms",
                        round((j - 720) / 60, 3),
                        "rival rotations",
                        swaps,
                    )
                picked = [unpack(u, v, y, j, x, 15) for y, x in zip(rec[:3], cs[:3])]
        actual = rows[0]
        if actual["valid"]:
            for shift, row in zip(shifts[1:], rows[1:]):
                if row["valid"] and key(row) >= key(actual):
                    print(u.k, line, "rival displacement ms", shift)
        if not actual["inside"]:
            yield dict(k=u.k, line=line, inside=0, **judge(rows))
            continue
        tests = [
            test([level(v, peaks, c[0] + off + 60 * d) for c in cs], 0.5)
            for d in shifts
        ]
        target = tests[0]
        env = target["valid"] and not any(
            r and r["valid"] and r["n"] >= target["n"] for r in tests[1:]
        )
        side = np.median([q["side"] for q in picked])
        first = picked[0]
        yield dict(
            k=u.k,
            line=line,
            **actual,
            **judge(rows),
            median=np.median([q["source"] for q in picked]),
            rail=sum(q["clipS"] or q["clipR"] for q in picked),
            side="A" if side >= 6 else "B" if side <= -6 else "?",
            envelope=int(env),
            coreA=round(F * first["src" if u.k[0] == "a" else "dst"]),
            coreB=round(F * first["src" if u.k[0] == "b" else "dst"]),
        )


def assemble(a, b, o, tests):
    groups = [
        (k, i, t - offset)
        for k, offset in [(a, 0), (b, o)]
        for i, t in marks(k).items()
    ]
    groups.sort(key=lambda r: r[2][0])
    seen = set()
    pool = []
    for k, i, t in groups:
        if (k, i) in seen:
            continue
        mates = [
            (l, j, g) for l, j, g in groups if k != l and abs(t[0] - g[0]) <= 0.012
        ]
        assert len(mates) <= 1
        members = [(k, i, t)] + mates
        seen.update((l, j) for l, j, _ in members)
        candidates = [tests[l, j] for l, j, _ in members if tests[l, j]["inside"]]
        if not candidates:
            continue
        best = max(candidates, key=lambda d: (d["confirm"], d["valid"], d["median"]))
        ids = {l: j for l, j, _ in members}
        first = next(g[0] for l, j, g in members if l == best["k"])
        pool.append(
            dict(
                pair=a,
                a=ids.get(a, 0),
                b=ids.get(b, 0),
                time=first,
                source=best["k"],
                row=best["line"],
                support=best["n"],
                **{
                    c: best[c]
                    for c in (
                        "valid",
                        "confirm",
                        "envelope",
                        "rail",
                        "side",
                        "coreA",
                        "coreB",
                    )
                },
            )
        )
    return sorted(pool, key=lambda r: r["time"])


def sheet_check(pool):
    # Recount eligible links on each original sheet's own clock.
    sys.path.insert(0, str(HERE))
    from count import select

    data = [{k: str(v) for k, v in row.items()} for row in pool]
    for mode, expected in [("main", (3, 46)), ("rivals", (5, 48))]:
        n = changed = 0
        for a, b, o in pairs:
            g = select([r for r in data if r["pair"] == a], mode)
            for k in (a, b):
                marks_by_row = marks(k)
                indices = [j for j, t in enumerate(g) if t[k[0]] != "0"]
                for i, j in zip(indices, indices[1:]):
                    t = marks_by_row[int(g[i][k[0]])][0]
                    span = marks_by_row[int(g[j][k[0]])][0] - t
                    assert span > 0
                    if 0.1 <= span < 8:
                        n += 1
                        if j > i + 1:
                            changed += 1
                            dt = int(g[i + 1]["core" + k[0].upper()]) / F - t
                            print(
                                mode,
                                k,
                                g[i][k[0]],
                                g[j][k[0]],
                                "sheet to next core",
                                round(span, 6),
                                round(dt, 6),
                            )
        assert (changed, n) == expected


def replay():
    validate(D)
    tests = {}
    pool = []
    for a, b, o in pairs:
        x, y = Audio(a), Audio(b)
        for u, v, offset in [(x, y, o), (y, x, -o)]:
            for r in directions(u, v, offset):
                tests[r["k"], r["line"]] = r
        pool.extend(assemble(a, b, o, tests))
    values = list(tests.values())
    counts = [len(values)] + [
        sum(v.get(k, 0) for v in values)
        for k in ("inside", "valid", "confirm", "controls", "passing")
    ]
    print("directions, covered, valid, confirmed, shifts, valid shifts", counts)
    assert counts == [72, 67, 61, 58, 1998, 64]
    assert len(pool) == 39
    sheet_check(pool)
    for v in pool:
        # Keep acoustic sample indices, without publishing any worksheet times.
        del v["time"]
        assert (
            abs(
                v["coreB"]
                - v["coreA"]
                - round(F * dict((a, o) for a, b, o in pairs)[v["pair"]])
            )
            <= 720
        )
    return [{k: str(v) for k, v in row.items()} for row in pool]


if __name__ == "__main__":
    if not __debug__ or D is None:
        raise SystemExit("Use python3 -IB match.py PATH_TO_ORIGINALS")
    with (HERE / "arrivals.tsv").open() as f:
        expected = list(csv.DictReader(f, delimiter="\t"))
    assert replay() == expected
    print("All 39 grouped rows match")
