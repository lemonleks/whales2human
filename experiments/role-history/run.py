"""Paired next-count predictions, two local views, no cross-tag feature transfer."""

import csv
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np


def load(path, digest):
    raw = Path(path).read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != digest:
        raise ValueError(path)
    return list(csv.DictReader(raw.decode().splitlines()))


def block(day):
    return "090+091" if day in ("090", "091") else day


def setup(data, pairs):
    raw = load(data, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    links = load(
        pairs, "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
    )
    links = [r for r in links if r["table"] == "S19A"]
    ab = [r for r in links if r["tag"].endswith("a") and r["other_tag"].endswith("b")]

    def ends(r):
        return int(r["line"]), int(r["other_line"])

    degree = Counter(idx for r in ab for idx in ends(r))
    clean = [
        ends(r)
        for r in ab
        if r["click_twice"] in ("", "0")
        and r["part"] == "0"
        and all(degree[idx] == 1 for idx in ends(r))
    ]
    assert (len(ab), len(clean)) == (435, 420)
    rows = {}
    streams = defaultdict(list)
    tied = Counter()
    for line, r in enumerate(raw, 2):
        tag, rec = r["Tag"], r["REC"]
        time = D(r["TsTo"])
        n, role = int(r["nClicks"]), int(r["Whale"])
        assert time.is_finite() and tag and rec and n > 0 and role > 0
        key = (tag, rec, tag == "sw091a" and time >= 6432)
        tied[key, time] += 1
        cat = min(4, max(0, n - 4))
        rows[line] = (key, time, n, cat, role)
        if not 2 <= n <= 41:
            continue
        gaps = [D(r[f"ICI{k}"]) for k in range(1, n)]
        if any(not x.is_finite() or x < D(".015") for x in gaps):
            continue
        end = time + sum(gaps)
        if tag == "sw091a" and time < 6432 <= end:
            continue
        streams[key].append((end, time, line))
    for ls in streams.values():
        ls.sort()
    for r in links:
        i, j = ends(r)
        assert rows[i][0][0] == r["tag"] and rows[j][0][0] == r["other_tag"]
        assert rows[i][0][0][:5] == rows[j][0][0][:5]
    return clean, rows, streams, tied, [ends(r) for r in links]


def panel(data, guard, restricted):
    clean, rows, streams, tied, edges = data
    bins = Counter()
    obs = []
    used = defaultdict(set)
    for i, j in clean:
        day = rows[i][0][0][2:5]
        if restricted and (day in ("091", "133") or rows[i][2] != rows[j][2]):
            bins["restricted"] += 1
            continue
        pair = []
        for line in (i, j):
            key, s, n, cat, b = rows[line]
            prev = [(e, idx) for e, t, idx in streams[key] if e + guard < s]
            ours = [(e, idx) for e, idx in prev if rows[idx][4] == b][-10:]
            group = prev[-10:]
            if tied[key, s] != 1:
                bins["tied"] += 1
                break
            if not ours:
                bins["empty own"] += 1
                break
            if len(group) < 10:
                bins["short group"] += 1
                break
            if all(rows[idx][4] == b for e, idx in group):
                bins["only own"] += 1
                break
            pair.append(
                (
                    line,
                    cat,
                    b,
                    [rows[idx][3] for e, idx in ours],
                    s - ours[-1][0] <= 5,
                    np.array([rows[idx][3] for e, idx in group]),
                    np.array([rows[idx][4] for e, idx in group]),
                    {line} | {idx for e, idx in group + ours},
                )
            )
        if len(pair) == 2:
            obs.append((day, pair))
            for x in pair:
                used[block(day)].update(x[-1])
    assert len(obs) + sum(bins.values()) == 420
    for fold, ids in used.items():
        others = set().union(*(s for k, s in used.items() if k != fold))
        assert not ids & others
        assert not any(
            (a in ids and b in others) or (b in ids and a in others) for a, b in edges
        )
    print(
        "first exclusion a then b",
        dict(sorted(bins.items())),
        "paired",
        len(obs),
        "count disagreements",
        sum(rows[a[0]][2] != rows[b[0]][2] for d, (a, b) in obs),
    )
    return obs


def role_freq(roles, b, hit):
    a = roles[roles != b][-1]
    weight = 1 + (roles == a).astype(int)
    return weight[hit].sum() / weight.sum()


def predict(x, train):
    line, cat, b, h, recent, g, roles, ids = x
    p = 1 + np.bincount(train, minlength=5)
    o = 4 * p / p.sum() + np.bincount(h, minlength=5)
    o[h[-1]] += 2 if recent else 0.5
    own = o[cat] / o.sum()
    hit = g == cat
    blind = 0.9 * own + 0.1 * hit.mean()
    f = role_freq(roles, b, hit)
    assert f == role_freq(37 - roles, 37 - b, hit)
    # Independent categorical scalar count.
    a = next(int(r) for r in reversed(roles) if r != b)
    assert f == (sum(hit) + sum(u and v == a for u, v in zip(hit, roles))) / (
        10 + sum(roles == a)
    )
    gains = [np.log2(blind / own), np.log2((0.9 * own + 0.1 * f) / blind)]
    for mask in [np.ones(10, bool), roles != b]:
        rng = np.random.Generator(np.random.PCG64(190000 + line))
        shuffled = roles.copy()
        for k in range(199):
            shuffled[mask] = rng.permutation(roles[mask])
            q = 0.9 * own + 0.1 * role_freq(shuffled, b, hit)
            gains.append(np.log2(q / blind))
    return np.array(gains)


def aggregate(by_day):
    return np.mean([np.mean(values, axis=0) for values in by_day.values()], axis=0)


def summary(z):
    p = [(1 + np.count_nonzero(z[i : i + 199] >= z[1] - 1e-14)) / 200 for i in [2, 201]]
    return (
        f"blind-own {z[0]:+.8f} role-blind {z[1]:+.8f} p_all {p[0]:.3f} p_other {p[1]:.3f}",
        p[0],
    )


def evaluate(obs, k):
    blocks = sorted({block(d) for d, pair in obs})
    if len(blocks) < 2:
        print("no independent training block")
        return
    by_day, multi = defaultdict(list), defaultdict(list)
    detail = []
    for day, pair in obs:
        x = pair[k]
        train = [p[k][1] for d, p in obs if block(d) != block(day)]
        z = predict(x, train)
        by_day[day].append(z)
        detail.append((float(z[1]), x[0]))
        if len(set(x[6]) - {x[2]}) >= 2:
            multi[day].append(z)
    print("view", "ab"[k], "blocks", len(blocks))
    for d, values in sorted(by_day.items()):
        print(d, len(values), summary(np.mean(values, axis=0))[0])
    z = aggregate(by_day)
    score, p = summary(z)
    print(
        "all",
        score,
        "least role gain, target line",
        f"{min(detail)[0]:+.8f}",
        min(detail)[1],
    )
    if multi:
        print(
            "multiple others",
            sum(map(len, multi.values())),
            len(multi),
            "dates",
            summary(aggregate(multi))[0],
        )
    else:
        print("multiple others 0")
    cuts = {
        q: aggregate({d: v for d, v in by_day.items() if block(d) != q})[1]
        for q in blocks
    }
    print("omit block role gains", " ".join(f"{d} {v:+.8f}" for d, v in cuts.items()))
    return bool(z[1] > 0 and min(cuts.values()) > 0 and p <= 0.05)


if __name__ == "__main__":
    data = setup(*sys.argv[1:])
    for g, restrict in [
        (".205", False),
        (".605", False),
        ("2.505", False),
        (".205", True),
    ]:
        print("guard", g, "restricted", restrict)
        obs = panel(data, D(g), restrict)
        results = [evaluate(obs, k) for k in range(2)]
        if g == ".205" and not restrict:
            print(
                "primary",
                "ABSTAIN"
                if len({block(d) for d, _ in obs}) < 3
                else "PASS"
                if all(results)
                else "FAIL",
            )
