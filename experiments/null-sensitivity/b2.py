"""B2 · T-95 delayed-buzz · experiments/delayed_buzz.py --transfer on displaced and planted minutes."""
import json, re, sys, time
import numpy as np
import core, s160
from s160 import PAIRS, SONAR, DOMINANT, DATA, HERE

TEST = 10
PROGRAM = s160.REPO / "experiments" / "delayed_buzz.py"
SFILE = HERE / "S-b2.json"


def spec(r, base="B0", vary=False, drop=False):
    return dict(r=r, base=base, vary=vary, drop=drop)


CELLS = {
    "zero": spec(0.0),
    "r.02": spec(.02), "r.05": spec(.05), "r.10": spec(.10), "r.20": spec(.20), "r.40": spec(.40),
    "vary_r.20": spec(.20, vary=True),
    "real_r.20": spec(.20, base="B1"),
    "drop_r.20": spec(.20, drop=True),
    "r.04": spec(.04), "real_r.10": spec(.10, base="B1"), "real_r.04": spec(.04, base="B1"),
}
HEAD = ["zero", "r.20", "r.10", "r.04", "vary_r.20"]
NUMBER = {c: i for i, c in enumerate(CELLS)}
_ns = {}


def ns():
    if not _ns:
        s160.check_files(PROGRAM, "2502236c")
        _ns.update(s160.namespace(PROGRAM))
    return _ns


def world(cell, draw):
    s = CELLS[cell] if isinstance(cell, str) else cell
    r = core.rng(TEST, NUMBER[cell] if isinstance(cell, str) else 99, draw)
    k = s160.shifts(r)
    if s["base"] == "B1":
        k = [0] * 4
    m, base = s160.displaced(k)
    tags = s160.tags_of(m, base)
    order = [(a, b) for x, y in PAIRS for a, b in ((x, y), (y, x))]
    n = [len(tags[a].t) for a, _ in order]
    late, u = r.integers(10, 13, sum(n)), r.random(sum(n))
    yes = u < s["r"]
    if s["vary"]:
        yes &= core.responders(r, sum(n), .8, np.repeat([i // 2 for i in range(len(order))], n))
    cut = np.cumsum(n)[:-1]
    info = dict(shift=k, cues=0, answers=0, planted=0, shallow=0, already=0, masked=0)
    full = m
    if s["r"]:
        new = {t: z.buzz.copy() for t, z in tags.items()}
        for (a, b), L, Y in zip(order, np.split(late, cut), np.split(yes, cut)):
            pair = a if (a, b) in PAIRS else b
            if s["drop"] and pair == DOMINANT:
                continue
            A, B = tags[a], tags[b]
            info["cues"] += int((A.buzz == 1).sum())          # original flags only: no answers to answers
            j = np.flatnonzero((A.buzz == 1) & Y)
            i = np.searchsorted(B.t, A.t[j] + 60 - 1e-4) + L[j]   # starts 60 L to 60 L + 60 s after the cue ends
            i = i[(A.t[j] + 60 > B.t[0] - 60 + 1e-4) & (i < len(B.t))]
            i = i[np.isfinite(B.buzz[i]) & np.isfinite(B.p[i])]
            info["answers"] += len(i)
            if pair in SONAR:
                info["masked"] += int((~B.base[i]).sum())
                i = i[B.base[i]]
            info["shallow"] += int((B.p[i] <= 100).sum())
            i = np.unique(i[B.p[i] > 100])
            info["already"] += int((B.buzz[i] == 1).sum())
            info["planted"] += int((B.buzz[i] == 0).sum())
            new[b][i] = 1
        for t in tags:
            tags[t].buzz = new[t]
        full = s160.put(m.copy(), "BUZZ_pres", tags, "buzz")
    return m, full, base, info


# ---- the rule of delayed-buzz-plan.md:77-86, applied to the printed numbers
NAMES = [a for a, _ in PAIRS]
LINE = re.compile(r"^(.+?) n (\d+) directions (\d) Brier ((?:[\d.]+ ?)+) gain ([+-][\d.]+)$")
COLS = ("history", "C", "F", "opposite", "expected", "expected+cue")


def parse(line, got):
    x = LINE.match(line)
    if x:
        v = list(map(float, x[4].split()))
        got[x[1]] = dict(zip(COLS if len(v) == 6 else ("history", "C", "F", "other"), v),
                         n=int(x[2]), directions=int(x[3]), gain=float(x[5]))
    elif line.endswith(" no cases"):
        got[line[:-9]] = None
    elif line.startswith("pair ") and "cue and B positives" in line:
        w = line.split()
        got["count " + w[1]] = int(w[-2]), int(w[-1])
    elif line.startswith("runs movable"):
        got["tail"] = float(line.split()[-1])


RECENT = "history C F recent"


def judge(got):
    P = got["primary"]
    ok = []
    for g in NAMES:
        p, c = got.get(g + " pair"), got.get("count " + g)
        if p and c and p["directions"] == 2 and p["n"] >= 100 and min(c[0], p["n"] - c[0], c[1]) >= 10:
            ok.append(g)
    support = len(ok) >= 3
    retired = support and (P["gain"] <= 0 or sum(got[g + " pair"]["gain"] < 0 for g in ok) >= 2)
    bad = []
    if not support: bad.append("support")
    if retired: bad.append("retired")
    if P["gain"] < .00015: bad.append("size")
    if any(got[g + " pair"]["gain"] <= 0 for g in ok): bad.append("group")
    bad += [k for k in ("history", "opposite") if P["F"] >= P[k]]
    if P["expected+cue"] >= P["expected"]: bad.append("expected")
    for k in ("first stretch", "quiet"):
        if k in got and not (got[k] and got[k]["gain"] > 0): bad.append(k)
    if RECENT in got and not (got[RECENT] and got[RECENT]["F"] < got[RECENT]["other"]): bad.append("recent")
    if "tail" in got and got["tail"] > .05: bad.append("tail")
    done = all(k in got for k in ("first stretch", "quiet", RECENT, "tail"))
    return support, retired, (False if bad else True if done else None), bad


def run(m, base, short=True):
    got = {}
    def stop(line, tap):
        parse(line, got)
        return short and got.get("primary") is not None and judge(got)[2] is not None
    with s160.reader(m, base):
        text = core.run(PROGRAM, [DATA, "--transfer"], stop)
    if not got.get("primary"):
        return dict(stat="", support=0, survive=0, passed=0, cases=0, bad=["empty"]), text
    support, retired, passed, bad = judge(got)
    return dict(stat=got["primary"]["gain"], support=int(support), survive=int(support and not retired),
                passed=int(bool(passed)), cases=got["primary"]["n"], bad=bad), text


def rows(m, base):
    """The program's own cases: {b: array(i, y, cue)}. Scores are not needed, so they are set to 0."""
    n = ns()
    with s160.reader(m, base):
        data = s160.quiet(n["read"], DATA, True)
    zero = {k: np.zeros(len(v.y)) for k, v in data.items()}
    return {b: s160.quiet(n["issue"], data[a], data[b], zero, .3, False)[:, :3]
            for x, y in PAIRS for a, b in ((y, x), (x, y))}


def realised(m, full, base):
    """Extra buzz minutes among every scored cue case, and the same among deep cases without a buzz."""
    old, d = s160.tags_of(m, base), []
    for b, g in rows(full, base).items():
        g = g[g[:, 2] == 1]
        i = g[:, 0].astype(int)
        d.append(np.c_[g[:, 1] - old[b].buzz[i], (old[b].p[i] > 100) & (old[b].buzz[i] == 0)])
    d = np.concatenate(d)
    return d[:, 0], d[:, 1] == 1


def one(cell, draw, short=True):
    m, full, base, info = world(cell, draw)
    row, _ = run(full, base, short)
    bad = row.pop("bad")
    change = ""
    if draw < 200:
        change = 0.0 if full is m else (lambda v: float(v.mean()) if len(v) else "")(realised(m, full, base)[0])
    note = "shift " + "/".join(map(str, info["shift"]))
    note += "".join(f" {k} {info[k]}" for k in ("cues", "answers", "shallow", "already", "masked"))
    return dict(row, change=change, planted=info["planted"], note=f"{note} fails {','.join(bad)}")


def real(full=True):
    m, base = s160.displaced([0] * 4)
    row, text = run(m, base, not full)
    row["note"] = "fails " + ",".join(row.pop("bad"))
    row.update(change=0.0, planted=0, text=text)
    return row


def ordinary():
    """S from 200 displaced worlds with nothing planted: share of scored minutes with a buzz start."""
    y, n = [], []
    for d in range(200):
        m, _, base, _ = world("zero", d)
        r = np.concatenate(list(rows(m, base).values()))
        y.append(r[:, 1].mean()); n.append(len(r))
    S = float(np.average(y, weights=n))
    SFILE.write_text(json.dumps(dict(S=S, unit="share of minutes", worlds=200, cell="zero",
        per_world_range=[float(min(y)), float(max(y))], cases_mean=float(np.mean(n)),
        cases_range=[int(min(n)), int(max(n))])) + "\n")
    return S


def main():
    ns()
    if not SFILE.exists():
        ordinary()
    print("S", SFILE.read_text().strip())
    t = real(True)
    x = t["text"]
    print("G1", "train cases and positives 3499 1090 " in x and "primary n 3644 " in x and ".12344544" in x
          and ".12338420" in x and re.search(r"tail 0\.676\b", x) is not None)
    print([l for l in x.splitlines() if l.startswith(("primary", "runs movable"))])
    print("G2", "retired" in t["note"] and t["survive"] == 0 and t["passed"] == 0, t["note"])
    for q in (.2, 1.0):
        v, w = [], []
        for d in range(10):
            m, full, base, info = world(spec(q, base="B1"), d)
            a, free = realised(m, full, base)
            v.append(a.mean()); w.append(a[free].mean())
        print(f"G3 r={q}: realised over all cue cases {np.mean(v):.4f} ({np.mean(v) / q:.3f} of r); "
              f"over deep cue minutes without a buzz {np.mean(w):.4f}")
    names, same, sec = list(CELLS), 0, []
    for d in range(40):
        c = names[d % len(names)]
        t0 = time.time(); a = one(c, 1000 + d); sec.append(time.time() - t0)
        b = one(c, 1000 + d, short=False)
        ok = all(a[k] == b[k] for k in ("stat", "support", "survive", "passed"))
        same += ok
        if not ok: print("DIFF", c, d, a, b)
    print("short = full on", same, "of 40; seconds per short run", round(float(np.mean(sec)), 2), "max", round(max(sec), 2))
    for d in range(20):
        m, full, base, info = world(["r.20", "r.40", "vary_r.20"][d % 3], 2000 + d)
        a, b = m.BUZZ_pres.to_numpy(float), full.BUZZ_pres.to_numpy(float)
        assert (np.isnan(a) == np.isnan(b)).all() and set(b[np.isfinite(b)]) <= {0, 1}
        up = np.flatnonzero(np.nan_to_num(b) != np.nan_to_num(a))
        assert (b[up] == 1).all() and (m.depth_first.to_numpy()[up] > 100).all()
        other = [c for c in m.columns if c != "BUZZ_pres"]
        assert m[other].equals(full[other])
        on = np.concatenate([w for t, w in s160.original()["where"].items()])
        assert np.isin(up, on).all()
    print("20 records: flags 0/1, new ones only deeper than 100 m on the eight test tags, no other column touched")


if __name__ == "__main__":
    main()
