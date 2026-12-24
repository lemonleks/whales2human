"""Do the encounters look like killer whales? Two readers judge pictures of the sound and do not know what is what. Not part of the verdict.

  python3 look.py draw SCAN.npz DEVELOPMENT LABELS OUT   pages of six numbered rows each, and OUT/key.csv, which the readers do not get
  python3 look.py tell SCAN.npz OUT/key.csv ANSWERS...   how many rows of each kind they took for killer whales, and question 1 with those only

A row is three times 10 s around windows of 5 s, from 0 to 8 kHz. DEVELOPMENT holds the lines of the scan of the development months, LABELS is
labels/labels_2018_04_orca_call.json of the detector. The rows, in an order of chance:

  encounter   the alarm that made the call certain and the two before it, for each encounter that counts for one of the questions
  confirmed   three windows within an hour in which the authors of the detector heard killer whales, April 2018
  refused     three windows in which they heard none although the detector had proposed them, April 2018
  song        three windows within an hour that the detector takes for killer whales but nearly as much for humpback song, development months
  before      the windows of an encounter some hours earlier, at least an hour away from any alarm
"""

import collections
import csv
import datetime
import gzip
import json
import pathlib
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import monterey
import silence as s

EACH, ROWS, SEED = 20, 6, 20261225  # controls of each kind at most, rows on a page
ZERO = datetime.datetime(1970, 1, 1)


def counted(m):
    """Encounters that count for one of the questions."""
    starts = s.begins(m.orca)
    return starts, np.any([s.Yardsticks(m, long, shift=shift)(starts + shift)[0] for shift, long in s.QUESTIONS.values()], axis=0)


def triples(times, rng):
    """Up to EACH times three of these moments (s) within an hour. No moment twice."""
    left, out = np.sort(times), []
    for t in rng.permutation(left):
        near = left[np.abs(left - t) <= 1800]
        if t in left and len(near) >= 3:
            pick = np.sort(np.r_[t, rng.choice(near[near != t], 2, replace=False)])
            left = left[~np.isin(left, pick)]
            out.append(pick)
    return out[:EACH]


def draw(scan, development, labels, out):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from scipy import signal

    rng, out = np.random.default_rng(SEED), pathlib.Path(out)
    out.mkdir(exist_ok=True)
    with np.load(scan) as f:
        m, first = s.Minutes(f), (datetime.datetime.fromisoformat(str(f["first"])) - ZERO).total_seconds()
    alarms, items = m.alarms["orca_call"], collections.defaultdict(list)
    starts, count = counted(m)
    for t in starts[count]:
        last = np.searchsorted(alarms, t * s.TICK) - 1  # t is the first whole minute after the certain alarm
        items["encounter"].append(first + alarms[last - 2 : last + 1] * 5.0)
        for h in range(5, 12):
            w = alarms[last - 2 : last + 1] - h * s.HOUR * s.TICK
            a, b = w[0] // s.TICK, w[-1] // s.TICK + 1
            if len(items["before"]) < EACH and a > 0 and m.sum(m.there, a, b) == b - a and s.far(np.arange(a, b + 1), alarms, s.HOUR).all():
                items["before"].append(first + w * 5.0)
                break
    heard = json.loads(pathlib.Path(labels).read_text())["annotations"]
    for kind, label in (("confirmed", 1), ("refused", 0)):
        items[kind] = triples(np.array([a["recording_start_utc_epoch"] + a["annotation_offset_s"] for a in heard if a["label"] == label]), rng)
    song = []
    for f in sorted(pathlib.Path(development).rglob("*.jsonl*")):
        with (gzip.open if f.suffix == ".gz" else open)(f, "rt") as g:
            for r in map(json.loads, g):
                v = np.rint(np.array(r["calls"]) * 100).astype(int).reshape(-1, len(s.NAMES))
                orca, hump = v[:, s.NAMES.index("orca_call")], v[:, s.NAMES.index("humpback_song")]
                at = (datetime.datetime.fromisoformat(r["day"]) - ZERO).total_seconds() + r["start"]
                song.extend(at + 5.0 * np.flatnonzero((orca > s.LIMIT["orca_call"]) & (orca - hump < s.LEAD)))
    items["song"] = triples(np.array(song), rng)
    rows = [(kind, w) for kind in sorted(items) for w in items[kind]]
    names = rng.permutation(9000)[: len(rows)] + 1000

    def sound(t):
        d = ZERO + datetime.timedelta(seconds=t - 2.5)
        start = d.hour * 3600 + d.minute * 60 + int(d.second)
        return monterey.sound(d.date().isoformat(), start, 10)

    order = rng.permutation(len(rows))
    with (out / "key.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["row", "kind", "first window", "second", "third"])
        for i in order:
            w.writerow([names[i], rows[i][0], *((ZERO + datetime.timedelta(seconds=float(t))).isoformat() for t in rows[i][1])])
    for page, part in enumerate(order[k : k + ROWS] for k in range(0, len(order), ROWS)):
        fig, ax = plt.subplots(len(part), 3, figsize=(15, 2.3 * len(part)), squeeze=False)
        with ThreadPoolExecutor(8) as p:
            heard = iter(list(p.map(sound, [t for i in part for t in rows[i][1]])))
        for line, i in zip(ax, part):
            for a in line:
                x = next(heard)
                f, t, power = signal.spectrogram(x - x.mean(), monterey.FS, nperseg=512, noverlap=384)
                level = 10 * np.log10(power + 1e-16)
                a.imshow(level - np.median(level, 1, keepdims=True), origin="lower", aspect="auto", cmap="magma", vmin=0, vmax=28, extent=[0, 10, 0, 8])
                a.set_xticks([])
                a.tick_params(labelsize=7)
            line[0].set_ylabel(str(names[i]), fontsize=15)
        fig.tight_layout(pad=0.4)
        fig.savefig(out / f"page-{page + 1:02d}.png", dpi=80)
        plt.close(fig)
    print({k: len(v) for k, v in items.items()}, "on", page + 1, "pages")


def tell(scan, key, *answers):
    key, *said = (list(csv.DictReader(pathlib.Path(f).read_text().splitlines())) for f in (key, *answers))
    key, said = {r["row"]: r for r in key}, [{r["row"].strip(): r["answer"].strip().upper() for r in a} for a in said]
    for f, a in zip(answers, said):
        if set(a) != set(key) or not set(a.values()) <= {"K", "N", "U"}:
            sys.exit(f"{f}: a row without an answer, a wrong row or a wrong letter")
    both = {r: all(a[r] == "K" for a in said) for r in key}
    for kind in sorted({r["kind"] for r in key.values()}):
        rows = [r for r in key if key[r]["kind"] == kind]
        each = ", ".join(f"{sum(a[r] == 'K' for r in rows)}" for a in said)
        print(
            f"{kind}: {len(rows)} rows, killer whales by each reader {each}, by all {sum(both[r] for r in rows)}, unsure {sum(a[r] == 'U' for a in said for r in rows)}"
        )
    with np.load(scan) as f:
        m, first = s.Minutes(f), datetime.datetime.fromisoformat(str(f["first"]))
    sure = [(datetime.datetime.fromisoformat(r["third"]) - first).total_seconds() // 60 + 1 for n, r in key.items() if r["kind"] == "encounter" and both[n]]
    starts, (shift, long) = s.begins(m.orca), s.QUESTIONS["after the call"]
    ours = np.isin(starts, sure)
    if ours.any():
        print("after the call, only what all readers took for killer whales:", s.line(s.compare(m, starts[ours], shift, long, s.Yardsticks(m, long))))


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    if step == "draw" and len(rest) == 4:
        draw(*rest)
    elif step == "tell" and len(rest) >= 3:
        tell(*rest)
    else:
        sys.exit(__doc__)
