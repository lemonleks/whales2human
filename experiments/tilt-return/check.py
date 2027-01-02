"""Check #5386 by enumerating partners and rotating about the normal."""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


def compatible(u, v):
    return (len(u.gaps) == len(v.gaps) >= 2 and
            all(min(p, q) > 0 and abs(p-q) <= .002000000001
                for p, q in zip(u.gaps, v.gaps)))


def angles(data, t):
    old, now, target = [data[i-9:i+1].sum(axis=0) for i in (t-50, t, t+50)]
    old, now, target = [x / np.linalg.norm(x) for x in (old, now, target)]
    normal = np.cross(now, old)
    size = np.linalg.norm(normal)
    arc = np.arctan2(size, now @ old)
    assert arc < np.pi

    def error(w):
        predicted = Rotation.from_rotvec(normal * (w*arc/size)).apply(now) if size else now
        return np.degrees(2*np.arcsin(np.linalg.norm(predicted-target)/2))

    return error(.2), error(.4), error(0), np.degrees(arc)/5


def verify(root):
    calls, omit, stays = score.inputs(root)
    saved = {}
    for line in Path(__file__).with_name("output.txt").read_text().splitlines():
        if line.startswith("case "):
            _, tag, u, v, s, *values = line.split()
            key = tag, int(u), int(v), int(s)
            assert key not in saved
            saved[key] = list(map(float, values))
    results = defaultdict(list)
    for x, y, offset in score.parent.PAIRS:
        partners = defaultdict(list)
        contested = set()
        assert all(any(c.role == "A" for c in calls[k]) for k in (x, y))
        for u in calls[x]:
            for v in calls[y]:
                if not compatible(u, v):
                    continue
                if u.role == v.role == "A":
                    contested.update((u.line, v.line))
                if all(abs(d-offset) <= .5 for d in (v.start-u.start, v.end-u.end)):
                    partners[u.line].append(v)
                    partners[v.line].append(u)
        for b in (x, y):
            data = score.sensor(root, b)
            rows = []
            next_tick = 0
            for v in sorted(calls[b], key=lambda r: (int(10*(r.end+1)), r.line)):
                if v.role != "B" or len(v.gaps) != 4 or len(partners[v.line]) != 1:
                    continue
                u, = partners[v.line]
                if u.role != "A" or len(partners[u.line]) != 1:
                    continue
                if {u.line, v.line} & (contested | omit):
                    continue
                t = int(10*(v.end+1))
                if t < next_tick:
                    continue
                next_tick = t+50
                if t+50 >= score.STOP.get(b, len(data)):
                    continue
                if not any(k == b and t >= 10*l+209 and t+50 < 10*r for k, l, r in stays):
                    continue
                assert (t-100)/10 < v.start and np.isfinite(data[t-209:t+51]).all()
                rows.append((u.line, v.line, int(u.gaps[0] < u.gaps[1]), t))
            for j, (u, v, s, t) in enumerate(rows):
                h, c, p, bound = angles(data, t)
                early = angles(data, t-150)
                pred = (h, c)[s]
                result = [h, pred, p, c, (h, c)[rows[j-1][2]], h-pred,
                          s*(early[0]-early[1]), s*bound]
                assert np.allclose(saved.pop((b, u, v, s)), result, rtol=0, atol=5.1e-7)
                results[b[:3]].append(result)
    assert not saved
    print("counts", [len(rows) for rows in results.values()])
    print("equal", *("%.6f" % x for x in np.mean(
        [np.mean(rows, axis=0) for rows in results.values()], axis=0)))


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
