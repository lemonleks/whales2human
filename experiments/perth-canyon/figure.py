"""The two pictures of README.md

python3 figure.py months OUT.png           share of the recordings marked, month by month, from hours/
python3 figure.py row OUT.png              30 seconds of 1 January 2011, and what comes behind each click. Fetches one recording of 5 MB
"""

import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import ear

INK, BLUE, PALE = "#334155", "#1f5fa8", "#e2e8f0"
plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK, "axes.edgecolor": INK})
MONTHS = "Dec Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov".split()


def months(out):
    from also import every

    q = every()
    q = q[~((q.deployment == "3445") & (q.day >= "2016-09-24"))]
    q["year"] = q.hour.dt.year + (q.hour.dt.month == 12)
    q["at"] = q.hour.dt.month % 12
    n = q.pivot_table(index="year", columns="at", values="mark", aggfunc="size", fill_value=0).reindex(columns=range(12), fill_value=0)
    m = 100 * q.pivot_table(index="year", columns="at", values="mark", aggfunc="mean").reindex(columns=range(12))
    m = m.where(n >= 200)
    fig, a = plt.subplots(figsize=(8.5, 4.6), layout="constrained")
    a.set_facecolor("#ffffff")
    top = max(1.0, float(np.nanmax(m.to_numpy())))
    for r, y in enumerate(m.index):
        for c in range(12):
            v = m.loc[y, c]
            if np.isfinite(v):
                a.add_patch(plt.Rectangle((c + 0.04, r + 0.06), 0.92, 0.88, color=plt.cm.Blues(0.08 + 0.85 * np.sqrt(v / top))))
                a.text(c + 0.5, r + 0.5, f"{v:.1f}" if v else "0", ha="center", va="center", color="white" if v / top > 0.35 else INK, fontsize=9)
    a.axvline(6, color=INK, lw=1)
    a.set(xlim=(0, 12), ylim=(len(m), 0), xticks=np.arange(12) + 0.5, yticks=np.arange(len(m)) + 0.5)
    a.set_xticklabels(MONTHS)
    a.set_yticklabels([f"{y - 1} to {y}" for y in m.index])
    a.tick_params(length=0)
    for s in a.spines.values():
        s.set_visible(False)
    a.set_title("Recordings with a marked row of clicks, % of the month", loc="left", fontsize=11)
    fig.savefig(out, dpi=110)


def row(out, clear="3154/20130315/raw/51428EA1", moving="2962/20110101/raw/4D1F6BA3"):
    from hearing import whole

    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.4), width_ratios=(1.7, 1), layout="constrained")
    x, start = whole(clear), 85
    y = ear.signal.sosfiltfilt(ear.signal.butter(4, 300, "high", fs=ear.FS, output="sos"), x)
    f, t, S = ear.signal.spectrogram(y[start * ear.FS : (start + 30) * ear.FS], ear.FS, nperseg=128, noverlap=96)
    S = 10 * np.log10(S + 1e-6)
    S -= np.median(S, axis=1, keepdims=True)
    a.imshow(S, origin="lower", aspect="auto", extent=(0, 30, 0, 3), cmap="Greys", vmin=2, vmax=26)
    a.set(xlabel="seconds", ylabel="kHz", ylim=(0, 2.8))
    a.set_title("A row of clicks, 15 March 2013, 03:01 UTC", loc="left", fontsize=11)
    x = whole(moving)
    t, _, _, rows = ear.trains(x, price=15.0, most=5)
    score, k = max(rows, key=lambda r: r[0])
    e = ear.loud(x)
    n = len(x) // (ear.FS * 2)
    base = np.interp(np.arange(len(x)), (np.arange(n) + 0.5) * ear.FS * 2, np.median(e[: n * ear.FS * 2].reshape(n, -1), axis=1))
    h = 20 * np.log10(e / base + 1e-3)
    at = t[k][(t[k] > 0.1) & (t[k] < len(x) / ear.FS - 0.4)]
    M = np.array([h[int((c - 0.05) * ear.FS) : int((c - 0.05) * ear.FS) + int(0.3 * ear.FS)][::6] for c in at])
    M = np.array([M[max(i - 2, 0) : i + 3].mean(0) for i in range(len(M))])
    b.imshow(M, origin="lower", aspect="auto", extent=(-50, 250, at[0], at[-1]), cmap="Greys", vmin=1, vmax=9)
    b.set(xlabel="milliseconds after the click", ylabel="seconds")
    b.set_title("What follows each click, 1 January 2011, 18:00", loc="left", fontsize=11)
    fig.savefig(out, dpi=100)
    print(f"{moving}: {len(k)} clicks from {t[k][0]:.0f} to {t[k][-1]:.0f} s, {np.median(np.diff(t[k])):.2f} s apart, score {score:.0f}, change from one interval to the next {100 * ear.pair.steady(t[k]):.1f}%")


if __name__ == "__main__":
    {"months": months, "row": row}[sys.argv[1]](*sys.argv[2:])
