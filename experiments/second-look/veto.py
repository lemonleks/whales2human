"""Held-out days at Blake. Compare the stricter and the first guarded additions."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import ARMS, E, HERE, analyse, check, edit, links, outcome, read, save, select
from center import separated

PREV = E / "neither-day"
for line in (HERE / "veto.sha256").read_text(encoding="ascii").splitlines():
    pin, name = line.split()
    assert sha256((E/name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() == pin, name
old = runpy.run_path(str(PREV / "rebuild.py"))
refs = {r["view"]: r for r in read(PREV / "audio.csv")}
conditions = (*ARMS, "common")


def roster():
    check()
    old["inputs"]()
    skip = {r["date"] for r in read(HERE / "files.csv")}
    days = {}
    for k, r in sorted(old["VIEWS"].items()):
        if k[0] in "EF" and r["date"] not in skip:
            assert not "2019-10-28" <= r["date"] <= "2019-11-16"
            days.setdefault(r["date"], k)
    assert len(days) == 79 and sum(k.startswith("E") for k in days.values()) == 50
    return list(days.values())


def load(cache, k):
    r = old["VIEWS"][k]
    name = r["file"][:-5]
    path = cache / "clips" / (name + ".clip")
    flac = old["flac"]
    if not path.exists():
        url = flac.BASE + f"adeon_ble_amar{r['device']}.1-2-3-4.16/audio/{r['file']}"
        head = old["get"](url, 0, 16384)
        i, start, end, _, _ = old["span"](k, name, head)
        temp = path.with_suffix(".part")
        temp.write_bytes(head[:i]+old["get"](url, start, end-start))
        temp.replace(path)
    with path.open("rb") as f:
        head = f.read(16384)
    i, start, end, n, cut = old["span"](k, name, head)
    assert path.stat().st_size == i+end-start
    pcm = flac.decode(path, n)[cut].astype("<i4", copy=False)
    assert pcm.shape == (180*16000, 4)
    assert flac.digest(head[:42]) == refs[k]["header"] and flac.digest(pcm) == refs[k]["raw"]
    return pcm.T.astype("<f4", order="C") * np.float32(2**-31)


def one(arg):
    cache, k = arg
    r = old["VIEWS"][k]
    cal = old["CAL"][r["device"]]
    wave = load(cache, k)
    first, extra, guard, power, noise = analyse(wave, cal)
    assert len(first.t) == int(refs[k]["marks"])
    base = links.detect(wave, cal, 0)
    assert np.array_equal(first.t, base.t) and np.array_equal(first.u, base.u)
    added = extra.subset(guard)
    sites = first.subset(list(select(first)))
    counts = [k, r["date"], r["device"], len(first.t), len(added.t),
              separated(first, added).sum(), len(sites.t)]
    rows = [[k, t] for t in sites.t]
    for arm in conditions:
        x = edit(wave, sites, power, noise, arm)
        base, retry, ok, _, _ = analyse(x, cal)
        guarded = retry.subset(ok)
        keep = separated(base, guarded)
        for row, p, u in zip(rows, sites.t, sites.u):
            row.append(outcome(p, u, base, guarded, keep))
    return counts, rows


if __name__ == "__main__":
    out = Path(sys.argv[1]).resolve()
    jobs = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    cache = Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else out
    assert not cache.is_relative_to(E.parent) and not out.is_relative_to(E.parent)
    out.mkdir(parents=True, exist_ok=True)
    (cache / "clips").mkdir(parents=True, exist_ok=True)
    views = roster()
    files, trials = [], []
    with ProcessPoolExecutor(jobs) as pool:
        for record, rows in pool.map(one, [(cache, k) for k in views]):
            files.append(record)
            trials.extend(rows)
            if len(files) % 20 == 0 or len(files) == len(views):
                print(len(files), "days checked", flush=True)
    save(out / "dates.csv", "view date device marks guarded strict sites".split(), files)
    save(out / "veto.csv", ["view", "t", *conditions], trials)
