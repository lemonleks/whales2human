"""Three checks added after the internal review: b1.py with one line changed each, 400 worlds a cell.

near-*      only the pair 241a/b answers, the one pair with evidence of having been together.
recorded-*  a whale swims to the depth its companion was recorded at, not to where the companion's own answer took it.
python3 extra.py WORKERS
"""
import sys, types
from pathlib import Path
import core

HERE = Path(__file__).resolve().parent
OLD = {"near": ("if drop and pair[0] == DOMINANT:", "if drop and pair[0] != DOMINANT:"),
       "recorded": ("layer = np.nanmean(A.p[j:j + 2]) if np.isfinite(A.p[j:j + 2]).any() else np.nan",
                    'layer = np.nanmean(state[a]["raw"][j:j + 2]) if np.isfinite(state[a]["raw"][j:j + 2]).any() else np.nan')}


def variant(name):
    s = (HERE / "b1.py").read_text()
    old, new = OLD[name]
    assert s.count(old) == 1
    s = s.replace(old, new)
    if name == "recorded":          # each event also carries the name of the caller's tag
        old2, new2 = 'z, B, A = state[b], tags[b], tags[state[b]["other"]]', 'a = state[b]["other"]; z, B, A = state[b], tags[b], tags[a]'
        assert s.count(old2) == 1
        s = s.replace(old2, new2)
    m = types.ModuleType("b1_" + name)
    m.__file__ = str(HERE / "b1.py")
    exec(compile(s, m.__file__, "exec"), m.__dict__)
    for i, (q, base) in enumerate([(1, "B0"), (.5, "B0"), (1, "B1"), (.5, "B1")]):
        c = f"{'real_' if base == 'B1' else ''}q{q:g}"
        m.CELLS[c], m.NUMBER[c] = m.spec(q, 1, base=base, drop=name == "near"), 60 + i
    return m


CACHE = {}


def one(cell, draw):
    name, c = cell.split("-", 1)
    if name not in CACHE:
        CACHE[name] = variant(name)
    return CACHE[name].one(c, draw)


if __name__ == "__main__":
    cells = [f"{n}-{c}" for n in OLD for c in ("q1", "q0.5", "real_q1", "real_q0.5")]
    core.drive("extra", [(c, 400) for c in cells], "res/extra.csv", int(sys.argv[1]))
    import report
    for c, rows in sorted(report.load("extra").items()):
        s = report.summary(rows, report.PUBLISHED["b1"])
        print(f"{c:18} n {s['n']} pass {s['passed']:.3f} as low as published {s['low']:.3f} ({s['low_ci'][0]:.3f}-{s['low_ci'][1]:.3f}) median {s['mid']:+.2f}")
