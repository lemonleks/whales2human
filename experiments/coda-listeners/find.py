"""Codas among the clicks of a four-hydrophone recorder: chains of clicks from one direction whose gaps stay alike or grow. Clicks may be lost, and clicks of others may lie between them.

A chain is found by dynamic programming over pairs of clicks. The state is the last pair, so the next gap can be compared with the last one:
  smooth   the gap is 0.85 to 1.35 times the last one
  hole     one click was lost: half the gap is 0.88 to 1.25 times the last one
  end      once, after four clicks, a gap up to 3.2 times the last one, and after it at most one more
Nothing asks for an ending or for a number of clicks between 4 and 14. Longer chains are trains of a hunting whale, not codas."""

import numpy as np
from numba import njit

SAME = 4.5  # degrees between clicks that follow each other
LEVEL = 8.0  # dB between them
FIRST = 0.055, 0.26  # s, the first gap
LONGEST = 0.55  # s, any gap
MERGE = 0.025  # s, later clicks this close from one direction are pulses and near reflections of the click before
LEAST, MOST = 4, 14
LOUD = 14.0  # dB over the background, a chain fainter than this is left out


def merge(t, level, u):
    """True for clicks that are no copy of a click just before them"""
    keep, cos = np.ones(len(t), bool), np.cos(np.radians(SAME))
    for i in range(1, len(t)):
        j = i - 1
        while j >= 0 and t[i] - t[j] < MERGE:
            if keep[j] and u[j] @ u[i] > cos:
                keep[i] = False
                break
            j -= 1
    return keep


@njit(cache=True)
def _chains(t, level, u, cos, first_lo, first_hi, longest, swing):
    n = len(t)
    start = np.zeros(n + 1, np.int64)  # pairs (a, b) are kept in one list, sorted by b
    A, B = [], []
    for b in range(n):
        start[b] = len(A)
        a = b - 1
        while a >= 0 and t[b] - t[a] <= longest:
            if u[a, 0] * u[b, 0] + u[a, 1] * u[b, 1] + u[a, 2] * u[b, 2] > cos and abs(level[a] - level[b]) <= swing:
                A.append(a)
                B.append(b)
            a -= 1
    start[n] = len(A)
    m = len(A)
    # phases: 0 smooth, 1 after the long gap, 2 after one more
    score = np.full((m, 3), -1e9)
    back = np.full((m, 3, 2), -1, np.int64)
    gap = np.zeros((m, 3))
    count = np.zeros((m, 3), np.int64)
    for q in range(m):
        a, b = A[q], B[q]
        h = t[b] - t[a]
        if first_lo <= h <= first_hi:
            score[q, 0], gap[q, 0], count[q, 0] = 2.0, h, 2
        for p in range(start[a], start[a + 1]):
            for ph in range(3):
                s = score[p, ph]
                if s < -1e8:
                    continue
                r, c = h / gap[p, ph], count[p, ph]
                if ph == 0:
                    new, gain, g = -1, 0.0, h
                    if 0.85 <= r <= 1.35:
                        new, gain = 0, 1.0 - 1.5 * abs(np.log(r))
                    elif 1.76 <= r <= 2.5:
                        new, gain, g = 0, -0.6 - 1.5 * abs(np.log(r / 2)), h / 2
                    if new == 0 and s + gain > score[q, 0]:
                        score[q, 0], gap[q, 0], count[q, 0] = s + gain, g, c + 1
                        back[q, 0, 0], back[q, 0, 1] = p, ph
                    if 1.35 < r <= 3.2 and c >= 4 and s + 0.6 > score[q, 1]:
                        score[q, 1], gap[q, 1], count[q, 1] = s + 0.6, h, c + 1
                        back[q, 1, 0], back[q, 1, 1] = p, ph
                elif ph == 1 and 0.85 <= r <= 1.7 and s + 0.4 > score[q, 2]:
                    score[q, 2], gap[q, 2], count[q, 2] = s + 0.4, h, c + 1
                    back[q, 2, 0], back[q, 2, 1] = p, ph
    return np.array(A), np.array(B), score, back, count


def chains(t, level, u, loud=12.0):
    """The best chains without a common click: lists of numbers of clicks, best first"""
    if len(t) < LEAST:
        return []
    A, B, score, back, count = _chains(t, level, u, np.cos(np.radians(SAME)), *FIRST, LONGEST, LEVEL)
    if not len(A):
        return []
    flat = score.ravel()
    used, out = np.zeros(len(t), bool), []
    for k in np.argsort(-flat):
        if flat[k] < LEAST - 0.5:
            break
        q, ph = divmod(k, 3)
        if used[B[q]]:
            continue
        run = [B[q]]
        while q >= 0:
            run.append(A[q])
            q, ph = back[q, ph]
        run = np.array(run[::-1])
        if used[run].any():
            continue
        used[run] = True
        if len(run) >= LEAST and np.median(level[run]) >= loud:
            out.append((run, flat[k]))
    return out


def describe(t, level, u, khz, run, score):
    """One dict for each chain: what can tell a coda from chance"""
    g = np.diff(t[run])
    whole, holes, last = [g[0]], 0, g[0]
    for h in g[1:]:
        if 1.76 <= h / last <= 2.5 and len(whole) + 1 < len(g) and h / 2 / last < 1.25:
            whole += [h / 2, h / 2]
            holes += 1
            last = h / 2
        else:
            whole.append(h)
            last = h
    m = np.median(u[run], 0)
    m = m / np.linalg.norm(m)
    a, b = np.searchsorted(t, (t[run[0]] - 3, t[run[-1]] + 3))
    near = np.setdiff1d(np.arange(a, b), run)
    near = near[(u[near] @ m > np.cos(np.radians(SAME))) & (level[near] > np.median(level[run]) - 8)]
    before, after = near[near < run[0]], near[near > run[-1]]
    r = np.diff(np.log(whole))
    return {
        "start": t[run[0]],
        "end": t[run[-1]],
        "clicks": len(run),
        "count": len(whole) + 1,
        "holes": holes,
        "between": int(((near > run[0]) & (near < run[-1])).sum()),
        "quiet_before": t[run[0]] - t[before[-1]] if len(before) else 3.0,
        "quiet_after": t[after[0]] - t[run[-1]] if len(after) else 3.0,
        "first": float(np.mean(whole[:3])),
        "rough": float(np.median(abs(r))) if len(r) else 0.0,
        "ending": float(whole[-1] / np.median(whole[:-1])),
        "loud": float(np.median(level[run])),
        "spread": float(level[run].std()),
        "khz": float(np.median(khz[run])),
        "score": float(score),
        "gaps": [round(1000 * float(x)) for x in whole],
        "times": t[run],
        "u": m,
    }


def echoes(found, up):
    """Marks every chain that is the echo of an earlier one off the surface: the same clicks once more with one delay, from the same bearing but not from below.
    The delay and the two heights then tell how deep the caller is (whale-minutes/place.py)"""
    side = lambda v: v - (v @ up) * up
    for j, b in enumerate(found):
        b["echo_of"], b["delay"], b["echo_height"] = None, np.nan, np.nan
        for a in found[max(0, j - 12) : j]:
            first = b["times"][0] - a["times"]
            first = first[(first > 0.015) & (first < 0.8)]
            if a["echo_of"] is not None or not len(first):
                continue
            p, q = side(a["u"]), side(b["u"])
            if p @ q < np.cos(np.radians(8)) * np.linalg.norm(p) * np.linalg.norm(q) or b["u"] @ up < a["u"] @ up - 0.03 or b["loud"] > a["loud"] + 4:
                continue
            for lag in first:
                off = np.array([np.abs(a["times"] + lag - x).min() for x in b["times"]])
                if (off < 0.005).sum() >= max(3, 0.7 * len(b["times"])):
                    b["echo_of"] = a["start"]
                    if not np.isfinite(a["delay"]):
                        near = [x - a["times"][np.abs(a["times"] + lag - x).argmin()] for x in b["times"][off < 0.005]]
                        a["delay"], a["echo_height"] = float(np.median(near)), float(np.degrees(np.arcsin(np.clip(b["u"] @ up, -1, 1))))
                    break
            if b["echo_of"] is not None:
                break
    return found


def codas(t, level, u, khz, up, loud=12.0):
    k = merge(t, level, u)
    t, level, u, khz = t[k], level[k], u[k], khz[k]
    return echoes(sorted((describe(t, level, u, khz, *c) for c in chains(t, level, u, loud)), key=lambda c: c["start"]), up)


def kind(c):
    """A: stands alone. B: in the midst of other clicks, but long, even and of one loudness. None: not taken for a coda"""
    if c["echo_of"] is not None or not 5 <= c["count"] <= MOST or not 0.06 < c["first"] < 0.2 or c["loud"] < 15 or c["between"] > 1:
        return None
    if min(c["quiet_before"], c["quiet_after"]) > 0.5 and c["rough"] < 0.15 and c["spread"] < 4:
        return "A"
    return "B" if c["count"] >= 6 and c["rough"] < 0.08 and c["spread"] < 3 else None


def deal(t, *columns):
    """The control: within blocks of 20 s the clicks keep their times and swap everything else"""
    g, block, new = np.random.default_rng(0), (t // 20).astype(int), np.arange(len(t))
    for b in np.unique(block):
        k = np.flatnonzero(block == b)
        new[k] = g.permutation(k)
    return t, *(c[new] for c in columns)
