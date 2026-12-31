"""From the sound at NOAA to rows of peaks.csv.gz: five recordings, 115 MB, half a minute. None is kept

python3 spacings_sample.py     fetches the files of spacings-sample.csv and holds each against its SHA-256 before it is read. Then listen.py finds the clicks and spacings.py the peaks,
                               both as they are. Stops if a row is not the one of peaks.csv.gz"""

import csv
import gzip
import hashlib
import pathlib
import tempfile
import urllib.request

# isort: split
import listen
import spacings

HERE = pathlib.Path(__file__).resolve().parent


def main():
    with gzip.open(HERE / "peaks.csv.gz", "rt") as f:
        table = list(csv.reader(f))[1:]
    with open(HERE / "spacings-sample.csv") as f, tempfile.TemporaryDirectory() as work:
        for r in csv.DictReader(f):
            raw = urllib.request.urlopen(r["url"], timeout=300).read()
            if hashlib.sha256(raw).hexdigest() != r["sha256"] or len(raw) != int(r["bytes"]):
                raise SystemExit(f"{r['url']} is not the file of spacings-sample.csv")
            listen.lander.fetch = lambda _, raw=raw: raw
            (pathlib.Path(work) / r["recorder"]).mkdir(exist_ok=True)
            name = pathlib.PurePath(r["name"]).stem
            if problem := listen.one((r["recorder"], name, [[r["name"], r["md5"], len(raw)]], work)):
                raise SystemExit(problem)
            here = [[str(v) for v in x] for x in spacings.one((r["recorder"], pathlib.Path(work) / r["recorder"] / f"{name}.npz"))]
            there = [x for x in table if x[:2] == [r["recorder"], r["recording"]]]
            if here != there:
                raise SystemExit(f"{r['recorder']} {r['recording']}: {here} here, {there} in peaks.csv.gz")
            print(f"{r['recorder']} {r['recording']}, SHA-256 right, as in peaks.csv.gz:", "; ".join(f"track {x[2]}, {x[3]} clicks, peaks {x[5]}" for x in here))


if __name__ == "__main__":
    main()
