"""The list for ridge.py, without the ends: for every window all tracks of the first reading that sound at its beginning, in random order. The ends
go to a second file that ridge.py does not get.

    python3 targets.py CLICKS ARRIVALS         CLICKS: the tables of scan.py. Writes targets.csv, key.csv, windows.csv"""
import csv, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
os.environ["ALL"] = "1"
import gcc, track


def level(S, F, C):
    """what the first reading's clock lines lie above the new one, file by file (ms)"""
    out = []
    for a, n, s, l, *_ in C:
        k = [f for (b, _, _), f in zip(S, F) if abs(a - b) < 1]
        out.append((np.polyval(k[0], n / 2) - l - s * n / 2 + 5) % 10 - 5 if k else np.nan)
    return np.array(out)


if __name__ == "__main__":
    clicks, arrivals = sys.argv[1:3]
    R = list(csv.DictReader(open(HERE + "/sample.csv")))
    W, row, days, L, files = sorted({r["from"] + "_" + r["to"] for r in R}), {}, {}, [], []
    for r in R:
        row.setdefault(r["from"] + "_" + r["to"], {})[(r["last"], r["delay"])] = r["row"]
    for w in W:
        d = w[:10]
        if d not in days:
            S, F, _ = track.usable(track.slots(clicks, d))
            days[d] = S, F, track.day(clicks, d)[0], np.load(f"{clicks}/trains-{d}.npy")
        S, F, K, c = days[d]
        C = np.load(f"{arrivals}/{w}.npz")["C"]
        q = level(S, F, C)
        begin, end = C[0, 0], C[-1, 0] + C[-1, 1]
        for (a, n, s, l, share, mad, off), v in zip(C, q):
            files.append([w, f"{a:.2f}", f"{n:.2f}", f"{s:.7f}", f"{l:.4f}", f"{share:.2f}", f"{mad:.4f}", f"{off:.4f}", f"{v:.4f}"])
        for x, y, m, _, t, _, _, why in K:
            mine = [v for (e, z), v in row[w].items() if abs(float(e) - y) < 0.06 and abs(float(z) - m) < 0.001]
            t0 = max(begin, x)
            if not mine and (why in ("knocking", "outside reach") or x > begin + 60 or y < begin + 120):
                continue
            z = c[np.isin(c[:, 0], t)]
            z = z[(z[:, 0] >= t0) & (z[:, 0] <= t0 + 60)]
            if not len(z):
                z = c[np.isin(c[:, 0], t)]
                z = z[z[:, 0] >= t0][:10]
            L.append((w, f"{t0:.1f}", f"{np.median(z[:, 1]) + np.nanmedian(q):.4f}", mine[0] if mine else "", f"{y:.1f}" if y < end else "", why))
    rng = np.random.default_rng(2782)
    with open(HERE + "/targets.csv", "w", newline="") as f, open(HERE + "/key.csv", "w", newline="") as g, open(HERE + "/windows.csv", "w", newline="") as h:
        f, g, h = (csv.writer(v, lineterminator="\n") for v in (f, g, h))
        f.writerow(["target", "window", "from", "delay"])
        g.writerow(["target", "row", "end", "left_out_as"])
        h.writerow(["window", "begin", "seconds", "slope", "level", "pings_on_line", "their_distance", "their_middle", "first_reading_above"])
        h.writerows(files)
        for n, i in enumerate(rng.permutation(len(L))):
            f.writerow([n, *L[i][:3]])
            g.writerow([n, *L[i][3:]])
    print(len(L), "targets,", sum(l[3] != "" for l in L), "of them sampled ends, in", len(W), "windows")
