"""Is there an even row of quick clicks in the sound? Arithmetic alone, no model. The rule is in plan-even.md, public before the count

    python3 even.py measure FOLDER      FOLDER/even.npz: how even each sound of moments.csv is, window by window. FOLDER: the sounds of `ear.py cut`
    python3 even.py count FOLDER        even.csv, one line for each row of the table, and what it says of the likely buzzes
    python3 even.py pace FOLDER         writes the true step from click to click into even.csv: the step that fits best can be 3, 5 or 7 times as long
    python3 even.py slow FOLDER         the same for slower rows, a click every 88 to 252 ms: slow.csv and what it says
    python3 even.py crowd FOLDER        after the count: why are the likely buzzes of Blake Escarpment less even?
    python3 even.py ear FOLDER WHO      the same for what a model hears (heard.csv), astra or neon
    python3 even.py try                 made-up sounds: an even row, as many clicks without order, clicks with an echo, noise

Needs numpy and soundfile"""

import csv
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
FS, LONG = 16000, 12000  # samples per second, ms of a sound
WINDOW, STEP = 400, 50  # ms
LAGS = np.arange(15, 100)  # ms from click to click
AROUND, MOST = 20, 3  # ms to each side against which a click stands out, and so many times the usual jitter a loud click counts at most
SLACK = 300  # ms around the seconds that are asked for
HIGH = .95  # more even than this share of the empty moments at the same seconds


def table(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def stands_out(x):
    """How far each ms stands out of the 41 around it, a loud click no more than a faint one"""
    x = np.pad(x[:LONG * 16], (0, max(0, LONG * 16 - len(x))))
    e = np.log(np.convolve(np.mean(x.reshape(LONG, 16) ** 2, 1), [.5, 1, .5], "same") + 1e-7)
    over = e - np.median(np.lib.stride_tricks.sliding_window_view(np.pad(e, AROUND, "edge"), 2 * AROUND + 1), 1)
    return np.clip(over / (np.median(np.abs(over)) / .6745), 0, MOST)


def slower(x, window=300, lags=np.arange(22, 64), every=12):
    """The same for steps of 88 to 252 ms, in grains of 4 ms: windows of 1.2 s, and each click drawn out over some 9 ms, because a slower row is less exact"""
    d = np.convolve(stands_out(x), np.hanning(19)[1:-1] / np.hanning(19).sum(), "same")[::4]
    reach = 2 * lags[-1] + 4
    starts = np.arange(0, len(d) - window - reach, every)
    best, step = np.zeros(len(starts), np.float32), np.zeros(len(starts), np.int16)
    for j, i in enumerate(starts):
        a = d[i:i + window] - d[i:i + window].mean()
        later = np.lib.stride_tricks.sliding_window_view(d[i:i + window + reach], window)[:reach]
        r = later @ a / (a.std() * later.std(1) * window + 1e-9)
        q = np.minimum(np.max([r[lags + k] for k in (-1, 0, 1)], 0), np.max([r[2 * lags + k] for k in (-2, -1, 0, 1, 2)], 0)) - np.maximum(np.maximum(r[lags // 2], r[3 * lags // 2]), 0)
        best[j], step[j] = q.max(), 4 * lags[q.argmax()]
    return best, step, (starts * 4 + window * 2) / 1000


def even(x):
    """For each window: how much more like itself the sound is after one and after two steps than after a half and after one and a half, and the best step in ms"""
    d = stands_out(x)
    reach = 2 * LAGS[-1] + 3
    starts = np.arange(0, LONG - WINDOW - reach, STEP)
    best, step = np.zeros(len(starts), np.float32), np.zeros(len(starts), np.int16)
    for j, i in enumerate(starts):
        a = d[i:i + WINDOW] - d[i:i + WINDOW].mean()
        later = np.lib.stride_tricks.sliding_window_view(d[i:i + WINDOW + reach], WINDOW)[:reach]
        r = later @ a / (a.std() * later.std(1) * WINDOW + 1e-9)
        one = np.max([r[LAGS + k] for k in (-1, 0, 1)], 0)
        two = np.max([r[2 * LAGS + k] for k in (-2, -1, 0, 1, 2)], 0)
        q = np.minimum(one, two) - np.maximum(np.maximum(r[LAGS // 2], r[3 * LAGS // 2]), 0)
        best[j], step[j] = q.max(), LAGS[q.argmax()]
    return best, step


def measure(folder):
    import soundfile

    names, best, step = [r["moment"] for r in table(HERE / "moments.csv")], [], []
    for n in names:
        b, s = even(soundfile.read(folder / f"{n}.flac")[0])
        best.append(b)
        step.append(s)
    np.savez_compressed(folder / "even.npz", moment=np.array(names), best=np.array(best), step=np.array(step))


def where(a, z):
    """The windows whose middle lies within these seconds"""
    middle = np.arange(0, LONG - WINDOW - 2 * LAGS[-1] - 3, STEP) + WINDOW / 2
    k = (middle >= a * 1000 - SLACK) & (middle <= z * 1000 + SLACK)
    return k if k.any() else np.abs(middle - np.clip((a + z) * 500, middle[0], middle[-1])) <= STEP


def share(values, dates, rng):
    """A mean and its 95% range: whole dates of a place are drawn again"""
    names, k = np.unique(dates, return_inverse=True)
    top, all_ = np.bincount(k, values), np.bincount(k)
    w = rng.multinomial(len(names), np.full(len(names), 1 / len(names)), 4000)
    low, high = np.percentile(w @ top / np.maximum(w @ all_, 1), (2.5, 97.5))
    return f"{np.mean(values):.0%} ({low:.0%} to {high:.0%})"


def load(folder):
    with np.load(folder / "even.npz") as z:
        at, best, step = {n: i for i, n in enumerate(z["moment"])}, z["best"], z["step"]
    readers = {r["buzz"]: r for r in table(HERE.parent / "buzzes.csv")}
    rows = [r | dict(i=at[r["moment"]], a=float(r["mark_s"]), z=min(12, float(r["mark_s"]) + float(r["lasts_s"]))) for r in table(HERE / "moments.csv")]
    for r in rows:
        b = readers[r["buzz"]]
        r |= dict(date=b["place"] + b["start_utc"][:10], db=float(b["db_over_noise"] or 0), counts=r["stands"] == "yes" and r["pilot"] != "yes",
                  what="empty" if r["kind"] == "empty" else {"BB": "both a buzz", "NN": "both none"}.get(b["reader_one"] + b["reader_two"], "between"))
    return rows, best, step


def judge(r, best, step, null):
    """The most even window at the seconds of a row, and the share of the empty moments that are less even at the same seconds"""
    k = where(r["a"], r["z"])
    j = np.flatnonzero(k)[best[r["i"], k].argmax()]
    return best[r["i"], j], step[r["i"], j], np.mean(best[np.ix_(null, k)].max(1) < best[r["i"], j])


def count(folder):
    rng = np.random.default_rng(1)
    rows, best, step = load(folder)
    empty = [r for r in rows if r["what"] == "empty" and r["counts"]]
    null = np.array([r["i"] for r in empty])
    for r in rows:
        r["even"], r["every"], r["rank"] = judge(r, best, step, null[null != r["i"]])
    with open(HERE / "even.csv", "w", newline="") as f:
        o = csv.writer(f, lineterminator="\n")
        o.writerow("moment buzz even every_ms more_even_than".split())
        for r in rows:
            if r["kind"] == "row":
                o.writerow([r["moment"], r["buzz"], f"{r['even']:.2f}", r["every"], f"{r['rank']:.3f}"])
    print(f"An even row of clicks: more even than {HIGH:.0%} of {len(empty)} empty moments at the same seconds. By chance 5%, and in the middle more even than 50%")
    for what in ("both a buzz", "between", "both none"):
        k = [r for r in rows if r["what"] == what and r["counts"]]
        dates = [r["date"] for r in k]
        print(f"{what}, {len(k)}: even {share(np.array([r['rank'] >= HIGH for r in k], float), dates, rng)}, more even than {np.mean([r['rank'] for r in k]):.0%} of the empty moments on average, "
              f"from click to click {np.percentile([r['every'] for r in k if r['rank'] >= HIGH], (10, 50, 90)).round()} ms (tenth, middle, ninth tenth of the even ones)")
    sure = [r for r in rows if r["what"] == "both a buzz" and r["counts"]]
    for low, high in ((0, 11), (11, 14), (14, 99)):
        k = [r for r in sure if low <= r["db"] < high]
        print(f"   both a buzz, {low} to {high} dB over the noise, {len(k)}: even {share(np.array([r['rank'] >= HIGH for r in k], float), [r['date'] for r in k], rng)}")
    away = [r for r in sure if not r["date"].startswith("Blake")]
    print(f"   both a buzz, away from Blake Escarpment, {len(away)}: even {share(np.array([r['rank'] >= HIGH for r in away], float), [r['date'] for r in away], rng)}")
    twin = {r["buzz"]: r for r in empty}
    pairs = [(r, twin[r["buzz"]]) for r in sure if r["buzz"] in twin]
    print(f"{len(pairs)} pairs on the same track, the same seconds: the row is the more even one in {share(np.array([a['even'] > b['even'] for a, b in pairs], float), [a['date'] for a, _ in pairs], rng)}")


def true_step(x, j, fits):
    """The shortest part of the step that fits best after which, and after twice of which, the sound is nearly as much like itself"""
    d, reach = stands_out(x)[j * STEP:], 2 * LAGS[-1] + 3
    a = d[:WINDOW] - d[:WINDOW].mean()
    later = np.lib.stride_tricks.sliding_window_view(d[:WINDOW + reach], WINDOW)[:reach]
    r = later @ a / (a.std() * later.std(1) * WINDOW + 1e-9)
    like = lambda s: min(r[s - 1:s + 2].max(), r[2 * s - 2:2 * s + 3].max())

    def middle(s):  # of the steps that fit as well
        k = [q for q in range(max(s - 3, 8), min(s + 3, LAGS[-1]) + 1) if like(q) > like(s) - 1e-6]
        return k[len(k) // 2]
    for part in (9, 7, 5, 3):
        if fits / part >= 8:
            s = max(range(max(8, int(fits / part) - 1), int(np.ceil(fits / part)) + 2), key=like)
            if like(s) >= .75 * like(fits) and r[s] >= max(r[max(s - 4, 0)], r[s + 4]):
                return middle(s)
    return middle(fits)


def pace(folder):
    import soundfile

    rows, best, step = load(folder)
    rows = {r["moment"]: r for r in rows}
    old = table(HERE / "even.csv")
    for q in old:
        r = rows[q["moment"]]
        k = where(r["a"], r["z"])
        j = np.flatnonzero(k)[best[r["i"], k].argmax()]
        q["every_ms"] = true_step(soundfile.read(folder / f"{q['moment']}.flac")[0], j, int(step[r["i"], j]))
        r["pace"], r["fits"], r["ok"] = q["every_ms"], step[r["i"], j], float(q["more_even_than"]) >= HIGH
    with open(HERE / "even.csv", "w", newline="") as f:
        o = csv.DictWriter(f, old[0], lineterminator="\n")
        o.writeheader()
        o.writerows(old)
    blake = lambda r: r["date"].startswith("Blake")
    for name, inside in (("the even likely buzzes", lambda r: True), ("  of Blake Escarpment", blake), ("  of the other places", lambda r: not blake(r))):
        k = [r for r in rows.values() if r["what"] == "both a buzz" and r["counts"] and r["ok"] and inside(r)]
        v = np.array([r["pace"] for r in k])
        print(f"From click to click, {name}, {len(k)}: {np.percentile(v, (10, 25, 50, 75, 90)).round()} ms (tenth, quarter, middle, three quarters, nine tenths). Another step than the one that fits best in {sum(abs(r['pace'] - r['fits']) > 3 for r in k)}")


def slow(folder):
    import soundfile

    rng = np.random.default_rng(1)
    rows, best, step = load(folder)
    names, found, steps = [r["moment"] for r in rows], [], []
    for n in names:
        b, s, middle = slower(soundfile.read(folder / f"{n}.flac")[0])
        found.append(b)
        steps.append(s)
    found, steps = np.array(found), np.array(steps)
    empty = np.array([r["i"] for r in rows if r["what"] == "empty" and r["counts"]])
    for i, r in enumerate(rows):
        assert r["i"] == i
        null = empty[empty != i]
        r["even"], r["every"], r["rank"] = judge(r, best, step, null)
        k = (middle >= r["a"] - SLACK / 1000) & (middle <= r["z"] + SLACK / 1000)
        k = k if k.any() else np.abs(middle - np.clip((r["a"] + r["z"]) / 2, middle[0], middle[-1])) < .05
        j = np.flatnonzero(k)[found[i, k].argmax()]
        r["slow"], r["slow_every"], r["slow_rank"] = found[i, j], steps[i, j], np.mean(found[np.ix_(null, k)].max(1) < found[i, j])
    with open(HERE / "slow.csv", "w", newline="") as f:
        o = csv.writer(f, lineterminator="\n")
        o.writerow("moment buzz even every_ms more_even_than".split())
        for r in rows:
            if r["kind"] == "row":
                o.writerow([r["moment"], r["buzz"], f"{r['slow']:.2f}", r["slow_every"], f"{r['slow_rank']:.3f}"])
    both = 1 - (1 - HIGH) / 2
    print(f"95% of the empty moments are under {np.median([np.percentile(found[np.ix_(empty, (middle >= r['a'] - .3) & (middle <= r['z'] + .3))].max(1), 95) for r in rows[:200] if r['z'] - r['a'] > 2]):.2f} in the slow measure")
    print(f"Quick: a click every 15 to 99 ms, more even than {HIGH:.0%} of the empty moments. Slow: every 88 to 252 ms, likewise. Either: one of the two above {both:.1%}")
    blake = lambda r: r["date"].startswith("Blake")
    for name, k in (("likely buzzes", [r for r in rows if r["what"] == "both a buzz"]), ("  of Blake Escarpment", [r for r in rows if r["what"] == "both a buzz" and blake(r)]), ("  of the other places", [r for r in rows if r["what"] == "both a buzz" and not blake(r)]),
                    ("between", [r for r in rows if r["what"] == "between"]), ("both none", [r for r in rows if r["what"] == "both none"]), ("empty moments, each against the others", [r for r in rows if r["what"] == "empty"])):
        k = [r for r in k if r["counts"]]
        tell = lambda v: share(np.array(v, float), [r["date"] for r in k], rng)
        print(f"{name}, {len(k)}: quick {tell([r['rank'] >= HIGH for r in k])}, slow {tell([r['slow_rank'] >= HIGH for r in k])}, either {tell([max(r['rank'], r['slow_rank']) >= both for r in k])}")


def crowd(folder):
    """The even rows of the other places again, with the clicks of an empty moment of Blake Escarpment over them: what stands more than 3 times over its noise, so the noise stays as it is"""
    import soundfile

    rng = np.random.default_rng(7)
    rows, best, step = load(folder)
    at_blake = lambda r: r["date"].startswith("Blake")
    empty, sure = [r for r in rows if r["what"] == "empty" and r["counts"]], [r for r in rows if r["what"] == "both a buzz" and r["counts"]]
    for name, inside in (("Blake Escarpment", at_blake), ("the other places", lambda r: not at_blake(r))):
        null, k = np.array([r["i"] for r in empty if inside(r)]), [r for r in sure if inside(r)]
        print(f"{name}: of {len(k)} likely buzzes even against the {len(null)} empty moments of the same places {share(np.array([judge(r, best, step, null)[2] >= HIGH for r in k], float), [r['date'] for r in k], rng)}")
    many, away = [r for r in empty if at_blake(r)], [r for r in sure if not at_blake(r)]
    null = np.array([r["i"] for r in many])
    few = [r for r in empty if not at_blake(r)]

    def sound(r):
        x = soundfile.read(folder / f"{r['moment']}.flac")[0][:LONG * 16]
        return np.pad(x, (0, LONG * 16 - len(x)))

    def is_even(b, r):
        k = where(r["a"], r["z"])
        return np.mean(best[np.ix_(null, k)].max(1) < b[k].max()) >= HIGH
    got = {"Blake": [], "another place": []}
    for r in away:
        x = sound(r)
        for name, k in (("Blake", many), ("another place", [q for q in few if q["buzz"] != r["buzz"]])):
            for _ in range(3):
                c = sound(k[rng.integers(len(k))])
                got[name].append(is_even(even(x + np.sign(c) * np.maximum(np.abs(c) - 3 * np.median(np.abs(c)) / .6745, 0))[0], r))
    print(f"The likely buzzes of the other places against the empty moments of Blake: even {np.mean([is_even(best[r['i']], r) for r in away]):.0%}. With the clicks of an empty moment of Blake over them {np.mean(got['Blake']):.0%}, of another place {np.mean(got['another place']):.0%}")
    readers = {r["buzz"]: r for r in table(HERE.parent / "buzzes.csv")}
    for name, inside in (("Blake Escarpment", at_blake), ("the other places", lambda r: not at_blake(r))):
        for low, high in ((0, 12), (12, 18), (18, 25), (25, 999)):
            k = [r for r in sure if inside(r) and low <= float(readers[r["buzz"]]["clicks"]) / max(float(r["lasts_s"]), .1) < high]
            print(f"{name}, {low} to {high} clicks found in a second: even {sum(judge(r, best, step, np.array([q['i'] for q in empty]))[2] >= HIGH for r in k)} of {len(k)}")


def ear(folder, who):
    rng = np.random.default_rng(1)
    rows, best, step = load(folder)
    heard = {r["moment"]: r for r in table(HERE / "heard.csv") if r["which"] == "all" and r["who"] == who}
    empty = [r for r in rows if r["what"] == "empty" and r["counts"]]
    near = lambda r: r["date"].startswith("Blake")
    null = {b: np.array([r["i"] for r in empty if near(r) == b]) for b in (True, False)}  # all empty moments of the same places, whatever the model says of them
    ranks = lambda r: judge(r, best, step, null[near(r)][null[near(r)] != r["i"]])[2]
    said = [(r, *map(float, q.split("-"))) for r in empty for q in heard[r["moment"]]["buzzes_s"].split() if heard[r["moment"]]["answer"] == "buzz"]
    k = [(r, ranks(r | dict(a=a, z=z))) for r, a, z in said]
    print(f"{len(empty)} empty moments, in {len({r['moment'] for r, *_ in said})} the model hears {len(k)} buzzes. Even there, more than {HIGH:.0%} of all empty moments of the same places at the seconds that it names: "
          f"{share(np.array([v >= HIGH for _, v in k], float), [r['date'] for r, _ in k], rng)}. It would be 5% if what it hears had nothing to do with evenness")
    for word in ("buzz", "no buzz"):
        k = [r for r in rows if r["what"] == "both a buzz" and r["counts"] and heard[r["moment"]]["answer"] == word]
        for name, g in (("", k), (" of Blake Escarpment", [r for r in k if near(r)]), (" of the other places", [r for r in k if not near(r)])):
            if len(g) > 4:
                print(f"Likely buzzes{name} of which the model says \"{word}\", {len(g)}: even {share(np.array([ranks(r) >= HIGH for r in g], float), [r['date'] for r in g], rng)}")


def try_out():
    rng = np.random.default_rng(3)
    usual, row = np.arange(.3, 11.8, .9), 4 + np.cumsum(.035 * rng.normal(1, .03, 80))
    made = {"an even row, a click every 35 ms": (row, .15), "as many without order": (np.sort(rng.uniform(4, 6.8, 80)), .15), "usual clicks, each with an echo after 60 ms": (np.sort(np.r_[usual, usual + .06]), .4), "noise": ([], 0)}
    made["an even row among loud usual clicks"] = (np.r_[row, usual], np.r_[np.full(80, .15), np.full(len(usual), .4)])
    for name, (at, loud) in made.items():
        y = rng.normal(0, .05, 12 * FS)
        for a, q in zip(at, np.broadcast_to(loud, len(at))):
            y[int(a * FS):int(a * FS) + 48] += q * np.hanning(48) * rng.normal(0, 1, 48)
        best, step = even(y)
        k = where(4.3, 6.5)
        print(f"{name}: {best[k].max():.2f}, every {step[k][best[k].argmax()]} ms")
        assert (best[k].max() > .5 and abs(step[k][best[k].argmax()] - 35) <= 2) == ("an even row" in name), name
    other, row = np.arange(.1, 11.8, .62), 3 + np.cumsum(.18 * rng.normal(1, .03, 25))
    made = {"a slow even row, a click every 180 ms": (row, .2), "as many without order": (np.sort(rng.uniform(3, 7.5, 25)), .2), "two whales with usual clicks, every 0.9 and 0.62 s": (np.sort(np.r_[usual, other]), .4), "noise": ([], 0)}
    made["a slow even row among two whales"] = (np.r_[row, usual, other], np.r_[np.full(25, .2), np.full(len(usual) + len(other), .4)])
    for true in (10, 12, 16, 20, 28, 40, 60, 90):
        right = 0
        for _ in range(12):
            y = rng.normal(0, .05, 12 * FS)
            for a in 4 + np.cumsum(true / 1000 * rng.normal(1, .03, 2800 // true)):
                y[int(a * FS):int(a * FS) + 48] += .15 * np.hanning(48) * rng.normal(0, 1, 48)
            best, step = even(y)
            k = np.flatnonzero(where(4.3, 6.5))
            j = k[best[k].argmax()]
            right += abs(true_step(y, j, int(step[j])) - true) <= max(1, .07 * true)
        print(f"a click every {true} ms: the step is found in {right} of 12")
        assert right >= 11
    for name, (at, loud) in made.items():
        y = rng.normal(0, .05, 12 * FS)
        for a, q in zip(at, np.broadcast_to(loud, len(at))):
            y[int(a * FS):int(a * FS) + 48] += q * np.hanning(48) * rng.normal(0, 1, 48)
        best, step, middle = slower(y)
        k = (middle > 3.5) & (middle < 7)
        print(f"{name}: {best[k].max():.2f}, every {step[k][best[k].argmax()]} ms")
        assert (best[k].max() > .28 and abs(step[k][best[k].argmax()] - 180) <= 8) == ("slow even row" in name), name


if __name__ == "__main__":
    if sys.argv[1:] == ["try"]:
        sys.exit(try_out())
    if len(sys.argv) != 3 + (sys.argv[1:2] == ["ear"]) or sys.argv[1] not in ("measure", "count", "pace", "slow", "crowd", "ear"):
        sys.exit(__doc__)
    {"measure": measure, "count": count, "pace": pace, "slow": slow, "crowd": crowd, "ear": ear}[sys.argv[1]](pathlib.Path(sys.argv[2]), *sys.argv[3:])
