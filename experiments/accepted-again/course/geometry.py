"""Step 4 of the plan: geometry of the four hydrophones from the clicks themselves.

    python geometry.py CLICK_DIR GEOMETRY.json --recorder AMAR705

With d the three delays of a click, a flat wavefront means d'Qd = 1 for one
symmetric matrix Q. A = Q^(1/2) then turns delays into unit directions, in a
frame that differs from the true one by an unknown rotation or reflection.
"""
import argparse, json, pathlib
import numpy as np

LOUD, CLOSURE, SCALE = 20.0, 30e-6, 1e4          # dB, s; delays in units of 0.1 ms keep the numbers near 1


def ellipsoid(d):
    """Linear least squares for the six numbers of Q. d in seconds."""
    x, y, z = d.T * SCALE
    m = np.c_[x * x, y * y, z * z, 2 * x * y, 2 * x * z, 2 * y * z]
    q, _, _, s = np.linalg.lstsq(m, np.ones(len(d)), rcond=None)
    Q = np.array([[q[0], q[3], q[4]], [q[3], q[1], q[5]], [q[4], q[5], q[2]]])
    w, v = np.linalg.eigh(Q)
    A = (v * np.sqrt(np.maximum(w, 0))) @ v.T * SCALE
    return A, w, float(s[0] / s[-1])


def within(A, d, tol=0.10):
    return float(np.mean(np.abs(np.linalg.norm(d @ A.T, axis=1) - 1) < tol)) if len(d) else float("nan")


def good(z, db):
    return (z["db"] >= db) & (z["closure"] < CLOSURE)


def read(folder, recorder):
    return {f.stem: dict(np.load(f)) for f in sorted(pathlib.Path(folder).glob(recorder + ".*.npz"))}


def least_spread(directions):
    """The axis along which directions vary least; every recording has the same weight."""
    use = [u for u in directions if len(u)]
    mean = sum(u.mean(0) for u in use) / len(use)
    cov = sum((u - mean).T @ (u - mean) / len(u) for u in use) / len(use)
    w, v = np.linalg.eigh(cov)
    return v[:, 0], w


def frame(axis):
    """Rows: two horizontal axes and the vertical."""
    first = np.cross(axis, [1.0, 0, 0] if abs(axis[0]) < 0.8 else [0, 1.0, 0]); first /= np.linalg.norm(first)
    return np.array([first, np.cross(axis, first), axis])


def fit(tables):
    names = sorted(tables); half = len(names) // 2
    # Halves by date: a date is never split between them.
    day = [n.split(".")[1][:8] for n in names]
    while 0 < half < len(names) and day[half] == day[half - 1]:
        half += 1
    loud = [tables[n]["d"][good(tables[n], LOUD)] for n in names]
    a, b = np.concatenate(loud[:half]), np.concatenate(loud[half:])
    A, w, cond = ellipsoid(a)
    unit = []
    for n in names:
        u = tables[n]["d"][good(tables[n], 14.0)] @ A.T
        size = np.linalg.norm(u, axis=1); keep = np.abs(size - 1) < 0.10
        unit.append(u[keep] / size[keep, None])
    axis, spread = least_spread(unit)
    M = frame(axis)
    up = np.concatenate([u @ axis for u in unit])
    if np.median(up) < 0:                       # the sign is arbitrary; whales are put above the horizon
        M = np.array([M[0], M[1], -M[2]]); up = -up
    return dict(A=(M @ A).tolist(), eigen_Q=w.tolist(), condition=cond, positive=bool(w[0] > 0),
                loud_first=len(a), loud_second=len(b), within_first=within(A, a), within_second=within(A, b),
                second_half_from=names[half] if half < len(names) else None, spread=spread.tolist(),
                kept_clicks=len(up), sine_elevation_5_50_95=np.percentile(up, [5, 50, 95]).tolist(),
                entry=bool(w[0] > 0 and within(A, a) >= 0.90))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("clicks"); p.add_argument("out"); p.add_argument("--recorder", required=True)
    a = p.parse_args()
    got = fit(read(a.clicks, a.recorder))
    pathlib.Path(a.out).write_text(json.dumps(got, indent=1))
    print(json.dumps(got, indent=1))
