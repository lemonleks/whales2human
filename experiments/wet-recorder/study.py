"""Fixed-odds audit and paired, past-only opportunities. Only summaries leave memory."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat
from scipy.optimize import brentq
from scipy.special import expit

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
PARENT = EXP / "next-move"
CLOCK = {"119a": 0, "119b": 1870.17, "061b": 0, "061c": 3833.84,
         "078a": 0, "078b": 1224.22, "078c": 2466.84, "090a": 0,
         "090b": 1449.72, "091a": 0, "091b": 2011.47, "133a": 0, "133b": 109.28}
CELLS = ["date", "deep_a"]


def verify(root, manifest):
    names = []
    for line in manifest.read_text().splitlines():
        want, name = line.split()
        with (root / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != want:
                raise ValueError("input differs: " + name)
        names.append(name)
    return names


def calibrated(x, keys=()):
    """Only change the level, retaining every within-cell odds ratio."""
    p = pd.Series(index=x.index, dtype=float)
    for _, cell in (x.groupby(list(keys)) if keys else [(None, x)]):
        y = int(cell.event.sum())
        if y in (0, len(cell)):
            p.loc[cell.index] = y / len(cell)
        else:
            e = cell.eta.to_numpy()
            b = brentq(lambda a: expit(e + a).sum() - y, -100, 100, xtol=1e-14)
            p.loc[cell.index] = expit(e + b)
        assert abs(p.loc[cell.index].sum() - y) < 1e-9
    return p


def historical(root):
    # Pinned T-1577 functions, using only the pressure and list paths.
    sys.path.insert(0, str(PARENT))
    import gap  # applies the published last-observation repair
    import hearing
    import whose
    import next_move as m

    tags = m.dominica(root / "S06")
    model = json.loads((PARENT / "model.json").read_text())
    table = m.table(tags, model, "leave")
    calls = whose.listed(root / "retag.csv", tags)
    rows = []
    for r in table:
        b, a = r["pair"]
        z, t = r["c"], r["t"]
        if not len(calls[a]):
            continue
        ok = hearing.wet(z, t) >= 50
        t = t[ok]
        when, role = calls[a].T
        j = t - tags[b].t0
        last = np.maximum.accumulate(np.where(tags[b].z >= 10, np.arange(len(tags[b].z)), -10000))
        rows.append(pd.DataFrame(dict(
            date=b[:8], b=b, a=a, t=t, period=r["n"][ok], event=r["y"][ok].astype(int),
            eta=r["off"][ok] + m.add(m.states(z, t), model["leave"]["companion"]),
            recent=whose.within(when, t, 60).astype(bool),
            focal=whose.within(when[role == 1], t, 60).astype(bool),
            older=whose.within(when, t - 300, 60).astype(bool),
            history=t-360 >= z.t0, deep_a=hearing.wet(z, t, 60, 50.) > 0,
            phase=np.digitize(j-last[j], [1, 60, 180, 420]),
            pending=(tags[b].z[j] >= 10) & (tags[b].z[j-1] >= 10))))
    out = pd.concat(rows, ignore_index=True)
    out["parent"] = expit(out.eta + m.shift(out.eta.to_numpy(), out.event.to_numpy()))
    return out


def describe(x):
    h = x.recent
    return (len(x), int(x.event.sum()), int(h.sum()), int(x.event[h].sum()))


def audit(x):
    old = x.parent[x.recent].to_numpy()
    sim = np.random.default_rng(5).random((1999, len(old))) < old
    tail = (1 + (~sim.any(axis=1)).sum()) / 2000
    assert (describe(x)[1], describe(x)[3], round(old.sum(), 1), f"{tail:.3f}") == (31, 0, 4., "0.019")
    np.testing.assert_allclose(x.parent, calibrated(x), atol=1e-10, rtol=0)
    print("HISTORICAL   pair ticks / events / cued ticks / cued events")
    print("T-1577", *describe(x), f"expected {old.sum():.6f} simulated {tail:.4f}",
          f"independent-row P(0) {np.prod(1-old):.6f}")
    print("distinct B ticks/events", len(x.drop_duplicates(["b","t"])),
          len(x[x.event == 1].drop_duplicates(["b","t"])))
    p = calibrated(x, CELLS)
    for name, keys in [("pooled", []), ("date", ["date"]), ("A depth", ["deep_a"]),
                       ("date + A depth", CELLS), ("plus B recency", CELLS + ["phase"])]:
        z = calibrated(x, keys)
        print(name, f"expected {z[x.recent].sum():.6f}")
    for name, y in [("A stayed <50", x[~x.deep_a]), ("A reached 50", x[x.deep_a]),
                    ("pending B", x[x.pending]), ("not pending", x[~x.pending])]:
        print(name, *describe(y), f"pooled {y.parent[y.recent].sum():.6f}",
              f"conditioned {p[y.index][y.recent].sum():.6f}")
    for name, cue in [("any", x.recent), ("focal A", x.focal), ("earlier", x.older)]:
        print(name, "ticks events pooled conditioned", int(cue.sum()), int(x.event[cue].sum()),
              f"{x.parent[cue].sum():.6f} {p[cue].sum():.6f}")
    print("earlier full history", int(x.history.sum()))
    print("date ticks events cued hits pooled conditioned | refit without date: pooled conditioned reduction%")
    for day, r in x.groupby("date"):
        y = x[x.date != day]
        a, b = [calibrated(y, k)[y.recent].sum() for k in [[], CELLS]]
        print(day, *describe(r), f"{r.parent[r.recent].sum():.6f} {p[r.index][r.recent].sum():.6f}",
              f"| {a:.6f} {b:.6f} {100*(1-b/a):.3f}")
    used, mass = 0, 0.
    for _, g in x.groupby(["b", "a", "period", "deep_a"]):
        if g.event.sum():
            assert g.event.sum() == 1
            used += int(g.recent.nunique() == 2)
            mass += np.exp(g.eta[g.recent]).sum() / np.exp(g.eta).sum()
    print("event cells with both cue states", used, f"one event per cell expected {mass:.6f}")
    reduction = 1 - p[x.recent].sum() / old.sum()
    print(f"primary reduction {reduction*100:.3f}% majority {reduction >= .5}")


def bounds(tag):
    cuts = pd.read_csv(EXP / "behaviour-labels/deployments.csv", index_col="tag")
    first, stop = map(int, cuts.loc[tag, ["on_whale_s", "off_whale_s"]])
    if tag == "sw15_078c":
        stop = min(stop, 16346)
    edges = [first] + ([6433] if tag == "sw15_091a" else []) + [stop]
    return list(zip(edges, edges[1:]))


def offset(tag, start):
    return CLOCK[tag[-4:]] + (11.23 if tag == "sw15_091a" and start >= 6433 else 0)


def exclusions(x):
    keep = np.ones(len(x), bool)
    for field in ["a", "b"]:
        for tag, r in x.groupby(field):
            same = np.zeros(len(r), bool)
            for lo, hi in bounds(tag):
                shift = round(offset(tag, lo))
                same |= (r.t.to_numpy()-60 >= lo+shift) & (r.t.to_numpy() < hi+shift)
            keep[r.index] &= same
    for label, r in [("both attached", x[keep]), ("no 078/091", x[~x.date.isin(["sw15_078", "sw15_091"])])]:
        e, f = (calibrated(r, keys)[r.recent].sum() for keys in [[], CELLS])
        print(label, *describe(r), f"pooled {e:.6f} conditioned {f:.6f}")


def has(ends, cutoff):
    """An end in the open-left, closed-right minute preceding cutoff."""
    return ends.searchsorted(cutoff, "right") > ends.searchsorted(cutoff-60, "right")


def segments(root, paths):
    calls = pd.read_csv(root / "retag.csv", usecols=["Tag", "TsTo", "Duration", "Focal"])
    for path in sorted(p for p in paths if p.endswith(".mat")):
        tag = Path(path).name[:9]
        if tag == "sw15_061c":
            continue
        m = loadmat(root / path, variable_names=["fs", "p"])
        fs, p = float(m["fs"].item()), m["p"].ravel()
        z = p[np.rint(np.arange(int((len(p)-1)/fs))*fs).astype(int)].astype(float)
        c = calls[calls.Tag == "sw"+tag[-4:]]
        for lo, hi in bounds(tag):
            v = z[lo:hi]
            end = c.TsTo - lo + c.Duration
            inside = (end >= 0) & (end < len(v))
            yield tag, lo, v, np.sort(end[inside]), np.sort(end[inside & (c.Focal == 1)])


def ticks(segments):
    sys.path.insert(0, str(EXP / "dive-risk"))
    import risk
    frames = []
    for b, lo, z, ends, _ in segments:
        t = np.array([k[0] for k in risk.issue(z) if k[0] < len(z)], dtype=int)
        if len(t):
            h, d = risk.targets(z, t)
            frames.append(pd.DataFrame(dict(b=b, t=t+lo, lo=lo, local=has(ends, t-1),
                                             crossing=h, event=d, down=z[t-1]-z[t-6] > 1.5)))
    return pd.concat(frames, ignore_index=True)


def faults(tag, last, bad):
    overlaps = np.zeros(len(last), bool)
    for row in bad[bad.tag == tag].itertuples():
        overlaps |= (last >= row.start_s) & (last - 59 <= row.end_s)
    return overlaps


def pairs(issued, segments, delta=0):
    bad = pd.read_csv(EXP / "pressure-faults/faults.csv")
    frames = []
    for (b, start), x in issued.groupby(["b", "lo"]):
        if b[-4:] not in CLOCK:
            continue
        for a, lo, z, ends, focal in segments:
            if a == b or a[:8] != b[:8] or a[-4:] not in CLOCK:
                continue
            last = (x.t.to_numpy() - 1 + offset(b, start)) - (lo + offset(a, lo) + delta)
            ok = (last >= 60) & (last < len(z))
            u = last[ok]
            v = x[ok].copy()
            idx = np.floor(u).astype(int)
            wet = np.r_[0, np.cumsum(z >= 2)]
            v["wet"] = wet[idx+1] - wet[idx-59] >= 50
            v["a"] = a
            v["recent"] = has(ends, u)
            v["focal"] = has(focal, u)
            v["older"] = has(ends, u-300)
            v["history"] = u >= 360
            v["fault"] = (faults(a, u+lo, bad) | faults(a, idx+lo, bad)
                          | faults(b, v.t.to_numpy()-1, bad))
            frames.append(v)
    return pd.concat(frames, ignore_index=True)


def summary(label, r, flag="recent"):
    only = r[r[flag] & ~r.local]
    print(label, len(r), int(r.event.sum()), int(r.local.sum()), int(r[flag].sum()),
          len(only), int(only.down.sum()), int((only.crossing-only.event).sum()), int(only.event.sum()))


def coverage(t, seg):
    scored = t.dropna(subset=["event"])
    m = scored[scored.local]
    counts = [len(t), len(scored), int(scored.event.sum()), len(m),
              int(m.crossing.sum()), int(m.event.sum())]
    print("FORWARD issued scored deep local local-cross local-deep", *counts)
    assert counts == [8334, 8269, 100, 259, 9, 0]
    print("paired clocks, common prior minute / wet A / with B follow-up")
    both = pairs(t, seg)
    wet = both[both.wet]
    x = wet.dropna(subset=["event"])
    print(len(both), len(wet), len(x), "unique scored B ticks / deep before and after wet screen")
    for k in [both.dropna(subset=["event"]), x]:
        u = k.drop_duplicates(["b", "t"])
        print(len(u), int(u.event.sum()))
    print("rows deep local A A-only A-only-descending A-only-shallow-cross A-only-deep")
    summary("before-wet", both.dropna(subset=["event"]))
    summary("wet", x)
    summary("A-focal", x, "focal")
    summary("earlier", x, "older")
    summary("earlier-complete", x[x.history], "older")
    summary("no-fault", x[~x.fault])
    for day in sorted({b[:8] for b in x.b}):
        summary(day, x[x.b.str[:8] == day])
    for delta in [-3, 3]:
        moved = pairs(scored, seg, delta)
        summary(f"offset{delta:+d}", moved[moved.wet])
    return x


def run(root):
    verify(EXP.parent, HERE / "repo.sha256")
    paths = verify(root, HERE / "inputs.sha256")
    x = historical(root)
    audit(x)
    exclusions(x)
    seg = list(segments(root, paths))
    f = coverage(ticks(seg), seg)
    return x, f


if __name__ == "__main__":
    run(Path(sys.argv[1]))
