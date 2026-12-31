"""Two checks that came after the count: is there a low thump under the clicks of a mark, and do they fit a steady beat? The second one cannot tell a machine from a short even row

python3 later.py [N]        fetches the first 200 s of the marks of marks.csv again (1.8 GB for all 758, some 25 minutes, or the first N) and compares with later.csv
python3 later.py beats      the five marks that fit a steady beat: from the click times of beats.csv, no sound needed, and with their intervals in 1,000 other orders
python3 later.py sound      the same from their five original files (some 25 MB), held against the SHA-256 in beats.csv
python3 later.py write      all marks, writes later.csv and beats.csv
"""

import csv
import hashlib
import pathlib
import sys

import numpy as np

# isort: split
import ear
import read

HERE = pathlib.Path(__file__).resolve().parent
NEAR, APART, ENOUGH = 0.004, 0.06, 0.8  # seconds: half a window, and between the two windows. The share of the clicks at which the search ends


def clock(t):
    """The share of the clicks that fall into one or two windows of 8 ms in the cycle of a steady beat, the second window at most 60 ms after the first.

    One window alone can give the whole share. The search takes the beats one after the other and ends at the first with 80%, so another beat may take in more.
    Also the beat in seconds, the clicks in the first window and in the second, and the seconds from the one to the other.
    """
    t = np.asarray(t) - t[0]
    most, found = 0.0, (0.0, 0, 0, 0.0)
    for step in (float(np.median(np.diff(t))), float(np.median(t[2:] - t[:-2])) / 2):
        for part in (1, 2, 3):
            middle = step / part
            if middle < 0.15:
                break
            for beat in np.arange(0.97 * middle, 1.03 * middle, NEAR * middle / max(t[-1], 1) / 2):
                f = np.sort(t % beat)
                f = np.r_[f, f[f < APART + 2 * NEAR] + beat]
                n = np.searchsorted(f, f + 2 * NEAR, "right") - np.arange(len(f))
                i = int(np.argmax(n))
                rest = np.r_[f[:i], f[i + n[i] :]]
                rest = rest[np.abs(rest - f[i]) <= APART]
                m = np.searchsorted(rest, rest + 2 * NEAR, "right") - np.arange(len(rest)) if len(rest) else np.zeros(1, int)
                j = int(np.argmax(m))
                if min((n[i] + m[j]) / len(t), 1.0) > most:
                    most, found = min((n[i] + m[j]) / len(t), 1.0), (float(beat), int(n[i]), int(m[j]), float(rest[j] - f[i]) if m[j] else 0.0)
                if most >= ENOUGH:
                    return most, found
    return most, found


def low(x, t):
    """How much the sound between 80 and 300 Hz swells within 0.2 s of a click, in the mean of all clicks, and how strong this swell is against that of the clicks between 1 and 2.75 kHz, in dB"""
    n, side, folds = int(0.03 * ear.FS), int(0.2 * ear.FS), []
    at = np.round(np.asarray(t) * ear.FS).astype(int)
    for band in ((80, 300), (1000, 2750)):
        y = ear.signal.sosfiltfilt(ear.signal.butter(4, band, "band", fs=ear.FS, output="sos"), x)
        e = np.convolve(y * y, np.ones(n) / n, "same")
        folds.append(np.mean([e[i - side : i + side : 30] for i in at if side <= i < len(e) - side], axis=0))
    a, b = folds
    return round(10 * float(np.log10(a.max() / a.min())), 1), round(10 * float(np.log10(np.ptp(a) / np.ptp(b))), 1)


def steady(t):
    """What beats.csv says about the click times of a row"""
    t = [round(float(x) - float(t[0]), 6) for x in t]
    share, (beat, first, second, apart) = clock(t)
    return dict(clicks=len(t), beat_s=round(beat, 5), first_window=first, second_window=second, apart_ms=round(1000 * apart, 1), share=round(float(share), 2), click_s=" ".join(f"{x:.6f}" for x in t))


def row(data):
    """The sound, and the click times of the row of the mark"""
    x, _ = read.sound(data)
    x = x - np.median(x)
    t, h, _, rows = ear.trains(x)
    return x, t[next(k for s, k in sorted(rows, key=lambda c: -c[0]) if ear.best(t, h, [(s, k)])["score"])]


def beats(sound):
    rng = np.random.default_rng(20261230)
    for r in csv.DictReader(open(HERE / "beats.csv")):
        t = r["click_s"].split()
        if sound:
            data, _ = read.Line().get(r["url"].split(".amazonaws.com/")[1])
            if hashlib.sha256(data).hexdigest() != r["sha256"]:
                raise SystemExit(f"{r['url']} is not the file of beats.csv")
            t = row(data)[1]
        new = steady(t)
        if any(str(v) != r[k] for k, v in new.items()):
            raise SystemExit(f"{new} here, {r} in beats.csv")
        print(
            f"{r['deployment']}, {r['begin']}: {new['clicks']} clicks, a beat of {new['beat_s']} s, {new['first_window']} clicks in one window of 8 ms"
            + (f" and {new['second_window']} in another {new['apart_ms']} ms later" if new["second_window"] else "")
            + f": {new['share']:.0%}, as in beats.csv",
            end="",
        )
        steps = np.diff(np.array(new["click_s"].split(), float))
        again = [clock(np.r_[0.0, np.cumsum(rng.permutation(steps))])[0] >= ENOUGH for _ in range(1000)]
        print(f". The same intervals in another order reach {ENOUGH:.0%} in {np.mean(again):.0%} of 1,000 trials")


def main(what="758"):
    if what in ("beats", "sound"):
        return beats(what == "sound")
    marks = list(csv.DictReader(open(HERE / "marks.csv")))
    old = {} if what == "write" else {(r["deployment"], r["begin"]): r for r in csv.DictReader(open(HERE / "later.csv"))}
    line, out, fits = read.Line(), [], []
    for r in marks if what == "write" else marks[: int(what)]:
        path = r["url"].split(".amazonaws.com/")[1]
        x, t = row(line.get(path, read.NEED - 1)[0])
        swell, against = low(x, t)
        beat = round(clock(t)[0], 2)
        new = dict(deployment=r["deployment"], begin=r["begin"], swell_db=swell, low_against_clicks_db=against, clock=beat, why="thump" if swell >= 6 and against >= -4 else "")
        out.append(new)
        if what == "write" and beat >= ENOUGH and not new["why"]:
            data, _ = line.get(path)
            fits.append(dict(deployment=r["deployment"], begin=r["begin"], url=r["url"], bytes=len(data), sha256=hashlib.sha256(data).hexdigest()) | steady(t))
        if old and any(str(v) != old[r["deployment"], r["begin"]][k] for k, v in new.items()):
            raise SystemExit(f"{new} here, {old[r['deployment'], r['begin']]} in later.csv")
    if what == "write":
        for name, table in (("later.csv", out), ("beats.csv", fits)):
            with open(HERE / name, "w", newline="") as f:
                w = csv.DictWriter(f, table[0], lineterminator="\n")
                w.writeheader()
                w.writerows(table)
    print(f"{len(out)} marks: {sum(r['why'] == 'thump' for r in out)} with a thump as strong as the clicks, {sum(r['clock'] >= ENOUGH and not r['why'] for r in out)} others that fit a steady beat" + ("" if what == "write" else ", all as in later.csv"))


if __name__ == "__main__":
    main(*sys.argv[1:])
