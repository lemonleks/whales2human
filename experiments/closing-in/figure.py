"""Three hunts in Jordan Basin, as sound and click by click

figure.py pick FOLDER    writes picture.csv from the outputs of hear.py
figure.py draw [SOUND]   writes hunts.png from picture.csv and the three recordings, fetched if they are not in the folder SOUND
figure.py firm SOUND     writes firm.png, the 45 firm ones as sound, from 15 s before the buzz to 30 s after its start
"""
import csv
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).parent
HUNTS = ("208", "284", "257")  # numbers of the pictures in gulf-buzzes.csv


def pick(folder):
    import way
    sys.path.insert(1, str(HERE.parent / "pace-and-size"))
    from rows import listen, tables
    look = {r["number"]: r for r in csv.DictReader(open(HERE / "look.csv"))}
    with open(HERE / "picture.csv", "w", newline="") as f:
        o = csv.writer(f)
        o.writerow("hunt second level kind".split())
        for n in HUNTS:
            r = look[n]
            with np.load(next((pathlib.Path(folder) / r["recorder"]).glob(f"*.{r['recording']}.npz"))) as z:
                up = listen.array(r["recorder"], r["recording"])["up"]
                for k, (whale, side, *_) in enumerate(z["aims"]):
                    where = z["where"][z["where"][:, 0] == whale]
                    if side or f"{tables.compass(np.unwrap(listen.lander.azel(where[:, 2:], up)[0], period=360).mean()):.1f}" != r["bearing"]:
                        continue
                    usual = z["clicks"][z["clicks"][:, 0] == whale, 1]
                    t, v, _ = way.beam(z, k, usual)
                    i, j = min(way.buzzes(t), key=lambda q: abs(t[q[0]] - float(r["second"])))
                    for q in np.flatnonzero((t > t[i] - 25) & (t < t[i] + 30)):
                        kind = "buzz" if i <= q <= j else "usual" if np.abs(usual - t[q]).min() < .008 and v[q] > 20 else "other"
                        o.writerow([n, f"{t[q] - t[i]:.3f}", f"{v[q]:.1f}", kind])


def sound_of(row, folder, before, until):
    """The four hydrophones aimed at the buzz"""
    import hunt
    local = pathlib.Path(folder) / row["recording"].rsplit("/", 1)[1]
    row = dict(row, recording=str(local) if folder and local.exists() else row["recording"])
    return hunt.beam(row, before=before, after=until - float(row["lasts_s"]))


def firm(folder):
    import io

    import hunt
    from PIL import Image
    plt = hunt.plt
    rows = [r for r in csv.DictReader(open(HERE / "gulf-buzzes.csv")) if r["firm"]]
    f, ax = plt.subplots(9, 5, figsize=(15, 16), layout="constrained")
    for a, r in zip(ax.flat, rows, strict=True):
        y, begins = sound_of(r, folder, 15, 30)
        a.specgram(y, NFFT=128, Fs=hunt.FS / 1000, noverlap=64, xextent=(begins, begins + len(y) / hunt.FS), cmap="magma", vmin=-12, vmax=8)
        a.set(xlim=(-15, 30), ylim=(2.5, 7.4), yticks=[])
        a.set_xticks([0, float(r["lasts_s"])], ["0", f"{float(r['lasts_s']):.0f} s"], fontsize=8)
        a.set_title(f"{r['picture']}: {r['start_utc'][:16].replace('T', ' ')}" + (f", {float(r['whale_m']):.0f} m" if r["whale_m"] else ""), fontsize=9, loc="left", pad=3)
    page = io.BytesIO()
    plt.savefig(page, dpi=90)
    Image.open(page).convert("RGB").quantize(32, dither=Image.Dither.NONE).save(HERE / "firm.png", optimize=True)


def draw(folder=""):
    import hunt
    plt = hunt.plt
    plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
    table = {r["picture"]: r for r in csv.DictReader(open(HERE / "gulf-buzzes.csv"))}
    rows = list(csv.DictReader(open(HERE / "picture.csv")))
    f, ax = plt.subplots(3, 3, figsize=(13, 9), sharex=True, sharey="row", layout="constrained", gridspec_kw={"height_ratios": [.9, 1, 1]})
    colours = {"other": "#c4c9cf", "usual": "#1f4e79", "buzz": "#d9631e"}
    for n, (top, a, b) in zip(HUNTS, ax.T):
        r = table[n]
        y, begins = sound_of(r, folder, 25, 30)
        top.specgram(y, NFFT=128, Fs=hunt.FS / 1000, noverlap=96, xextent=(begins, begins + len(y) / hunt.FS), cmap="magma", vmin=-12, vmax=8)
        top.set_ylim(2.5, 7.4)
        top.set_title(f"{r['start_utc'][:10]}, {r['start_utc'][11:16]} UTC, whale of {float(r['whale_m']):.0f} m", loc="left", fontsize=12)
        k = [q for q in rows if q["hunt"] == n]
        t, v, kind = np.array([float(q["second"]) for q in k]), np.array([float(q["level"]) for q in k]), np.array([q["kind"] for q in k])
        for name, c in colours.items():
            m = kind == name
            a.scatter(t[m], v[m], s=16 if name == "usual" else 6, c=c, lw=0)
            if name != "other":
                b.scatter(t[m][1:], np.diff(t[m]), s=16 if name == "usual" else 6, c=c, lw=0)
        b.set_yscale("log")
        b.set(ylim=(.009, 3), xlabel="seconds from the start of the buzz", xlim=(-25, 30))
        b.set_yticks([.01, .03, .1, .3, 1], ["0.01", "0.03", "0.1", "0.3", "1"])
        b.minorticks_off()
        b.grid(axis="y", alpha=.25)
        a.grid(axis="y", alpha=.25)
        a.set_ylim(5, 57)
    ax[0, 0].set_ylabel("kHz")
    ax[1, 0].set_ylabel("how loud, dB over the noise")
    ax[2, 0].set_ylabel("seconds since the click before")
    ax[1, 0].text(-24, 38, "usual clicks", color=colours["usual"])
    ax[1, 0].text(5.5, 23, "buzz", color=colours["buzz"])
    ax[1, 0].text(-24, 17.5, "echoes, other sounds", color="#7d858e")
    plt.savefig(HERE / "hunts.png", dpi=100)


if __name__ == "__main__":
    {"pick": pick, "draw": draw, "firm": firm}[sys.argv[1]](*sys.argv[2:])
