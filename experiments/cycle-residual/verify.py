"""Rebuild the forecasts from the second #5141 reader, then check the exact trace."""
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent


def inputs(path):
    source = HERE.parent/"past-cycle"/"verify.py"
    expected = "e7c2986152916b2e45c6360b5d0a0220428a96098e7bee263617eabd04f9b072"
    if sha256(source.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != expected:
        raise ValueError("Check #5141 verifier")
    v = SimpleNamespace(**runpy.run_path(str(source)))
    events, controls, days = v.raw(path)
    return v.Audit(events, controls), len(days), v.mean


def avg(rows, fn):
    n = Counter(item.day for item in rows)
    return sum(fn(r)/n[r.day] for r in rows)/len(n)


def optimum(rows):
    """Interpolate the parabola from the losses at 0, 1/2, 1."""
    def mse(u):
        return avg(rows, lambda r: (r.err-u*r.transfer)**2)
    a, mid, z = map(mse, [0, Q(1, 2), 1])
    k = 2*(a+z-2*mid)
    assert k >= 0
    if not k:
        assert z == a
        return Q()
    return min(Q(1), max(Q(), (k+a-z)/(2*k)))


def rebuild(audit, mean, target):
    groups = {}
    for e in audit.events:
        groups[e] = [g for g in audit.links(e) if all(m.a+54 <= e.a for m in g)]
    @lru_cache(None)
    def summary(e, omit):
        b = audit.baseline(e, omit, target)
        if b is None:
            return
        previous, expected = [], []
        for group in groups[e]:
            ok = [(q.y[target], y) for q in group
                  if (y := audit.baseline(q, omit, target)) is not None]
            if ok:
                previous.append(mean(u for u, _ in ok))
                expected.append(mean(v for _, v in ok))
        m = mean(previous) if previous else b
        shift = m-mean(expected) if previous else Q()
        return SimpleNamespace(day=e.day, tag=e.tag, start=e.a, b=b, err=e.y[target]-b,
                               n=len(previous), direct=m, transfer=shift)

    def fit(omission):
        selected = []
        for focus in sorted({e.day for e in audit.events}-set(omission)):
            test, train = [], []
            for e in audit.events:
                if e.day in omission:
                    continue
                if e.day == focus:
                    if r := summary(e, omission):
                        test.append(r)
                else:
                    unavailable = tuple(sorted((*omission, focus)))
                    if r := summary(e, unavailable):
                        train.append(r)
            if len({r.day for r in train}) < 8 or not test:
                continue
            offset = avg(train, lambda r: r.err)
            scale = optimum(train)
            correction = offset - scale*avg(train, lambda r: r.transfer)
            for r in test:
                selected.append(SimpleNamespace(**vars(r), delta=offset if r.n else Q(),
                    scale=scale, fresh=correction if r.n else Q()))
        return sorted(selected, key=lambda r: (r.day, r.tag, r.start))
    return fit


def main(path):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    audit, days, mean = inputs(path)
    trace = sha256()
    count = 0
    for outcome in (0, 1):
        fit = rebuild(audit, mean, outcome)
        diffs = []
        for j in ([-2] if outcome else [-1, *range(days)]):
            rows = fit(() if j < 0 else (j,))
            count += len(rows)
            for r in rows:
                record = (j, r.day, r.tag, r.start, r.n, r.b, r.err, r.delta,
                          r.transfer, r.direct, r.scale, r.fresh)
                trace.update((" ".join(map(str, record))+"\n").encode("ascii"))
            lam = optimum(rows)
            base = avg(rows, lambda r: r.err**2)
            c = avg(rows, lambda r: (r.err-r.delta)**2)
            h = avg(rows, lambda r: (r.err-r.transfer)**2)
            both = avg(rows, lambda r: (r.err-r.transfer-r.delta)**2)
            copy = avg(rows, lambda r: (r.b+r.err-r.direct)**2)
            best = avg(rows, lambda r: (r.err-lam*r.transfer)**2)
            if j < 0:
                print(("earlier" if outcome else "future"), "b offset full copy D A1",
                      *(f"{float(x):+.9f}" for x in [base, c, h, copy, best-c, h-both]))
            else:
                diffs.append(best-c)
        if diffs:
            print("omitted-day D", len(diffs), *(f"{float(x):+.9f}" for x in [min(diffs), max(diffs)]))
    expected, = [line.split()[-1] for line in (HERE/"score.txt").read_text().splitlines()
                 if line.startswith("future + omissions + earlier exact trace ")]
    print("trace", count, trace.hexdigest())
    assert trace.hexdigest() == expected
    print("All exact forecasts agree")


if __name__ == "__main__":
    main(sys.argv[1])
