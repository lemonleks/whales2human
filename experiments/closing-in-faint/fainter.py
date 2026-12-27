"""The same whales, made fainter: how many of their buzzes are still found? plan-fainter.md

    python3 fainter.py LIST.json SOUND QUIET OUT PROCESSES dB [dB ...]     LIST as for hear.py, SOUND: these recordings, QUIET: recordings of the same recorders in which no whale was followed

Each recording is turned down by so many dB, and the sound of the sea from another recording is added, all four hydrophones at once, until the background is as loud as it was. Then everything runs as on
a new recording: hear.py finds the whales and aims at them, way.py looks for buzzes, buzz_sides.py for their side. Nothing is told to them. The copy gets the name of the recording with as many seconds more
as dB were taken. Writes OUT/heard, and in OUT whales.csv, ways.csv, buzz-sides.csv and minutes.csv: clicks and loudness of each whale in each minute, as ../whale-minutes/tables.py has them"""

import contextlib
import csv
import datetime as dt
import io
import json
import multiprocessing
import pathlib
import sys
import tempfile
import zlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "closing-in")]
import buzz_sides  # noqa: E402  the one in this folder
import hear  # noqa: E402
import silences  # noqa: E402
import way  # noqa: E402

lander, listen, FS = hear.lander, hear.listen, hear.FS
CLOSE = 5  # quiet recordings, those nearest in loudness, of which one is taken
silences.lengths = lambda tables: {}  # the length of a whale is not needed here
from_file = hear.sound  # hear.sound itself is replaced below, so that hear.py and buzz_sides.py get the copy
kept = {}


def keep(module, name):
    """The function goes on as before, and its last answer stays at hand"""
    f = getattr(module, name)

    def g(*a, **k):
        kept[name] = f(*a, **k)
        return kept[name]
    setattr(module, name, g)


keep(lander, "detect")
keep(listen, "whales")


def floor(x):
    """The background where the clicks are, middle of the seconds, as lander.detect has it"""
    e = lander._energy(np.stack([lander._band(h, lander.SOS) for h in x]), 8)
    return float(np.median([np.median(e[k * FS:(k + 1) * FS][::8]) for k in range(len(e) // FS)]))


def loudness(path):
    return floor(from_file([path]))


def later(name, seconds):
    """AMAR384.20181107T114618Z and 6 give AMAR384.20181107T114624Z"""
    device, stamp = name.split(".")
    return f"{device}.{dt.datetime.strptime(stamp, '%Y%m%dT%H%M%SZ') + dt.timedelta(seconds=seconds):%Y%m%dT%H%M%SZ}"


def minutes(rec, name):
    """Every whale and echo that was followed, minute by minute"""
    if "whales" not in kept:
        return
    d, cal = lander.usable(kept["detect"][0]).astype("f4"), listen.array(rec, name.split(".")[1])
    for i, (s, g, t) in enumerate(kept["whales"]):
        own = d[np.searchsorted(d[:, 0], t.astype("f4")), 1]
        side = buzz_sides.bearing({"where": np.c_[np.zeros(len(s)), s, g]}, 0, cal)
        for m in range(int(max(s[0] - 30, 0) // 60), int((s[-1] + 30) // 60)):
            k = (t >= 60 * m) & (t < 60 * m + 60)
            yield [rec, name.split(".")[1], i, side, m, k.sum(), f"{np.median(own[k]):.1f}" if k.any() else ""]


def one(job):
    rec, name, file, quiet, out, levels = job
    x, answers = from_file([file]), []
    here = floor(x)
    near = sorted(quiet, key=lambda q: abs(np.log(q[1] / here)))[:CLOSE]
    path, there = near[zlib.crc32(name.encode()) % len(near)]
    sea = np.sqrt(here / there) * from_file([path])
    sea = np.tile(sea, -(-x.shape[1] // sea.shape[1]))[:, :x.shape[1]]
    for db in levels:
        a, new = 10 ** (-db / 20), later(name, db)
        y = (a * x + np.sqrt(1 - a * a) * sea).astype("f4") if db else x
        kept.clear()
        hear.sound = lambda files: y
        target = pathlib.Path(out) / "heard" / rec / f"{new}.npz"
        target.unlink(missing_ok=True)
        wrong = hear.one((rec, new, [], pathlib.Path(out) / "heard"))
        if wrong:
            answers.append(wrong)
            continue
        by_minute = list(minutes(rec, new))
        with tempfile.TemporaryDirectory() as t, contextlib.redirect_stdout(io.StringIO()):
            (pathlib.Path(t) / rec).mkdir()
            (pathlib.Path(t) / rec / target.name).symlink_to(target)
            way.find(t, f"{t}/whales.csv", f"{t}/ways.csv")
            whales, rows = (list(csv.DictReader(open(f"{t}/{q}.csv"))) for q in ("whales", "ways"))
        sides = buzz_sides.one((rec, new, [], pathlib.Path(out) / "heard", rows)) if rows else []
        answers.append(sides if isinstance(sides, str) else (whales, rows, sides, by_minute, [rec, name, db, pathlib.Path(path).name, f"{10 * np.log10(here):.1f}", f"{10 * np.log10(floor(y) / here):+.2f}"]))
    return answers


def main(listed, sound, quiet, out, processes, *levels):
    sound, quiet, out = pathlib.Path(sound).resolve(), pathlib.Path(quiet).resolve(), pathlib.Path(out).resolve()
    out.mkdir(exist_ok=True)
    chosen = json.loads((quiet / "chosen.json").read_text())
    with multiprocessing.Pool(int(processes)) as pool:
        names = {rec: [p for r, stamp, _ in chosen if r == rec for p in quiet.glob(f"*.{stamp}.flac")] for rec in {c[0] for c in chosen}}
        sea = {rec: list(zip(map(str, paths), pool.map(loudness, paths))) for rec, paths in names.items()}
        jobs = [(rec, name, str(sound / files[0].rsplit("/", 1)[1]), sea[rec], str(out), [int(v) for v in levels]) for rec, name, files in json.loads(pathlib.Path(listed).read_text())]
        files = {k: open(out / f"{k}.csv", "w", newline="") for k in ("whales", "ways", "buzz-sides", "minutes", "copies")}
        heads = [["recorder", "recording", "bearing", "pulses", "followed", *(f"over{v}" for v in way.LEVELS), "beams_aside", "buzzes_aside"], way.COLUMNS,
                 "recorder recording bearing second lasts clicks level side height halves fit nearest next owner goes_on others".split(), "recorder recording whale bearing minute clicks loud".split(),
                 "recorder recording db_taken sea_from background_db background_changed_db".split()]
        tables = [csv.DictWriter(f, h, lineterminator="\n") for f, h in zip(files.values(), heads)]
        for t in tables:
            t.writeheader()
        bad = 0
        for n, answers in enumerate(pool.imap_unordered(one, jobs), 1):
            for a in answers:
                if isinstance(a, str):
                    bad += 1
                    print("PROBLEM", a, flush=True)
                    continue
                for t, rows in zip(tables, (*a[:3], [dict(zip(heads[3], r)) for r in a[3]], [dict(zip(heads[4], a[4]))])):
                    t.writerows(rows)
            if n % 20 == 0 or n == len(jobs):
                [f.flush() for f in files.values()]
                print(n, "of", len(jobs), "recordings,", bad, "problems", flush=True)


if __name__ == "__main__":
    if len(sys.argv) < 7:
        sys.exit(__doc__)
    main(*sys.argv[1:])
