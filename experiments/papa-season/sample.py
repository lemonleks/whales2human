"""A small sample to hold the ear against the sound of Ocean Station Papa: the first bytes of twelve files, 90 MB. None is kept

python3 sample.py         fetches the byte ranges of sample.csv and stops if one of them has another SHA-256. Only then read.py, as it is, decodes and reads them:
                          the eight rows of clicks that were laid into other sound, all pieces of the twelve files and the rows laid into them. Stops if one number is not the one of the tables
                          here, or of sample.csv
python3 sample.py make    how sample.csv was made: the files of the eight laid rows, and for each season and instrument one file by lot, of those in the count with a marked piece,
                          an unmarked one and laid rows. Fetches the twelve files whole, 1 GB, holds them against the MD5 of the archive and seals the part that read.py takes
"""

import base64
import hashlib
import json
import pathlib
import sys
import tempfile

import numpy as np
import pandas as pd

# isort: split
import read
from season import CLICKS, HERE, LEARN, NEW, OLD, SCORE, TEST, THUMP, pieces

TABLES = {n: (pd.read_csv(HERE / f"pieces-{n}.csv.gz"), pd.read_csv(HERE / f"laid-{n}.csv.gz")) for n in (TEST, LEARN)}
LISTED = read.listed("02").set_index("begin")
PART = ["name", "generation", "first_byte", "last_byte", "sha256"]
COLUMNS = ["deployment", "season", "begin", "piece", "whale", "mark", "noise", "score", "clicks", "start", "end", "laid", "table", *PART]


def expected(begin):
    """The rows of one file in the tables: its pieces, the rows laid into them, and the name of the table"""
    for name, tables in TABLES.items():
        some, laid = (t[t.begin == begin] for t in tables)
        if len(some):
            return some.sort_values("piece"), laid.sort_values(["piece", "level"]), name


def lines(begin, said, raw):
    """What sample.csv says of one file, from its four pieces and from the bytes that they came from"""
    f, table = LISTED.loc[begin], expected(begin)[2]
    season = {"6": "summer", "7": "summer", "8": "summer"}.get(begin[5], "winter") if table == TEST else ""
    out = []
    for r in said:
        whale = [n for n, w in enumerate(read.WHALES) if w == (begin, r["piece"])]
        marked = r["score"] >= SCORE and r["clicks"] >= CLICKS and not r["clock"] and r["thump"] < THUMP
        out.append(
            [
                f.deployment,
                season,
                begin,
                r["piece"],
                str(*whale),
                "marked" if marked else "unmarked",
                r["noise"],
                r["score"],
                r["clicks"],
                r["start"],
                r["end"],
                r["laid"],
                f"pieces-{table}.csv.gz",
                f["name"],
                f.generation,
                0,
                len(raw) - 1,
                hashlib.sha256(raw).hexdigest(),
            ]
        )
    return pd.DataFrame(out, columns=COLUMNS)


def make():
    q, rng, begins = pieces(TEST)[0], np.random.default_rng(5170), [begin for begin, _ in read.WHALES]
    q = q[q.begin.isin(TABLES[TEST][1].begin)]
    for instrument in (OLD, NEW):
        for season in ("summer", "winter"):
            marks = q[(q.deployment == instrument) & q.season.str.startswith(season)].groupby("begin").mark.agg(["size", "sum"])
            begins.append(str(rng.choice(marks.index[(marks["size"] == read.PIECES) & marks["sum"].between(1, read.PIECES - 1)])))
    out = []
    for begin in begins:
        f = LISTED.loc[begin]
        whole, taken = read.fetch(f["name"], f.generation, 0, f.bytes), []
        if base64.b64encode(hashlib.md5(whole).digest()).decode() != f.md5:
            raise SystemExit(f"{f['name']} is not the file of files/02.csv.gz")
        read.fetch, fetch = lambda name, generation, a, z: taken.append(z) or whole[a:z], read.fetch
        read.sound(f["name"], f.generation, f.bytes)
        read.fetch = fetch
        some, laid, _ = expected(begin)
        out.append(lines(begin, some.assign(laid=[(laid.piece == i).sum() for i in some.piece]).to_dict("records"), whole[: taken[-1]]))
    pd.concat(out).to_csv(HERE / "sample.csv", index=False)


def same(begin, said, there):
    """Stops if one number that was read is not the one of the tables, or not the one of sample.csv"""
    some, laid, _ = expected(begin)
    for r in said:
        want = some[some.piece == r["piece"]].iloc[0]
        for k, v in r.items():
            if k != "laid" and (v != want[k] if isinstance(v, str) else abs(v - want[k]) > 1e-6):
                raise SystemExit(f"{begin}, piece {r['piece']}: {k} is {v} here and {want[k]} in the table")
    new = [(r["piece"], *one) for r in said for one in r.get("laid", [])]
    old = laid[["piece", "whale", "level", "score", "clicks", "clock", "thump", "own", "arrives"]].to_numpy(float)
    if len(new) != len(old) or (len(old) and np.abs(np.array(new, float) - old).max() > 1e-6):
        raise SystemExit(f"{begin}: the laid rows are {new} here and {old.tolist()} in the table")
    here = lines(begin, [r | dict(laid=len(r.get("laid", []))) for r in said], there.attrs["raw"])
    for k in COLUMNS:
        a, b = here[k].to_list(), there[k].to_list()
        if len(a) != len(b) or any(abs(x - y) > 1e-6 if isinstance(x, float) else str(x) != str(y) for x, y in zip(a, b)):
            raise SystemExit(f"{begin}: {k} is {a} here and {b} in sample.csv")
    return len(said), int((here["mark"] == "marked").sum()), len(new)


def main():
    q, held, n = pd.read_csv(HERE / "sample.csv", dtype=dict(generation=str, whale=str), keep_default_na=False), {}, np.zeros(3, int)
    if list(q.columns) != COLUMNS or q.begin.nunique() != len(read.WHALES) + 4 or any(sorted(g.piece) != list(range(read.PIECES)) or len(g[PART].drop_duplicates()) != 1 for _, g in q.groupby("begin")):
        raise SystemExit("sample.csv needs twelve files, and four pieces and one part of the sound for each")
    files = q.drop_duplicates("begin")
    for r in files.itertuples():
        held[r.name] = read.fetch(r.name, r.generation, r.first_byte, r.last_byte + 1)
        if hashlib.sha256(held[r.name]).hexdigest() != r.sha256:
            raise SystemExit(f"{r.name}: these bytes are not those of sample.csv")
    print(f"{len(files)} byte ranges, {sum(map(len, held.values())) / 1e6:.0f} MB, each with the SHA-256 of sample.csv. The rows that are laid in:")
    read.fetch = lambda name, generation, a, z: held[name][a:z]  # from here on nothing else can be decoded
    with tempfile.TemporaryDirectory() as work:
        read.whales(work)
        out = pathlib.Path(work) / "said.json"
        for r in files.itertuples():
            read.day((out, [LISTED.loc[r.begin].to_dict() | dict(begin=r.begin)], pathlib.Path(work) / "whales.npz"))
            there = q[q.begin == r.begin].sort_values("piece")
            there.attrs["raw"] = held[r.name]
            some = same(r.begin, json.loads(out.read_text()), there)
            n += some
            print(f"{r.begin}, {r.deployment}, {r.season or 'spring or autumn'}: {some[0]} pieces, {some[1]} of them marked, and {some[2]} trials with a laid row, as in the tables and in sample.csv")
    print(f"all {n[0]} pieces, {n[1]} of them marked, and {n[2]} trials are the same")


if __name__ == "__main__":
    make() if sys.argv[1:] == ["make"] else main()
