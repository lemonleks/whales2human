"""How many of these buzzes does one see with a single hydrophone? plan-single.md

    python3 single.py draw FOLDER SOUND OUT KEY.csv          sheets of spectrograms for blind readers. FOLDER: what hear.py keeps, SOUND: the recordings, OUT: an empty folder
    python3 single.py say KEY.csv ONE.csv TWO.csv OUT.csv    joins what two readers say and counts

Every buzz is drawn twice, from the sum of four hydrophones aimed at the whale and from one of them, by lot. So is every moment without a buzz"""

import collections
import csv
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
BUZZES, EMPTY = 180, 60  # pictures of each, twice
AROUND, AWAY = 12, 20  # s to each side of a picture; s from any row of the rule to a moment without a buzz
PER, STEP = 6, 12  # pictures on a sheet; each point of a picture is the mean energy of so many windows of 2 ms
GULF = "Gulf of Maine"


def table(name):
    with open(HERE / name) as f:
        return list(csv.DictReader(f))


def chosen(folder, rng):
    """The buzzes and the empty moments, by lot, at most one of each from a recording. An empty moment: the same whale is followed there, no row of any whale is near"""
    import buzzes

    rows = table("buzzes.csv")
    there = collections.defaultdict(list)
    for r in rows:
        there[r["recording"]].append((float(r["second_in_recording"]), float(r["second_in_recording"]) + float(r["lasts_s"] or 2)))
    sure = collections.defaultdict(list)
    for r in rows:
        if r["both_say_buzz"] == "yes" and float(r["second_in_recording"]) > AROUND:
            sure[r["recording"]].append(r)
    names = sorted(sure)
    out = []
    for i in rng.permutation(len(names))[:BUZZES]:
        r = sure[names[i]][rng.integers(len(sure[names[i]]))]
        out.append(dict(kind="buzz", buzz=r["buzz"], recording=r["recording"], second=float(r["second_in_recording"]), late=[float(r[f"late{k}_us"]) for k in range(1, 5)]))
    n = 0
    for i in rng.permutation(len(names)):
        if n == EMPTY:
            break
        r = sure[names[i]][0]
        rec, stamp, _, bearing = r["buzz"].split("_")
        with np.load(next((pathlib.Path(folder) / rec).glob(f"*.{stamp}.npz"))) as z:
            clicks, where = z["clicks"], z["where"]
        cal = buzzes.buzz_sides.listen.array(rec, stamp)
        whale = next(k for k in np.unique(where[:, 0]) if buzzes.buzz_sides.bearing({"where": where}, k, cal) == f"{float(bearing):.1f}")
        t = clicks[clicks[:, 0] == whale, 1]
        free = [q for q in np.arange(t[0] + AROUND, t[-1] - AROUND, 5) if q > AROUND and np.sum(np.abs(t - q) < 5) >= 4 and all(q + AWAY < a or q - AWAY > b for a, b in there[r["recording"]])]
        if not free:
            continue
        at = free[rng.integers(len(free))]
        row = dict(bearing=f"{float(bearing):.1f}", second=at, lasts=0)
        buzzes.delays(folder, rec, stamp, [row])
        out.append(dict(kind="empty", buzz=f"{rec}_{stamp}_{at:.2f}_{float(bearing):+.1f}", recording=r["recording"], second=at, late=list(row["late"])))
        n += 1
    return out


def draw(folder, sound, out, key):
    import hunt
    import matplotlib.pyplot as plt
    from matplotlib import mlab

    rng = np.random.default_rng(11)
    items = []
    for x in chosen(folder, rng):
        for one in (None, int(rng.integers(4))):
            items.append(dict(x, hydrophones="four" if one is None else "one", channel="" if one is None else one + 1))
    first = rng.integers(2, size=len(items) // 2) + 2 * np.arange(len(items) // 2)  # one picture of each moment, by lot, for the first half, the other for the second: nobody sees a moment twice
    second = 2 * (first // 2) + 1 - first % 2
    order = np.r_[rng.permutation(first), rng.permutation(second)]
    assert len(set(order)) == len(items)
    out = pathlib.Path(out)
    with open(key, "w", newline="") as f:
        o = csv.writer(f, lineterminator="\n")
        o.writerow("number kind hydrophones channel buzz".split())
        for n, k in enumerate(order, 1):
            o.writerow([n, *(items[k][c] for c in ("kind", "hydrophones", "channel", "buzz"))])
    for s in range(0, len(order), PER):
        f, ax = plt.subplots(3, 2, figsize=(24, 15), layout="constrained")
        for a in ax.flat:
            a.set_visible(False)
        for q, k in enumerate(order[s:s + PER]):
            x, a = items[k], ax.flat[q]
            row = dict(recording=str(pathlib.Path(sound) / x["recording"].rsplit("/", 1)[1]), second_in_recording=x["second"], lasts_s=0, **{f"late{c + 1}_us": x["late"][c] for c in range(4)})
            y, begins = hunt.beam(row, before=AROUND, after=AROUND, one=None if x["hydrophones"] == "four" else x["channel"] - 1)
            p = mlab.specgram(y, NFFT=128, Fs=hunt.FS, noverlap=96)[0]
            p = p[:, :p.shape[1] // STEP * STEP].reshape(len(p), -1, STEP).mean(2)  # a buzz is many faint clicks: a point that shows one of them only would lose it
            v = 10 * np.log10(p + 1e-12)
            v -= np.median(v, axis=1, keepdims=True)
            a.set_visible(True)
            a.imshow(v, origin="lower", aspect="auto", cmap="magma", vmin=0, vmax=14, extent=(begins, begins + len(y) / hunt.FS, 0, hunt.FS / 2000), interpolation="antialiased")
            a.set(ylim=(2.5, 7.4), xlim=(-AROUND, AROUND))
            a.set_title(f"No. {s + q + 1}", fontsize=14, loc="left")
            a.axvline(0, ymax=.05, color="cyan", lw=3)
        plt.savefig(out / f"sheet-{s // PER + 1:02d}.png", dpi=60)
        plt.close(f)
    print(collections.Counter((x["kind"], x["hydrophones"]) for x in items), len(order), "pictures")


def drawn(day, seed=5, draws=2000):
    days, at = np.unique(day, return_inverse=True)
    rng = np.random.default_rng(seed)
    return np.c_[np.ones(len(day)), np.stack([np.bincount(rng.integers(0, len(days), len(days)), minlength=len(days)) for _ in range(draws)], 1)[at]]


def say(key, one, two, target):
    rows = list(csv.DictReader(open(key)))
    said = []
    for x in (one, two):
        a = [(int(r["number"]), r["label"].strip()) for r in csv.DictReader(open(x))]
        assert sorted(n for n, _ in a) == list(range(1, len(rows) + 1)) and {b for _, b in a} <= set("BPN"), "every picture once"
        said.append(dict(a))
    for r in rows:
        r["one"], r["two"] = (a[int(r["number"])] for a in said)
    with open(target, "w", newline="") as f:
        o = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        o.writeheader()
        o.writerows(rows)
    known = {r["buzz"]: r for r in table("buzzes.csv")}
    for kind in ("empty", "buzz"):
        for h in ("four", "one"):
            k = [r for r in rows if r["kind"] == kind and r["hydrophones"] == h]
            print(f"{kind}, {h}: {len(k)} pictures, a buzz for both {sum(r['one'] + r['two'] == 'BB' for r in k)}, for the first {sum(r['one'] == 'B' for r in k)}, for the second {sum(r['two'] == 'B' for r in k)}, for neither {sum('B' not in r['one'] + r['two'] for r in k)}")
    seen = {h: {r["buzz"]: r["one"] + r["two"] == "BB" for r in rows if r["kind"] == "buzz" and r["hydrophones"] == h} for h in ("four", "one")}
    names = sorted(seen["four"])
    four, single = (np.array([seen[h][b] for b in names], float) for h in ("four", "one"))
    day = np.array(["_".join(b.split("_")[:2])[:-8] for b in names])
    take = drawn(day)

    def tell(text, k):
        if k.sum() < 10:
            return print(f"   {text}: {k.sum()}, too few")
        a, b = (take[k] * four[k, None]).sum(0), (take[k] * (four * single)[k, None]).sum(0)
        with np.errstate(divide="ignore", invalid="ignore"):
            q = b / a
        print(f"   {text}: {k.sum()} buzzes, seen with four {a[0]:.0f}, of these with one as well {b[0]:.0f}, {q[0]:.0%} ({np.nanpercentile(q[1:], 2.5):.0%} to {np.nanpercentile(q[1:], 97.5):.0%})")

    print("With one hydrophone, of those seen with four")
    r = [known[b] for b in names]
    tell("all", np.ones(len(names), bool))
    gulf = np.array([x["place"].startswith(GULF) for x in r])
    tell("Gulf of Maine", gulf)
    tell("south", ~gulf)
    tell("firm", np.array([x["firm"] == "yes" for x in r]))
    level = np.array([float(x["db_over_noise"] or "nan") for x in r])
    for a, b in ((0, 12), (12, 16), (16, 99)):
        tell(f"{a} to {b} dB in the sum", (level >= a) & (level < b))
    print("   seen with both, with four only, with one only, with neither:", *(int(np.sum((four == x) & (single == y))) for x, y in ((1, 1), (1, 0), (0, 1), (0, 0))))
    empty = {h: sum(r["one"] + r["two"] == "BB" for r in rows if r["kind"] == "empty" and r["hydrophones"] == h) for h in ("four", "one")}
    if max(empty.values()) > 3 or four.sum() < 90:
        return print("NO VERDICT: the readers or the pictures cannot be trusted")
    a, b = (take * four[:, None]).sum(0), (take * (four * single)[:, None]).sum(0)
    low, high = np.percentile(b[1:] / a[1:], (2.5, 97.5))
    print("VERDICT:", "one hydrophone shows less than half of them" if high < .5 else "one hydrophone shows more than half of them" if low > .5 else "open")


if __name__ == "__main__":
    {"draw": draw, "say": say}[sys.argv[1]](*sys.argv[2:])
