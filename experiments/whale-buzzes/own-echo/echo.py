"""Has a quick row of clicks its own echo off the surface, as late as the usual clicks of the whale have theirs? The rule is in plan.md, public before the count

    python3 echo.py draw CLOSING-IN FOLDER...    rows.csv.gz: every row of ../buzzes.csv, moments without a row on the same tracks, the direction, and the usual clicks around.
                                                 CLOSING-IN: experiments/closing-in of the branch research/closing-in of github.com/lemonleks/whales2human, FOLDER: what its hear.py keeps
    python3 echo.py try SOUND PROCESSES          the rows that it was set up with
    python3 echo.py count SOUND PROCESSES        echoes.csv and what it says. SOUND: a folder with the recordings of the table

Needs numpy, scipy and soundfile"""

import collections
import csv
import gzip
import multiprocessing
import pathlib
import sys

import numpy as np
from scipy import ndimage

HERE = pathlib.Path(__file__).resolve().parent
FS = 16000
AROUND, FREE = 30, 3  # s of usual clicks before and after a row; s between a moment and any row
LEAST, FEWEST, FEW = 2.5, 12, 10  # a pulse stands out of its 41 ms by so many times the usual jitter; usual clicks that are needed; pulses that are needed
EARLIEST, LATEST, CLEAR, SAME = 25, 1300, 10, 3  # ms from a click to its echo, searched; how far an echo must stand out of all other delays; ms by which both halves of the clicks may differ
CLOSE = 40  # ms: a nearer echo drowns in what follows the click itself
LOUD, AFTER, SHOUT, MOST = .6, 100, 4, 5  # a pulse over this share of the usual clicks is one, and does not count, nor what comes so many ms after it; louder pulses hide an echo at their ms; most that a ms counts
NEAR, WIDE = 4, 400  # ms: so near to the echo of the usual clicks, against all other delays so far around it
SLOW = 400  # ms: a whale's usual clicks do not come twice in it
FAR_UP, EVEN = .95, .95


def table(path):
    with (gzip.open(path, "rt") if path.suffix == ".gz" else open(path)) as f:
        return list(csv.DictReader(f))


def draw(programs, *folders):
    sys.path.insert(0, programs)
    import buzzes

    sides, rng = buzzes.buzz_sides, np.random.default_rng(1500)
    tried = {r["buzz"] for r in table(HERE.parent / "ear-of-a-model" / "moments.csv") if r["pilot"]} | {r["buzz"] for r in table(HERE.parent / "two-recorders" / "rows.csv") if r["set_up"]}
    rows, busy, out = table(HERE.parent / "buzzes.csv"), collections.defaultdict(list), []
    for r in rows:
        at = float(r["second_in_recording"])
        busy[r["recording"]].append((at, at + float(r["lasts_s"] or 0)))

    def track(rec, stamp, name, middle, late):
        """Of the tracks with this rounded bearing the one whose delays the row has"""
        cal, found = sides.listen.array(rec, stamp), []
        for path in (p for f in folders for p in (pathlib.Path(f) / rec).glob(f"*.{stamp}.npz")):
            with np.load(path) as z:
                clicks, where = z["clicks"], z["where"]
            for whale in np.unique(where[:, 0]):
                if sides.bearing({"where": where}, whale, cal) == name:
                    w = where[where[:, 0] == whale]
                    own = sides.late(np.array([np.interp(middle, w[:, 1], w[:, q]) for q in (2, 3, 4)]), cal)[0] * 1e6
                    found.append((np.abs(own - own.min() - late).max(), len(found), w, clicks[clicks[:, 0] == whale, 1]))
        off, _, w, t = min(found)
        assert off < 2, (rec, stamp, name, off)
        return cal, w, t

    for r in rows:
        rec, stamp, _, name = r["buzz"].split("_")
        at, lasts = float(r["second_in_recording"]), max(float(r["lasts_s"] or 0), 1)
        cal, where, t = track(rec, stamp, f"{float(name):.1f}", at + float(r["lasts_s"] or 0) / 2, np.array([float(r[f"late{k}_us"]) for k in range(1, 5)]))
        free = [s for s in np.arange(np.ceil(t[0]), t[-1] - lasts, .5) if np.sum(np.abs(t - s - lasts / 2) < 5) >= 4 and all(s + lasts + FREE < a or s - FREE > b for a, b in busy[r["recording"]])]
        for kind, s in [("row", at), *(("usual clicks", s) for s in rng.permutation(free)[:1])]:
            v = np.array([np.interp(s + lasts / 2, where[:, 1], where[:, q]) for q in (2, 3, 4)])
            v /= np.linalg.norm(v)
            up = np.array(cal["up"])
            level = v - (v @ up) * up
            level /= np.linalg.norm(level)
            u = t[(t > s - AROUND) & (t < s + lasts + AROUND) & ((t < s - .3) | (t > s + lasts + .3))]
            row = dict(kind=kind, buzz=r["buzz"], set_up="yes" if r["buzz"] in tried else "", second=round(float(s), 3), lasts_s=lasts, height=round(float(np.degrees(np.arcsin(v @ up))), 1))
            # when the sound comes to each hydrophone, us, from the direction of the whale, and what one step to its side or upwards adds: late = side cos(height) + up sin(height)
            row |= {f"side{k}": round(float(q) * 1e6, 1) for k, q in enumerate(sides.late(level, cal)[0], 1)} | {f"up{k}": round(float(q) * 1e6, 1) for k, q in enumerate(sides.late(up, cal)[0], 1)}
            out.append(row | dict(usual=" ".join(f"{q - s:.3f}" for q in u)))
    with gzip.open(HERE / "rows.csv.gz", "wt", newline="") as f:
        o = csv.DictWriter(f, out[0], lineterminator="\n")
        o.writeheader()
        o.writerows(out)
    print(collections.Counter((r["kind"], r["set_up"]) for r in out))


def stands_out(y):
    """How far each ms of a sound stands out of the 41 around it, in units of the usual jitter"""
    e = np.log(np.convolve(np.mean(y[:len(y) // 16 * 16].reshape(-1, 16) ** 2, 1), [.5, 1, .5], "same") + 1e-12)
    e -= ndimage.median_filter(e, 41, mode="nearest")
    return e / (np.median(np.abs(e)) / .6745)


def smooth(x, n):
    return np.convolve(x, np.ones(n) / n, "same")


def far_out(s):
    """The highest of these, in units of the usual jitter, and where"""
    k = int(np.argmax(s))
    return float((s[k] - np.median(s)) / (np.median(np.abs(s - np.median(s))) / .6745)), k


def not_loudest(j, at, level):
    """If a window of 0.4 s is laid at random over click j: how often there is a louder one in it. The usual clicks of a whale come once in 0.4 s at most, so if they are the loudest they get 0"""
    up = at[level > level[j]]
    before, after = up[up < at[j]], up[up > at[j]]
    return 1 - max(0, (min(at[j] - before[-1], SLOW) if len(before) else SLOW) + (min(after[0] - at[j], SLOW) if len(after) else SLOW) - SLOW) / SLOW


def one(job):
    r, path = job
    sys.path.insert(0, str(HERE.parent / "by-ear"))  # another listen.py than that of the drawing
    import listen
    import soundfile

    at, lasts = float(r["second"]), float(r["lasts_s"])
    begin = max(at - AROUND - 1, 0)
    with soundfile.SoundFile(path) as s:
        s.seek(int(begin * FS))
        x = s.read(int((at + lasts + AROUND + 3 - begin) * FS), always_2d=True).T
    f, n = np.fft.rfftfreq(x.shape[1], 1 / FS), x.shape[1]
    edge = lambda q: 0.5 + 0.5 * np.sin(np.pi * np.clip(q, -0.5, 0.5))
    X = np.array([np.fft.rfft(c) / np.maximum(np.interp(f, np.linspace(0, FS / 2, 257), listen.level(c)), 1e-12) for c in x]) * edge((f - 2300) / 200) * edge((7600 - f) / 200)
    side, up = (np.array([float(r[f"{q}{k}"]) for k in range(1, 5)]) * 1e-6 for q in ("side", "up"))

    def beam(height):
        late = side * np.cos(np.radians(height)) + up * np.sin(np.radians(height))
        return stands_out(np.fft.irfft((X * np.exp(2j * np.pi * f * late[:, None])).sum(0), n))
    height, direct = float(r["height"]), beam(float(r["height"]))
    zero = (at - begin) * 1000
    k = np.round(zero + np.array([float(q) for q in r["usual"].split()]) * 1000).astype(int)
    k = k[(k > 3) & (k < len(direct) - 4)]
    if len(k) < FEWEST:
        return dict(why="few usual clicks")
    k = np.unique([q - 3 + np.argmax(direct[q - 3:q + 4]) for q in k])  # the ms at which it is loudest
    middle, lags, best = zero + lasts * 500, np.arange(EARLIEST, LATEST), (0,)
    heights = np.arange(max(height + 4, 8), 89, 4)
    L = {q: np.clip(beam(q), -3, 8) for q in heights}

    def stack(e, rate, clicks, delays, counts=None):
        """The mean of what comes so many ms after these clicks"""
        p = clicks + np.round(rate * (clicks - middle)).astype(int)
        ok = (p + delays[0] >= 0) & (p + delays[-1] < len(e))
        v = e[p[ok][:, None] + delays]
        there = np.isfinite(v) * (1 if counts is None else counts[ok][:, None])
        return np.nansum(v * there, 0) / np.maximum(there.sum(0), 1e-9) if ok.sum() >= FEW / 2 else np.zeros(len(delays))
    # The echo of the usual clicks: from which height, after how many ms, and how much sooner or later it comes each second as the whale moves
    for wide, some, rates in ((9, heights[::2], np.arange(-1.6, 1.61, .2) / 1000), (3, None, None)):
        if some is None:
            if len(best) < 4:  # nowhere anything after the usual clicks that could be compared
                return dict(why="no clear echo of the usual clicks", usual_clicks=len(k))
            _, h, rate, _ = best
            some, rates, best = heights[np.abs(heights - h) <= 8], rate + np.arange(-.2, .21, .05) / 1000, (0,)
        for h in some:
            e = smooth(L[h], wide)
            for rate in rates:
                score, j = far_out(stack(e, rate, k, lags))
                best = max(best, (score, h, rate, int(lags[j])))
    if len(best) < 4:
        return dict(why="no clear echo of the usual clicks", usual_clicks=len(k))
    score, h, rate, lag = best
    halves = [int(lags[far_out(stack(smooth(L[h], 3), rate, q, lags))[1]]) for q in (k[::2], k[1::2])]
    out = dict(usual_clicks=len(k), echo_ms=lag, echo_height=round(float(h)), ms_in_a_second=round(rate * 1000, 2), stands_out=round(score, 1), halves=" ".join(map(str, halves)))
    if max(abs(q - lag) for q in halves) > SAME or score < CLEAR:
        return out | dict(why="no clear echo of the usual clicks")
    if lag < CLOSE:
        return out | dict(why="echo too near")
    pulses = np.flatnonzero((direct[1:-1] > direct[:-2]) & (direct[1:-1] >= direct[2:]) & (direct[1:-1] > LEAST)) + 1
    loud = pulses[direct[pulses] >= LOUD * np.median(direct[k])]
    row = pulses[(pulses >= zero - 50) & (pulses <= zero + lasts * 1000 + 50)]
    row = np.array([p for p in row if not np.any((loud <= p) & (loud > p - AFTER))], int)
    quick = np.array([not_loudest(j, row, direct[row]) for j in range(len(row))])
    out |= dict(clicks=len(row), quick=round(float(quick.sum()), 1))
    if quick.sum() < FEW:
        return out | dict(why="few quick clicks")
    # An echo can not be heard while something loud comes straight from the whale, and the echoes of its loud clicks are no echoes of the row
    e = np.clip(L[h], -3, MOST)
    for at_, more in ((pulses[direct[pulses] > SHOUT], range(-1, 2)), (loud + lag + np.round(rate * (loud - middle)).astype(int), range(-3, 9))):
        for q in more:
            p = at_ + q
            e[p[(p >= 0) & (p < len(e))]] = np.nan
    there = np.isfinite(e)
    many = np.convolve(there, np.ones(3), "same")
    e = np.where(many > 0, np.convolve(np.where(there, e, 0), np.ones(3), "same") / np.maximum(many, 1), np.nan)
    wide = np.arange(max(lag - WIDE, 6), lag + WIDE + 1)
    near = np.abs(wide - lag) <= NEAR
    others = [c for c in range(wide[0] + NEAR, wide[-1] - NEAR + 1, 2 * NEAR + 1) if abs(c - lag) > 3 * NEAR]

    def rank(counts):
        """At how many of the other delays less comes after these clicks than at the delay of the echo, and whether nothing stands higher"""
        R = stack(e, rate, row, wide, counts)
        return round(float(np.mean([np.nanmax(R[near]) > np.nanmax(R[np.abs(wide - c) <= NEAR]) for c in others])), 3), np.nanmax(R[near]) >= np.nanmax(R)
    own, highest = rank(quick)
    return out | dict(why="", rank=own, highest="yes" if highest else "", rank_of_all=rank(None)[0])


def safely(job):
    """A row that breaks the program is named and does not count. It does not stop the others"""
    try:
        return one(job)
    except Exception as e:
        return dict(why=f"failed: {e!r}")


def main(what, sound, processes):
    readers, even = {r["buzz"]: r for r in table(HERE.parent / "buzzes.csv")}, {r["buzz"]: float(r["more_even_than"]) for r in table(HERE.parent / "ear-of-a-model" / "even.csv")}
    rows = [r for r in table(HERE / "rows.csv.gz") if (r["set_up"] == "yes") == (what == "try")]
    jobs = [(r, pathlib.Path(sound) / readers[r["buzz"]]["recording"].rsplit("/", 1)[1]) for r in rows]
    if what == "try":
        jobs = [j for j in jobs if j[1].exists()]
        rows = [r for r, _ in jobs]
    with multiprocessing.Pool(int(processes)) as pool:
        got = list(pool.imap(safely, jobs, 4))
    for r, g in zip(rows, got):
        b = readers[r["buzz"]]
        r |= g | dict(what=r["kind"] if r["kind"] != "row" else {"BB": "flagged", "NN": "both none"}.get(b["reader_one"] + b["reader_two"], "between"), even="yes" if even.get(r["buzz"], 0) >= EVEN else "",
                      blake="yes" if b["place"] == "Blake Escarpment" else "", day=b["recorder"] + b["start_utc"][:10], stop=b["usual_clicks_stop"], level=float(b["db_over_noise"] or 0))
        r["own"] = "" if r["why"] else "yes" if r["rank"] > FAR_UP else "no"
        r["all_own"] = "" if r["why"] else "yes" if r["rank_of_all"] > FAR_UP else "no"
    fields = "kind buzz set_up what even second lasts_s why usual_clicks echo_ms echo_height ms_in_a_second stands_out halves clicks quick rank highest rank_of_all own".split()
    with open(HERE / ("try.csv" if what == "try" else "echoes.csv"), "w", newline="") as f:
        o = csv.DictWriter(f, fields, extrasaction="ignore", lineterminator="\n")
        o.writeheader()
        o.writerows(rows)
    print(f"{len(rows)} rows and moments:", ", ".join(f"{k or 'tested'} {n}" for k, n in collections.Counter(r["why"] for r in rows).most_common()))
    rows = [r for r in rows if not r["why"]]
    days = np.unique([r["day"] for r in rows])
    place = {d: k for k, d in enumerate(days)}
    draws = np.random.default_rng(1).multinomial(len(days), np.full(len(days), 1 / len(days)), 4000)

    def share(k):
        at = [place[r["day"]] for r in k]
        some, all_ = np.bincount(at, [r["own"] == "yes" for r in k], len(days)), np.bincount(at, minlength=len(days))
        return some.sum() / all_.sum(), draws @ some / np.maximum(draws @ all_, 1e-9)

    def tell(name, k):
        if k:
            s, d = share(k)
            print(f"{name}: {sum(r['own'] == 'yes' for r in k)} of {len(k)} have their own echo, {s:.0%} ({np.percentile(d, 2.5):.0%} to {np.percentile(d, 97.5):.0%}), on {len({r['day'] for r in k})} dates, the highest of all delays {sum(r['highest'] == 'yes' for r in k) / len(k):.0%}"
                  f". If the loudest clicks count as much as the others: {sum(r['all_own'] == 'yes' for r in k) / len(k):.0%}")
        return share(k) if k else (0, np.zeros(len(draws)))
    same = lambda some: [r for r in rows if r["kind"] != "row" and r["buzz"] in {q["buzz"] for q in some}]  # the moments of usual clicks on the same tracks
    for where, inside in (("Blake Escarpment", "yes"), ("the other places", "")):
        flagged = [r for r in rows if r["kind"] == "row" and r["what"] == "flagged" and r["blake"] == inside]
        plain, sure = [r for r in flagged if not r["even"]], [r for r in flagged if r["even"]]
        print(f"\n{where}")
        u, e, c = tell("Both flag it, no even row", plain), tell("Both flag it, with an even row", sure), tell("Usual clicks on the tracks of those without an even row", same(plain))
        tell("Usual clicks on the tracks of all flagged ones", same(flagged))
        if plain and sure:
            gap, ratio = u[1] - c[1], (u[1] - c[1]) / np.maximum(e[1] - c[1], .01)
            print(f"Without an even row less usual clicks: {u[0] - c[0]:+.0%} ({np.percentile(gap, 2.5):+.0%} to {np.percentile(gap, 97.5):+.0%}). As a part of what the even ones have over usual clicks: {(u[0] - c[0]) / max(e[0] - c[0], .01):.2f} ({np.percentile(ratio, 2.5):.2f} to {np.percentile(ratio, 97.5):.2f})")
        for name in ("between", "both none"):
            tell(name[0].upper() + name[1:], [r for r in rows if r["kind"] == "row" and r["what"] == name and r["blake"] == inside])
        for name, f in (("its loud usual clicks stop", lambda r: r["stop"] == "yes"), ("they do not", lambda r: r["stop"] == "no"), ("not known", lambda r: not r["stop"]), ("under 12 dB", lambda r: r["level"] < 12), ("12 to 14 dB", lambda r: 12 <= r["level"] < 14), ("14 dB or more", lambda r: r["level"] >= 14)):
            tell(f"   Flagged, {name}", [r for r in flagged if f(r)])


if __name__ == "__main__":
    if sys.argv[1:2] == ["draw"] and len(sys.argv) > 3:
        draw(*sys.argv[2:])
    elif sys.argv[1:2] in (["try"], ["count"]) and len(sys.argv) == 4:
        main(*sys.argv[1:])
    else:
        sys.exit(__doc__)
