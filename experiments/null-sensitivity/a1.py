"""A1 recipient-pitch (#30): plant nose-down moves after fast openings; run the program unedited."""
import re
import sys
import time
import numpy as np
import a124_common as c
import core

TEST, NAME = 1, "a1"
PROGRAM = c.REV / "experiments/recipient_pitch.py"
TAGS = ["106a", "106b", "114b", "119a", "119b", "061b", "078a", "078b", "078c", "085a", "090a", "090b"]
FIRST = ["106a", "114b", "119a", "061b", "078a", "085a", "090a"]      # the program's primary view
TOP = "2015-03-02"
CELLS = {"zero": {}, **{f"q1_m{m:g}": dict(q=1, m=m) for m in (.5, 1, 2, 4)},
         **{f"q{q:g}_m{m}": dict(q=q, m=m) for q in (.5, .2) for m in (1, 2)},
         "vary_m1": dict(q=.8, m=1, vary=True), "real_q1_m1": dict(q=1, m=1, real=True),
         "drop_q1_m1": dict(q=1, m=1, drop=TOP),
         **{f"real_q{q:g}_m1": dict(q=q, m=1, real=True) for q in (.5, .2)}}
HEAD = ["zero", "q1_m1", "q0.5_m1", "q0.2_m1", "vary_m1"]
PUBLISHED = dict(stat=0.238734, mae=("5.810903", "6.385559", "6.146825"), shifts="1788/3600", cases=42)
RISE, HOLD, BACK, LAT = 2, 10, 20, (.5, 2.5)
_ns = {}


def is_cue(x):
    return len(x[3]) >= 4 and sum(x[3][:4]) * 2 < 1


def arrays(cell, draw, spec=None, number=None):
    spec = CELLS[cell] if spec is None else spec
    number = list(CELLS).index(cell) if number is None else number
    base, shift, resp, first = c.draw_world(TEST, number, draw, TAGS, is_cue, lambda x: x[2], spec)
    size = np.radians(spec["m"] * core.ordinary(NAME, spec.get("real"))) if spec.get("m") else 0
    plant, done = {t: dict(v) for t, v in base.items()}, {t: [] for t in TAGS}
    for t in TAGS if size else ():
        th, p = base[t]["pitch"], base[t]["p"]
        drop, dp = np.zeros(len(p)), np.zeros(len(p))
        for row, at, u, _, label in resp[t]:
            start = at + LAT[0] + u * (LAT[1] - LAT[0])
            if not c.fits(t, shift[c.DATES[t[:3]]], start, BACK):
                continue
            i = int(np.ceil(start * 10))
            s = slice(i, min(i + 10 * (BACK + 60) + 2, len(p)))
            env = size * core.pulse(np.arange(s.start, s.stop) / 10, start, RISE, HOLD, BACK)
            dw = np.sin(th[s]) - np.sin(np.clip(th[s] - env, -np.pi / 2, np.pi / 2))
            dp[s] += c.sink(np.nan_to_num(dw), start, s.stop - i, BACK, i0=i)
            drop[s] += env
            done[t].append((row, label))
        plant[t]["pitch"] = np.where(drop > 0, np.maximum(th - drop, -np.pi / 2), th)
        plant[t]["p"] = c.wet(p, dp)
    return base, plant, done, first


NUM = r"([-+\d.]+)"
DAY = re.compile(rf"^(\d{{4}}-\d\d-\d\d) \d+/(\d+) \d+/(\d+) {NUM} {NUM} {NUM} {NUM} {NUM} {NUM}$")
ALL = re.compile(rf"^all \d+/(\d+) \d+/(\d+) {NUM} {NUM} {NUM} {NUM} worse")


def judge(lines):
    """The rule of recipient-pitch-plan.md on printed numbers. None = not printed yet."""
    out = dict(stat="", support=None, survive=None, passed=None, cases="", mae=None)
    section, gains, sections = None, {}, {}
    for line in lines:
        m = re.match(r"^(\w[\w +\-.]*?) n (\d+) interleaved", line)
        if m:
            section = m[1]
            sections[section] = dict(n=int(m[2]), days=[])
        elif section is None:
            continue
        elif m := DAY.match(line):
            sections[section]["days"].append([m[1], *map(int, m.groups()[1:3]), *map(float, m.groups()[3:])])
        elif m := ALL.match(line):
            sections[section]["all"] = [int(m[1]), int(m[2]), *m.groups()[2:]]
        elif m := re.match(r"^mixed bins \S+ movable (\d+) .* tail ([\d.]+)$", line):
            sections[section]["tail"] = (int(m[1]), float(m[2]))
        elif line.startswith("all shifts"):
            sections[section]["shifts"] = line.split()[2]
        elif line.startswith("Insufficient"):
            sections[section]["short"] = True
    p = sections.get("primary")
    if p is None or not ("all" in p or "short" in p):
        return out
    out["cases"] = p["n"]
    if "short" in p:
        return out | dict(support=0, survive=0, passed=0)
    d, a = p["days"], p["all"]
    gain = float(a[5])
    out.update(stat=gain, mae=tuple(a[2:5]), shifts=p.get("shifts"), tail=p.get("tail"))
    out["support"] = int(len(d) >= 4 and min(a[0], a[1]) >= 10 and sum(f > 0 and s > 0 for _, f, s, *_ in d) >= 3)
    out["survive"] = int(out["support"] and gain >= .25 and all(x[7] > 0 for x in d))
    if not out["survive"] or any(x[8] <= 0 for x in d):
        out["passed"] = 0
    elif "tail" in p:
        out["passed"] = int(p["tail"][1] <= .05)
    return out


def stop(line, tap):
    if not line.startswith(("all ", "mixed bins", "Insufficient")):
        return False
    return judge(tap.getvalue().splitlines())["passed"] is not None


def stop_late(line, tap):
    """Everything the rule reads. The enumeration of all shifts that follows can run for days in a displaced world."""
    return line.startswith(("mixed bins", "Insufficient"))


def guards(state, v):
    """Extra blocks named in the plan's last part (clean, backwards, alternate, movable events). Not in `passed`."""
    ns = probe()
    events, other = [], []
    for day in sorted({t[:3] for t in TAGS}):
        tags = sorted(t for t in TAGS if t[:3] == day)
        for t, box in ((tags[0], events), (tags[-1], other)):
            with c.seen(state):
                trace = ns["sensors"]("sw" + t, ns["files"]["sw" + t])
            box += ns["screen"]("sw" + t, ns["calls"]["sw" + t], trace)[0]
    gain = {}
    for name, ev, back in (("clean", [e for e in events if not e.interleaved], False),
                           ("back", events, True), ("other", other, False)):
        tap = core.Tap()
        with core.contextlib.redirect_stdout(tap):
            ns["report"](name, ev, backwards=back)
        a = [ALL.match(x) for x in tap.getvalue().splitlines() if x.startswith("all ")]
        if not a:
            return 0
        gain[name] = float(a[0][6])
    return int(v["tail"][0] >= 10 and gain["clean"] > 0 and gain["other"] > 0 and gain["back"] < v["stat"])


def program(state, full=False):
    with c.seen(state):
        text = core.run(PROGRAM, [c.DATA], full if callable(full) else None if full else stop)
    v = judge(text.splitlines())
    if v["passed"] is None:
        raise RuntimeError("rule not settled by the output")
    return v, text


def probe():
    if not _ns:
        c.check_program(PROGRAM, "4486f2b0")
        _ns.update(c.namespace(PROGRAM))
        with c.seen({}):
            _ns["files"] = _ns["verified"](c.DATA)
        _ns["calls"] = _ns["dialogues"](_ns["files"])
    return _ns


def targets(base, plant, tags=FIRST):
    """(tag, row, fast, target unplanted, target planted) for the cases of the planted run."""
    ns, rows = probe(), []
    for t in tags:
        k = "sw" + t
        with c.seen(plant):
            x = ns["sensors"](k, ns["files"][k])
        with c.seen(base):
            y = ns["sensors"](k, ns["files"][k])
        for e in ns["screen"](k, ns["calls"][k], x)[0]:
            i = e.when * 10 // ns["SEC"]
            f = lambda z: np.median(z[i-9:i+1, 1]) - np.median(z[i+41:i+51, 1])
            assert abs(f(x) - e.now[1]) < 1e-9
            rows.append((t, e.row, e.fast, f(y), f(x)))
    return rows


def one(cell, draw, full=False, spec=None, number=None):
    base, plant, done, first = arrays(cell, draw, spec, number)
    v, _ = program(plant, stop_late if full else False)
    n = sum(len(done[t]) for t in FIRST)
    change, note = "", [f"guards={guards(plant, v) if v['passed'] else 0}", f"label0={sum(l == '0' for t in FIRST for _, l in done[t])}"]
    if draw < 200 or spec:
        cue = [r for r in targets(base, plant) if r[2]]
        if cue:
            change = float(np.mean([r[4] - r[3] for r in cue]))
            hit = {(t, row) for t in FIRST for row, _ in done[t]}
            own = [r[4] - r[3] for r in cue if (r[0], r[1]) in hit]
            note += [f"cue={len(cue)}", f"first={sum((r[0], r[1]) in first for r in cue)}",
                     f"answered={len(own)}", f"own={np.mean(own) if own else np.nan:.4f}"]
        else:
            note.append("cue=0")
    return dict(stat=v["stat"], support=v["support"], survive=v["survive"], passed=v["passed"],
                change=change, cases=v["cases"], planted=n, note=";".join(note))


def real(full=False):
    v, text = program({}, full)
    return dict(stat=v["stat"], support=v["support"], survive=v["survive"], passed=v["passed"], change="",
                cases=v["cases"], planted=0, note="", mae=v["mae"], shifts=v.get("shifts"), text=text)


def measure_s(n=200):
    out, kept, cue = [], [], []
    for d in range(n):
        base, *_ = arrays("zero", d, {}, c.S_CELL)
        r = targets(base, base)
        out += [abs(x[3]) for x in r]
        kept.append(len(r)); cue.append(sum(x[2] for x in r))
    c.save_s(NAME, dict(S=float(np.median(out)), unit="deg, median |pitch now - pitch 5 s later| over all scored cases",
                        worlds=n, cases=len(out), cases_per_world=float(np.mean(kept)), cue_cases_per_world=float(np.mean(cue)),
                        worlds_without_cue=int(np.sum(np.array(cue) == 0))))


if __name__ == "__main__":
    if not (c.HERE / f"S-{NAME}.json").exists():
        measure_s()
    print("S", c.load_s(NAME))
    r = real(True)
    print("G1", r["mae"], r["shifts"], r["cases"], r["mae"] == PUBLISHED["mae"] and r["shifts"] == PUBLISHED["shifts"]
          and r["cases"] == 42 and r["stat"] == PUBLISHED["stat"])
    print("G2 retired with support", r["support"] == 1 and r["survive"] == 0 and r["passed"] == 0)
    size = 8 * c.load_s(NAME)["S"]
    g = [one("g3", d, spec=dict(q=1, m=8, real=True), number=c.G3_CELL) for d in range(10)]
    print("G3 planted", round(size, 2), "realised over all cue cases", round(np.mean([x["change"] for x in g if x["change"] != ""]), 2), g[0]["note"])
    c.physical(sys.modules[__name__])
    c.same(sys.modules[__name__])
