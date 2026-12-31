"""Rebuild the comparisons before voting. Target and alternative rules adapted from T-5142."""
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from measure import VIEWS, links, pulse, position
from roster import HERE, read, save

DAYS = {k: r["date"] for k, r in VIEWS.items()}
FLOW = "view marks trains clean unique eligible any pair common both".split()
FIELDS = ["order"] + [role+"_"+col for role in ("target", "one", "two")
                      for col in "view p a m b n before after".split()]
FIELDS += ["excess_m", "others", "triple_m"]


def load(out):
    data, xyz = {}, {}
    for group in ("v", "n"):
        name = group + "-audio.csv"
        rows = read(HERE / name)
        assert rows == read(out / name)
        for r in rows:
            k = r["view"]
            with np.load(out / (k+".npz"), allow_pickle=False) as z:
                w = links.Marks(z["t"], z["u"], None)
            assert len(w.t) == int(r["marks"]) and np.all(np.diff(w.t) > 0)
            data[k] = w
            if group == "n":
                xyz[k] = position(out, k)
    assert list(data) == list(VIEWS)
    return data, xyz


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


def simultaneous(data, trains, k):
    matches = defaultdict(list)
    if k[0] != "V":
        for j in sorted(trains):
            if j != k and j[:-1] == k[:-1]:
                _, unique, _ = pulse.link(trains[j], data[k])
                for w, flanks, _, _ in unique:
                    matches[flanks].append((j, w))
    return matches


def excess(xyz, left, right):
    def arrivals(view):
        key, samples = view
        times = np.array(samples, dtype=float)/16000
        i = times.astype(int)
        assert (i >= 0).all() and (i < 239).all()
        grid = xyz[key]
        return times, grid[:, i] + (grid[:, i+1]-grid[:, i])*(times-i)
    t, x = arrivals(left)
    u, y = arrivals(right)
    return float(np.max(1468*abs(t-u)-np.linalg.norm(x-y, axis=0)))


def paths(xyz, target, sync):
    if not sync:
        return ["", "", ""]
    pair = excess(xyz, target, sync[0])
    scores = [max(pair, excess(xyz, target, j), excess(xyz, sync[0], j)) for j in sync[1:]]
    others = " ".join(k+"/"+"/".join(map(str, w)) for k, w in sync[1:])
    return [repr(pair), others, repr(min(scores)) if scores else ""]


class Bank:
    def __init__(self, trains):
        self.trains = [(k, seq) for k in sorted(trains) if k.startswith("V") for seq in trains[k]]
        self.tree = cKDTree([offsets(seq) for _, seq in self.trains])

    def candidates(self, key, w, target):
        p, a, _, b, n = target
        t = w.t[w.near(w.t.searchsorted(a), p-192, n+192)]
        ref = np.array(offsets(target))
        for j in self.tree.query_ball_point(ref, 96, p=np.inf):
            k, seq = self.trains[j]
            if key.startswith("V") and (key[:4] != k[:4] or DAYS[key] == DAYS[k]):
                continue
            if not predicts(seq, target):
                continue
            centers = np.array(offsets(seq)) + a
            if np.all(t.searchsorted(centers+96, "right") - t.searchsorted(centers-96) == 1):
                yield (sum(abs(centers-a-ref)), k, seq[1], seq)


def pairs(options, sync):
    for mode in ("first", "closest"):
        order = sorted(options, key=lambda r: r[1:3] if mode == "first" else r[:3])
        if not order:
            continue
        _, first, _, seq = order[0]
        if sync:
            yield mode, sync[0], (first, seq)
        else:
            for _, other, _, seq2 in order[1:]:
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


def match(data, xyz):
    trains = {k: list((links if k[0] == "V" else pulse).trains(w)) for k, w in data.items()}
    bank = Bank(trains)
    flow, cases = [], []
    for k, w in data.items():
        linked = simultaneous(data, trains, k)
        raw = [r for r in trains[k] if clean(w, r)]
        targets = {}
        for r in sorted(raw, key=lambda r: (r[1], r[3])):
            targets.setdefault(r[2], r)
        eligible = any_day = pair = common = both = 0
        for m in sorted(targets):
            seq = targets[m]
            sync = [x for x in linked.get(tuple(seq[[0, 1, 3, 4]]), ()) if predicts(x[1], seq)]
            if k[0] != "V" and not sync:
                continue
            eligible += 1
            options = list(bank.candidates(k, w, seq))
            any_day += bool(options)
            for mode, one, two in pairs(options, sync):
                views = [detail(data, k, seq), detail(data, *one), detail(data, *two)]
                sides = sum(all(r[i] != "" for r in views) for i in (-2, -1))
                if mode == "first":
                    pair += 1
                    common += sides > 0
                    both += sides == 2
                cases.append([mode]+[x for v in views for x in v]+paths(xyz, (k, seq), sync))
        flow.append([k, len(w.t), len(trains[k]), len(raw), len(targets), eligible,
                     any_day, pair, common, both])
    return flow, cases


def main(out):
    assert not out.is_relative_to(HERE.parents[1])
    flow, cases = match(*load(out))
    for name, header, records in [("flow.csv", FLOW, flow), ("cases.csv", FIELDS, cases)]:
        save(out / name, header, records)
        print(name, len(records), "rows")
        if (HERE / name).exists():
            reference = read(HERE / name)
            actual = read(out / name)
            for x, y in zip(actual, reference, strict=True):
                for key in ("excess_m", "triple_m"):
                    if x.get(key):
                        a, b = float(x.pop(key)), float(y.pop(key))
                        assert abs(a-b) < 1e-7 and (a <= 10) == (b <= 10)
                assert x == y


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
