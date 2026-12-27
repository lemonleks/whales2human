"""Is there an even row of quick clicks in the sound? Arithmetic alone, no model. The rule is in plan-even.md, public before the count

    python3 even.py measure FOLDER      FOLDER/even.npz: how even each sound of moments.csv is, window by window. FOLDER: the sounds of `ear.py cut`
    python3 even.py count FOLDER        even.csv, one line for each row of the table, and what it says of the likely buzzes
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


def even(x):
    """For each window: how much more like itself the sound is after one and after two steps than after a half and after one and a half, and the best step in ms"""
    x = np.pad(x[:LONG * 16], (0, max(0, LONG * 16 - len(x))))
    e = np.log(np.convolve(np.mean(x.reshape(LONG, 16) ** 2, 1), [.5, 1, .5], "same") + 1e-7)
    over = e - np.median(np.lib.stride_tricks.sliding_window_view(np.pad(e, AROUND, "edge"), 2 * AROUND + 1), 1)
    d = np.clip(over / (np.median(np.abs(over)) / .6745), 0, MOST)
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

    def sound(r):
        x = soundfile.read(folder / f"{r['moment']}.flac")[0][:LONG * 16]
        return np.pad(x, (0, LONG * 16 - len(x)))

    def is_even(b, r):
        k = where(r["a"], r["z"])
        return np.mean(best[np.ix_(null, k)].max(1) < b[k].max()) >= HIGH
    got = []
    for r in away:
        x = sound(r)
        for _ in range(3):
            c = sound(many[rng.integers(len(many))])
            got.append(is_even(even(x + np.sign(c) * np.maximum(np.abs(c) - 3 * np.median(np.abs(c)) / .6745, 0))[0], r))
    print(f"The likely buzzes of the other places against the empty moments of Blake: even {np.mean([is_even(best[r['i']], r) for r in away]):.0%}. With the clicks of an empty moment of Blake over them {np.mean(got):.0%}")


def ear(folder, who):
    rng = np.random.default_rng(1)
    rows, best, step = load(folder)
    heard = {r["moment"]: r for r in table(HERE / "heard.csv") if r["which"] == "all" and r["who"] == who}
    empty = [r for r in rows if r["what"] == "empty" and r["counts"]]
    null = np.array([r["i"] for r in empty if heard[r["moment"]]["answer"] == "no buzz"])
    said = [(r, *map(float, q.split("-"))) for r in empty for q in heard[r["moment"]]["buzzes_s"].split() if heard[r["moment"]]["answer"] == "buzz"]
    k = [(r, judge(r | dict(a=a, z=z), best, step, null)[2]) for r, a, z in said]
    print(f"{len(null)} empty moments in which the model hears none, {len(k)} buzzes that it hears in the others")
    print(f"What it hears there: even {share(np.array([v >= HIGH for _, v in k], float), [r['date'] for r, _ in k], rng)}, by chance 5%; more even than {np.mean([v for _, v in k]):.0%} of the others on average")
    for word in ("buzz", "no buzz"):
        k = [r for r in rows if r["what"] == "both a buzz" and r["counts"] and heard[r["moment"]]["answer"] == word]
        print(f"Likely buzzes of which the model says \"{word}\", {len(k)}: even {share(np.array([judge(r, best, step, null)[2] >= HIGH for r in k], float), [r['date'] for r in k], rng)}")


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


if __name__ == "__main__":
    if sys.argv[1:] == ["try"]:
        sys.exit(try_out())
    if len(sys.argv) != 3 + (sys.argv[1:2] == ["ear"]) or sys.argv[1] not in ("measure", "count", "crowd", "ear"):
        sys.exit(__doc__)
    {"measure": measure, "count": count, "crowd": crowd, "ear": ear}[sys.argv[1]](pathlib.Path(sys.argv[2]), *sys.argv[3:])
