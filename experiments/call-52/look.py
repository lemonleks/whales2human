"""Pictures of the bouts for readers who are not told what they see, and the answer of the plan

python3 look.py make FOLDER SEED PICTURES KEY.csv   FOLDER has days.csv and finds.csv of `ear.py table`. PICTURES/001.png and so on, in an order by lot: the strongest find of each bout, 20 made
                                                    sequences and 20 places that are no such whale: the sounds of NOT laid in, and five pieces of the sound played backwards, in which a call that falls
                                                    would rise. All laid into hours of the same sound that have no place over ear.KEPT. What is what stands in KEY.csv, and its SHA-256 is printed
python3 look.py question                            what a reader gets with the pictures, word for word
python3 look.py tell FOLDER KEY.csv SHA256 A.csv B.csv   the answers of two readers (picture,answer with yes or no) against the key that had this hash, and the row of the plan's table that holds.
                                                    Without a bout: python3 look.py tell FOLDER
"""

import csv
import hashlib
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ear as e

QUESTION = """Each picture shows 170 seconds of sound from the sea floor: time goes to the right, pitch goes up, bright is loud. Do you see a row of at least six separate short tones, all at about one
pitch, one every 13 to 17 seconds, with silence between them, each 4 to 10 seconds long and each falling slightly, by about 1 Hz from its beginning to its end? Faint ones count. Say no for tones of 12
seconds and longer, for tones that stay level or rise, for tones that fall by 3 Hz and more, for blips of 1 or 2 seconds, for a steady line, and if there is only noise. Judge each picture alone. Answer
yes or no for each."""
WIDTH, KNOWN, SIDE = 170, 20, 5  # s, pictures of each kind, Hz
LEVEL, RISE, SWELL = "the rhythm of the whale, level calls", "the rhythm of the whale, calls that rise", "a line that swells every 15 s"
NOT = ["three blue whales in turn, every 16 s"] * 3 + [LEVEL] * 3 + [RISE] * 2 + ["two blue whales, every 24 s", "two blue whales, 16 and 32 s apart", "level tones of 20 s, every 30 s"]
NOT += ["pulses of 1 s, every 15 s", "falling tones of 2 s over 6 Hz, every 15 s", SWELL, "a steady line"] + ["backwards"] * 5
HOURS, DARK = 3500, 400  # hours in which a sequence could begin that a "not heard" needs: in all, and in each of December and January


def picture(x, fs, hz, file):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from scipy.signal import spectrogram

    f, t, p = spectrogram(x, fs, nperseg=int(3 * fs), noverlap=int(2.75 * fs), nfft=int(16 * fs))
    k = (f >= hz - SIDE) & (f <= hz + SIDE)
    p = 10 * np.log10(p[k] + 1e-20)
    p -= np.median(p)
    fig, a = plt.subplots(figsize=(11, 5.6))
    a.pcolormesh(t, f[k] - hz, p, vmin=0, vmax=max(12, np.percentile(p, 99.5)), cmap="magma", rasterized=True)
    a.set(xlabel="s", ylabel="Hz", xlim=(0, WIDTH), xticks=range(0, WIDTH, 10), yticks=range(-SIDE, SIDE + 1))
    fig.tight_layout()
    fig.savefig(file, dpi=90)
    plt.close(fig)


def around(days, day, s):
    """The unbroken sound within ten minutes of this second: the second where it begins, samples a second, sound. Never a second outside the days that were listened to"""
    known = {d["day"] for d in days}
    end = 86400 + e.OVER if str(np.datetime64(day) + 1) in known else 86400
    for a, fs, x in e.pieces(*days[0]["station"].split(), day, int(max(0, s - 600)), int(min(end, s + 600))):
        if a - 0.01 <= s < a + len(x) / fs:
            return a, fs, x.astype(float)
    return None


def quiet(days, rows, rng):
    """By lot an hour of the sound in which the ear wrote down nothing, unbroken from 30 s before to 200 s after the place"""
    taken = {}
    for r in rows:
        taken.setdefault(r["day"], []).append(r["s"])
    there = [d["day"] for d in days if d["hours"] > 1]
    for _ in range(300 if there else 0):
        day, s = str(rng.choice(there)), float(rng.uniform(700, 85000))
        if all(abs(s - t) > 1800 for t in taken.get(day, [])):
            got = around(days, day, s)
            if got and got[0] <= s - 30 and s + 200 <= got[0] + len(got[2]) / got[1]:
                return day, s, got
    raise SystemExit("not enough quiet sound for the known pictures: not decided")


def make(folder, seed, pictures, key, first=0, last=None):
    """All bouts, or those from number first to before number last"""
    (days, rows), rng, pictures = e.load(folder), np.random.default_rng(int(seed)), pathlib.Path(pictures)
    bouts = [e.strongest(b) for b in e.bouts(rows)][int(first) : last and int(last)]
    if not bouts:
        return print("no bout, nothing to look at")
    todo = []
    for r in bouts:
        todo.append(("find", r["day"], r["s"], r["hz"], r["db"], r["hz"], around(days, r["day"], r["s"])))
    for what in ["made"] * KNOWN + NOT:
        for _ in range(100):
            (day, s, (a, fs, x)), hz, aim = quiet(days, rows, rng), rng.uniform(e.LOW + 1, e.HIGH - 1), rng.choice([r["db"] for r in bouts])
            k, db = int((s - a) * fs), aim
            if what == "backwards":
                x = x[::-1].copy()
                k = min(len(x) - 1 - k, len(x) - int(WIDTH * fs))
                break
            y = e.made(rng, fs, hz, max(e.CALLS, round(rng.normal(11.8, 2.7)))) if what == "made" else e.others(rng, fs, hz)[what]
            y = y[: len(x) - k]
            x[k : k + len(y)] += y * np.sqrt(2 * e.density(x, fs, hz) * 10 ** ((aim - 3) / 10))  # the score of a sequence is some 3 dB over its level
            if what != "made":
                break
            got = [r for r in e.finds(x.astype(np.float32), fs)[0] if e.good(r) and abs(r["hz"] - hz) < 1.5 and abs(r["s"] - k / fs) < 90]
            if got and abs(e.strongest([dict(r, day=day) for r in got])["db"] - aim) < 2:  # a known sequence is one that the ear finds, as strong as this bout
                r = max(got, key=lambda r: r["db"])
                db, k, shown = r["db"], int(r["s"] * fs), r["hz"]
                break
        else:
            raise SystemExit("no made sequence as strong as the bouts: not decided")
        todo.append((what, day, s, hz, db, shown if what == "made" else hz + rng.uniform(-0.5, 0.5), (a, fs, x, k)))
    pictures.mkdir()
    with open(key, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("picture what day second hz db".split())
        for n, i in enumerate(rng.permutation(len(todo)), 1):
            what, day, s, hz, db, shown, (a, fs, x, *k) = todo[i]
            k = k[0] if k else int((s - a) * fs)
            b = min(max(0, k - int(rng.uniform(5, 25) * fs)), max(0, len(x) - int(WIDTH * fs)))
            picture(x[b : b + int(WIDTH * fs)], fs, shown, pictures / f"{n:03d}.png")
            w.writerow([n, what, day, f"{s:.3f}", round(hz, 2), round(float(db), 2)])
    print(len(todo), "pictures. SHA-256 of the key:", hashlib.sha256(pathlib.Path(key).read_bytes()).hexdigest())


def answer(confirmed, bouts, readers, days):
    """The row of the plan's table. confirmed: the strongest finds of the confirmed bouts"""
    hours = sum(d["hours_of_starts"] for d in days)
    enough = hours >= HOURS and all(sum(d["hours_of_starts"] for d in days if d["day"][5:7] == m) >= DARK for m in ("12", "01"))
    if bouts and not readers:
        return "NOT DECIDED: the readers cannot tell the known pictures apart"
    for low in confirmed:
        band = sorted((r for r in confirmed if low["hz"] <= r["hz"] <= low["hz"] + 1), key=e.clock)
        if len(band) >= 3 and e.clock(band[-1]) - e.clock(band[0]) >= 12 * 3600 and len({r["day"] for r in band}) >= 2:
            return f"HEARD: {len(band)} confirmed bouts within 1 Hz, {low['hz']:.2f} to {max(r['hz'] for r in band):.2f} Hz, on {len({r['day'] for r in band})} days"
    if confirmed:
        return f"NOT DECIDED: {len(confirmed)} confirmed, too few, too near each other or at different pitches"
    return f"NOT HEARD: no bout passed both stages in {hours:,.0f} h" if enough else f"NOT DECIDED: too little sound, {hours:,.0f} h"


def votes(file, pictures):
    rows = [(int(r["picture"]), r["answer"]) for r in csv.DictReader(open(file))]
    assert sorted(n for n, _ in rows) == pictures and all(a in ("yes", "no") for _, a in rows), f"{file}: one yes or no for each picture"
    return {n: a == "yes" for n, a in rows}


def judged(bouts, key, digest, *files):
    """What the two readers said: can they tell the known pictures apart, and the strongest finds of the bouts that both confirm"""
    assert hashlib.sha256(pathlib.Path(key).read_bytes()).hexdigest() == digest, "this is not the key that was published"
    bouts = {(r["day"], f"{r['s']:.3f}"): r for r in bouts}
    key = list(csv.DictReader(open(key)))
    kinds = {w: [int(k["picture"]) for k in key if (k["what"] if k["what"] in ("find", "made") else "other") == w] for w in ("find", "made", "other")}
    place = {int(k["picture"]): (k["day"], k["second"]) for k in key}
    assert len(place) == len(key) and sorted(place[i] for i in kinds["find"]) == sorted(bouts) and len(kinds["made"]) == len(kinds["other"]) == KNOWN and len(files) == 2, "the key does not fit the bouts"
    said = [votes(f, sorted(place)) for f in files]
    both = {i: all(s[i] for s in said) for i in place}
    for w, name in (("made", "made sequences"), ("other", "places that are no such whale"), ("find", "bouts")):
        print(f"{name}: yes of each reader {', '.join(str(sum(s[i] for i in kinds[w])) for s in said)}, of both {sum(both[i] for i in kinds[w])} of {len(kinds[w])}")
    yes = {place[i] for i in kinds["find"] if both[i]}
    for k, r in bouts.items():
        print(f"   {np.datetime64(int(e.clock(r)), 's')} {r['hz']:.2f} Hz {r['db']:.1f} dB: {'confirmed' if k in yes else 'not confirmed'}")
    return sum(both[i] for i in kinds["made"]) >= 18 and sum(both[i] for i in kinds["other"]) <= 2, [r for k, r in bouts.items() if k in yes]


def tell(folder, *given):
    days, rows = e.load(folder)
    bouts = [e.strongest(b) for b in e.bouts(rows)]
    readers, confirmed = judged(bouts, *given) if bouts else (True, [])
    print(answer(confirmed, bouts, readers, days))
    return {(r["day"], f"{r['s']:.3f}") for r in confirmed}


if __name__ == "__main__":
    if sys.argv[1:] == ["question"]:
        print(QUESTION)
    else:
        {"make": make, "tell": tell}[sys.argv[1]](*sys.argv[2:])
