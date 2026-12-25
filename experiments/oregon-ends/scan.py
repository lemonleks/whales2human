"""Clicks and delays of whole UTC days at Oregon Offshore, slot by slot. Sound is kept in memory only.

    python3 scan.py OUT JOBS DATE [DATE ...]

Uses pair.py of T-1778. Its band filter is computed faster here (padded to a length the FFT likes), and more clicks are kept."""
import hashlib, io, os, re, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import scipy.fft as sfft
from scipy import ndimage, signal

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "oregon-pair"))
import pair

FS = pair.FS
SPEC = {}


def analytic(x, lo, hi, edge=300.0):
    """pair.analytic, padded to a length the FFT likes. The spectrum of a file is needed up to three times and kept"""
    n = len(x)
    key = n, float(x[n // 3]), float(x[n // 2]), float(x[-1])
    if key not in SPEC:
        if len(SPEC) > 1:
            SPEC.clear()
        SPEC[key] = *signal.welch(x, FS, nperseg=2048, average="median"), sfft.rfft(x, sfft.next_fast_len(n + FS // 4, real=True))
    at, power, X = SPEC[key]
    m = 2 * (len(X) - 1)
    i, j = int((lo - edge) * m / FS), min(int((hi + edge) * m / FS) + 2, len(X))
    f = np.arange(i, j) * (FS / m)
    keep = np.clip((f - lo + edge) / edge, 0, 1) * np.clip((hi + edge - f) / edge, 0, 1)
    full = np.zeros(m, "c8")
    full[i:j] = X[i:j] * (keep / np.sqrt(np.interp(f, at, ndimage.median_filter(power, 5)) + 1e-12) * 2).astype("f4")
    return sfft.ifft(full, overwrite_x=True)[:n]


pair.analytic = analytic
pair.LOUD = 5.0                      # 14 dB, not 10.4: track.py uses clicks from 15 dB up
pair.MOST = 8000                    # T-1778 keeps the 2,500 loudest clicks of a file. That limit binds in every file and moves the floor from file to file


def listing(unit, date):
    page = pair.get(f"HYDBBA{unit}/{date.replace('-', '/')}/").decode()
    out = {}
    for x in sorted(set(re.findall(r'href="([^"]*mseed)"', page))):
        x = x.replace("%3A", ":").removeprefix("./")
        out.setdefault(re.search(r"T(\d\d:\d\d):", x)[1], []).append(x)
    return {k: v[-1] for k, v in out.items()}


def one(job):
    date, minute, a, b, out = job
    path = f"{out}/{date}T{minute.replace(':', '')}.npz"
    if os.path.exists(path):
        return path, "there"
    try:
        x, late, n0, h0 = pair.read(f"HYDBBA105/{date.replace('-', '/')}/{a}")
        y, later, n1, h1 = pair.read(f"HYDBBA110/{date.replace('-', '/')}/{b}")
        if min(len(x), len(y)) < 30 * FS:
            np.savez_compressed(path, seconds=len(x) / FS, t=np.zeros(0), names=[a, b], sha=[h0, h1], size=[n0, n1], late=late, short=1)
            return path, "short"
        y = pair.line_up(y, later - late)
        SPEC.clear()
        t, level, band, ping = pair.hear(x)
        spec = pair.spectra(x, t)
        got = pair.delays(t, band, analytic(y, *pair.BAND)).astype("f4").astype(float)
        fit = pair.clock(ping, x, y)
        # level at 2 to 7.4 kHz every 10 s, dB, for noise that could hide whales
        e = np.abs(band)
        s = FS * 10
        sos = signal.butter(3, (2000, 7400), "bandpass", fs=FS, output="sos")
        w = np.abs(signal.sosfilt(sos, x))
        noise = 20 * np.log10(np.median(w[: len(w) // s * s].reshape(-1, s)[:, ::7], 1) + 1e-9)
        np.savez_compressed(path, seconds=len(x) / FS, late=late, later=later, t=t, level=level.astype("f4"), got=got.astype("f4"), fit=np.zeros(0) if fit is None else fit, noise=noise.astype("f4"),
                            spec=spec, names=[a, b], sha=[h0, h1], size=[n0, n1], short=0)
        return path, f"{len(t)} clicks"
    except Exception as e:
        return path, "FAILED " + repr(e)[:200]


if __name__ == "__main__":
    out, jobs, dates = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
    os.makedirs(out, exist_ok=True)
    with ProcessPoolExecutor(jobs) as pool:                # unlike Pool it stops with an error if a worker is killed, and run.sh starts again
        for d in dates:
            t0 = time.time()
            A, B = listing(105, d), listing(110, d)
            J = [(d, m, A[m], B[m], out) for m in sorted(set(A) & set(B))]
            R = list(pool.map(one, J))
            for _ in range(2):                                          # a file that failed is tried again
                F = [j for j, r in zip(sorted(J), sorted(R)) if r[1].startswith("FAILED")]
                if not F:
                    break
                R = [r for r in R if not r[1].startswith("FAILED")] + list(pool.map(one, F))
            bad = [r for r in R if r[1].startswith("FAILED")]
            print(d, len(A), len(B), len(J), "slots", len(bad), "failed", round(time.time() - t0), "s", bad[:2], flush=True)
