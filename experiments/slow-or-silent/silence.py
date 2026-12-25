"""Does a male's slow click say that he has stopped hunting, more than his silence does?

    python3 -I silence.py clicks  WORK YEAR...     click tables from the public recordings (about 15 GB read, 5 MB kept, no sound)
    python3 -I silence.py rows    WORK             slow-click rows as they become known, added to the tables (no outcome is read)
    python3 -I silence.py count   WORK SEASON...   who qualifies, without any outcome
    python3 -I silence.py score   WORK SEASON...   the test. SEASON is 2022, 2023 or 2024
    python3 -I silence.py made-up WORK CALLERS RECORDINGS   the whole rule on made-up whales, in studies of that size

The clicks, their directions and the slow-click rows come from the merged programs of T-2038 (@abarsegov), the idea of comparing a caller with whales
silent for as long from @ponikarovskii. plan.md has every rule in words."""
import csv
import hashlib
import io
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "slow-listeners"
sys.path[:0] = [str(OLD), str(HERE.parent / "adeon")]
YEAR = dict(AMAR511="2022", AMAR700="2023", AMAR370="2024")

STEP = 5                  # s
BEAM, APART = 6, 15       # degrees round a whale, degrees between another whale and every known slow clicker
LEAST = 20                # hunting clicks before the moment
HUSH = 20                 # s without a slow click that end a row, and the shortest silence that counts
AHEAD = 120               # s in which he may hunt again
CROWD = 1                 # clicks with another within 2.5 s, allowed for every 20 s of the silence
SHARE, LOUD = 2.0, 5.0    # peers: equal silence, share of time hunting within this factor, loudness within so many dB
PEERS = 3                 # recordings with a peer
FINDING = 4 / 6.5         # T-2258: hunted again in 4 dives where 6.5 were expected
REPS = 4000


def turn(x):
    return (x + 180) % 360 - 180


# ------------------------------------------------------------------ sound to clicks
def pick(year):
    """Recordings to read, chosen from the merged tables of T-2038 without looking past the first slow click of a row: every recording in which a row ends
    140 s before the end and its caller has 15 hunting clicks before the row, and 60 others, the lowest SHA-256 first, for more whales to compare with"""
    seconds = {r["recording"]: int(r["seconds"]) for r in csv.DictReader(open(OLD / f"{year}-recordings.csv"))}
    heard = {(r["recording"], r["bearing"]): r["clicks_in_5s"] for r in csv.DictReader(open(OLD / f"{year}-listeners.csv")) if r["who"] == "caller"}
    good = set()
    for b in csv.DictReader(open(OLD / f"{year}-bouts.csv")):
        before = heard.get((b["recording"], b["bearing"]), "")[:int(float(b["begin"]) // STEP)]
        if float(b["end"]) + HUSH + AHEAD <= seconds[b["recording"]] and sum(int(c, 36) for c in before) >= 15:
            good.add(b["recording"])
    files = sorted((r for r in csv.DictReader(open(OLD / "sha256.csv")) if YEAR[r["recording"].split(".")[0]] == year), key=lambda r: r["sha256"])
    return [r for r in files if r["recording"] in good] + [r for r in files if r["recording"] not in good][:60]


def clicks(work, years):
    import lander
    import soundfile as sf
    cal = {y: {k: np.array(v) for k, v in c.items()} for y, c in json.loads((OLD / "array.json").read_text()).items()}

    def get(row):
        raw = lander.fetch(row["file"])
        assert hashlib.sha256(raw).hexdigest() == row["sha256"], row["recording"]
        return raw

    todo = [r for y in years for r in pick(y) if not (work / (r["recording"] + ".npz")).exists()]
    start = time.time()
    with ThreadPoolExecutor(2) as pool:
        ahead = [(r, pool.submit(get, r)) for r in todo[:2]]
        for n, r in enumerate(todo):
            raw = ahead.pop(0)[1].result()
            if n + 2 < len(todo):
                ahead.append((todo[n + 2], pool.submit(get, todo[n + 2])))
            with sf.SoundFile(io.BytesIO(raw)) as f:
                x = f.read(-1, dtype="float32").T
            d = np.zeros((0, 10))
            if not lander.quiet(x, lander.SOS)[0]:
                d = lander.usable(lander.detect(x)[0]).astype("f4")
            t = az = s = low = np.zeros(0)
            c = cal[YEAR[r["recording"].split(".")[0]]]
            if len(d) > 5:
                d, u = lander.directions(d, c, 11.8)
            if len(d) > 5:
                o = np.argsort(d[:, 0].astype(float), kind="stable")
                t, az, s, low = d[o, 0].astype(float), lander.azel(u, c["up"])[0][o], d[o, 1], d[o, 9]
            np.savez_compressed(work / "new.tmp.npz", t=t, az=az, s=s, low=low, seconds=x.shape[1] // lander.FS)
            os.replace(work / "new.tmp.npz", work / (r["recording"] + ".npz"))
            if n % 10 == 9:
                print(n + 1, "of", len(todo), round(time.time() - start), "s", flush=True)


# ------------------------------------------------------------------ rows of slow clicks, known only from the clicks before
def slow_rows(t, az, s, low, seconds):
    """step at which the row is seen, bearing, first and last slow click"""
    import slow
    out, m = [], low > .55
    n = np.cumsum(abs(turn(az[m][:, None] - np.arange(-180, 180, 4.))) < 6, 0)  # a row needs five low clicks from one direction: before that there is nothing to look for
    five = np.flatnonzero((n >= 5).any(1)) if m.any() else []
    if not len(five):
        return np.zeros((0, 4))
    for i in range(5, seconds // STEP + 1):
        n = np.searchsorted(t, i * STEP)
        if t[m][five[0]] < i * STEP and n >= 5 and (n > np.searchsorted(t, (i - 1) * STEP) or i == 5):
            out += [(i, v[5], v[0], v[1]) for v in slow.bouts(t[:n], az[:n], s[:n], low[:n])]
    return np.array(out).reshape(-1, 4)


def rows(work):
    (work / "rows").mkdir(exist_ok=True)
    for p in sorted(work.glob("AMAR*.npz")):
        q = work / "rows" / p.name
        if not q.exists():
            z = np.load(p)
            np.savez_compressed(q, **{w: slow_rows(*a, int(z["seconds"])) for w, a in (("forward", [z[k].astype(float) for k in ("t", "az", "s", "low")]),
                                ("backward", [z[k].astype(float)[::-1] if k != "t" else int(z["seconds"]) - z["t"].astype(float)[::-1] for k in ("t", "az", "s", "low")]))})


# ------------------------------------------------------------------ one rule for the caller and for the others
def hunting(t):
    """Index of hunting clicks: a click within 0.25 s after a kept one is its echo, the rest need a neighbour 0.4 to 1.6 s away"""
    if len(t) < 2:
        return np.zeros(0, int)
    keep = [0]
    for i in range(1, len(t)):
        if t[i] - t[keep[-1]] > .25:
            keep.append(i)
    keep = np.array(keep)
    d = np.diff(t[keep])
    ok = (d >= .4) & (d <= 1.6)
    return keep[np.r_[False, ok] | np.r_[ok, False]]


class Beams:
    """Hunting clicks per step for a direction of one recording"""

    def __init__(self, t, az, s, seconds):
        self.t, self.az, self.s, self.seconds = t, az, s, seconds

    def moment(self, i, az):
        """silence in s, share of steps with hunting, loudness, pace in s, crowded clicks for every 20 s of the silence, all from before step i, or None"""
        m = np.flatnonzero((abs(turn(self.az - az)) < BEAM) & (self.t < i * STEP))
        h = m[hunting(self.t[m])]
        n = np.bincount((self.t[h] // STEP).astype(int), minlength=i)[:i]
        on = np.flatnonzero(n >= 2)
        if n.sum() < LEAST or not len(on) or (i - 1 - on[-1]) * STEP < HUSH:
            return None
        silence, d, x = (i - 1 - on[-1]) * STEP, np.diff(self.t[h]), self.t[m][self.t[m] >= (on[-1] + 1) * STEP]
        x = x[np.r_[True, np.diff(x) > .7]] if len(x) else x                   # a click with its echoes is one
        near = np.diff(x) <= 2.5
        crowd = (np.r_[False, near] | np.r_[near, False]).sum() if len(x) > 1 else 0
        return silence, len(on) / i, float(np.median(self.s[h][-20:])), float(np.median(d[(d >= .4) & (d <= 1.6)])), crowd * 20 / silence

    def again(self, i, az):
        """does a step with two hunting clicks or more follow within AHEAD s"""
        m = (abs(turn(self.az - az)) < BEAM) & (self.t >= i * STEP) & (self.t < i * STEP + AHEAD)
        x = self.t[m]
        return bool((np.bincount((x[hunting(x)] // STEP).astype(int)) >= 2).any()) if m.any() else False


def others(b, i, callers):
    m = b.t < i * STEP
    for c in callers:
        m &= abs(turn(b.az - c)) > APART
    az, g, out = b.az[m], np.arange(-180, 180, 2.), []
    n = (abs(turn(az[:, None] - g)) < BEAM).sum(0) if len(az) else np.zeros(1)
    while n.max() >= LEAST:
        c = g[n.argmax()]
        near = az[abs(turn(az - c)) < BEAM][-20:]
        out.append(float(turn(c + np.median(turn(near - c)))))
        n[abs(turn(g - c)) < 13] = 0
    return out


def recording(t, az, s, seconds, found, outcome, when="over"):
    """Rows: caller (1) or other (0), silence, share, loudness, pace, crowd, hunts again (nan if not asked for)"""
    b, live, out, known = Beams(t, az, s, seconds), [], [], {}
    for r in found:
        known.setdefault(int(r[0]), []).append(r[1:])
    last_step = (seconds - AHEAD) // STEP

    def add(who, i, a):
        if i <= last_step and (m := b.moment(i, a)):
            out.append((who, *m, b.again(i, a) if outcome else np.nan))

    def own(o, i):
        # his direction as for the others, from the clicks before he fell silent: slow clicks would show where he is now, and nobody shows that for the others
        near = b.az[(b.t < o["first"]) & (abs(turn(b.az - o["az"])) < BEAM)][-20:]
        if len(near):
            add(1, i, float(turn(o["az"] + np.median(turn(near - o["az"])))))

    for i in range(5, seconds // STEP + 1):
        for a, first, last in known.get(i, []):
            o = next((o for o in live if abs(turn(o["az"] - a)) < 10 and first <= o["last"] + HUSH), None)
            if o:
                o["last"] = max(o["last"], last)
            else:
                live.append(dict(az=a, first=first, last=last, over=False))
                if when == "known":
                    own(live[-1], i)
        for o in live:
            if not o["over"] and i * STEP - o["last"] >= HUSH:
                o["over"] = True
                if when == "over":
                    own(o, i)
        if i >= 8 and i <= last_step:
            for a in others(b, i, [o["az"] for o in live]):
                add(0, i, a)
    return out


# ------------------------------------------------------------------ the comparison
def matched(table, loud=LOUD, crowd=CROWD, pace=99.):
    """table: season, recording, week, who, silence, share, loudness, pace, crowd, again. For each caller with peers: week, season, again, share of peers that hunt again,
    recordings with peers. Callers without: how many"""
    # Equal silence, not nearly equal: so every silence of another whale that lasts as long counts once, at the moment it is as long. With a range, whales that came back
    # before they had been silent for as long would count too, and the others would seem to come back too often. Nor is a mean taken over recordings first: a recording with
    # several short rests would count as little as one with a single long rest.
    out, lost = [], 0
    table = table[table[:, 8] <= crowd]
    for c in table[table[:, 3] == 1]:
        p = table[(table[:, 3] == 0) & (table[:, 0] == c[0]) & (table[:, 1] != c[1])]
        p = p[(p[:, 4] == c[4]) & (p[:, 5] >= c[5] / SHARE) & (p[:, 5] <= c[5] * SHARE) & (abs(p[:, 6] - c[6]) <= loud) & (abs(np.log(p[:, 7] / c[7])) <= pace)]
        r = len(np.unique(p[:, 1]))
        if r < PEERS:
            lost += 1
            continue
        out.append((c[2], c[0], c[9], p[:, 9].mean(), r))
    return np.array(out).reshape(-1, 5), lost


def verdict(x, reps=REPS, seed=0):
    """x: week, season, again, expected"""
    u, k = np.unique(x[:, 0], return_inverse=True)
    N, A, E = np.bincount(k).astype(float), np.bincount(k, x[:, 2]), np.bincount(k, x[:, 3])
    j = np.random.default_rng(seed).integers(0, len(u), (reps, len(u)))
    diff = (A.sum() - E.sum()) / N.sum()
    lo, hi = np.percentile((A[j].sum(1) - E[j].sum(1)) / N[j].sum(1), [2.5, 97.5])
    ratio = A.sum() / E.sum()
    rlo, rhi = np.percentile(A[j].sum(1) / E[j].sum(1), [2.5, 97.5])
    big = np.argmax(abs(A - E))
    rest = np.arange(len(u)) != big
    without = (A[rest].sum() - E[rest].sum()) / N[rest].sum()
    seasons = [(x[x[:, 1] == y, 2] - x[x[:, 1] == y, 3]).mean() for y in np.unique(x[:, 1])]
    yes = hi < 0 and without < 0 and max(seasons) < 0
    word = "THE CALL ADDS" if yes else "IT DOES NOT ADD WHAT THE FINDING HAS" if rlo > FINDING else "UNDECIDED"
    return dict(word=word, n=int(N.sum()), weeks=len(u), seen=int(A.sum()), expected=E.sum(), diff=diff, lo=lo, hi=hi, ratio=ratio, rlo=rlo, rhi=rhi, without=without, seasons=seasons)


def week(name):
    d = name.split(".")[1]
    return int(np.datetime64(f"{d[:4]}-{d[4:6]}-{d[6:8]}").astype("datetime64[D]").astype(int)) // 7


def load(work, seasons, outcome, backward=False, when="over"):
    out, files = [], [work / (r["recording"] + ".npz") for y in seasons for r in sorted(pick(y), key=lambda r: r["recording"])]
    for k, p in enumerate(files):
        z, r = np.load(p), np.load(work / "rows" / p.name)["backward" if backward else "forward"]
        t, az, s, n = z["t"].astype(float), z["az"].astype(float), z["s"].astype(float), int(z["seconds"])
        if backward:
            t, az, s = n - t[::-1], az[::-1], s[::-1]
        m = (t >= 0) & (t < n)
        t, az, s = t[m], az[m], s[m]
        out += [(int(YEAR[p.name.split(".")[0]]), k, week(p.name), *m) for m in recording(t, az, s, n, r, outcome, when)]
    return np.array(out, float), len(files)


def show(label, v):
    print(f"{label:<44}{v['seen']:>4} of {v['n']:<4} expected {v['expected']:5.1f}  difference {100 * v['diff']:+5.1f} points ({100 * v['lo']:+.1f} to {100 * v['hi']:+.1f})  "
          f"ratio {v['ratio']:.2f} ({v['rlo']:.2f} to {v['rhi']:.2f})  {v['weeks']} weeks")


def by_silence(t):
    """Check of the measure: whales silent for longer should come back less often"""
    for a in 20, 40, 80, 160, 240:
        p = t[(t[:, 3] == 0) & (t[:, 4] == a)]
        if len(p):
            print(f"  other whales silent for {a} s: hunt again in {p[:, 9].mean():.0%} of {len(p)}, {len(np.unique(p[:, 1]))} recordings")


def count(work, seasons):
    for when in "over", "known":
        t, files = load(work, seasons, False, when=when)
        print(f"moment '{when}': {files} recordings, {int(t[:, 3].sum())} callers, {int((t[:, 3] == 0).sum())} moments of other whales in {len(set(t[t[:, 3] == 0, 1]))} recordings")
        for y in sorted(set(t[:, 0])):
            x, lost = matched(t[t[:, 0] == y])
            c = t[(t[:, 0] == y) & (t[:, 3] == 1)]
            print(f"  {int(y)}: {len(x)} callers with peers in {len(set(x[:, 0]))} weeks, {lost} without. Peers in a median of {np.median(x[:, 4]):.0f} recordings. "
                  f"Silence {np.percentile(c[:, 4], [25, 50, 75])} s, loudness {np.median(c[:, 6]):.1f} dB, others {np.median(t[(t[:, 0] == y) & (t[:, 3] == 0), 6]):.1f} dB")


def score(work, seasons):
    t, files = load(work, seasons, True)
    x, lost = matched(t)
    v = verdict(x)
    print(f"{files} recordings, {lost} callers without peers")
    show("PLANNED: 20 s after the last slow click", v)
    print("  ->", v["word"], f"  without the heaviest week {100 * v['without']:+.1f}, seasons", [f"{100 * s:+.1f}" for s in v["seasons"]])
    print("Without a vote")
    by_silence(t)
    for y in sorted(set(x[:, 1])):
        show(f"  {int(y)}", verdict(x[x[:, 1] == y]))
    show("  peers of any loudness", verdict(matched(t, 99)[0]))
    show("  peers of like pace, within 20%", verdict(matched(t, pace=.2)[0]))
    show("  crowded silences too", verdict(matched(t, crowd=1e9)[0]))
    k = t[t[:, 3] == 1]
    for lab, f in (("  callers silent up to 60 s", lambda c: c[:, 4] <= 60), ("  callers silent longer", lambda c: c[:, 4] > 60), ("  louder half of the callers", lambda c: c[:, 6] >= np.median(k[:, 6])), ("  fainter half", lambda c: c[:, 6] < np.median(k[:, 6]))):
        y = matched(t[(t[:, 3] == 0) | f(t)])[0]
        if len(set(y[:, 0])) > 2:
            show(lab, verdict(y))
    show("  when the row is first known", verdict(matched(load(work, seasons, True, when="known")[0])[0]))
    show("  MIRROR: had he hunted just before the row?", verdict(matched(load(work, seasons, True, backward=True)[0])[0]))


# ------------------------------------------------------------------ made-up whales
def whale(rng, seconds, p, pace, habit):
    """Hunting spells and silences. Returns click times and the silences after each spell, each with a flag 'the dive is over'"""
    t, now, gaps = [], -rng.uniform(0, 200), []
    while now < seconds:
        end = now + rng.exponential(p["spell"])
        x = np.arange(now, end, pace)
        t.append(x + rng.normal(0, .02, len(x)))
        over = rng.random() < p["over"]
        rest = rng.exponential(1500) + 300 if over else 15 + rng.exponential(p["rest"] * habit)
        gaps.append((end, min(end + rest, seconds), over))
        now = end + rest
    return np.concatenate(t), gaps


def made_up_recording(rng, p, habit, seconds=530):
    T, A, S, L = [], [], [], []

    def add(t, az, level, low):
        T.append(t); A.append(az + rng.normal(0, 1, len(t))); S.append(level + rng.normal(0, 2, len(t))); L.append(rng.uniform(*low, len(t)))

    def heard(t, loud, mine, drift):
        """A whale fades in and out by p['fade'] dB as it turns, in waves of 1 to 4 minutes. Loud clicks are caught more often"""
        level = loud + p["fade"] * np.sin(2 * np.pi * (t / rng.uniform(60, 240) + rng.random()))
        see = rng.random(len(t)) < np.clip((level - 11.8) / 6, 0 if p["fade"] else .15, .95)
        add(t[see], mine + drift / 60 * t[see], level[see], (.1, .5))

    for _ in range(1 + rng.poisson(p["company"])):
        az, loud, caller = rng.uniform(-180, 180), 13 + rng.exponential(5), rng.random() < p["callers"]
        pace = rng.uniform(.6, 1.1) + (p["big"] if caller else 0)
        t, gaps = whale(rng, seconds, p, pace, habit * np.exp(p["kind"] * (pace - .85)))
        loud += p["louder"] if caller else 0
        drift = .3 * rng.standard_t(3)            # degrees a minute, spread as measured in T-2038
        heard(t, loud, az, drift)
        if rng.random() < p["crossing"]:                                       # another whale in the same direction
            heard(whale(rng, seconds, p, rng.uniform(.6, 1.1), habit)[0], 13 + rng.exponential(5), az + rng.normal(0, 3), .3 * rng.standard_t(3))
        for a, e, over in gaps if caller else []:
            if e - a > 35 and (over or not p["end_only"]) and rng.random() < .6:
                x = a + rng.uniform(4, 15) + np.cumsum(rng.normal(6, .25, rng.integers(6, 14)))
                x = x if p["inside"] else x[x < e - 3]
                add(x, az + drift / 60 * x, loud + 3, (.7, .95))
    n = rng.poisson(p["noise"])
    T.append(rng.uniform(0, seconds, n)); A.append(rng.uniform(-180, 180, n)); S.append(12 + rng.exponential(2, n)); L.append(rng.uniform(.1, .9, n))
    T, A, S, L = map(np.concatenate, (T, A, S, L))
    m = (T > 0) & (T < seconds)
    o = np.argsort(T[m], kind="stable")
    return T[m][o], turn(A[m][o]), S[m][o], L[m][o], seconds


BASE = dict(spell=110, rest=60, over=.1, company=2.0, callers=.35, louder=0., fade=0., crossing=0., big=0., kind=0., end_only=False, inside=False, noise=40)
WORLDS = {"no link": {}, "callers 6 dB louder": dict(louder=6.), "whales fade in and out by 6 dB": dict(fade=6.), "another whale behind every third": dict(crossing=.33),
          "slow clicks run into the next hunt": dict(inside=True), "all of these": dict(louder=6., fade=6., crossing=.33, company=4.),
          "ARTEFACT callers are big slow whales that rest longer": dict(big=.25, kind=2.), "LINK slow clicks only when the dive is over": dict(end_only=True)}
WEEKS, IN_WEEK = 300, 5


def made_up(work, name, callers, recordings, trials=400):
    """One world: 1,500 recordings (3,000 without a link) in weeks with habits of their own, then studies of the real size drawn from it by whole weeks"""
    path = work / ("world-" + str(list(WORLDS).index(name)) + ".npy")
    weeks = WEEKS if WORLDS[name] else 2 * WEEKS
    if not path.exists():
        rng, table = np.random.default_rng(1), []
        for w in range(weeks):
            habit = np.exp(rng.normal(0, .4))
            for k in range(IN_WEEK):
                t, az, s, low, sec = made_up_recording(rng, BASE | WORLDS[name], habit)
                table += [(2022 + 2 * (w % 2), w * IN_WEEK + k, w, *m) for m in recording(t, az, s, sec, slow_rows(t, az, s, low, sec), True)]
        np.save(path, np.array(table, float))
    table = np.load(path)
    whole = matched(table)[0]
    print(f"{name}: {int((table[:, 3] == 1).sum())} callers in {weeks * IN_WEEK} recordings, {len(whole)} with peers, hunt again {whole[:, 2].mean():.2f}, expected {whole[:, 3].mean():.2f}", flush=True)
    link = name.startswith(("ARTEFACT", "LINK"))
    for effect in (0.,) if link else (0., .2, 1 - FINDING, .5):
        rng, words, size = np.random.default_rng(2), [], []
        for _ in range(trials):
            x = table[np.isin(table[:, 2], rng.permutation(weeks)[:round(recordings / IN_WEEK)])].copy()
            c = rng.permutation(np.flatnonzero(x[:, 3] == 1))
            keep = c[:callers]
            x[keep, 9] *= rng.random(len(keep)) >= effect
            y = matched(np.delete(x, c[callers:], 0))[0]
            v = verdict(y, 400)
            words.append(v["word"])
            size.append(v["n"])
        print(f"    share of returns taken away {effect:.2f}: adds {words.count('THE CALL ADDS') / trials:.1%}, not what the finding has {words.count('IT DOES NOT ADD WHAT THE FINDING HAS') / trials:.1%}, "
              f"undecided {words.count('UNDECIDED') / trials:.1%}  ({np.median(size):.0f} callers with peers)", flush=True)


if __name__ == "__main__":
    what, *a = sys.argv[1:]
    if what == "made-up":
        for w in WORLDS:
            made_up(Path(a[0]), w, int(a[1]), int(a[2]))
    else:
        w = Path(a[0])
        {"clicks": lambda: clicks(w, a[1:]), "rows": lambda: rows(w), "count": lambda: count(w, a[1:]), "score": lambda: score(w, a[1:])}[what]()
