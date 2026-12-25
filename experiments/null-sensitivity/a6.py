"""A6 vowel-move: does the listener go deeper after a coda labelled a?"""
import re, sys
import numpy as np
import w678 as w, core

TEST, PROGRAM = 6, w.REPO/"experiments/vowel_move.py"
CELLS, HEAD = w.cells(), w.HEAD
DOMINANT = "2015-03-31"
PUBLISHED = ["   206  retained", "date-mean saving -0.020231; positive on 2/4 dates", "p = 0.368 (367/999"]
RISE, HOLD, BACK, LAT = 10., 30., 60., (.5, 3.)
_c = {}


def setup():
    """Clocks, dates and the first a-coda of every bout heard by every listener."""
    if _c:
        return _c
    ns = w.namespace(PROGRAM)
    codas, date = ns["load"](w.DATA)
    flagged, lab = ns["flags"](codas, date), ns["labels"](w.DATA, False)
    file = {t: f"sw{ns['YEAR'][date[t][:4]]}_{t}" for t in codas}
    cues, tags, shared = [], set(), 0
    for x in sorted(codas):
        for y in sorted(codas):
            if x == y or date[x] != date[y]:
                continue
            off, _ = ns["clock"](codas[min(x, y)], codas[max(x, y)])
            if off is None:
                continue
            off = off if x < y else -off
            tags |= {x, y}
            on, end = w.WEAR[file[y]]
            a = [c for c in codas[x] if c.claimed and lab.get(c.num, ("",))[0] == "a"]
            shared += sum((x, c.row) in flagged for c in a)
            a = [c for c in a if (x, c.row) not in flagged and on <= c.end+off <= end]
            for i in core.bouts([c.start for c in a]):
                cues.append((date[y], file[y], a[i].end+off))
    _c.update(ns=ns, files=sorted((date[t], file[t]) for t in tags), cues=cues, shared=shared)
    return _c


def S():
    return w.size("a6", lambda d: np.array([c["y"] for c in _cases("zero", d)]))


def make(cell, draw, m=None):
    """Return (unplanted, planted, number of responders, capped responses)."""
    c, spec = setup(), CELLS[cell]
    r = core.rng(TEST, list(CELLS).index(cell), draw)
    delta = {d: core.displacement(r, *w.LO_HI) for d in sorted({d for d, _ in c["files"]})}
    yes, late = w.answers(r, [d for d, _, _ in c["cues"]], spec, DOMINANT)
    base = {f: w.displaced(f, None if spec.get("real") else delta[d]) for d, f in c["files"]}
    if not yes.any():
        return base, base, 0, 0
    amount, new, caps = (spec["m"] if m is None else m)*(S() and core.ordinary("a6", spec.get("real"))), {}, 0
    at = np.array([t for _, _, t in c["cues"]])+LAT[0]+late*(LAT[1]-LAT[0])
    who = np.array([f for _, f, _ in c["cues"]])
    for f, rec in base.items():
        new[f] = dict(rec)
        caps += w.descend(new[f], float(w.original(f)["fs"]), at[yes & (who == f)], amount, RISE, HOLD, BACK)
    return base, new, int(yes.sum()), caps


def _build(world):
    w.WORLD.clear(); w.WORLD.update(world)
    try:
        return _c["ns"]["build"](w.DATA, verbose=False)
    finally:
        w.WORLD.clear()


def _cases(cell, draw):
    return _build(make(cell, draw)[0])


def change(base, new):
    a, b = _build(base), _build(new)
    assert [(c["pair"], c["row"]) for c in a] == [(c["pair"], c["row"]) for c in b]
    d = [y["y"]-x["y"] for x, y in zip(a, b) if x["cue"] == 0]
    return float(np.mean(d)) if d else 0., len(d)


def verdict(text):
    """Published rule on the printed numbers. None = not printed yet."""
    get = lambda pat: (lambda g: g and g.groups())(re.search(pat, text, re.M))
    el = get(r"both categories: (\d+)")
    pr = get(r"^PRIMARY .*date-mean saving (\S+); positive on (\d+)/")
    p = get(r"date x type: p = (\S+) ")
    pl = get(r"placebo \(A's next.*date-mean saving (\S+) vs observed (\S+)")
    do = get(r"^DOMINANT .*date-mean saving (\S+);")
    kept = get(r"^ +(\d+)  retained")
    return dict(stat=float(pr[0]) if pr else None, cases=int(kept[0]) if kept else 0,
                support=int(int(el[0]) >= 3) if el else None,
                parts=[pr and float(pr[0]) > 0, pr and int(pr[1]) >= 3, p and float(p[0]) <= .05,
                       pl and float(pl[0]) < float(pl[1]), do and float(do[0]) > 0])


def stop(line, tap):
    if not line.startswith(("PRIMARY", "label shuffle", "  placebo", "DOMINANT")):
        return False
    v = verdict(tap.getvalue()+"\n")
    return v["support"] is not None and (not v["support"] or any(x is False for x in v["parts"])
                                         or all(x is not None for x in v["parts"]))


def play(world, full):
    w.WORLD.clear(); w.WORLD.update(world)
    try:
        text = core.run(PROGRAM, [w.DATA], None if full else stop)
    finally:
        w.WORLD.clear()
    v = verdict(text)
    if v["stat"] is None:
        raise RuntimeError("no primary line")
    ok = int(v["support"] and all(bool(x) for x in v["parts"]))
    return dict(stat=v["stat"], support=v["support"], survive=ok, passed=ok, cases=v["cases"]), text


def one(cell, draw, full=False):
    base, new, n, caps = make(cell, draw)
    row, _ = play(new, full)
    ch, k = change(base, new) if draw < 200 else ("", "")
    return dict(row, change=ch, planted=n, note=f"cue_cases={k} capped={caps}")


def real(full=False, text=False):
    row, t = play({}, full)
    row = dict(row, change=0., planted=0, note="")
    return (row, t) if text else row


def g3():
    c = setup()
    print("cue bouts", len(c["cues"]), {d: sum(x[0] == d for x in c["cues"]) for d in sorted({x[0] for x in c["cues"]})},
          "a-codas credited to both wearers, left out:", c["shared"])
    for m in (1, 8):
        base, new, n, caps = make("real_q1_m1", 0, m)
        ch, k = change(base, new)
        print(f"G3 at {m} x S: change {ch:+.3f} m on {k} cue cases, planted {m*S():.3f}, ratio {ch/(m*S()):.2f}, capped {caps}/{n}")
    lost = [206-len(_cases("zero", d)) for d in range(200)]
    print("cases lost by displacement, of 206: mean", np.mean(lost), "max", max(lost))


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
        w.gates(me, PUBLISHED, "page: not supported", "a6")
