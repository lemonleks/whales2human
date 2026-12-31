"""Five statements of tools/whale-minutes.md again, from sealed inputs. pins.csv has the address, the exact bytes and the SHA-256 of each, and nothing is read before its hash is right

  python3 pins.py sea       3 MB from NOAA. Between which two recordings did the recorder `2024` leave the water, by the levels of water.py? And how deep did VAC2019-510 lie, by the archive's record?
  python3 pins.py depths    48 MB from NOAA and GitHub, a minute. The depths and ranges at VAC2019-510 with 212 m of water, as in the tables, and with 257, as in depths-VAC2019-510.csv, from the
                            clicks that listen.py had kept. For one recording also the way before that, from the sound to the clicks
  python3 pins.py june      124 MB from NOAA and GitHub, two minutes. On 7 June 2020 a hydrophone of VAC2019-510 came nearer to the others. Where does its arm end since then, and which whales are there
                            with this arm? From the clicks that listen.py had kept, and for two recordings from the sound. Two others have the noise of a ship before and after it, without any clicks
  python3 pins.py slow      6 MB from NOAA. Is the one slow whale of VAC2018-506 the double click of Virginia Canyons, by the program of T-3830?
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
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
RECORDER, OLD, NEW = "VAC2019-510", 212, 257  # m of water over it, in the tables and by the archive
BENT, HALF, LIFTED = "20200607T1247", "20200619", "20200630T1703"  # from then on arm x is short, a day in the middle, and the end on the sea floor


def sealed(use):
    """The bytes of the inputs for one step"""
    for r in csv.DictReader((HERE / "pins.csv").open()):
        if r["use"] == use:
            ask = urllib.request.Request(r["url"], headers={"Range": f"bytes={r['first_byte']}-{r['last_byte']}"})
            raw = urllib.request.urlopen(ask, timeout=120).read()
            if hashlib.sha256(raw).hexdigest() != r["sha256"] or f"/{r['name']}?" not in r["url"] + "?":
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


def kept(work, use):
    """Unpacks the clicks that listen.py had kept, and makes those of one recording again from the sound"""
    import listen

    ((_, packed),) = sealed(f"{use}clicks")
    zipfile.ZipFile(io.BytesIO(packed)).extractall(work)
    (work / RECORDER).mkdir()
    for name, raw in sealed(f"{use}sound"):
        listen.lander.fetch = lambda _, raw=raw: raw
        stamp = pathlib.PurePath(name).name.removesuffix(".flac")
        md5 = listen.base64.b64encode(hashlib.md5(raw).digest()).decode()
        if problem := listen.one((RECORDER, stamp, [[name, md5, len(raw)]], work)):
            raise SystemExit(problem)
        with np.load(work / RECORDER / f"{stamp}.npz") as a, np.load(work / f"{stamp}.npz") as b:
            here, there = ([z[k] for k in ("d", "noise", "background")] for z in (a, b))  # the rest is not used here, and the kept file has it by an older vertical
            same("the size of what is kept", [x.shape for x in here], [x.shape for x in there])
            apart = max(float(np.nanmax(np.abs(x - y))) for x, y in zip(here, there))
            if apart > 1e-3:
                raise SystemExit(f"{stamp}: a number is {apart} from what was kept")
            print(f"  {stamp} from the sound: {len(here[0])} clicks with their delays and the background, no number is more than {apart:.0e} from what was kept")
    return sorted(work.glob("*.npz"))


def depths():
    import listen
    import tables

    with tempfile.TemporaryDirectory() as folder:
        files = kept(pathlib.Path(folder), "")
        whales = rows(f"whales/{RECORDER}.csv.gz")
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


def ship_noise(raw, arms):
    """Along each arm the share of the way that the noise of one far source takes, every 20 seconds: by the delay at which the phases of the end and of the corner agree best"""
    import soundfile

    # isort: split
    import listen

    row = listen.recorders()[RECORDER]
    x, rate = soundfile.read(io.BytesIO(raw), dtype="float32", always_2d=True)
    n, lag = 1024, np.arange(-5.8, 5.81, 0.02)
    f = np.fft.rfftfreq(n, 1 / rate)
    band = (f >= 200) & (f <= 4000)
    turn, out = np.exp(2j * np.pi * np.outer(f[band], lag / rate)), []
    for i in range(0, len(x) - 20 * rate + 1, 20 * rate):
        u = np.fft.rfft(x[i : i + 20 * rate // n * n].reshape(-1, n, 4) * np.hanning(n)[None, :, None], axis=1)[:, band]
        u /= np.maximum(np.abs(u), 1e-12)
        both = [(u[..., end] * u[..., int(row["corner"]) - 1].conj()).mean(0) for end in listen.ends(row)]
        out.append([lag[np.argmax((c @ turn).real)] / (arm / 1500 * rate) for c, arm in zip(both, arms)])
    return np.array(out)


def twice(job):
    """The fit and the number of whales of a recording by the rules of tables.py, with the old arm and with the new one"""
    import listen
    import tables

    path, *arrays = job
    out = []
    for t in arrays:
        listen.ARRAYS[RECORDER]["T"] = t
        out += tables.one((RECORDER, path.stem, path))[0]["recordings"][0].split(",")[3:5]
    return out


def june():
    import listen

    old = listen.array(RECORDER, BENT)["T"]
    arms = np.array([float(listen.recorders()[RECORDER][k]) / 100 for k in ("x_cm", "y_cm", "up_cm")])
    with tempfile.TemporaryDirectory() as folder:
        files = {p.name.split(".")[1]: p for p in kept(pathlib.Path(folder), "june ")}
        files = {k: p for k, p in files.items() if k < LIFTED}
        # The delays along the arms x, y and up in lengths of the arms: for a click from afar the three make a vector of length 1. So y and up say what x has to be
        along, left = {}, {}
        for k, path in files.items():
            with np.load(path) as z:
                d = z["d"]
            along[k] = p = d[(d[:, 6] < 0.2) & (d[:, 7] > 0.65) & (d[:, 1] > 15), 2:5].astype(float) @ old.T
            rest = 1 - (p[:, 1:] ** 2).sum(1)
            left[k] = np.median(np.abs(p[rest > 0.3, 0]) / np.sqrt(rest[rest > 0.3])) if (rest > 0.3).sum() >= 10 else np.nan

        # Where arm x ends, by the clicks up to 18 June, 200 of each recording at most, in lengths of the old arms
        rng = np.random.default_rng(0)
        p = np.concatenate([v[rng.permutation(len(v))[:200]] for k, v in along.items() if BENT <= k < HALF])
        p = p[(p[:, 1:] ** 2).sum(1) < 0.94]
        side, end = np.sqrt(1 - (p[:, 1:] ** 2).sum(1)), np.array([0.7, 0, 0])
        for _ in range(100):
            level = p[:, 1:] @ end[1:]
            a = np.column_stack([np.where(np.abs(p[:, 0] - level - end[0] * side) < np.abs(p[:, 0] - level + end[0] * side), side, -side), p[:, 1:]])
            w = 1 / (1 + ((p[:, 0] - a @ end) / 0.05) ** 2)
            end = np.linalg.lstsq(a * w[:, None], p[:, 0] * w, rcond=None)[0]
        end = end.round(2)
        print(f"  by {len(p):,} clicks from the change to 18 June arm x ends at {', '.join(f'{v:+.2f}' for v in end)} along x, y and up, in lengths of the old arm: {100 * arms[0] * np.linalg.norm(end):.0f} cm in place of {100 * arms[0]:.0f}")
        turned = np.linalg.inv(np.array([end, [0, 1, 0], [0, 0, 1]]))
        with ProcessPoolExecutor(listen.JOBS) as pool:
            found = pool.map(twice, [(path, old, turned @ old) for path in files.values()], chunksize=16)
            table = [[k, "" if np.isnan(left[k]) else f"{100 * left[k]:.0f}", *v] for k, v in zip(files, found)]

    there = {r["recording"]: [r["fit"], r["whales"]] for r in rows(f"recordings/{RECORDER}.csv.gz")}
    same("the fit and the whales of the tables", [r[2:4] for r in table], [there[k] for k in files])
    same("june-2020.csv", table, [list(r.values()) for r in rows("june-2020.csv")])
    for title, a, b in (("before the change", "202006", BENT), ("from the change to 18 June", BENT, HALF), ("19 to 30 June", HALF, LIFTED)):
        some = [r for r in table if a <= r[0] < b]
        middle = lambda i: f"{np.median([float(r[i]) for r in some if r[i]]):.0f}"
        whales = lambda i: f"{sum(int(r[i]) for r in some)} whales in {sum(r[i] != '0' for r in some)} recordings"
        print(
            f"  {title}: {len(some)} recordings, {some[0][0]} to {some[-1][0]}. {middle(1)}% of arm x is left in the middle one of {sum(r[1] != '' for r in some)}. The middle fit of {sum(r[2] != '' for r in some)} is {middle(2)} with the old arm and {middle(4)} with the new one, with {whales(3)} and {whales(5)}"
        )
    for name, raw in sealed("june ship"):
        p = ship_noise(raw, arms)
        way = [np.linalg.norm(v, axis=1) for v in (p, p @ turned.T)]
        size = [np.percentile(v, [10, 50, 90]) for v in way]
        print(f"  the noise of a ship in {name.split('.')[-2]}, {len(p)} times 20 s: its delays make a way of " + " and ".join(f"{v[1]:.2f} ({v[0]:.2f} to {v[2]:.2f}) with the {t} arm" for v, t in zip(size, ("old", "new"))) + ". It has to be 1")
        only = np.flatnonzero((np.abs(way[0] - 1) > 0.15) & (np.abs(way[1] - 1) < 0.15))
        print("    in no piece the new arm alone fits" if not len(only) else f"    from second {20 * only[0]} on the new arm alone fits, in {len(only)} of the {len(p) - only[0]} pieces that are left")


def slow():
    sys.path.insert(0, str(HERE.parent / "virginia-summer"))
    import summer

    (whale,) = [r for r in rows("whales/VAC2018-506.csv.gz") if float(r["interval"]) >= 1.4]
    ((name, raw),) = sealed("slow")
    same("the recording", name.split(".")[-2], whale["recording"])
    x, rate, _ = summer.first_piece(io.BytesIO(raw))
    said = summer.listen(x, rate)
    print(
        f"  {whale['recording']}: a whale with {whale['clicks']} clicks, one every {whale['interval']} s. In the first {len(x) / rate:.0f} s of the sound the program of T-3830 has a row of {said['row']} double clicks, one every {said['interval']:.2f} s, with {said['gap']:.2f} ms between the two. It asks for {summer.ROW}"
    )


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
    steps = {"sea": sea, "depths": depths, "june": june, "slow": slow, "ship": ship}
    if len(sys.argv) != 2 or sys.argv[1] not in steps:
        raise SystemExit(__doc__)
    steps[sys.argv[1]]()
