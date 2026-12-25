"""Hunts with a known end, put into the sound of a spent day. Two real whales of ordinary loudness are copied: A for 40 minutes, B for 30.
In every second block B falls silent within three minutes after A, in the others 7 to 15 minutes before it.

    python3 plant.py FOLDER OUT"""
import os, sys, time
from multiprocessing import Pool
import numpy as np
from scipy import signal

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "oregon-pair"))
import pair, scan, track

FS, DATE, T0 = pair.FS, "2024-08-02", 1722556800
DONOR = dict(A=(757, 0.76, 2400, -1.4), B=(708, -0.22, 1800, -0.7))          # minute it begins, delay, s used, dB
MIDDLE = 21.5


def sound(z):
    f = lambda u, n: f"HYDBBA{u}/{DATE.replace('-', '/')}/{n}"
    x, late, *_ = pair.read(f(105, z["names"][0]))
    y, later, *_ = pair.read(f(110, z["names"][1]))
    return x, pair.line_up(y, later - late)


def cut(j):
    k, line = j
    a, b, z = S[k]
    x, y = sound(z)
    out = []
    for t, d in line:
        i, v = int(round((t - a) * FS)), (d + np.polyval(fit[k], t - a)) / 1000 * FS
        w = int(np.floor((t - a) * FS + v))
        if min(i, w) < 200 or max(i, w) > min(len(x), len(y)) - 900:
            continue
        tap = np.r_[np.linspace(0, 1, 64), np.ones(704), np.linspace(1, 0, 128)]
        out.append((t, (w - i - np.polyval(fit[k], t - a) / 1000 * FS) / FS * 1000, x[i - 128 : i + 768] * tap, y[w - 128 : w + 768] * tap))
    return out


def one(j):
    k, P = j
    a, b, z = S[k]
    p = f"{out}/{DATE}T{time.strftime('%H%M', time.gmtime(a + 2))}.npz"
    if os.path.exists(p):
        return
    x, y = (v.copy() for v in sound(z))
    for name, start, off in P:
        t, d, U, V = DON[name]
        for q in np.flatnonzero((t + start > a) & (t + start < b)):
            s = t[q] + start - a
            i = int(round(s * FS))
            v = i + (d[q] + off + np.polyval(fit[k], s)) / 1000 * FS
            w = int(np.floor(v))
            if min(i, w) < 200 or max(i, w) > min(len(x), len(y)) - 900:
                continue
            x[i - 128 : i + 768] += U[q]
            y[w - 128 : w + 768] += np.fft.irfft(np.fft.rfft(V[q]) * np.exp(-2j * np.pi * np.fft.rfftfreq(896) * (v - w)), 896)
    scan.SPEC.clear()
    t, level, band, ping = pair.hear(x)
    spec = pair.spectra(x, t)
    got = pair.delays(t, band, scan.analytic(y, *pair.BAND))
    f = pair.clock(ping, x, y)
    np.savez_compressed(p, seconds=len(x) / FS, late=z["late"], later=z["later"], t=t, level=level.astype("f4"), got=got.astype("f4"), fit=np.zeros(0) if f is None else f, noise=z["noise"], spec=spec, short=0)


folder, out = sys.argv[1:3]
S = track.slots(folder, DATE)
S, fit, _ = track.usable(S)
if __name__ == "__main__":
    os.makedirs(out, exist_ok=True)
    os.environ["ALL"] = "1"
    K = track.day(folder, DATE)[0]
    DON = {}
    for name, (m, d, use, db) in DONOR.items():
        q = min((q for q in K if abs(q[2] - d) < 0.05), key=lambda q: abs((q[0] - T0) / 60 - m))
        c = np.load(f"{folder}/trains-{DATE}.npy")
        g = np.arange(q[0], q[1], 30.0)
        c = c[np.isin(c[:, 0], q[4])]
        c = c[c[:, 0] < q[0] + use]
        J = [(k, c[(c[:, 0] >= a) & (c[:, 0] < b), :2]) for k, (a, b, _) in enumerate(S)]
        with Pool(4) as p:
            R = [x for r in p.map(cut, [j for j in J if len(j[1])]) for x in r]
        t = np.array([r[0] for r in R])
        DON[name] = t - t[0], np.array([r[1] for r in R]), np.array([r[2] for r in R]) * 10 ** (db / 20), np.array([r[3] for r in R]) * 10 ** (db / 20)
        print(name, len(t), "clicks", round((t[-1] - t[0]) / 60, 1), "min, delay", DON[name][1].mean().round(3), flush=True)
    rng, plan = np.random.default_rng(4), []
    path = lambda name, u: np.interp(u, DON[name][0], DON[name][1])
    def far(name, start, avoid):
        """a delay taken at random from those where the copy keeps 0.06 ms from real whales heard at once (the rule for pairs) and 0.15 ms from the other copies"""
        n, u, best = DONOR[name][2], np.arange(0, DONOR[name][2], 60.0), []
        for o in np.arange(-0.95, 1.0, 0.02):
            v = path(name, u) + o
            if v.min() < -0.5 or v.max() > 0.95 or abs(np.median(v) - pair.KNOCK) < 0.06:
                continue
            e = [np.median(abs(q[2] - v[(start + u >= q[0]) & (start + u <= q[1])])) for q in K if ((start + u >= q[0]) & (start + u <= q[1])).sum() > 4]
            if min(e + [9]) >= 0.06 and min([abs(np.median(v) - x) for x in avoid] + [9]) >= 0.15:
                best.append(o)
        return rng.choice(best) if best else None
    last = []
    for b in range(27):
        k = b * 9
        if k + 9 > len(S) or S[k + 8][1] - S[k][0] > 2760:
            continue
        s = S[k][0] + 90
        if s < T0 + 818 * 60 and s + 2700 > T0 + 703 * 60:
            continue
        joint = b % 2 == 0
        end = s + DON["A"][0][-1]
        e2 = end + rng.uniform(0, 180) if joint else end - rng.uniform(420, 900)
        o = far("A", s, last)
        if o is None:
            continue
        s2 = e2 - DON["B"][0][-1]
        mA = np.median(DON["A"][1]) + o
        oB = far("B", s2, last + [mA])
        if oB is None:
            continue
        last = [mA, np.median(DON["B"][1]) + oB]
        plan.append((k, joint, ("A", s, o), ("B", s2, oB)))
    print(len(plan), "blocks", flush=True)
    with Pool(3) as p:
        for _ in p.imap_unordered(one, [(k + i, w) for k, _, *w in plan for i in range(9)]):
            pass
    np.save(out + "/plan.npy", np.array([(k, j, w[0][1], w[0][2], w[1][1], w[1][2]) for k, j, *w in plan]))
    np.save(out + "/donors.npy", np.array([DON["A"][0][-1], DON["B"][0][-1], np.median(DON["A"][1]), np.median(DON["B"][1])]))
