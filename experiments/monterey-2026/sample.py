"""From the sound at MBARI to the rows of the tables

python3 sample.py              the three pieces of sample.csv, 12 MB, each held against its SHA-256 before it is read. Then the detector finds the clicks, the finder of trains joins them, and the
                               time between the pulses is measured, all three as they are. Stops if a find is not the one of sample-finds.csv or a number not the one of trains.csv.gz or quiet-*.csv
python3 sample.py day DATE     a whole day, 4.1 GB: the SHA-256 and the ETag of its file as in sample-days.csv, and the table of finds made again, with the digest of new-days.sha256
python3 sample.py make TABLES  how the three files were made, TABLES is the release unpacked: the two trains that the review of #5612 named, and by lot one of the stretches of quiet-*.csv with 16 loud
                               sounds on a day without a row and without a train
"""

import csv
import hashlib
import pathlib
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
for folder in ("monterey-sizes", "monterey-lengths", "monterey-2016"):
    sys.path.insert(0, str(HERE.parent / folder))
import detector as d
import lengths as l
import scan
import tables

K, BLOCK, MARGIN, PART = d.NEW, d.NEW["B"] * d.NEW["hop"], 6, 8 << 20  # samples of one noise block, blocks before and after, bytes of a part that MBARI uploaded at once
HEAD = 4096


def rows(name, folder=HERE):
    with open(folder / name, newline="") as f:
        return list(csv.DictReader(f))


def key(date):
    return scan.URL.format(*date.split("-")).split(".com/")[1]


def heard(raw, block):
    """The finds in sound that begins where the noise window of this block of the day begins. Blocks and windows stand where they stand in the whole day"""
    ear = d.Detector(K)
    ear.first, ear.noise = block * K["B"] // K["H"] * K["H"], [1.0] * block
    ear.push(scan.samples(raw))
    start, length, noise = ear.end()
    return start + block * K["B"], length


def table(start, length):
    """The same as a table of the release"""
    return tables.table({"NEW_start": start, "NEW_length": length})


def inside(start, length, a, z):
    t = d.begin(start, K)
    k = (t >= a) & (t <= z)
    return start[k], length[k]


def piece(date, a, z):
    """Which samples of the day are needed for the finds between two seconds"""
    first, last = int(a * d.RATE) // BLOCK - MARGIN, int(z * d.RATE) // BLOCK + MARGIN
    return first, first * K["B"] // K["H"] * K["H"] * K["hop"], last * BLOCK


def same(what, here, there):
    if here != there:
        raise SystemExit(f"{what}: {here} here, {there} in the table")


def main(folder=HERE):
    finds, trains = rows("sample-finds.csv", folder), pd.read_csv(HERE / "trains.csv.gz", float_precision="round_trip")
    for r in rows("sample.csv", folder):
        date, a, z, url = r["date"], float(r["from_s"]), float(r["to_s"]), scan.URL.format(*r["date"].split("-"))
        same("key", key(date), r["key"])
        head, raw = l.fetch(url, 0, HEAD - 1), l.fetch(url, int(r["first_byte"]), int(r["last_byte"]))
        for what, b in (("head", head), ("sound", raw)):
            same(f"{date}, SHA-256 of the {what}", hashlib.sha256(b).hexdigest(), r[f"sha256_{what}"])
        at, size = scan.where(head)
        block, i, j = piece(date, a, z)
        same(f"{date}, bytes", (at + 3 * i, at + 3 * j - 1), (int(r["first_byte"]), int(r["last_byte"])))
        start, length = inside(*heard(raw, block), a, z)
        text = [x.split("\t")[3:5] for x in table(start, length).splitlines()[1::2]]
        same(f"{date}, finds", text, [[f["begin_s"], f["end_s"]] for f in finds if f["date"] == date])

        def held(_, x, y, raw=raw, head=head, first=int(r["first_byte"])):  # nothing else can be read
            return head[x : y + 1] if y < HEAD else raw[x - first : y + 1 - first]

        l.fetch, fetch = held, l.fetch
        day, t = l.opened(date), d.begin(start, K)
        if r["what"] == "quiet":
            b = int(float(r["begin_s"]))
            x, k = l.sound(day, b, b + 41)
            n, c = l.cepstra(x, k, t[(t >= b) & (t < b + 40)])
            q = next(q for part in ("until-2024", "from-2025") for q in rows(f"quiet-{part}.csv") if (q["date"], q["second"]) == (date, str(b)))
            ms = l.spacing(c)
            same(f"{date}, loud sounds", n, int(q["loud_sounds"]))
            print(f"{date} {b} s, a control on a day without a row: {len(t)} finds, {n} loud sounds,", "no time between pulses" if np.isnan(ms) else f"{ms:.2f} ms", "as in the table")
            same(f"{date}, spacing", np.isnan(ms) or f"{ms:.3f}", q["spacing_ms"] == "" or f"{float(q['spacing_ms']):.3f}")
        else:
            with tempfile.TemporaryDirectory() as other:
                f = pathlib.Path(other) / f"MARS-{date.replace('-', '')}T000000Z-16kHz.wav.Table01.txt"
                f.write_text(table(start, length), newline="")
                c = next((c for c in l.trains(f) if abs(c[0] - float(r["begin_s"])) < 1e-6), None)
            if c is None:
                raise SystemExit(f"{date}: no such train")
            n, two = l.cepstra(*l.sound(day, c[0] - 0.4, c[-1] + 0.4), c)
            ms, q = l.spacing(two) if n >= l.CLICKS else np.nan, trains[(trains.date == date) & ((trains.begin_s - c[0]).abs() < 1e-6)].iloc[0]
            same(f"{date}, train", (f"{c[-1]:.6f}", f"{np.median(np.diff(c)):.6f}", n), (f"{q.end_s:.6f}", f"{q.pace_s:.6f}", q.loud_clicks))
            same(f"{date}, spacing", f"{ms:.3f}", f"{q.spacing_ms:.3f}")
            print(f"{date} {c[0]:.1f} s, a train: {len(start)} finds round it, {len(c)} clicks, {q.pace_s:.2f} s from click to click, {n} loud,", "no time between pulses" if np.isnan(ms) else f"{ms:.2f} ms between the pulses", "as in the table")
        l.fetch = fetch


def whole(date):
    """SHA-256 and ETag of the file of a day, and the digest of its table of finds. The ETag of a file that came in parts is the MD5 of the MD5s of the parts, and their number"""
    url = scan.URL.format(*date.split("-"))
    at, size = scan.where(scan.fetch(url, 0, HEAD - 1))
    n, all_, parts, ear, rest = at + size, hashlib.sha256(), [], d.Detector(K), b""
    with ThreadPoolExecutor(8) as pool:
        ahead = []
        for a in [*range(0, n, PART), *[None] * 16]:
            if a is not None:
                ahead.append(pool.submit(scan.fetch, url, a, min(a + PART, n) - 1))
            if len(ahead) > 16 or (a is None and ahead):
                raw = ahead.pop(0).result()
                all_.update(raw)
                parts.append(hashlib.md5(raw).digest())
                rest += raw[at:] if len(parts) == 1 else raw
                cut = len(rest) // 3 * 3
                ear.push(scan.samples(rest[:cut]))
                rest = rest[cut:]
    start, length, _ = ear.end()
    text = tables.table({"NEW_start": start, "NEW_length": length})
    return n, f"{hashlib.md5(b''.join(parts)).hexdigest()}-{len(parts)}", all_.hexdigest(), hashlib.sha256(text.encode()).hexdigest()


def listed(date):
    """What files.csv and new-days.sha256 say of a day"""
    f = next(r for r in rows("files.csv") if r["date"] == date)
    return int(f["bytes"]), f["etag"], next(x.split()[0] for x in (HERE / "new-days.sha256").read_text().splitlines() if date.replace("-", "") in x)


def one_day(date):
    n, etag, sha, digest = whole(date)
    same(f"{date}, bytes, ETag and table of finds", (n, etag, digest), listed(date))
    for r in rows("sample-days.csv"):
        if r["date"] == date:
            same(f"{date}, SHA-256", sha, r["sha256"])
    print(f"{date}: {n:,} bytes, SHA-256 {sha}. ETag and the digest of the table of finds are those of files.csv and new-days.sha256")


def cut(what, date, a, z, tables_of):
    """The piece of sound for one example, as a row of sample.csv, and the finds of the release in it"""
    url = scan.URL.format(*date.split("-"))
    head = l.fetch(url, 0, HEAD - 1)
    at, _ = scan.where(head)
    _, i, j = piece(date, a - 10, z + 10)
    raw = l.fetch(url, at + 3 * i, at + 3 * j - 1)
    row = [what, date, f"{a:.9f}", f"{z:.9f}", f"{a - 10:.3f}", f"{z + 10:.3f}", key(date), at + 3 * i, at + 3 * j - 1, hashlib.sha256(raw).hexdigest(), hashlib.sha256(head).hexdigest()]
    f = next(pathlib.Path(tables_of).rglob(f"MARS-{date.replace('-', '')}T*.txt"))
    assert hashlib.sha256(f.read_bytes()).hexdigest() == listed(date)[2]
    times = (x.split("\t")[3:5] for x in f.read_text().splitlines()[1::2])
    return row, [[date, b, e] for b, e in times if float(row[4]) <= float(b) <= float(row[5])]


def keep(folder, out, finds):
    for name, top, x in (("sample.csv", "what date begin_s end_s from_s to_s key first_byte last_byte sha256_sound sha256_head", out), ("sample-finds.csv", "date begin_s end_s", finds)):
        write(folder / name, top, x)


def write(path, top, x):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(top.split())
        w.writerows(x)


def make(folder):
    day = pd.read_csv(HERE / "every-day.csv", index_col="date")
    q = pd.concat([pd.read_csv(HERE / f"quiet-{x}.csv") for x in ("until-2024", "from-2025")])
    q = q[(q.loud_sounds >= l.CLICKS) & (q.date.map(day.rows) == 0) & (q.date.map(day.trains) == 0)].sort_values(["date", "second"])
    lot = q.iloc[int(np.random.default_rng(5612).integers(len(q)))]
    t = pd.read_csv(HERE / "trains.csv.gz", float_precision="round_trip")
    named = [t[(t.date == date) & (t.begin_s.astype(int) == s)].iloc[0] for date, s in (("2024-05-09", 51286), ("2025-08-22", 24271))]
    out, finds, days = [], [], []
    for what, date, a, z in [("train", r.date, r.begin_s, r.end_s) for r in named] + [("quiet", lot.date, float(lot.second), float(lot.second) + 40)]:
        row, near = cut(what, date, a, z, folder)
        out.append(row)
        finds += near
        n, etag, sha, digest = whole(date)
        assert (n, etag, digest) == listed(date)
        days.append([date, key(date), n, etag, sha, digest])
        print(out[-1][:9], days[-1], flush=True)
    keep(HERE, out, finds)
    write(HERE / "sample-days.csv", "date key bytes etag sha256 sha256_of_the_table_of_finds", days)


if __name__ == "__main__":
    {"day": one_day, "make": make}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda *_: main())(*sys.argv[2:])
