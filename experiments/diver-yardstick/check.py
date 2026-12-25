"""A second count of the planned score, written from the rules of the plan. Shares no code with yardstick.py or companion_gain.py.

    python -I check.py INPUTS
"""
import csv
import datetime as dt
import sys
from collections import defaultdict

import numpy as np
from scipy.optimize import minimize

GROUPS = [("14", "15", "16"), ("19", "20"), ("22", "23"), ("24", "25"), ("36", "37"), ("129712", "129714")]
DAY = 1440


def minutes(s, form):
    return dt.datetime.strptime(s, form).replace(tzinfo=dt.timezone.utc).timestamp() / 60


def read(folder):
    """whale -> covered stretches and deep dives, in minutes"""
    rows = defaultdict(list)
    for n in ("FD", "NFD", "Surf"):
        for r in csv.DictReader(open(f"{folder}/falcone-2017-ziphius-socal/Falcone_ZcPaperMetaData/qR-{n}-AB.txt", encoding="latin1")):
            a = minutes(r["StartTime"], "%m/%d/%Y %H:%M:%S")
            rows[r["TagID"]].append((a, a + float(r["DurAvg"]), n == "FD"))
    out = {}
    for k, v in rows.items():
        v.sort()
        cover = [[v[0][0], v[0][1]]]
        for a, b, _ in v[1:]:
            if a - cover[-1][1] > 2:
                cover.append([a, b])
            cover[-1][1] = max(cover[-1][1], b)
        out[k] = cover, [(a, b) for a, b, d in v if d]
    messages, dives = defaultdict(list), defaultdict(list)
    for r in csv.DictReader(open(f"{folder}/joyce-bahamas-4989990/BEHAV.csv")):
        a, b = minutes(r["Start"], "%m/%d/%Y %H:%M"), minutes(r["End"], "%m/%d/%Y %H:%M")
        if r["What"] == "Message":
            messages[r["Ptt"]].append([a, b])
        elif r["What"] == "Dive" and r["DepthMin"] not in ("", "NA") and float(r["DepthMin"]) >= 800:
            dives[r["Ptt"]].append((a, b))
    for k in GROUPS[-1]:
        cover = []
        for a, b in sorted(messages[k]):
            if cover and a - cover[-1][1] <= 2:
                cover[-1][1] = max(cover[-1][1], b)
            else:
                cover.append([a, b])
        out[k] = cover, sorted(dives[k])
    return out


class Whale:
    def __init__(self, cover, dives):
        self.t0 = int(cover[0][0])
        n = int(max(b for _, b in cover)) - self.t0 + 1
        self.state, self.since = np.full(n, np.nan), np.full(n, np.nan)
        self.done = {1: [], 0: []}
        t = np.arange(n) + self.t0
        for lo, hi in cover:
            spells, last, seen = [], lo, False
            for a, b in dives:
                if a >= lo - 1 and b <= hi + 1:
                    if a > last:
                        spells.append((last, a, 0, seen, True))
                    spells.append((a, b, 1, True, True))
                    last, seen = b, True
            spells.append((last, hi, 0, seen, False))
            for a, b, s, known, ended in spells:
                k = (t >= a) & (t < b)
                self.state[k] = s
                if known:
                    self.since[k] = t[k] - a
                    if ended:
                        self.done[s].append((b, b - a))
        self.t = t

    def usual(self, s, mean, cap):
        use, last, total, count = np.full(len(self.t), mean), np.full(len(self.t), mean), 2 * mean, 2
        for end, length in sorted(self.done[s]):
            total, count = total + min(length, cap), count + 1
            k = self.t >= end
            use[k], last[k] = total / count, min(length, cap)
        return use, last


def features(w, dive, rest):
    (D, d1), (R, r1) = w.usual(1, dive, 120.0), w.usual(0, rest, 150.0)
    e = np.nan_to_num(w.since)
    bend = lambda x, ks: [np.maximum(x - k, 0) for k in ks]
    return {1: np.stack([e / D, *bend(e / D, (.5, .7, .85, 1, 1.2)), d1 / D - 1], 1), 0: np.stack([e / R, *bend(e / R, (.5, 1, 1.5, 2.5, 4)), r1 / R - 1, d1 / D - 1, d1 / 40], 1)}


def logistic(X, y, start):
    def f(b):
        z = b[0] + X @ b[1:]
        p = 1 / (1 + np.exp(-z))
        return np.logaddexp(0, z).sum() - y @ z + 1.5 * b[1:] @ b[1:], np.r_[(p - y).sum(), X.T @ (p - y) + 3 * b[1:]]
    return minimize(f, np.zeros(X.shape[1] + 1) if start is None else start, jac=True, method="L-BFGS-B", options=dict(maxiter=3000, ftol=1e-13, gtol=1e-5)).x


def main(folder, draws=300):
    raw = read(folder)
    W = {k: Whale(*raw[k]) for g in GROUPS for k in g}
    dive = np.mean([np.mean([x for _, x in w.done[1]]) for w in W.values()])
    rest = np.mean([np.mean([min(x, 150.0) for _, x in w.done[0]]) for w in W.values()])
    rows = {0: [], 1: []}
    for k, w in W.items():
        F, n = features(w, dive, rest), len(w.state)
        for m in range(n - 10):
            s = w.state[m]
            if np.isnan(s) or np.isnan(w.since[m]):
                continue
            nxt = w.state[m + 1:m + 11]
            other = np.flatnonzero(nxt == 1 - s)
            blank = np.flatnonzero(np.isnan(nxt))
            if len(blank) and (not len(other) or blank[0] < other[0]):
                continue
            rows[int(s)].append((k, m, float(len(other) > 0), F[int(s)][m]))
    group = {k: i for i, g in enumerate(GROUPS) for k in g}
    begin = {i: max(W[k].t[np.flatnonzero(~np.isnan(W[k].state))[0]] for k in g) for i, g in enumerate(GROUPS)}
    where = {s: {(k, m): i for i, (k, m, _, _) in enumerate(rows[s])} for s in rows}
    Y = {s: np.array([r[2] for r in rows[s]]) for s in rows}
    X = {s: np.array([r[3] for r in rows[s]]) for s in rows}
    B = {s: np.array([group[r[0]] * 100000 + (W[r[0]].t0 + r[1]) // DAY for r in rows[s]]) for s in rows}

    def cases(shift):
        out = []
        for g in GROUPS:
            i = group[g[0]]
            for k in g:
                for j in g:
                    if j == k:
                        continue
                    b = W[j]
                    for s in (0, 1):
                        for e in np.flatnonzero((b.state[1:] == 1 - s) & (b.state[:-1] == s)) + 1:
                            t = b.t0 + e - shift[j]
                            m = t - W[k].t0
                            at = where[s].get((k, m))
                            if at is None or not begin[i] <= t < begin[i] + 2880 or not 0 <= t - b.t0 < len(b.state):
                                continue
                            # a companion must be on record, its last move seen, at that minute (T-2544)
                            if not any(0 <= t - W[q].t0 < len(W[q].state) and not np.isnan(W[q].since[t - W[q].t0]) for q in g if q != k):
                                continue
                            out.append((s, at))
        return out

    real = cases(dict.fromkeys(W, 0))
    dates = {}
    rng = np.random.default_rng(7)
    moved = [cases({k: int(rng.integers(30, 121) * rng.choice([-1, 1])) for k in W}) for _ in range(draws)]
    for s, i in {x for c in (real, *moved) for x in c}:
        dates.setdefault(B[s][i], None)
    L, start = {}, {0: None, 1: None}
    for d in sorted(dates):
        for s in (0, 1):
            tr = B[s] != d
            mu, sd = X[s][tr].mean(0), X[s][tr].std(0) + 1e-9
            b = start[s] = logistic((X[s][tr] - mu) / sd, Y[s][tr], start[s])
            L[d, s] = np.clip(b[0] + (X[s] - mu) / sd @ b[1:], -8, 8)

    def gain(cs):
        a = np.zeros((2, len(GROUPS)))
        S, I = np.array([c[0] for c in cs]), np.array([c[1] for c in cs])
        for s in (0, 1):
            i = I[S == s]
            for d in np.unique(B[s][i]):
                te, tr = i[B[s][i] == d], i[B[s][i] != d]
                z, y, beta = L[d, s], Y[s], 0.0
                if len(tr) >= 5:
                    for _ in range(50):
                        p = 1 / (1 + np.exp(-(z[tr] + beta)))
                        beta += ((y[tr] - p).sum() - 2 * beta) / ((p * (1 - p)).sum() + 2)
                own, told = 1 / (1 + np.exp(-z[te])), 1 / (1 + np.exp(-(z[te] + beta)))
                a[0, d // 100000] += ((own - y[te]) ** 2).sum()
                a[1, d // 100000] += ((own - y[te]) ** 2 - (told - y[te]) ** 2).sum()
        return 100 * a[1].sum() / a[0].sum()
    g, null = gain(real), np.array([gain(c) for c in moved])
    print(f"{len(real)} cases, gain {g:+.1f}, moved companions {null.mean():+.1f}, difference {g - null.mean():+.1f}, p {(1 + (null >= g).sum()) / (draws + 1):.3f}")


if __name__ == "__main__":
    main(sys.argv[1])
