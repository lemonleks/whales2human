"""Audit support of the fixed T-3839 comparison, see dive-plan.md."""

import sys
from collections import Counter, defaultdict
from itertools import groupby, pairwise, product

import numpy as np
import score

WORDS = set(product((0, 1), repeat=6))


def cue(word):
    return sum(a * b for a, b in pairwise(word))


def sender(word):
    lags = [i for i, bit in enumerate(reversed(word)) if bit]
    return len(lags), min(lags, default=6), sum(lags)


def receiver(word):
    return sum(word), word[-1]


def coherent(domains):
    """Prune six-bit words lacking a prefix or suffix path on the same tag."""
    keep = {i: set(words) for i, words in domains.items()}
    for backwards in (False, True):
        for i, j in pairwise(sorted(keep, reverse=backwards)):
            gap = abs(i - j)
            if gap >= 6:
                continue
            tails = {w[:-gap] if backwards else w[gap:] for w in keep[i]}
            keep[j] = {w for w in keep[j] if (w[gap:] if backwards else w[:-gap]) in tails}
            assert keep[j]
    return keep


def placements(d):
    """Yield all distinct rigid placements inside each complete marked dive."""
    flags = d["BUZZ_pres"]
    for deep, rows in groupby(range(len(flags)), key=lambda i: d["depth_first"][i] >= 10):
        if not deep:
            continue
        seq = list(rows)
        lo, hi = seq[0], seq[-1] + 1
        if not score.contiguous(d, lo - 1, hi):
            continue
        block = slice(lo - 1, hi + 1)
        if not d["valid"][block].all() or not np.isin(flags[block], [0, 1]).all():
            continue
        if flags[lo - 1] or flags[hi] or not flags[lo:hi].any():
            continue
        original = tuple(map(int, flags[lo:hi]))
        core = original[original.index(1) : len(original) - original[::-1].index(1)]
        pad = len(original) - len(core)
        moves = {
            (0,) * n + pattern + (0,) * (pad - n)
            for pattern in (core, core[::-1])
            for n in range(pad + 1)
        }
        moves.remove(original)
        yield lo, hi, moves


def before_dose(raw, counts):
    # Alternating dummy bits pass the 2..4 screen everywhere, without filling holes.
    # Only the sender row locators are used. Assert completeness against parent counts.
    alt = raw["BUZZ_pres"].copy()
    for tag in sum(score.PAIRS, ()):
        ix = np.flatnonzero(raw["tag"] == tag)
        ix = ix[np.argsort(raw["datetime"][ix])]
        alt[ix] = np.where(np.isin(alt[ix], [0, 1]), np.arange(len(ix)) % 2, alt[ix])
    pool, _ = score.select(dict(raw, BUZZ_pres=alt))
    assert Counter(e["b"] for e in pool) == {b: v["scored"] + v["dose"] for b, v in counts.items()}
    return pool


def audit_tag(d, sent, received, pool, dose_only):
    pos = {row: i for i, row in enumerate(d["row"])}
    flags = tuple(d["BUZZ_pres"])
    a = {pos[e["arow"]]: e for e in sent}
    b = {pos[e["brow"]] - 1 for e in received}
    assert len(a) == len(sent)
    domains = {}
    observed = defaultdict(set)
    for i, e in a.items():
        w = flags[i - 5 : i + 1]
        assert sender(w) == (e["k"], e["age"], round(e["x"][21] * e["k"]))
        assert cue(w) == e["cue"]
        key = sender(w)
        observed[key].add(e["cue"])
        domains[i] = {u for u in WORDS if (sum(u) == key[0] if dose_only else sender(u) == key)}
    single = domains.copy()
    together = coherent(domains)
    for i in b:
        allowed = {u for u in WORDS if receiver(u) == receiver(flags[i - 5 : i + 1])}
        domains[i] = domains.get(i, WORDS) & allowed
    both = coherent(domains)
    for i, e in a.items():
        group = observed[sender(flags[i - 5 : i + 1])]
        e["observed"] = len(group) > 1
        e["support"] = [{cue(w) for w in level[i]} for level in (single, together, both)]
        assert group <= e["support"][0]
        assert e["cue"] in e["support"][-1]

    # A rejected window may not enter. No other eligibility field can change.
    rejected = {pos[e["arow"]] for e in pool} - a.keys()
    assert all(sum(flags[i - 5 : i + 1]) not in (2, 3, 4) for i in rejected)
    stats = Counter()
    changes = []
    for lo, hi, moves in placements(d):
        stats["dives"] += 1
        stats["moves"] += len(moves)
        touched = [i for i in domains if lo <= i < hi + 5]
        excluded = [i for i in rejected if lo <= i < hi + 5]
        for move in moves:
            trial = flags[:lo] + move + flags[hi:]
            if any(trial[i - 5 : i + 1] not in both[i] for i in touched):
                continue
            if any(2 <= sum(trial[i - 5 : i + 1]) <= 4 for i in excluded):
                continue
            stats["kept"] += 1
            changed = {
                a[i]["brow"]: cue(trial[i - 5 : i + 1])
                for i in touched
                if i in a and cue(trial[i - 5 : i + 1]) != a[i]["cue"]
            }
            if changed:
                changes.append(changed)
    return stats, changes


def evaluate(rows, changes, stripped):
    if stripped:
        rows = [dict(e, own=e["own"][:8], x=np.r_[e["x"][:8], e["x"][11:-3]]) for e in rows]
    print("without flags" if stripped else "historical")
    print("pair own joint full lower upper slope wins losses ties dive_min dive_max")
    dates, shifts = [], [0.0]
    for p in range(4):
        train = [e for e in rows if e["pair"] != p]
        test = [e for e in rows if e["pair"] == p]
        own, _ = score.fit(train, "own")
        joint, _ = score.fit(train, "base")
        full, beta = score.fit(train, "full")
        sizes = Counter(e["b"] for e in test)
        assert len(sizes) == 2
        loss = np.zeros(5)
        wins = misses = 0
        delta = {}
        for e in test:
            weight = 1 / (2 * sizes[e["b"]])
            r = full(e) - e["y"]
            errors = {q: (r + beta * (q - e["cue"])) ** 2 for q in e["support"][-1]}
            delta[e["brow"]] = {q: weight * (v - r * r) for q, v in errors.items()}
            base = (joint(e) - e["y"]) ** 2
            wins += int(base - r * r > 1e-12)
            misses += int(r * r - base > 1e-12)
            loss += weight * np.array(
                [(own(e) - e["y"]) ** 2, base, r * r, min(errors.values()), max(errors.values())]
            )
        effects = [0.0] + [sum(delta[i][q] for i, q in move.items()) for move in changes[p]]
        shifts.extend(v / 4 for v in effects)
        dates.append(loss)
        print(
            p,
            *(f"{v:.9f}" for v in (*loss, beta)),
            wins,
            misses,
            len(test) - wins - misses,
            *(f"{loss[2] + v:.9f}" for v in (min(effects), max(effects))),
        )
    avg = np.mean(dates, axis=0)
    print(
        "mean",
        *(f"{v:.9f}" for v in avg),
        "gain %",
        f"{100 * (1 - avg[2] / avg[1]):.6f}",
        "dive range",
        *(f"{avg[2] + v:.9f}" for v in (min(shifts), max(shifts))),
    )
    savings = np.array([v[1] - v[2] for v in dates])
    print("omit one savings", *(f"{v:.9f}" for v in (sum(savings) - savings) / 3))


def run(data, ref, **mode):
    raw = score.load(data, ref, **mode)
    rows, counts = score.select(raw)
    pool = before_dose(raw, counts)
    print(next(iter(mode), "repaired"), len(rows), "before dose", len(pool))
    for dose_only in (False, True):
        compare(raw, rows, pool, dose_only)


def compare(raw, rows, pool, dose_only):
    changes = defaultdict(list)
    print("dose only" if dose_only else "fixed timing")
    print("pair n zero observed single A both dives moves kept affected max_single_move")
    for p, pair in enumerate(score.PAIRS):
        totals = Counter()
        for tag in pair:
            stats, edits = audit_tag(
                score.tag_rows(raw, tag),
                [e for e in rows if e["a"] == tag],
                [e for e in rows if e["b"] == tag],
                [e for e in pool if e["a"] == tag],
                dose_only,
            )
            totals.update(stats)
            changes[p].extend(edits)
        group = [e for e in rows if e["pair"] == p]
        print(
            p,
            len(group),
            sum(e["cue"] == 0 for e in group),
            sum(e["observed"] for e in group),
            *(sum(len(e["support"][j]) > 1 for e in group) for j in range(3)),
            totals["dives"],
            totals["moves"],
            totals["kept"],
            len({i for move in changes[p] for i in move}),
            max(map(len, changes[p]), default=0),
        )
    if dose_only:
        # Last bit, age and mean lag precede lead seconds and the three flags.
        rows = [dict(e, x=np.delete(e["x"], [19, 20, 21])) for e in rows]
    else:
        evaluate(rows, changes, False)
    evaluate(rows, changes, True)


if __name__ == "__main__":
    for options in ({}, {"original": True}, {"omit": True}):
        run(*sys.argv[1:], **options)
