"""A2 recipient-roll (#31): plant rolls after slow openings; run the program unedited."""
import re
import sys
import numpy as np
import a124_common as c
import core

TEST, NAME = 2, "a2"
PROGRAM = c.REPO / "experiments/roll.py"
TAGS = ["106a", "106b", "114b", "119a", "119b", "061b", "078a", "078c", "085a", "090a", "090b"]
FIRST = ["106a", "114b", "119a", "061b", "078a", "085a", "090a"]      # the program's primary view
TOP = "2015-03-02"
CELLS = {"zero": {}, **{f"q1_m{m:g}": dict(q=1, m=m) for m in (.5, 1, 2, 4)},
         **{f"q{q:g}_m{m}": dict(q=q, m=m) for q in (.5, .2) for m in (1, 2)},
         "vary_m1": dict(q=.8, m=1, vary=True), "real_q1_m1": dict(q=1, m=1, real=True),
         "drop_q1_m1": dict(q=1, m=1, drop=TOP),
         **{f"real_q{q:g}_m1": dict(q=q, m=1, real=True) for q in (.5, .2)}}
HEAD = ["zero", "q1_m1", "q0.5_m1", "q0.2_m1", "vary_m1"]
PUBLISHED = dict(brier=("0.26790422", "0.27296312"), tail="813/999", cases=337, events=161)
RISE, HOLD, BACK, LAT = 2, 10, 20, (0, 2)
_ns = {}


def is_cue(x):
    return len(x[3]) >= 4 and sum(x[3][:4]) * 2 >= 1


def arrays(cell, draw, spec=None, number=None):
    spec = CELLS[cell] if spec is None else spec
    number = list(CELLS).index(cell) if number is None else number
    base, shift, resp, first = c.draw_world(TEST, number, draw, TAGS, is_cue, lambda x: x[2] + sum(x[3][:4]), spec)
    size = np.radians(spec["m"] * core.ordinary(NAME, spec.get("real"))) if spec.get("m") else 0
    plant, done = {t: dict(v) for t, v in base.items()}, {t: [] for t in TAGS}
    for t in TAGS if size else ():
        x = base[t]["roll"]
        add = np.zeros(len(x))
        for row, at, u, side, label in resp[t]:
            start = at + LAT[0] + u * (LAT[1] - LAT[0])
            if not c.fits(t, shift[c.DATES[t[:3]]], start, BACK):
                continue
            i = int(np.ceil(start * 10))
            s = slice(i, min(i + 10 * BACK + 1, len(x)))
            add[s] += side * size * core.pulse(np.arange(s.start, s.stop) / 10, start, RISE, HOLD, BACK)
            done[t].append((row, label))
        plant[t]["roll"] = np.where(add != 0, (x + add + np.pi) % (2 * np.pi) - np.pi, x)
    return base, plant, done, first


DAY = re.compile(r"^(\d{4}-\d\d-\d\d) \w{4} \d+/(\d+) \d+/(\d+) ([\d.]+) ([\d.]+) ([-+][\d.]+) ([-+][\d.]+)$")
GAIN = re.compile(r"^(\w+) Brier ([\d.]+) ([\d.]+) gain ([-+][\d.]+)$")
CHECKS = ("settled", "level", "alternate", "early", "late", "strict")


def judge(lines):
    """The rule of roll-plan.md on printed numbers. None = not printed yet."""
    out = dict(stat="", support=None, survive=None, passed=None, cases="", guards="")
    name, days, events, gains, omit = "primary", {}, {}, {}, []
    for line in lines:
        if m := re.match(r"^(\w+) \{", line):
            name = m[1]
        elif m := DAY.match(line):
            days.setdefault(name, []).append([m[1], int(m[2]), int(m[3]), *map(float, m.groups()[3:])])
        elif m := re.match(r"^(\w+) mixed \d+ events (\d+)/(\d+) ", line):
            events[m[1]] = (int(m[2]), int(m[3]))
        elif m := GAIN.match(line):
            gains[m[1]] = m.groups()[1:]
        elif m := re.match(r"^Omit \S+ gain (\S+)$", line):
            omit.append(float(m[1]))
        elif m := re.match(r"^Rotations .* tail (\S+) corrected ([\d.]+)$", line):
            out["tail"] = (m[1], float(m[2]))
        elif m := re.match(r"^Mixed blocks \S+ windows (\d+)/", line):
            out["movable"] = int(m[1])

    def enough(k):
        d = days[k]
        return (sum(f > 0 and s > 0 for _, f, s, *_ in d) >= 3 and events[k][0] >= 10
                and min(sum(x[1] for x in d), sum(x[2] for x in d)) >= 20)

    if "primary" not in gains:
        return out
    d, gain = days["primary"], float(gains["primary"][2])
    out.update(stat=gain, brier=gains["primary"][:2], events=events["primary"][0], cases=events["primary"][1])
    out["support"] = int(enough("primary"))
    out["survive"] = int(out["support"] and gain >= .01 and all(x[6] > 0 for x in d))
    if not out["survive"] or min(omit, default=1) <= 0:
        out["passed"] = 0
    elif "tail" in out and len(omit) == len(d):
        out["passed"] = int(out["tail"][1] < .05)
    if out["passed"] and all(k in gains for k in CHECKS):
        out["guards"] = int(all(float(gains[k][2]) > 0 for k in CHECKS if enough(k)))
    return out


def stop(line, tap):
    if not (GAIN.match(line) or line.startswith(("Omit", "Rotations"))):
        return False
    v = judge(tap.getvalue().splitlines())
    return v["passed"] == 0 or (v["passed"] == 1 and v["guards"] != "")


def program(state, full=False):
    """Fewer than two dates with a window leave nothing to fit: the program cannot print a score."""
    tap = []

    def watch(line, t):
        tap[:] = [t]
        return False if full else stop(line, t)
    try:
        with c.seen(state):
            text = core.run(PROGRAM, [c.DATA], watch)
    except Exception:
        text = tap[0].getvalue() if tap else ""
        lines = text.splitlines()
        dates = sum("'retained'" in x for x in lines if x.startswith("Selection"))
        done = judge(lines)
        if done["passed"] is not None:          # a later check block was empty; the rule was already known
            return done, text
        if dates >= 3 or not lines:
            raise
        return dict(stat="", support=0, survive=0, passed=0, cases="", guards=""), text
    v = judge(text.splitlines())
    if v["passed"] is None:
        raise RuntimeError("rule not settled by the output")
    return v, text


def probe():
    if not _ns:
        c.check_program(PROGRAM, "406d914c")
        _ns.update(c.namespace(PROGRAM))
        with c.seen({}):
            _ns["rows"] = _ns["inputs"](c.DATA)[0]
        _ns["by_row"] = {r: t for v in _ns["rows"].values() for r, _, t in v}
    return _ns


def traces(state):
    out = {}
    for t in TAGS:
        a = np.column_stack([state[t][k] if t in state else c.original(t)[k] for k in ("p", "pitch", "roll")])
        out[t] = a[:10 * (c.RELEASE[t] - 30)] if t in c.RELEASE else a
    return out


def turn(trace, end):
    a, b = (np.angle(np.exp(1j * trace[i-4:i+1, 2]).mean(), deg=True) for i in (end, end + 50))
    return (b - a + 180) % 360 - 180


def targets(base, plant):
    """(tag, row, slow, signed 5 s roll change unplanted, planted) for the cases of the planted run."""
    ns, x, y = probe(), traces(plant), traces(base)
    rows = []
    for w in c.quiet(ns["select"], ns["rows"], x)[0]:
        end = int(ns["by_row"][w.row][4] * 10)
        u, v = turn(y[w.tag], end), turn(x[w.tag], end)
        assert abs(abs(v) - w.change) < 1e-6
        rows.append((w.tag, w.row, w.slow, u, v))
    return rows


def one(cell, draw, full=False, spec=None, number=None):
    base, plant, done, first = arrays(cell, draw, spec, number)
    v, _ = program(plant, full)
    n = sum(len(done[t]) for t in FIRST)
    change, note = "", [f"guards={v['guards'] or 0}", f"label0={sum(l == '0' for t in FIRST for _, l in done[t])}"]
    if draw < 200 or spec:
        cue = [r for r in targets(base, plant) if r[2]]
        if cue:
            hit = {(t, row) for t in FIRST for row, _ in done[t]}
            event = lambda rs: np.mean([int(abs(r[4]) >= 10) - int(abs(r[3]) >= 10) for r in rs]) if rs else np.nan
            degs = lambda rs: np.mean([abs((r[4] - r[3] + 180) % 360 - 180) for r in rs]) if rs else np.nan
            own = [r for r in cue if (r[0], r[1]) in hit]
            change = float(event(cue))
            note += [f"cue={len(cue)}", f"first={sum((r[0], r[1]) in first for r in cue)}", f"answered={len(own)}",
                     f"own={event(own):.4f}", f"deg={degs(cue):.3f}", f"owndeg={degs(own):.3f}"]
        else:
            note.append("cue=0")
    return dict(stat=v["stat"], support=v["support"], survive=v["survive"], passed=v["passed"],
                change=change, cases=v["cases"], planted=n, note=";".join(note))


def real(full=False):
    v, text = program({}, full)
    return dict(stat=v["stat"], support=v["support"], survive=v["survive"], passed=v["passed"], change="",
                cases=v["cases"], planted=0, note="", brier=v["brier"], tail=v.get("tail"), events=v["events"], text=text)


def measure_s(n=200):
    out, cue, kept, first = [], [], [], []
    for d in range(n):
        base, _, _, f = arrays("zero", d, {}, c.S_CELL)
        r = targets(base, base)
        out += [abs(x[3]) for x in r]
        cue += [abs(x[3]) >= 10 for x in r if x[2]]
        kept.append((len(r), sum(x[2] for x in r), sum(not x[2] for x in r)))
        first.append(np.mean([(x[0], x[1]) in f for x in r if x[2]]))
    k = np.array(kept)
    c.save_s(NAME, dict(S=float(np.median(out)), unit="deg, median |5 s roll change| over all scored windows",
                        base_rate=float(np.mean(np.array(out) >= 10)), base_rate_slow=float(np.mean(cue)), worlds=n,
                        cases=len(out), cases_per_world=float(k[:, 0].mean()), slow_per_world=float(k[:, 1].mean()),
                        fast_per_world=float(k[:, 2].mean()), share_of_slow_windows_that_start_a_bout=float(np.mean(first))))


if __name__ == "__main__":
    if not (c.HERE / f"S-{NAME}.json").exists():
        measure_s()
    print("S", c.load_s(NAME))
    r = real(True)
    print("G1", r["brier"], r["tail"], r["events"], r["cases"], r["brier"] == PUBLISHED["brier"]
          and r["tail"][0] == PUBLISHED["tail"] and (r["events"], r["cases"]) == (161, 337))
    print("G2 retired with support", r["support"] == 1 and r["survive"] == 0 and r["passed"] == 0)
    g = [one("g3", d, spec=dict(q=1, m=8, real=True), number=c.G3_CELL) for d in range(10)]
    note = lambda k: np.mean([float(re.search(rf"\b{k}=([-\d.]+)", x["note"])[1]) for x in g])
    print("G3 planted", round(8 * c.load_s(NAME)["S"], 2), "deg; realised over all slow windows", round(note("deg"), 2),
          "deg, over answered ones", round(note("owndeg"), 2), "; event rate", round(np.mean([x["change"] for x in g]), 3), g[0]["note"])
    c.physical(sys.modules[__name__])
    c.same(sys.modules[__name__])
