"""Reassign signed count discrepancies, preserving chains and clean REC pools."""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
from statistics import mean
from math import log
import numpy as np

TABLE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
PAIRS = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
DAYS = ["119", "078", "090", "091", "133"]
BLOCK = np.array([0, 1, 2, 2, 3])
FRACTIONS = [0, 2, 5, 10, 20]


def rows(path, digest):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(path)
    with path.open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


def prepare(table, path):
    rec = defaultdict(list)
    sample = {}
    for i, r in enumerate(rows(table, TABLE), 2):
        tag = r["Tag"]
        if tag[2:5] not in DAYS or tag[-1] not in "ab":
            continue
        n = int(r["nClicks"])
        t = D(r["TsTo"])
        duration = D(r["Duration"])
        sample[i] = (tag, r["REC"], t, n, duration)
        rec[tag, r["REC"]].append(i)
    order = {}
    tied = set()
    attributes = {}
    for seq in rec.values():
        seq.sort(key=lambda i: (sample[i][2], i))
        mult = Counter(sample[i][2] for i in seq)
        for k, i in enumerate(seq):
            tag, r, t, n, d = sample[i]
            if mult[t] > 1:
                tied.add(i)
            order[i] = k
            position = (
                "singleton"
                if len(seq) == 1
                else "first"
                if k == 0
                else "last"
                if k == len(seq) - 1
                else "interior"
            )
            overlap = any(
                max(t, sample[j][2]) < min(t + d, sample[j][2] + sample[j][4])
                for j in seq
                if j != i
            )
            gap = "unknown" if n < 2 else "fast" if d / (n - 1) < D(".100") else "slow"
            attributes[i] = (gap, "overlap" if overlap else "alone", position)
    links = []
    degree = Counter()
    for r in rows(path, PAIRS):
        d = r["tag"][2:5]
        if (
            r["table"] != "S19A"
            or d not in DAYS
            or (r["tag"], r["other_tag"]) != ("sw" + d + "a", "sw" + d + "b")
        ):
            continue
        a, b = int(r["line"]), int(r["other_line"])
        for i, col in ((a, ""), (b, "other_")):
            assert (
                sample[i][0] == r[col + "tag"]
                and sample[i][3] == int(r[col + "clicks"]) > 0
            )
        degree.update((a, b))
        links.append((a, b, int(r["part"]) == 0 and r["click_twice"] in ("", "0")))
    clean = [(a, b) for a, b, ok in links if ok and degree[a] == degree[b] == 1]
    assert (len(links), len(clean)) == (435, 420)

    def delta(a, b):
        return sample[a][3] - sample[b][3]

    for name, pairs in [("all", links), ("clean", clean)]:
        print(
            name,
            len(pairs),
            "a-b",
            sorted(Counter(delta(a, b) for a, b, *_ in pairs).items()),
        )
        for d in DAYS:
            values = [delta(a, b) for a, b, *_ in pairs if sample[a][0][2:5] == d]
            print(d, sum(v != 0 for v in values), "/", len(values))
    for k in (0, 1):
        for level, labels in enumerate(
            [
                ["fast", "slow", "unknown"],
                ["alone", "overlap"],
                ["first", "interior", "last", "singleton"],
            ]
        ):
            for label in labels:
                vals = [delta(*z) for z in clean if attributes[z[k]][level] == label]
                print("ab"[k], label, sum(v != 0 for v in vals), "/", len(vals))

    def key(pair):
        i = pair[0]
        tag, r, t, _, _ = sample[i]
        return DAYS.index(tag[2:5]), r, t, i

    def follows(first, second):
        return all(
            i not in tied
            and j not in tied
            and sample[i][:2] == sample[j][:2]
            and order[j] == order[i] + 1
            for i, j in zip(first, second)
        )

    pools = defaultdict(list)
    chains = []
    for item in sorted(clean, key=key):
        b = item[1]
        pools[sample[b][:2]].append(b)
        if not chains or not follows(chains[-1][-1], item):
            chains.append([])
        chains[-1].append(item)
    chains = [c for c in chains if len(c) >= 2]
    # Check every admissible transition by an independent Cartesian scan.
    edges = {(v, w) for v in clean for w in clean if follows(v, w)}
    assert edges == {(v, w) for c in chains for v, w in zip(c, c[1:])}
    flat = [z for c in chains for z in c]
    days = np.array([key(z)[0] for z in flat])
    first = np.cumsum([0] + [len(c) for c in chains[:-1]])
    next_slot = np.setdiff1d(np.arange(len(flat)), first)
    observed = np.array([[sample[a][3], sample[b][3]] for a, b in flat])
    reference = [
        np.array(
            [sample[j][3] for j in sorted(pools[sample[b][:2]], key=lambda j: order[j])]
        )
        for a, b in flat
    ]
    chunks = [[] for _ in DAYS]
    for begin, c in zip(first, chains):
        active = []
        for j in range(begin, begin + len(c)):
            if observed[j, 0] != observed[j, 1]:
                active = []
            else:
                if not active or len(active) == 3:
                    active = []
                    chunks[days[j]].append(active)
                active.append(j)
    for k, d in enumerate(DAYS):
        print(
            d,
            "chains slots edges",
            int(np.sum(days[first] == k)),
            int(np.sum(days == k)),
            int(np.sum(days[next_slot] == k)),
        )
    return observed, days, next_slot, reference, chunks


def scores(series, days, targets):
    """Trials x positions -> trials x supported dates, refit on every trial."""
    n = len(series)
    bins = np.clip(series - 4, 0, 4)
    code = bins[:, targets - 1] * 5 + bins[:, targets] + 25 * np.arange(n)[:, None]
    hist = np.stack(
        [
            np.bincount(code[:, days[targets] == k].ravel(), minlength=n * 25).reshape(
                n, 5, 5
            )
            for k in range(len(DAYS))
        ],
        axis=1,
    )
    results = []
    for k in sorted(set(days[targets])):
        train = hist[:, BLOCK != BLOCK[k]].sum(1)
        cond = train + 0.5
        cond /= cond.sum(axis=2, keepdims=True)
        base = train.sum(1, keepdims=True) + 0.5
        base /= base.sum(axis=2, keepdims=True)
        test = hist[:, k]
        results.append((test * np.log(cond / base)).sum((1, 2)) / test.sum((1, 2)))
    return np.stack(results, axis=1)


def direct(series, days, targets):
    """Slow edge lists and probability ratios, with no histogram arrays."""
    seq = [max(4, min(8, int(v))) for v in series]
    pairs = [(days[i], seq[i - 1], seq[i]) for i in targets]
    for d in sorted(set(days[targets])):
        train = [(x, y) for day, x, y in pairs if BLOCK[day] != BLOCK[d]]
        c = Counter(train)
        old = Counter(x for x, y in train)
        new = Counter(y for x, y in train)
        yield mean(
            log((2 * c[x, y] + 1) / (2 * old[x] + 5))
            - log((2 * new[y] + 1) / (2 * len(train) + 5))
            for day, x, y in pairs
            if day == d
        )


def simulate(observed, days, targets, reference, chunks):
    delta = observed[:, 0] - observed[:, 1]
    indices = [np.flatnonzero(days == d) for d in range(len(DAYS))]
    agree = [sum(map(len, s)) for s in chunks]
    assert sum(agree) == sum(delta == 0)
    print("chain deltas", sorted(Counter(delta.tolist()).items()))
    print("agree by day", agree)
    for f in FRACTIONS:
        print(f, "budgets", [(f * n + 50) // 100 for n in agree])
    pools = np.zeros((len(reference), max(map(len, reference))), int)
    for j, p in enumerate(reference):
        pools[j, : len(p)] = p
    sizes = np.array(list(map(len, reference)))
    truth = np.empty((2, 1000, len(delta)), dtype=int)
    raw = np.empty((len(FRACTIONS), 2, 1000, len(delta)), dtype=int)
    for trial in range(1000):
        rng = np.random.Generator(np.random.PCG64(189000 + trial))
        draw = pools[np.arange(len(reference)), rng.integers(sizes)]
        truth[:, trial] = draw
        for j in targets[rng.random(len(targets)) < 0.25]:
            truth[1, trial, j] = truth[1, trial, j - 1]
        for k, f in enumerate(FRACTIONS):
            placed, moved = raw[k, :, trial]
            placed[:] = delta
            for ids, pieces, n in zip(indices, chunks, agree):
                remaining = (f * n + 50) // 100
                if remaining:
                    for m in rng.permutation(len(pieces)):
                        chosen = pieces[m][:remaining]
                        placed[chosen] = 2 * rng.integers(2) - 1
                        remaining -= len(chosen)
                        if not remaining:
                            break
                assert not remaining
                moved[ids] = rng.permutation(placed[ids])
    for ids in indices:
        assert np.array_equal(
            np.sort(raw[:, 0][:, :, ids], axis=2), np.sort(raw[:, 1][:, :, ids], axis=2)
        )
    return truth, raw


def summary(x, threshold=None):
    v = [x.mean(), *np.percentile(x, [5, 50, 95], method="linear")]
    if threshold is not None:
        v.append(np.mean(x >= threshold))
    return " ".join(f"{z:.7f}" for z in v)


def main(path, links):
    obs, days, targets, pools, chunks = prepare(path, links)

    def evaluate(x):
        sc = scores(x, days, targets)
        for j in set((0, len(x) // 2, len(x) - 1)):
            np.testing.assert_allclose(
                sc[j], list(direct(x[j], days, targets)), atol=1e-12, rtol=0
            )
        return sc

    supported = np.unique(days[targets])
    observed = evaluate(obs.T)
    for col, name in enumerate("ab"):
        vals = observed[col]
        print(
            name,
            "date gains",
            [(DAYS[k], round(float(v), 7)) for k, v in zip(supported, vals)],
        )
        print(
            name,
            "mean",
            round(float(vals.mean()), 7),
            "drop held blocks",
            [
                (int(b), round(float(vals[BLOCK[supported] != b].mean()), 7))
                for b in np.unique(BLOCK[supported])
            ],
        )
    cutoff = observed[0].mean()
    truths, raw = simulate(obs, days, targets, pools, chunks)
    print("mean p05 median p95 [fraction >= observed a for gains]")
    for f, edits in zip(FRACTIONS, raw):
        for label, u in zip(["placed", "relocated"], edits):
            count = np.sum((u[:, targets] != 0) & (u[:, targets - 1] != 0), axis=1)
            print(f, label, "adjacent edits", summary(count))
    medians = []
    for name, x in zip(["independent", "copy25"], truths):
        clean = evaluate(x).mean(1)
        medians.append(np.median(clean))
        print(name, "clean", summary(clean, cutoff))
        for f, edits in zip(FRACTIONS, raw):
            gains = []
            for label, u in zip(["placed", "relocated"], edits):
                flip = x + u < 1
                edited = x + np.where(flip, -u, u)
                assert np.all(edited > 0)
                if label == "placed":
                    y = np.where(obs[:, 0] == obs[:, 1], edited, x)
                    assert np.all((edited != y) == (obs[:, 0] != obs[:, 1]))
                    assert np.all(np.abs(edited - y) == np.abs(obs[:, 0] - obs[:, 1]))
                g = evaluate(edited).mean(1)
                gains.append(g)
                print(name, f, label, summary(g, cutoff), "reversals", int(flip.sum()))
            diff = gains[0] - gains[1]
            print(name, f, "paired delta", summary(diff))
            if name == "independent" and f == 0:
                rate = np.mean(gains[0] >= cutoff)
                advantage = np.median(diff)
    abstain = (
        len(set(BLOCK[supported])) < 3
        or np.all(obs[:, 0] == obs[:, 1])
        or medians[1] <= medians[0]
    )
    passed = cutoff > 0 and rate >= 0.05 and advantage > 0
    print(
        "positive gain, rate >= .05, advantage > 0",
        bool(cutoff > 0),
        bool(rate >= 0.05),
        bool(advantage > 0),
    )
    print("verdict", "abstain" if abstain else "pass" if passed else "fail")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
