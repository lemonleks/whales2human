"""Build target-first challenges from the marks, before any voting."""
import csv
from fractions import Fraction
from pathlib import Path
import sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rebuild import HERE, VIEWS, flac, inputs, links

DAYS = {k: r["date"] for k, r in VIEWS.items()}
FLOW = "view marks trains clean unique simultaneous eligible any two common both"
DETAIL = "view p a m b n before after"
FIELDS = ["order"] + [role + "_" + col for role in ("target", "one", "two", "sync") for col in DETAIL.split()]


def load(out):
    inputs()
    reference = flac.rows(HERE / "audio.csv")
    assert flac.rows(out / "audio.csv") == reference and [r["view"] for r in reference] == list(VIEWS)
    data = {}
    for r in reference:
        k = r["view"]
        with np.load(out / (k+".npz"), allow_pickle=False) as z:
            w = links.Marks(z["t"], z["u"], z["v"])
        assert len(w.t) == int(r["marks"]) and np.all(np.diff(w.t) > 0)
        data[k] = w
    return data


def offsets(seq):
    p, a, _, b, n = seq
    return p-a, b-a, n-a


def predicts(w, target):
    _, A, M, B, _ = map(int, w)
    _, a, m, b, _ = map(int, target)
    return abs(round(Fraction((b-a)*(M-A), B-A) + a) - m) <= 64


def clean(w, seq):
    p, a, m, b, n = seq
    i = w.t.searchsorted(a)
    t = w.t[w.near(i, p, n)]
    return (not len(links.interior(t, p, a)) and not len(links.interior(t, b, n))
            and list(links.interior(t, a, b)) == [m])


def simultaneous(w, trains):
    _, unique = links.link(trains, w)
    return {flanks: seq for seq, flanks, _, _ in unique}


class Bank:
    def __init__(self, trains):
        self.trains = [(k, seq) for k in sorted(trains) if k.startswith("F") for seq in trains[k]]
        self.tree = cKDTree([offsets(seq) for _, seq in self.trains])

    def candidates(self, w, target):
        p, a, _, b, n = target
        t = w.t[w.near(w.t.searchsorted(a), p-192, n+192)]
        ref = np.array(offsets(target))
        for j in self.tree.query_ball_point(ref, 96, p=np.inf):
            k, seq = self.trains[j]
            if not predicts(seq, target):
                continue
            centers = np.array(offsets(seq)) + a
            if np.all(t.searchsorted(centers+96, "right") - t.searchsorted(centers-96) == 1):
                yield (sum(abs(centers-a-ref)), k, seq[1], seq)


def pairs(options):
    for mode in ("first", "closest"):
        ordered = sorted(options, key=lambda r: r[1:3] if mode == "first" else r[:3])
        if ordered:
            _, first, _, seq = ordered[0]
            for _, other, _, seq2 in ordered[1:]:
                if DAYS[first] != DAYS[other]:
                    yield mode, (first, seq), (other, seq2)
                    break


def detail(data, k, seq):
    w = data[k]
    p, a, _, _, n = seq
    i = w.t.searchsorted(a)
    left = w.near(i, p-38400, p-2400)
    right = w.near(i, n+2400, n+38400)
    return (k, *seq, p-w.t[left[-1]] if len(left) else "", w.t[right[0]]-n if len(right) else "")


def match(data):
    trains = {k: list(links.trains(w)) for k, w in data.items()}
    bank = Bank(trains)
    flow, cases = [], []
    for k, w in data.items():
        if k[0] not in "ET":
            continue
        s = "S"+k[1:] if k[0] == "T" else None
        sync = simultaneous(w, trains[s]) if s else {}
        raw = [r for r in trains[k] if clean(w, r)]
        targets = {}
        for r in sorted(raw, key=lambda r: (r[1], r[3])):
            targets.setdefault(r[2], r)
        eligible = any_day = two = common = both = 0
        for m in sorted(targets):
            seq = targets[m]
            if s:
                witness = sync.get(tuple(seq[[0, 1, 3, 4]]))
                if witness is None or not predicts(witness, seq):
                    continue
            eligible += 1
            options = list(bank.candidates(w, seq))
            any_day += bool(options)
            for mode, one, other in pairs(options):
                views = [detail(data, k, seq), detail(data, *one), detail(data, *other)]
                if s:
                    views.append(detail(data, s, witness))
                sides = sum(all(r[i] != "" for r in views) for i in (-2, -1))
                if mode == "first":
                    two += 1
                    common += sides > 0
                    both += sides == 2
                row = [mode] + [x for v in views for x in v]
                cases.append(row + [""]*(len(FIELDS)-len(row)))
        flow.append([k, len(w.t), len(trains[k]), len(raw), len(targets), len(sync) if s else "",
                     eligible, any_day, two, common, both])
    return flow, cases


def main(out):
    assert not out.is_relative_to(HERE.parents[1])
    flow, cases = match(load(out))
    for stem, columns, rows in [("flow", FLOW.split(), flow), ("cases", FIELDS, cases)]:
        with (out / (stem+".csv")).open("w", newline="", encoding="ascii") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(columns)
            writer.writerows(rows)
        print(stem, len(rows), "rows")
        dest = HERE / ("cases.csv.gz" if stem == "cases" else "flow.csv")
        if dest.exists():
            assert flac.rows(dest) == flac.rows(out / (stem+".csv"))


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
