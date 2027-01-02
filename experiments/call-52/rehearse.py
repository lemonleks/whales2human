"""The whole way of plan.md once with a known truth: days of H2O that were looked at already, with a made-up whale and with sounds that are no such whale laid in

python3 rehearse.py listen FOLDER [nowhale]     FOLDER/days.csv and finds.csv of the twelve days, what was laid in stands in FOLDER/truth.csv. With nowhale only the sounds that are none
python3 rehearse.py weak FOLDER                 no whale at all, but four places that are called bouts of 9.6 to 10.5 dB: can readers see known sequences that are as weak?
python3 rehearse.py make FOLDER PICTURES        the pictures, the key in FOLDER/key.csv
python3 rehearse.py tell FOLDER [A.csv B.csv]   the answer, and what the bouts are
"""

import csv
import hashlib
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ear as e
import look

FIRST, LAST, FS, SEED = "2003-01-12", "2003-01-24", 160, 2027
NEVER = ("2003-01-19", "2003-01-25")  # not among the days that were looked at
START = np.datetime64(FIRST).astype("datetime64[s]").astype(int)
BLUE = "three blue whales in turn, every 16 s"
WHALE = [True]
sound = e.pieces


def series(rng, pitch, n):
    """Sequences with a dive between them. How long the whale is silent between its sequences is not published: 1 to 5 minutes here"""
    out = []
    for _ in range(n):
        out += [e.made(rng, FS, pitch), np.zeros(int(rng.uniform(60, 300) * FS))]
    return np.concatenate(out[:-1])


def laid():
    """What is laid in: begin in seconds from the first midnight, what, pitch, level, sound"""
    rng, day, out = np.random.default_rng(SEED), 86400, []
    for begin, level in ((1 * day - 900, 12), (3.3 * day, 9), (5.6 * day, 15), (8.45 * day, 11), (11.2 * day, 18)):
        pitch = 47.4 + rng.uniform(-0.2, 0.2)
        out.append((begin, "the whale", pitch, level, series(rng, pitch, max(3, round(rng.normal(8, 4))))))
    for begin, what, pitch, level, minutes in (
        (0.3 * day, BLUE, 54, 15, 40),
        (2.5 * day, BLUE, 47.5, 12, 40),
        (4.2 * day, BLUE, 50, 20, 60),
        (9.7 * day, BLUE, 47.5, 24, 60),
        (2.8 * day, look.LEVEL, 52, 15, 30),
        (4.8 * day, "level tones of 20 s, every 30 s", 54, 18, 60),
        (8.1 * day, look.RISE, 48, 15, 30),
        (10.4 * day, look.SWELL, 50, 18, 60),
    ):
        y = [np.r_[e.others(rng, FS, pitch)[what], np.zeros(int(rng.uniform(10, 40) * FS))] for _ in range(round(minutes * 60 / 200))]
        out.append((begin, what, pitch, level, np.concatenate(y)))
    return [q for q in out if WHALE[0] or q[1] != "the whale"]


def pieces(net, sta, cha, day, begin=0, end=86400):
    if day in NEVER:
        return []
    if str(np.datetime64(day) + 1) in NEVER:
        end = min(end, 86400)
    got, zero = [], np.datetime64(day).astype("datetime64[s]").astype(int) - START
    for a, fs, x in sound(net, sta, cha, day, begin, end):
        x = x.astype(float)
        for start, _, _, level, y in laid():
            k = round((start - zero - a) * fs)
            i, j = max(0, k), min(len(x), k + len(y))
            if i < j:
                x[i:j] += y[i - k : j - k] * np.sqrt(2 * UNIT * 10 ** (level / 10))
        got.append((a, fs, x.astype(np.float32)))
    return got


def listen(folder):
    e.listen("H2", "H2O", "HDH", FIRST, LAST, folder / "out", 4)
    e.table(folder / "out", folder, FIRST, LAST)
    with open(folder / "truth.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("begin end what hz level".split())
        for begin, what, hz, level, y in sorted(laid(), key=lambda q: q[0]):
            w.writerow([round(begin), round(begin + len(y) / FS), what, round(hz, 2), level])
    e.tell(folder)


def weak(folder):
    listen(folder)
    rng, rows = np.random.default_rng(4), list(csv.DictReader(open(folder / "finds.csv")))
    rows = [r for r in rows if r["good"] == "0" or r["kind"] == "rises"]
    for db in (9.6, 9.9, 10.2, 10.5):
        day, s, _ = look.quiet(*e.load(folder), rng)
        rows.append(dict(day=day, kind="falls", s=f"{s:.3f}", db=db, hz=round(rng.uniform(46, 56) * 4) / 4, every=15, calls=8, length=6, silence=9, fall=0.8, off=0, alone=9, good=1))
    with open(folder / "finds.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def tell(folder, *files):
    look.HOURS, look.DARK = 200, 0  # twelve days are no season
    print("In this rehearsal 200 hours are enough for an answer")
    yes = look.tell(folder, *([folder / "key.csv", hashlib.sha256((folder / "key.csv").read_bytes()).hexdigest(), *files] if files else []))
    truth = list(csv.DictReader(open(folder / "truth.csv")))
    for bout in e.bouts(e.load(folder)[1]):
        r = e.strongest(bout)
        t = e.clock(r) - START
        what = [q["what"] for q in truth if float(q["begin"]) - 60 < t < float(q["end"])] or ["nothing was laid in"]
        print(f"   in truth {np.datetime64(int(e.clock(r)), 's')} is: {', '.join(what)}{', confirmed' if (r['day'], format(r['s'], '.3f')) in (yes or ()) else ', not confirmed'}")


if __name__ == "__main__":
    a, fs, x = sound("H2", "H2O", "HDH", "2003-01-12")[0]
    UNIT = float(np.median([e.density(x[int(h * 3600 * fs) :][: int(600 * fs)], fs, 50) for h in range(0, 24, 2)]))  # a level is over the noise of this day
    command, folder = sys.argv[1], pathlib.Path(sys.argv[2])
    e.pieces = pieces
    WHALE[0] = not (command == "weak" or "nowhale" in sys.argv or (folder / "nowhale").exists())
    if command in ("listen", "weak"):
        folder.mkdir(exist_ok=True)
        if not WHALE[0]:
            (folder / "nowhale").write_text("the sounds that are no such whale only\n")
        {"listen": listen, "weak": weak}[command](folder)
    elif command == "make":
        look.make(folder, 7, sys.argv[3], folder / "key.csv")
    else:
        tell(folder, *sys.argv[3:])
