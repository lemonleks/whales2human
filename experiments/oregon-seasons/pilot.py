"""Is a whale heard as well in autumn as in spring? Trains of clicks of 2024 laid into other files, before anything else is done with them

python3 pilot.py plants RAW2024          plants.csv: eight loud trains of the spring of 2024, from the files of T-1778, each of another day
python3 pilot.py lay RAW2024 RAW OUT [K N]   two trains at four levels, one at a time, into 24 files of each season in which the rule hears no whale before. OUT gets a small table for each file. The files are tried
                                             in the order of pilot2.csv and fetched. Run it again after a break. With K and N a worker takes the K-th of every N groups of season and hours
python3 pilot.py tell OUT                how many are found again, by season and level. How many files with whales were passed over stays in OUT until the count is done

RAW2024 holds DATE T TIME-105.mseed as ../oregon-lengths/whales.py fetches them, RAW the files of fetch.py. Needs obspy, numpy, scipy, pandas, numba
"""

import hashlib
import io
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy import ndimage, signal

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "oregon-pair"))
import pair as p  # noqa: E402

from fetch import known, outside, same, save  # noqa: E402

FS = p.FS
BEFORE, AFTER, EDGE = int(0.002 * FS), int(0.020 * FS), int(0.001 * FS)  # samples kept around a click
LONG, LEAST = 60, 20  # seconds and clicks of a train that is laid in
LEVELS = (50, 54, 58, 62)  # dB of a count: the loudest 0.27 ms of the median click at 3 to 8 kHz
WHOLE, DENSE = 290, 1500  # s, shorter files are not used; so many clicks in a file are many
LIST = "pilot2"  # winter.py takes another list and other pairs. The first pilot is pilot.csv, pilot-plants.csv and pilot.txt, see plan.md
PINGS = {  # s from one ping of the station to the next, by the days between two replacements. Found by period.py
    ("2016-07-22", "2017-08-10"): 2.1900,
    ("2017-08-10", "2018-06-25"): 2.1500,
    ("2021-08-23", "2023-08-15"): 1.8808,
    ("2023-08-29", "2024-08-15"): 1.4354,
}
GATE = True  # a pair of plan.md falls out below 0.8, winter.py has no such line
MEND, ONLY = False, ()  # winter.py, beside the verdict: the fault of early 2022 is mended (mend.py), and only these seasons are laid
PAIRS = (("2016 autumn", "2017 spring"), ("2021 autumn", "2022 spring"), ("2022 autumn", "2023 spring"))


def read(path):
    """Samples of a file as T-1778 reads them, and what is odd about it"""
    import obspy

    parts = list(obspy.read(io.BytesIO(path.read_bytes())))
    x = np.concatenate([q.data for q in parts]).astype("f4")  # in the order of the file, as there
    gaps = [b.stats.starttime - a.stats.endtime - 1 / FS for a, b in zip(parts, parts[1:])]
    odd = dict(rate=parts[0].stats.sampling_rate, seconds=round(len(x) / FS, 2), gaps=sum(g > 0.02 for g in gaps), gap_s=round(sum(g for g in gaps if g > 0.02), 2), back=sum(g < -0.02 for g in gaps), clipped=int((np.abs(x) >= 0.999 * 2**23).sum()))
    if MEND:
        from mend import mend

        x, odd["mended"], odd["far_left"] = mend(x)
    return even(x - np.median(x)), odd


def even(x):
    """A length for which the Fourier transform is fast. A file within 10 ms of 300 s is cut or filled with silence to 300 s, any other one loses less than a second at its end"""
    n = 300 * FS
    if abs(len(x) - n) < 0.01 * FS:
        return np.pad(x, (0, max(n - len(x), 0)))[:n]
    n, left = len(x) + 1, 0
    while left != 1:
        n, left = n - 1, n - 1
        for f in (2, 3, 5, 7, 11):
            while left % f == 0:
                left //= f
    return x[:n]


def loud(w):
    """Level of each cut-out click at 3 to 8 kHz, dB of a count"""
    f = np.fft.rfftfreq(w.shape[-1], 1 / FS)
    z = np.zeros((*w.shape[:-1], w.shape[-1]), "c8")
    z[..., : len(f)] = np.fft.rfft(w * np.hanning(w.shape[-1]) ** 0.1) * 2 * ((f >= 3000) & (f <= 8000))
    e = np.abs(np.fft.ifft(z))
    return 20 * np.log10(np.apply_along_axis(lambda v: np.convolve(v, np.ones(17) / 17, "same").max(), -1, e) + 1e-9)


def floor(x):
    """Median level of the first minute, in the same measure"""
    n = 60 * FS // 4096 * 4096
    w = np.fft.rfft(x[:n].reshape(-1, 4096) * np.hanning(4096))
    f = np.fft.rfftfreq(4096, 1 / FS)
    z = np.zeros((len(w), 4096), "c8")
    z[:, : len(f)] = w * 2 * ((f >= 3000) & (f <= 8000))
    e = np.abs(np.fft.ifft(z))[:, 1024:3072] / np.hanning(4096)[1024:3072]
    return 20 * np.log10(np.median(e))


def analytic(x, *bands, edge=300.0):
    """analytic() of pair.py for several bands, with one Fourier transform and one spectrum for all of them. The same numbers in two thirds of the time"""
    f = np.fft.rfftfreq(len(x), 1 / FS)
    at, power = signal.welch(x, FS, nperseg=2048, average="median")
    level = np.sqrt(np.interp(f, at, ndimage.median_filter(power, 5)) + 1e-12)
    whole = np.fft.rfft(x)
    for lo, hi in bands:
        keep = np.clip((f - lo + edge) / edge, 0, 1) * np.clip((hi + edge - f) / edge, 0, 1) / level
        full = np.zeros(len(x), "c8")
        full[: len(f)] = whole * keep * 2
        yield np.fft.ifft(full).astype("c8")


def ping(date):
    """The period of the station's pings on a day"""
    return next(v for (a, b), v in PINGS.items() if a <= date <= b)


def hear(x, about):
    """hear() of ../oregon-pair/pair.py with one change. There a ping of the station is looked for every 1.42 to 1.46 s, which fits its years 2023 and 2024. Here it is looked for within 1 ms of the period
    that the station had between these two replacements. Click times and levels, the ping that was found, and how many clicks went with the pings and how many for a strict period of their own"""
    seconds, periods = len(x) / FS, np.arange(about - 0.001, about + 0.001, 8e-6)

    def beat(t):
        if len(t) < 20:
            return 0.0, 0.0, 0.0
        n, period, phase = p.fold(t, periods, 0.002)
        return n * period / seconds, period, phase

    ultra, a = analytic(x, (26500.0, 30500.0), p.BAND)
    high = p.peaks(ultra, 5.0, 1500)[0] / FS
    i, level = p.peaks(a, p.LOUD, p.MOST)
    t, keep, first = i / FS, np.ones(len(i), bool), None
    for _ in range(4):
        s, period, phase = beat(high)
        if s < 0.35:
            break
        first = first or (period, phase, s)
        high = high[np.abs(p.off(high, period, phase)) >= 0.004]
        keep &= np.abs(p.off(t, period, phase) - 0.003) >= 0.010
    pings = int((~keep).sum())
    for _ in range(4):
        s, period, phase = beat(t[keep])
        if s < 0.25:
            break
        keep &= np.abs(p.off(t, period, phase)) >= 0.004
    return t[keep], level[keep], first, (pings, int((~keep).sum()) - pings)


def trains(x, about):
    """The trains of T-1778 on one hydrophone, best first: click times and "whale", or why it is none; whether the station knocks; and what was heard: clicks, clicks dropped, the ping and in how many cycles it was"""
    t, level, first, dropped = hear(x, about)
    spec = p.spectra(x, t)
    t, level = t.astype("f4").astype(float), level.astype("f4").astype(float)
    out = [(t[k], "after five better ones" if n >= 5 else "weak" if s < p.ONE else "whale" if p.whale(t[k], spec[k]) else "unlike a whale") for n, (s, k) in enumerate(p.chains(t, level, price=8.0, most=8))]
    heard, knocks = p.lone(t, level, spec, len(x) / FS)
    assert heard == any(why == "whale" for _, why in out)
    return out, int(knocks), dict(clicks=len(t), with_pings=dropped[0], strict=dropped[1], ping_s=round(first[0], 4) if first else np.nan, ping_in=round(first[2], 2) if first else np.nan)


def cut(x, t):
    k = (t * FS).astype(int)
    k = k[(k > BEFORE) & (k < len(x) - AFTER)]
    fade = np.ones(BEFORE + AFTER, "f4")
    fade[:EDGE] = np.sin(np.linspace(0, np.pi / 2, EDGE)) ** 2
    fade[-EDGE:] = fade[:EDGE][::-1]
    return x[k[:, None] + np.arange(-BEFORE, AFTER)] * fade, k


def plants(raw):
    rows = []
    for path in sorted(raw.glob("2024-0[456]-*-105.mseed")):
        x, _ = read(path)
        for t in (t for t, why in trains(x, ping(path.name[:10]))[0] if why == "whale"):
            t = t[t < t[0] + LONG]
            if len(t) < LEAST:
                continue
            w, k = cut(x, t)
            rows.append((path.name[:10], path.name[11:13] + ":" + path.name[13:15], len(k), round(k[-1] / FS - k[0] / FS, 1), round(np.median(loud(w)) - floor(x), 1), " ".join(str(v) for v in k)))
        print(path.name, len(rows), flush=True)
    q = pd.DataFrame(rows, columns=["date", "time", "clicks", "seconds", "over_noise_db", "samples"]).sort_values("over_noise_db", ascending=False).drop_duplicates("date")
    save(q.head(8), "plants.csv")
    print(q.drop(columns="samples").head(20).to_string())


def sources(raw):
    """The eight trains as cut-out clicks at a median level of 0 dB, and their samples from the first one on"""
    out, pins = [], pd.read_csv(HERE.parent / "oregon-pair" / "inputs.csv").query("hydrophone == 105").set_index(["date", "time"]).sha256
    for r in pd.read_csv(HERE / "plants.csv").itertuples():
        x, _ = read(same(raw / f"{r.date}T{r.time.replace(':', '')}-105.mseed", pins[r.date, r.time]))
        k = np.array(r.samples.split(), int)
        w, at = cut(x, (k + 0.5) / FS)
        assert (at == k).all()
        out.append((w / 10 ** (np.median(loud(w)) / 20), k - k[0]))
    return out


def laid(x, clicks, at, start, level):
    y = x.copy()
    for w, k in zip(clicks * 10 ** (level / 20), at + start):
        y[k - BEFORE : k + AFTER] += w
    return y


def answer(x, about, laid=None):
    """What the rule says of a file: 1 if it hears a whale and the station does not knock. And is one of its whales the train that was laid in? It is if ten of its clicks or more, and 70% of them,
    lie in the pieces that were laid in, from 2 ms before a click to 20 ms after it"""
    out, knocks, about_it = trains(x, about)
    whales = [t for t, why in out if why == "whale"]
    ours = 0
    if laid is not None:
        inside = [((t[:, None] >= laid - BEFORE / FS) & (t[:, None] < laid + AFTER / FS)).any(1) for t in whales]
        ours = int(any(m.sum() >= 10 and m.mean() >= 0.7 for m in inside) and not knocks)
    return int(bool(whales) and not knocks), ours, knocks, about_it


def planned():
    """The order in which files are tried, and what has to be laid in: two trains at four levels into each of 24 files of a season, the same ones into the i-th file of every season.
    Even i are files that begin from 03:00 to 12:59 UTC, odd ones begin at other hours"""
    return pd.read_csv(HERE / f"{LIST}.csv"), sorted((s, i, (i + 3 * j) % 8, level) for pair in PAIRS for s in pair for i in range(24) for j in range(2) for level in LEVELS)


def lay(raw24, raw, out, k=0, n=1, refused=lambda file, odd: odd["seconds"] < WHOLE):
    raw, out = outside(raw), outside(out)
    out.mkdir(parents=True, exist_ok=True)
    source = sources(raw24)
    for m, ((season, hours), g) in enumerate(planned()[0].groupby(["season", "hours"])):
        if m % int(n) != int(k) or (ONLY and season not in ONLY):
            continue
        done = 0
        for r in g.sort_values("rank").itertuples():
            if done == 12:
                break
            path = out / f"{season} {hours} {r.rank:02d}.csv"
            if not path.exists():
                file = known(HERE / f"{LIST}.csv", raw, r)
                x, odd = read(file)
                yes, _, knocks, about = answer(x, ping(r.date))
                odd |= dict(noise_db=round(float(p.noise(x)), 1), floor_db=round(float(floor(x)), 1), knocks=knocks) | about
                row = dict(season=season, hours=hours, rank=r.rank, date=r.date, time=r.time, file=r.file, bytes=file.stat().st_size, sha256=hashlib.sha256(file.read_bytes()).hexdigest())
                if refused(file, odd) or yes:
                    rows = [row | dict(passed="a whale" if yes else "short") | odd]
                else:
                    rows, i = [], 2 * done + (hours == "others")
                    for j in range(2):
                        w, at = source[(i + 3 * j) % 8]
                        start = int(np.random.default_rng([i, j]).uniform(1, WHOLE - 1 - at[-1] / FS) * FS)  # the same in every season
                        for level in LEVELS:
                            now, ours, _, _ = answer(laid(x, w, at, start, level), ping(r.date), (at + start) / FS)
                            rows.append(row | dict(passed="no", i=i, plant=(i + 3 * j) % 8, level=level, found=ours, turned=now) | odd)
                pd.DataFrame(rows).to_csv(path.with_suffix(".part"), index=False)
                path.with_suffix(".part").rename(path)
            done += pd.read_csv(path).passed[0] == "no"
        print(season, hours, done, "files", flush=True)


def laid_in(q=None):
    """The table of this pilot, that of this folder or a new one. Stops if a train is missing, stands there twice or has no answer"""
    q = pd.read_csv(HERE / f"{LIST}-plants.csv") if q is None else q
    assert sorted(zip(q.season, q.i, q.plant, q.level)) == planned()[1], "not every train is there once"
    assert q.found.isin([0, 1]).all() and (q.seconds >= WHOLE).all() and (q.groupby(["season", "i"]).file.nunique() == 1).all()
    return q


def usable(pairs, show=print, new=None):
    """The pairs of seasons that pass: half of the loudest trains found or more in each, and in the first season 0.8 times as many of all trains found as in the second or more"""
    q, out = laid_in(new), []
    top, every = q[q.level == max(LEVELS)].groupby("season").found.mean(), q.groupby("season").found.agg(["sum", "size"])
    for a, b in pairs:
        x, y = (int(every["sum"][s]) for s in (a, b))
        ok = top[a] >= 0.5 and top[b] >= 0.5 and 5 * x >= 4 * y
        show(f"{a}: {x} of {every['size'][a]} trains found. {b}: {y} of {every['size'][b]}. Of the loudest {top[a]:.0%} and {top[b]:.0%}. {'passes' if ok else 'DOES NOT PASS'}")
        out += [(a, b)] if ok else []
    return out


def handicap(low, high):
    """How much worse does the station hear in the first season of a pair? The smallest share, first over second, of the trains found: all together, and at each level at which the second finds half or more.
    At most 1. low and high: found, a row for each file and a column for each level"""
    if min(len(low), len(high)) < 22 or min(low[:, -1].mean(), high[:, -1].mean()) < 0.5:
        return np.nan
    x, y = low.mean(0), high.mean(0)
    return min([1, x.mean() / y.mean()] + [a / b for a, b in zip(x, y) if b >= 0.5])


def ears(show=print, new=None):
    """The shares of the second season of a pair are taken times this, as if they had been heard with the ears of the first"""
    q, out = laid_in(new), {}
    for a, b in PAIRS:
        x, y = (q[q.season == s].pivot_table(index="i", columns="level", values="found") for s in (a, b))
        out[b] = handicap(x.to_numpy(), y.to_numpy())
        show(f"{a} and {b}: percent of the trains found at {', '.join(map(str, x.columns))} dB {(100 * x.mean()).round().astype(int).tolist()} and {(100 * y.mean()).round().astype(int).tolist()}. The shares of {b} are taken times {out[b]:.2f}")
    return out


def tell(out, name=None):
    """Writes the table of the trains, and that of all files that were tried, which tells where whales were heard and stays in OUT until the count is done"""
    q = pd.concat([pd.read_csv(f) for f in sorted(out.glob("*.csv"))], ignore_index=True).sort_values(["season", "hours", "rank"])
    tried, order = q.drop_duplicates("file"), planned()[0]
    for k, g in tried.groupby(["season", "hours"]):  # nothing skipped, and stopped at the twelfth
        o = order[(order.season == k[0]) & (order.hours == k[1])].sort_values("rank")
        assert g.file.tolist() == o.file.tolist()[: len(g)], f"{k}: not in the order of the list"
        if (g.passed == "no").sum() < 12:
            raise SystemExit(f"{k}: the list ran out before twelve files without a whale. The rule stays open")
    tried.drop(columns=["i", "plant", "level", "found", "turned"]).to_csv(out / "tried.txt", index=False)
    q = q[q.passed == "no"].astype({"i": int, "plant": int, "level": int, "found": int, "turned": int}).sort_values(["season", "i", "plant", "level"])
    save(q.drop(columns=["passed", "rank", "bytes", "sha256"]), name or f"{LIST}-plants.csv")
    f = laid_in(q).drop_duplicates(["season", "i"])
    print(
        f.groupby("season")
        .agg(
            files=("file", "size"),
            days=("date", "nunique"),
            gaps=("gaps", "sum"),
            noise=("noise_db", "median"),
            floor=("floor_db", "median"),
            clicks=("clicks", "median"),
            dense=("clicks", lambda v: (v >= DENSE).sum()),
            knocks=("knocks", "sum"),
            ping=("ping_s", "median"),
            without_ping=("ping_s", lambda v: v.isna().sum()),
            dropped_strict=("strict", "sum"),
        )
        .to_string()
    )
    print("percent of the trains found, by level:")
    print((100 * q.pivot_table(index="season", columns="level", values="found")).round(0).assign(all=(100 * q.groupby("season").found.mean()).round(1), file_turned=(100 * q.groupby("season").turned.mean()).round(1)).to_string())
    for name, k in (("knocking files", q.knocks == 1), (f"files with {DENSE:,} clicks or more", q.clicks >= DENSE), ("the others", (q.knocks == 0) & (q.clicks < DENSE))):
        print(f"in {name}:", ", ".join(f"{s} {int(g.found.sum())} of {len(g)}" for s, g in q[k].groupby("season")))
    if GATE:
        usable(PAIRS, new=q)
    ears(new=q)


if __name__ == "__main__":
    {"plants": plants, "lay": lay, "tell": tell}[sys.argv[1]](*[pathlib.Path(a) for a in sys.argv[2:5]], *sys.argv[5:])
