"""The table again from the public sound, for any days of it: some 25 MB and two minutes a day

python3 sample.py DAY [DAY ...]   reads the day from EarthScope, makes its rows again and compares them with season/days.csv and season/finds.csv.
                                  Then a control at noon of the same day: a made sequence 15 dB over the noise must be found, and the same sound played backwards must not
"""

import csv
import hashlib
import pathlib
import sys
import tempfile

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ear as e


def rows(folder, day):
    return [[r for r in csv.DictReader(open(pathlib.Path(folder) / f)) if r["day"] == day] for f in ("days.csv", "finds.csv")]


if __name__ == "__main__":
    every = list(csv.DictReader(open(HERE / "season/days.csv")))
    net, sta, cha = every[0]["station"].split()
    bad = 0
    for day in sys.argv[1:]:
        with tempfile.TemporaryDirectory() as tmp:
            e.one((net, sta, cha, day, every[-1]["day"], tmp))
            e.table(tmp, tmp, day, day)
            same = rows(tmp, day) == rows(HERE / "season", day)
        print(f"{day}: {len(rows(HERE / 'season', day)[1])} places in the table, made again from the sound: {'the same' if same else 'NOT THE SAME'}", flush=True)
        bad += not same
        got = [p for p in e.pieces(net, sta, cha, day, 42600, 44400) if len(p[2]) > 1700 * p[1]]
        if not got:
            print("   no unbroken sound at noon for the control")
            continue
        _, fs, x = got[0]
        print("   SHA-256 of the samples from 11:50 to 12:20:", hashlib.sha256(x.tobytes()).hexdigest())
        rng = np.random.default_rng(52)
        y, pitch = e.made(rng, fs, 50, 12), 50
        k = int(600 * fs)
        for name, z in (("a made sequence", y), ("the same backwards", y[::-1])):
            w = x.astype(float)
            w[k : k + len(z)] += z * np.sqrt(2 * e.density(w, fs, pitch) * 10**1.5)
            n = sum(e.good(r) and abs(r["hz"] - pitch) < 1.5 for r in e.finds(w.astype(np.float32), fs)[0])
            print(f"   {name}, 15 dB at 50 Hz: {n} finds")
            bad += (n > 0) != (name == "a made sequence")
    sys.exit(bad > 0)
