"""A7 pitch-neighbour: does B's nose fall next when A's click gaps are long in mid-cycle?"""
import hashlib, os, pathlib, re, sys
from decimal import Decimal
import numpy as np
import w678 as w, core

TEST, PROGRAM = 7, w.REPO/"experiments/pitch_neighbour.py"
CLICKS = pathlib.Path(os.environ.get("W2H_CLALL", w.DATA/"clall.txt"))
CELLS, HEAD = w.cells(), w.HEAD
DOMINANT = "061"
PUBLISHED = ["41.642357 42.779387 42.547097 43.437659 42.99031", "local matches 745 [ 14   8 743  14   5   6]",
             "shift 0 positive slope and self counts 0 3", "support True primary False robust False"]
RISE, DOWN, BACK, LAT, FADE = 2., 8., 24., (2., 6.), 60.
_c, _sha, _open, _bytes = {}, hashlib.sha256, pathlib.Path.open, pathlib.Path.read_bytes
FEED = {"on": False, "times": {}}


# --- readers: the click table and the bytes that only feed checksums ---
class _Lines(list):
    def __enter__(self): return self
    def __exit__(self, *a): return False


class _Known:
    """Stands for a file verified on disk once; its digest is the one measured then."""
    def __init__(self, h): self.h = h
    def update(self, _): pass
    def hexdigest(self): return self.h


def _p_open(self, mode="r", *a, **k):
    if FEED["on"] and self.name == CLICKS.name:
        out = _Lines()
        for tag, t in _c["clicks"].items():
            t = FEED["times"].get(tag, t)
            out += [b'"0" %d.%09d "%s" 0\n' % (x//10**9, x % 10**9, tag.encode()) for x in t.tolist()]
        return out
    return _open(self, mode, *a, **k)


def _p_bytes(self):
    if FEED["on"] and self.name.endswith("prh10.mat"):
        return _Known(w.file_digest(_Named(self), "sha256").hexdigest())
    return _bytes(self)


class _Named:
    def __init__(self, p): self.name = str(p)


def _sha256(*a, **k):
    if a and isinstance(a[0], _Known):
        return a[0]
    if FEED["on"] and not a:
        return _Known(_c["digest"])
    return _sha(*a, **k)


pathlib.Path.open, pathlib.Path.read_bytes, hashlib.sha256 = _p_open, _p_bytes, _sha256


def setup():
    """Original clicks (ns) for the twelve tags the program reads; every digest is taken from disk here."""
    if _c:
        return _c
    ns = w.namespace(PROGRAM)
    names = ["sw15_"+x for p in ns["PAIRS"] for x in p[:2]]
    keep = {('"'+n+'"').encode(): [] for n in names+["sw19_248a", "sw19_248b"]}
    h = _sha()
    with _open(CLICKS, "rb") as f:
        for line in f:
            h.update(line)
            r = line.split()
            if len(r) == 4 and r[2] in keep:
                keep[r[2]].append(round(Decimal(r[1].decode())*10**9))
    for n in names:
        p = w.DATA/"S06"/(n+"prh10.mat")
        with _open(p, "rb") as f:
            w.file_digest(f, "sha256")
    _c.update(ns=ns, names=names, digest=h.hexdigest(),
              clicks={k.decode().strip('"'): np.sort(np.array(v, np.int64)) for k, v in keep.items()})
    return _c


# --- worlds ---
def tagset(world):
    """The program's own Tag objects for a world, built without its file reading."""
    c, out = setup(), {}
    for n in c["names"]:
        rec, t = world["sensors"][n], world["times"].get(n, c["clicks"][n])
        on, off = w.WEAR[n]
        out[n[5:]] = c["ns"]["Tag"](n[5:], t, np.column_stack([rec["p"], rec["Aw"]]), (on+30)*10**9, (off-30)*10**9)
    return out


def unplanted(delta):
    c, sensors, times = setup(), {}, {}
    for a, b, _, _ in c["ns"]["PAIRS"]:
        a, b = "sw15_"+a, "sw15_"+b
        sensors[a] = w.displaced(a, None, fields=("p", "Aw"))
        d = delta and delta[b[5:8]]
        sensors[b] = w.displaced(b, d, fields=("p", "Aw"))
        if d is not None:
            on, off = (int(v*10**9) for v in w.WEAR[b])
            t = c["clicks"][b]
            t = t[(t >= on) & (t < off)]+round(d*10)*10**8
            times[b] = t[(t >= on) & (t < off)]
    return dict(sensors=sensors, times=times)


def decisions(world):
    """(listener, t, raw cosine of the other's gaps) wherever the other's clicks pass the program's rules."""
    ns, tags = setup()["ns"], tagset(world)
    s, out = 10**9, []
    for name in sorted(ns["OFFSETS"]):
        other, delta = ns["OFFSETS"][name]
        a, b = tags[other], tags[name]
        for t in range(40*s, b.off+30*s+(ns["JUMP"] if name == "091a" else 0)+1, 40*s):
            u = t+delta*(s//100)-8*s
            if b.index(t, t+24*s) is None or a.index(u-24*s, u) is None:
                continue
            m = ns["marks"](a.marks, u, 24)
            r = ns["regular"](m) and ns["rhythm"](m)
            if r:
                out.append((name, b.index(t, t+24*s)/10, r[3], t))
    return out


def tilt(rec, starts, late, amount):
    """Nose down by `amount` degrees (negative: up); depth follows and its offset fades over FADE s."""
    p, A = rec["p"], rec["Aw"]
    n = np.linalg.norm(A, axis=1)
    off = np.zeros(len(p))
    new, caps = A.copy(), 0
    for t, l, a in zip(starts, late, amount):
        i = int(round(t*10))
        k = np.arange(i, min(len(p), i+int((BACK+FADE)*10)+1))
        env = core.pulse(k/10, t+l, RISE, DOWN-l, BACK-l)
        sin = np.clip(A[k, 0]/n[k], -1, 1)
        goal = np.sin(np.clip(np.arcsin(sin)-np.radians(a)*env, -np.pi/2, np.pi/2))
        dw = w.V*(sin-goal)
        caps += bool((np.abs(dw) > w.WCAP).any())
        dw = np.clip(dw, -w.WCAP, w.WCAP)
        hit = env > 0
        s1 = np.clip(sin-dw/w.V, -1, 1)
        c0, c1 = np.sqrt(1-sin**2), np.sqrt(1-s1**2)
        with np.errstate(divide="ignore", invalid="ignore"):
            side = np.where((c0 > 1e-6)[:, None], A[k, 1:]*(c1/c0)[:, None], np.column_stack([np.zeros(len(k)), n[k]*c1]))
        new[k[hit], 0], new[k[hit], 1:] = (n[k]*s1)[hit], side[hit]
        off[k] += np.nancumsum(dw)/10*(1-core.ramp(((k-i)/10-BACK)/FADE))
    return dict(p=np.maximum(p+off, np.minimum(p, 0)), Aw=new), caps


def make(cell, draw, m=None):
    """Return (unplanted, planted, number of responders, capped responses, z by listener decision)."""
    c, spec = setup(), CELLS[cell]
    r = core.rng(TEST, list(CELLS).index(cell), draw)
    delta = {b[:3]: round(core.displacement(r, *w.LO_HI), 1) for _, b, _, _ in c["ns"]["PAIRS"]}
    base = unplanted(None if spec.get("real") else delta)
    if not spec["m"]:
        return base, base, 0, 0, {}
    d = decisions(base)
    yes, late = w.answers(r, [x[0][:3] for x in d], spec, DOMINANT)
    z = np.array([x[2] for x in d])
    z = (z-z.mean())/z.std()
    amount, caps = (spec["m"] if m is None else m)*(S() and core.ordinary("a7", spec.get("real")))*z, 0
    who, at, late = np.array([x[0] for x in d]), np.array([x[1] for x in d]), LAT[0]+late*(LAT[1]-LAT[0])
    new = dict(sensors=dict(base["sensors"]), times=base["times"])
    for tag in sorted(set(who)):
        k = yes & (who == tag)
        new["sensors"]["sw15_"+tag], n = tilt(base["sensors"]["sw15_"+tag], at[k], late[k], amount[k])
        caps += n
    return base, new, int(yes.sum()), caps, {(x[0], x[3]//10**9): v for x, v in zip(d, z)}


def outcomes(world):
    return {k: v[1] for k, v in w.quiet(setup()["ns"]["collect"], tagset(world), 0).items()}


def S():
    return w.size("a7", lambda d: np.array(list(outcomes(make("zero", d)[0]).values())))


def change(base, new, z):
    """Degrees of added swing per standard deviation of the cue (its sign is part of the cue)."""
    a, b = outcomes(base), outcomes(new)
    k = sorted(set(a) & set(b) & set(z))
    x, d = np.array([z[i] for i in k]), np.array([b[i]-a[i] for i in k])
    return (float(x@d/(x@x)) if k else 0.), len(k), float(d.mean()) if k else 0.


# --- rule ---
def verdict(text):
    """Published rule on the printed numbers. None = not printed yet."""
    lines, v = text.splitlines(), lambda s: [float(x) for x in re.findall(r"[-\d.]+(?:e[-+]\d+)?", s)]
    runs, part, others, mode = [], [], [], None
    for i, s in enumerate(lines):
        if re.match(r"\d+ n slope self", s):
            part.append(v(s.split("loss")[1]))
        elif s.startswith("shift "):
            counts = [int(x) for x in s.split()[-2:]]
            mode = ("run", counts, part); part = []
        elif s.startswith(("common ", "omit ")):
            mode = ("other",)
        elif s.startswith("[") and "] loss [" in s and mode:
            n, l = s.split("loss")
            if mode[0] == "run":
                runs.append(dict(n=[int(x) for x in v(n)], loss=v(l), slopes=mode[1][0], self=mode[1][1],
                                 wins=sum(g[2] < g[1] for g in mode[2])))
            else:
                others.append(v(l))
            mode = None
    out = dict(stat=None, support=None, parts=[], runs=runs, others=others)
    if runs:
        r = runs[0]
        b, ctx, full, rev, rot = r["loss"]
        out["stat"] = round(min(b, ctx)-full, 6)      # against the better main rival
        out["parts"] = [r["slopes"] >= 3, r["self"] >= 3, r["wins"] >= 3, full <= .99*min(b, ctx), full < min(rev, rot)]
    out["parts"] += [x["loss"][2] < x["loss"][1] for x in runs]+[x[2] < x[1] for x in others]
    if "inconclusive, missing group" in text or any(min(x["n"]) < 20 for x in runs):
        out["support"] = 0
    elif len(runs) == 3:
        out["support"] = 1
    out["complete"] = len(runs) == 3 and len(others) == 7
    return out


def stop(line, tap):
    if not (line.startswith("[") or line.startswith("inconclusive")):
        return False
    v = verdict(tap.getvalue()+"\n")
    return v["support"] is not None and v["stat"] is not None and (not v["support"] or not all(v["parts"]) or v["complete"])


def play(world, full):
    setup()
    w.WORLD.clear(); w.WORLD.update(world["sensors"])
    FEED.update(on=True, times=world["times"])
    try:
        text = core.run(PROGRAM, [CLICKS, w.DATA/"S06"], None if full else stop)
    finally:
        w.WORLD.clear(); FEED.update(on=False, times={})
    v = verdict(text)
    if v["stat"] is None:
        if v["support"] is None:
            raise RuntimeError("rule lines missing")
        return dict(stat="", support=0, survive=0, passed=0, cases=0, note="a whole group missing at nominal time"), text
    ok = int(v["support"] and v["complete"] and all(v["parts"]))
    said = re.search(r"^support (\w+) primary (\w+) robust (\w+)$", text, re.M)
    if said and ok != int(said.groups() == ("True",)*3):
        raise RuntimeError("rule code disagrees with the program")
    r = v["runs"][0]
    return dict(stat=v["stat"], support=v["support"], survive=ok, passed=ok, cases=sum(r["n"]),
                note=f"n={'/'.join(map(str, r['n']))} B={r['loss'][0]} ctx={r['loss'][1]} timed={r['loss'][2]} "
                     f"slopes={r['slopes']} self={r['self']} wins={r['wins']}"), text


def one(cell, draw, full=False):
    base, new, n, caps, z = make(cell, draw)
    row, _ = play(new, full)
    if draw >= 200:
        ch = extra = ""
    elif not n:
        ch, extra = 0., ""
    else:
        ch, k, mean = change(base, new, z)
        extra = f" cue_cases={k} plain_mean={mean:.4f}"
    return dict(row, change=ch, planted=n, note=row["note"]+extra+f" capped={caps}")


def real(full=False, text=False):
    row, t = play(unplanted(None), full)
    row = dict(row, change=0., planted=0)
    return (row, t) if text else row


def g3():
    for m in (1, 8):
        base, new, n, caps, z = make("real_q1_m1", 0, m)
        ch, k, mean = change(base, new, z)
        print(f"G3 at {m} x S: change per SD {ch:+.3f} deg on {k} cases (plain mean {mean:+.3f}), planted {m*S():.3f}, "
              f"ratio {ch/(m*S()):.2f}, capped {caps}/{n}")
    k = [len(outcomes(make("zero", d)[0])) for d in range(40)]
    print("cases under displacement, 745 without: mean", np.mean(k), "min", min(k), "max", max(k))


def sanity():
    out = []
    for d in range(20):
        base, new, *_ = make("q1_m4" if d % 2 else "q1_m1", d)
        f = sorted(new["sensors"])[d % 10]
        pic = lambda r: dict(p=r["p"], pitch=np.arcsin(np.clip(r["Aw"][:, 0]/np.linalg.norm(r["Aw"], axis=1), -1, 1)))
        a, b = base["sensors"][f], new["sensors"][f]
        out.append(w.physical(pic(b), pic(a), 10))
        out[-1]["norm"] = float(np.nanmax(abs(np.linalg.norm(a["Aw"], axis=1)-np.linalg.norm(b["Aw"], axis=1))))
    w.show(out)
    print("largest change of |Aw|", max(o["norm"] for o in out))


if __name__ == "__main__":
    me = sys.modules[__name__]
    if sys.argv[1:2] == ["--look"]:        # 40 worlds per cell at most: does the machinery work
        w.machinery(me, CELLS, min(40, int(sys.argv[2])))
    else:
        w.gates(me, PUBLISHED, "page: failed", "a7")
