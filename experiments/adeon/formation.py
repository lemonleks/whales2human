"""Do foraging sperm whales travel side by side at depth?

    python3 formation.py tracks.pkl [tracks.pkl ...]

For every pair of simultaneous whales the line between them is compared with the course of the group, estimated from the
sideways speeds of all whales in the recording. The score is the mean of cos 2(angle), weighted by the squared group speed:
+1 one behind the other, 0 no relation, -1 abreast. The null keeps every position and time window and gives each
recording a course at random, so uneven coverage and the poor range resolution of one lander act on it equally."""
import argparse

import numpy as np

from heading import STEP, axis, boot, evidence, read, weight

DEPTH = dict(ble=868.0, sav=790.0, wil=460.0, chb=401.0, jax=317.0, hat=291.0, vac=212.0)


def place(x, k, depth):
    """Median position over one minute: east-like, north-like, depth, range. The horizontal axes are arbitrary but fixed."""
    m = (x["t"] >= k * STEP) & (x["t"] < (k + 2) * STEP)
    if m.sum() < 10:
        return None
    r, d, a = np.median(x["r"][m]), np.median(x["dep"][m]), np.radians(np.median(x["az"][m]))
    return r * np.cos(a), r * np.sin(a), d, r


def course(speeds):
    """Group velocity from all whales, each counted once, shrunk towards zero."""
    m, b = np.eye(2), np.zeros(2)
    for v in speeds:
        mi, bi, n = evidence(v)
        if n >= 2:
            m, b = m + mi / n, b + bi / n
    return np.linalg.solve(m, b)


def pair_minutes(files):
    out = []
    for i, f in enumerate(files):
        for a, b in np.argwhere(np.triu(f["apart"])):
            for k in range(0, len(f["v"][0]), 2):
                p, q = (place(f["whales"][z], k, DEPTH[f["station"]]) for z in (a, b))
                if p and q and max(p[3], q[3]) <= 2500:
                    out.append((i, p[0] - q[0], p[1] - q[1], abs(p[2] - q[2])))
    return np.array(out, float)


def score(rows, u):
    """Weighted terms per pair-minute for a table of courses u, one row per file."""
    c = u[rows[:, 0].astype(int)]
    w = (c ** 2).sum(1)
    return w * np.cos(2 * (np.arctan2(rows[:, 2], rows[:, 1]) - np.arctan2(c[:, 1], c[:, 0]))), w


def random_courses(files, rng, group=0.6, own=0.6, jitter=0.4):
    u = np.zeros((len(files), 2))
    for i, f in enumerate(files):
        th = rng.uniform(0, 2 * np.pi)
        fake = []
        for v in f["v"]:
            v = v.copy()
            g = np.isfinite(v[:, 0])
            vel = group * np.array([np.cos(th), np.sin(th)]) + rng.normal(0, own, 2)
            v[g, 0] = axis(v[g, 2]) @ vel + rng.normal(0, jitter, g.sum())
            fake.append(v)
        u[i] = course(fake)
    return u


def main():
    p = argparse.ArgumentParser()
    p.add_argument("tracks", nargs="+")
    a = p.parse_args()
    files = [f for path in a.tracks for f in read(path) if len(f["v"]) > 1]
    rows = pair_minutes(files)
    day = np.array([files[int(i)]["day"] for i in rows[:, 0]])
    u = np.array([course(f["v"]) for f in files])
    dist = np.hypot(rows[:, 1], rows[:, 2])
    print(f"{len(rows)} pair-minutes, {len(set(rows[:, 0]))} recordings, {len(set(day))} station-days. "
          f"Horizontal distance 25/50/75% {np.percentile(dist, [25, 50, 75]).round()} m, depth difference {np.median(rows[:, 3]):.0f} m")
    n, w = score(rows, u)

    def show(label, m):
        if len(set(day[m])) < 3:
            return print(f"  {label:22s} too few days")
        s, ci, k, each, share, name = boot(day[m], n[m], w[m])
        print(f"  {label:22s} {s:+.3f}  95% [{ci[0]:+.3f}, {ci[1]:+.3f}]  {m.sum()} rows, {k} station-days, {(each < 0).sum()} negative, "
              f"largest {name[share.argmax()]} {share.max():.0%}")
    every = np.ones(len(rows), bool)
    show("all", every)
    for label, m in (("closer than 600 m", dist < 600), ("600-1500 m", (dist >= 600) & (dist < 1500)), ("beyond 1500 m", dist >= 1500)):
        show(label, m)
    for st in sorted({f["station"] for f in files}):
        show(st, np.char.startswith(day, st))
    s, ci, k, each, share, name = boot(day, n, w)
    show("without largest day", day != name[share.argmax()])
    rng = np.random.default_rng(0)
    null = []
    for _ in range(500):
        x, y = score(rows, random_courses(files, rng))
        null.append(x.sum() / y.sum())
    print(f"  random courses {np.mean(null):+.3f} sd {np.std(null):.3f}, one-sided p {(1 + (np.array(null) <= s).sum()) / 501:.4f}")


if __name__ == "__main__":
    main()
