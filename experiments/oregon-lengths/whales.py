"""How long are the sperm whales off Oregon? From the pulses inside their clicks, on the two hydrophones of T-1778

    python3 whales.py fetch SAMPLE RAW          both files of every slot in which T-1778 found whales on both hydrophones, against its SHA-256. SAMPLE is spring, autumn or third (July and August)
    python3 whales.py measure SAMPLE RAW OUT    one line for each train of clicks of a whale: SAMPLE.csv, and SAMPLE-files.csv with their number in every file. OUT, a new folder for this program, keeps one small file for a slot, so it can be stopped and started
    python3 whales.py control RAW OUT           groups of small whales from the Atlantic, whose lengths four hydrophones have told, laid into Oregon sound without whales: control.csv, and control-recordings.csv with all 30 recordings

A click of a sperm whale is a series of pulses. The time from one to the next is the time that sound needs through the head and back, so it grows with the body.
The trains of clicks and their directions come from ../oregon-pair/pair.py by @yesetsissenov, unchanged. The measure is that of ../monterey-lengths/lengths.py, here with two hydrophones that must agree.
"""

import hashlib
import io
import pathlib
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
from scipy import ndimage, signal

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "oregon-pair"), str(HERE.parent / "adeon")]
import pair as p  # noqa: E402

FS = p.FS
SOS = signal.butter(4, [1500, 22000], "band", fs=FS, output="sos")
FFT, FINE = 4096, 16384
FQ = np.fft.rfftfreq(FFT, 1 / FS)
BAND = (FQ > 1800) & (FQ < 7400)
LAG = np.arange(FINE) / (FINE * FQ[1]) * 1000  # ms
KEEP = LAG < 12.5
LAG = LAG[KEEP]
LOUD, CLICKS = 12, 16  # dB over the sound 64 to 38 ms before on both hydrophones, clicks of a train that are so loud and clean
LOW, HIGH, AGREE = 1.9, 10, 0.08  # ms: where the spacing may lie, and the range within which all clicks, both halves and both hydrophones must agree
QUIET = [("2024-05-17", "06:25"), ("2024-05-05", "10:35"), ("2024-04-18", "13:25")]  # slots of the spring without whales, at the first quarter, the middle and the third quarter of the noise
BEFORE, AFTER = 256, 1408  # samples cut around the loudest place of a click: 4 and 22 ms


def slots(sample):
    f, i = (pd.read_csv(HERE.parent / "oregon-pair" / x) for x in ("files.csv", "inputs.csv"))
    f = f[(f["sample"] == sample) & (f.whale == 1) & (f.train_105 == 1)].sort_values(["date", "time"])
    return f, i.set_index(["hydrophone", "date", "time"])


def name(date, time, hydrophone=None):
    return f"{date}T{time.replace(':', '')}" + (f"-{hydrophone}.mseed" if hydrophone else "")


def fetch(raw, date, time, pins):
    for h in (105, 110):
        out, pin = raw / name(date, time, h), pins.loc[h, date, time]
        if out.exists():
            continue  # load() checks its SHA-256
        b = p.get(f"HYDBBA{h}/{date.replace('-', '/')}/{pin.file}")
        if hashlib.sha256(b).hexdigest() != pin.sha256:
            raise SystemExit(f"{pin.file} has changed")
        half = out.with_suffix(".part")
        half.write_bytes(b)
        half.rename(out)


def load(raw, date, time, pins):
    """The samples of both hydrophones, the second moved if its file starts later or earlier. Stops if a file is not the one that T-1778 read"""
    import obspy

    got = []
    for h in (105, 110):
        b = (raw / name(date, time, h)).read_bytes()
        if hashlib.sha256(b).hexdigest() != pins.loc[h, date, time].sha256:
            raise SystemExit(f"{name(date, time, h)} is not the file of T-1778")
        s = obspy.read(io.BytesIO(b))
        x = np.concatenate([q.data for q in s]).astype("f4")
        got.append((x - np.median(x), float(s[0].stats.starttime - obspy.UTCDateTime(f"{date}T{time}:00"))))
    (x, late), (y, later) = got
    return x, p.line_up(y, later - late)


def trains(x, y):
    """The whale trains of pair.py, best first: seconds of the clicks on the first hydrophone and on the second, direction, and which better trains it echoes. And the seconds of the station's own pings"""
    t, level, a, ping = p.hear(x)
    raw = p.delays(t, a, p.analytic(y, *p.BAND))
    short = t.astype("f4").astype(float)  # as T-1778 does it
    out = []
    for q in sorted((q for q in p.whales(short, level.astype("f4").astype(float), p.spectra(x, t), raw.astype("f4").astype(float), p.clock(ping, x, y))[0] if q["whale"]), key=lambda q: -q["score"]):
        k = np.searchsorted(short, q["t"])
        echo = [m for m, o in enumerate(out) if max(p.share(q["t"], o["short"], -1), p.share(o["short"], q["t"], 1)) >= p.ECHO]
        out.append({"t": t[k], "late": t[k] + raw[k, 0] / 1000, "short": q["t"], "delay": float(np.median(q["delay"])), "echo": echo})
    return out, p.peaks(p.analytic(x, 26500.0, 30500.0), 5.0, 4000)[0] / FS


def soon(t, other, before, after):
    """For each second t: does one of the other seconds lie from `before` before it to `after` after it?"""
    if not len(other):
        return np.zeros(len(t), bool)
    i = np.searchsorted(other, t - before)
    return (i < len(other)) & (other[np.minimum(i, len(other) - 1)] < t + after)


def cepstra(x, k):
    w = np.log(np.abs(np.fft.rfft(np.stack([x[i - BEFORE : i + AFTER] for i in k]), FFT, axis=1)[:, BAND]) ** 2 + 1e-9)
    return np.abs(np.fft.fft((w - w.mean(axis=1, keepdims=True)) * np.hanning(BAND.sum()), FINE, axis=1))[:, KEEP]


def peak(c):
    """The most prominent peak of a mean cepstrum less its running median"""
    c = c / np.median(c[LAG > 5])
    c = c - ndimage.median_filter(c, int(1.2 / LAG[1]) | 1)
    k, about = signal.find_peaks(c, prominence=0)
    ok = (LAG[k] >= LOW) & (LAG[k] <= 12)
    if not ok.any():
        return np.nan
    i = k[ok][about["prominences"][ok].argmax()]
    a, b, d = c[i - 1 : i + 2]
    return LAG[i] + 0.5 * (a - d) / (a - 2 * b + d) * LAG[1]


def whales(x, y):
    """One line for each whale train with enough clean loud clicks: clicks, clean ones, begin, end, pace, direction, the peak five times, and the spacing if all five agree"""
    found, pings = trains(x, y)
    x, y = (signal.sosfiltfilt(SOS, v).astype("f4") for v in (x, y))
    power = [np.convolve(v**2, np.ones(64) / 64, "same") for v in (x, y)]
    out = []
    for n, q in enumerate(found):
        if q["echo"]:
            continue
        ok = np.isfinite(q["late"]) & ~soon(q["t"], pings, 0.006, 0.024)  # no ping of the station in the window
        for m, o in enumerate(found):
            if m != n and n not in o["echo"]:
                ok &= ~soon(q["t"], o["t"], 0.005, 0.022)  # nor another whale
        at = np.rint(np.stack([q["t"], q["late"]])[:, ok] * FS).astype(int)
        at = at[:, (at.min(axis=0) > 4200) & (at.max(axis=0) < min(len(x), len(y)) - 1500)]
        over = np.array([[e[i - 32 : i + 33].max() / e[i - 4096 : i - 2432].mean() for i in k] for e, k in zip(power, at)]).reshape(2, -1)
        at = at[:, 10 * np.log10(over.min(axis=0)) > LOUD]
        if at.shape[1] < CLICKS:
            continue
        c = np.stack([cepstra(v, k) for v, k in zip((x, y), at)])  # hydrophone, click, lag
        five = [peak(v) for v in (c.mean(axis=(0, 1)), c[:, 0::2].mean(axis=(0, 1)), c[:, 1::2].mean(axis=(0, 1)), c[0].mean(axis=0), c[1].mean(axis=0))]
        s = five[0] if np.ptp(five) < AGREE and five[0] <= HIGH else np.nan
        out.append((n, len(q["t"]), at.shape[1], q["t"][0], q["t"][-1], np.median(np.diff(q["t"])), q["delay"], *five, s))
    return out


FIVE = ["all_ms", "odd_ms", "even_ms", "first_ms", "second_ms"]  # the same peak from all clean clicks, every other one, and each hydrophone
COLUMNS = ["train", "clicks", "clean_clicks", "begin_s", "end_s", "pace_s", "delay_ms", *FIVE, "spacing_ms"]
DIGITS = {"begin_s": 2, "end_s": 2, "pace_s": 4, "delay_ms": 4, **dict.fromkeys([*FIVE, "spacing_ms"], 6)}


def kept(out, slot, work):
    """The lines of a slot, from its small file if it is there"""
    f = out / f"{slot}.csv"
    if not f.exists():
        half = f.with_suffix(".part")
        pd.DataFrame(work(), columns=COLUMNS).round(DIGITS).to_csv(half, index=False)
        half.rename(f)
    return pd.read_csv(f)


def measure(sample, raw, out):
    f, pins = slots(sample)
    q = []
    for r in f.itertuples():

        def work():
            fetch(raw, r.date, r.time, pins)  # noqa: B023
            return whales(*load(raw, r.date, r.time, pins))  # noqa: B023

        q.append(kept(out, name(r.date, r.time), work).assign(date=r.date, time=r.time))
        print(len(q), "of", len(f), "slots", flush=True)  # no lengths before the count
    f[["date", "time"]].assign(trains=[len(x) for x in q]).to_csv(HERE / f"{sample}-files.csv", index=False)  # every file, also those without a train
    pd.concat(q, ignore_index=True)[["date", "time", *COLUMNS]].to_csv(HERE / f"{sample}.csv", index=False)


def control(raw, out):
    """30 recordings of Blake Escarpment, each with a whale under 3.4 ms whose spacing is known and clear (T-1978), most with others too. Two of the four hydrophones, 0.6 m apart, go into three slots off Oregon without whales, so loud that Blake's own noise is as loud as Oregon's. Five minutes of each after its first one, or what there is"""
    import lander

    known = pd.read_csv(HERE.parent / "adeon" / "length-development.csv")
    small = known[(known.clear == 1) & (known.clicks >= 150) & (known.spacing < 3.4)]
    names = small.recording.drop_duplicates().sample(30, random_state=11).sort_values()
    pins = slots("spring")[1]
    band = signal.butter(4, [3000, 7400], "band", fs=FS, output="sos")
    level = lambda v: np.median(np.abs(signal.sosfilt(band, v[: 60 * FS])))  # noqa: E731
    q, rows = [], []
    for n, a in enumerate(names):
        date, time = QUIET[n % 3]

        def work():
            fetch(raw, date, time, pins)  # noqa: B023
            x, y = load(raw, date, time, pins)  # noqa: B023
            w = lander.load(f"adeon/audio/ble/adeon_ble_{a.split('.')[0].lower()}.1-2-3-4.16/audio/{a}.flac")[:2, 960000:5760000]  # noqa: B023
            w = np.stack([signal.resample_poly(v, 4, 1) for v in w]).astype("f4")
            m = min(len(x), len(y), w.shape[1])
            line, k = p.clock(p.hear(x)[3], x, y), np.arange(m)
            shift = 0 if line is None else np.polyval(line, 150) / 1000 * FS  # as the two recordings are shifted
            g = level(x) / level(w[0])
            return whales(x[:m] + g * w[0, :m], y[:m] + g * np.interp(k - shift, k, w[1, :m]).astype("f4"))

        d = kept(out, a, work)
        s = known.spacing[(known.recording == a) & (known.clear == 1)]
        d["known_ms"] = [s.iloc[(s - v).abs().argmin()] if v == v else np.nan for v in d.spacing_ms]
        q.append(d.assign(recording=a, noise=name(date, time)))
        rows.append((a, name(date, time), " ".join(f"{v:.3f}" for v in sorted(s)), len(d), d.spacing_ms.notna().sum(), (d.spacing_ms < 5).sum(), (d.spacing_ms >= 7).sum()))
        print(n + 1, "of", len(names), *rows[-1], flush=True)
    pd.concat(q, ignore_index=True)[["recording", "noise", *COLUMNS, "known_ms"]].to_csv(HERE / "control.csv", index=False)
    pd.DataFrame(rows, columns=["recording", "noise", "known_ms", "trains", "measured", "under_5_ms", "from_7_ms"]).to_csv(HERE / "control-recordings.csv", index=False)


if __name__ == "__main__":
    step, *a = sys.argv[1:]
    folders = [pathlib.Path(x) for x in a[step != "control" :]]
    for x in folders:
        x.mkdir(parents=True, exist_ok=True)
    if step == "fetch":
        f, pins = slots(a[0])
        with ThreadPoolExecutor(6) as pool:
            list(pool.map(lambda r: fetch(folders[0], r.date, r.time, pins), f.itertuples()))
        print(len(f), "slots are there")
    else:
        {"measure": lambda: measure(a[0], *folders), "control": lambda: control(*folders)}[step]()
