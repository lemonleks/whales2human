"""How far away is a ship, when only its echoes are known? python3 ships_blind.py PASSES IMAGES OUT.csv

Harder than ships_echo.py: AIS is not used at all until the end. At each distance the ray model says when the echoes should come. The way through all ten-second steps wins that gathers most
from the image without going faster than 14 m/s. The same is done with the steps in random order: a way counts as found if it gathers more than nineteen of twenty such ways"""

import csv
import pathlib
import sys

import numpy as np
import ships_echo as echo
import water

FAST, STEP, TRIES = 14.0, 10.0, 20  # m/s, s
FAR = np.geomspace(150, 6000, 187)  # m, steps of 2%
REACH = [np.flatnonzero(abs(FAR - r) <= max(FAST * STEP, 0.021 * r)) for r in FAR]


def way(s):
    """Distance at each step on the best way, and what it gathers"""
    best, back = s[0].copy(), []
    for row in s[1:]:
        k = np.array([w[best[w].argmax()] for w in REACH])
        back.append(k)
        best = best[k] + row
    i, total = int(best.argmax()), float(best.max())
    out = [i]
    for k in back[::-1]:
        i = k[i]
        out.append(i)
    return FAR[out[::-1]], total


def fits(g, pick, level, tab, ends):
    """For each step and distance what the image shows where echoes should be"""
    out = np.zeros((len(g), len(FAR)))
    gone, once = level >= ends, np.interp(level, echo.FAR, tab[:, 0, 0])
    many = np.zeros_like(out)
    for n in range(echo.MOST):
        t, h = np.interp(level, echo.FAR, tab[:, n, 0]) - gone * once, np.interp(level, echo.FAR, tab[:, n, 1])
        i, j = np.nonzero(np.isfinite(t) & (t > 20) & (t < 445) & (h < 58) & (h > np.maximum(pick[:, 2], 0)[:, None] + 7))
        out[i, j] += np.clip(g[i, np.round(t[i, j]).astype(int), np.round((h[i, j] - 6) / 3).astype(int).clip(1, g.shape[2] - 2)], -3, 8)
        many[i, j] += 1
    return out / np.sqrt(np.maximum(many, 1))


if __name__ == "__main__":
    passes = {(p["recorder"], p["recording"]): p for p in echo.read(sys.argv[1])}
    order, rng, rows, known = list(passes), np.random.default_rng(0), [], []
    for f in sorted(pathlib.Path(sys.argv[2]).glob("*Z.npz")):
        key = tuple(f.name.split(".")[:2])
        if key not in passes:
            continue
        p, z = passes[key], dict(np.load(f))
        late = echo.lag(p, z)
        if late is None or late[3] > 8:
            continue
        g, pick, north = echo.ridge(z), z["pick"], float(echo.listen.recorders()[key[0]]["north"])
        g = np.clip(g - np.median(g, 0), -5, None)  # the rhythm of an engine stays at one delay, the echo of a ship under way does not
        level = echo.level(key[0], np.repeat(FAR[:, None], len(pick), 1), pick[:, 1] - north).T  # the depths along the bearing from which the ship is heard
        tab = echo.table(water.several(key[1][:6], key[0])[0], water.FLOOR[key[0]], echo.BELOW.get(key[0], 0))
        all_s = [fits(g, pick, level, tab, e) for e in echo.ENDS]
        got, total = max((way(s) for s in all_s), key=lambda v: v[1])
        chance = [max(way(s[k])[1] for s in all_s) for k in (rng.permutation(len(g)) for _ in range(TRIES))]
        t, e, n = echo.track(p)
        true = np.hypot(np.interp(pick[:, 0] - late[0], t, e), np.interp(pick[:, 0] - late[0], t, n))
        r, first = got / true, order.index(key) < echo.FIRST
        found = sum(c >= total for c in chance) <= TRIES // 20 - 1 + (TRIES < 20)
        known.append((found, first, r))
        rows += [(*key, int(found), int(first), round(s), round(a), round(b)) for s, a, b in zip(pick[:, 0], true, got)]
        print(
            *key,
            f"{true.min():.0f} to {true.max():.0f} m, {'found' if found else 'not found'}: {(total - np.mean(chance)) / np.std(chance):.1f} above chance; echoes / AIS {np.median(r):.2f}, {(abs(np.log(r)) < np.log(1.2)).mean():.0%} of the steps within 20%",
            flush=True,
        )
    for name, some in (("passes used to make the rules", [k for k in known if k[1]]), ("the others", [k for k in known if not k[1]])):
        good = [r for f, _, r in some if f]
        if good:
            print(
                f"{name}: {len(some)}, found {len(good)}; middle within 20% of AIS in {sum(abs(np.log(np.median(r))) < np.log(1.2) for r in good)}; of all their steps {np.mean([(abs(np.log(r)) < np.log(1.2)).mean() for r in good]):.0%} within 20%"
            )
    with open(sys.argv[3], "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["recorder", "recording", "found", "used_for_rules", "second", "ais", "echoes"])
        w.writerows(rows)
