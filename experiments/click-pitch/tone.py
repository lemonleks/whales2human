"""The strongest tone of the low part of each click against the depth, as in figure 10 of Zimmer and others 2005, and what the landers add of their own. Looked at after the count, not in the plan

python3 tone.py tell                          the tones at each depth, from tones.csv.gz, seen-tones.csv.gz and seen-tones-8khz.csv.gz in this folder
python3 tone.py lander                        how much too loud the landers hear 1,600 to 1,700 Hz, from lander.csv, and the count without this band, from spectra.csv.gz
python3 tone.py read WORK K N [LIST] [thin]   every N-th recording of the list (recordings.csv or seen-recordings.csv): streams it, checks its MD5, writes WORK/LANDER-RECORDING.json. Can be started
                                              again. With thin: brought down to 8,000 samples a second before
python3 tone.py table WORK OUT.csv.gz [LIST]  a row for each half minute and way: how many clicks have their strongest tone in each step of 50 Hz from 300 to 3,000 Hz
python3 tone.py quiet OUT.csv [LANDER ...]    lander.csv from the sound: eight recordings of each lander, drawn from the forty with the fewest clicks in the open table of T-2986
"""

import csv
import functools
import json
import pathlib
import re
import sys
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd
from scipy import signal

import pitch as p

CLEAR = 8  # dB by which a click with its noise is louder than the noise between 300 and 3,000 Hz
STEPS = np.arange(300, 3001, 50)  # Hz
MIDDLE = STEPS[:-1] + 25
BELOW = (600, 1400)  # Hz, a low tone. Under it is the noise of ships, over it the landers add something of their own
DEPTHS = (0, 100, 200, 300, 400, 500, 600, 700, 868)  # m
HOLD = 520  # m, deeper the curves of Zimmer and others no longer hold, they write
FEW = 8  # tracks that a depth needs
OWN = ((1600, 1700), (1450, 1530), (1850, 1950))  # Hz, what the landers hear too loud, and what lies on both sides of it


def strongest(x, at):
    """Frequency of the strongest tone of each sound at these times, in Hz, and how clear the sound is in dB. The mean power of the three lower hydrophones in the window of pitch.py, less the
    middle spectrum of the noise 30 ms before, smoothed over 31 Hz"""
    before, after, opens, closes = (int(round(v * p.FS)) for v in p.WINDOW)
    w, b = np.r_[np.linspace(0, 1, opens), np.ones(before + after - opens - closes), np.linspace(1, 0, closes)], p.band(p.LOW)
    each = lambda at: np.mean([np.abs(np.fft.rfft(y[np.clip(np.round(at * p.FS).astype(int) - before, 0, len(y) - len(w) - 1)[:, None] + np.arange(len(w))] * w, p.N, axis=1)) ** 2 for y in x[1:]], 0)[:, b]
    S, Q = each(at), np.median(each(at - 0.03), 0)
    g = np.exp(-0.5 * (np.arange(-4, 5) * p.FS / p.N / 31) ** 2)
    P = np.apply_along_axis(np.convolve, 1, S - Q, g / g.sum(), "same")
    top = (P[:, 1:-1] >= P[:, :-2]) & (P[:, 1:-1] > P[:, 2:])
    return p.FREQ[b][1:-1][np.where(top, P[:, 1:-1], -np.inf).argmax(1)], 10 * np.log10(S.sum(1) / Q.sum())


def one(x, low, recorder, stamp):
    """For each track, half minute and way how many clear clicks have their strongest tone in each step"""
    cal = p.listen.array(recorder, stamp) | (p.lander.LOW_TRACK if low else {})
    d = p.lander.detect(x, **(p.lander.LOW_KHZ if low else {"sos": p.lander.SOS}))[0]
    whales, rows = p.lander.whales(d, cal, cal["depth"])[0] or [], []
    if not whales:
        return rows
    t = np.sort(p.lander.directions(d, cal, cal.get("snr", 11.8))[0][:, 0].astype(float))
    clean = lambda at: (np.searchsorted(t, at - 0.045) == np.searchsorted(t, at - 0.0015)) & (np.searchsorted(t, at + 0.0015) == np.searchsorted(t, at + 0.015))
    for number, q in enumerate(whales):
        at, k = q["t"].astype(float), q["paired"]
        late = at[k] + q["lag"][k]
        j = np.clip(np.searchsorted(t, late), 1, len(t) - 1)
        echo = np.where(np.abs(t[j - 1] - late) < np.abs(t[j] - late), t[j - 1], t[j])
        ok = (np.abs(echo - late) < 0.003) & (q["lag"][k] > p.LATE) & clean(echo)
        for way, times, of in (("straight", at[clean(at)], at[clean(at)]), ("by way of the surface", echo[ok], at[k][ok])):
            if len(times) >= p.ECHOES:
                hz, clear = strongest(x, times)
                for a in np.unique(of // p.WIDE * p.WIDE):
                    m = (of // p.WIDE * p.WIDE == a) & (clear >= CLEAR)
                    if m.any():
                        rows.append(dict(whale=number, second=int(a), way=way, n=np.histogram(hz[m], STEPS)[0].tolist()))
    return rows


def read(work, k, n, listed="recordings.csv", thin=""):
    work, q = p.outside(work), pd.read_csv(p.HERE / listed, dtype=str)
    todo = [(key, g) for key, g in q.groupby(["lander", "recording"], sort=False)][int(k) :: int(n)]
    for i, ((recorder, stamp), g) in enumerate(todo, 1):
        path = work / f"{recorder}-{stamp}.json"
        if not path.exists():
            x, low, _ = p.sound(list(zip(g.file, g.md5)))
            if thin:
                x, low = signal.resample_poly(signal.resample_poly(x, 1, 2, axis=1), 2, 1, axis=1).astype("f4"), True
            part = path.with_suffix(".part")
            part.write_text(json.dumps(one(x, low, recorder, stamp)))
            part.rename(path)
        if i % 20 == 0 or i == len(todo):
            print(i, "of", len(todo), flush=True)


def table(work, out, listed="recordings.csv"):
    names = pd.read_csv(p.HERE / listed, dtype=str)[["lander", "recording"]].drop_duplicates()
    rows = [
        dict(lander=r.lander, recording=r.recording, **{k: v for k, v in x.items() if k != "n"}, **{str(f): c for f, c in zip(STEPS, x["n"])}) for r in names.itertuples() for x in json.loads((pathlib.Path(work) / f"{r.lander}-{r.recording}.json").read_text())
    ]
    p.outside(pathlib.Path(out).parent)
    pd.DataFrame(rows).to_csv(out, index=False, compression=dict(method="gzip", mtime=0))
    print(len(names), "recordings,", len(rows), "half minutes and ways")


def zimmer(z):
    """The two curves of their figure 10, in Hz"""
    root = np.sqrt(1 + z / 10)  # of the pressure in atmospheres
    return 150 + 160 * root, 50 + 260 * root


def by_depth(tones, half, way):
    """For each depth its limits and a row for each track: the share of its clicks that have their strongest tone in each step, in %"""
    names = [str(f) for f in STEPS[:-1]]
    t = tones[tones.way == way].merge(p.placed(half)[[*p.KEY, "z", "visit"]], on=p.KEY, validate="one_to_one")
    t["bin"] = np.digitize(t.z, DEPTHS) - 1
    n = t.groupby([*p.TRACK, "visit", "bin"])[names].sum()
    n = n[n.sum(axis=1) >= p.STRAIGHT]
    share = n.div(n.sum(axis=1), axis=0).mul(100).groupby(level="bin")
    return [(DEPTHS[b], DEPTHS[b + 1], v.droplevel("bin")) for b, v in share if len(v) >= FEW]


def low_tone(share):
    """How many of the clicks have a low tone, in %, and where it lies in the mean, in Hz"""
    s, k = np.mean(share, 0), (MIDDLE > BELOW[0]) & (MIDDLE < BELOW[1])
    return np.array([s[k].sum(), (s[k] * MIDDLE[k]).sum() / (s[k].sum() or np.nan)])


def halves():
    for title, tones, half in (
        ("The recordings of the count, 2017 to 2018", "tones.csv.gz", "half-minutes.csv.gz"),
        ("The recordings with which the plan was made, 2018 to 2020", "seen-tones.csv.gz", "seen-half-minutes.csv.gz"),
        ("The same, brought down to 8,000 samples a second before, as the first ones are", "seen-tones-8khz.csv.gz", "seen-half-minutes-8khz.csv.gz"),
    ):
        q, h = (pd.read_csv(p.HERE / f, dtype=dict(recording=str)) for f in (tones, half))
        yield title, q, h[h.lander.isin((*p.NEW[:2], *p.SEEN))]


def tell():
    rng = np.random.default_rng(0)
    for title, q, h in halves():
        print(title)
        for way in p.WAYS:
            print(f"  {way}")
            depths = by_depth(q, h, way)
            for a, b, v in depths:
                share, visit = v.to_numpy(), v.index.get_level_values("visit").to_numpy()
                often, (many, hz) = MIDDLE[share.mean(0).argmax()], low_tone(share)
                rows = {k: np.flatnonzero(visit == k) for k in np.unique(visit)}
                many_, hz_ = np.percentile([low_tone(share[np.concatenate([rows[k] for k in rng.choice(list(rows), len(rows))])]) for _ in range(1000)], [2.5, 97.5], axis=0).T
                one, two = zimmer((a + b) / 2)
                print(
                    f"    {a} to {b} m, {len(share)} tracks: strongest tone most often near {often:,} Hz. Low in {many:.0f}% of the clicks ({many_[0]:.0f} to {many_[1]:.0f}), these near {hz:,.0f} Hz "
                    f"({hz_[0]:,.0f} to {hz_[1]:,.0f}). The curves of Zimmer and others: {one:,.0f} and {two:,.0f}" + (", past the depth to which they hold" if a >= HOLD else "")
                )
            at = {a: v for a, _, v in depths}
            if {0, 300} <= at.keys():
                both = at[0].index.intersection(at[300].index)
                low = [pd.Series([low_tone(x[None])[1] for x in at[a].loc[both].to_numpy()], both) for a in (0, 300)]
                d = (low[1] - low[0]).dropna()
                print(f"    {len(both)} tracks are in the first and in the fourth line. {len(d)} of them have low tones in both, higher in the fourth in {(d > 0).sum()}")


def noise(x):
    """The middle spectrum of the four hydrophones in dB at the tone of the landers, under it and over it"""
    F, S = signal.welch(x, p.FS, nperseg=2048, axis=1, average="median")
    return {f"h{h + 1}_{a}": round(10 * np.log10(S[h, (F >= a) & (F <= b)].mean()), 2) for a, b in OWN for h in range(4)}


@functools.cache
def begins(folder):
    """How the names of the recordings in a folder begin, up to the time"""
    with urllib.request.urlopen(p.API + urllib.parse.urlencode(dict(prefix=folder + "AMAR", maxResults=1, fields="items(name)")), timeout=60) as f:
        return re.match(r"(AMAR\d+\..*?)\d{8}T\d{6}Z", json.load(f)["items"][0]["name"][len(folder) :])[1]


def quiet(out, *landers):
    p.outside(pathlib.Path(out).parent)
    folders, rows = {r["recorder"]: r["folder"].split("|") for r in csv.DictReader((p.HERE.parent / "start-stop" / "inputs.csv").open())}, []
    with open(out, "x") as f:
        for r in landers or [r for r in folders if (p.MINUTES / "recordings" / f"{r}.csv.gz").exists()]:
            q = pd.read_csv(p.MINUTES / "recordings" / f"{r}.csv.gz", dtype=dict(recording=str))
            q = q[q.seconds >= 280].sort_values(["clicks", "recording"], kind="stable").head(40).set_index("recording").clicks
            for stamp in sorted(np.random.default_rng(0).choice(q.index.to_numpy(), 8, replace=False)):
                files = []
                for folder in folders[r]:
                    there = p.named(folder + begins(folder) + stamp)
                    files += [i for i in there if i["name"].endswith(".flac")] or [i for i in there if i["name"].endswith(".wav")]
                files = sorted((i["name"], i["md5Hash"]) for i in files)
                rows.append(dict(lander=r, recording=stamp, clicks=q[stamp], **noise(p.sound(files)[0]), files="|".join(f for f, _ in files), md5="|".join(m for _, m in files)))
            print(r, flush=True)
        pd.DataFrame(rows).to_csv(f, index=False)


def without(*cut):
    """The count with the lower edge taken from spectra.csv.gz, in which a band is left out. In sixths of an octave, so it is coarser than the edge of the plan"""
    s = pd.read_csv(p.HERE / "spectra.csv.gz", dtype=dict(recording=str))
    low, high = p.EDGES[:-1], p.EDGES[1:]
    k = (low > p.PART[0]) & ~np.any([(low > a - 1) & (high < b + 1) for a, b in cut], axis=0) if cut else low > p.PART[0]
    power = 10 ** (s[[f"{f:.0f}" for f in low[k]]].to_numpy() / 100) * (high - low)[k]
    whole = np.column_stack([np.zeros(len(s)), power.cumsum(1)]) / power.sum(1, keepdims=True)
    n = (whole[:, 1:] >= p.TENTH).argmax(1)
    at = (p.TENTH - whole[np.arange(len(s)), n]) / (whole[np.arange(len(s)), n + 1] - whole[np.arange(len(s)), n])
    s["coarse"] = low[k][n] * (high[k][n] / low[k][n]) ** at
    q = pd.read_csv(p.HERE / "half-minutes.csv.gz", dtype=dict(recording=str))
    q = q[q.lander.isin(p.NEW[:2])]
    for column, way in (("edge", "straight"), ("echo_edge", "their echoes")):
        q = q.drop(columns=column).merge(s.loc[s.way == way, [*p.KEY, "coarse"]].rename(columns=dict(coarse=column)), on=p.KEY, how="left")
    return {n: r for n, (r, _) in p.count(q)[1].items()}


def lander():
    q, r = pd.read_csv(p.HERE / "lander.csv"), pd.read_csv(p.MINUTES / "recorders.csv").set_index("recorder")
    tone, under, over = ([f"h{h}_{a}" for h in (1, 2, 3, 4)] for a, _ in OWN)
    more = pd.DataFrame(q[tone].to_numpy() - (q[under].to_numpy() + q[over].to_numpy()) / 2, columns=[1, 2, 3, 4]).groupby(q.lander).median()
    corner = r.corner[more.index].astype(int)
    print("How much louder the noise is from 1,600 to 1,700 Hz than in the mean of 1,450 to 1,530 and 1,850 to 1,950 Hz, in dB, middle of eight recordings. Hydrophone 1 is the upper one")
    for name, v in more.iterrows():
        print(f"  {name}, {r.place[name]}: " + ", ".join(f"hydrophone {h} {x:+.2f}{' (corner)' if h == corner[name] else ''}" for h, x in v.items()))
    print(f"All {len(more)} landers, the middle: " + ", ".join(f"hydrophone {h} {x:+.1f}" for h, x in more.median().items()))
    print(f"Loudest at the hydrophone in the corner of the three arms in {(more.idxmax(axis=1) == corner).sum()} of {len(more)}")
    print("The count of the plan with the lower edge from spectra.csv.gz, r straight, by way of the surface, and both ways together:")
    for title, cut in (("all of it", ()), ("without 1,512 to 1,697 Hz", ((1512, 1697),)), ("without 1,347 to 1,905 Hz", ((1347, 1905),))):
        print(f"  {title}: " + ", ".join(f"{x:+.2f}" for x in without(*cut).values()))


if __name__ == "__main__":
    {"read": read, "table": table, "tell": tell, "quiet": quiet, "lander": lander}[sys.argv[1]](*sys.argv[2:])
