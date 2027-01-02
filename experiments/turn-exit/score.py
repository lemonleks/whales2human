"""T01 / #5537. Score W02 anchors and search for positive continuations."""
import argparse
import csv
import hashlib
import itertools
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from runpy import run_path
from statistics import mean, median
from typing import NamedTuple

from scipy.io import loadmat

EX = Path(__file__).resolve().parents[1]
TOOLS = EX.parent / "tools"
S = 1_000_000
OFFSETS = {("sw119a", "sw119b"): -1870161000, ("sw078a", "sw078c"): -2466838000,
           ("sw090a", "sw090b"): -1449714000}
OFFSETS.update({(b, a): -v for (a, b), v in list(OFFSETS.items())})


def table(path, sha=None):
    if sha and hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != sha:
        raise ValueError(f"Changed input: {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


class Call(NamedTuple):
    line: int
    tag: str
    role: int
    start: int
    end: int
    fifth: int | None
    short: bool


def us(x):
    return round(Decimal(x) * S)


def read_call(n, row):
    t = us(row["TsTo"])
    gaps = [us(row[f"ICI{i}"]) for i in range(1, int(row["nClicks"]))]
    fifth = t + sum(gaps[:4]) if len(gaps) >= 4 else None
    return Call(n, row["REC"][:6], int(row["Whale"]), t, t + sum(gaps),
                fifth, any(g < 15_000 for g in gaps))


def predict(a, stream, shift=0):
    # No use of the anchor's end, the outcome, or any future role.
    on = a.start - shift
    prior = any(b.role != 1 and on - 10*S <= b.start < on for b in stream)
    return prior, prior and a.fifth - a.start >= S // 2


def starts(a, stream, shift=0):
    t = a.fifth - shift
    return [b for b in stream if b.role != 1 and t < b.start <= t + 10*S]


def chains(a, stream, bad, margin=150_000, consecutive=False):
    """All extensions of each length, from the anchor through B, A, B."""
    previous = [(a,)] if a.line not in bad else []
    for step in (1, 2, 3):
        current = []
        for chain in previous:
            prev = chain[-1]
            for b in stream:
                if (b.start, b.line) <= (prev.start, prev.line):
                    continue
                if b.start > a.fifth + 10*S:
                    break
                role_ok = (b.role == 1) == (step == 2) and (step < 3 or b.role == chain[1].role)
                if (role_ok and b.start >= prev.end + margin and b.end <= a.fifth + 10*S
                        and b.line not in bad):
                    current.append(chain + (b,))
                if consecutive:
                    break
        yield current
        previous = current


def key(chain):
    return chain[-1].end, tuple(c.line for c in reversed(chain))


def prior_same(chain, stream, bad):
    a, b = chain[:2]
    return any(c.line not in bad and c.role == b.role and
               a.start - 10*S <= c.end <= a.start - 150_000 for c in stream)


def reciprocal(a, b, copies, bad, reasons):
    for tag in sorted(copies[a.line].keys() & copies[b.line].keys()):
        aa, bb = copies[a.line][tag], copies[b.line][tag]
        if len(aa) != 1 or len(bb) != 1:
            reasons.append((a.line, b.line, tag, "ambiguous"))
            continue
        x, y = aa[0], bb[0]
        offset = OFFSETS.get((a.tag, tag))
        if x.line in bad or y.line in bad or x.role == 1 or y.role != 1:
            reason = "label/screen"
        elif any(c.tag == "sw078c" and c.start >= 16346*S for c in (a, b, x, y)):
            reason = "clock skip"
        elif offset is None or max(abs(x.start-a.start-offset), abs(y.start-b.start-offset)) > S:
            reason = "offset"
        elif y.start <= x.end:
            reason = "order"
        else:
            reason = "supported"
            yield x, y
        reasons.append((a.line, b.line, tag, reason))


def pressure(data, events, verify):
    limits = run_path(str(TOOLS / "s06.py"))
    samples = {}
    for year, tag in sorted({(r["date"][2:4], r["tag"]) for r in events}):
        code = f"sw{year}_{tag[2:]}"
        name = f"S06/{code}prh10.mat"
        verify(name, data / name)
        mat = loadmat(data / name, squeeze_me=True, variable_names=["p", "fs"])
        if mat["fs"] != 10:
            raise ValueError(f"unexpected rate for {tag}")
        samples[tag] = (code, mat["p"])

    def depth(tag, t):
        code, p = samples[tag]
        i = t // 100_000
        if not 4 <= i < len(p) or i >= limits["END"].get(code, float("inf")) * 10:
            return None
        if any(i >= round(lo*10) and i-4 <= round(hi*10)
               for lo, hi in limits["FAULTS"].get(code, ())):
            return None
        if tag == "sw078c" and i-4 < 163460 <= i:
            return None
        return float(median(p[i-4:i+1]))

    return depth


def speed(c, depth):
    p, q = (depth(c.tag, c.start - i*S) for i in (6, 1))
    return None if p is None or q is None else (q-p) / 5


def fmt(x):
    return "NA" if x is None else f"{x:.2f}"


def scores(rows, title):
    groups = defaultdict(list)
    for date, (h, f), y in rows:
        groups[date].append((int(h == y), int(f == y)))
    print(title, "date n history_hits closing_hits gain_hits loss_hits ties")
    gains = []
    for date, cases in sorted(groups.items()):
        h, f = map(sum, zip(*cases))
        gains.append(Fraction(f-h, len(cases)))
        print(date, len(cases), h, f, cases.count((0, 1)), cases.count((1, 0)),
              sum(x == y for x, y in cases))
    avg = mean(gains)
    flips = [sum(x) for x in itertools.product(*[(g, -g) for g in gains])]
    deleted = [(sum(gains) - g) / (len(gains)-1) for g in gains]
    print("total", len(rows), *(sum(p[k] == y for _, p, y in rows) for k in (0, 1)),
          "date gain", f"{float(avg):+.5f}", "delete range",
          f"{float(min(deleted)):+.5f}", f"{float(max(deleted)):+.5f}",
          "flips", f"{sum(x >= sum(gains) for x in flips)}/{len(flips)}",
          "changed days", len({d for d, (h, f), y in rows if h != f}))


def run(data):
    verify = run_path(str(EX / "check_inputs.py"))["verify"]
    events = table(EX / "dive-events.csv",
                   "12b3e74147c3ee497712ee967bd9b88346ae4936aa61e3519be10cac7efb1429")
    pairs = table(TOOLS / "coda-pairs.csv",
                  "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    name = "S01/sperm-whale-dialogues.csv"
    verify(name, data / name)
    inputs = table(data / name)
    calls = {i: read_call(i, row) for i, row in enumerate(inputs, 2)}
    copies = defaultdict(lambda: defaultdict(list))
    for pair in pairs:
        if pair["table"] == "dialogues":
            a, b = (calls[int(pair[k])] for k in ("line", "other_line"))
            copies[a.line][b.tag].append(b)
            copies[b.line][a.tag].append(a)
    disputed = {i for i in calls if calls[i].role == 1 and
                any(c.role == 1 for other in copies[i].values() for c in other)}
    bad = disputed | {52, 129, 3514} | {c.line for c in calls.values() if c.short}
    depth = pressure(data, events, verify)
    results, strata, tally = defaultdict(list), defaultdict(lambda: [[], []]), Counter()
    checks, second, reasons = defaultdict(Counter), [], []
    print("date tag line fast down away prior starts overlap v m0 m10 "
          "screened_AB ABA ABAB (* prior same number) reciprocal_pairs")
    anchors = {int(row["dialogue_row"]) for row in events}
    if any(other.line in anchors for i in anchors for group in copies[i].values() for other in group):
        raise ValueError("Two selected openings describe one call")
    later = set()
    for row in events:
        date, tag = row["date"], row["tag"]
        a = calls[int(row["dialogue_row"])]
        fast, down, away = (int(row[k]) for k in ("fast", "descending", "away"))
        assert a.tag == tag and a.role == 1 and (a.fifth - a.start < S//2) == fast
        stream = sorted((c for c in calls.values() if c.tag == tag), key=lambda c: (c.start, c.line))
        for shift in (0, 30*S):
            results[shift].append((date, predict(a, stream, shift), bool(starts(a, stream, shift))))
        prior = int(predict(a, stream)[0])
        outcome = starts(a, stream)
        later.update(b.line for b in outcome)
        overlap = sum(b.role != 1 and b.start <= a.fifth <= b.end for b in stream)
        strata[tag, down, prior][fast].append(int(bool(outcome)))
        group = "fast-away" if fast and away else "fast-back" if fast else "slow"
        zv = [depth(tag, a.fifth + s*S) for s in (-1, 9, 0, 10, 1, 11)]
        stable = all(z is not None and z > 10 for z in zv)
        for k, v in (("n", 1), ("prior", prior), ("B", bool(outcome)), ("starts", len(outcome)),
                     ("in_progress", bool(overlap)), ("bad_anchor", a.line in bad),
                     ("double_wearer", a.line in disputed), ("deep_all", stable)):
            checks[group][k] += v
        selected = []
        for name, reject, gap, literal, drop in [
                ("raw", set(), 150000, False, False), ("screen", bad, 150000, False, False),
                ("wide", bad, 500000, False, False), ("literal", bad, 150000, True, False),
                ("omit061b", bad, 150000, False, True), ("all", bad, 500000, True, True)]:
            if drop and tag == "sw061b":
                continue
            tally[group, name, 0] += 1
            for n, seqs in enumerate(chains(a, stream, reject, gap, literal), 1):
                tally[group, name, n] += bool(seqs)
                if name != "screen":
                    continue
                if n == 1:
                    candidates = seqs
                label = "-"
                if seqs:
                    chosen = min(seqs, key=key)
                    label = "/".join(str(c.line) for c in chosen[1:])
                    if prior_same(chosen, stream, bad):
                        label += "*"
                        checks[group][f"prior_{n}"] += 1
                    if n == 2:
                        checks[group]["deep_ABA"] += stable
                selected.append(label)
        linked = []
        for _, b in candidates:
            for x, y in reciprocal(a, b, copies, bad, reasons):
                linked.append(str(b.line))
                second.append((a.line, b.line, x.tag, x.line, y.line, fmt(speed(x, depth)),
                               fmt(depth(x.tag, x.start)), fmt(depth(y.tag, y.start))))
        checks[group]["linked"] += bool(linked)
        print(date, tag, a.line, fast, down, away, prior, len(outcome), overlap,
              fmt(speed(a, depth)), fmt(zv[2]), fmt(zv[3]), *selected, ",".join(linked) or "-")

    print("index / later B rows and listed clicks", len(anchors),
          sum(int(inputs[i-2]["nClicks"]) for i in anchors), len(later),
          sum(int(inputs[i-2]["nClicks"]) for i in later))
    for shift, rows in results.items():
        scores(rows, "actual" if not shift else "30s earlier")
    diffs = []
    for k, (slow, fast) in sorted(strata.items()):
        if slow and fast:
            diffs.append(mean(fast) - mean(slow))
            print("mixed tag/down/prior", *k, "fast", sum(fast), len(fast), "slow", sum(slow), len(slow))
    print("mixed/strata", len(diffs), len(strata), "mean difference", fmt(mean(diffs)) if diffs else "NA")
    for group in sorted(checks):
        print(group, " ".join(f"{k}={v}" for k, v in sorted(checks[group].items())))
        for name in ("raw", "screen", "wide", "literal", "omit061b", "all"):
            print("  n AB ABA ABAB", name, *(tally[group, name, j] for j in range(4)))
    print("reciprocal", dict(sorted(Counter(r[-1] for r in reasons).items())))
    for r in reasons:
        if r[-1] != "supported":
            print("excluded", *r)
    print("A B second_tag A_copy B_copy v mA mB")
    for entry in second:
        print(*entry)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    run(parser.parse_args().data)
