"""Do hunting sperm whales pause after air-gun shots, or click a few ms later? Eleven minutes at a time. See plan.md.

  python3 air_gun_pause.py scan PART OUT K N           shots and clicks of every Nth recording from K on, PART is development or test
  python3 air_gun_pause.py heard PART TABLES OUT K N   scores of the whales that heard shots, as they are and with a planted reaction on top
  python3 air_gun_pause.py deaf PART TABLES OUT K N    scores of whales without shots, laid into real shot sound
  python3 air_gun_pause.py verdict SCORES              the rule

TABLES is a folder with the lines of a complete scan, SCORES one with the lines of both score steps. Every step can be started again.
"""

import collections
import concurrent.futures
import gzip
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
ZERO, SCALE = 5.0, 1.5  # a peak is worth its height above 5 dB, so that a chain does not cross a pause on weak peaks
LEAK = 0.1  # dB: above this the shots are heard in the click band
PARTS = 12  # of the shot cycle, about a second each
REACTIONS = ((0.0, 0.0), (0.008, 0.0), (0.0, 0.04))  # none, and the smallest of interest: s by which clicks come later, share of shots with a pause
TIMES = 2  # moments at which each reaction is planted in a whale that heard shots
DEAF = 6000  # deaf whales wanted, every whale and every stage is used once
Z = 2.24  # one-sided 1.25%, for two questions together 2.5%
MIN_FILES, MIN_DAYS = 500, 40  # recordings that count, and station days with something to count in every group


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
    """The chain of one whale: times and heights in dB."""
    found = a.find_whale(t, (q - ZERO) * SCALE, seed)
    return found and (found[0], found[1] / SCALE + ZERO)


def place(s, shots, numbers):
    """Place in the shot cycle, counted in shots. Only between the first and the last shot."""
    return np.where((s >= shots[0]) & (s <= shots[-1]), np.interp(s, shots, numbers), np.nan)


def beside(u, stretch):
    """The places as they are, and as they would be with slightly shorter or longer intervals: 2 to 5 shots more or fewer over the stretch."""
    return u * (1 + np.array([0, -5, -4, -3, -2, 2, 3, 4, 5])[:, None] / stretch)


def uneven(u, y):
    """Spread of the intervals between the parts of the shot cycle, over what chance gives (1.0). One value for each row of places."""
    k = len(u)
    b = ((u % 1.0 * PARTS).astype(int) % PARTS + PARTS * np.arange(k)[:, None]).ravel()
    n = np.bincount(b, minlength=k * PARTS).reshape(k, PARTS)
    s = np.bincount(b, np.tile(y, k), minlength=k * PARTS).reshape(k, PARTS)
    held, used = np.sum(s**2 / np.maximum(n, 1), axis=1), np.sum(n > 0, axis=1)
    return (held - y.sum() ** 2 / len(y)) / (used - 1) / ((np.sum(y**2) - held) / (len(y) - used))


def trains(r):
    """The click times of the whale, one array for each piece in which it was found."""
    return [np.array(p["tc"]) for p in r["pieces"] if p]


def score(r):
    """Delay score, its weight, pause score, number of pauses of one recording. None if there is too little of the whale or of the shots."""
    shots, numbers = np.array(r["shots"]), np.array(r["numbers"])
    parts = [a.beat(tc) for tc in trains(r)]
    u, y, g = (np.concatenate([p[k] for p in parts]) if parts else np.array([]) for k in range(3))
    u, g = place(u, shots, numbers), place(g, shots, numbers)
    y, u, g = y[~np.isnan(u)], u[~np.isnan(u)], g[~np.isnan(g)]
    if len(y) < 100 or u.max() - u.min() < SHOTS:
        return None
    stretch = u.max() - u.min()
    most = 2 * 1.4826 * np.median(np.abs(y))  # intervals far off say little about a few ms
    d = uneven(beside(u, stretch), np.clip(y, -most, most))
    p = a.together(beside(g, stretch)) / len(g) if len(g) > 1 else np.zeros(2)
    return [float(d[0] - d[1:].mean()) * len(y) / 1000, len(y) / 1000, float(p[0] - p[1:].mean()), len(g)]


def leak(t, env, shots, numbers):
    """How far the click band rises or falls with the shots, in dB, beyond what it does at slightly wrong intervals."""
    k = round(0.05 / (t[1] - t[0]))
    m = len(env) // k * k
    e = 20 * np.log10(np.median(env[:m].reshape(-1, k), axis=1) + 1e-12)
    e -= middle(e, 600)
    u = place(t[:m:k] + 0.025, shots, numbers)
    e, u = np.clip(e[~np.isnan(u)], -3, 3), u[~np.isnan(u)]
    swing = []
    for v in beside(u, u.max() - u.min()):
        b = (v % 1.0 * 20).astype(int) % 20
        f = np.bincount(b, e, minlength=20) / np.maximum(np.bincount(b, minlength=20), 1)
        swing.append(np.abs(f - np.median(f)).max())
    return float(swing[0] - np.mean(swing[1:]))


def number(name):
    """A number of its own for each file, to begin its random numbers with."""
    return zlib.crc32(name.split("/")[-1].encode()) % 2**31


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
        t, q = np.round(t, 4), np.round(q, 1)  # as they are kept, so that a second search finds the same
        found = whale(t, q, seed + i)
        r["pieces"].append(found and {"tc": found[0].tolist(), "q": np.round(found[1], 1).tolist()})
        peaks.append([t.tolist(), q.tolist()])
    if has_shots(r) and any(r["pieces"]):
        r["peaks"] = [p if f else None for p, f in zip(peaks, r["pieces"])]
    return r


# ---------------------------------------------------------------- planted reactions


def echoes(tc, rest):
    """For each other peak the click of which it is an echo, or -1.

    An echo follows its click after up to 2 s, and this lag changes evenly while the whale swims. Up to four such lags,
    each kept, within 6 ms, by a fifth more of the clicks than chance would give.
    """
    of, near = np.full(len(rest), -1), 0.006
    for _ in range(4):
        x = np.flatnonzero(of < 0)
        last = np.searchsorted(tc, rest[x]) - 1
        k, x = np.concatenate([last - b for b in range(4)]), np.tile(x, 4)
        k, x = k[k >= 0], x[k >= 0]
        lag = rest[x] - tc[k]
        k, x, lag = (v[(lag > 0.004) & (lag < 2.0)] for v in (k, x, lag))
        best = 0, 0.0, lag
        for drift in np.arange(-25, 26) * 1e-4:
            even = lag - drift * (tc[k] - tc.mean())
            order = np.sort(even)
            n = np.searchsorted(order, order + 2 * near) - np.arange(len(order))
            if len(n) and n.max() > best[0]:
                best = int(n.max()), order[int(np.argmax(n))], even
        chance = (of < 0).sum() / (tc[-1] - tc[0]) * 2 * near * len(tc)
        if best[0] < chance + 0.2 * len(tc):
            break
        on = (best[2] >= best[1]) & (best[2] <= best[1] + 2 * near)
        of[x[on]] = k[on]
    return of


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


def read(name):
    import soundfile

    x, rate = soundfile.read(io.BytesIO(a.fetch(name)), dtype="float32")
    return x, rate


def work(job):
    station, day, name = job
    x, rate = read(name)
    if len(x) < 600 * rate:
        return {"station": station, "day": day, "file": name, "short": True}
    return {"station": station, "day": day, "file": name} | measure(x, rate, number(name))


def lines(folder):
    for f in sorted(pathlib.Path(folder).rglob("*.jsonl*")):
        with (gzip.open if f.suffix == ".gz" else open)(f, "rt") as g:
            yield from map(json.loads, g)


def each(function, jobs, table, workers=4):
    """One line for each job, in a random order. Jobs that are done are skipped."""
    table = pathlib.Path(table)
    done = {json.loads(x)["job"] for x in table.read_text().splitlines()} if table.exists() else set()
    todo = [j for j in jobs if j[0] not in done]
    np.random.default_rng(a.SEED).shuffle(todo)
    with concurrent.futures.ProcessPoolExecutor(workers) as pool, table.open("a") as f:
        for n, (job, r) in enumerate(zip(todo, pool.map(function, [j[1] for j in todo], chunksize=4)), 1):
            f.write(json.dumps({"job": job[0]} | r) + "\n")
            f.flush()
            if n % 200 == 0:
                print(f"{n} of {len(todo)} {time.strftime('%H:%M')}", flush=True)


# ---------------------------------------------------------------- scores


def takes_part(r):
    return "short" not in r and has_shots(r) and any(r["pieces"])


def is_stage(r):
    """Real shots and no whale."""
    return "short" not in r and has_shots(r) and not any(r["pieces"])


def is_donor(r):
    """No regular shots, and a whale over at least four minutes."""
    tc = trains(r) if "short" not in r and len(r["shots"]) < FEW else []
    return len(tc) > 1 and tc[-1][-1] - tc[0][0] > 240


def plant(r, delay, share, *seed):
    """The same recording if the whale had reacted, with a new search. An echo falls silent with its click, other whales stay as they were."""
    rng = np.random.default_rng([a.SEED, number(r["file"]), *seed])
    arrive = arrivals(np.array(r["shots"]), np.array(r["numbers"]), rng)
    new = r | {"pieces": [], "peaks": []}
    for i, (p, k) in enumerate(zip(r["pieces"], r["peaks"])):
        if p:
            tc, t, q = np.array(p["tc"]), np.array(k[0]), np.array(k[1])
            own = np.isin(t, tc)
            of = np.searchsorted(tc, t)  # which click a peak is, or of which it is an echo
            of[~own] = echoes(tc, t[~own])
            left = np.r_[silent(tc, arrive, share, rng), True][of]
            t, q = np.where(own, late(t, arrive, delay), t)[left], q[left]
            o = np.argsort(t)
            k = t[o], q[o]
            found = whale(*k, number(r["file"]) + i)
            p = found and {"tc": found[0], "q": found[1]}
        new["pieces"].append(p)
        new["peaks"].append(k if p else None)
    return new


def heard(r):
    """The score of a whale that heard shots, and what it would be with each reaction on top."""
    out = [[score(r)]]
    for k, (delay, share) in enumerate(REACTIONS[1:], 1):
        out.append([score(plant(r, delay, share, k, m)) for m in range(TIMES if out[0][0] else 0)])
    return {"days": [r["station"] + r["day"]], "leak": r["leak"], "loud": r["loud"], "scores": out}


def deaf(job):
    """A whale that heard no shots, laid into real shot sound: as it was, and with each reaction."""
    stage, donor = job
    _, (t, env) = levels(*read(stage["file"]))
    out = []
    for delay, share in REACTIONS:
        rng = np.random.default_rng([a.SEED, number(stage["file"])])
        arrive, new = arrivals(np.array(stage["shots"]), np.array(stage["numbers"]), rng), []
        for i, (w, p) in enumerate(zip(pieces(t), donor["pieces"])):
            if p:
                tc, q = np.array(p["tc"]), np.array(p["q"])
                left = silent(tc, arrive, share, rng)
                found = whale(*a.clicks(t[w], a.lay(env[w], t[w], late(tc, arrive, delay)[left], q[left])), number(stage["file"]) + i)
                p = found and {"tc": found[0]}
            new.append(p)
        out.append([score(stage | {"pieces": new})])
    return {"days": [stage["station"] + stage["day"], donor["station"] + donor["day"]], "leak": stage["leak"], "loud": stage["loud"], "scores": out}


def pairs(rows):
    """Stages and donors, drawn at random, each used once."""
    rng = np.random.default_rng(a.SEED)
    stages, donors = (sorted((r for r in rows if test(r)), key=lambda r: r["file"]) for test in (is_stage, is_donor))
    n = min(DEAF, len(stages), len(donors))
    return [(stages[i], donors[k]) for i, k in zip(rng.permutation(len(stages))[:n], rng.permutation(len(donors))[:n])]


# ---------------------------------------------------------------- the rule


def days(items):
    """Station days with something to count, for shots and whales apart, the smaller number. And the largest share of one of them."""
    n = [collections.Counter(d[k] for v, _, d in items if v) for k in range(len(items[0][2]))] if items else [{}]
    return min(map(len, n)), max((max(c.values()) / sum(c.values()) for c in n if c), default=1.0)


def verdict(rows, say=print):
    """Lines of both score steps. Yes, no or undecided for the delay and for the pauses, and for both together."""
    out = {}
    for name, kind, item in (("delay", 1, lambda s: (s[0], s[1])), ("pause", 2, lambda s: (s[2], 1.0))):
        group = {}
        for k, n, j in (("heard", 1, 0), ("planted on top", 1, kind), ("deaf", 2, 0), ("planted in deaf", 2, kind)):
            group[k] = [(*item(s), tuple(r["days"])) for r in rows if len(r["days"]) == n for s in r["scores"][j] if s]
        got = {
            "heard over nothing": a.contrast((1, group["heard"])),
            "heard over deaf": a.contrast((1, group["heard"]), (-1, group["deaf"])),
            "planted adds more than the real shots did": a.contrast((1, group["planted on top"]), (-2, group["heard"]), (1, group["deaf"])),
            "planted in deaf over deaf": a.contrast((1, group["planted in deaf"]), (-1, group["deaf"])),
        }
        stations = {}
        for st in sorted({d[0][:5] for _, _, d in group["heard"]}):
            here = [x for x in group["heard"] if x[2][0].startswith(st)]
            if len(here) >= 100:
                stations[st] = a.mean(here) - a.mean(group["deaf"])
        alone, over, below, _ = (v > Z * e for v, e in got.values())
        ready = len(group["heard"]) >= MIN_FILES and min(days(v)[0] for v in group.values()) >= MIN_DAYS
        yes = ready and alone and over and sum(v > 0 for v in stations.values()) > len(stations) / 2
        no = ready and below
        out[name] = "yes, but smaller than the planted reaction" if yes and no else "yes" if yes else "no" if no else "undecided"
        say(f"{name}: {out[name]}")
        for k, v in group.items():
            n, most = days(v)
            say(f"  {k}: {a.mean(v):+.4f} ({len(v)} scores, {n} station days with something to count, the largest holds {most:.1%})")
        for k, (v, e) in got.items():
            say(f"  {k}: {v:+.4f} ± {e:.4f}, {v / max(e, 1e-9):+.2f} errors")
        say(f"  heard over deaf by station: {', '.join(f'{k} {v:+.4f}' for k, v in stations.items())}")
    says = list(out.values())
    out["verdict"] = "yes" if any(v.startswith("yes") for v in says) else "no" if says == ["no", "no"] else "undecided"
    say("verdict: " + out["verdict"])
    return out


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    if step == "scan" and len(rest) == 4:
        part, table, k, n = rest[0], rest[1], int(rest[2]), int(rest[3])
        each(work, [(j[2], j) for j in choose(part)[k::n]], table)
    elif step in ("heard", "deaf") and len(rest) == 5:
        part, folder, table, k, n = *rest[:3], int(rest[3]), int(rest[4])
        rows = sorted(lines(folder), key=lambda r: r["file"])
        if [r["file"] for r in rows] != sorted(j[2] for j in choose(part)):
            sys.exit("the scan is not complete, nothing is scored")
        jobs = [(r["file"], r) for r in rows if takes_part(r)] if step == "heard" else [(s["file"], (s, d)) for s, d in pairs(rows)]
        each(heard if step == "heard" else deaf, jobs[k::n], table)
    elif step == "verdict" and len(rest) == 1:
        rows = list(lines(rest[0]))
        verdict([r for r in rows if r["leak"] <= LEAK])
        print("\nNot part of the verdict, recordings in which the shots are heard in the click band:")
        verdict([r for r in rows if r["leak"] > LEAK])
    else:
        sys.exit(__doc__)
