"""Guards round the four counts: the right days, the right files of sound, the right trains. Nothing of what was found is told here

python3 checked.py scans SCAN2016 SCAN2023        each planned day has one scan and no other day has one, and each is younger than the file of MBARI that it was made from
python3 checked.py pull TABLES OUT [PROCESSES]    fetches the trains of all 1,506 days as ../monterey-lengths/lengths.py does, and refuses a file that is not the one of files.csv
python3 checked.py trains TABLES OUT              each file in OUT holds the trains of the table of its day, at most 24, at the same seconds, with a cepstrum for each

The folders are those of plan.md. files.csv was made by every_day.py on 30 December 2026.
"""

import pathlib
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
for folder in ("monterey-sizes", "monterey-lengths", "monterey-stay", "monterey-2016"):
    sys.path.insert(0, str(HERE.parent / folder))


def planned():
    old, new = ((HERE.parent / f).read_text().split() for f in ("monterey-stay/days-2016.txt", "monterey-sizes/new-days.txt"))
    if (len(old), len(new), len(set(old + new))) != (347, 1159, 1506):
        raise SystemExit("the lists of days are not those of the plans")
    return sorted(old), sorted(new)


def files():
    return pd.read_csv(HERE / "files.csv").set_index("date")


def scans(first, second):
    have = files()
    for folder, days in zip((first, second), planned()):
        there = {f.stem: f for f in pathlib.Path(folder).glob("????-??-??.npz")}
        there = {d: f for d, f in there.items() if d >= "2023" or d[:4] == "2016"}  # in the first folder are some days of other years, for a test of our copy
        if odd := sorted(set(there) ^ set(days)):
            raise SystemExit(f"{folder}: {len(odd)} days are missing or not planned, the first is {odd[0]}")
        for d, f in there.items():
            if d not in have.index:
                raise SystemExit(f"{d} was scanned, but there is no file of it")
            if f.stat().st_mtime <= pd.Timestamp(have.last_modified[d]).timestamp():
                raise SystemExit(f"{d}: the file of MBARI is younger than our scan")
            with np.load(f) as z:
                n = [z[f"NEW_{k}"].shape for k in ("start", "length", "noise")]
            if n[0] != n[1] or len(n[2]) != 1 or not n[2][0]:
                raise SystemExit(f"{d}: the scan is not whole")
        print(f"{pathlib.Path(folder).name}: {len(there):,} days, each planned, each younger than its file")


def pull(tables, out, processes=6):
    import lengths
    import stay

    have = files()
    lengths.ETAG.update({f"{d[:4]}/{d[5:7]}/MARS-{d.replace('-', '')}T000000Z-16kHz.wav": have.etag[d] for d in stay.new()})
    out = lengths.new(out)
    out.mkdir(exist_ok=True)
    with Pool(int(processes)) as pool:
        n = sum(pool.imap_unordered(lengths.pull, [(f, out) for f in stay.tables(pathlib.Path(tables), stay.new())], chunksize=5))
    print(f"{n:,} new trains")


def same(job):
    import lengths

    f, out = job
    c = lengths.trains(f)
    if len(c) > lengths.MOST:
        c = [c[i] for i in np.linspace(0, len(c) - 1, lengths.MOST).astype(int)]
    with np.load(out / f"{lengths.name(f)}.npz") as z:
        rows, cep = z["rows"], z["cep"]
    want = np.array([(t[0], t[-1], np.median(np.diff(t))) for t in c]).reshape(-1, 3)
    fits = rows.shape == (len(c), 4) and cep.shape == (len(c), 2, len(lengths.LAG)) and np.array_equal(rows[:, :3], want) and np.isfinite(cep).all()
    return lengths.name(f), fits, len(c)


def trains(tables, out):
    import stay

    out = pathlib.Path(out)
    there, days = {f.stem for f in out.glob("*.npz")}, stay.new()
    if odd := sorted(there ^ set(days)):
        raise SystemExit(f"{len(odd)} files are missing or not planned, the first is {odd[0]}")
    with Pool(6) as pool:
        q = pool.map(same, [(f, out) for f in stay.tables(pathlib.Path(tables), days)], chunksize=20)
    if bad := [d for d, fits, _ in q if not fits]:
        raise SystemExit(f"{len(bad)} files do not hold the trains of their table, the first is {bad[0]}")
    print(f"{len(q):,} files, {sum(n for _, _, n in q):,} trains, each the one of its table, each with its cepstrum")


if __name__ == "__main__":
    {"scans": scans, "pull": pull, "trains": trains}[sys.argv[1]](*sys.argv[2:])
