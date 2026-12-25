"""A3 turn-window: planted steadying of the listener after another whale's coda."""
import csv, functools, sys
import numpy as np, scipy.spatial.transform
import core
import a35_common as c

TEST, ID = 3, "a3"
PROGRAM = c.REPO / "experiments/turn_window.py"
PIN = "4ee1ea09"
ROOT = c.DATA / "flat"
ARGV = [ROOT, "--april"]
PAIRS = [("119a", "119b"), ("078a", "078c"), ("090a", "090b"), ("091a", "091b")]
USED = ("p", "pitch", "roll", "head")
TAGS = [t for p in PAIRS for t in p]
CUT = {"119a": 33440, "119b": 31590, "078a": 35570, "090b": 32455}   # program: STOP - 30 s
NO_HEADING = {"119b"}          # wrong sensor axis (discoveries/compass-repair.md)
DOMINANT = "090"               # 48 of 101 scored cases
LATENCY, STEADY, DECAY = (0.0, 2.0), 4.0, 30.0
PUBLISHED = dict(B=-.060988, A=.031089, stat=-.092077)

CELLS = {"zero": dict(q=1, f=0)}
for q, fs in ((1, (.1, .25, .5, .9)), (.5, (.25, .5)), (.2, (.25, .5))):
    for f in fs:
        CELLS[f"q{q}_f{f}"] = dict(q=q, f=f)
CELLS["vary_f0.5"] = dict(q=.8, f=.5, vary=True)
CELLS["real_q1_f0.5"] = dict(q=1, f=.5, real=True)
CELLS["drop_q1_f0.5"] = dict(q=1, f=.5, drop=True)
CELLS["real_q0.5_f0.5"] = dict(q=.5, f=.5, real=True)
CELLS["real_q0.2_f0.5"] = dict(q=.2, f=.5, real=True)
CELLS["gate"] = dict(q=1, f=.9, real=True)      # G3 only
CELLS["one_zero"] = dict(q=1, f=0, one=True)    # the first plan: only the second tag of a pair moves
CELLS["one_q1_f0.5"] = dict(q=1, f=.5, one=True)
HEAD = ["zero", "q1_f0.5", "q0.5_f0.5", "q0.2_f0.5", "vary_f0.5"]
NUMBER = {k: i for i, k in enumerate(CELLS)}


@functools.lru_cache(None)
def cues():
    """tag -> onsets (s) of the first coda of every bout not credited to the wearer."""
    out = {t: [] for t in TAGS}
    with (ROOT / "dswp-2014-2016-retagged-maor-2025.csv").open() as f:
        for r in csv.DictReader(f):
            t = r["Tag"][2:]
            if t in out and r["Focal"] != "1.0":
                out[t].append(float(r["TsTo"]))
    return {t: np.sort(v)[core.bouts(np.sort(v))] for t, v in out.items()}


def steady(rec, tag, start, f):
    """Shrink deviations from the start value by f for 4 s, then give the offset back over 30 s."""
    i = int(np.ceil(start*c.FS))
    n, m = int(STEADY*c.FS), int(DECAY*c.FS)
    lo, hi = c.span(tag, CUT.get(tag))
    if i < lo or i+n >= hi:
        return False
    names = [k for k in ("head", "pitch", "roll") if not (k == "head" and tag in NO_HEADING)]
    if not all(np.isfinite(rec[k][i:i+n+1]).all() for k in ("head", "pitch", "roll")):
        return False
    j = min(i+n+m+1, len(rec["p"]))
    back = 1 - core.ramp(np.arange(j-i-n)/m)
    for k in names:
        x = rec[k][i:j].copy()
        good = np.isfinite(x)
        if k != "pitch":
            x[good] = np.unwrap(x[good])
        off = np.empty(len(x))
        off[:n+1] = -f*(x[:n+1]-x[0])
        off[n:] = off[n]*back
        y = x+off
        if k == "pitch":
            y = np.clip(y, -np.pi/2, np.pi/2)
        else:
            y = (y+np.pi) % (2*np.pi) - np.pi
        rec[k][i:j] = y
    return True


def world(cell, draw, dose=True):
    """Set the displaced (and planted) records; return the list of planted (tag, cue time)."""
    s, r = CELLS[cell], core.rng(TEST, NUMBER[cell], draw)
    shift = {a[:3]: core.displacement(r) for a, _ in PAIRS}
    q = cues()
    tag = np.concatenate([[t]*len(q[t]) for t in TAGS])
    when = np.concatenate([q[t] for t in TAGS])
    yes = core.responders(r, len(tag), s["q"], [t[:3] for t in tag] if s.get("vary") else None)
    late = r.uniform(*LATENCY, len(tag))
    c.STATE.clear()
    for a, b in PAIRS:
        for t in (a, b):
            if s.get("real") or (t == a and s.get("one")):
                c.STATE[t] = {k: c.original(t)[k].copy() for k in USED}
            else:
                c.STATE[t] = c.moved(t, shift[a[:3]], CUT.get(t), USED)
    hits = []
    if dose and s["f"]:
        for t, w, y, l in zip(tag, when, yes, late):
            if y and not (s.get("drop") and t[:3] == DOMINANT) and steady(c.STATE[t], t, w+l, s["f"]):
                hits.append((t, w))
    return hits


def table(text, label):
    """The program's own lines for one variant: per date and equal-date means."""
    dates, mean, omit = {}, None, []
    for line in text.splitlines():
        w = line.split()
        if w[:2] == ["date", label]:
            dates[w[2]] = dict(n=int(w[3]), v=np.array(w[6:], float))
        elif w[:2] == ["summary", label]:
            mean = np.array(w[3:-2], float)
        elif w[:2] == ["omit", label]:
            omit.append(np.array(w[3:], float))
    return dates, mean, omit

# Positions from the end: A gain -6, B gain -5, B minus A -4, centred A -3, B -2, B minus A -1.
GUARDS = ("fine", "coarse", "axis", "tight", "spaced", "positive")


def verdict(text):
    dates, mean, omit = table(text, "primary")
    n = {d: v["n"] for d, v in dates.items()}
    support = sum(n.values()) >= 20 and len(n) >= 3 and n.get("091", 0) >= 5
    if mean is None:
        return dict(stat=np.nan, support=0, survive=0, passed=0, B=np.nan, A=np.nan, april=np.nan)
    good = mean[-5] > 0 and mean[-4] > 0
    if "091" in dates:
        good = good and dates["091"]["v"][-5] > 0 and dates["091"]["v"][-4] > 0
    survive = support and good
    passed = survive and len(omit) == len(dates) and all(o[-5] > 0 and o[-4] > 0 for o in omit)
    passed = passed and mean[-2] > 0 and mean[-1] > 0
    for g in GUARDS if passed else ():
        m = table(text, g)[1]
        passed = passed and m is not None and m[-5] > 0 and m[-4] > 0
    return dict(stat=mean[-4], support=int(support), survive=int(survive), passed=int(passed),
                B=mean[-5], A=mean[-6], april=dates["091"]["v"][-4] if "091" in dates else np.nan)


def stop(line, tap):
    """End once one part has failed: at the end of each variant's block."""
    w = line.split()
    if w[:2] == ["date", "net"] or w[:2] == ["empty", "net"]:
        v = verdict_partial(tap.getvalue())
        return not v
    if w and w[0] == "summary" and w[1] in GUARDS:
        m = np.array(w[3:-2], float)
        return not (m[-5] > 0 and m[-4] > 0) or w[1] == "positive"
    return False


def verdict_partial(text):
    """Can the full rule still pass after the primary block?"""
    v = verdict(text)
    if not v["survive"]:
        return False
    _, mean, omit = table(text, "primary")
    return bool(all(o[-5] > 0 and o[-4] > 0 for o in omit) and mean[-2] > 0 and mean[-1] > 0)


@functools.lru_cache(None)
def needed(tag, n):
    """Samples whose orientation the program can read: 130.5 s before to 10.5 s after any coda."""
    keep = np.zeros(n, bool)
    with (ROOT / "dswp-2014-2016-retagged-maor-2025.csv").open() as f:
        for r in csv.DictReader(f):
            if r["Tag"][2:] == tag:
                t = int(float(r["TsTo"])*c.FS)
                keep[max(0, t-1305):max(0, t+106)] = True
    return keep


class transform:
    Rotation = None


class Quick:
    """scipy's Rotation for the needed samples only; all others become NaN."""
    def __init__(self, order, angles):
        self.order, self.angles = order, angles

    from_euler = classmethod(lambda cls, order, angles: cls(order, angles))

    def as_matrix(self):
        keep = needed(c.LAST[0], len(self.angles))
        out = np.full((len(self.angles), 3, 3), np.nan)
        out[keep] = transform.Rotation.from_euler(self.order, self.angles[keep]).as_matrix()
        return out


class quick:
    """Swap the class only while the program imports and runs."""
    def __enter__(self):
        self.old = scipy.spatial.transform.Rotation
        transform.Rotation = self.old
        scipy.spatial.transform.Rotation = Quick

    def __exit__(self, *a):
        scipy.spatial.transform.Rotation = self.old


def program(full):
    with c.readers():
        if full:
            return core.run(PROGRAM, ARGV)
        with quick():
            return core.run(PROGRAM, ARGV, stop)


@functools.lru_cache(None)
def library():
    ns = c.namespace(PROGRAM)
    with c.readers():
        rec = ns["read"](ROOT)
    return ns, rec, {m.i: m for v in rec.values() for m in v}


def cases(text):
    """[(listener tag, cue sample, cue s, observed listener rate)] for the primary pitch sign."""
    marks, out = library()[2], []
    for line in text.splitlines():
        if line.startswith("case -1 "):
            w = line.split()
            m = marks[int(w[3])]
            out.append((m.tag, m.time//(10**8), m.time/1e9, float(w[-18:][10])))
    return out


def rates(rows):
    """Listener's rate for the same cases on the records now in STATE, by the program's function."""
    ns, rec, _ = library()
    code, motion = {x[0][3:]: x[0] for x in ns["PAIRS"]} | {x[1][3:]: x[1] for x in ns["PAIRS"]}, {}
    out = []
    with c.readers():
        for tag, t, _, _ in rows:
            if tag not in motion:
                f = ns["posture"](ROOT, code[tag], rec[tag], -1)
                motion[tag] = dict(zip(f.__code__.co_freevars, f.__closure__))["motion"].cell_contents
            out.append(motion[tag](t+20)[0])
    return np.array(out)


def flows(text):
    lost = 0
    for line in text.splitlines():
        if line.startswith("flow -1 "):
            lost += eval(line.split(maxsplit=4)[4], {"__builtins__": {}}).get("coverage", 0)
    return lost


def result(text, hits, change=""):
    v = verdict(text)
    rows = cases(text)
    first = {(t, round(w, 4)) for t, w in hits}
    y = np.log1p([r[3] for r in rows])
    d, _, omit = table(text, "primary")
    no119 = omit[list(d).index("119")] if "119" in d and omit else np.full(6, np.nan)
    note = (f"B={v['B']:.6f};A={v['A']:.6f};april={v['april']:.6f};no119_B={no119[-5]:.6f};"
            f"no119={no119[-4]:.6f};lost={flows(text)};answered="
            f"{sum((r[0], round(r[2], 4)) in first for r in rows)};n="
            + "/".join(f"{k}:{x['n']}" for k, x in d.items()))
    return dict(stat=v["stat"], support=v["support"], survive=v["survive"], passed=v["passed"],
                change=change, cases=len(rows), planted=len(hits), note=note,
                mad=float(np.median(abs(y-np.median(y)))) if len(y) else np.nan)


def compare(cell, draw, text, hits):
    """Per scored case: target planted, target unplanted, whether its own cue was answered."""
    rows, first = cases(text), {(t, round(w, 4)) for t, w in hits}
    world(cell, draw, dose=False)
    return (np.log1p([r[3] for r in rows]), np.log1p(rates(rows)),
            np.array([(r[0], round(r[2], 4)) in first for r in rows]))


def one(cell, draw, full=False):
    hits = world(cell, draw)
    text = program(full)
    change = ""
    if draw < 200:
        change = 0.0
        if hits and cases(text):
            y, y0, _ = compare(cell, draw, text, hits)
            change = float(np.mean(y-y0))
    return result(text, hits, change)


def real(full=True):
    c.STATE.clear()
    return result(program(full), [])


if __name__ == "__main__":
    import a35_gates
    a35_gates.main(sys.modules[__name__])
