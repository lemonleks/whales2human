"""T-5205 ten-second coverage audit. Python 3.11+, standard library."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from hashlib import sha256
from itertools import pairwise, permutations
from math import ceil, fsum, log, sqrt
from pathlib import Path
from statistics import median
import csv
import gzip
import runpy

MANIFEST = "1365552818711eca361a6ebfe38321957481c797723be8ee7cb36a0fa6c1952b"
GUARDS = "e05281a002ea292e25598a212b6bad4fd7986aebc6b4f9c1234be67125cea3c3"
GOAL = .044


def checked(path, digest):
    if sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != digest:
        raise ValueError(f"Unexpected {path.name}")


def load(root):
    parent = root / "experiments/pacific-pace-follow"
    manifest = parent / "inputs.sha256"
    checked(manifest, MANIFEST)
    paths = []
    for line in manifest.read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            pin, name = line.split()
            path = root / name
            if sha256(path.read_bytes()).hexdigest() != pin:
                raise ValueError(f"Unexpected input {name}")
            paths.append(path)
    if len(set(paths)) != 31:
        raise ValueError("Incomplete manifest")
    # Reuse the published separation guards, without running the parent study.
    checked(parent / "check.py", GUARDS)
    guards = runpy.run_path(str(parent / "check.py"))
    raw = defaultdict(list)
    labels = Counter()
    for path in paths:
        place = path.name.split("-")[1]
        with gzip.open(path, "rt", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                labels[row["what"]] += 1
                if row["what"] == "kept":
                    key = place, row["stretch"], int(row["track"])
                    raw[key].append((round(float(row["second"]) * 1000), float(row["bearing"])))
    print("Input rows by label", dict(sorted(labels.items())), "kept tracks", len(raw))
    return raw, guards


def bins(ms):
    marks = [[] for _ in range(60)]
    for t in ms:
        if 0 <= t < 600000:
            marks[t // 10000].append(t)
    for times in marks:
        d = [(v-u)*.001 for u, v in pairwise(times) if 300 <= v-u <= 2000]
        m = median(d) if d else 0
        reg = [a for a in d if .75*m <= a <= 1.25*m]
        yield len(times), reg, log(median(reg)) if reg else None


@dataclass
class Target:
    key: tuple                       # place, stretch, B, b
    run: str                         # first day in the merged run
    prior: float                     # B's last observed step
    base: float                      # B's last observed log pace
    clicks: int
    reg: list
    p: float | None
    later: float | None              # reliable next pace
    x: dict                          # companion -> step

    @property
    def n(self):
        return len(self.reg)

    def flank(self):
        if self.key[3] == 59:
            return "end"
        if self.later is None:
            return "weak"
        return "too_far" if abs(self.later-self.base) > .60 else "bridge"


def targets(raw, g):
    runs = {}
    prev = -1
    for d in sorted({st[:8] for _, st, _ in raw}):
        day = date.fromisoformat(d).toordinal()
        if day > prev + 1:
            first = d
        runs[d], prev = first, day
    print("All dates", len(runs), "runs", len(set(runs.values())))
    stretches = defaultdict(dict)
    for (pl, st, tr), values in sorted(raw.items()):
        v = sorted(values, key=lambda z: z[0])
        t, a = zip(*(z for i, z in enumerate(v) if i == 0 or z[0]-v[i-1][0] > 120))
        stretches[pl, st][tr] = dict(ms=t, az=a, bins=list(bins(t)))
    excluded = Counter(dict(history=0, step=0, bearing=0, shared=0, echo=0))
    possible = 0
    for (pl, st), tracks in stretches.items():
        echo = g["make_prefix_echo_checker"](tracks)
        for b in range(2, 60):
            t = b*10
            history, enough = {}, 0
            for j, tr in tracks.items():
                (_, r0, p0), (_, r1, p1) = tr["bins"][b-2:b]
                if min(len(r0), len(r1)) < 5:
                    continue
                enough += 1
                if abs(p1-p0) <= .30:
                    az = g["causal_az"](tr["ms"], tr["az"], t-20, t)
                    history[j] = p1-p0, p1, az
            possible += len(tracks)*(len(tracks)-1)
            excluded["history"] += len(tracks)*(len(tracks)-1)-enough*(enough-1)
            excluded["step"] += enough*(enough-1)-len(history)*(len(history)-1)
            elig = defaultdict(dict)
            for a, j in permutations(history, 2):
                if abs(g["turn"](history[a][2]-history[j][2])) < 15:
                    excluded["bearing"] += 1
                elif g["shared_click"](tracks[a]["ms"], tracks[j]["ms"], t-20, t):
                    excluded["shared"] += 1
                elif echo(a, j, t):
                    excluded["echo"] += 1
                else:
                    elig[j][a] = history[a][0]
            for j, x in elig.items():
                series = tracks[j]["bins"]
                later = series[b+1][2] if b < 59 and len(series[b+1][1]) >= 5 else None
                yield Target((pl, st, j, b), runs[st[:8]], *history[j][:2], *series[b], later, x)
    print("Ordered track-pair cutoffs", possible, "rejected in sequence", dict(excluded))


def rotations(ts):
    times = defaultdict(list)
    for i in ts:
        for a in i.x:
            times[i.key[:3], a].append(i)
    out = defaultdict(dict)
    for (_, a), seq in times.items():
        if len(seq) >= 6:
            for j, i in enumerate(seq):
                k = seq[(j + len(seq)//2) % len(seq)]
                assert abs(k.key[3]-i.key[3]) >= 3
                out[i.key][a] = k.x[a]
    return out


def clip(y):
    return max(-.30, min(y, .30))


def bracket(d):
    return max(-.30, d-.30, min(0, d)), d/2, min(.30, d+.30, max(0, d))


def interval(i, stage):
    if stage == "replay":
        if i.n >= 5 and abs(i.p-i.base) <= .30:
            return (i.p-i.base,)*3
    elif i.n >= (5 if stage in ("large", "bridge5") else 3):
        return (clip(i.p-i.base),)*3
    elif stage in ("bridge", "bridge5") and i.flank() == "bridge":
        return bracket(i.later-i.base)
    elif stage == "all":
        return max(-.30, log(.30)-i.base), 0., min(.30, log(2.)-i.base)
    return None


def coefficients(ts, g, rotated=None, shift=False):
    """Weighted residual of x on B history, then sum weights within target."""
    h = [(1., i.prior, i.base) for i in ts]
    values = []
    for i in ts:
        k = rotated[i.key] if rotated is not None else i.x
        values.append([(k if shift else i.x)[a] for a in k])
    gram = [[fsum(a*b for a, b in zip(u, v)) for u in zip(*h)] for v in zip(*h)]
    means = [fsum(v)/len(v) for v in values]
    rhs = [fsum(a*b for a, b in zip(u, means)) for u in zip(*h)]
    gamma = g["solve_linear"](gram, rhs)
    fitted = [sum(a*b for a, b in zip(row, gamma)) for row in h]
    denom = fsum(fsum((a-p)**2 for a in v)/len(v) for v, p in zip(values, fitted))
    if denom <= 1e-15:
        raise ArithmeticError("No independent predictor variation")
    return [(m-p)/denom for m, p in zip(means, fitted)]


def limits(c, triples):
    """Minimum, reference, maximum. Each coefficient already represents one target."""
    return tuple(fsum(a*(r if k == 0 else h if a*k > 0 else l)
                      for a, (l, r, h) in zip(c, triples)) for k in (-1, 0, 1))


def cost(c, triples):
    lo, ref, hi = limits(c, triples)
    if ref >= GOAL:
        return "0", "0.000000"
    if hi < GOAL:
        return "impossible", "-"
    gaps = [(abs(a), h-r if a > 0 else r-l) for a, (l, r, h) in zip(c, triples) if l < h]
    gains = sorted((a*v for a, v in gaps), reverse=True)
    count = next(j for j in range(1, len(gains)+1) if ref+fsum(gains[:j]) >= GOAL-1e-13)
    left, right = 0., max(v/a for a, v in gaps if a)
    for _ in range(120):
        mid = (left+right)/2
        if ref+fsum(a*min(mid*a, v) for a, v in gaps) < GOAL:
            left = mid
        else:
            right = mid
    rms = sqrt(fsum(min(right*a, v)**2 for a, v in gaps) / len(gaps))
    return str(count), f"{rms:.6f}"


def flow(ts):
    print("Regular intervals / targets / pairs")
    classes = defaultdict(list)
    for i in ts:
        if i.n >= 5:
            label = "5+ replay" if interval(i, "replay") else "5+ large"
        elif i.n == 0:
            label = "0 some clicks" if i.clicks else "0 no clicks"
        else:
            label = str(i.n)
        classes[label].append(i)
    for label, group in sorted(classes.items()):
        print(label, len(group), sum(len(i.x) for i in group))
    for threshold in (3, 5):
        for category in ("end", "weak", "too_far", "bridge"):
            group = [i for i in ts if i.n < threshold and i.flank() == category]
            print("n <", threshold, category, len(group), sum(len(i.x) for i in group))
    print("n 3,4 clipped targets", sum(3 <= i.n < 5 and abs(i.p-i.base) > .3 for i in ts))
    seen = classes["5+ replay"]
    for label, cut in [("first", slice(3)), ("last", slice(-3, None))]:
        errors = sorted(abs(clip(log(median(i.reg[cut]))-i.base)-(i.p-i.base)) for i in seen)
        print(label, "three abs error median/p90", f"{median(errors):.6f}",
              f"{errors[ceil(.90*len(errors))-1]:.6f}")
    failed = tested = 0
    misses = []
    for i in seen:
        if i.flank() == "bridge":
            tested += 1
            lo, _, hi = bracket(i.later-i.base)
            if not lo-1e-12 <= i.p-i.base <= hi+1e-12:
                failed += 1
                misses.append((max(lo-(i.p-i.base), i.p-i.base-hi), i.key, lo, hi, i.p-i.base))
    print("Replay targets outside bracket / tested", failed, tested)
    if misses:
        _, key, lo, hi, y = max(misses)
        print("Largest masked miss place/stretch/B/b", *key, "low/high/actual", numbers([lo, hi, y]))


def numbers(vals):
    return " ".join(f"{v:+.8f}" for v in vals)


def sample(ts, stage):
    return [i for i in ts if interval(i, stage) is not None]


def summarize(ts, g, stage, rotated):
    kept = sample(ts, stage)
    triples = [interval(i, stage) for i in kept]
    c = coefficients(kept, g)
    lim = limits(c, triples)
    groups = sorted({i.run for i in kept})
    nvar = sum(l < h for l, _, h in triples)
    print(stage, "pairs/targets/runs/variable", sum(len(i.x) for i in kept), len(kept),
          len(groups), nvar, "limits", numbers(lim), "cost n/rms", *cost(c, triples))
    if stage == "bridge":
        print("Run starts / targets / variable / omit low ref high")
    leave = []
    valid = len(groups) > 1 and nvar > 0
    for run in groups:
        others = [i for i in kept if i.run != run]
        ys = [interval(i, stage) for i in others]
        left = sum(l < h for l, _, h in ys)
        valid &= left > 0
        row = limits(coefficients(others, g), ys)
        leave.append(row)
        if stage == "bridge":
            print(run, len(kept)-len(others), nvar-left, numbers(row))
    print("Omit one run: minima", numbers(map(min, zip(*leave))),
          "maxima", numbers(map(max, zip(*leave))))
    if stage == "bridge":
        tests = [vals[2] >= GOAL for vals in [lim]+leave]
        result = ("abstain" if not valid else "possible" if all(tests) else
                  "depends on run" if any(tests) else "insufficient")
        print("Decision at", GOAL, result)
        for name, filt in [("bridge", lambda i: i.n < 3), ("short", lambda i: 3 <= i.n < 5)]:
            cases = [(i, a, z) for i, a, z in zip(kept, c, triples) if filt(i)]
            if cases:
                i, a, z = max(cases, key=lambda v: abs(v[1])*(v[2][2]-v[2][0])
                              if name == "bridge" else abs(v[1]*v[2][1]))
                print(name, "example place/stretch/B/b", *i.key, "n", i.n,
                      "A", sorted(i.x), "coefficient", f"{a:+.8f}", "steps", numbers(z))
    if stage in ("bridge", "all"):
        sub = [i for i in kept if rotated[i.key]]
        y = [interval(i, stage) for i in sub]
        act = coefficients(sub, g, rotated)
        rot = coefficients(sub, g, rotated, True)
        print("Control pairs/targets/runs", sum(len(rotated[i.key]) for i in sub), len(sub),
              len({i.run for i in sub}))
        for label, z in [("actual", act), ("rotated", rot),
                         ("difference", [a-b for a, b in zip(act, rot)])]:
            print(label, numbers(limits(z, y)))


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    raw, g = load(Path.cwd())
    ts = list(targets(raw, g))
    replay = sample(ts, "replay")
    checks = (len(replay), sum(len(i.x) for i in replay), len({i.run for i in replay}),
              sum(len(i.x) for i in ts if i.n < 5),
              sum(len(i.x) for i in ts if i.n >= 5 and abs(i.p-i.base) > .30),
              round(limits(coefficients(replay, g), [interval(i, "replay") for i in replay])[1], 5))
    if checks != (1813, 2089, 25, 823, 92, -.01716):
        raise ValueError(f"Parent replay failed: {checks}")
    print("Replay checks", checks)
    flow(ts)
    rotated = rotations(ts)
    for stage in ("replay", "large", "short", "bridge", "bridge5", "all"):
        summarize(ts, g, stage, rotated)


if __name__ == "__main__":
    main()
