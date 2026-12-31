"""Build matched middles first. Always take 384 as the target. Adapted from T-5142."""
from fractions import Fraction
from pathlib import Path
import sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from measure import VIEWS, HERE, audio, save, links

FLOW = "target witness marks_a marks_b trains_a trains_b clean unique links unique_links timed complete rival both"
FIELDS = " ".join(prefix+"_"+name for prefix in ("a", "b", "f")
                  for name in "view p a m b n left right".split())


def load(folder):
    data = {}
    for name in ("tails.csv", "controls.csv"):
        rows = audio.rows(HERE / name)
        assert rows == audio.rows(folder / name)
        for row in rows:
            k = row["view"]
            with np.load(folder / (k+".npz"), allow_pickle=False) as z:
                m = links.Marks(z["t"], z["u"], None)
            assert len(m.t) == int(row["marks"]) and np.all(np.diff(m.t) > 0)
            data[k] = m
    assert list(data) == list(VIEWS)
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


def detail(data, k, seq):
    w = data[k]
    p, a, _, _, n = seq
    i = w.t.searchsorted(a)
    left = w.near(i, p-38400, p-2400)
    right = w.near(i, n+2400, n+38400)
    return (k, *seq, p-w.t[left[-1]] if len(left) else "", w.t[right[0]]-n if len(right) else "")


def build(data):
    assert (links.START, links.STOP) == (8*16000, 172*16000)
    bank = Bank({k: list(links.trains(w)) for k, w in data.items() if k[0] == "F"})
    original = links.START, links.STOP
    try:
        links.START, links.STOP = 4*16000, 12*16000
        return short_views(data, bank)
    finally:
        links.START, links.STOP = original


def short_views(data, bank):
    flow, cases = [], []
    for k, t in data.items():
        if k[0] != "A":
            continue
        b = "B"+k[1:]
        left = list(links.trains(t))
        right = list(links.trains(data[b]))
        links_all, unique = links.link(right, t)
        by_flank = {f: w for w, f, _, _ in unique}
        usable = [r for r in left if clean(t, r)]
        targets = {}
        for v in sorted(usable, key=lambda r: (r[1], r[3])):
            targets.setdefault(v[2], v)
        timed = complete = rival = both = 0
        for m in sorted(targets):
            v = targets[m]
            w = by_flank.get(tuple(v[[0, 1, 3, 4]]))
            if w is None or not predicts(w, v):
                continue
            timed += 1
            # Freeze the closest control on the same four actual target flanks.
            option = min(bank.candidates(t, v), key=lambda z: z[:3], default=None)
            x, y = detail(data, k, v), detail(data, b, w)
            z = ("",)*8 if option is None else detail(data, option[1], option[3])
            ready = all(q[-1] != "" and q[-2] != "" for q in (x, y))
            complete += ready
            rival += option is not None
            both += ready and z[-1] != "" and z[-2] != ""
            cases.append([*x, *y, *z])
        flow.append([k, b, len(t.t), len(data[b].t), len(left), len(right), len(usable),
                     len(targets), links_all, len(unique), timed, complete, rival, both])
    return flow, cases


if __name__ == "__main__":
    out = Path(sys.argv[1]).resolve()
    assert not out.is_relative_to(HERE.parents[1])
    flow, cases = build(load(out))
    for name, fields, table in [("flow.csv", FLOW, flow), ("cases.csv", FIELDS, cases)]:
        save(out / name, fields, table)
        print(name, len(table), "rows")
        if (HERE / name).exists():
            assert audio.rows(HERE / name) == audio.rows(out / name)
