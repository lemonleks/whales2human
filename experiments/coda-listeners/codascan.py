"""Listen for codas at Blake Escarpment: once through every recording within three hours of whales. No sound is kept.

  python3 codascan.py list LIST.json                  the recordings, with MD5: three hours around those of #2069 with hunting clicks and around the hours that JASCO marked for sperm whales
  python3 codascan.py run LIST.json OUT JOBS [RECORDER ...]    one small file each in OUT. Can be started again

Kept of each recording: every click with the delays between the hydrophones (adeon/lander.py of @abarsegov, at a lower threshold), and for each chain of clicks (find.py) the cepstra
of its clicks, from which voice.py reads who called. For each hunting whale the mean cepstrum of its clicks as in listen.py, which shows whether it is a sperm whale."""

import bisect
import csv
import datetime
import gzip
import json
import multiprocessing
import os
import pathlib
import sys

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(k, "1")
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "whale-minutes"), str(HERE.parent / "adeon")]

import find
import length
import listen
import numpy as np
import voice
from listen import lander
from scipy import signal

RECORDERS = "BLE2018-384", "BLE2019-705", "BLE2017-501", "BLE2018-508"
HOURS = 3
THRESHOLD = 6.0  # times the background. #2069 and the whale minutes use 15, and at 8 kHz 8
LOW = dict(sos=lander.LOW, thr=5.0, h=64)


def when(name):
    return datetime.datetime.strptime(name.split(".")[1], "%Y%m%dT%H%M%SZ")


def make_list(out):
    import inputs

    sure = {}
    for line in gzip.decompress((listen.SOURCE / "inputs-recordings.txt.gz").read_bytes()).decode().splitlines():
        recorder, name = line.split()[:2]
        sure.setdefault(recorder, []).append(when(name))
    marked = [datetime.datetime.fromisoformat(r["hour"]) for r in csv.DictReader((HERE.parent / "adeon-codas-hours.csv").open()) if r["site"] == "BLE"]
    every = []
    for r in csv.DictReader((listen.SOURCE / "inputs.csv").open()):
        if r["recorder"] not in RECORDERS:
            continue
        whales = sorted(sure[r["recorder"]] + marked + [m + datetime.timedelta(minutes=59) for m in marked])
        listing = {}
        for folder in r["folder"].split("|"):
            for k, v in inputs.listing(folder).items():
                listing.setdefault(k, []).extend(v)
        n = 0
        for name in sorted(listing):
            i, t = bisect.bisect(whales, when(name)), when(name)
            if any(abs((whales[k] - t).total_seconds()) <= HOURS * 3600 for k in (i - 1, i) if 0 <= k < len(whales)):
                pick = {}
                for f in sorted(listing[name], key=lambda f: (not f[0].endswith(".flac"), len(f[0]))):
                    pick.setdefault(f[0].split("/")[3], f)
                every.append([r["recorder"], name, sorted(pick.values())])
                n += 1
        print(r["recorder"], n, "of", len(listing), "recordings", flush=True)
    every.sort(key=lambda x: (RECORDERS.index(x[0]), x[1]))
    print(len(every), "recordings,", round(sum(f[2] for *_, v in every for f in v) / 1e12, 2), "TB")
    pathlib.Path(out).write_text(json.dumps(every))


def one(job):
    recorder, name, parts, out = job
    target = pathlib.Path(out) / recorder / f"{name}.npz"
    if target.exists():
        return ""
    try:
        x, rate = listen.sound(parts)
        low = rate == 8000
        if low:
            x, rate = signal.resample_poly(x, 2, 1, axis=1).astype("f4"), 16000
        d, noise = lander.detect(x, **(LOW if low else dict(thr=THRESHOLD)))
        d = lander.usable(d).astype("f4")
        keep = {"d": d, "noise": (10 * np.log10(noise + 1e-20)).astype("f4"), "seconds": x.shape[1] / rate}
        if 10 <= len(d) <= listen.MOST:
            cal = listen.ARRAYS[recorder]
            c, u = lander.directions(d, cal, 0)
            found = find.codas(c[:, 0].astype(float), c[:, 1].astype(float), u, c[:, 8].astype(float), cal["up"], find.LOUD)
            y, times, rows, which = None, [], [], []
            for n, k in enumerate(q for q in found if q["echo_of"] is None and q["count"] <= find.MOST):
                y = voice.load_band(x, rate) if y is None else y
                rows.append(voice.cepstra(y, rate, k["times"]).astype("f2"))
                times.append(k["times"][: len(rows[-1])])
                which.append(np.full(len(rows[-1]), n, "i2"))
            if rows:
                keep |= {"cepstra": np.concatenate(rows), "times": np.concatenate(times), "chain": np.concatenate(which)}
            y = None
            for i, (*_, clicks) in enumerate(
                listen.whales(d[d[:, 1] > 11.8], cal, len(noise)) if not low else []
            ):  # as in listen.py: are the hunters sperm whales?
                if len(clicks) >= 60:
                    y = np.stack([signal.sosfiltfilt(length.SOS, h).astype("f4") for h in x]) if y is None else y
                    c = length.cepstra(y, clicks)
                    keep |= {f"clicks{i}": clicks.astype("f4"), f"pulses{i}": np.stack([c[0::2].mean(0), c[1::2].mean(0)]).astype("f2")}
        part = target.with_suffix(".part.npz")
        np.savez_compressed(part, **keep)
        os.replace(part, target)
        return ""
    except Exception as e:  # written down and tried again at the next start
        return f"{recorder} {name} {e!r}"


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    if step == "list" and len(rest) == 1:
        make_list(rest[0])
    elif step == "run" and len(rest) >= 3:
        jobs = [(*j, rest[1]) for j in json.loads(pathlib.Path(rest[0]).read_text()) if not rest[3:] or j[0] in rest[3:]]
        for r in {j[0] for j in jobs}:
            (pathlib.Path(rest[1]) / r).mkdir(parents=True, exist_ok=True)
        jobs = [j for j in jobs if not (pathlib.Path(rest[1]) / j[0] / f"{j[1]}.npz").exists()]
        print(len(jobs), "recordings to go", flush=True)
        bad = 0
        with multiprocessing.Pool(int(rest[2])) as pool:
            for i, problem in enumerate(pool.imap_unordered(one, jobs, chunksize=2), 1):
                if problem:
                    bad += 1
                    print("PROBLEM", problem, flush=True)
                if i % 1000 == 0 or i == len(jobs):
                    print(i, "done,", bad, "problems", flush=True)
    else:
        sys.exit(__doc__)
