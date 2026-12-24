"""The minutes of a scan as text, and the score from them, without any sound.

  python3 tables.py development            the score of the development months, seconds (development.txt)
  python3 tables.py write FILE.npz FOLDER  makes the tables from what `silence.py pack` has written

FOLDER/YEAR.csv.gz has a line for each day:

  day      YYYY-MM-DD
  whale    360 hexadecimal digits, a bit for each minute from midnight: was the chain of a sperm whale found?
  laid     the same for the laid whale
  song     a digit for each minute, up to c for 12: windows of 5 s with humpback song over its limit
  noise    the background of each minute in tenths of a dB, the first one and then the differences
  level    the median height of the clicks in tenths of a dB of full scale, for the whale minutes only
  orca_call, dolphin_call, ship_noise    the windows of 5 s with an alarm, from 0 to 17279
"""

import datetime
import gzip
import json
import pathlib
import sys
import zlib

import numpy as np

import silence as s

HERE = pathlib.Path(__file__).resolve().parent
KINDS = tuple(s.LIMIT)


def bits(v):
    return np.packbits(v == 1).tobytes().hex()


def write(z, folder):
    first, files = datetime.date.fromisoformat(str(z["first"])), {}
    alarms = {k: np.asarray(z[k]) for k in KINDS}
    for d in range(len(z["whale"]) // s.DAY):
        w = slice(d * s.DAY, (d + 1) * s.DAY)
        whale, noise = z["whale"][w], z["noise"][w].astype(int)
        if whale[0] < 0:  # a day without a recording
            continue
        assert (whale >= 0).all()
        day = first + datetime.timedelta(days=d)
        cells = [
            str(day),
            bits(whale),
            bits(z["laid"][w]),
            "".join(f"{v:x}" for v in z["song"][w]),
            " ".join(map(str, [noise[0], *np.diff(noise)])),
            " ".join(map(str, z["level"][w][whale == 1])),
        ]
        for k in KINDS:
            a = alarms[k]
            a = a[np.searchsorted(a, d * s.DAY * s.TICK) : np.searchsorted(a, (d + 1) * s.DAY * s.TICK)]
            cells.append(" ".join(map(str, a - d * s.DAY * s.TICK)))
        files.setdefault(day.year, []).append(",".join(cells))
    folder = pathlib.Path(folder)
    folder.mkdir(exist_ok=True)
    for year, lines in files.items():
        text = "\n".join([",".join(["day", "whale", "laid", "song", "noise", "level", *KINDS]), *lines, ""])
        (folder / f"{year}.csv.gz").write_bytes(gzip.compress(text.encode(), mtime=0))


def read(folder):
    rows = {}
    for f in sorted(pathlib.Path(folder).glob("*.csv.gz")):
        for line in gzip.decompress(f.read_bytes()).decode().splitlines()[1:]:
            day, *cells = line.split(",")
            rows[datetime.date.fromisoformat(day)] = cells
    first = min(rows)
    n = ((max(rows) - first).days + 1) * s.DAY
    z = {"first": str(first), "whale": np.full(n, -1, np.int8), "laid": np.full(n, -1, np.int8)}
    z |= {k: np.zeros(n, np.int16) for k in ("noise", "level", "song")} | {k: [] for k in KINDS}
    library = np.rint([np.median(heights) * 10 for _, heights in json.loads((HERE / "library.json").read_text())]).astype(int)
    for day in sorted(rows):
        whale, laid, song, noise, level, *alarms = rows[day]
        at = (day - first).days * s.DAY
        w = slice(at, at + s.DAY)
        own, z["laid"][w] = (np.unpackbits(np.frombuffer(bytes.fromhex(v), np.uint8)) for v in (whale, laid))
        z["whale"][w], z["noise"][w], z["song"][w] = own, np.cumsum(np.array(noise.split(), int)), [int(v, 16) for v in song]
        for start in range(0, s.DAY, 10):  # which whale was laid, as in monterey.py
            seed = zlib.crc32(f"{day} {start * 60}".encode()) % 2**31
            z["level"][at + start : at + start + 10] = library[[np.random.default_rng([seed, i]).integers(len(library)) for i in range(10)]]
        z["level"][w][own == 1] = np.array(level.split(), int)
        for k, a in zip(KINDS, alarms):
            z[k].append(at * s.TICK + np.array(a.split(), np.int64))
    return z | {k: np.concatenate(z[k]) for k in KINDS}


if __name__ == "__main__":
    if sys.argv[1:2] == ["write"] and len(sys.argv) == 4:
        with np.load(sys.argv[2]) as f:
            write(f, sys.argv[3])
    elif len(sys.argv) == 2:
        z = read(sys.argv[1])
        m, old = s.Minutes(z), s.Minutes(z, 3, s.HOUR * s.TICK + 1)
        m.first = datetime.date.fromisoformat(z["first"]).toordinal()
        s.verdict(m)
        s.report(m, old)
    else:
        sys.exit(__doc__)
