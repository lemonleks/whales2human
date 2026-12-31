"""T-5051. Replay the T-3387 direct counterpart relaxation on the frozen panels."""
from itertools import combinations, product
from pathlib import Path
import runpy
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panels import get


def masks(name, rows):
    cuts = [()]
    if name in ("sum", "s01"):
        cuts += [(i,) for i in range(13, 22)] + [tuple(range(13, 22))]
        cuts += [(13, i) for i in range(14, 22)]
    for cut in cuts:
        label = "all" if not cut else "13-21" if len(cut) == 9 else "+".join(map(str, cut))
        keep = [i for i in range(len(rows)) if i not in cut]
        yield name + "/" + label, keep


def overlap(a, b, v):
    # Independent common emission interval, scaled by 1500.
    spans = []
    for k in (1, 2):
        l, h = b[k][0]-a[k][1], b[k][1]-a[k][0]
        spans.append((1500*l-v*abs(l), 1500*h+v*abs(h)))
    return max(x for x, y in spans) <= min(y for x, y in spans)


def minimum(api, m, pool, depth, v, extra, exclude):
    _, states = api['states_for'](m, pool, depth, v, extra, exclude)
    bad = api['conflicts'](states, v)
    pick, _ = api['solve'](states, bad)
    assert pick is not None
    chosen = [s[k] for s, k in zip(states, pick)]
    assert all(overlap(x, y, v) for x, y in combinations(chosen, 2))
    cost = sum(s[0] for s in chosen)
    # Each disjoint pair incompatible under every free choice costs at least one.
    used = set()
    for i, j in sorted(bad):
        if i in used or j in used:
            continue
        if not any(overlap(x, y, v) for x in states[i] if x[0] == 0
                   for y in states[j] if y[0] == 0):
            used.update((i, j))
    assert len(used) == 2*cost
    return cost


def run(root):
    checks = runpy.run_path(str(root/'experiments/direct-coverage/check.py'))
    checks['hand']()
    checks['tiny']()
    api = checks['main']
    depth = api['pressure'](root)
    print("panel pairs V5 V10 | each group in order: all, unavailable, extra, extra+unavailable")
    for name, rows, pool, _ in get(root):
        impossible = {}
        for v in (5, 10):
            _, states = api['states_for'](rows, pool, depth, v, 0, False)
            full = [s[-1] for s in states]
            assert all(x[0] == 2 for x in full)
            impossible[v] = [(i, j) for i, j in combinations(range(len(rows)), 2)
                             if not overlap(full[i], full[j], v)]
            assert all(not api['compatible'](full[i], full[j], v) for i, j in impossible[v])
        for label, keep in masks(name, rows):
            retained = set(keep)
            m = [rows[i] for i in keep]
            out = []
            for v in (5, 10):
                impossible_here = [(i, j) for i, j in impossible[v] if i in retained and j in retained]
                if impossible_here:
                    i, j = impossible_here[0]
                    out.append(f"empty:{i},{j}({len(impossible_here)})")
                else:
                    scores = [minimum(api, m, pool, depth, v, e, f)
                              for e, f in product((0, 1), (False, True))]
                    if name == "original" and v == 5:
                        assert scores[0] == 8
                    out.append("/".join(map(str, scores)))
            print(label, len(m), *out, flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
