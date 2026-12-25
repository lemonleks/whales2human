"""Reviewer's own program for T-2831, written from plan.md. It shares no code with places.py and starts from the archive's tables, so it
also places the calls again.   python3 -I check_review.py IN YEAR [YEAR ..]      (numpy; prints counts, ratios and years; writes no places)"""
import datetime as dt, glob, gzip, re, sys
import numpy as np
SOUND, WORLDS = 1.45, 200


def read(folder, year):
    """recorders (km) and arrivals: one row per kept sound, columns time, recorder, mean pitch"""
    stem = f'{folder}/{"2010_Reprocess" if year == "2010" else year}_all'
    text = gzip.open(stem + '.xml.gz').read().decode('utf-8', 'replace'); xy = {}
    for part in text.split('<Number>')[1:]:
        n = int(part.split('<')[0]); x = re.search(r'<x_m>([-\d.eE]+)', part); y = re.search(r'<y_m>([-\d.eE]+)', part)
        if x and y: xy[n] = (float(x[1]) / 1000, float(y[1]) / 1000)
    rows = []; start = rec = None
    with gzip.open(glob.glob(stem + '_Right_Whale_Edge*D_1.xml.gz')[0], 'rt', errors='replace') as f:
        for line in f:
            line = line.strip()
            if line.startswith('<Start>'): start = dt.datetime.fromisoformat(line[7:line.index('</')].replace('Z', '+00:00')).timestamp()
            elif line.startswith('<Channel>'): rec = int(line[9:line.index('</')])
            elif line.startswith('<Hz>') and rec is not None:
                hz = [float(v) for v in line[4:line.index('</')].split()]; rows.append((start, rec, sum(hz) / len(hz))); rec = None
    rows.sort(); last = {}; kept = []
    for r in rows:
        if r[0] - last.get(r[1], -9e9) > 1: kept.append(r); last[r[1]] = r[0]
    return np.array([xy[k] for k in sorted(xy)]), np.array(kept)


def locate(R, A):
    """step 2 and 3 of the plan. Returns calls (t, x, y, recorders, km to nearest) and the call each arrival serves"""
    t, k, f = A[:, 0], A[:, 1].astype(int), A[:, 2]; n = len(R)
    side = np.arange(-16, 17) / 2; disc = np.array([(a, b) for a in side for b in side if a * a + b * b <= 64])
    late = []
    for r in range(n):
        d = np.sqrt(((disc[:, None] + R[r] - R[None]) ** 2).sum(2)); late.append((d - d[:, r:r + 1]) / SOUND)
    span = max(np.linalg.norm(a - b) for a in R for b in R) / SOUND + 1; end = np.searchsorted(t, t + span); free = np.ones(len(t), bool)

    def best(i):
        j = np.arange(i + 1, end[i]); j = j[free[j] & (k[j] != k[i]) & (np.abs(f[j] - f[i]) <= 30)]
        if len(set(k[j].tolist())) < 3: return None
        miss = np.full((len(disc), n), np.inf); who = np.full((len(disc), n), -1)
        for u in j:
            e = np.abs(t[u] - t[i] - late[k[i]][:, k[u]]); b = e < miss[:, k[u]]; miss[b, k[u]] = e[b]; who[b, k[u]] = u
        ok = miss < .5; m = ok.sum(1)
        if m.max() < 3: return None
        cost = np.where(ok, miss ** 2, 0).sum(1) - 1e6 * m; c = int(np.argmin(cost)); q = np.r_[i, who[c][ok[c]]]
        p = np.r_[0., disc[c] + R[k[i]]]                                   # time after t[i], x, y
        for _ in range(12):                                                # Gauss-Newton with a light brake
            v = p[1:] - R[k[q]]; d = np.sqrt((v ** 2).sum(1)) + 1e-6; g = np.c_[np.ones(len(q)), v / d[:, None] / SOUND]; e = t[q] - t[i] - p[0] - d / SOUND
            s = np.linalg.solve(g.T @ g + np.diag([1e-9, 4e-4, 4e-4]), g.T @ e); s[1:] = np.clip(s[1:], -2, 2); p = p + s
        e = t[q] - t[i] - p[0] - np.sqrt(((p[1:] - R[k[q]]) ** 2).sum(1)) / SOUND
        return None if np.abs(e).max() > .25 else (len(q), float(np.sqrt((e ** 2).mean())), q, p)

    import bisect
    todo = sorted(((-s[0], s[1], i) for i in range(len(t)) if (s := best(i))), reverse=True); calls = []; serve = np.full(len(t), -1)
    while todo:                                                            # from the end: most recorders, then best fit
        a, b, i = todo.pop()
        if not free[i] or not (s := best(i)): continue
        if (-s[0], s[1]) != (a, b): bisect.insort(todo, (-s[0], s[1], i), key=lambda z: (-z[0], -z[1], -z[2])); continue
        free[s[2]] = False; serve[s[2]] = len(calls); calls.append((t[i] + s[3][0], s[3][1], s[3][2], s[0], np.sqrt(((s[3][1:] - R) ** 2).sum(1)).min()))
    return np.array(calls), serve


def crowded(T, K, S, n):
    """number of a call's recorders with another arrival within 9 s"""
    o = np.lexsort((T, K)); T, K, S = T[o], K[o], S[o]; near = (np.diff(T) <= 9) & (np.diff(K) == 0); h = np.r_[near, False] | np.r_[False, near]
    return np.bincount(S[h & (S >= 0)], minlength=n)


def chains(c):
    """calls within 3 km and 10 minutes of one another, chained"""
    o = np.argsort(c[:, 0]); g = np.arange(len(c)); t = c[o, 0]
    def top(a):
        while g[a] != a: a = g[a]
        return a
    for a in range(len(o)):
        b = np.arange(a + 1, np.searchsorted(t, t[a] + 600)); b = b[((c[o[b], 1:3] - c[o[a], 1:3]) ** 2).sum(1) < 9]
        for z in b:
            u, v = top(a), top(z)
            if u != v: g[max(u, v)] = min(u, v)
    out = np.empty(len(c), int); out[o] = [top(a) for a in range(len(o))]
    return np.unique(out, return_inverse=True)[1]


def count(t, xy):
    """for each day: seen 10-30 s, seen 30-90 s, usual per second (each couple in both orders)"""
    o = np.argsort(t); t, xy = t[o], xy[o]; a = np.arange(len(t)); hi = np.searchsorted(t, t + 330); n = hi - a - 1
    i = np.repeat(a, n); j = i + 1 + np.arange(len(i)) - np.repeat(np.cumsum(n) - n, n)
    d = np.sqrt(((xy[i] - xy[j]) ** 2).sum(1)); q = (d >= 5) & (d < 15); i, j, d = i[q], j[q], d[q]; gap = t[j] - t[i]; lag = gap - d / SOUND; back = gap + d / SOUND
    D = ((t - 5 * 3600) // 86400).astype(int); u, w = np.unique(D, return_inverse=True); s = lambda who, m: np.bincount(w[who[m]], minlength=len(u))
    return u, np.c_[s(i, (lag >= 10) & (lag < 30)), s(i, (lag >= 30) & (lag < 90)), (s(i, (lag >= 120) & (lag < 300)) + s(j, (back > 120) & (back <= 300))) / 360]


def main(folder, years):
    rng = np.random.default_rng(831); parts = []
    for y in years:
        R, A = read(folder, y); c, s = locate(R, A); t = A[:, 0]; g = np.flatnonzero(np.diff(t) > 1800); edge = np.r_[t[0], t[g], t[g + 1], t[-1]]
        good = (c[:, 3] >= 5) & (c[:, 4] < 6) & (np.abs(c[:, 0][:, None] - edge).min(1) > 330)
        parts.append((c, s, A, good, chains(c))); print(y, 'recorders', len(R), 'arrivals', len(A), 'placed', len(c), 'usable', good.sum(), flush=True)

    def world(move):
        out = []
        for c, s, A, good, src in parts:
            m = rng.uniform(300, 900, src.max() + 1) * rng.choice([-1, 1], src.max() + 1) * move; m = m[src]
            T = A[:, 0] + np.where(s >= 0, m[s], 0); use = good & (crowded(T, A[:, 1], s, len(c)) <= 2); out.append((use.sum(), *count(c[use, 0] + m[use], c[use, 1:3])))
        return out
    real = world(0); null = [world(1) for _ in range(WORLDS)]
    ratio = lambda z, col, w: z[:, col].sum() / max(z[:, 2].sum() * w, 1e-9)

    def report(name, pick):
        x = np.vstack([real[p][2] for p in pick]); u = np.concatenate([real[p][1] for p in pick]); N = [np.vstack([b[p][2] for p in pick]) for b in null]
        line = f'{name:12s} calls {sum(real[p][0] for p in pick):5d} |'
        for col, w, nm in ((0, 20, '10-30 s'), (1, 60, '30-90 s')):
            nr = np.array([ratio(z, col, w) for z in N]); mean = nr.mean(); raw = ratio(x, col, w); ends = []
            for g in (u, (u + 3) // 7):
                _, b = np.unique(g, return_inverse=True); a = np.bincount(b, x[:, col]); e = np.bincount(b, x[:, 2] * w * mean); r = rng.integers(0, len(a), (2000, len(a))); ends.append(np.percentile(a[r].sum(1) / np.maximum(e[r].sum(1), 1e-9), [2.5, 97.5]))
            line += f' {nm}: seen {x[:, col].sum():.0f} usual {x[:, 2].sum() * w:.1f} due {x[:, 2].sum() * w * mean:.1f} ratio {raw / mean:.2f} ({min(e[0] for e in ends):.2f} to {max(e[1] for e in ends):.2f}), worlds as high {np.mean(nr >= raw):.1%} |'
        print(line, flush=True)
    for p, y in enumerate(years): report(y, [p])
    if len(years) > 1:
        report('all', range(len(years)))
        if '2008' in years: report('without 2008', [p for p, y in enumerate(years) if y != '2008'])
    return parts


if __name__ == '__main__': main(sys.argv[1], sys.argv[2:])
