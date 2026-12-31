"""Exploratory stress test in challenge.md. Run from the project root."""
from math import ceil, fsum, log
from pathlib import Path
from statistics import median
import runpy


def quantiles(xs):
    return median(xs), sorted(xs)[ceil(.90*len(xs))-1]


def sensitivity(rows, cap, a):
    """Split the linear maximum into known, bounded and expandable parts."""
    fixed = []
    gaps = []
    for target, c in rows:
        if target.n >= 3:
            fixed.append(c*a["clip"](target.p-target.base))
            continue
        d = target.later-target.base
        low = max(-.3, log(.3)-target.base, d-.3 if cap else -.3)
        high = min(.3, log(2.)-target.base, d+.3 if cap else .3)
        edge = max(0., d) if c > 0 else min(0., d)
        limit = high if c > 0 else low
        # Projection of each signed endpoint onto the remaining constraints.
        start = min(high, max(low, edge))
        fixed.append(c*start)
        gaps.append((abs(c), abs(limit-start)))
    base = fsum(fixed)

    def upper(q):
        return base+fsum(w*min(q, width) for w, width in gaps)

    target = a["GOAL"]
    if base >= target:
        return upper, 0., 0
    if upper(.30) < target:
        return upper, None, None
    left, right = 0., .30
    for _ in range(50):
        mid = (left+right)/2
        if upper(mid) >= target:
            right = mid
        else:
            left = mid
    gains = sorted((w*v for w, v in gaps), reverse=True)
    k = next(n for n in range(1, len(gains)+1) if base+fsum(gains[:n]) >= target)
    return upper, right, k


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    a = runpy.run_path(str(Path(__file__).with_name("audit.py")))
    raw, g = a["load"](Path.cwd())
    ts = list(a["targets"](raw, g))
    measured = []
    for i in a["sample"](ts, "replay"):
        if i.flank() == "bridge":
            d, y = i.later-i.base, i.p-i.base
            measured.append((max(0., min(0., d)-y, y-max(0., d)), abs(d-y) > .30+1e-12))
    kept = a["sample"](ts, "bridge")
    assert len(kept) == 2291 and sum(i.n < 3 for i in kept) == 131
    assert len(measured) == 1322 and sum(u > 1e-12 or v for u, v in measured) == 727
    ds = [x for x, _ in measured]
    pos = [x for x in ds if x > 1e-12]
    print("Masked targets", len(ds), "outside", len(pos),
          "second cap", sum(v for _, v in measured),
          "both", sum(u > 1e-12 and v for u, v in measured))
    for label, z in [("all", ds), ("outside", pos)]:
        print(label, "median/p90", *(f"{v:.8f}" for v in quantiles(z)))
    for cap in (True, False):
        print("Keep second cap", cap)
        upper, q, k = sensitivity(zip(kept, a["coefficients"](kept, g)), cap, a)
        for r in [0., *quantiles(ds), .30]:
            print(f"q {r:.8f} maximum {upper(r):+.8f}")
        if q is None:
            print("Impossible")
        else:
            print(f"Required q {q:.10f} or at least {k} departures with individual limits")
            print("Above q", sum(u > q+1e-10 for u in ds),
                  "additional cap failures", sum(cap and v and u <= q+1e-10 for u, v in measured))
        qs = []
        for run in sorted({i.run for i in kept}):
            subset = [i for i in kept if i.run != run]
            _, r, _ = sensitivity(zip(subset, a["coefficients"](subset, g)), cap, a)
            if r is not None:
                qs.append(r)
        print("Feasible deletions", len(qs), "of", len({i.run for i in kept}))
        if qs:
            print("Deletion q min/max", f"{min(qs):.10f}", f"{max(qs):.10f}")


if __name__ == "__main__":
    main()
