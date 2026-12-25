"""B1 · T-163 buzz-depth-target · experiments/buzz_layer.py on displaced and planted minutes."""
import json, sys, time
import numpy as np
import core, s160
from s160 import PAIRS, SONAR, DOMINANT, DATA, HERE

TEST = 9
PROGRAM = s160.REPO / "experiments" / "buzz_layer.py"
SFILE = HERE / "S-b1.json"
CAP = 90.0            # 1.5 m/s for one minute
HOLD, BACK = 5, 5     # minutes


def spec(q=1.0, m=None, metres=None, base="B0", vary=False, drop=False):
    return dict(q=q, m=m, metres=metres, base=base, vary=vary, drop=drop)


CELLS = {
    "zero": spec(m=0.0),
    "q1_m0.5": spec(m=.5), "q1_m1": spec(m=1), "q1_m2": spec(m=2), "q1_m4": spec(m=4),
    "q0.5_m1": spec(.5, 1), "q0.5_m2": spec(.5, 2), "q0.2_m1": spec(.2, 1), "q0.2_m2": spec(.2, 2),
    "vary_m1": spec(.8, 1, vary=True),
    "real_q1_m1": spec(m=1, base="B1"),
    "drop_q1_m1": spec(m=1, drop=True),
    "q1_5m": spec(metres=5.0),
    "real_q0.5_m1": spec(.5, 1, base="B1"), "real_q0.2_m1": spec(.2, 1, base="B1"),
}
HEAD = ["zero", "q1_m1", "q0.5_m1", "q0.2_m1", "vary_m1"]
NUMBER = {c: i for i, c in enumerate(CELLS)}
_ns = {}


def ns():
    if not _ns:
        s160.check_files(PROGRAM, "7d20f5c7")
        _ns.update(s160.namespace(PROGRAM))
    return _ns


def size(s):
    if s["metres"] is not None:
        return s["metres"]
    return s["m"] * core.ordinary("b1", s["base"] == "B1") if s["m"] else 0.0


def draws(r, tags, s):
    """Displacement is drawn before this. One latency and one answer per minute of each caller."""
    order = [(a, b) for x, y in PAIRS for a, b in ((x, y), (y, x))]
    n = [len(tags[a].t) for a, _ in order]
    late = r.integers(0, 2, sum(n))
    date = np.repeat([i // 2 for i in range(len(order))], n)
    yes = core.responders(r, sum(n), s["q"], date if s["vary"] else None)
    cut = np.cumsum(n)[:-1]
    return dict(zip(order, zip(np.split(late, cut), np.split(yes, cut))))


def plant(tags, answer, step, drop, info):
    """Overwrite depth in place, minute by minute, both directions at once."""
    ramp = np.diff(core.ramp(np.arange(BACK + 1) / BACK))
    for pair in PAIRS:
        if drop and pair[0] == DOMINANT:
            continue
        state, events = {}, []
        for b, a in (pair, pair[::-1]):
            A, B = tags[a], tags[b]
            late, yes = answer[a, b]
            # a cue that ended a minute or more before B's record began has no first minute on B
            cues = np.flatnonzero((A.buzz == 1) & yes & (A.t + 60 > B.t[0] - 60 + 1e-4))
            seen = np.searchsorted(B.t, A.t[cues] + 60 - 1e-4)       # first minute after the cue ends
            start = {}
            for j, i in zip(cues, seen):
                start.setdefault(i + late[j], []).append((j, i))
            nat = np.diff(B.p)
            state[b] = dict(off=0.0, debt=0.0, held=[], start=start, nat=nat, raw=B.p.copy(),
                            top=np.nanmax(abs(nat)), other=a, mask=pair[0] in SONAR)
            info["cues"] += int((A.buzz == 1).sum())
            events += [(t, b, i) for i, t in enumerate(B.t[:-1])]
        events.sort()
        for t, b, i in events:
            z, B, A = state[b], tags[b], tags[state[b]["other"]]
            if z["mask"] and not (B.base[i] and B.base[i + 1]):
                z["off"] = z["debt"] = 0.0
                z["held"] = []
                continue                                             # raw depth stays outside the mask
            d = z["nat"][i]
            if not np.isfinite(d):
                z["off"] = z["debt"] = 0.0
                z["held"] = []
                continue
            lo, hi = max(-CAP, -z["top"] - d), min(CAP, z["top"] - d)
            for h in z["held"]:
                age = i - h[0] - 1 - HOLD
                if 0 <= age < BACK:
                    z["debt"] += h[1] * ramp[age]
            z["held"] = [h for h in z["held"] if i - h[0] - 1 - HOLD < BACK - 1]
            move = float(np.clip(-z["debt"], lo, hi))
            z["debt"] += move
            for j, first in z["start"].get(i, ()):
                if not B.p[first] > 100:
                    info["shallow"] += 1
                    continue
                layer = np.nanmean(A.p[j:j + 2]) if np.isfinite(A.p[j:j + 2]).any() else np.nan
                gap = layer - (B.p[i] + move)
                if not np.isfinite(gap) or gap == 0:
                    continue
                want = np.sign(gap) * min(step, abs(gap))
                got = float(np.clip(move + want, lo, hi)) - move
                info["reach"] += abs(gap) < step
                info["capped"] += abs(got - want) > 1e-9
                if got * want <= 0:
                    continue
                move += got
                z["held"].append((i, got))
                info["planted"] += 1
                info["metres"] += abs(got)
            z["off"] += move
            raw = z["raw"][i + 1]
            B.p[i + 1] = max(raw + z["off"], min(raw, 0.0))
            info["floor"] += raw + z["off"] < min(raw, 0.0)


def world(cell, draw, step=None):
    """(unplanted table, planted table, mask, info)"""
    s = CELLS[cell] if isinstance(cell, str) else cell
    r = core.rng(TEST, NUMBER[cell] if isinstance(cell, str) else 99, draw)
    k = s160.shifts(r)
    if s["base"] == "B1":
        k = [0] * 4
    m, base = s160.displaced(k)
    tags = s160.tags_of(m, base)
    answer = draws(r, tags, s)
    info = dict(shift=k, cues=0, planted=0, metres=0.0, capped=0, reach=0, shallow=0, floor=0)
    step = size(s) if step is None else step
    full = m
    if step:
        plant(tags, answer, step, s["drop"], info)
        full = s160.put(m.copy(), "depth_first", tags, "p")
    return m, full, base, info


# ---- the rule of buzz-layer-plan.md:75-81, applied to the printed numbers
GROUPS = ("1", "3", "8", "9")
GUARDS = ("omit-1", "omit-3", "omit-8", "omit-9", "no-prior-approach", "first-runs", "no-B-buzz-overlap")
KEYS = ("n", "buzz", "win", "loss", "tie", "last", "H", "C", "F", "reverse", "always", "saved")


def parse(line, got):
    w = line.split()
    if line.startswith("rotation blocks"):
        got["tail"] = float(line.split("percentiles", 1)[1].split()[2])
    elif w and w[0] in GROUPS + GUARDS + ("all",) + tuple(t for p in PAIRS for t in p):
        if len(w) == 15:
            got[w[0]] = dict(zip(KEYS, map(float, w[1:13])))
        elif w[1:] == ["no", "forecasts"]:
            got[w[0]] = None


def judge(got):
    """passed is None while undecided."""
    A = got["all"]
    ok = [g for g, p in zip(GROUPS, PAIRS) if got.get(g) and all(got.get(t) for t in p) and got[g]["n"] >= 60
          and min(got[g]["buzz"], got[g]["n"] - got[g]["buzz"]) >= 10]
    support = len(ok) >= 3
    retired = support and (A["saved"] <= 0 or sum(got[g]["saved"] < 0 for g in ok) >= 2)
    bad = []
    if not support: bad.append("support")
    if retired: bad.append("retired")
    if A["saved"] < .01 * A["C"]: bad.append("1%")
    if any(got[g]["saved"] <= 0 for g in ok): bad.append("group")
    bad += [k for k in ("H", "last", "reverse", "always") if A["F"] >= A[k]]
    if "tail" in got and got["tail"] > .05: bad.append("tail")
    bad += [g for g in GUARDS if g in got and not (got[g] and got[g]["saved"] > 0)]
    done = "tail" in got and all(g in got for g in GUARDS)
    return support, retired, (False if bad else True if done else None), bad


def run(m, base, short=True):
    got = {}
    def stop(line, tap):
        parse(line, got)
        return short and "all" in got and judge(got)[2] is not None
    with s160.reader(m, base):
        text = core.run(PROGRAM, [DATA], stop)
    if "all" not in got:        # nothing scored
        return dict(stat="", support=0, survive=0, passed=0, cases=0, bad=["empty"]), text
    support, retired, passed, bad = judge(got)
    return dict(stat=got["all"]["saved"], support=int(support), survive=int(support and not retired),
                passed=int(bool(passed)), cases=int(got["all"]["n"]), bad=bad), text


def rows(m, base):
    n = ns()
    with s160.reader(m, base):
        return n["select"](s160.quiet(n["read"], DATA))


def realised(m, full, base):
    """Mean over every scored cue case of the extra next-minute movement toward the caller's layer."""
    r = rows(full, base)
    r = r[r.cue == 1]
    p = m.depth_first
    at = {n: k for k, n in enumerate(m.index)}
    k = np.array([at[i] for i in r.i], int)
    p = p.to_numpy(float)
    return (r.s * (r.y - (p[k + 1] - p[k]))).to_numpy(), r


def one(cell, draw, short=True, step=None):
    m, full, base, info = world(cell, draw, step)
    row, _ = run(full, base, short)
    bad = row.pop("bad")
    change = ""
    if draw < 200:
        change = 0.0 if full is m else (lambda v: float(v.mean()) if len(v) else "")(realised(m, full, base)[0])
    note = "shift " + "/".join(map(str, info["shift"]))
    note += "".join(f" {k} {info[k]}" for k in ("cues", "capped", "reach", "shallow", "floor"))
    note += f" mean_m {info['metres'] / max(info['planted'], 1):.2f} fails {','.join(bad)}"
    return dict(row, change=change, planted=info["planted"], note=note)


def real(full=True):
    m, base = s160.displaced([0] * 4)
    row, text = run(m, base, not full)
    row["note"] = "fails " + ",".join(row.pop("bad"))
    row.update(change=0.0, planted=0, text=text)
    return row


def ordinary():
    """S from 200 displaced worlds with nothing planted: median |next-minute depth change| over scored cases."""
    y, n = [], []
    for d in range(200):
        m, _, base, _ = world("zero", d, 0.0)
        r = rows(m, base)
        y.append(abs(r.y.to_numpy())); n.append(len(r))
    S = float(np.median(np.concatenate(y)))
    SFILE.write_text(json.dumps(dict(S=S, unit="m", worlds=200, cell="zero", per_world_median_range=[
        float(min(map(np.median, y))), float(max(map(np.median, y)))], cases_mean=float(np.mean(n)),
        cases_range=[int(min(n)), int(max(n))])) + "\n")
    return S


def main():
    import pathlib
    ns()
    if not SFILE.exists():
        ordinary()
    print("S", SFILE.read_text().strip())
    t = real(True)
    want = [l for l in (pathlib.Path(sys.argv[1]).read_text().splitlines() if sys.argv[1:] else [])]
    line = next(l for l in t["text"].splitlines() if l.startswith("all "))
    print("G1", "1737 778" in line and all(x in line for x in ("1286.462786", "1323.685817", "1328.552055", "-4.866237"))
          and "18 1129 0.565 " in t["text"], "| whole summary same as saved output:",
          want[:len(t["text"].splitlines())] == t["text"].splitlines() if want else "not given")
    print("G2", "retired" in t["note"] and t["survive"] == 0 and t["passed"] == 0, t["note"])
    # G3 on the real alignment
    S = json.loads(SFILE.read_text())["S"]
    for mult in (1, 8):
        v, raw, each = [], [], []
        for d in range(10):
            s = spec(m=mult, base="B1")
            m, full, base, info = world(s, d)
            x, r = realised(m, full, base)
            v.append(x.mean()); each.append(info["metres"] / info["planted"]); raw.append((info["planted"], info["capped"], info["reach"]))
        print(f"G3 q=1 {mult}xS={mult * S:.1f} m: realised {np.mean(v):.2f} m = {np.mean(v) / (mult * S):.3f} of nominal, "
              f"{np.mean(v) / np.mean(each):.3f} of the {np.mean(each):.1f} m moved per response; planted/capped/reach", np.mean(raw, 0))
    # short against full
    names, same, sec = list(CELLS), 0, []
    for d in range(40):
        c = names[d % len(names)]
        t0 = time.time(); a = one(c, 1000 + d); sec.append(time.time() - t0)
        b = one(c, 1000 + d, short=False)
        ok = all(a[k] == b[k] for k in ("stat", "support", "survive", "passed"))
        same += ok
        if not ok: print("DIFF", c, d, a, b)
    print("short = full on", same, "of 40; seconds per short run", round(float(np.mean(sec)), 2), "max", round(max(sec), 2))
    # 20 planted records
    worst = 0
    for d in range(20):
        m, full, base, info = world(["q1_m1", "q1_m4", "q0.5_m2", "vary_m1"][d % 4], 2000 + d)
        x, y = s160.tags_of(m, base), s160.tags_of(full, base)
        for k in x:
            top = np.nanmax(abs(np.diff(x[k].p)))
            step = abs(np.diff(y[k].p))
            joined = x[k].base[1:] & x[k].base[:-1]
            worst = max(worst, np.nanmax(step[joined]) / top)
            assert np.nanmin(y[k].p) >= min(0, np.nanmin(x[k].p)) and np.nanmax(y[k].p) < 2300
            assert (np.isnan(x[k].p) == np.isnan(y[k].p)).all()
            if k in ("241a", "241b", "244a", "245a", "255b", "255c"):
                out = ~x[k].base & np.isfinite(x[k].p)
                assert (x[k].p[out] == y[k].p[out]).all()
    print("20 records: no depth above the surface beyond the original, largest step / own largest", round(worst, 4))


if __name__ == "__main__":
    main()
