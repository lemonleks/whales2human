"""The pictures of README.md

python3 figure.py noise OUT.png            marked pieces at each noise in summer and in winter, and how often each noise comes
python3 figure.py months WORK OUT.png      month by month: marked pieces at Papa, and days with sperm whales off Monterey. WORK holds the two files that `season.py days WORK` fetches
python3 figure.py row OUT.png              20 seconds of the loudest rows of spring and autumn, and what comes behind each click. Fetches 8 MB
"""

import pathlib
import sys

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# isort: split
import read
import season

# isort: split
import ear5

INK, PAPA, MONTEREY, WARM, COLD, SUMMER, WINTER = "#334155", "#1f5fa8", "#7a3d8f", "#fff4e0", "#e8f0fa", "#d97706", "#1f5fa8"
plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK, "axes.edgecolor": INK})


def noise(out):
    q, _ = season.pieces(season.TEST)
    q = q[q.season != season.SHORT].assign(c=lambda x: (x.noise // 2 * 2).astype(int), warm=lambda x: x.season.isin(season.SUMMERS))
    fig, ax = plt.subplots(2, 2, figsize=(9.5, 5.2), sharex=True, sharey="row", layout="constrained", height_ratios=(1.7, 1))
    for i, (d, name) in enumerate(((season.OLD, "First instrument, July 2019 to July 2020"), (season.NEW, "Second instrument, December 2020 to August 2022"))):
        for warm, colour, label in ((True, SUMMER, "summer"), (False, WINTER, "winter")):
            g = q[(q.deployment == d) & (q.warm == warm)].groupby("c").mark.agg(["size", "mean"])
            k = g[g["size"] >= 40]
            ax[0, i].plot(k.index + 1, 100 * k["mean"], "-o", color=colour, ms=5, lw=1.8, label=label)
            ax[1, i].step(np.r_[g.index, g.index[-1] + 2], 100 * np.r_[g["size"], 0] / g["size"].sum(), where="post", color=colour, lw=1.8)
        ax[0, i].set_title(name, loc="left", fontsize=10.5)
        ax[1, i].set_xlabel("noise between 1,000 and 1,900 Hz, dB of counts")
    ax[0, 0].set(ylabel="pieces with a row of clicks, %", ylim=(0, 100))
    ax[1, 0].set(ylabel="share of the season, %", ylim=(0, None), xlim=(36, 64))
    ax[0, 0].legend(frameon=False, loc="upper right")
    for a in ax.flat:
        a.spines[["top", "right"]].set_visible(False)
    fig.savefig(out, dpi=110)


def level(q):
    """The share of marked pieces of each month as if each had the same noise: classes of 2 dB from 40 to 58, weighted as often as they come in three years. A month needs 10 pieces in classes that make up 70% of that weight"""
    q = q.assign(month=q["at"].dt.to_period("M"), c=(q.noise // 2 * 2).astype(int))
    q = q[q.c.between(40, 56)]
    w = q.groupby("c").size() / len(q)
    n, m = (q.pivot_table(index="month", columns="c", values="mark", aggfunc=f) for f in ("size", "mean"))
    use = (n >= 10).astype(float) * w
    return (100 * (m.fillna(0) * use).sum(axis=1) / use.sum(axis=1)).where(use.sum(axis=1) >= 0.7)


def months(work, out):
    q = pd.concat([season.pieces(n)[0] for n in (season.LEARN, season.TEST)], ignore_index=True)
    q = q[q.day != "2020-08-16"]  # as in season.py months
    papa, plain = level(q), 100 * q.groupby(q["at"].dt.to_period("M")).mark.mean()
    m = season.scipy.io.loadmat(pathlib.Path(work) / "recording_time.mat")["D"][0, 0]
    hours = pd.Series(m[1][43].sum(axis=1) / 720, pd.to_datetime(m[4].ravel() - 719529, unit="D"))
    y = pd.read_csv(pathlib.Path(work) / "presence.csv", parse_dates=["date"]).set_index("date").yn
    y = y[(hours.reindex(y.index) >= 23) & (y.index >= "2019-07-01") & (y.index < "2022-09-01")]
    bay = 100 * y.groupby(y.index.to_period("M")).agg(lambda x: x.mean() if len(x) >= 15 else np.nan)
    fig, (a, b) = plt.subplots(2, 1, figsize=(9.5, 5.4), sharex=True, layout="constrained")
    for ax, v, colour, top, title in (
        (a, papa, PAPA, None, "Ocean Station Papa, 50° north: pieces of 200 s with a row of clicks, %"),
        (b, bay, MONTEREY, 100, "Monterey, 37° north: days with sperm whales (Oestreich and others 2024), %"),
    ):
        for year in range(2019, 2023):
            ax.axvspan(pd.Timestamp(year, 6, 1), pd.Timestamp(year, 9, 1), color=WARM, lw=0)
            ax.axvspan(pd.Timestamp(year, 12, 1), pd.Timestamp(year + 1, 3, 1), color=COLD, lw=0)
        at = v.index.to_timestamp() + pd.Timedelta(days=14)
        if ax is a:
            ax.plot(plain.index.to_timestamp() + pd.Timedelta(days=14), plain.to_numpy(), "-", color="#9fb6d3", lw=1.4, label="as it was heard")
        ax.plot(at, v.to_numpy(), "-o", color=colour, ms=4.5, lw=1.6, label="if every month were equally loud")
        ax.set_ylim(0, top or 1.25 * np.nanmax([v.max(), plain.max()]))
        ax.set_title(title, loc="left", fontsize=10.5)
        ax.spines[["top", "right"]].set_visible(False)
    a.legend(frameon=False, loc="upper left", bbox_to_anchor=(0.13, 0.9), ncols=2, fontsize=9)
    ticks = [pd.Timestamp(y, m, 1) for y in range(2019, 2023) for m in (1, 4, 7, 10) if (2019, 7) <= (y, m) <= (2022, 7)]
    b.set_xticks(ticks, [f"{t:%b}\n{t:%Y}" if t.month in (1, 7) else f"{t:%b}" for t in ticks])
    b.set_xlim(pd.Timestamp(2019, 6, 25), pd.Timestamp(2022, 9, 5))
    for year in range(2019, 2023):
        a.text(pd.Timestamp(year, 8 if year == 2019 else 7, 1 if year == 2019 else 16), a.get_ylim()[1] * 0.97, "summer", ha="center", va="top", fontsize=9, color="#9a6a1a")
        if year < 2022:
            a.text(pd.Timestamp(year + 1, 1, 14), a.get_ylim()[1] * 0.97, "winter", ha="center", va="top", fontsize=9, color="#4a6b94")
    fig.savefig(out, dpi=110)
    t = pd.DataFrame(dict(papa=papa, plain=plain, monterey=bay))
    print(t.round(1).to_string(), f"months {len(t.dropna())}, r between the places {t.corr().loc['papa', 'monterey']:+.2f} at equal noise, {t.corr().loc['plain', 'monterey']:+.2f} as heard", sep="\n")


def row(out, begin="20201005T120420", piece=1, start=60):
    q = read.listed("02").set_index("begin").loc[begin]
    x = read.sound(q["name"], q["generation"], q["bytes"]).astype(float)[piece * 1_000_000 : (piece + 1) * 1_000_000]
    x -= np.median(x)
    b, t = ear5.hear(x)
    fs = ear5.FS
    fig, (a, c) = plt.subplots(1, 2, figsize=(11, 4.2), width_ratios=(1.7, 1), layout="constrained")
    y = ear5.ear.signal.sosfiltfilt(ear5.ear.signal.butter(4, 100, "high", fs=fs, output="sos"), x)[start * fs : (start + 20) * fs]
    S = 10 * np.log10(ear5.ear.signal.spectrogram(y, fs, nperseg=64, noverlap=48, nfft=128)[2] + 1e-6)
    a.imshow(S - np.median(S, axis=1, keepdims=True), origin="lower", aspect="auto", extent=(0, 20, 0, fs / 2000), cmap="Greys", vmin=1, vmax=20)
    a.set(xlabel="seconds", ylabel="kHz", ylim=(0, 2.2))
    a.set_title(f"A row of clicks, {int(begin[6:8])} October 2020", loc="left", fontsize=11)
    e = ear5.ear.loud(x)
    n = len(x) // (fs * 2)
    e = 20 * np.log10(e / np.interp(np.arange(len(x)), (np.arange(n) + 0.5) * fs * 2, np.median(e[: n * fs * 2].reshape(n, -1), axis=1)) + 1e-3)
    at = t[(t > 0.1) & (t < 199.8)]
    M = np.array([e[int((s - 0.01) * fs) : int((s - 0.01) * fs) + 350] for s in at])
    M = np.array([M[max(i - 1, 0) : i + 2].mean(0) for i in range(len(M))])
    c.pcolormesh(np.arange(350) / fs * 1000 - 10, at, M, cmap="Greys", vmin=1, vmax=12, rasterized=True)
    c.set(xlabel="milliseconds after the click", ylabel="seconds")
    c.set_title("What follows each click", loc="left", fontsize=11)
    fig.savefig(out, dpi=100)
    print(b)


if __name__ == "__main__":
    {"noise": noise, "months": months, "row": row}[sys.argv[1]](*sys.argv[2:])
