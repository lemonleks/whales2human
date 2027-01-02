"""From the full AMAR files to all blind pressure decisions on one pair."""

import itertools
import math

import blind as b
import detect
import numpy as np
import soundfile as sf
from blind import FS
from catalog import an_event, case_id, ck


def minute(meta, path, j, tail=False, load=False):
    first = (int(meta["start"]) + 60 * j) * FS
    start = first + (26 * FS if tail else 0)
    x, fs = sf.read(path, start=start, frames=60 * FS, dtype="float64", always_2d=True)
    assert fs == FS and x.shape == (60 * FS, 4)
    s = meta["station"]
    day = path.name.split(".")[1][:8]
    rows = detect.summarize(x, s, day, start)
    raw = [
        [f, float(f"{db:.10f}"), rail, k, *[float(f"{u:.10f}") for u in vec[:3]]]
        for f, db, rail, k, *vec in rows
        if not tail or f >= first + 60 * FS + 128
    ]
    p = b.raw(raw, s, first)
    if load:
        p.x = x
    return p


def setup(data, i, s, path):
    meta = data.meta[i, s]
    assert detect.validate_file(path) >= (int(meta["start"]) + 180) * FS
    pts = {}
    want = False
    for j in range(3):
        p = minute(meta, path, j)
        for lo in (0, 20, 40):
            entry = data.blocks[i + j, lo]
            g = b.outside(p, (lo, lo + 20))
            hold = b.triggers(p, lo, lo + 20)
            assert int(entry[s]) == len(g) and int(entry["held_" + s.lower()]) == len(
                hold
            ), (i, j, s, lo)
            pts[i + j, lo] = p, g
            if any(b.sep(g, u, v) >= 15 for u, v in itertools.combinations(g, 2)):
                want = True
    return pts, want


def equal_scores(row, reference):
    for k, j in reference.items():
        if k == "duration":
            continue
        x = row[k]
        if str(x) == j:
            continue
        if j == "-" or j.lstrip("-").isdigit() or str(x) == "-":
            raise AssertionError((k, x, j))
        if not math.isclose(float(x), float(j), abs_tol=1.0e-6, rel_tol=1.0e-10):
            raise AssertionError((k, x, j))


def validate_block(data, i, line, lo, assoc, views):
    count = 0
    events = []
    for p, q, g, h in [
        (*[views[s][0] for s in order], *[views[s][1] for s in order])
        for order in ["AB", "BA"]
    ]:
        for n in (192, 128):
            j, hits, available = b.wrap(
                p, q, g, h, assoc, lo, lo + (26 if lo == 60 else 20), n
            )
            key = (line, lo, p.s, n)
            names = b.COUNT.split()
            assert b.summary(j, hits) == [int(data.counts[key][k]) for k in names], key
            if n == 192:
                count += j
            actual = set()
            for hit in hits:
                if not hit["strict"] or not hit["candidate"]:
                    continue
                entry = dict(zip((b.BASE + " " + b.LINK).split(), b.entry(hit)))
                entry.update(
                    line=line,
                    file=i,
                    station=p.s,
                    n=n,
                    lo=lo,
                    day=data.meta[i, p.s]["name"][8:16],
                )
                k = ck(entry)
                actual.add(k)
                ref = data.candidates[k]
                equal_scores(entry, ref)
                for tag in ("1", "2"):
                    group = int(entry["a" + tag])
                    assert available[group] == data.remote[line, lo, q.s, group]
                if not an_event(ref):
                    continue
                name = case_id(ref)
                e = data.events[name]
                events.append(name)
                for side in ["local", "far"]:
                    for tag in "12":
                        u = (
                            g[entry["g" + tag]]["centre"]
                            if side == "local"
                            else q.vec[entry["p" + tag]]
                        )
                        assert all(
                            abs(q0 - float(e[side + tag + axis])) < 1.0e-8
                            for axis, q0 in zip("xyz", u)
                        )
                rays = [g[entry[k]]["centre"] for k in ("g1", "g2")]
                delays = np.rint(
                    -np.array(rays)
                    @ detect.geometry(p.s, e["day"]).T
                    * FS
                    * 1000
                    / 1500
                ).astype(int)
                assert [int(e[a + str(j)]) for a in "ab" for j in range(1, 5)] == list(
                    delays.ravel()
                )
            assert actual == {c for c in data.candidates if c[:4] == key}
    return count, events


def verify_pair(data, i, access):
    paths = {"A": access(i, "A")}
    A, want = setup(data, i, "A", paths["A"])
    skipped = data.meta[i, "B"]["sha256"] == "-"
    if skipped:
        assert not want and all(
            int(data.blocks[i + j, t]["directions"]) == 0
            for j in range(3)
            for t in (0, 20, 40)
        )
        return 1, 0, 0, []
    paths["B"] = access(i, "B")
    B, _ = setup(data, i, "B", paths["B"])
    ready = triggers = 0
    events = []
    for (line, lo), (p, g) in A.items():
        q, h = B[line, lo]
        info = data.blocks[line, lo]
        assoc = b.fit_groups(g, h)
        ok = b.eligible(g, h, assoc)
        assert [len(assoc), ok] == [int(info[k]) for k in ["fitted", "directions"]]
        if not ok:
            continue
        assert line >= i
        for t in (p, q):
            t.x, fs = sf.read(
                paths[t.s],
                start=t.first,
                frames=60 * FS,
                dtype="float64",
                always_2d=True,
            )
            assert fs == FS and t.x.shape == (60 * FS, 4)
        counts, names = validate_block(
            data, i, line, lo, assoc, {"A": (p, g), "B": (q, h)}
        )
        ready += 1
        triggers += counts
        events.extend(names)
        for t in (p, q):
            del t.x
        if line == i + 2 and lo == 0:
            later = {}
            for t, gg in [(p, g), (q, h)]:
                z = minute(data.meta[i, t.s], paths[t.s], 2, True)
                w = b.raw(
                    [v for v in t.raw if t.time(v[0]) >= 20 * FS + 96] + z.raw,
                    t.s,
                    t.first,
                )
                w.x, fs = sf.read(
                    paths[t.s],
                    start=t.first,
                    frames=86 * FS,
                    dtype="float64",
                    always_2d=True,
                )
                assert fs == FS and w.x.shape == (86 * FS, 4)
                later[t.s] = w, gg
            counts, names = validate_block(data, i, line, 60, assoc, later)
            ready += 1
            triggers += counts
            events.extend(names)
            for w, g0 in later.values():
                del w.x
    assert set(events) == {k for k, e in data.events.items() if int(e["file"]) == i}
    return 2, ready, triggers, events
