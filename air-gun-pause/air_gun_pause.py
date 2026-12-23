"""Do hunting sperm whales pause after air-gun shots, or click a few ms later? Eleven minutes at a time. See plan.md."""

import concurrent.futures
import io
import json
import pathlib
import re
import sys
import time
import zlib

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from scipy import fft, signal

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "air-gun-beat"))
import air_gun_beat as a

LOW, MID = (40.0, 160.0, 0.02), (2000.0, 3800.0, 0.00025)  # Hz, and s per step: shots, and what the long recordings hold of a click
PERIOD = (6.0, 16.0)  # s between shots
CLEAR, EACH, RISE = 0.65, 0.40, 3.0  # how alike the cycles are to the mean one, the middle and each; dB within 0.3 s
SHOTS, FEW = 20, 8  # shots in a row, at least; and at most if there are none
PIECE = 61.4  # s
LEAK = 0.1  # dB: above this the shots are heard in the click band
ALONE = 0.5  # the next best chain in a piece is worth less than half of the whale's


def levels(x, rate):
    """Level over time in the shot band and in the click band, without the first second and the last half second."""
    n = fft.next_fast_len(len(x), real=True)
    spec = fft.rfft(np.asarray(x, np.float32) - np.float32(np.mean(x)), n)
    out = []
    for lo, hi, step in (LOW, MID):
        p, q = int(lo * n / rate), int(hi * n / rate)
        size = int(2 ** np.ceil(np.log2(max((q - p) * 2, n / rate / step))))
        part = np.zeros(size, np.complex64)
        part[: q - p] = spec[p:q] * signal.windows.tukey(q - p, 0.1).astype(np.float32)
        env = np.abs(fft.ifft(part)) * (size / n * 2)
        tick = n / rate / size
        k = max(1, round(step / tick))
        m = size // k * k
        t, level = (np.arange(m // k) * k + (k - 1) / 2) * tick, np.sqrt(np.mean(env[:m].reshape(-1, k) ** 2, axis=1))
        w = slice(*np.searchsorted(t, (1.0, len(x) / rate - 0.5)))
        out.append((t[w], level[w]))
    return out


def middle(y, k):
    """The middle level of blocks of k steps, joined by lines."""
    m = [np.median(y[i : i + k]) for i in range(0, len(y) - k // 2, k)]
    return np.interp(np.arange(len(y)), (np.arange(len(m)) + 0.5) * k, m)


def alike(shape, y, at):
    """Correlation of a cycle with the recording at each of these places."""
    s, w = shape - shape.mean(), sliding_window_view(y, len(shape))[at]
    w = w - w.mean(axis=1, keepdims=True)
    return w @ s / np.maximum(np.sqrt((w**2).sum(axis=1) * (s @ s)), 1e-9)


def follow(t, env):
    """Shots followed from cycle to cycle, so that their interval may drift: times up to one offset, their numbers, likeness, rise in dB."""
    step = t[1] - t[0]
    y = np.convolve(np.pad(np.log(env + 1e-12), 2, "edge"), np.ones(5) / 5, "valid")
    y = np.clip(y - middle(y, round(30 / step)), -1, 3)
    n, none = len(y), (np.array([]), np.array([], int), 0.0, 0.0)
    f = fft.rfft(y - y.mean(), 2 * n)
    ac = fft.irfft(np.abs(f) ** 2)[:n] / np.arange(n, 0, -1)
    lo, hi = int(PERIOD[0] / step), int(PERIOD[1] / step)
    k = lo + int(np.argmax(ac[lo:hi]))
    half = round(k / 2)
    if half >= lo:  # a pulse train also repeats at twice its interval
        w = slice(max(lo, half - 15), half + 16)
        if ac[w].max() > 0.8 * ac[k]:
            k = w.start + int(np.argmax(ac[w]))
    # begin where three cycles in a row are most alike
    at = np.arange(0, n - 3 * k, k // 4)
    win = sliding_window_view(y, k)
    z = lambda i: (win[i] - win[i].mean(axis=1, keepdims=True)) / np.maximum(win[i].std(axis=1, keepdims=True), 1e-9)
    p, q, r = z(at), z(at + k), z(at + 2 * k)
    best = int(np.argmax((p * q).mean(axis=1) + (q * r).mean(axis=1)))
    first, shape = int(at[best]), (win[at[best]] + win[at[best] + k] + win[at[best] + 2 * k]) / 3
    found = {0: first}
    for sign in (1, -1):
        place, pace, number, missed, mean = float(first), float(k), 0, 0, shape.copy()
        while missed < 3:
            number, guess = number + sign, place + sign * pace
            near = np.round(guess + np.arange(-25, 26)).astype(int)
            near = near[(near >= 0) & (near <= n - k)]
            if not len(near):
                break
            c = alike(mean, y, near)
            j = int(np.argmax(c))
            if c[j] >= EACH:
                if not missed:
                    pace += 0.2 * (abs(near[j] - place) - pace)
                place, missed, mean = float(near[j]), 0, 0.9 * mean + 0.1 * win[near[j]]
                found[number] = int(near[j])
            else:
                place, missed = guess, missed + 1
    number = np.array(sorted(found))
    start = np.array([found[c] for c in number])
    if len(start) < 3:
        return none
    shape = win[start].mean(axis=0)
    for i, s in enumerate(start):  # once more against the mean of all
        near = np.arange(max(0, s - 10), min(n - k, s + 10) + 1)
        start[i] = near[int(np.argmax(alike(shape, y, near)))]
    shape = win[start].mean(axis=0)
    ring = np.r_[shape, shape[:15]]
    anchor = int(np.argmax(np.diff(np.r_[shape, shape[0]])))
    return t[0] + (start + anchor) * step, number - number[0], float(np.median(alike(shape, y, start))), float(np.max(ring[15:] - ring[:-15])) * 8.686


def has_shots(r):
    """At least 20 shots in a row, nine of ten found, each cycle like the mean one, with a sharp rise."""
    return len(r["shots"]) >= SHOTS and len(r["shots"]) >= 0.9 * (r["numbers"][-1] + 1) and r["like"] >= CLEAR and r["rise"] >= RISE


def pieces(t):
    """Eleven parts of about a minute."""
    return [slice(*np.searchsorted(t, (b, b + PIECE))) for b in np.arange(t[0], t[-1] - PIECE + 0.01, PIECE)]


def whale(t, q, seed):
    """The chain of one whale in a piece, if nobody else clicks there that could be followed instead."""
    found = a.find_whale(t, q, seed)
    if not found:
        return None
    rest = ~np.isin(t, found[0])
    other = a.train(t[rest], q[rest])[1] if rest.sum() > 2 else 0.0
    mine = a.train(*found)[1]
    return found[0], found[1], round(float(other / mine), 3)


def place(s, shots, numbers):
    """Place in the shot cycle, counted in shots. Only between the first and the last shot."""
    return np.where((s >= shots[0]) & (s <= shots[-1]), np.interp(s, shots, numbers), np.nan)


def beside(u):
    """The places as they are, and as they would be with slightly shorter or longer intervals: 2 to 5 cycles more or fewer over this stretch."""
    n = max(u.max() - u.min(), 1.0)
    return u * (1 + np.array([0, -5, -4, -3, -2, 2, 3, 4, 5])[:, None] / n)


def score(trains, shots, numbers):
    """Delay score and its weight, pause sum and number of pairs. The trains are those of one recording, piece by piece."""
    parts = [a.beat(np.asarray(tc, float)) for tc in trains]
    u, y, g = (np.concatenate([p[k] for p in parts]) if parts else np.array([]) for k in range(3))
    u, g = place(u, shots, numbers), place(g, shots, numbers)
    y, u, g = y[~np.isnan(u)], u[~np.isnan(u)], g[~np.isnan(g)]
    if len(y) < 100:
        return None
    d, pairs = a.uneven(beside(u), y), len(g) * (len(g) - 1) // 2
    p = a.together(beside(g)) if pairs else np.zeros(2)
    return (d[0] - d[1:].mean()) * len(y) / 1000, len(y) / 1000, p[0] - p[1:].mean(), pairs


def leak(t, env, shots, numbers):
    """How far the click band rises or falls with the shots, in dB, beyond what it does at slightly wrong intervals."""
    k = round(0.05 / (t[1] - t[0]))
    m = len(env) // k * k
    e = 20 * np.log10(np.median(env[:m].reshape(-1, k), axis=1) + 1e-12)
    e -= middle(e, 600)
    u = place(t[:m:k] + 0.025, shots, numbers)
    e, u = np.clip(e[~np.isnan(u)], -3, 3), u[~np.isnan(u)]
    swing = []
    for v in beside(u):
        b = (v % 1.0 * 20).astype(int) % 20
        f = np.bincount(b, e, minlength=20) / np.maximum(np.bincount(b, minlength=20), 1)
        swing.append(np.abs(f - np.median(f)).max())
    return float(swing[0] - np.mean(swing[1:]))


def alone(pieces):
    """The click times of the whale in every piece in which nobody else could be followed instead."""
    return [np.array(p["tc"]) for p in pieces if p and p["other"] < ALONE]


def measure(x, rate, seed):
    """Everything kept from one recording. The peaks are kept if there are both shots and a whale, to plant a reaction later."""
    low, mid = levels(x, rate)
    times, numbers, like, rise = follow(*low)
    r = {"shots": [round(float(v), 2) for v in times], "numbers": numbers.tolist(), "like": round(like, 3), "rise": round(rise, 2)}
    r["loud"] = round(float(20 * np.log10(np.percentile(low[1], 98) / np.percentile(low[1], 10))), 1)
    r["leak"] = round(leak(*mid, times, numbers), 3) if has_shots(r) else 0.0
    r["pieces"], peaks = [], []
    for i, w in enumerate(pieces(mid[0])):
        t, q = a.clicks(mid[0][w], mid[1][w])
        found = whale(t, q, seed + i)
        r["pieces"].append(found and {"tc": [round(float(v), 4) for v in found[0]], "q": [round(float(v), 1) for v in found[1]], "other": found[2]})
        peaks.append([[round(float(v), 4) for v in t], [round(float(v), 1) for v in q]])
    if has_shots(r) and alone(r["pieces"]):
        r["peaks"] = [p if f else None for p, f in zip(peaks, r["pieces"])]
    return r


# ---------------------------------------------------------------- planted reactions


def arrivals(shots, numbers, rng):
    """When the shots reach the whale: at a random moment of the cycle, which drifts by up to a second as ship and whale move."""
    every = np.interp(np.arange(-2, numbers[-1] + 2), numbers, shots)
    pace = np.median(np.diff(shots) / np.diff(numbers))
    every[:2], every[-1] = shots[0] - pace * np.array([2, 1]), shots[-1] + pace
    return every + rng.uniform(0, pace) + rng.uniform(-1, 1) * (every - every[0]) / (every[-1] - every[0])


def late(tc, arrive, delay):
    """The next click after each shot and all later ones come later."""
    return tc + delay * np.searchsorted(arrive, tc)


def silent(tc, arrive, share, rng):
    """Which clicks are left if the whale falls silent for 1.5 to 5 s after some of the shots."""
    left = np.ones(len(tc), bool)
    for s in arrive[rng.random(len(arrive)) < share]:
        left &= (tc < s) | (tc > s + rng.uniform(1.5, 5))
    return left


# ---------------------------------------------------------------- the recordings


def choose(part):
    """All long recordings in the survey seasons, on days on which the authors found sperm whales at this station."""
    out = []
    for station in a.STATIONS[part]:
        days = a.whale_days(station)
        for folder in a.listing(f"jasco/audio/jasco-esrf/{station}/", True):
            if ".1.8000." in folder:
                for name in sorted(a.listing(folder + "audio/")):
                    m = re.search(r"\.(\d{4})(\d\d)(\d\d)T\d{6}Z\.flac$", name)
                    day = m and "-".join(m.groups())
                    if day in days and any(first <= day <= last for first, last in a.SEASONS):
                        out.append((station, day, name))
    return out


def work(job):
    import soundfile

    station, day, name = job
    x, rate = soundfile.read(io.BytesIO(a.fetch(name)), dtype="float32")
    if len(x) < 600 * rate:
        return None
    file = name.split("/")[-1]
    return {"station": station, "day": day, "file": file} | measure(x, rate, zlib.crc32(file.encode()) % 2**31)


def scan(jobs, table, workers):
    """One line for each recording. Can be stopped and started again."""
    table = pathlib.Path(table)
    done = {json.loads(x)["file"] for x in table.read_text().splitlines()} if table.exists() else set()
    todo = [j for j in jobs if j[2].split("/")[-1] not in done]
    np.random.default_rng(a.SEED).shuffle(todo)
    with concurrent.futures.ProcessPoolExecutor(workers) as pool, table.open("a") as f:
        for n, r in enumerate(pool.map(work, todo, chunksize=4), 1):
            if r:
                f.write(json.dumps(r) + "\n")
                f.flush()
            if n % 200 == 0:
                print(f"{n} of {len(todo)} {time.strftime('%H:%M')}", flush=True)
