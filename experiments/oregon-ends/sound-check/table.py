"""The arrivals that ridge.py uses, as one small table a month: match 0.6 or more, delay within 0.2 ms of a target of the window.

    python3 table.py ARRIVALS            writes arrivals-YYYY-MM.csv.gz"""
import csv, gzip, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def read(window):
    """time (s of the day's clock), delay (ms), match, energy (dB) of every arrival of a window; its end"""
    W = [r for r in csv.DictReader(open(HERE + "/windows.csv")) if r["window"] == window]
    a, end = float(W[0]["begin"]), float(W[-1]["begin"]) + float(W[-1]["seconds"])
    A = [l.split(",")[1:] for l in gzip.open(f"{HERE}/arrivals-{window[:7]}.csv.gz", "rt") if l.startswith(window)]
    A = np.array(A, float)
    A[:, 0] += a
    return np.insert(A, 2, 1.0, axis=1), end


if __name__ == "__main__":
    T, F = {}, {}
    for r in csv.DictReader(open(HERE + "/targets.csv")):
        T.setdefault(r["window"], []).append(float(r["delay"]))
    for w, d in sorted(T.items()):
        z = np.load(f"{sys.argv[1]}/{w}.npz")
        A = z["A"][np.argsort(z["A"][:, 0], kind="stable")]
        A = A[(A[:, 2] >= 0.6) & (abs(A[:, 1:2] - np.array(d)).min(1) <= 0.2)]
        F.setdefault(w[:7], []).extend(f"{w},{t - z['C'][0, 0]:.2f},{q:.3f},{e:.1f}\n" for t, q, _, e in A)
    for m, L in F.items():
        with open(f"{HERE}/arrivals-{m}.csv.gz", "wb") as g, gzip.GzipFile(filename="", mode="wb", fileobj=g, mtime=0) as f:
            f.write(("window,time,delay,energy\n" + "".join(L)).encode())
        print(m, len(L), os.path.getsize(f"{HERE}/arrivals-{m}.csv.gz"))
