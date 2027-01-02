"""Does a whale go on just after the end of a quick row, louder, fainter or with another voice? Rules: plan.md.

python3 follow.py places CALLS-1.csv,CALLS-2.csv PLACES.csv                    where the right forecasts of T-3250 in the Gulf stand
python3 follow.py real CALLS-1.csv,CALLS-2.csv PROCESSES OUT.csv DONE.csv      these rows, read again exactly as there
python3 follow.py practice ../own-clicks/practice.csv PROCESSES OUT.csv DONE.csv      every row of the practice recorder that begins in a way that W01 can use
python3 follow.py laid CLALL.txt SHEET2,SHEET3 KEEP PLACES.csv FIRST LAST PROCESSES KINDS ROWS.csv TAGS.csv      hunting rows of T-3316 laid beside such places, changed after the wide gap. LAST is not laid

A second run goes on where the first one stopped, with what stands in OUT.csv and DONE.csv, or in ROWS.csv. So every run needs files of its own.
KINDS, with commas between them: how the clicks change after the one that ends the wide gap. constant, louder10, louder20, fainter10, fainter20 (dB). With other_ in front the clicks are those of another whale from there on,
other alone keeps the loudness. real: as whales off Norway change there (../hunts-in-sound/lined_up.py). TAGS.csv has counts by tag. ROWS.csv has a line for each row and is for our own work: we found no licence for S429C, so we do not publish it.
CALLS-1.csv and CALLS-2.csv are the tables of ../own-clicks. Their column gaps_ms is not used. The other files are those of ../hunts-in-sound.
Needs NumPy, SciPy, Numba and soundfile. No sound is kept."""
import csv
import os
import pathlib
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "hunts-in-sound"))
import lay                                                           # noqa: E402  how T-4390 lays hunting rows into sound. It opens the way to the programs of T-3250
import lined_up                                                      # noqa: E402  how loud whales off Norway are around the wide gap
import ear                                                           # noqa: E402  the reader of T-3250
import listen                                                        # noqa: E402

words = lay.words
WINDOW = .025, .25                                                   # s after the last click, or before the first
LOUDER, NEAR, LIKE = 6., 6., .6                                      # dB louder than the last five clicks; the same voice: dB apart at most, and likeness
SOON, EVEN = (.015, .4), 2.5                                         # a voice goes on: s from click to click, and how many times one gap can be longer than the one beside it
TWICE, FOUR = 2, 4                                                   # so many more clicks
EDGE = 5                                                             # clicks at the end of a row that tell how loud it is there
MORE = 2                                                             # W01: so many clicks at most after the one that ends the wide gap
LONG = 25                                                            # rows of more clicks are long
STEPS = dict(constant=0., louder10=10., louder20=20., fainter10=-10., fainter20=-20., other=0., other_louder10=10., other_louder20=20., other_fainter10=-10.)      # dB
DEAF = ear.PLACE.copy()
DEAF[2:4] = 0                                                        # what a click costs if it is fainter or louder than its neighbours: nothing
SIDES = [f"{side}_{what}" for side in ("after", "before") for what in ("same", "new", "any", "ms")]
REAL = "deployment file start encounter clicks level colour word as_table".split() + SIDES + ["cut"]
DONE = "deployment file stretch rows".split()
ROWS = "kind number tag host level clicks truth word left over lost seen seen_any ended after after_any after_ms cut".split()
TAGS = "kind tag length read wrong lost seen seen_any ended after after_any cuts cut".split()


class NoSound(Exception):
    pass


def goes_on(t, later):
    """how many times a voice that sounds at t sounds again, soon and evenly: the longest such run"""
    T, runs = [t] + sorted(q for q in later if q > t), {}            # runs[a, b]: clicks after the first one, if the last gap is from a to b
    for b in range(1, len(T)):
        for a in range(b):
            g = T[b] - T[a]
            if SOON[0] <= g <= SOON[1]:
                n = max([a == 0] + [runs[z, a] + 1 for z in range(a) if (z, a) in runs and 1 / EVEN <= g / (T[a] - T[z]) <= EVEN])
                if n:
                    runs[a, b] = int(n)
    return max(runs.values(), default=0)


def around(s, c, true=None):
    """What starts just after the last click of a row c, and backwards just before its first. s: all arrivals of the sound, as the program of T-3250 finds them.
    same: arrivals that the program would give to the same whale if loudness did not count. new: arrivals 6 dB louder than the end of the row or more, with a voice that was not heard on the other side of this end.
    Both only if the voice sounds twice more, soon and evenly. ms: how far the first of them is from the end.
    any: the same whale, or any voice that was not heard on the other side, however loud, if it sounds four times more.
    true: the times of the clicks that were laid. ours, ours_any: one of the arrivals after the end is such a click."""
    at = np.clip(np.searchsorted(s.t, c["t"]), 1, len(s.t) - 1)
    at = np.where(abs(s.t[at] - c["t"]) < abs(s.t[at - 1] - c["t"]), at, at - 1)
    row = np.unique(at[abs(s.t[at] - c["t"]) < 3e-4])                # the clicks of the row among the arrivals. Those that T-3250 puts into holes are none
    if len(row) < ear.FIVE:
        return {}
    own, first, last, detour, reach, n = set(row.tolist()), c["t"][0], c["t"][-1], float(c["echo"]), s.K.shape[1], len(s.t)
    notes, keep = ear.notes(s, row, detour), (np.full(ear.NEXT, -2), np.zeros(ear.W), np.full(ear.BESIDE, -2), np.zeros(ear.STEPS))
    same_whale = lambda i: ear.odds(ear._signs(s.t, s.db, s.C, s.U, s.S, s.P, s.K, row, i, detour, *notes, *keep), DEAF) >= ear.END

    def voice(i, js):
        return [j for j in js if j not in own and s.K[min(i, j), abs(j - i)] >= LIKE and abs(s.db[j] - s.db[i]) <= NEAR]

    out = {}
    for side, edge, loud in (("after", last, np.median(c["db"][-EDGE:])), ("before", first, np.median(c["db"][:EDGE]))):
        away = s.t - edge if side == "after" else edge - s.t         # s from the end of the row, outwards
        same = new = anyone = 0
        for i in np.flatnonzero((away > WINDOW[0]) & (away <= WINDOW[1])).tolist():
            earlier, later = voice(i, range(max(0, i - reach + 1), i)), voice(i, range(i + 1, min(n, i + reach)))
            inwards, outwards = (earlier, later) if side == "after" else (later, earlier)
            run = goes_on(away[i], away[outwards])
            if run < TWICE:
                continue
            a, unheard = same_whale(i), not any(away[j] <= 0 for j in inwards)
            b, whoever = unheard and s.db[i] - loud >= LOUDER, run >= FOUR and (a or unheard)
            same, new, anyone = same + a, new + b, anyone + whoever
            if a or b:
                out[side + "_ms"] = min(out.get(side + "_ms", 1e9), round(1e3 * float(away[i])))
            if true is not None and side == "after" and np.abs(true - s.t[i]).min() < lay.made_up.SAME:
                out["ours"], out["ours_any"] = out.get("ours", 0) or int(a or b), out.get("ours_any", 0) or int(whoever)
        out[side + "_same"], out[side + "_new"], out[side + "_any"] = int(same), int(new), int(anyone)
    return out


def anybody(o, side="after"):
    return int(o.get(side + "_same", 0) + o.get(side + "_new", 0) > 0)


def cut(s, c):
    """A trial of the measure itself: the row is said to end in its middle, though the whale goes on. 1 if somebody is found after this false end."""
    half = len(c["t"]) // 2
    return dict(cut=anybody(around(s, dict(c, t=c["t"][:half], db=c["db"][:half])))) if half >= ear.FIVE else {}


def told(c):
    w, *_ = words.judge(c["t"], c["hidden"])
    return dict(word=w, left=words.forecast(c["t"])[2], clicks=len(c["t"]), level=round(float(np.median(c["db"][:9])), 1))


def patient(f, *a):
    for tries in range(4):
        try:
            return f(*a)
        except Exception as e:                                       # the network, or a file that is not there
            error = repr(e)[:150]
            time.sleep(1 + 2 * tries)
    raise NoSound(error)


def stretch(job):
    """Four minutes of sound, read as listen.py of T-3250 reads them, and the rows in it that begin like W01 and are 22 dB or more over the noise. An error instead if there is no sound."""
    deployment, stem, k, wanted = job
    try:
        w = patient(listen.sea, deployment)
        name, size = patient(listen.files, deployment)[stem]
        length = patient(w.length, name)
        end = min(length, listen.STEP * (k + 1))
        x, t0 = patient(w.sound, name, size, max(0., listen.STEP * k - 2), min(length, end + 12))
    except NoSound as e:
        return job, None, str(e)
    calls, s = listen.read(x, t0, w, listen.STEP * k, end)
    out = []
    for c in calls:
        if len(c["t"]) < words.WAIT or np.median(c["db"][:9]) < lay.LOUD or words.opening(np.diff(c["t"])) is None:
            continue
        at = float(c["t"][0])
        table = next((r for r in wanted if abs(float(r["start"]) - at) < .002), None) if wanted else {}
        if table is None:
            continue
        o = dict(told(c), deployment=deployment, file=stem, start=round(at, 4), colour=round(float(np.nanmedian(c["colour"][:9])), 1), **around(s, c), **cut(s, c))
        if table:
            o.update(encounter=table["encounter"], as_table=int(int(table["clicks"]) == o["clicks"] and table["place"] == o["word"]))
        out.append(o)
    return job, out, None


def write(path, columns, rows):
    """in one go: a run that is stopped leaves the last whole table"""
    with open(path + ".new", "w", newline="") as f:
        w = csv.DictWriter(f, columns, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    os.replace(path + ".new", path)


def read(jobs, processes, out, done):
    """All stretches that are not in the table done yet. Both tables are written anew after each stretch."""
    have = list(csv.DictReader(open(done))) if os.path.exists(done) else []
    known = {(r["deployment"], r["file"], int(r["stretch"])) for r in have}
    if not known <= {j[:3] for j in jobs}:
        raise SystemExit(f"{done} holds stretches of another run. Give every run files of its own")
    rows = [r for r in csv.DictReader(open(out)) if (r["deployment"], r["file"], int(float(r["start"]) // listen.STEP)) in known] if have else []
    todo, unread = [j for j in jobs if j[:3] not in known], []
    for d in {j[0] for j in todo}:
        patient(listen.files, d)
    with ProcessPoolExecutor(int(processes)) as pool:
        for job, found, error in pool.map(stretch, todo):
            if error:
                unread.append(job)
                print("no sound:", *job[:3], error, flush=True)
                continue
            rows += found
            have.append(dict(zip(DONE, (*job[:3], len(found)))))
            write(out, REAL, sorted(rows, key=lambda r: (r["deployment"], r["file"], float(r["start"]))))
            write(done, DONE, have)
    print(f"{len(have)} of {len(jobs)} stretches read, {len(unread)} without sound, {len(rows)} rows")
    return rows, unread


def laid(job):
    """A hunting row, laid as in ../hunts-in-sound (the same places, clicks and echoes for the same number), with each kind of change just after its wide gap. None if there is no sound."""
    number, kinds = job
    draws = lambda: np.random.default_rng([lay.LOTS["hunts"], number])
    tag, gaps, _ = lay.ROWS[number % len(lay.ROWS)]
    t = np.r_[0, np.cumsum(gaps)]
    _, k, _ = words.forecast(t)
    if k is None:                                                    # no wide gap, nothing to change
        return number, []
    g = draws()
    deployment, stem, at = lay.HOSTS[g.integers(len(lay.HOSTS))]
    near = g.uniform(-1.5, 1.5)
    try:
        w = patient(listen.sea, deployment)
        name, size = patient(listen.files, deployment)[stem]
        begin = float(np.clip(at - 3.5 + near, 0, max(0, patient(w.length, name) - lay.PIECE - 1)))
        sound, t0 = patient(w.sound, name, size, begin, begin + lay.PIECE)
    except NoSound:
        return number, None
    sound, state, out = np.array(sound[int((begin - t0) * w.FS):][:int(lay.PIECE * w.FS)], "f4"), g.bit_generator.state, []
    for kind in kinds:
        g.bit_generator.state = state                                # the same draws for every kind
        donor = lay.DONORS[g.integers(len(lay.DONORS))]
        g.integers(len(lay.CONTOURS))                                # lay.py draws this as well
        curve, since = lay.CURVES[g.integers(len(lay.CURVES))], g.uniform()
        # the loudness of a real hunting row, stretched to this one as in T-4390, and then the change
        loudness = -lined_up.lined_up(t, kind, since) if kind == "real" else lay.stretched(curve, len(t)) + np.where(np.arange(len(t)) > k, STEPS[kind], 0.)
        clicks = donor["clicks"]
        if kind.startswith("other"):
            h = np.random.default_rng([lay.LOTS["hunts"], number, 1])
            clicks = Two(clicks, lay.DONORS[h.integers(len(lay.DONORS))]["clicks"])
        x, T, _, _ = LAY(sound.copy(), w, g, clicks, gaps, loudness, k)
        calls, s = listen.read(x, 0., w)
        ours = lambda c: sum(np.abs(T - q).min() < lay.made_up.SAME for q in c["t"])
        mine = [c for c in calls if ours(c) >= max(lay.OURS, len(c["t"]) / 2) and words.opening(np.diff(c["t"])) is not None and np.median(c["db"][:9]) >= lay.LOUD]
        if not mine:
            continue
        c = min(mine, key=lambda c: c["t"][0])
        o, a = told(c), around(s, c, T)
        over = int((T > c["t"][-1] + lay.made_up.SAME).sum())        # laid clicks after the end that the program hears
        lost, ended = o["word"] == "right" and o["left"] + over > MORE, o["word"] == "right" and over == 0
        out.append(dict(o, kind=kind, number=number, tag=tag, host=f"{deployment}_{stem}@{at:.1f}", truth=words.judge(T)[0], over=over, lost=int(lost), seen=int(lost and a.get("ours", 0)), seen_any=int(lost and a.get("ours_any", 0)),
                        ended=int(ended), after=anybody(a), after_any=int(a.get("after_any", 0) > 0), after_ms=a.get("after_ms"), **(cut(s, c) if kind == "constant" else {})))
    return number, out


class Two(list):
    """The clicks of one whale, and those of another for the time after the wide gap."""
    def __init__(self, one, other):
        super().__init__(one)
        self.other = [c for _, c in other]


def changed():
    """made_up.lay of T-3250 with two lines changed: the loudness of every click is given, and after click number k another whale's clicks can come."""
    text = (HERE.parent / "own-clicks" / "made_up.py").read_text()
    body = text[text.index("def lay("):text.index("def make(")]
    for old, new in (("contour):", "contour, k):"), ("L[:4] += contour[:4]; L[-6:] += contour[4:]", "L = top + contour; other = getattr(clicks, 'other', None)"),
                     ("c = (last[i - n + 2] if i >= n - 2 else clicks[abs((n - 3 - i) % (2 * m) - m)]).copy()", "c = (other[i % len(other)] if other and i > k else last[i - n + 2] if i >= n - 2 else clicks[abs((n - 3 - i) % (2 * m) - m)]).copy()")):
        assert body.count(old) == 1, old
        body = body.replace(old, new)
    space = dict(np=np, listen=listen)
    exec(body, space)
    return space["lay"]


def start(rows, loud, keep, table, sheets):
    global LAY
    lay.start(rows, loud, keep, table)
    LAY, lined_up.COURSES = changed(), lined_up.courses(sheets)


def by_tag(rows):
    """counts by kind of change, tag and length: rows read, W01 wrong in them; lost whales (W01 is said to be right, but the whale goes on too long), how many of them are seen after the end, and how many by the second measure;
    rows said to be right that do end where they end for the program, and how often somebody is found after their end; trials with a false end, and how often the whale is seen to go on"""
    n = Counter()
    for r in rows:
        r = {k: int(v) if k in ("clicks", "lost", "seen", "seen_any", "ended", "after", "after_any") else v for k, v in r.items()}
        key, tried = (r["kind"], r["tag"], "long" if r["clicks"] > LONG else "short"), r["cut"] != ""
        for what, yes in (("read", 1), ("wrong", r["word"] == "wrong"), ("lost", r["lost"]), ("seen", r["seen"]), ("seen_any", r["seen_any"]), ("ended", r["ended"]), ("after", r["ended"] and r["after"]),
                          ("after_any", r["ended"] and r["after_any"]), ("cuts", tried), ("cut", tried and int(r["cut"]))):
            n[(*key, what)] += int(yes)
    order = list(dict.fromkeys(r["kind"] for r in rows))
    return [dict(kind=k, tag=t, length=l, **{w: n[k, t, l, w] for w in TAGS[3:]}) for k, t, l in sorted({x[:3] for x in n}, key=lambda x: (order.index(x[0]), x[1:]))]


def lay_all(jobs, processes, rows_file, *begin):
    """All numbers that are not in the table of rows yet. It is written anew after every 20 numbers. A line of the kind done tells that a number is through"""
    rows = list(csv.DictReader(open(rows_file))) if os.path.exists(rows_file) else []
    through, asked = {int(r["number"]) for r in rows if r["kind"] == "done"}, {j[0] for j in jobs}
    if not through <= asked or {r["kind"] for r in rows} - {"done", *jobs[0][1]}:
        raise SystemExit(f"{rows_file} holds rows of another run. Give every run a file of its own")
    rows, silent = [r for r in rows if int(r["number"]) in through], 0
    with ProcessPoolExecutor(int(processes), initializer=start, initargs=begin) as pool:
        for i, (number, found) in enumerate(pool.map(laid, [j for j in jobs if j[0] not in through])):
            if found is None:
                silent += 1
                continue
            rows += [*found, dict(kind="done", number=number)]
            if i % 20 == 19:
                write(rows_file, ROWS, rows)
    write(rows_file, ROWS, rows)
    return [r for r in csv.DictReader(open(rows_file)) if r["kind"] != "done"], silent


def stretches(paths):
    """the rows of T-3250 in the Gulf with a sure forecast, by the stretch of sound in which they stand"""
    jobs = {}
    for p in paths.split(","):
        for r in csv.DictReader(open(p)):
            if r["sea"] == "gulf" and r["place"] in ("right", "wrong"):
                jobs.setdefault((r["deployment"], r["file"], int(float(r["start"]) // listen.STEP)), []).append({k: r[k] for k in ("start", "encounter", "clicks", "place")})
    return dict(sorted(jobs.items()))


def main(what, *a):
    if what == "places":
        right = {k: [r["start"] for r in v if r["place"] == "right"] for k, v in stretches(a[0]).items()}
        write(a[1], ["deployment", "file", "stretch", "calls"], [dict(deployment=d, file=f, stretch=k, calls=" ".join(v)) for (d, f, k), v in right.items() if v])
        print(sum(map(bool, right.values())), "stretches,", sum(map(len, right.values())), "places")
    elif what == "laid":
        clicks, sheets, keep, places, first, last, processes, kinds, rows_file, out = a
        sheets, kinds = sheets.split(","), kinds.split(",")
        assert all(k == "real" or k in STEPS for k in kinds), kinds
        rows, silent = lay_all([(n, kinds) for n in range(int(first), int(last))], processes, rows_file, lay.hunts(clicks), lay.curves(sheets), keep, places, sheets)
        rows.sort(key=lambda r: kinds.index(r["kind"]))
        write(out, TAGS, by_tag(rows))
        print(f"{int(last) - int(first)} numbers, {silent} without sound")
        for k in kinds:
            q = [r for r in rows if r["kind"] == k]
            print(f"   {k}: {len(q)} rows count, {sum(int(r['lost']) for r in q)} whales lost, {sum(int(r['seen']) for r in q)} of them seen")
    elif what == "practice":
        read([(r["deployment"], r["file"], int(r["stretch"]), None) for r in csv.DictReader(open(a[0])) if r["deployment"].startswith("dep")], *a[1:])
    else:
        jobs = stretches(a[0])
        rows, unread = read([(*k, v) for k, v in jobs.items()], *a[1:])
        print(f"{len(rows)} of {sum(map(len, jobs.values()))} rows found again, {sum(int(r['as_table']) for r in rows)} as in the table, {sum(len(j[3]) for j in unread)} in stretches without sound")


if __name__ == "__main__":
    csv.field_size_limit(10 ** 9)
    main(*sys.argv[1:])
