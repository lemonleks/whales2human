"""Adapt T-5224 to the two Blake instruments. Lock windows before inspecting target sound."""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from source import VIEWS, read, write, links, flac

METHODS = "transfer last median mean trend mirror early late reverse".split()
COLUMNS = ("target witness t0 t1 t2 t3 t4 w0 w1 w2 w3 w4 residual next_w "
           + " ".join(METHODS))
FLOW = "cut views histories within_2s aligned accepted issued"


def load(out, k):
    with np.load(out / (k+".npz"), allow_pickle=False) as f:
        m = links.Marks(f["t"], f["u"], f["v"])
        return m


def histories(m):
    for i in range(*m.t.searchsorted([128000, 2752000])):
        t = m.t[i]
        times = m.t[m.near(i, t-4*19200, t)]
        seq = [int(t)]
        for _ in range(4):
            j = times.searchsorted(seq[-1]-2400, "right")
            if not j:
                break
            seq.append(int(times[j-1]))
        if len(seq) == 5:
            seq.reverse()
            g = np.diff(seq)
            if regular(g, np.median(g)):
                yield i, tuple(seq)


def regular(gaps, median):
    return (np.min(gaps) >= 5600 and np.max(gaps) <= 19200
            and np.max(abs(gaps-median))*5 <= median)


def select(marks):
    h = {k: list(histories(marks[k])) for k in marks}
    choices = []
    near = aligned = 0
    for u, v in combinations(sorted(marks), 2):
        ends = np.array([w[-1] for i, w in h[v]])
        for _, t in h[u]:
            a = ends.searchsorted(t[-1]-32000)
            b = ends.searchsorted(t[-1]+32000, "right")
            near += int(b-a)
            for i, w in h[v][a:b]:
                errors = [abs(x-y-t[-1]+w[-1]) for x, y in zip(t, w)]
                if max(errors) > 96:
                    continue
                aligned += 1
                choices.append((t[-1], sum(errors), u, v, w[-1], t, w, i))
    keep = []
    for item in sorted(choices):
        if not keep or item[0]-keep[-1][0] >= 12*16000:
            keep.append(item)
    return [len(h), sum(map(len, h.values())), near, aligned, len(keep)], keep


def centers(t, d):
    a, b, c, z = np.diff(t).tolist()
    h = float(np.median([a, b, c, z]))
    result = [""]*len(METHODS)
    result[2] = round(t[-1]+h)
    if d is not None:
        offsets = (d, z, h, (a+b+c+z)/4, (-a+c+2*z)/2, 2*h-d, d-1920, d+1920, d)
        result = [round(t[-1]+s) for s in offsets]
    return result


def propose(item, marks):
    anchor, residual, u, v, end, t, w, i = item
    m = marks[v]
    ix = m.near(i, end+2400, end+19200)
    d = None
    if len(ix):
        step = int(m.t[ix[0]])-end
        if regular(np.array([step]), np.median(np.diff(w))):
            d = step
    return [u, v, *t, *w, residual, end+d if d else "", *centers(t, d)]


def main(out):
    assert __debug__ and not out.is_relative_to(Path(__file__).resolve().parents[2])
    groups = defaultdict(list)
    for k in sorted(VIEWS):
        groups[k[:-1]].append(k)
    receipts = {r["view"]: r for r in read(out / "marks.csv")}
    assert len(groups) == 287 and set(receipts) == set(VIEWS)
    flow, rows = [], []
    for group, keys in groups.items():
        marks = {}
        for k in keys:
            marks[k] = load(out, k)
            assert flac.digest(marks[k].t.astype("<i8")) == receipts[k]["times_sha256"]
        counts, chosen = select(marks)
        table = [propose(item, marks) for item in chosen]
        flow.append([group, *counts, sum(row[13] != "" for row in table)])
        rows.extend(table)
    write(out, "flow.csv", FLOW, flow)
    write(out, "proposals.csv", COLUMNS, rows)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
