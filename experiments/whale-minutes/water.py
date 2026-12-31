"""When was each recorder in the water? See tools/whale-minutes.md#when-was-a-recorder-in-the-water

  python3 water.py read FILES.json OUT.jsonl    five seconds of the recordings near both ends of each deployment: every four to six hours, then all of them in WINDOWS.
                                                FILES.json as from `listen.py files`. Some 4 GB
  python3 water.py table OUT.jsonl FILES.json   water.csv.gz, the levels, and lays.csv, with place, depth and end from the metadata of the archive

When a recorder is lifted, everything below 90 Hz gets 8 to 47 dB louder from one recording to the next, and the four hydrophones no longer hear the same. WINDOWS are the hours round this
change, two for each recorder, chosen by eye from the first levels. Inside its window a recorder is in the water from the first of two recordings in a row in which the
middle of the four levels at 10 to 90 Hz is below WET, and until the last of two such ones. Without a second window its files end in the water. The rule does not work
outside of the windows: some hours on deck are as quiet as the sea."""

import collections
import csv
import datetime
import gzip
import io
import json
import pathlib
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ARCHIVE = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
STAMP = re.compile(r"\d{8}T\d{6}Z")
WET, SECONDS = -46.0, 5  # dB of full scale
BANDS = (10, 90), (90, 700)
WINDOWS = {
    "2022": ("20220107T0101 20220107T0501", ""),
    "2023": ("20230212T2301 20230213T0301", ""),
    "2024": ("20240409T0901 20240409T1301", "20250412T0301 20250412T0621"),
    "AE22023-705": ("20230213T1201 20230213T1601", ""),
    "BLE2017-501": ("20171129T1952 20171130T0004", "20180610T0813 20180610T1143"),
    "BLE2018-384": ("20181106T1346 20181106T1746", ""),
    "BLE2018-508": ("20180610T1609 20180610T2009", ""),
    "BLE2019-705": ("20191028T1439 20191028T1839", ""),
    "CHB2017-507": ("20171203T1230 20171203T1642", ""),
    "CHB2018-493": ("20180613T1619 20180613T2019", "20181104T0819 20181104T1359"),
    "CHB2018-507": ("20181104T1539 20181104T2359", "20191030T1319 20191030T1918"),
    "CHB2019-706": ("20191031T0856 20191031T1256", ""),
    "HAT2017-509": ("20171124T1259 20171124T1711", "20180618T0956 20180618T1141"),
    "HAT2018-381": ("20180618T1700 20180618T2100", "20181111T1020 20181111T1600"),
    "HAT2018-501": ("20181111T1501 20181111T1901", "20191023T0701 20191023T1252"),
    "HAT2019-378": ("20191023T1601 20191023T2341", ""),
    "JAX2017-504": ("20171201T2239 20171202T0251", "20180612T0936 20180612T1121"),
    "JAX2018-494": ("20180612T1701 20180612T2101", "20181107T0641 20181107T1221"),
    "JAX2018-511": ("20181107T1701 20181107T2101", ""),
    "JAX2020-495": ("20200112T1701 20200112T2101", "20201213T0801 20201213T1341"),
    "SAV2017-510": ("20171127T1856 20171127T2309", "20180614T1615 20180614T1821"),
    "SAV2018-505": ("20180614T2034 20180615T0034", ""),
    "SAV2018-509": ("20181108T2241 20181109T0241", "20191025T1721 20191026T1116"),
    "SAV2019-679": ("20191025T1628 20191025T2053", ""),
    "VAC2018-506": ("20180620T1700 20180620T2100", "20181112T0820 20181112T1400"),
    "VAC2018-510": ("20181112T1601 20181112T2001", "20190711T0901 20190711T1741"),
    "VAC2019-510": ("20191021T1901 20191021T2241", "20200630T1202 20200630T1942"),
    "WIL2017-511": ("20171125T2333 20171126T0345", "20180615T1439 20180615T2057"),
    "WIL2018-379": ("20180615T2217 20180616T0217", "20181110T0837 20181110T1417"),
    "WIL2018-504": ("20181110T1454 20181110T1854", "20191024T1154 20191024T1750"),
    "WIL2019-532": ("20191024T1557 20191024T1957", ""),
    "WIL2020-371": ("20201209T2001 20201210T0001", ""),
}


def fetch(name, most=None):
    limit = ["-r", f"0-{most}"] if most else []
    return subprocess.run(["curl", "-sS", "-f", "--retry", "3", "--max-time", "90", *limit, ARCHIVE + name], capture_output=True).stdout


def begin(raw, name):
    """The first seconds of a file of which only the begin was fetched."""
    if name.endswith(".wav"):
        i, channels = raw.index(b"data") + 8, int.from_bytes(raw[22:24], "little")
        rate, wide = int.from_bytes(raw[24:28], "little"), int.from_bytes(raw[34:36], "little") // 8
        x = np.frombuffer(raw[i : i + rate * SECONDS * wide * channels], np.uint8).reshape(-1, wide)
        whole = np.zeros((len(x), 4), np.uint8)
        whole[:, 4 - wide :] = x
        return rate, (whole.view("<i4")[:, 0] / 2**31).reshape(-1, channels)
    import soundfile

    with soundfile.SoundFile(io.BytesIO(raw)) as f:
        return f.samplerate, f.read(f.samplerate * SECONDS, always_2d=True)


def levels(names):
    """For each hydrophone the level in both bands, dB of full scale."""
    out = []
    for name in names:
        rate, x = begin(fetch(name, 1_300_000 if len(names) == 1 else 260_000), name)
        w, x = np.hanning(rate), x - x.mean(axis=0)
        power = np.mean([np.abs(np.fft.rfft(x[k * rate : (k + 1) * rate].T * w)) ** 2 for k in range(len(x) // rate)], axis=0) / (w**2).sum() / rate
        hz = np.fft.rfftfreq(rate, 1 / rate)
        out += [[round(float(10 * np.log10(p[(hz >= a) & (hz < b)].sum() + 1e-20)), 1) for a, b in BANDS] for p in power]
    return out


def chosen(stamps, windows):
    when = [datetime.datetime.strptime(s, "%Y%m%dT%H%M%SZ") for s in stamps]
    last, day = None, datetime.timedelta(days=1)
    for s, t in zip(stamps, when):
        step = day / 6 if t < when[0] + 3 * day else day / 4 if t > when[-1] - 14 * day else None
        coarse = step and (last is None or t - last >= step)
        if coarse or s == stamps[-1] or any(w and w.split()[0] <= s[:13] <= w.split()[1] for w in windows):
            yield s
        last = t if coarse else last


def plan(files):
    """The files of one recording of each recorder, and all recordings to read."""
    lists, names, stamps = json.loads(pathlib.Path(files).read_text()), {}, collections.defaultdict(set)
    for r, n, paths in lists["take"]:
        names.setdefault(r, [p[0] for p in paths])
    for r, n, *_ in lists["take"] + lists["leave"]:
        stamps[r].add(n.split(".")[1])
    return names, [(r, s) for r in sorted(stamps) for s in chosen(sorted(stamps[r]), WINDOWS[r])]


def read(files, out):
    names, wanted = plan(files)
    out = pathlib.Path(out)
    out.touch()
    done = {tuple(json.loads(x)[:2]) for x in out.open()}
    jobs = [j for j in wanted if j not in done]
    print(len(jobs), "recordings to read", flush=True)
    with ThreadPoolExecutor(4) as pool, out.open("a") as f:
        for (r, s), v in zip(jobs, pool.map(lambda j: levels([STAMP.sub(j[1], n) for n in names[j[0]]]), jobs)):
            f.write(json.dumps([r, s, v]) + "\n")
            f.flush()


def metadata(names):
    """Place, depth and end of a deployment. The archive has two kinds of files, and not beside the sound of every hydrophone."""
    for n in (*names, names[0].replace(".1-2-3-4.", ".1.")):
        folder = n.rsplit("/audio/", 1)[0] + "/metadata/"
        found = json.loads(subprocess.run(["curl", "-sS", "-f", f"https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?prefix={folder}"], capture_output=True).stdout)
        for item in found.get("items", []):
            if item["name"].endswith(".json"):
                d = json.loads(fetch(item["name"].replace(" ", "%20")))
                if "deployment" in d:
                    return d["deployment"]["lat"], d["deployment"]["lon"], d["deployment"]["bottom_depth"], d["recovery"]["audio_end"]
                end = datetime.datetime.strptime(d["END_TIME"].title(), "%d-%b-%Y %H:%M:%S").isoformat()
                return d["DEPLOY_LAT"], d["DEPLOY_LON"], abs(float(d.get("MIN_BOTTOM") or d["MIN_BOTTOM_DEPTH"])), end
    raise SystemExit(f"no metadata for {names[0]}")


def table(out, files):
    names, wanted = plan(files)
    by = collections.defaultdict(dict)
    for x in pathlib.Path(out).open():
        r, s, v = json.loads(x)
        by[r][s] = v
    if sorted((r, s) for r in by for s in by[r]) != wanted:
        raise SystemExit("these are not all recordings that `read` asks for, or others, no table is written")
    with gzip.GzipFile(HERE / "water.csv.gz", "wb", mtime=0) as f, io.TextIOWrapper(f, newline="") as text:
        w = csv.writer(text, lineterminator="\n")
        w.writerow(["recorder", "recording", *(f"{band}_{k}" for k in range(1, 5) for band in ("low", "mid"))])
        w.writerows([r, s, *(x for h in v for x in h)] for r in sorted(by) for s, v in sorted(by[r].items()))
    with open(HERE / "lays.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("recorder water_from water_until last_file archive_until latitude longitude water_m".split())
        for r in sorted(by):
            wet = {s: float(np.median([h[0] for h in v])) < WET for s, v in by[r].items()}
            first, last = sorted(wet)[0], sorted(wet)[-1]
            begin_, end = ([s for s in sorted(wet) if w_ and w_.split()[0] <= s[:13] <= w_.split()[1]] for w_ in WINDOWS[r])
            pairs = lambda some: [(a, b) for a, b in zip(some, some[1:]) if wet[a] and wet[b]]
            lat, lon, deep, until = metadata(names[r])
            w.writerow([r, pairs(begin_)[0][0] if begin_ else first, pairs(end)[-1][1] if end else last, last, until, float(lat), float(lon), round(float(deep))])


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    if step == "read" and len(rest) == 2:
        read(*rest)
    elif step == "table" and len(rest) == 2:
        table(*rest)
    else:
        raise SystemExit(__doc__)
