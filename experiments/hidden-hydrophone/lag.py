"""Separate a change of wavefront direction from the information in its delay."""

from pathlib import Path
import sys
import csv

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import panel  # noqa:E402
from predict import K, change, FS  # noqa:E402


def wins(first, second):
    return int(np.sum(second - first > 1e-12))


def choices(r, H):
    z = r.zb - r.za
    g = (r.b - r.a) / FS
    u = np.clip(r.za / K, -1, 1)
    d = 1500 * g / (2 * H)
    k = (1 - d * d) / (1 + d * d + 2 * d * u)
    x = np.hypot(r.xa, r.ya)
    y = np.hypot(r.xb, r.yb)
    error = np.hypot(r.xb - k * r.xa, r.yb - k * r.ya)
    diff = np.hypot(r.xb - r.xa, r.yb - r.ya)
    D = change(u, g, H)
    ok = (r.zqa == 1) & (abs(r.za) <= 1.05 * K)
    valid = ok & (d + u > 0) & ((1 - k) * x >= 0.5) & (D >= 0.5)
    pos = (error <= 0.5) & (diff - error >= 0.25)
    neg = (diff <= 0.5) & (error - diff >= 0.25)
    used = valid & (pos | neg) & (r.zqb == 1)
    gain = abs(z) - abs(z - D)

    def decide(score):
        return int(sum(used & (np.where(score, gain, -gain) > 1e-12)))

    prev = [sum(used), decide(pos)]
    for alt in [diff > 0.50, x - y > 0.50]:
        prev.extend([decide(alt), sum(used & (pos != alt))])
    return (
        ok,
        prev,
        x - y,
        z,
        g,
        u,
        D,
        K * np.sqrt(np.maximum(0, 1 - (y / K) ** 2)) - r.za,
    )


def close_control(t, g, u, obs, h):
    actual = []
    rival = []
    for i in range(len(t)):
        # Integer samples avoid a boundary shift at exactly 50 ms.
        ii = np.flatnonzero(
            (abs(t - t[i]) <= 10 * FS)
            & (abs(np.rint(g * FS) - round(g[i] * FS)) >= 800)
        )
        if len(ii):
            j = ii[np.argmin(abs(t[ii] - t[i]))]
            actual.append(abs(obs[i] - change(u[i], g[i], h)))
            rival.append(abs(obs[i] - change(u[i], g[j], h)))
    return np.array(actual), np.array(rival)


def contrasts(data, h, scope):
    if scope == "contract":
        sub = data[data.shrink >= 0.5]
    elif scope == "expand":
        sub = data[data.shrink <= -0.5]
    else:
        sub = data[abs(data.shrink) < 0.5]
    ok = sub.good
    use = sub[ok]
    n = len(sub)
    fail = int(sum(use.u + 1500 * use.g / (2 * h) <= 0))
    if not len(use):
        return [n, 0, 0, *(["-"] * 8), 0, 0, 0, "-"]
    y = use.obs
    base = np.median(abs(y - use.D))
    fixed = np.median(abs(y - change(use.u, np.median(sub.g), h)))
    root = np.median(abs(y - use.root))
    shallow = np.median(abs(y - change(use.u, use.g, h / 2)))
    deep = np.median(abs(y - change(use.u, use.g, h * 2)))
    lags = sub.g
    r = 1 + np.arange(999)[:, None] % max(n - 1, 1)
    shifted = lags[(np.flatnonzero(ok)[None, :] - r) % n]
    controls = np.median(abs(y - change(use.u, shifted, h)), axis=1)
    a, b = close_control(use.t, use.g, use.u, y, h)
    return [
        n,
        len(use),
        fail,
        base,
        np.median(abs(y)),
        root,
        fixed,
        np.median(controls),
        shallow,
        deep,
        sum(controls <= base + 1e-12),
        len(a),
        wins(a, b),
        wins(b, a),
        np.median(b) - np.median(a) if len(a) else "-",
    ]


def run(features, out):
    all_rows = np.genfromtxt(
        features, delimiter=",", names=True, dtype=None, encoding="ascii"
    ).view(np.recarray)
    assert len(all_rows) == 47911
    rivals = []
    stats = []
    with out.open("x", newline="") as f:
        log = csv.writer(f, lineterminator="\n")
        log.writerow(
            "file kind original wins vectorwins vectorflip normwins normflip n scored impossible mirror zero root medianlag rotated shallow deep no_worse nearby better worse gain".split()
        )
        for meta in panel.inventory():
            name = meta["file"]
            orig = all_rows[all_rows.recording == name]
            h = int(meta["depth"])
            ok, prev, shrink, z, g, u, D, root = choices(orig, h)
            rivals.append(prev)
            table = np.rec.fromarrays(
                [orig.a, shrink, z, g, u, D, root, orig.zqb == 1],
                names="t,shrink,obs,g,u,D,root,good",
            )[ok]
            for scope in ["contract", "expand", "small"]:
                result = contrasts(table, h, scope)
                log.writerow(
                    [
                        name,
                        scope,
                        *prev,
                        *(f"{v:.6f}" if isinstance(v, float) else v for v in result),
                    ]
                )
                if scope == "contract":
                    stats.append(result)
    print("selected wins vector-wins flips norm-wins flips", *np.sum(rivals, axis=0))
    assert list(np.sum(rivals, axis=0)[:2]) == [14875, 14574]
    rows = np.array([r[:11] for r in stats if r[1] >= 20], float)
    print("qualifying", len(rows))
    if len(rows):
        diff = rows[:, 5:10] - rows[:, 3, None]
        print(
            "mean median errors mirror zero root fixed rotated shallow deep",
            *(f"{v:.5f}" for v in rows[:, 3:10].mean(0)),
        )
        print(
            "wins >0 over root",
            sum(diff[:, 0] > 0),
            "wins >=0.1 over all four",
            sum(np.min(diff[:, 1:], axis=1) >= 0.1),
        )
        if len(rows) > 1:
            print(
                "minimum leave-date gain vs rotated",
                round((sum(diff[:, 2]) - max(diff[:, 2])) / (len(rows) - 1), 6),
            )
    valid = [r for r in stats if r[11] >= 20]
    print("local eligible passed", len(valid), sum(r[14] >= 0.1 for r in valid))
    print("nearby n wins losses", *np.sum([r[11:14] for r in stats], axis=0))


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
