"""A4 level-pitch (#618): plant flatter posture after a shorter second gap; run the program unedited."""
import re
import sys
import numpy as np
import a124_common as c
import core

TEST, NAME = 4, "a4"
PROGRAM = c.REPO / "experiments/level_pitch.py"
TAGS = ["119a", "119b", "078a", "078c", "090a", "090b", "091a", "091b"]
PAIRS = {False: [("119a", "119b"), ("078a", "078c"), ("090a", "090b")], True: [("091a", "091b")]}
TOP = "2015-03-31"
CELLS = {"zero": {}, **{f"q1_f{f:g}": dict(q=1, f=f) for f in (.1, .25, .5, .9)},
         **{f"q{q:g}_f{f:g}": dict(q=q, f=f) for q in (.5, .2) for f in (.25, .5)},
         "vary_f0.5": dict(q=.8, f=.5, vary=True), "real_q1_f0.5": dict(q=1, f=.5, real=True),
         "drop_q1_f0.5": dict(q=1, f=.5, drop=TOP),
         **{f"real_q{q:g}_f0.5": dict(q=q, f=.5, real=True) for q in (.5, .2)}}
HEAD = ["zero", "q1_f0.5", "q0.5_f0.5", "q0.2_f0.5", "vary_f0.5"]
PUBLISHED = dict(mae=("6.19466088", "6.40080461"), april=("2.84740131", "4.80837905"),
                 rotations="5328 12800", april_rotations="18 117", cases=62)
RISE, HOLD, BACK, LAT = 2, 8, 14, (.5, 2.5)
_ns = {}


def is_cue(x):
    return len(x[3]) >= 2 and x[3][1] < x[3][0]


def arrays(cell, draw, spec=None, number=None):
    spec = CELLS[cell] if spec is None else spec
    number = list(CELLS).index(cell) if number is None else number
    base, shift, resp, first = c.draw_world(TEST, number, draw, TAGS, is_cue, lambda x: x[2], spec)
    f = spec.get("f", 0)
    plant, done = {t: dict(v) for t, v in base.items()}, {t: [] for t in TAGS}
    for t in TAGS if f else ():
        th, p = base[t]["pitch"], base[t]["p"]
        keep, dp = np.ones(len(p)), np.zeros(len(p))
        for row, at, u, _, label in resp[t]:
            start = at + LAT[0] + u * (LAT[1] - LAT[0])
            if not c.fits(t, shift[c.DATES[t[:3]]], start, BACK):
                continue
            i = int(np.ceil(start * 10))
            s = slice(i, min(i + 10 * (BACK + 60) + 2, len(p)))
            k = 1 - f * core.pulse(np.arange(s.start, s.stop) / 10, start, RISE, HOLD, BACK)
            dp[s] += c.sink(np.nan_to_num(np.sin(th[s]) - np.sin(th[s] * k)), start, s.stop - i, BACK, i0=i)
            keep[s] *= k
            done[t].append((row, label))
        plant[t]["pitch"], plant[t]["p"] = th * keep, c.wet(p, dp)
    return base, plant, done, first


def judge(lines):
    """Printed parts of one run (development dates or April 1)."""
    out = dict(days={}, trials=0)
    for line in lines:
        w = line.split()
        if line.startswith("trial ") and w[1] != "A":
            out["trials"] += 1
        elif line.startswith("date "):
            out["days"][w[1]] = dict(cue=int(w[3]), gain=float(line.split("] gain ")[1].split()[0]), clean=w[-1])
        elif line.startswith("overall "):
            a, b = line.split("] gain ")
            out["mae"], out["gain"], out["past"] = a.split("[")[1].split(), float(b.split()[0]), float(b.split()[2])
        elif line.startswith("rotations "):
            out["rotations"], out["p95"] = " ".join(w[1:3]), float(w[4])
    return out


def verdict(dev, april=None):
    """The rule of level-pitch-plan.md. passed is None while a needed part is missing."""
    v = dict(stat="", support=0, survive=0, passed=0, cases=dev["trials"])
    if "gain" not in dev:
        return v if not dev["trials"] else v | dict(passed=None)
    cue, gains = [d["cue"] for d in dev["days"].values()], [d["gain"] for d in dev["days"].values()]
    mae = [float(x) for x in dev["mae"]]
    v["stat"] = dev["gain"]
    v["support"] = int(sum(cue) >= 10 and sum(x > 0 for x in cue) >= 2)
    v["survive"] = int(v["support"] and dev["gain"] > 0 and sum(g < 0 for g in gains) < 2)
    clean = [float(d["clean"]) for d in dev["days"].values() if d["clean"] != "None"]
    if not (v["survive"] and dev["gain"] >= .1 and mae[2] < mae[0] and mae[2] < mae[3] and dev["gain"] > dev["past"]
            and clean and np.mean(clean) > 0):
        return v
    if "p95" not in dev:
        return v | dict(passed=None)
    if dev["gain"] <= dev["p95"]:
        return v
    if april is None:
        return v | dict(passed=None)
    return v | dict(passed=int(april.get("gain", -1) > 0))


def stop(line, tap):
    return line.startswith("overall ") and verdict(judge(tap.getvalue().splitlines()))["passed"] is not None


def program(state, full=False):
    texts = []

    def go(spent, watch):
        tap = []

        def look(line, t):
            tap[:] = [t]
            return watch(line, t) if watch else False
        try:
            with c.seen(state):
                m = sys.modules.get("recipient_sex")
                if m is not None and m.loadmat is not c.loadmat:
                    del sys.modules["recipient_sex"]
                text = core.run(PROGRAM, [c.DATA] + ["--spent"] * spent, look)
        except ValueError:                  # no scored pair left: np.stack of nothing
            text = tap[0].getvalue() if tap else ""
            if judge(text.splitlines())["trials"] or "trial A B" not in text:
                raise
        texts.append(text)
        return judge(text.splitlines())
    dev = go(False, None if full else stop)
    v, april = verdict(dev), None
    if full or v["passed"] is None:
        april = go(True, None if full else lambda line, t: line.startswith("overall "))
        v = verdict(dev, april)
    if v["passed"] is None:
        raise RuntimeError("rule not settled by the output")
    return v, dev, april, "".join(texts)


def probe():
    if not _ns:
        c.check_program(PROGRAM, "427ecf65")
        _ns.update(c.namespace(PROGRAM))
        with c.seen({}):
            for spent, pairs in PAIRS.items():
                _ns[spent] = c.quiet(_ns["pair"].read_calls, c.DATA, [t for g in pairs for t in g])
    return _ns


def targets(base, plant, spent=False):
    """(tag of B, row of B, cue, |pitch| at +4 s unplanted, planted, unplanted now) for every scored case."""
    ns = probe()
    calls, ipis = ns[spent]
    starts = {t: sorted(x.start for x in v) for t, v in calls.items()}
    with c.seen(base):
        y = {t: ns["pair"].trace(c.DATA, t) for g in PAIRS[spent] for t in g}
    with c.seen(plant):
        x = {t: ns["pair"].trace(c.DATA, t) for g in PAIRS[spent] for t in g}
    rows = []
    for g in PAIRS[spent]:
        for a, b, _ in c.quiet(lambda: list(ns["pair"].select(g, calls, ipis, x, False))):
            u, v = ns["predict"](a, b, y, starts), ns["predict"](a, b, x, starts)
            rows.append((b.tag, b.line, bool(v[5]), u[4], v[4], u[0]))
    return rows


def one(cell, draw, full=False, spec=None, number=None):
    base, plant, done, first = arrays(cell, draw, spec, number)
    v, dev, april, _ = program(plant, full)
    dev_tags = [t for g in PAIRS[False] for t in g]
    n = sum(len(done[t]) for t in dev_tags)
    change, note = "", [f"label0={sum(l == '0' for t in dev_tags for _, l in done[t])}"]
    if draw < 200 or spec:
        cue = [r for r in targets(base, plant) if r[2]]
        if cue:
            hit = {(t, row) for t in TAGS for row, _ in done[t]}
            own = [r[4] - r[3] for r in cue if (r[0], r[1]) in hit]
            change = float(np.mean([r[4] - r[3] for r in cue]))
            note += [f"cue={len(cue)}", f"first={sum((r[0], r[1]) in first for r in cue)}", f"answered={len(own)}",
                     f"own={np.mean(own) if own else np.nan:.4f}", f"tilt={np.mean([r[3] for r in cue]):.3f}"]
        else:
            note.append("cue=0")
    return dict(stat=v["stat"], support=v["support"], survive=v["survive"], passed=v["passed"],
                change=change, cases=v["cases"], planted=n, note=";".join(note))


def real(full=False):
    v, dev, april, text = program({}, full)
    return dict(stat=v["stat"], support=v["support"], survive=v["survive"], passed=v["passed"], change="",
                cases=v["cases"], planted=0, note="", dev=dev, april=april, text=text)


def measure_s(n=200):
    tilt, step, k = [], [], []
    for d in range(n):
        base, _, _, f = arrays("zero", d, {}, c.S_CELL)
        r = targets(base, base)
        tilt += [x[3] for x in r]
        step += [abs(x[3] - x[5]) for x in r]
        k.append((len(r), sum(x[2] for x in r), sum((x[0], x[1]) in f for x in r if x[2])))
    tilt, k = np.array(tilt), np.array(k)
    c.save_s(NAME, dict(S=float(np.median(abs(tilt - np.median(tilt)))),
                        unit="deg, median absolute deviation of |pitch| four seconds after the decision, all scored cases",
                        median_tilt=float(np.median(tilt)), median_4s_change=float(np.median(step)), worlds=n, cases=len(tilt),
                        cases_per_world=float(k[:, 0].mean()), cue_cases_per_world=float(k[:, 1].mean()),
                        share_of_cue_cases_that_start_a_bout=float(k[:, 2].sum() / k[:, 1].sum())))


if __name__ == "__main__":
    if not (c.HERE / f"S-{NAME}.json").exists():
        measure_s()
    print("S", c.load_s(NAME))
    r = real(True)
    p, d, a = PUBLISHED, r["dev"], r["april"]
    print("G1", d["mae"], d["rotations"], a["mae"], a["rotations"], r["cases"],
          tuple(d["mae"][1:3]) == p["mae"] and tuple(a["mae"][1:3]) == p["april"] and r["cases"] == p["cases"]
          and d["rotations"] == p["rotations"] and a["rotations"] == p["april_rotations"])
    print("G2 retired with support", r["support"] == 1 and r["survive"] == 0 and r["passed"] == 0)
    g = [one("g3", d, spec=dict(q=1, f=.9, real=True), number=c.G3_CELL) for d in range(10)]
    note = lambda k: np.mean([float(re.search(rf"\b{k}=([-\d.]+)", x["note"])[1]) for x in g])
    print("G3 f=.9: |pitch| of", round(note("tilt"), 2), "changes by", round(np.mean([x["change"] for x in g]), 2),
          "over all cue cases,", round(note("own"), 2), "over answered ones; planted", round(-.9 * note("tilt"), 2), g[0]["note"])
    c.physical(sys.modules[__name__])
    c.same(sys.modules[__name__])
