"""A5 delayed-motion: planted 1 s acceleration burst 4.0-5.5 s after another whale's coda."""
import csv, functools, os, sys
from itertools import accumulate
import numpy as np
import core
import a35_common as c

TEST, ID = 5, "a5"
PROGRAM = c.REPO / "experiments/delayed_motion.py"
PIN = "c9dbeb89"
ARGV = [c.DATA, "--all", "--details"]
TRAIN = ("106a", "119b", "078a", "090b")
TARGET = ("114b", "061b", "085a", "103a")
TAGS = ("106a", "106b", "119a", "119b", "078a", "078b", "078c", "090a", "090b") + TARGET
CUT = {t: v-30 for t, v in {"061b": 26830, "078a": 35600, "085a": 34260, "090b": 32485, "106a": 30655,
       "106b": 32175, "114b": 23390, "119a": 33470, "119b": 31620}.items()}   # program: RELEASE - 30 s
USED = ("p", "pitch", "A")
DOMINANT = "061"               # 2 March 2015, 364 of 524 scored triples
LATENCY = (4.0, 5.5)
# Both switches are explained in notes-a5.md. The defaults are the plan as written.
RANGE = tuple(float(x) for x in os.environ.get("W2H_A5_RANGE", "60,300").split(","))
EARLIER = os.environ.get("W2H_A5_106", "earlier") == "earlier"   # 16 April 2014 always moves earlier
VARIANT = ("-" + "-".join(f"{x:g}" for x in RANGE))*(RANGE != (60, 300)) + "-anyside"*(not EARLIER)
PULSE = 10                     # samples
PUBLISHED = dict(stat=-.020770)

CELLS = {"zero": dict(q=1, m=0)}
for q, ms in ((1, (.5, 1, 2, 4)), (.5, (1, 2)), (.2, (1, 2))):
    for m in ms:
        CELLS[f"q{q}_m{m}"] = dict(q=q, m=m)
CELLS["vary_m1"] = dict(q=.8, m=1, vary=True)
CELLS["real_q1_m1"] = dict(q=1, m=1, real=True)
CELLS["drop_q1_m1"] = dict(q=1, m=1, drop=True)
CELLS["real_q0.5_m1"] = dict(q=.5, m=1, real=True)
CELLS["real_q0.2_m1"] = dict(q=.2, m=1, real=True)
CELLS["gate"] = dict(q=1, m=8, real=True)      # G3 only
HEAD = ["zero", "q1_m1", "q0.5_m1", "q0.2_m1", "vary_m1"]
NUMBER = {k: i for i, k in enumerate(CELLS)}


@functools.lru_cache(None)
def cues():
    """tag -> last-click times (s) of the first coda of every bout not credited to the wearer."""
    got = {t: [] for t in TAGS}
    for name, only in (("S01/sperm-whale-dialogues.csv", False), ("S19A/sw103a.csv", True)):
        with (c.DATA / name).open(encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                t = r["REC"][2:6]
                if t not in got or (t == "103a") != only:
                    continue
                if (float(r["Focal"]) == 1) if only else (int(r["Whale"]) == 1):
                    continue
                n = int(float(r["nClicks"]))
                s = float(r["TsTo"])
                got[t].append((s, s+sum(float(r[f"ICI{k}"]) for k in range(1, n))))
    out = {}
    for t, v in got.items():
        v = np.array(sorted(v))
        out[t] = v[core.bouts(v[:, 0]), 1]
    return out


@functools.lru_cache(None)
def strong(tag):
    """The tag's 95th percentile of the program's movement measure, on the animal."""
    lo, hi = c.span(tag, CUT.get(tag))
    j = 10*np.linalg.norm(np.diff(c.original(tag)["A"][lo:hi], axis=0), axis=1)
    return np.nanpercentile(j, 95)


def shape():
    """Alternating signs under a raised-cosine envelope, largest sample-to-sample change 1."""
    k = np.arange(PULSE)
    v = (-1.)**k * core.ramp(2*(k+.5)/PULSE) * (k < PULSE/2) + \
        (-1.)**k * core.ramp(2*(PULSE-k-.5)/PULSE) * (k >= PULSE/2)
    return v / abs(np.diff(np.r_[0, v, 0])).max()


SHAPE = shape()


def burst(rec, tag, start, m, axis):
    i = int(np.floor(start*c.FS))
    lo, hi = c.span(tag, CUT.get(tag))
    if i-1 < lo or i+PULSE >= hi or not np.isfinite(rec["A"][i-1:i+PULSE+1]).all():
        return False
    rec["A"][i:i+PULSE] += m*strong(tag)/10*SHAPE[:, None]*axis
    return True


def world(cell, draw, dose=True):
    s, r = CELLS[cell], core.rng(TEST, NUMBER[cell], draw)
    days = list(dict.fromkeys(t[:3] for t in TAGS))
    shift = {d: core.displacement(r, *RANGE) for d in days}
    if EARLIER:
        shift["106"] = -abs(shift["106"])
    q = cues()
    tag = np.concatenate([[t]*len(q[t]) for t in TAGS])
    when = np.concatenate([q[t] for t in TAGS])
    yes = core.responders(r, len(tag), s["q"], [t[:3] for t in tag] if s.get("vary") else None)
    late = r.uniform(*LATENCY, len(tag))
    axis = r.normal(size=(len(tag), 3))
    axis /= np.linalg.norm(axis, axis=1, keepdims=True)
    c.STATE.clear()
    for t in TAGS:
        c.STATE[t] = ({k: c.original(t)[k].copy() for k in USED} if s.get("real")
                      else c.moved(t, shift[t[:3]], CUT.get(t), USED))
    hits = []
    if dose and s["m"]:
        for t, w, y, l, a in zip(tag, when, yes, late, axis):
            if y and not (s.get("drop") and t[:3] == DOMINANT) and burst(c.STATE[t], t, w+l, s["m"], a):
                hits.append((t, w))
    return hits


def parse(text):
    n, v, mixed = {}, {"omit": []}, 0
    for line in text.splitlines():
        w = line.split()
        if w[:1] == ["test"] and w[1] != "date" and w[2] == "n":
            n[w[1]] = int(w[4])
            v.setdefault("day", {})[w[1]] = float(w[-2])
        elif w[:1] == ["recordings"]:
            mixed += int(w[3])
        elif w[:3] == ["test", "date", "gains"]:
            v["gain"] = np.array(w[3:6], float)
        elif w[:2] == ["omit", "date"]:
            v["omit"].append(float(w[-1]))
        elif w[:1] == ["rotation"]:
            v["tail"] = float(w[w.index("tail")+1])
        elif w[:4] == ["Brier", "by", "placement,", "base"]:
            v["base"] = float(w[5])
    return n, mixed, v


def verdict(text):
    n, mixed, v = parse(text)
    support = sum(k >= 10 for k in n.values()) >= 3 and mixed >= 15
    if "gain" not in v:
        return dict(stat=np.nan, support=0, survive=0, passed=0)
    g = v["gain"]
    survive = support and g[1] > 0 and g[1] > g[0] and g[1] > g[2]
    passed = (survive and g[1] >= .001 and sum(x > 0 for x in v["day"].values()) >= 3
              and len(v["omit"]) == len(n) and all(x > 0 for x in v["omit"]) and v.get("tail", 1) <= .05)
    return dict(stat=g[1], support=int(support), survive=int(survive), passed=int(passed))


def stop(line, tap):
    """End at the rotation line, or at the trial list's end once the rule has already failed."""
    if line.startswith("rotation "):
        return True
    if line.startswith("Brier by placement"):
        v = verdict(tap.getvalue())
        return not v["survive"] or v["stat"] < .001
    return False


def program(full):
    with c.readers():
        return core.run(PROGRAM, ARGV, None if full else stop)


@functools.lru_cache(None)
def library():
    import contextlib, io
    ns = c.namespace(PROGRAM)
    with c.readers(), contextlib.redirect_stdout(io.StringIO()):
        return ns, *ns["annotations"](c.DATA, TARGET)


def trials(text):
    """[(tag, csv row, spike in seconds 4-6)] of the test dates."""
    out, on = [], False
    for line in text.splitlines():
        on = on or line.startswith("test ")
        if on and line.startswith("trial ") and not line.startswith("trial columns"):
            w = line.split()
            out.append((w[1], int(w[3]), int(w[10])))
        if line.startswith("Brier by placement"):
            break
    return out


def spikes():
    """The same outcomes for the records now in STATE, by the program's own selection."""
    import contextlib, io
    ns, calls, check, disputed = library()
    out = {}
    with c.readers(), contextlib.redirect_stdout(io.StringIO()):
        for t in TARGET:
            for x in ns["select"](ns["Sensor"](c.DATA, t), calls[t], (set(), set()), disputed):
                out[t, x.call.row] = x.y[1]
    return out


@functools.lru_cache(None)
def ends():
    return {(t, x.row): float(x.end) for t in TARGET for x in library()[1][t]}


def result(text, hits, change=""):
    v = verdict(text)
    rows = trials(text)
    n, mixed, p = parse(text)
    lost = 0
    for line in text.splitlines():
        w = line.split()
        if w[:1] == ["selection"] and w[1] in TARGET and w[2] == "other":
            d = eval(line.split(maxsplit=4)[4], {"__builtins__": {}})
            lost += d.get("history", 0)+d.get("followup", 0)
    first = {(t, round(w, 3)) for t, w in hits}
    answered = sum((t, round(ends()[t, k], 3)) in first for t, k, _ in rows)
    g = p.get("gain", np.full(3, np.nan))
    note = (f"early={g[0]:.6f};late={g[2]:.6f};tail={p.get('tail', '')};mixed={mixed};lost={lost};"
            f"answered={answered};n=" + "/".join(f"{k}:{x}" for k, x in n.items()))
    return dict(stat=v["stat"], support=v["support"], survive=v["survive"], passed=v["passed"],
                change=change, cases=len(rows), planted=len(hits), note=note,
                base=float(np.mean([r[2] for r in rows])) if rows else np.nan)


def compare(cell, draw, text, hits):
    """Per scored case: target planted, target unplanted, whether its own cue was answered."""
    rows, first = trials(text), {(t, round(w, 3)) for t, w in hits}
    world(cell, draw, dose=False)
    was = spikes()
    return (np.array([y for _, _, y in rows], float), np.array([was[t, k] for t, k, _ in rows], float),
            np.array([(t, round(ends()[t, k], 3)) in first for t, k, _ in rows]))


def one(cell, draw, full=False):
    hits = world(cell, draw)
    try:
        text = program(full)
    except IndexError as e:
        # The program cannot run when a training tag keeps no case: predict() on an empty list.
        if "too many indices" not in str(e):
            raise
        return dict(stat=np.nan, support=0, survive=0, passed=0, change="", cases=0,
                    planted=len(hits), note="program stopped: a training tag has no case", base=np.nan)
    change = ""
    if draw < 200:
        change = 0.0
        if hits and trials(text):
            y, y0, _ = compare(cell, draw, text, hits)
            change = float(np.mean(y-y0))
    return result(text, hits, change)


def real(full=True):
    c.STATE.clear()
    return result(program(full), [])


if __name__ == "__main__":
    import a35_gates
    a35_gates.main(sys.modules[__name__])
