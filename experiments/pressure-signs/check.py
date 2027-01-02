"""Diagnose T-2032's sign changes in T-732 and T-760 without editing the input."""
import csv
from fractions import Fraction
from hashlib import sha256
from math import ceil
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.special import logsumexp

BASE = Path(__file__).resolve().parents[1]


def pin(name, digest):
    path = BASE/name
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected version of {name}")
    return path


def load(name, digest):
    return runpy.run_path(str(pin(name, digest)))


D = load("depthreach.py", "a247c183fa16778461dfc5a94245925518c644d35666b0de60f8040d5c5da44b")
H = load("hydrotime.py", "b9aba8bd64d5a3f7cad245108e1b436a4bbca870c40ba89c19f22bf8af6f957b")
FAULTS = pin("pressure-faults/faults.csv", "2d242b05a197c5f1ded51ba5e954e2a51449c26ae0b501f3f56786501e67a9f2")
DEV, LATE = D["DEV"], D["LATER"]
assert (DEV, LATE) == (H["DEV"], H["LATER"])


def fix(p, fs, faults, pad):
    bad = np.zeros(len(p), dtype=bool)
    extra = round(fs) if pad else 0
    for a, b in faults:
        start, stop = round(a*fs)-extra, round(b*fs)+extra
        bad[max(0, start):stop+1] = True
    out = p.copy()
    out[bad] = np.interp(np.flatnonzero(bad), np.flatnonzero(~bad), p[~bad])
    return out, bad


class Date:
    def __init__(self, root, tag, calls):
        self.tag, self.calls = tag, calls
        self.fs, self.pitch, self.p = D["motion"](root, tag)
        fs, self.sensor = H["motion"](root, tag)
        assert fs == self.fs and np.array_equal(self.p, self.sensor[:, 0])
        self.starts = self.depth(self.p)
        self.races = H["races"](calls, (fs, self.sensor))[0]
        self.waits = waits = H["intervals"](calls)[0]
        # In each race test all remaining waits at the first wait's duration.
        self.ticks = {w.line:np.array([[ceil(fs*(other.start+w.length-lag))-1
                       for lag in (4, 2, 0)] for other in waits[i:]])
                       for i, w in enumerate(waits)}
        assert all(len(self.ticks[line]) == len(x) for line, x in self.races)

    def depth(self, p):
        return D["cases"](self.tag, self.calls, (self.fs, self.pitch, p), "main")[0]

    def repair(self, faults, pad, verify=False):
        p, bad = fix(self.p, self.fs, faults, pad)
        starts = self.depth(p) if faults else self.starts
        assert [s.line for s in starts] == [s.line for s in self.starts]
        nh, ny = (sum(getattr(a, k) != getattr(b, k)
                      for a, b in zip(starts, self.starts)) for k in ("history", "y"))
        nc = nr = 0
        blocks = []
        for line, x in self.races:
            z = x[:, :13].copy()
            a, b, c = p[self.ticks[line]].T
            z[:, 4], z[:, 6] = c, abs(a-b)/2
            z[:, 9] = (abs(a-b)-abs(b-c))/2
            change = (z != x[:, :13]).any(axis=1)
            nc += int(change.sum())
            nr += int(change.any())
            blocks.append((line, z))
        if verify and faults:
            data = self.sensor.copy()
            data[:, 0] = p
            rebuilt = H["races"](self.calls, (self.fs, data))[0]
            for (line, x), (i, y) in zip(blocks, rebuilt, strict=True):
                assert line == i and np.array_equal(x, y[:, :13])
        return starts, blocks, bad, (nh, ny, nc, nr)

    def exclude(self, raw, repaired):
        starts, blocks, bad, _ = repaired
        fs = self.fs
        keep = [j for j, e in enumerate(starts)
                if not bad[ceil(fs*(e.time-13)):ceil(fs*(e.time+8))].any()]
        safe = [j for j, (i, _) in enumerate(blocks) if not bad[self.ticks[i]].any()]
        assert all(starts[j] == raw[0][j] for j in keep)
        assert all(np.array_equal(blocks[j][1], raw[1][j][1]) for j in safe)
        return [starts[j] for j in keep], [blocks[j] for j in safe]


def standardized(x, y):
    sd = x.std(axis=0)
    sd[sd < 1e-12] = 1
    return (x-x.mean(axis=0))/sd, (y-x.mean(axis=0))/sd


def ridge(training, test, cue, slopes=False):
    # Augment the design rather than solving the normal equations.
    def make(start):
        return start.history+([start.cue] if cue else [])
    cases = sum(training, [])
    x, z = standardized(np.array(list(map(make, cases))), np.array(list(map(make, test))))
    y = np.array([c.y for c in cases])
    lhs = np.vstack([x, np.sqrt(10)*np.eye(x.shape[1])])
    rhs = np.r_[y-y.mean(), np.zeros(x.shape[1])]
    weights = np.linalg.lstsq(lhs, rhs, rcond=None)[0]
    return weights if slopes else y.mean()+z@weights


def logit(train, test, omit, slopes=False):
    # Conditional likelihood with an exact Hessian, ridge penalty 5 ||w||^2.
    ix = [j for j in range(13) if j != omit]
    x, z = standardized(np.vstack(train)[:, ix], np.vstack(test)[:, ix])
    group = np.repeat(np.arange(len(train)), list(map(len, train)))
    start = np.flatnonzero(np.r_[True, np.diff(group) != 0])
    w = np.zeros(len(ix))
    for _ in range(40):
        score = x@w
        u = np.exp(score-np.maximum.reduceat(score, start)[group])
        prob = u/np.add.reduceat(u, start)[group]
        p = x*prob[:, None]
        mu = np.add.reduceat(p, start, axis=0)
        g = (mu-x[start]).sum(axis=0)+10*w
        if np.linalg.norm(g) < 1e-8:
            break
        w -= np.linalg.solve(x.T@p-mu.T@mu+10*np.eye(len(ix)), g)
    else:
        raise ArithmeticError("Newton iteration failed")
    if slopes:
        return w
    return np.array([logsumexp(b)-b[0] for b in
                     np.split(z@w, np.cumsum(list(map(len, test)))[:-1])])


def losses(panel, tag, verify):
    train = [panel[k] for k in DEV if k != tag]
    starts, races = panel[tag][:2]
    daily = [day[0] for day in train]
    a = [x for day in train for _, x in day[1]]
    b = [x for _, x in races]
    output = []
    for flag in [False, True]:
        pred = ridge(daily, starts, flag)
        if verify:
            other = D["predict"](daily, starts, 0 if flag else None)[0]
            assert np.max(abs(pred-other)) < 1e-8
        output.append(np.mean((pred-np.array([s.y for s in starts]))**2))
    for omit in [9, None]:
        loss = logit(a, b, omit)
        if verify:
            other = H["conditional"](H["stack"](a), H["stack"](b), omit=0 if omit else None)[0]
            assert np.max(abs(loss-other)) < 1e-4
        output.append(loss.mean())
    return output


def report_dates(panel):
    print("Date, gains T-732 H1, slopes T-732 H1")
    for tag in DEV+LATE:
        rows = [panel[k] for k in DEV if k != tag]
        train = [day[0] for day in rows]
        a = [x for day in rows for _, x in day[1]]
        b = [x for _, x in panel[tag][1]]
        depth = ridge(train, panel[tag][0], True, slopes=True)[-1]
        brake = logit(a, b, None, slopes=True)[9]
        x, y, u, v = losses(panel, tag, False)
        print(tag, fmt([100*(1-y/x), u-v, depth, brake]))


def summarize(panel, verify=False):
    row = []
    for tags in (DEV, LATE):
        x, y, a, b = np.mean([losses(panel, t, verify) for t in tags], axis=0)
        row.extend([100*(1-y/x), a-b])
    return np.array(row)


def fmt(scores):
    return " ".join(f"{v:+.6f}" for v in scores)


def main(path, root):
    calls = D["read"](path)
    dates = {t:Date(root, t, calls[t]) for t in DEV+LATE}
    with FAULTS.open() as f:
        faults = [(r["tag"][-4:], Fraction(r["start_s"]), Fraction(r["end_s"]))
                  for r in csv.DictReader(f) if r["tag"][-4:] in dates]
    assert len(faults) == 13

    def apply(items, pad=True, check=False):
        return {t:d.repair([(a, b) for k, a, b in items if k == t], pad, check)
                for t, d in dates.items()}

    raw, full = apply([]), apply(faults, check=True)
    result = summarize(raw, True)
    assert not any(any(x[-1]) for x in raw.values())
    print("Development T-732 (%) and H1 (nats), later T-732 (%) and H1 (nats)")
    print("raw", fmt(result))
    report_dates(raw)
    print("all", fmt(summarize(full, True)))
    report_dates(full)
    print("no padding", fmt(summarize(apply(faults, False))))
    print("Fault onset, changed histories, targets, candidate vectors, races, gains")
    for item in faults:
        t, a, b = item
        patched = {**raw, t:dates[t].repair([(a, b)], True)}
        count = patched[t][-1]
        print(t, float(a), *count, fmt(summarize(patched) if any(count) else result))
        if any(count):
            without = {**full, t:dates[t].repair([(i, j) for k, i, j in faults
                                                  if k == t and (i, j) != (a, b)], True)}
            print("all except", t, float(a), fmt(summarize(without)))
    safe = {t:d.exclude(raw[t], full[t]) for t, d in dates.items()}
    print("Retained T-732, T-760 after excluding touched windows")
    for t in safe:
        print(t, len(safe[t][0]), len(safe[t][1]))
    print("exclusion", fmt(summarize(safe, True)))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
