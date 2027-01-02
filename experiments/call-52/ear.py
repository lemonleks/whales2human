"""An ear for the calls of the 52-hertz whale, which come in sequences: a tone that falls by 1.2 Hz in 6.14 s, 8.93 s of silence, and so some twelve times (Stafford and others 2007, section III.D)

python3 ear.py lot FIRST LAST N SEED                           N days by lot
python3 ear.py calibrate NET STA CHA SEED N FILE DAY [DAY ...] lays made sequences, NOAA PMEL's recording of this whale and sounds that are no such whale into the first N of these days that
                                                               have 20 hours of sound. How many are found, and GO or STOP by the rules of plan.md
python3 ear.py listen NET STA CHA FIRST LAST OUT [WORKERS]     each day from FIRST to LAST, one file a day in OUT. Stopped and started again it goes on with the missing days
python3 ear.py table OUT FOLDER FIRST LAST                     FOLDER/days.csv and FOLDER/finds.csv from these files
python3 ear.py tell FOLDER                                     the days, the hours and the bouts

A find is a place where eight calls in a row stand out, in three steps:
score    the middle one of the eight places of a call, in dB over the noise beside them, less the middle one of the eight silences between them, is LEAST or more. Any pitch from 44 to 58 Hz, one call
         every 13.5 to 17 s. In each band of 2 Hz only the strongest place within 150 s is taken
calls    what sounds there is measured, call by call (see FORM): six or more calls of the right length. The middle length, silence and fall are those of this whale, with room on both sides. The pitch is
         that of the place. And where a longer call with the same fall would be, 7 s before and after, it is quieter: so a piece of a blue whale's call does not pass
bout     finds less than half an hour apart are one, on the clock and not by the day. Its strongest find stands for it

Needs numpy, scipy and obspy. The sound is read from EarthScope into memory and not kept.
"""

import csv
import io
import json
import pathlib
import sys
import time
import urllib.error
import urllib.request
import wave
from multiprocessing import Pool

import numpy as np
from scipy.ndimage import maximum_filter, median_filter

CALL, SILENCE, FALL = 6.14, 8.93, 1.2  # s, s, Hz
CALLS = 8  # calls in a row that are asked for. The whale's own sequences have 11.8 on average
LONG, HOP, PAD = 6.0, 0.5, 8  # s: the window, its step, and the length to which it is filled up, so that a pitch is known to 1/8 Hz
LOW, HIGH, BAND = 44, 58, 2  # Hz
RHYTHM = range(27, 35)  # half seconds from call to call
BELOW, ABOVE = 4.5, 2  # Hz
AHEAD = 14, 5  # half seconds and quarter hertz: where a longer call with the same fall would be before this one and after it
LEAST, KEPT = 9.5, 8.5  # dB: a find, and what is written down beside the finds to show what a lower bar would give
FORM = dict(calls=(6, 99), length=(4.5, 10), silence=(4.5, 14), fall=(0.3, 1.8), off=(0, 0.75), alone=(4, 99))  # number, s, s, Hz
LEVELS = (6, 9, 12, 15, 20, 25)  # dB over the noise in 1 Hz, for the calibration
OVER = 300  # s of the next day that are read too, so that no sequence is cut at midnight
BOUT = 1800  # s
EXAMPLE = "https://www.pmel.noaa.gov/acoustics/whales/sounds/whalewav/ak52_10x.wav"  # ten times as fast
URL = "https://service.earthscope.org/fdsnws/dataselect/1/query?net={}&sta={}&cha={}&start={}&end={}"


def fetch(url, tries=(0, 5, 20, 60, 300)):
    for i, wait in enumerate(tries):
        time.sleep(wait)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=300) as r:
                return r.read()  # empty if the archive has nothing (204)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return b""
            if i == len(tries) - 1:
                raise
        except OSError:
            if i == len(tries) - 1:
                raise


def pieces(net, sta, cha, day, begin=0, end=86400):
    """The unbroken pieces of the sound from begin to end, in seconds after the midnight of this day: seconds after midnight, samples a second, sound. Where two versions of the sound disagree there is a gap"""
    import obspy

    day = obspy.UTCDateTime(day)
    a, b = day + begin, day + end - 1e-6  # the sample at the end itself belongs to what comes next
    raw = fetch(URL.format(net, sta, cha, a.strftime("%Y-%m-%dT%H:%M:%S.%f"), b.strftime("%Y-%m-%dT%H:%M:%S.%f")))
    if not raw:
        return []
    st = obspy.read(io.BytesIO(raw))
    st.trim(a, b, nearest_sample=False)
    for t in list(st):  # some records give the rate as 200.00003 or, where samples are missing, as 199.9954
        if abs(t.stats.sampling_rate - round(t.stats.sampling_rate)) > 0.1:
            st.remove(t)
        t.stats.sampling_rate = round(t.stats.sampling_rate)
    st.merge(method=0)
    return [(float(t.stats.starttime - day), float(t.stats.sampling_rate), t.data.astype(np.float32)) for t in st.split()]


def span(calls=CALLS):
    """Half seconds that a sequence of the slowest rhythm needs"""
    p = RHYTHM[-1]
    return p * (calls - 1) + p // 2 + 2


def levels(x, fs, fall=FALL):
    """For each pitch and half second: a call that begins there, in dB over the pitches beside it, and over the same pitch in the ten minutes round it"""
    n, size = round(LONG * fs), round(PAD * fs)
    t = np.arange(n) / fs - LONG / 2
    w = (np.hanning(n) * np.exp(1j * np.pi * fall / CALL * t * t)).astype(np.complex64)  # a tone that falls like the call becomes level
    frames = np.lib.stride_tricks.sliding_window_view(x, n)[:: round(HOP * fs)]
    f = np.fft.fftfreq(size, 1 / fs)
    k = np.flatnonzero((f >= LOW - 8) & (f <= HIGH + 8))
    k = k[np.argsort(f[k])]
    f = f[k]
    power = np.concatenate([np.abs(np.fft.fft(frames[i : i + 2048] * w, size, axis=1)[:, k]) ** 2 for i in range(0, len(frames), 2048)]).T.astype(np.float64) + 1e-20
    c = np.cumsum(np.pad(power, ((1, 0), (0, 0))), axis=0)
    i, near, far = np.arange(len(f)), int(1.5 * PAD), 4 * PAD

    def total(a, b):
        u, v = np.clip(i + a, 0, len(f)), np.clip(i + b, 0, len(f))
        return c[v] - c[u], v - u

    (below, m), (above, q) = total(-far, -near), total(near, far + 1)
    db = (10 * np.log10(power / np.maximum((below + above) / (m + q)[:, None], 1e-20))).astype(np.float32)
    for part in np.array_split(np.arange(db.shape[1]), max(1, round(db.shape[1] * HOP / 600))):
        db[:, part] -= np.median(db[:, part], axis=1, keepdims=True)
    ok = (f >= LOW - 2) & (f <= HIGH + 2)
    return f[ok][::2], maximum_filter(db, (5, 5))[ok][::2]  # a call may stand 1/4 Hz and 1 s beside its place


def middle(v):
    """The middle one of eight arrays, as np.median gives it, by a sorting network"""
    v = list(v)
    for i, j in [(0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (1, 2), (5, 6), (0, 4), (1, 5), (2, 6), (3, 7), (2, 4), (3, 5), (1, 2), (3, 4), (5, 6)]:
        v[i], v[j] = np.minimum(v[i], v[j]), np.maximum(v[i], v[j])
    return (v[3] + v[4]) / np.float32(2)


def scores(db, step=16384):
    """For each pitch and half second the best sequence that begins there: its score and its rhythm in half seconds"""
    best, every = np.full(db.shape, -99, np.float32), np.zeros(db.shape, np.int8)
    for p in RHYTHM:
        n = db.shape[1] - (p * (CALLS - 1) + p // 2 + 1)
        for r in range(db.shape[0] if n > 0 else 0):
            for a in range(0, n, step):
                b, off = min(n, a + step), p // 2 + 1
                s = middle(db[r, j * p + a : j * p + b] for j in range(CALLS)) - middle(db[r, j * p + off + a : j * p + off + b] for j in range(CALLS))
                better = s > best[r, a:b]
                best[r, a:b][better], every[r, a:b][better] = s[better], p
    return best, every


def apart(score, bar, most=None):
    """Places over the bar, the strongest first, none within 150 s of a stronger one"""
    out = []
    at = np.flatnonzero(score >= bar) if bar is not None else np.arange(len(score))
    for i in at[np.argsort(-score[at])]:
        if most and len(out) >= most:
            break
        if all(abs(i - j) > 150 / HOP for j in out):
            out.append(int(i))
    return out


def form(x, fs, s, hz, every):
    """The calls of a place one by one: when the band from 4.5 Hz below the pitch to 2 Hz above it is loud, and where its loudest pitch goes meanwhile"""
    a = max(0, int((s - 15) * fs))
    y = x[a : int((s + every * (CALLS + 1) + 10) * fs)].astype(float)
    n, step = int(2 * fs), int(fs / 4)
    frames = np.lib.stride_tricks.sliding_window_view(y, n)[::step] * np.hanning(n)
    f = np.fft.rfftfreq(int(PAD * fs), 1 / fs)
    k = (f >= hz - BELOW) & (f <= hz + ABOVE)
    f, power = f[k], np.abs(np.fft.rfft(frames, int(PAD * fs), axis=1)[:, k]) ** 2
    power /= np.percentile(power, 30, axis=0)  # a steady line is no longer there, and each pitch has the noise of its own
    power = np.array([np.convolve(c, np.ones(5) / 5, "same") for c in power.T]).T
    loud, at = 10 * np.log10(power.max(1)), f[power.argmax(1)]
    low, high = np.percentile(loud, (15, 85))
    on = median_filter((loud > (low + high) / 2).astype(int), 7)
    e = np.flatnonzero(np.diff(np.r_[0, on, 0]))
    b, z = e[::2], e[1::2]
    ok = (z - b) >= 6
    b, z = b[ok], z[ok]
    if len(b) < 2:
        return dict(calls=len(b), length=0.0, silence=0.0, fall=0.0, off=9.0)
    length, silence = (z - b) / 4, (b[1:] - z[:-1]) / 4
    fall = [np.median(at[i : i + max(2, (j - i) // 3)]) - np.median(at[j - max(2, (j - i) // 3) : j]) for i, j in zip(b, z)]
    off = abs(np.median([np.median(at[i:j]) for i, j in zip(b, z)]) - hz)
    fits = (length >= FORM["length"][0]) & (length <= FORM["length"][1])
    return dict(calls=int(fits.sum()), length=float(np.median(length)), silence=float(np.median(silence)), fall=float(np.median(fall)), off=float(off))


def cut(v, n):
    """Cut and not rounded, so that 9.496 is no 9.5"""
    return float(np.floor(float(v) * n) / n)


def finds(x, fs, fall=FALL, most=3):
    """In each band of 2 Hz the places over KEPT, each with the form of its calls. And the strongest scores of all"""
    if len(x) < (span() * HOP + LONG + 1) * fs:
        return [], []
    f, db = levels(x, fs, fall)
    best, every = scores(db)
    out = []
    for low in range(LOW, HIGH, BAND):
        rows = np.flatnonzero((f >= low) & (f < low + BAND) | (f == HIGH) & (low + BAND == HIGH))
        top = best[rows].max(0)
        for i in apart(top, KEPT):
            r = rows[best[rows, i].argmax()]
            p = int(every[r, i]) * HOP
            at, up = i + np.arange(CALLS) * int(every[r, i]), AHEAD[1] if fall > 0 else -AHEAD[1]
            beside = np.maximum(db[r + up, np.maximum(at - AHEAD[0], 0)], db[r - up, np.minimum(at + AHEAD[0], db.shape[1] - 1)])
            row = dict(s=i * HOP, db=cut(best[r, i], 100), hz=float(f[r]), every=p, alone=cut(np.median(db[r, at] - beside), 10000), **form(x, fs, i * HOP, f[r], p))
            out.append(row if fall > 0 else dict(row, fall=-row["fall"]))  # of calls that rise: by how much they rise
    best, f = best[(f >= LOW) & (f <= HIGH)], f[(f >= LOW) & (f <= HIGH)]
    top = best.max(0)
    return out, [(i * HOP, round(float(top[i]), 2), float(f[best[:, i].argmax()])) for i in apart(top, None, most)]


def good(r):
    return r["db"] >= LEAST and all(a <= r[k] <= b for k, (a, b) in FORM.items())


# ---- calibration


def tone(fs, a, b, d):
    """From a to b Hz in d seconds, loudness 1, soft ends"""
    t = np.arange(int(d * fs)) / fs
    return np.sin(2 * np.pi * (a * t + (b - a) / d * t * t / 2) + np.random.default_rng(int(a * 1000 + d * 977)).uniform(0, 2 * np.pi)) * np.minimum(1, np.minimum(t, d - t) / 0.3 + 0.05)


def train(fs, starts, sounds):
    out = np.zeros(int((max(s + len(y) / fs for s, y in zip(starts, sounds)) + 1) * fs))
    for s, y in zip(starts, sounds):
        out[int(s * fs) : int(s * fs) + len(y)] += y
    return out


def made(rng, fs, pitch, n=None, fall=FALL):
    """A sequence by the measured numbers: each call, each silence and the number of calls are drawn"""
    n = n or max(4, round(rng.normal(11.8, 2.7)))
    at, starts, sounds = 0.0, [], []
    for _ in range(n):
        d, a, b = max(4, rng.normal(CALL, 0.91)), pitch + fall / 2 + rng.normal(0, 0.2), pitch - fall / 2 + rng.normal(0, 0.2)
        starts.append(at)
        sounds.append(tone(fs, a, b, d))
        at += d + max(5, rng.normal(SILENCE, 1.47))
    return train(fs, starts, sounds)


def others(rng, fs, pitch):
    """Sounds that are no such whale, and could be taken for one"""
    b = lambda top: tone(fs, top, top - 4, 20)
    t = np.arange(int(240 * fs)) / fs
    return {
        "one blue whale, a call of 20 s every 48 s": train(fs, 48 * np.arange(5), [b(pitch)] * 5),
        "two blue whales, every 24 s": train(fs, 24 * np.arange(9), [b(pitch)] * 9),
        "two blue whales, 16 and 32 s apart": train(fs, np.sort(np.r_[48 * np.arange(5), 16 + 48 * np.arange(5)]), [b(pitch)] * 10),
        "three blue whales in turn, every 16 s": train(fs, 16 * np.arange(12), [b(pitch)] * 12),
        "level tones of 20 s, every 30 s": train(fs, 30 * np.arange(8), [tone(fs, pitch, pitch, 20)] * 8),
        "the rhythm of the whale, calls that rise": made(rng, fs, pitch, 12, -FALL),
        "the rhythm of the whale, level calls": made(rng, fs, pitch, 12, 0),
        "five calls only": made(rng, fs, pitch, 5),
        "pulses of 1 s, every 15 s": train(fs, 15 * np.arange(12), [tone(fs, pitch, pitch, 1)] * 12),
        "falling tones of 2 s over 6 Hz, every 15 s": train(fs, 15 * np.arange(12), [tone(fs, pitch + 3, pitch - 3, 2)] * 12),
        "a line that swells every 15 s": np.sin(2 * np.pi * pitch * t) * (1 + np.sin(2 * np.pi * t / 15)) / 2,
        "a steady line": np.sin(2 * np.pi * pitch * t),
    }


def example(fs):
    """PMEL's recording at the true speed, loudness 1 in its first call"""
    from scipy.signal import resample_poly

    with wave.open(io.BytesIO(fetch(EXAMPLE))) as w:
        rate = w.getframerate() // 10
        x = np.frombuffer(w.readframes(w.getnframes()), {1: np.uint8, 2: np.int16}[w.getsampwidth()]).astype(float)
    x = resample_poly(x - x.mean(), int(fs), rate)
    return (x / np.sqrt(2 * np.mean(x[int(14 * fs) : int(20 * fs)] ** 2)))[: int(150 * fs)]


def density(x, fs, pitch):
    """Power of the noise in 1 Hz round this pitch"""
    w = np.hanning(len(x))
    p, f = np.abs(np.fft.rfft(x * w)) ** 2, np.fft.rfftfreq(len(x), 1 / fs)
    return 2 * np.median(p[np.abs(f - pitch) < 3]) / np.log(2) / (fs * np.sum(w**2))


def lot(first, last, n, seed):
    days = np.arange(np.datetime64(first), np.datetime64(last) + 1).astype(str)
    print(*np.random.default_rng(int(seed)).choice(days, int(n), replace=False))


def calibrate(net, sta, cha, seed, need, file, *days, tries=60):
    rng, sound, lines, used, rows = np.random.default_rng(int(seed)), [], [], [], []

    def say(text):
        lines.append(text)
        print(text, flush=True)

    for d in days:
        if len(used) == int(need):
            break
        got = pieces(net, sta, cha, d)
        hours = sum(len(x) / fs for _, fs, x in got) / 3600
        if hours < 20:
            say(f"{d} {hours:.1f} h: not used")
            continue
        here, top = [], []
        for a, fs, x in got:
            q, t = finds(x, fs)
            here += [dict(r, day=d, kind="falls", s=r["s"] + a) for r in q]
            top += t
        rows += here
        top = ", ".join(f"{v:.1f} at {hz:.1f} Hz" for _, v, hz in sorted(top, key=lambda q: -q[1])[:3])
        say(f"{d} {hours:.1f} h as it is: highest scores {top}. Places over {LEAST} dB: {sum(r['db'] >= LEAST for r in here)}, bouts: {len(bouts(here))}")
        sound += [(fs, x) for _, fs, x in got if len(x) > 3600 * fs]
        used.append(d)
    own = bouts(rows)
    say(f"{len(used)} days used. Bouts of their own: {len(own)}")
    for b in own:
        say("   " + told(b))
    if len(used) < int(need) or not sound:
        say(f"\nSTOP: only {len(used)} days with 20 hours of sound")
        return pathlib.Path(file).write_text("\n".join(lines) + "\n")
    say(f"\nLaid into these days, {tries} times each. Level: the call over the noise in 1 Hz. Found: every step of ear.py")
    fs, recording = sound[0][0], example(sound[0][0])

    def lay(y, pitch, level, near):
        fs, x = sound[rng.integers(len(sound))]
        a = int(rng.integers(0, len(x) - int(1500 * fs)))
        x, k = x[a : a + int(1500 * fs)].astype(float), int(rng.integers(300, 700) * fs)
        x[k : k + len(y)] += y * np.sqrt(2 * density(x, fs, pitch) * 10 ** (level / 10))
        return any(good(r) and k / fs - 90 < r["s"] < (k + len(y)) / fs and abs(r["hz"] - pitch) < near for r in finds(x.astype(np.float32), fs)[0])

    n = {}
    for what in ("sequences by the measured numbers", "PMEL's recording"):
        for level in LEVELS:
            n[what, level] = 0
            for _ in range(tries):
                pitch = rng.uniform(LOW + 0.5, HIGH - 0.5) if what[0] == "s" else 50.1
                n[what, level] += lay(made(rng, fs, pitch) if what[0] == "s" else recording, pitch, level, 1.5)
            say(f"{what}, {level} dB: {n[what, level]}")
    for what in others(rng, fs, 50):
        n[what] = 0
        for i in range(tries):
            pitch = rng.uniform(LOW + 3, HIGH - 3)
            n[what] += lay(others(rng, fs, pitch)[what], pitch, (12, 18, 24)[i % 3], 5)
        say(f"NOT THE WHALE, {what}, 12, 18 and 24 dB: {n[what]}")
    level = [v for v in LEVELS if v <= 20 and n["sequences by the measured numbers", v] >= 0.9 * tries and n["PMEL's recording", v] >= 2 / 3 * tries]
    most = max(n[w] for w in others(rng, fs, 50))
    why = ["no level up to 20 dB is heard well enough"] * (not level) + [f"a sound that is no such whale is taken for it {most} times"] * (most > tries / 3) + [f"{len(own)} bouts of their own"] * (len(own) > 5)
    say(f"\nThe level of the answer: {level[0]} dB" if level else "\nNo level of the answer")
    say("STOP: " + ", ".join(why) if why else "GO")
    pathlib.Path(file).write_text("\n".join(lines) + "\n")


# ---- listening


def one(job):
    net, sta, cha, day, last, out = job
    file = pathlib.Path(out) / f"{day}.json"
    if file.exists():
        return day
    got = dict(day=day, station=f"{net} {sta} {cha}", hours=0.0, hours_of_starts=0.0, pieces=0, falls=[], rises=[], top=[])
    for a, fs, x in pieces(net, sta, cha, day, 0, 86400 if day == last else 86400 + OVER):
        got["pieces"] += 1
        got["hours"] += max(0, min(len(x) / fs, 86400 - a)) / 3600
        got["hours_of_starts"] += max(0, min(len(x) / fs - span() * HOP - LONG, 86400 - a)) / 3600
        for kind, fall in (("falls", FALL), ("rises", -FALL)):
            rows, top = finds(x, fs, fall)
            got[kind] += [dict(r, s=r["s"] + a) for r in rows if r["s"] + a < 86400]
            if fall > 0:
                got["top"] += [(s + a, v, hz) for s, v, hz in top if s + a < 86400]
    half = file.with_suffix(".half")
    half.write_text(json.dumps(got))
    half.rename(file)
    return day


def listen(net, sta, cha, first, last, out, workers=4):
    pathlib.Path(out).mkdir(exist_ok=True)
    days = np.arange(np.datetime64(first), np.datetime64(last) + 1).astype(str)
    with Pool(int(workers)) as pool:
        for i, day in enumerate(pool.imap_unordered(one, [(net, sta, cha, d, last, out) for d in days]), 1):
            print(time.strftime("%H:%M", time.gmtime()), i, "of", len(days), day, flush=True)  # it shows no counts


def table(out, folder, first, last, without=()):
    want, folder = [d for d in np.arange(np.datetime64(first), np.datetime64(last) + 1).astype(str) if d not in without], pathlib.Path(folder)
    days = [json.loads((pathlib.Path(out) / f"{d}.json").read_text()) for d in want]  # a missing day is an error
    assert [d["day"] for d in days] == want and len({d["station"] for d in days}) == 1, "files of other days or stations"
    with open(folder / "days.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("station day hours hours_of_starts pieces highest_db second hz".split())
        for d in days:
            s, db, hz = max(d["top"], key=lambda q: q[1], default=("", "", ""))
            w.writerow([d["station"], d["day"], f"{d['hours']:.4f}", f"{d['hours_of_starts']:.4f}", d["pieces"], db, s and f"{s:.3f}", hz])
    with open(folder / "finds.csv", "w", newline="") as f:
        w = csv.DictWriter(f, "day kind s db hz every calls length silence fall off alone good".split(), lineterminator="\n")
        w.writeheader()
        for d in days:
            for kind in ("falls", "rises"):
                for q in sorted(d[kind], key=lambda q: (q["s"], q["hz"])):
                    w.writerow(dict(q, day=d["day"], kind=kind, s=f"{q['s']:.3f}", good=int(good(q))))


def load(folder):
    number = lambda r: {k: v if k in ("day", "kind", "station", "sha256") else float(v or "nan") for k, v in r.items()}
    return [[number(r) for r in csv.DictReader(open(pathlib.Path(folder) / f))] for f in ("days.csv", "finds.csv")]


def clock(r):
    return np.datetime64(r["day"]).astype("datetime64[s]").astype(int) + r["s"]


def bouts(rows):
    """Finds that pass every step, joined on the clock: a list of bouts, each a list of finds"""
    out = []
    for r in sorted((r for r in rows if r["kind"] == "falls" and good(r)), key=clock):
        if out and clock(r) - clock(out[-1][-1]) < BOUT:
            out[-1].append(r)
        else:
            out.append([r])
    return out


def strongest(bout):
    """The find that stands for a bout: its day, its pitch and its picture"""
    return max(bout, key=lambda r: (r["db"], -clock(r)))


def told(bout):
    r, t = strongest(bout), [clock(r) for r in bout]
    return f"{np.datetime64(int(clock(r)), 's')} {r['hz']:.2f} Hz, {r['db']:.1f} dB, one call every {r['every']:.1f} s. {len(bout)} finds in {(t[-1] - t[0]) / 60:.0f} min, {min(r['hz'] for r in bout):.2f} to {max(r['hz'] for r in bout):.2f} Hz"


def tell(folder):
    days, rows = load(folder)
    print(
        f"{days[0]['station']}, {days[0]['day']} to {days[-1]['day']}: {len(days)} days, {sum(d['hours'] > 0 for d in days)} with sound, {sum(d['hours'] for d in days):,.0f} h of it, {sum(d['hours_of_starts'] for d in days):,.0f} h in which a sequence could begin"
    )
    print("no sound:", ", ".join(d["day"] for d in days if not d["hours"]) or "none")
    top = np.array([d["highest_db"] for d in days])
    print(f"highest score of a day: middle {np.nanmedian(top):.1f} dB, highest {np.nanmax(top):.1f}")
    for kind in ("falls", "rises"):
        k = [r for r in rows if r["kind"] == kind]
        over = [r for r in k if r["db"] >= LEAST]
        print(
            f"a call that {kind}: {len(over)} places over {LEAST} dB, {sum(map(good, over))} with calls of the right form. Between {KEPT} and {LEAST} dB {len(k) - len(over)}, of them {sum(good(dict(r, db=LEAST)) for r in k if r['db'] < LEAST)} of the right form"
        )
    b = bouts(rows)
    print(f"{sum(map(len, b))} finds in {len(b)} bouts on {len({strongest(k)['day'] for k in b})} days. Each by its strongest find:")
    for k in b:
        print("   " + told(k))


if __name__ == "__main__":
    {"lot": lot, "calibrate": calibrate, "listen": listen, "table": table, "tell": tell}[sys.argv[1]](*sys.argv[2:])
