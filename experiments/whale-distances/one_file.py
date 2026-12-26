"""Where are the sperm whales in one recording? python3 one_file.py RECORDER FILE

FILE: WAV or FLAC with four hydrophones at 16 kHz, named as in the archive (AMAR504.20220227T000110Z.wav). RECORDER: its name in recorders.csv, where place, depth, arms and north stand.
Runs the programs of this folder one after the other and prints a line for each whale. Takes about half a minute and keeps nothing."""

import csv
import pathlib
import re
import subprocess
import sys
import tempfile

import soundfile

import hear
import water

HERE = pathlib.Path(__file__).resolve().parent


def run(*what):
    subprocess.run([sys.executable, HERE / what[0], *what[1:]], check=True, stdout=subprocess.DEVNULL)


if __name__ == "__main__":
    recorder, file = sys.argv[1], pathlib.Path(sys.argv[2])
    if recorder not in hear.listen.recorders():
        sys.exit(f"{recorder} is not in recorders.csv, there are " + ", ".join(hear.listen.recorders()))
    if not re.fullmatch(r"\w+\.\d{8}T\d{6}Z", file.stem):
        sys.exit("the name of the file must tell the start in UTC, as in AMAR504.20220227T000110Z.wav")
    x, rate = soundfile.read(file, dtype="float32", always_2d=True)
    if (x.shape[1], rate) != (4, 16000):
        sys.exit(f"four hydrophones at 16000 samples per second are needed, here are {x.shape[1]} at {rate}")
    hear.listen.sound = lambda _: (x.T, rate)
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        for folder in ("found", "out"):
            (t / folder / recorder).mkdir(parents=True)
        wrong = hear.one((recorder, file.stem, [], t / "found", t / "out"))
        if wrong:
            sys.exit(wrong)
        run("steps.py", t / "arrivals.csv.gz", t / "out")
        run("distance.py", t / "arrivals.csv.gz", t / "distance.csv")
        run("bearings.py", t / "bearings.csv", t / "found")
        with open(t / "distance.csv") as f:
            if len(f.readlines()) < 2:
                sys.exit("no whale is followed for three minutes")
        run("table.py", t / "whales.csv", t / "distance.csv", t / "bearings.csv")
        trust = min(4 * water.FLOOR[recorder] ** 2 / (1490 * 0.02), 5900)  # m, as in after.py, and the farthest ship of the test
        with open(t / "whales.csv") as f:
            for r in csv.DictReader(f):
                far = f"{int(r['distance']) / 1000:.1f} km away" if r["distance"] else r["why"]
                if r["distance"]:
                    far += f" ({int(r['low']) / 1000:.1f} to " + (f"{int(r['high']) / 1000:.1f}" if r["high"] else "no upper limit") + ")"
                if r["distance"] and int(r["distance"]) > trust:
                    far += f", farther than ships were tested ({trust / 1000:.1f} km, README.md)"
                print(f"whale {r['whale']}: minutes {r['from']} to {r['to']}, {r['compass'] or '?'} degrees from true north, {far}, {r['clicks']} clicks")
