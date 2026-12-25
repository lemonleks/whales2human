"""Audio-level gate: made-up recordings through the whole program, sound first.

    python gate_audio.py AUDIO_DIR CLICK_DIR GEOMETRY.json [--worlds 20] > OUT.txt

The noise has the spectrum, and the likeness between hydrophones, of the real
minute with the fewest clicks. Whales are placed through the fitted geometry.
"""
import argparse, json, math, os, pathlib
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np
import soundfile as sf
from concurrent.futures import ProcessPoolExecutor
from scipy.signal import csd
from scipy.fft import irfft, rfftfreq, next_fast_len
import clicks as C, geometry as G, trains as T, verdict as V

FS, LONG = 16000, 539.0


def quiet_minute(audio, tables):
    best = min(((np.sum((z["t"] >= s) & (z["t"] < s + 60)), n, s) for n, z in tables.items()
                for s in range(0, int(z["seconds"]) - 60, 30)))
    x, fs = sf.read(pathlib.Path(audio) / f"{best[1]}Z.flac", start=best[2] * FS, frames=60 * FS, always_2d=True)
    cross = np.empty((513, 4, 4), complex)
    for i in range(4):
        for j in range(4):
            cross[:, i, j] = csd(x[:, j], x[:, i], fs, nperseg=1024)[1]
    cross += np.eye(4) * 1e-9 * np.real(np.trace(cross, axis1=1, axis2=2))[:, None, None] + np.eye(4) * 1e-30
    return best, np.linalg.cholesky(cross)


def noise(root, n, rng):
    m = next_fast_len(n); k = m // 2 + 1; x = np.empty((n, 4), np.float32)
    white = [rng.standard_normal(k) + 1j * rng.standard_normal(k) for _ in range(4)]
    f = rfftfreq(m, 1 / FS); grid = np.linspace(0, FS / 2, 513)
    for i in range(4):
        s = sum(white[j] * (np.interp(f, grid, root[:, i, j].real) + 1j * np.interp(f, grid, root[:, i, j].imag)) for j in range(i + 1))
        x[:, i] = irfft(s * math.sqrt(FS * m / 4), m)[:n]
    return x


def ticks(rng):
    """Click times: intervals 0.5-1.0 s (one mean per whale), 5% jitter."""
    mean = rng.uniform(0.5, 1.0); t = rng.uniform(0, 1) + np.cumsum(mean * (1 + 0.05 * rng.standard_normal(int(LONG / mean) + 50)))
    return t[t < LONG - 1.5]


def course(rng, az0, velocity=None):
    """Azimuth (degrees) as a function of time for a whale on a straight line; elevation as in the real trains."""
    r = rng.uniform(800, 3000); el = math.radians(rng.uniform(6, 35))
    if velocity is None:
        way = rng.uniform(0, 2 * math.pi); velocity = rng.uniform(0.7, 1.8) * np.array([math.cos(way), math.sin(way)])
    p0 = r * np.array([math.cos(math.radians(az0)), math.sin(math.radians(az0))]); h = r * math.tan(el)

    def where(t):
        p = p0 + np.outer(np.asarray(t) - LONG / 2, velocity)
        return np.degrees(np.unwrap(np.arctan2(p[:, 1], p[:, 0]))), np.arctan2(h, np.hypot(p[:, 0], p[:, 1]))
    return where


def world(kind, k, root, A):
    rng = np.random.default_rng([{"a": 1, "b": 2, "c": 3, "d": 4}[kind], k])
    x = noise(root, int(LONG * FS), rng)
    env = sum(np.abs(C.filtered(x[:60 * FS, c].astype(float), FS)) for c in range(4)) / 4
    level = float(np.median(env)); az0 = rng.uniform(0, 360); part = rng.uniform(20, 180) * rng.choice([-1, 1])
    first = course(rng, az0); t1 = ticks(rng); planted = []
    if kind == "c":                                          # one whale and its late copy, moving in a mirror
        t2 = t1 + rng.uniform(0.04, 0.4); away = rng.uniform(20, 90) * rng.choice([-1, 1])
        second = lambda t: (2 * az0 + away - first(t)[0], first(t)[1])
        planted = [(t1, first), (t2, second)]
    elif kind == "b":
        way = rng.uniform(0, 2 * math.pi); v = rng.uniform(0.7, 1.8) * np.array([math.cos(way), math.sin(way)])
        planted = [(t1, course(rng, az0, v)), (ticks(rng), course(rng, az0 + part, v))]
    else:
        planted = [(t1, first), (ticks(rng), course(rng, az0 + part))]
    turn = 0.02 if kind == "d" else 0.0
    back = np.linalg.inv(A); truth = []
    for t, where in planted:
        az, el = where(t); az = az + turn * (t - LONG / 2); truth.append((t, az))
        rad = np.radians(az)
        u = np.c_[np.cos(el) * np.cos(rad), np.cos(el) * np.sin(rad), np.sin(el)]
        tau = np.c_[np.zeros(len(t)), u @ back.T]
        amp = level * 10 ** (np.clip(rng.uniform(16, 24) + 2 * rng.standard_normal(len(t)), 14, 26) / 20)
        tone, width = rng.uniform(3000, 4000), rng.uniform(0.00015, 0.0003)      # Hz, s
        base = np.round(t * FS).astype(int)
        for c in range(4):
            s = (base[:, None] + np.arange(-48, 49)) / FS - (t + tau[:, c])[:, None]
            x[base[:, None] + np.arange(-48, 49), c] += amp[:, None] * np.exp(-0.5 * (s / width) ** 2) * np.cos(2 * np.pi * tone * s)
    z = C.table(x, FS)
    return kind, k, z, truth


def judge(kind, got, A):
    names = {k: "AMAR000." + str(np.datetime64("2020-01-01") + np.timedelta64(2 * k, "D")).replace("-", "") + "T050000" for k, _, _ in got}
    trains, count = [], {}
    signs, big, found, planted = [], [], 0, 0
    for k, z, truth in got:
        mine = T.trains_of(z, A, FS, count=count); planted += len(truth)
        for tr in mine:
            tr.update(name=names[k], start=T.start_of(names[k]), day=names[k][:16], recorder="AMAR000")
            miss = [abs(float(T.wrap(np.interp(tr["t"].mean(), t, az) - T.at(tr, tr["t"].mean())))) for t, az in truth]
            t, az = truth[int(np.argmin(miss))]
            mean = T.drift(tr["t"], tr["az"], tr["t"][0], tr["t"][-1])
            true = np.polyfit(t, az, 1)[0]
            if mean is not None:
                signs.append(mean[0] * true > 0); big.append(abs(true) * LONG >= 1.0)
        found += sum(any(abs(float(T.wrap(T.at(tr, 270.0) - np.interp(270.0, t, az)))) < 5 for tr in mine) for t, az in truth)
        trains += mine
    signs, big = np.array(signs), np.array(big)
    rows, _ = T.pairs_of(trains)
    print(f"world ({kind}): {len(got)} recordings, {count}; planted whales with a train {found} of {planted}")
    print(f"  sign of drift right: {signs.mean():.1%} of {len(signs)} trains; {signs[big].mean():.1%} of the {big.sum()} that truly move 1 degree or more")
    share = lambda ways: [V.twin(trains[int(r[0])]["t"], trains[int(r[1])]["t"], ways) for r in rows]
    three, one = np.array(share(("nearest", "next", "before"))), np.array(share(("nearest",)))
    flag = (three[:, 0] >= 0.5) & (three[:, 1] < 0.2); flag1 = (one[:, 0] >= 0.5) & (one[:, 1] < 0.2)
    print(f"  pairs {len(rows)}; flagged as twins {flag.mean():.0%} (nearest click only, as first written: {flag1.mean():.0%}); largest control {three[:, 1].max():.2f}")
    days = sorted({t["day"] for t in trains}); num = {d: k for k, d in enumerate(days)}
    dp = np.array([num[trains[int(r[0])]["day"]] for r in rows]); used = np.unique(dp); dp = np.searchsorted(used, dp)
    za, zb = V.clip(rows[:, 3], rows[:, 4]), V.clip(rows[:, 5], rows[:, 6])
    r = V.tests(rows[:, 2], za, zb, dp, len(used), flag, V.boot_weights(len(used)), {})
    table = V.strangers(trains, rows)
    if len(table):
        d = V.Draws(table, dp, np.array([num[t["day"]] for t in trains]), 5); u = d.use
        obs = float(V.ratio((rows[u, 2] * za[u] * zb[u]).sum(), np.abs(rows[u, 2] * za[u] * zb[u]).sum()))
        p = V.p_of(obs, d.scores(za, table[:, 2], V.clip(table[:, 3], table[:, 4])))
        other = V.strangers(trains, V.swapped(rows))
        p_day, p_same = (x[2] for x in V.against_strangers(rows[:, 2], za, zb, table, V.clip(table[:, 3], table[:, 4]), other,
                                                           V.clip(other[:, 3], other[:, 4]), dp, len(used), V.boot_weights(len(used))))
    else:
        d, p, p_day, p_same = None, 1.0, 1.0, 1.0
    a, (word, five) = V.verdict_a(r), V.verdict_b(r, p, p_day, p_same, flag.mean())
    print(f"  S {r['S']:+.2f} ({r['ci'][0]:+.2f} to {r['ci'][1]:+.2f}), same {r['same']:+.2f}, opposite {r['opposite']:+.2f}, "
          f"without twins ({r['ci_no_twins'][0]:+.2f} to {r['ci_no_twins'][1]:+.2f}), p {p:.4f}, p_day {p_day:.4f}, on the same pairs {p_same:.4f}; {0 if d is None else len(d.use)} pairs with a stranger. A {a}; B {word}, five conditions met: {five}")
    return signs.mean(), flag.mean(), word == "stands" or five


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("audio"); p.add_argument("clicks"); p.add_argument("geometry"); p.add_argument("--worlds", type=int, default=20)
    a = p.parse_args()
    A = np.array(json.loads(pathlib.Path(a.geometry).read_text())["A"])
    best, root = quiet_minute(a.audio, G.read(a.clicks, "AMAR705"))
    print("noise from", best[1], "second", best[2], "with", best[0], "clicks from 11 dB in 60 s")
    got = {}
    with ProcessPoolExecutor(3) as pool:
        for job in [pool.submit(world, kind, k, root, A) for kind in "abcd" for k in range(a.worlds)]:
            kind, k, z, truth = job.result(); got.setdefault(kind, []).append((k, z, truth))
    r = {kind: judge(kind, got[kind], A) for kind in "abcd"}
    for kind in "abcd":
        print(f"REQUIRED sign of drift for 90% of trains, world ({kind}): {r[kind][0]:.1%}", "pass" if r[kind][0] >= 0.9 else "FAIL")
    print(f"REQUIRED copy flagged as twin in 90%, world (c): {r['c'][1]:.0%}", "pass" if r["c"][1] >= 0.9 else "FAIL")
    for kind in "ad":
        print(f"REQUIRED B not 'stands' in world ({kind}):", "FAIL" if r[kind][2] else "pass")
