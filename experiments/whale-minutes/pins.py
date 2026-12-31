"""Three statements of tools/whale-minutes.md again, from sealed inputs. pins.csv has the address, the exact bytes and the SHA-256 of each, and nothing is read before its hash is right

  python3 pins.py sea       3 MB from NOAA. Between which two recordings did the recorder `2024` leave the water, by the levels of water.py? And how deep did VAC2019-510 lie, by the archive's record?
  python3 pins.py depths    48 MB from NOAA and GitHub, a minute. The depths and ranges at VAC2019-510 with 212 m of water, as in the tables, and with 257, as in depths-VAC2019-510.csv, from the
                            clicks that listen.py had kept. For one recording also the way before that, from the sound to the clicks
  python3 pins.py ship      nothing is fetched. How high above the straight line does the ship that passed close to VAC2019-510 seem to be, with both depths?

It needs numpy, scipy, numba and soundfile, and stops at the first number that is not the one in the files here."""

import csv
import gzip
import hashlib
import io
import json
import pathlib
import sys
import tempfile
import urllib.request
import zipfile

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
RECORDER, OLD, NEW = "VAC2019-510", 212, 257  # m of water over it, in the tables and by the archive


def sealed(use):
    """The bytes of the inputs for one step"""
    for r in csv.DictReader((HERE / "pins.csv").open()):
        if r["use"] == use:
            ask = urllib.request.Request(r["url"], headers={"Range": f"bytes={r['first_byte']}-{r['last_byte']}"})
            raw = urllib.request.urlopen(ask, timeout=120).read()
            if hashlib.sha256(raw).hexdigest() != r["sha256"]:
                raise SystemExit(f"{r['url']}: these bytes are not those of pins.csv")
            print(f"{r['name']}: bytes {r['first_byte']} to {r['last_byte']}, SHA-256 as in pins.csv")
            yield r["name"], raw


def rows(name):
    path = HERE / name
    with gzip.open(path, "rt") if path.suffix == ".gz" else path.open() as f:
        return list(csv.DictReader(f))


def same(what, here, there):
    if here != there:
        raise SystemExit(f"{what}: {here} here, {there} in the files")


def sea():
    import water

    before, after, record = sealed("sea")
    table, middle = {r["recording"]: list(r.values())[2:] for r in rows("water.csv.gz") if r["recorder"] == "2024"}, []
    for name, raw in (before, after):
        stamp = water.STAMP.search(name)[0]
        water.fetch = lambda *_, raw=raw: raw
        levels = water.levels([name])
        same(stamp, [str(v) for h in levels for v in h], table[stamp])
        low, mid = np.array(levels).T
        middle.append(np.median(low))
        print(f"  {stamp}: 10 to 90 Hz {low.tolist()} dB of full scale, middle {middle[-1]:.2f}. 90 to 700 Hz {mid.tolist()}, {np.ptp(mid):.1f} dB apart")
    print(f"  {middle[1] - middle[0]:.2f} dB louder within 20 minutes, over the limit of {water.WET:.0f} dB")
    d, lay = json.loads(record[1]), next(r for r in rows("lays.csv") if r["recorder"] == RECORDER)
    same("the depth", [abs(d["MIN_BOTTOM"]), abs(d["MAX_BOTTOM"]), d["DEPLOY_LAT"], d["DEPLOY_LON"]], [float(lay["water_m"])] * 2 + [float(lay["latitude"]), float(lay["longitude"])])
    print(f"  {RECORDER} at {d['DEPLOY_LAT']}, {d['DEPLOY_LON']}: {abs(d['MIN_BOTTOM']):.0f} m, from {d['START_TIME']} to {d['END_TIME']}")


def depths():
    import listen
    import tables

    (_, kept), (name, raw) = *sealed("clicks"), *sealed("sound")
    listen.lander.fetch = lambda _: raw
    with tempfile.TemporaryDirectory() as folder:
        work = pathlib.Path(folder)
        zipfile.ZipFile(io.BytesIO(kept)).extractall(work)
        (work / RECORDER).mkdir()
        stamp = pathlib.PurePath(name).name.removesuffix(".flac")
        md5 = listen.base64.b64encode(hashlib.md5(raw).digest()).decode()
        if problem := listen.one((RECORDER, stamp, [[name, md5, len(raw)]], work)):
            raise SystemExit(problem)
        with np.load(work / RECORDER / f"{stamp}.npz") as a, np.load(work / f"{stamp}.npz") as b:
            here, there = ([z[k] for k in ("d", "noise", "background")] for z in (a, b))  # the rest is not used for depths, and the kept file has it by an older vertical
            same("the size of what is kept", [x.shape for x in here], [x.shape for x in there])
            apart = max(float(np.nanmax(np.abs(x - y))) for x, y in zip(here, there))
            if apart > 1e-3:
                raise SystemExit(f"{stamp}: a number is {apart} from what was kept")
            print(f"  {stamp} from the sound: {len(here[0])} clicks with their delays and the background, no number is more than {apart:.0e} from what was kept")
        whales = rows(f"whales/{RECORDER}.csv.gz")
        files = sorted(p for p in work.glob("*.npz"))
        same("the recordings with a whale", [p.name.split(".")[1] for p in files], sorted({r["recording"] for r in whales}))
        old = [r for r in rows(f"minutes/{RECORDER}.csv.gz") if r["depth"]]
        found = {}
        for water, there in ((OLD, old), (NEW, rows(f"depths-{RECORDER}.csv"))):
            listen.ARRAYS[RECORDER]["depth"] = float(water)
            said = [dict(zip(tables.COLUMNS["minutes"], x.split(","))) for p in files for x in tables.one((RECORDER, p.stem, p))[0]["minutes"]]
            found[water] = {(r["recording"], r["whale"], r["minute"]): (r["depth"], r["range"]) for r in said if r["depth"]}
            same(f"with {water} m", found[water], {(r["recording"], r["whale"], r["minute"]): (r["depth"], r["range"]) for r in there})
            print(f"  with {water} m of water {len(there)} minutes of {len(files)} recordings with a whale have a depth, all as in the files")
        both = [k for k in found[OLD] if k in found[NEW]]
        a, b = (np.array([found[w][k] for k in both], float) for w in (OLD, NEW))
        print(f"  in the {len(both)} minutes with both the middle range goes from {np.median(a[:, 1]):.0f} to {np.median(b[:, 1]):.0f} m, and the depths grow by {np.median(b[:, 0] - a[:, 0]):.0f} m in the middle")


def ship():
    import listen
    import ships

    best, names, good = ships.settle(ships.load()[RECORDER])
    close = [(p, *ships.seen(p, best.x[3], best.x[4 + names.index(p["ship"])], best.x[1:3])) for p in good]
    near = [(p, away, away < 2 * NEW) for p, away, *_ in close if (away < 2 * NEW).sum() >= 3]  # farther away the paths of sound bend too much
    for water in (OLD, NEW):
        off = np.concatenate([p["height"][k] - np.degrees(np.arctan2(water - 5, away[k])) for p, away, k in near])
        print(f"with {water} m of water: {len(off)} directions of {len({p['ship'] for p, *_ in near})} ship, {np.median(off):.1f} degrees too high in the middle")
    same("the depth in recorders.csv", listen.recorders()[RECORDER]["depth_m"], str(OLD))


if __name__ == "__main__":
    steps = {"sea": sea, "depths": depths, "ship": ship}
    if len(sys.argv) != 2 or sys.argv[1] not in steps:
        raise SystemExit(__doc__)
    steps[sys.argv[1]]()
