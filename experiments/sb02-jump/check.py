"""Compare SB02 file steps to ordinary pairs and artificial omissions."""
import csv
import runpy
import struct
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
archive = runpy.run_path(str(ROOT / "stellwagen-flanks/audit.py"))
audio = runpy.run_path(str(ROOT / "sb02-pcm/check.py"))


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def score(left, right):
    a, b = (struct.unpack("<48000h", x) for x in (left, right))
    steps = [abs(x - y) for s in (a, b) for x, y in zip(s, s[1:])]
    threshold = sorted(steps)[95038]
    tests = abs(a[-1]-b[0]), abs(b[23999]-b[24000]), abs(a[-1]-b[24000])
    for t in tests:
        assert (t > threshold) == (sum(d < t for d in steps) >= 95039)
    return (threshold, *tests)


def day(job):
    first, middle, extra, old = job
    n, digest = archive["header"](extra)
    last = dict(file=extra[0], generation=extra[1], samples=n, sha256=digest)
    a, b, c, d = [audio["edge"](p) for p in enumerate((first, middle, middle, last))]
    assert a[2] == old["tail_sha256"] and b[2] == old["head_sha256"]
    return (old["date"], *score(a[0], b[0]), *score(c[0], d[0]),
            *extra, n, digest, *c[1:], *d[1:])


def main():
    rows = read(audio["MANIFEST"])
    old = read(ROOT / "sb02-pcm/joins.csv")
    files = archive["listing"]()
    times = sorted(files)
    assert len(rows) == 112 and len(old) == 56
    jobs = []
    for i, result in enumerate(old):
        a, b = rows[2*i:2*i+2]
        j = times.index(audio["start"](b))
        assert j > 0 and times[j-1] == audio["start"](a)
        assert times[j].date().isoformat() == result["date"] == times[j+1].date().isoformat()
        jobs.append((a, b, files[times[j+1]], result))
    print("date,noon99,noon,noon_normal,noon_skip,pm99,pm,pm_normal,pm_skip,"
          "file,generation,samples,header_sha256,tail_bytes,tail_sha256,head_bytes,head_sha256")
    with ThreadPoolExecutor(4) as pool:
        for result in pool.map(day, jobs):
            print(*result, sep=",", flush=True)


if __name__ == "__main__":
    main()
