"""Conditional influence of a disputed match in WhaleSonic P15. Run from repo root."""
import csv
import gzip
from pathlib import Path

import numpy as np
from numpy.linalg import norm
from scipy.stats import theilslopes

ROOT = Path(__file__).resolve().parents[1]
DATE = "2024-01-11"
T, BUZZ, C = 5100.157682, 5100.314873, 1469.007


def rows(name):
    path = ROOT / ("s09-buzz-" + name)
    with (gzip.open if name.endswith(".gz") else open)(path, "rt") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            if row["date"] == DATE:
                yield row


def matches():
    raw = list(rows("click-windows.tsv.gz"))
    marks = []
    for station in "ABCD":
        kept = []
        for t in sorted(float(r["t_s"]) for r in raw if r["buoy"] == station):
            if not kept or t - kept[-1] >= .020:
                kept.append(t)
        marks.append(np.array(kept))

    def match(track, start, end):
        nodes = sorted((float(r["t_mid"]), *[float(r["d_" + s]) for s in "bcd"])
                       for r in rows("track-nodes.tsv") if int(r["track_id"]) == track)
        times, *lags = np.array(nodes).T
        ref = marks[0][(marks[0] >= start) & (marks[0] < end)]
        selected = [ref]
        valid = np.ones(len(ref), dtype=bool)
        for series, lag in zip(marks[1:], lags):
            expected = ref + np.interp(ref, times, lag)
            nearest = series[np.abs(series[:, None] - expected).argmin(axis=0)]
            selected.append(nearest)
            valid &= abs(nearest - expected) <= .005
        return np.column_stack(selected)[valid]

    sender = match(155, BUZZ - 30, BUZZ + 10)
    pre = match(154, T - 40, T)
    post = match(154, T + 20, T + 60)
    other = match(155, T - 40, T + 60)
    combined = np.vstack((pre, post))
    hits = np.argwhere(abs(combined[:, None, :] - other) < .005)
    assert hits.shape == (1, 3)
    i, j, k = hits[0]
    assert i < len(pre) and k == 3 and pre[i, k] == other[j, k] == 5060.302230
    assert other[j, 0] < BUZZ - 30
    return sender, pre, post, i


class Abstain(Exception):
    pass


def require(condition, reason):
    if not condition:
        raise Abstain(reason)


def locate(receivers, delays):
    """Solve for the position relative to Rec-A as u + v * range_to_A."""
    diff = receivers[1:] - receivers[0]
    delta = delays * C
    u = np.linalg.solve(diff, ((diff**2).sum(axis=1) - delta**2) / 2)
    v = np.linalg.solve(diff, -delta)
    valid = []
    for radius in np.roots([v @ v - 1, 2 * u @ v, u @ u]):
        if not np.isreal(radius) or radius.real < 0 or min(radius.real + delta) < 0:
            continue
        p = receivers[0] + u + v * radius.real
        ranges = norm(p - receivers, axis=1)
        if max(abs(ranges[1:] - ranges[0] - delta)) > .0005 * C:
            continue
        if not 10 <= p[2] <= 450 or norm((p - receivers.mean(axis=0))[:2]) > 2500:
            continue
        directions = (p - receivers) / ranges[:, None]
        sensitivity = np.linalg.inv(directions[1:] - directions[0]) * C / 1000
        if norm(sensitivity[:2]) <= 50 and norm(sensitivity[2]) <= 60:
            valid.append(p)
    require(len(valid) == 1, f"{len(valid)} valid roots")
    return valid[0]


def score(nav, sender, pre, post, later=False, methods="SSS", positions=None):
    def anchor(points, t, label):
        block = {"A": 0, "E": 1, "M": 1, "L": 2, "first": 2, "last": 2}[label]
        method = "joint" if methods[block] == "J" else "separate"
        ts = points[:, 0]
        lags = []
        for series in points[:, 1:].T:
            fit = theilslopes(series - ts, ts, method=method)
            lags.append(fit.intercept + t * fit.slope)
        receivers = []
        for i, time in enumerate(t + np.array([0, *lags])):
            s = int(time)
            receivers.append(nav[s][i] + (time - s) * (nav[s + 1][i] - nav[s][i]))
        position = locate(np.array(receivers), np.array(lags))
        if positions is not None:
            positions[label] = position
        return position, np.array(lags)

    require(len(sender) >= 4, "sender count")
    for points in (pre, post):
        require(len(points) >= 5 and np.ptp(points[:, 0]) >= 15, "support")
    a, da = anchor(sender, BUZZ, "A")
    m, dm = anchor(pre, T, "M")
    e, _ = anchor(pre, pre[0, 0], "E")
    mid = np.median(post[:, 0])
    late, _ = anchor(post, mid, "L")
    require(100 <= norm(a - m) <= 3000 and max(abs(da - dm)) >= .025, "separation")
    require(T - pre[0, 0] >= 15 and 20 <= mid - T <= 60, "timing")
    before = (m - e) / (T - pre[0, 0])
    after = (late - m) / (mid - T)
    if later:
        first, last = post[0, 0], post[-1, 0]
        after = (anchor(post, last, "last")[0] - anchor(post, first, "first")[0]) / (last - first)
    require(max(norm(before), norm(after)) <= 4.5, "speed")
    axis = (a - m) / norm(a - m)
    return before @ axis, after @ axis, (after - before) @ axis


def main():
    pair, = [r for r in rows("rejected-pairs.tsv") if r["pair_id"] == "P15"]
    assert (float(pair["t_arr_b"]), float(pair["t_buzz"]), float(pair["c_med"])) == (T, BUZZ, C)
    nav = {int(r["t_s"]): np.array([np.fromstring(r[f"buoy_{s}_xyz"], sep=",")
                                   for s in "abcd"]) for r in rows("nav-windows.tsv.gz")}
    a, b, d, shared = matches()
    assert (len(a), len(b), len(d)) == (19, 13, 17)
    print(f"sender={len(a)} pre={len(b)} post={len(d)} shared pre row={shared + 1}")
    base = score(nav, a, b, d)
    assert abs(base[2] + .205) <= .002, base
    print("fit / omitted Rec-A time (s)      pre      post     change   (m/s)")

    def show(label, pre, post, **options):
        try:
            x, y, change = score(nav, a, pre, post, **options)
        except (Abstain, np.linalg.LinAlgError) as exc:
            print(label, "abstain", exc)
            return None
        print(f"{label:28} {x:+9.5f} {y:+9.5f} {change:+9.5f}")
        return change

    clean = np.delete(b, shared, axis=0)
    show("intact", b, d)
    disputed = show("drop shared", clean, d)
    for name, block in (("pre", b), ("post", d)):
        results = []
        for index, t in enumerate(block[:, 0]):
            if name == "pre" and index == shared:
                continue
            reduced = np.delete(block, index, axis=0)
            value = show(f"drop {name} {t:.6f}", reduced if name == "pre" else b,
                         reduced if name == "post" else d)
            if value is not None:
                results.append(value)
        if results:
            values = np.array(results)
            print(f"{name} valid={len(values)} nonnegative={sum(values >= 0)} "
                  f"range=[{min(values):+.5f},{max(values):+.5f}]")
            if disputed is not None:
                print("absolute shift >= disputed:", sum(abs(values - base[2]) >= abs(disputed - base[2])))
    for label, options in [("later", dict(later=True)), ("joint", dict(methods="JJJ"))]:
        show(label + " intact", b, d, **options)
        show(label + " drop shared", clean, d, **options)


if __name__ == "__main__":
    main()
