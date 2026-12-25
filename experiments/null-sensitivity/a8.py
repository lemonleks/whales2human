"""A8 depth-order: does the wearer go deeper after another whale's opening whose second half is quicker?"""
import ast, re, sys
import numpy as np
import w678 as w, core

TEST, PROGRAM = 8, w.REPO/"experiments/depth_order.py"
CELLS, HEAD = w.cells(), w.HEAD
DOMINANT = "061b"
PUBLISHED = ["development       349 0.16854629 0.15410162 0.15458470", "tail 269 / 999", "0.21796528 0.22921920"]
RISE, HOLD, BACK, LAT = 5., 10., 30., (1.5, 3.5)
_c = {}


def setup():
    """First quicker-second-half opening of every bout, per recorder. Openings pass the program's prefix rule."""
    if _c:
        return _c
    ns = w.namespace(PROGRAM)
    rec = ns["annotations"](w.DATA/ns["S19"], {t[:3] for t in ns["DATES"]})
    files, cues, ms, zero = [], [], ns["MS"], 0
    for tag, (date, release) in ns["DATES"].items():
        f = f"sw{date[2:4]}_{tag}"
        on, off = w.WEAR[f]
        end = min(off, release-30) if release else off
        files.append((tag, f, end))
        a = []
        for c in rec[tag]:
            g = c.gaps[:4]
            if (c.role != 1 and len(g) == 4 and min(g) >= 20*ms and max(g) <= 600*ms and sum(g) <= 1500*ms
                    and g[0]+g[1] > g[2]+g[3] and on <= c.start/1e9 <= end):
                a.append(c.start/1e9)
                zero += c.role == 0
        cues += [(tag, f, a[i]) for i in core.bouts(a)]
    _c.update(ns=ns, files=files, cues=cues, zero=zero)
    return _c


def S():
    return w.size("a8", lambda d: np.array([e.now[1] for e in _events(make("zero", d)[0])]))


def make(cell, draw, m=None):
    """Return (unplanted, planted, number of responders, capped responses)."""
    c, spec = setup(), CELLS[cell]
    r = core.rng(TEST, list(CELLS).index(cell), draw)
    delta = {t: core.displacement(r, *w.LO_HI) for t, _, _ in c["files"]}
    yes, late = w.answers(r, [t for t, _, _ in c["cues"]], spec, DOMINANT)
    base = {f: w.displaced(f, None if spec.get("real") else delta[t], end) for t, f, end in c["files"]}
    if not yes.any():
        return base, base, 0, 0
    amount, new, caps = (spec["m"] if m is None else m)*(S() and core.ordinary("a8", spec.get("real"))), {}, 0
    at = np.array([t for _, _, t in c["cues"]])+LAT[0]+late*(LAT[1]-LAT[0])
    who = np.array([f for _, f, _ in c["cues"]])
    for f, rec in base.items():
        new[f] = dict(rec)
        caps += w.descend(new[f], 10., at[yes & (who == f)], amount, RISE, HOLD, BACK)
    return base, new, int(yes.sum()), caps


def _events(world):
    setup()
    w.WORLD.clear(); w.WORLD.update(world)
    try:
        return w.quiet(_c["ns"]["select"], w.DATA, True)
    finally:
        w.WORLD.clear()


def change(base, new):
    a, b = _events(base), _events(new)
    assert [(e.tag, e.call.row) for e in a] == [(e.tag, e.call.row) for e in b]
    q = _c["ns"]["contrast"](np.array([e.call.gaps[:4] for e in a]))
    d = [y.now[1]-x.now[1] for x, y, s in zip(a, b, q) if s > 0]
    return float(np.mean(d)) if d else 0., len(d)


def verdict(text):
    """Published rule and guards on the printed numbers. None = not printed yet."""
    now, _, before = text.partition("\nbefore full")
    if before and "\n" not in before:
        before = ""

    def panel(t, name):
        g = re.search(rf"^{name} +(\d+) (\S+) (\S+) (\S+) (\S+) \d+/\d+ .*$", t, re.M)
        return g and (int(g[1]), *map(float, g.groups()[1:]))
    get = lambda pat: (lambda g: g and g[1])(re.search(pat, now, re.M))
    dev, tra = panel(now, "development"), panel(now, "transfer")
    sd = get(r"^transfer q SD (\S+)$")
    slope = get(r"^now full training coefficient \(m per SD\) (\S+)$")
    slope = slope and float(slope)
    who = get(r"^wearer group, n, q SD (\[.*\])$")
    support = None
    if who:
        big = [x for x in ast.literal_eval(who) if x[1] >= 5]
        support = int(len(big) >= 5 and all(x[2] >= .02 for x in big) and bool(tra) and tra[0] >= 10 and float(sd) >= .02)
    none = "transfer no cases" in now
    keep = [dev and dev[2]-dev[3] > 0, False if none else tra and tra[2]-tra[3] > 0, slope and slope > 0]
    sign = re.search(r"^sign tail (\d+) / (\d+)$", now, re.M)
    omit = [float(x) for x in re.findall(r"^omit \S+ +\d+ \S+ \S+ \S+ (\S+) ", now, re.M)]
    tail = get(r"rotation tail .* plus-one (\S+) null")
    b1, b2 = panel(before, "development"), panel(before, "transfer")
    more = [dev and dev[4] >= 2, tra and tra[4] >= 2, dev and dev[3] < dev[1], tra and tra[3] < tra[1],
            sign and int(sign[1])/int(sign[2]) <= .05,
            False if any(x <= 0 for x in omit) else (True if tail else None),
            tail and float(tail) <= .05, b1 and b1[4] < dev[4], b2 and b2[4] < tra[4]]
    return dict(stat=round(dev[2]-dev[3], 8) if dev else None, transfer=round(tra[2]-tra[3], 8) if tra else "",
                cases=(dev[0] if dev else 0)+(tra[0] if tra else 0), support=support, keep=keep, more=more)


def stop(line, tap):
    if not line.startswith(("wearer group", "sign tail", "omit", "rows in", "development", "transfer")):
        return False
    v = verdict(tap.getvalue()+"\n")
    return v["support"] is not None and (not v["support"] or any(x is False for x in v["keep"]+v["more"])
                                         or all(x is not None for x in v["keep"]+v["more"]))


def play(world, full):
    w.WORLD.clear(); w.WORLD.update(world)
    try:
        text = core.run(PROGRAM, [w.DATA, "--transfer"], None if full else stop)
    finally:
        w.WORLD.clear()
    v = verdict(text)
    if v["stat"] is None or v["support"] is None:
        raise RuntimeError("rule lines missing")
    s = int(v["support"] and all(bool(x) for x in v["keep"]))
    return dict(stat=v["stat"], support=v["support"], survive=s, passed=int(s and all(bool(x) for x in v["more"])),
                cases=v["cases"], note=f"transfer_gain={v['transfer']}"), text


def one(cell, draw, full=False):
    base, new, n, caps = make(cell, draw)
    row, _ = play(new, full)
    ch, k = change(base, new) if draw < 200 else ("", "")
    return dict(row, change=ch, planted=n, note=row["note"]+f" cue_cases={k} capped={caps}")


def real(full=False, text=False):
    row, t = play({}, full)
    row = dict(row, change=0., planted=0)
    return (row, t) if text else row


def g3():
    c = setup()
    by = {t: sum(x[0] == t for x in c["cues"]) for t, _, _ in c["files"]}
    print("cue bouts", len(c["cues"]), by, "cues with label 0:", c["zero"])
    for m in (1, 8):
        base, new, n, caps = make("real_q1_m1", 0, m)
        a, b = _events(base), _events(new)
        q = c["ns"]["contrast"](np.array([e.call.gaps[:4] for e in a]))
        d = np.array([y.now[1]-x.now[1] for x, y in zip(a, b)])/(m*S())
        first = np.array([any(t == e.tag and abs(s-e.call.start/1e9) < 1e-6 for t, _, s in c["cues"]) for e in a])
        k = q > 0
        print(f"G3 at {m} x S: change {d[k].mean()*m*S():+.3f} m on {k.sum()} cue cases, planted {m*S():.3f}, ratio {d[k].mean():.2f} "
              f"(first in bout {first.sum()}: {d[first].mean():.2f}; other cue cases {d[k & ~first].mean():.2f}; non-cue {d[~k].mean():.2f}), capped {caps}/{n}")
    k = [len(_events(make("zero", d)[0])) for d in range(200)]
    print("cases lost by displacement, of 371: mean", 371-np.mean(k), "max", 371-min(k))


def sanity():
    out = []
    for d in range(20):
        base, new, _, _ = make("q1_m4" if d % 2 else "q1_m1", d)
        f = sorted(new)[d % len(new)]
        out.append(w.physical(new[f], base[f], 10))
    w.show(out)


if __name__ == "__main__":
    me = sys.modules[__name__]
    if sys.argv[1:2] == ["--look"]:        # 40 worlds per cell at most: does the machinery work
        w.machinery(me, CELLS, min(40, int(sys.argv[2])))
    else:
        w.gates(me, PUBLISHED, "page: failed on both panels", "a8")
