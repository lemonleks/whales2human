"""Merges the 20 parts of the scan, checks that nothing is missing, and runs the published score once.

  python score.py PARTS OUT TABLES WORKERS

The two tables are what replay.py in the PR needs: when shots and clicks came, and the scores of the deaf whales.
"""

import concurrent.futures
import contextlib
import csv
import gzip
import io
import itertools
import json
import pathlib
import shutil
import sys

import air_gun_beat as a

parts, out, tables, workers = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]), int(sys.argv[4])
kept = []


class Pool(concurrent.futures.ProcessPoolExecutor):
    """Keeps what every deaf whale gave."""

    def map(self, f, jobs, **k):
        for r in super().map(f, jobs, **k):
            kept.append(r)
            yield r


class Tee(io.StringIO):
    def write(self, s):
        sys.__stdout__.write(s)
        sys.__stdout__.flush()
        return super().write(s)


def merge():
    (out / "stages").mkdir(parents=True, exist_ok=True)
    rows = []
    for p in range(20):
        rows += [json.loads(x) for x in (parts / f"part-{p}" / f"test-{p}.jsonl").read_text().splitlines()]
        for f in (parts / f"part-{p}" / "stages").glob("*.npz"):
            shutil.move(f, out / "stages" / f.name)
    want = {j[2].split("/")[-1] for j in json.loads((parts / "files" / "files.json").read_text())}
    got = {r["file"] for r in rows}
    assert len(want) == 75537 and len(got) == len(rows) and got <= want and not got & a.opened()
    print(f"{len(want)} recordings, {len(rows)} at least 60 s long")
    rows.sort(key=lambda r: (r["station"], r["file"]))
    (out / "test.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    return rows


def steps(times, per_second):
    whole = [0] + [round(t * per_second) for t in times]
    return " ".join(str(n - m) for m, n in itertools.pairwise(whole))


def write(path, head, body):
    with open(path, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0, filename="") as g, io.TextIOWrapper(g, newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(body)


if __name__ == "__main__":
    rows = merge()
    concurrent.futures.ProcessPoolExecutor = Pool
    with contextlib.redirect_stdout(Tee()) as text:
        a.score(out, "test", workers=max(2, workers))
    tables.mkdir(parents=True, exist_ok=True)
    (tables / "score.txt").write_text(text.getvalue())
    use = [r for r in rows if a.has_shots(r) and a.is_whale(r) and r["leak"] <= a.LEAK]
    head = ["station", "day", "file", "interval", "loud_db", "quiet_db", "leak_db", "shots", "clicks"]
    write(
        tables / "heard.csv.gz",
        head,
        [[r["station"], r["day"], r["file"], r["period"], r["loud"], r["quiet"], r["leak"], steps(r["shots"], 1000), steps(r["tc"], 10000)] for r in use],
    )
    write(
        tables / "deaf.csv.gz",
        ["shots_from", "whale_from", "plain", "later", "pauses"],
        [[*d, *(" ".join(repr(float(v)) for v in s) if s else "" for s in cases)] for d, cases in kept],
    )
    print(len(use), "whales that heard shots,", len(kept), "deaf whales in the tables")
