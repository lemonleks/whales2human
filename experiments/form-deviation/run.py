"""Form deviations. One decision per link component, stream histories stay local."""

import csv
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import math
import sys
import numpy as np
from scipy.special import log_softmax
from scipy.optimize import minimize


def read(path, digest):
    raw = Path(path).read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != digest:
        raise ValueError(path)
    return list(csv.DictReader(raw.decode().splitlines()))


def inputs(data, pairs, register):
    raw = read(data, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    links = read(
        pairs, "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
    )
    meta = read(
        register, "16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21"
    )
    return raw, links, meta


def setup(data, pairs, register):
    return assemble(*inputs(data, pairs, register))


def assemble(raw, links, meta):
    dates = {
        "sw" + s[5:]: r["date"]
        for r in meta
        for s in r["views"].split()
        if s.startswith("S19A:")
    }
    days = sorted(set(dates.values()))
    assert len(days) == 14
    folds = {}
    for i, day in enumerate(days):
        close = (
            i and (date.fromisoformat(day) - date.fromisoformat(days[i - 1])).days <= 3
        )
        folds[day] = folds[days[i - 1]] if close else day
    refs = {i: r for i, r in enumerate(raw, 2)}
    groups = {i: {i} for i in refs}
    for r in links:
        if r["table"] != "S19A":
            continue
        i, j = int(r["line"]), int(r["other_line"])
        assert refs[i]["Tag"] == r["tag"] and refs[j]["Tag"] == r["other_tag"]
        assert dates[r["tag"]] == dates[r["other_tag"]]
        merged = groups[i] | groups[j]
        for k in merged:
            groups[k] = merged
    # Valid onset grants, history availability and labels kept separately.
    grants = {}
    potential = defaultdict(list)
    labels = {}
    times = Counter((r["Tag"], r["REC"], D(r["TsTo"])) for r in raw)
    for i, r in refs.items():
        tag, rec, t, b = r["Tag"], r["REC"], D(r["TsTo"]), int(r["Whale"])
        assert tag and rec and t.is_finite() and b > 0
        if times[tag, rec, t] != 1 or (tag == "sw078c" and t >= 16346):
            continue
        stream = (tag, rec, tag == "sw091a" and t >= 6432)
        grants[i] = (stream, t, b)
        f = r["decision_tree_coda_type"].strip()
        labels[i] = f if f.lower() not in ("nan", "") else None
        n = int(r["nClicks"])
        if not 2 <= n <= 41:
            continue
        gaps = [D(r[f"ICI{k}"]) for k in range(1, n)]
        if any(not x.is_finite() or x < D(".015") for x in gaps):
            continue
        end = t + sum(gaps)
        if tag == "sw091a" and t < 6432 <= end or tag == "sw078c" and end >= 16346:
            continue
        potential[stream].append((end, t, i, b))
    for rows in potential.values():
        rows.sort()
    comps = [sorted(s) for i, s in groups.items() if i == min(s)]
    print(
        "records",
        len(raw),
        "components by size",
        sorted(Counter(map(len, comps)).items()),
        "dates",
        len(days),
        "blocks",
        len(set(folds.values())),
    )
    return comps, grants, potential, labels, dates, folds


def decide(grant, rows, labels, guard):
    stream, t, b = grant
    ready = [
        (end, s, j, r, labels[j])
        for end, s, j, r in rows
        if end + guard < t and labels[j]
    ]
    own = [u for u in ready if u[3] == b][-10:]
    if len(own) < 3:
        return "short own"
    other = [u for u in ready if u[3] != b]
    if not other or t - other[-1][0] > 10:
        return "no recent other"
    cue = other[-1]
    a = cue[3]

    def previous(x):
        return [r for r in ready if r[3] == a and r[0] + guard < x[1]][-10:]

    def rarity(x, prior):
        return math.log2((len(prior) + 2) / (1 + sum(r[4] == x[4] for r in prior)))

    old = previous(cue)
    if len(old) < 3:
        return "short cue history"
    vote = Counter(r[4] for r in reversed(own))
    pb = max(vote, key=vote.get)
    pa = cue[4]
    if pb == pa:
        return "same proposals"
    decoy = None
    for u in reversed([r for r in ready if r[3] == a and r[0] + guard < cue[1]]):
        history = previous(u)
        if len(history) >= 3 and cue[0] - u[0] <= 60:
            decoy = rarity(u, history)
            break
    x = [
        sum(r[4] == f for r in subset) / len(subset)
        for subset in (ready[-10:], own)
        for f in (pb, pa)
    ]
    x.extend([int(own[-1][4] == f) for f in (pb, pa)])
    x.extend(math.log1p(float(t - r[0])) for r in [cue, own[-1]])
    x.extend([rarity(cue, old), decoy])
    return (pb, pa, a, b, x)


def directions(records):
    forms = defaultdict(set)
    roles = defaultdict(set)
    days = defaultdict(set)
    for r in records:
        if r["y"] != 1:
            continue
        key = (r["day"], r["scene"])
        forms[key].add(r["forms"])
        roles[key].add(r["roles"])
        days[r["day"]].add(r["forms"])

    def reversed_pairs(d):
        return {
            key for key, edges in d.items() if any((v, u) in edges for u, v in edges)
        }

    fs, rs = reversed_pairs(forms), reversed_pairs(roles)
    print("  reciprocal form dates/scenes", sorted(reversed_pairs(days)), len(fs))
    print("  reciprocal role dates/scenes", sorted({d for d, s in rs}), len(rs))
    print("  form scenes", sorted(k[1][1] for k in fs))
    print("  role scenes", sorted(k[1][1] for k in rs))
    return len(fs)


def panel(setup, guard, pick):
    comps, grants, potential, labels, dates, folds = setup
    funnel = Counter()
    selected = []
    for group in comps:
        i = group[pick]
        if i not in grants:
            funnel["invalid target"] += 1
            continue
        stream, t, b = grants[i]
        rows = potential[stream]
        decision = decide(grants[i], rows, labels, guard)
        # Recompute after replacing the target by a deliberately unusable label.
        label = labels[i]
        labels[i] = None
        assert decide(grants[i], rows, labels, guard) == decision
        labels[i] = label
        if isinstance(decision, str):
            funnel[decision] += 1
            continue
        pb, pa, a, b, x = decision
        if not label:
            funnel["missing outcome"] += 1
            continue
        day = dates[stream[0]]
        selected.append(
            dict(
                line=i,
                day=day,
                scene=stream[:2],
                block=folds[day],
                forms=(pb, pa),
                roles=(a, b),
                x=x,
                y=0 if label == pb else 1 if label == pa else 2,
            )
        )
    print("guard", guard, "anchor", "smallest" if pick == 0 else "largest")
    print(
        "first exclusions",
        sorted(funnel.items()),
        "missing labels at disagreement",
        funnel["missing outcome"],
    )
    assert len(selected) + sum(funnel.values()) == len(comps)
    sample = [r for r in selected if r["x"][-1] is not None]
    for data in (selected, sample):
        counts = Counter(r["y"] for r in data)
        print(
            "labelled" if data is selected else "with decoy",
            len(data),
            "B A other",
            *[counts[k] for k in range(3)],
            "departures",
            counts[1] + counts[2],
            "days",
            len({r["day"] for r in data}),
            "scenes",
            len({r["scene"] for r in data}),
        )
        reciprocal = directions(data)
    return sample, reciprocal


def fit(train, targets, test):
    mu, sd = train.mean(0), train.std(0)
    keep = np.ptp(train, axis=0) > 0

    def scaled(x):
        return np.column_stack((np.ones(len(x)), (x[:, keep] - mu[keep]) / sd[keep]))

    x = scaled(train)
    z = scaled(test)
    truth = np.eye(3)[targets]

    def evaluate(w):
        logits = x @ w.reshape(3, -1).T
        logp = log_softmax(logits, axis=1)
        loss = -np.sum(logp * truth) + 0.5 * w @ w
        g = ((np.exp(logp) - truth).T @ x).ravel() + w
        return loss, g, np.exp(logp)

    w = np.zeros(3 * x.shape[1])
    for step in range(100):
        loss, g, p = evaluate(w)
        if max(abs(g)) < 1e-8:
            break
        v = p[:, :, None] * (np.eye(3)[None, :, :] - p[:, None, :])
        h = np.einsum("ni,nab,nj->aibj", x, v, x).reshape(len(w), len(w)) + np.eye(
            len(w)
        )
        delta = np.linalg.solve(h, g)
        rate = 1.0
        while evaluate(w - rate * delta)[0] > loss + 1e-12:
            rate /= 2
            if rate < 1e-12:
                raise ArithmeticError("no descent")
        w -= rate * delta
    assert max(abs(g)) < 1e-6
    # Second optimizer, no supplied Hessian.
    alt = minimize(
        lambda a: evaluate(a)[:2],
        np.zeros_like(w),
        method="BFGS",
        jac=True,
        options={"gtol": 1e-8},
    )
    pred = log_softmax(z @ w.reshape(3, -1).T, axis=1)
    check = log_softmax(z @ alt.x.reshape(3, -1).T, axis=1)
    return pred, max(abs(g)), np.max(abs(pred - check))


def evaluate(data, reciprocal):
    groups = sorted({r["block"] for r in data})
    if len(groups) < 2:
        print("ABSTAIN no training")
        return
    actual = np.array([r["y"] for r in data])
    vals = np.array([r["x"] for r in data])
    held = defaultdict(list)
    checks = []
    examples = []
    for block in groups:
        take = np.array([r["block"] == block for r in data])
        loss = []
        for cols in (list(range(8)), list(range(9)), [*range(8), 9]):
            x = vals[:, cols]
            lp, grad, diff = fit(x[~take], actual[~take], x[take])
            checks.append((grad, diff))
            loss.append(-lp[np.arange(take.sum()), actual[take]] / math.log(2))
        for idx, out in zip(np.flatnonzero(take), np.array(loss).T, strict=True):
            held[data[idx]["day"]].append(out)
            examples.append((out[1] - out[0], data[idx]["line"]))
    assert max(x[1] for x in checks) < 1e-5
    print(
        "blocks",
        len(groups),
        "max gradient < 1e-6 and alternative max log probability difference < 1e-5",
    )
    print(
        "largest true minus baseline loss, line",
        f"{max(examples)[0]:+.6f}",
        max(examples)[1],
    )

    def disp(a):
        return " ".join(f"{z:.8f}" for z in a)

    print("date n baseline true decoy")
    means = {d: np.mean(v, axis=0) for d, v in held.items()}
    for d in sorted(means):
        print(d, len(held[d]), disp(means[d]))
    verdict = True
    for omit in [None] + groups:
        drop = {r["day"] for r in data if r["block"] == omit}
        avg = np.mean([v for d, v in means.items() if d not in drop], axis=0)
        print("omit", omit, disp(avg))
        verdict &= avg[1] < min(avg[0], avg[2])
    print(
        "ABSTAIN"
        if len(groups) < 3 or not reciprocal
        else "PASS"
        if verdict
        else "FAIL"
    )


if __name__ == "__main__":
    dataset = setup(*sys.argv[1:])
    for g, pick in [(".205", 0), (".205", -1), (".605", 0)]:
        evaluate(*panel(dataset, D(g), pick))
