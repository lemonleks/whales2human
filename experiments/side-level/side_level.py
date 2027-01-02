"""Separate changes in central and background pressure at low-ratio marks."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import mean
import sys
from typing import NamedTuple

import numpy as np
from scipy.signal import sosfiltfilt


def load_loss(ref):
    path = ref.resolve() / "side-loss" / "side_loss.py"
    digest = sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if digest != "41c82cdbf3bc5a3839f0ca49195143eacc923c729a01c9ddcd0ba90855497f8c":
        raise ValueError("changed #5503 scorer")
    sys.path.insert(0, str(path.parent))
    import side_loss
    return side_loss


def pressure(cut, sos):
    y = sosfiltfilt(sos, cut.astype(float), axis=1)
    rms = np.sqrt(np.mean(y.reshape(3, 160, 50)**2, axis=2))
    left, right = rms[:, :70], rms[:, 90:]
    p = rms[:, 77:83].max(axis=1)
    n = np.array([np.median(side, axis=1) for side in (np.hstack((left, right)), left, right)])
    if not (np.isfinite(p).all() and np.isfinite(n).all() and p.min() > 0 and n.min() > 0):
        raise ValueError("invalid pressure")
    return p, n


def nearest(case, keys, direction):
    b, t = case
    options = []
    for buoy, tick in keys:
        if buoy != b or (tick - 500000) // 2900000 != (t - 500000) // 2900000:
            continue
        if abs(tick - t) < 8000 or (direction == "earlier" and tick > t):
            continue
        if direction == "later" and tick < t:
            continue
        options.append((abs(tick - t), tick))
    return (b, min(options)[1]) if options else None


class Pair(NamedTuple):
    centre: float
    background: float
    original_ok: bool
    centre_ok: bool
    background_ok: bool
    control_ok: bool
    changed: bool
    fixed_diff: float

    @property
    def outcome(self):
        if self.original_ok:
            return "already"
        if self.centre_ok and self.background_ok:
            return "either"
        if self.centre_ok:
            return "centre"
        return "background" if self.background_ok else "neither"


def compare(case, control, flank=0):
    p, q = case[0], control[0]
    n, m = case[1][flank], control[1][flank]
    # The least favourable sensor can change at either substitution.
    ww, wc, cw, cc = [20 * np.log10(x / y) for x, y in product((p, q), (n, m))]
    a = ((cw.min() - ww.min()) + (cc.min() - wc.min())) / 2
    b = ((wc.min() - ww.min()) + (cc.min() - cw.min())) / 2
    if abs(a + b - (cc.min() - ww.min())) > 1e-9:
        raise ArithmeticError("components do not add up")
    j = ww.argmin()
    return Pair(float(a), float(b), bool(np.all(p >= 3*n)), bool(np.all(q >= 3*n)),
                bool(np.all(p >= 3*m)), bool(np.all(q >= 3*m)), bool(j != cc.argmin()),
                float(cw[j] - wc[j]))


def matched(cases, levels, marks, loss):
    sets = {}
    for mode in ("primary", "earlier", "later", "passing", "left", "right"):
        flank = {"left": 1, "right": 2}.get(mode, 0)
        pairs = {}
        for k in cases:
            if mode == "passing":
                other = loss.control(k, marks, False)
            elif flank:
                other = sets["primary"][k][0] if k in sets["primary"] else None
            else:
                other = nearest(k, levels, mode)
            if other is not None:
                pairs[k] = other, compare(levels[k], levels[other], flank)
        sets[mode] = pairs
    return sets


def summarize(name, pairs, total):
    counts = Counter(c for c, _ in pairs.values())
    rows = [r for _, r in pairs.values()]
    categories = Counter(r.outcome for r in rows)
    shared = sum(abs(k[1] - c[1]) < 8000 for k, (c, _) in pairs.items())
    print(name, total, len(rows), total - len(rows), len(counts), max(counts.values(), default=0),
          shared, sum(not r.control_ok for r in rows), sum(r.changed for r in rows),
          *(categories[label] for label in ("already", "centre", "background", "either", "neither")))
    if not rows:
        return None
    a = mean(r.centre for r in rows)
    b = mean(r.background for r in rows)
    fixed = mean(r.fixed_diff for r in rows)
    print("dB", name, f"{a:.6f} {b:.6f} {a+b:.6f} {a-b:.6f} {fixed:.6f}")
    return a - b


def decision(outcomes, differences):
    if any(v is None for v in differences):
        return "unresolved"
    if outcomes["centre"] > 6 and min(differences) > 0:
        return "centre"
    if outcomes["background"] > 6 and max(differences) < 0:
        return "background"
    return "unresolved"


def report(marks, levels, uses, exposed, disjoint, loss):
    cases = [k for k, m in marks.items() if "L" in m.flags]
    n_pass = sum(not m.flags for m in marks.values())
    extra = sum(marks[k].flags != "L" for k in cases)
    if (len(marks), n_pass, len(cases), extra, len(exposed)) != (759, 741, 12, 10, 6):
        raise ValueError("changed #5503 counts")
    print("marks passed L L_with_other uses max_reuse",
          len(marks), n_pass, len(cases), extra, sum(uses[k] for k in cases), max(uses[k] for k in cases))
    print("marks_with_boundary_winner", sum(m.edge for m in marks.values()))
    sets = matched(cases, levels, marks, loss)
    pairs = sets["primary"]
    print("sample cases pairs missing controls max_reuse overlap control_low changed_sensor",
          "already centre_only background_only either neither")
    print("dB sample centre background total difference fixed_difference")
    diffs = {mode: summarize(mode, sub, len(cases)) for mode, sub in sets.items()}
    checks = [diffs[k] for k in ("primary", "left", "right")]
    for name, keys in (("in_conflict", exposed), ("other", set(cases) - exposed)):
        print("appearances", name, sum(uses[k] for k in keys))
        summarize(name, {k: pairs[k] for k in cases if k in keys and k in pairs}, len(keys))
    # Restrict the cases only. Keep the full roster as the comparison pool.
    subset = [k for k in cases if k in disjoint]
    summarize("disjoint", {k: pairs[k] for k in subset if k in pairs}, len(subset))
    # Descriptive overlap check added after seeing the subgroup contrasts.
    print("strata in_conflict other shared")
    for field, project in (("buoy", lambda k: k[0]), ("block", lambda k: k[1]),
                           ("buoy_block", lambda k: k)):
        left, right = ({project(loss.stratum(k)) for k in keys}
                       for keys in (exposed, set(cases) - exposed))
        print(field, len(left), len(right), len(left & right))
    for j, unit in enumerate(("buoy", "block")):
        for value in sorted({loss.stratum(k)[j] for k in cases}):
            subset = [k for k in cases if loss.stratum(k)[j] != value]
            rest = {k: pairs[k] for k in subset if k in pairs}
            checks.append(summarize(f"omit_{unit}_{value}", rest, len(subset)))
    outcomes = Counter(r.outcome for _, r in pairs.values())
    print("Dominant component", decision(outcomes, checks))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="original S87M WAV and CSVs")
    parser.add_argument("experiments", type=Path, help="pinned #5493, #5498, #5502 and #5503 files")
    parser.add_argument("track", type=Path, help="decoded tracks from #5498")
    parser.add_argument("cache", type=Path, help="new or verified external f32 file")
    parser.add_argument("--local", type=Path, help="read S09 HDF5 instead of HTTP ranges")
    args = parser.parse_args()
    loss = load_loss(args.experiments)
    prior = loss.load_prior(args.experiments)
    windows = prior.windows
    events, labels, kept = windows.panel(args.directory, args.experiments, args.track)
    keys = windows.roster(events)
    cuts = windows.frames(keys, args.cache, args.local)
    marks, levels = {}, {}
    for k, cut in zip(keys, cuts, strict=True):
        m = loss.diagnose(cut, prior)
        if m.flags == "V" or bool(m.flags) != (prior.measure(cut) is None):
            raise ValueError("invalid mark or changed gate")
        marks[k] = m
        p, n = levels[k] = pressure(cut, prior.SOS)
        if bool(np.any(p < 3*n[0])) != ("L" in m.flags):
            raise ValueError("changed level decision")
    uses = Counter()
    exposed = set()
    for event, label in zip(events, labels, strict=True):
        for buoy, ticks in zip(windows.BUOYS, event, strict=True):
            for t in ticks:
                k = (buoy, t)
                uses[k] += 1
                if label == "excluded" and "L" in marks[k].flags:
                    exposed.add(k)
    disjoint = {(b, t) for i in kept for b, ticks in zip(windows.BUOYS, events[i], strict=True)
                for t in ticks}
    if len(kept) != 39 or len(disjoint) != 39 * 16:
        raise ValueError("changed disjoint histories")
    report(marks, levels, uses, exposed, disjoint, loss)
