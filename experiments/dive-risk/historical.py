"""Replay the published conditional scores, then change the suffix, not the model."""
import json
import runpy
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import expit

EXP = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(EXP / d) for d in ("next-move", "next-move-again", "listener-map")]
import next_move as m
import again
import listener_map as lm

# Apply the authors' corrections once, without invoking the command-line drivers.
for directory in ("next-move", "listener-map"):
    runpy.run_path(str(EXP / directory / "gap.py"))


def manifest(directory):
    lines = (EXP / directory / "inputs.sha256").read_text().splitlines()
    return {Path(n).name: h for h, n in map(str.split, lines)}


def paired_inputs(root, table):
    model = json.loads((EXP / "next-move/model.json").read_text())
    w = m.dominica(root / "S06")
    records = m.table(w, model, "leave")
    beta = model["leave"]["companion"]
    cues = m.codas(table, w)
    original = m.sound_gain(records, beta, cues, dict.fromkeys(cues, 0))[0]
    maps = lm.d.depths(root / "S06")
    n = events = possible = pending = 0
    for tag, trace in w.items():
        x, y, t, j = m.rows(trace, "leave")
        other = lm.Whale(*maps[tag])
        tt, yy, xx, jj = lm.rows(other, 0)
        for a, b in zip((x, y, t, j), (xx, yy, tt + other.t0, jj)):
            np.testing.assert_allclose(a, b, rtol=0, atol=1e-12)
        pending += int(((other.z[tt] >= 10) & (other.z[tt - 1] >= 10)).sum())
        n += len(t)
        events += int(y.sum())
        possible += len(t) * sum(c != tag and c[:8] == tag[:8] for c in w)
    print("T-1667 unpaired rows/events", n, events, "pending", pending, "A possible paired ticks", possible)
    for r in records:
        r["tag"], r["partner"] = r["pair"]
        r["cue"] = m.heard(cues[r["date"]], r["t"])
        r["f"] = r["off"] + m.add(m.states(r["c"], r["t"]), beta)
    return w, records, m.per_event(original)


def repeat_inputs(root, table):
    known = manifest("next-move-again")
    w = {f[:9]: again.depth(root / "S06", f[:9], known) for f in known if f.endswith(".mat")}
    records = again.table(w, again.codas(table, w))
    weights = json.loads((EXP / "next-move-again/frozen-held.json").read_text())
    original = again.score(records, weights, "any")[0]
    a, b = (np.array(weights["any"][k]) for k in ("without", "with"))
    for r in records:
        r["partner"] = ""
        r["cue"] = again.cue(r, "any")
        r["f"] = r["off"] + r["Z"] @ a
        r["g"] = r["off"] + r["Z"] @ b[:-1] + r["cue"] * b[-1]
    return w, records, original


def issue(w, t):
    """Membership in the actual own schedule, on a local index."""
    return any(b + 60 <= t <= min(b + 2400, e) and (t - b) % 10 == 0
               for b, e, _, _ in m.spells(w, "leave"))


def witness(z, t):
    """Two constructed extensions. Both have a later complete deep dive too."""
    prefix = z[:t + 1]
    up = np.arange(z[t] - 1, -1, -1)
    down = z[t] + np.arange(1, int(np.ceil(200 - z[t])) + 1)
    tail = np.r_[np.zeros(90), np.arange(201), np.arange(199, -1, -1)]
    for extension, keep in ((up, True), (np.r_[down, np.arange(199, -1, -1)], False)):
        v = np.r_[prefix, extension, tail]
        np.testing.assert_array_equal(v[:t + 1], prefix)
        assert issue(m.Whale(np.arange(len(v)), v), t) == keep


def audit(root, table, panel):
    w, records, original = (paired_inputs if panel == "A" else repeat_inputs)(root, table)
    rows = []
    for r in records:
        whale = w[r["tag"]]
        z, t = whale.z, r["t"] - whale.t0
        pending = (z[t] >= 10) & (z[t - 1] >= 10)
        for j in t[pending]:
            a = np.flatnonzero(z[:j] < 10)[-1] + 1
            assert a > 60 and max(z[a:j + 1]) < 200 and issue(whale, j)
            witness(z, j)
        onset = np.maximum.accumulate(np.where(z < 10, np.arange(len(z)) + 1, 0))
        rows.append(pd.DataFrame(dict(dip=onset[t], panel=panel, tag=r["tag"], partner=r["partner"],
                    t=r["t"], y=r["y"], cue=r["cue"], f=r["f"], g=r.get("g", 0),
                    pending=pending, surface=z[t] < 10,
                    tie=np.isin(t, [a for a, _ in whale.dive]))))
    x = pd.concat(rows, ignore_index=True)
    x["date"] = x.tag.str[:8]
    for date in sorted(x.date.unique()):
        test = x.date == date
        y, f, g, h = (x.loc[~test, k].to_numpy() for k in ["y", "f", "g", "cue"])
        x.loc[test, "e0"] = x.f[test] + m.shift(f, y)
        if panel == "A":
            a, b = m.logistic(np.c_[np.ones(len(y)), h], y, f)
            x.loc[test, "e1"] = x.f[test] + a + x.cue[test] * b
        else:
            x.loc[test, "e1"] = x.g[test] + m.shift(g, y)
    x["p0"], x["p1"] = expit(x.e0), expit(x.e1)
    x["gain"] = m.bits(x.e1, x.y) - m.bits(x.e0, x.y)
    actual = x.gain.sum() / x.y.sum()
    np.testing.assert_allclose(actual, original, atol=1e-12, rtol=0)
    assert abs(actual - dict(A=.1895, B=.0046)[panel]) < .0001
    print(panel, "bits/event", round(actual, 7), "dates with pending", x.date[x.pending].nunique())
    for key, q in [("all", x),
                   ("pending", x[x.pending]), ("surface", x[x.surface]), ("tie", x[x.tie]),
                   ("other", x[~(x.pending | x.surface | x.tie)])]:
        g = q.gain
        print(key, len(q), int(q.y.sum()), int(q.cue.sum()),
              *(round(v, 6) for v in (g.sum(), g[g > 0].sum(), g[g < 0].sum())))
    distinct = x.drop_duplicates(["tag", "t"])
    print("unique ticks/events", len(distinct), int(distinct.y.sum()))
    print("distinct pending runs", len(x[x.pending].drop_duplicates(["tag", "dip"])))
    if x.gain.sum() > 0:
        print("signed share", round(x.gain[x.pending].sum() / x.gain.sum(), 6))
    for d in sorted(x.date.unique()):
        sel = x.date != d
        a, b = x.gain[sel & x.pending].sum(), x.gain[sel].sum()
        print("omit", d, round(a, 5), round(b, 5), round(a / b, 5) if b > 0 else "abstain")
    if panel == "A":  # post hoc concentration checks
        g = x.gain / x.groupby(["tag", "t"]).gain.transform("size")
        print("equal ticks", round(g[x.pending].sum() / g.sum(), 6))
        top = x[x.pending & (x.cue == 1)].date.value_counts().head(2)
        rest = ~x.date.isin(top.index)
        print("two dates", top.to_dict(), "remaining bits pending/all",
              x.gain[rest & x.pending].sum(), x.gain[rest].sum())
    return x


if __name__ == "__main__":
    for name in "AB":
        audit(Path(sys.argv[1]), Path(sys.argv[2]), name)
