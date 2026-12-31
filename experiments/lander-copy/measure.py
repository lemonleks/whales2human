"""measure.py: whales.csv from the sound. Two passes.

  python3 measure.py ear SOUND_FOLDER EAR_FOLDER PROGRAM     `two-echoes ear` over recordings.csv, one text file each
  python3 measure.py table SOUND_FOLDER EAR_FOLDER OUT.csv   the shift between two hydrophones and the angle from four

Needs numpy, scipy and soundfile. The shape of a lander and its vertical are those of @abarsegov
(experiments/adeon/calibration.json, experiments/lander-moved/verticals.json)."""
import csv, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

HERE = Path(__file__).resolve().parent
DEPTH = {"705": 868, "384": 868, "679": 790, "509": 790, "532": 460, "706": 401}  # m, only opens the search
FS = 48000
BAND = signal.butter(4, [2000, 7400], "bandpass", fs=FS, output="sos")
C = 1500.0
CORNER = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]], float) * 0.589 / (2 * 2**0.5)
PAIRS = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
SOLVE = np.linalg.pinv(np.array([CORNER[j] - CORNER[i] for i, j in PAIRS]))
SITE = {"705": "ble", "384": "ble", "679": "sav", "509": "sav"}
CAL = json.load(open(HERE.parent / "adeon/calibration.json"))
UP = json.load(open(HERE.parent / "lander-moved/verticals.json"))


def frame(name):
    n, d = name[4:7], name[8:16]
    if n not in SITE:
        return None
    c = CAL[SITE[n] + "AMAR" + n]
    up = np.array(c["up"])
    if n == "384":  # this lander tilted twice
        up = np.array(UP["to 25 September 2019" if d < "20190930" else "3 to 23 October 2019" if d <= "20191027"
                         else "from 28 October 2019" if d <= "20191104" else "from 5 November 2019"])
    return np.array(c["T"]), up / np.linalg.norm(up)


def likeness(s, u):
    k = np.correlate(s, u, "valid")
    e = np.cumsum(np.r_[0, s**2])
    return k / np.sqrt((e[len(u):] - e[:-len(u)]) * (u**2).sum() + 1e-20)


def curves(y, at):
    """loudness after each click, dB, from its loudest moment, 0 to 9 ms"""
    out = []
    for i in at:
        e = np.convolve(np.abs(signal.hilbert(y[i - 600:i + 1448]))**2, np.ones(9) / 9, "same")
        j = 576 + int(e[576:624].argmax())
        out.append(10 * np.log10(e[j:j + 432] / e[j] + 1e-6))
    return np.array(out)


def later(a, b, ms):
    """how much later the bump near ms stands in the curves b than in a, ms, and how alike the two are there"""
    n = np.arange(432) / 48
    level = lambda c: c - np.convolve(np.pad(c, 48, mode="edge"), np.ones(97) / 97, "valid")
    u, v = level(np.median(a, 0)), level(np.median(b, 0))
    i = np.flatnonzero((n >= ms - 0.7) & (n <= ms + 0.7))
    steps = range(-48, 49)
    s = [np.dot(u[i], v[np.clip(i + k, 0, 431)]) / (np.linalg.norm(u[i]) * np.linalg.norm(v[np.clip(i + k, 0, 431)]) + 1e-12) for k in steps]
    k = int(np.argmax(s))
    return steps[k] / 48, s[k]


def angle(x, times, f):
    """sin of the angle above the true horizon from four hydrophones, the upright part of the arm 3 to 1, lag of 3 after 1"""
    T, up = f
    arm = -(CORNER[2] - CORNER[0]) @ np.linalg.inv(T)
    G = []
    for i in (times * FS).round().astype(int):
        if i < 900 or i > len(x) - 1700:
            continue
        i = i - 24 + int(np.abs(x[i - 24:i + 36, 0]).argmax())
        u, g, ok = x[i - 72:i + 72, 0], [0.0], True
        for ch in (1, 2, 3):
            k = likeness(x[i - 112:i + 112, ch], u)
            j = int(k.argmax())
            ok &= bool(k[j] >= 0.6 and 0 < j < len(k) - 1)
            if ok:
                g.append(j - 40 + 0.5 * (k[j - 1] - k[j + 1]) / (k[j - 1] - 2 * k[j] + k[j + 1]))
        if ok:
            G.append(g)
    if len(G) < 15:
        return None
    G = np.array(G) / FS
    q = (-np.array([G[:, j] - G[:, i] for i, j in PAIRS]).T @ SOLVE.T * C) @ T.T
    n = np.linalg.norm(q, axis=1)
    k = abs(n - 1) < 0.15
    if k.sum() < 15:
        return None
    s = float(np.median(q[k] / n[k, None] @ up))
    return s, float(arm @ up), float(np.median(G[:, 2]) * 1e3)


def one(job):
    sound, text, name, look = job
    L = [l.split() for l in open(text) if l[0] != "#"]
    W = [l for l in L if l[0] == "whale"]
    out = []
    if not W:
        return out
    raw, sr = sf.read(sound, dtype="float32", always_2d=True)
    x = signal.sosfiltfilt(BAND, signal.resample_poly(raw, FS // sr, 1, axis=0), axis=0)
    y = x[:, [0, 2]]
    for w in W:
        rows = [l for l in L if l[0] == w[1]]
        ms = float(np.median([float(l[4]) for l in rows]))
        t = np.unique([float(v) for l in L if l[0] == "clicks" and l[1] == w[1] for v in l[3:]])
        K, G = [], []
        for i in (t * FS).round().astype(int):
            if i < 900 or i > len(y) - 1700:
                continue
            i = i - 24 + int(np.abs(y[i - 24:i + 36, 0]).argmax())
            z = likeness(y[i - 102:i + 102, 1], y[i - 72:i + 72, 0])
            j = int(z.argmax())
            if z[j] >= 0.6:
                K.append(i)
                G.append((j - 30) / 48)
        if len(K) < 15:
            continue
        K, lag = np.array(K), float(np.median(G))
        m = int(round(lag * 48))
        shift, like = later(curves(y[:, 1], K + m), curves(y[:, 0], K), ms)
        # planted: the same sound with a copy from a seabed 5 m under the lower hydrophone
        s = float(np.clip(lag * 1.5 / 0.5, 0.05, 1))
        planted = ""
        if 10 * s / 1.495 > 1.5:
            p = y.copy()
            for h, ch in ((5.5, 0), (5, 1)):
                n = int(round(2 * h * s / 1.495 * 48))
                p[n:, ch] += 0.5 * y[:-n, ch]
            planted = round(later(curves(p[:, 1], K + m), curves(p[:, 0], K), 10 * s / 1.495)[0], 4)
        f = frame(name)
        a = angle(x, t, f) if f and look == "2" and float(w[2]) >= 4 else None
        out.append(dict(look=look, recording=name, whale=w[1], score=w[2], clicks=len(K), copy_ms=round(ms, 3), pair_lag_ms=round(lag, 4),
                        shift_ms=round(shift, 4), likeness=round(like, 4), planted_ms=planted,
                        sin_angle=round(a[0], 5) if a else "", upright_arm_m=round(a[1], 4) if a else "", four_lag_ms=round(a[2], 5) if a else ""))
    return out


if __name__ == "__main__":
    if len(sys.argv) != 5 or sys.argv[1] not in ("ear", "table"):
        sys.exit(__doc__)
    sound, text = Path(sys.argv[2]), Path(sys.argv[3])
    R = [r for r in csv.DictReader(open(HERE / "recordings.csv")) if (sound / (r["recording"] + ".flac")).exists()]
    if sys.argv[1] == "ear":
        text.mkdir(parents=True, exist_ok=True)

        def run(r):
            n = r["recording"]
            o = subprocess.run([sys.argv[4], "ear", sound / (n + ".flac"), f"depth={DEPTH[n[4:7]]}", "height=12", "clicks=1"], capture_output=True, text=True, check=True)
            (text / (n + ".txt")).write_text(o.stdout)

        with ThreadPoolExecutor(3) as p:
            list(p.map(run, R))
        print("recordings", len(R))
    else:
        jobs = [(sound / (r["recording"] + ".flac"), text / (r["recording"] + ".txt"), r["recording"], r["look"]) for r in R]
        with Pool(4) as p:
            Z = [w for z in p.map(one, jobs, chunksize=2) for w in z]
        with open(sys.argv[4], "w", newline="") as f:
            w = csv.DictWriter(f, Z[0].keys(), lineterminator="\n")
            w.writeheader()
            w.writerows(Z)
        print("recordings", len(R), "whales", len(Z))
