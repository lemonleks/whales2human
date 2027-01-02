"""Standard-library checks, conditional on the supplied tables."""

import collections
import csv
import itertools
import math
import sys
from fractions import Fraction as Q
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
import gzip

import certificate
import motion
import shift


def read(name):
    path = D / "tables" / (name + ".tsv")
    if name in ("events", "candidates", "reflections"):
        with path.open("rt", encoding="ascii") as f:
            return list(csv.DictReader(f, delimiter="\t"))
    with gzip.open(str(path) + ".gz", "rt", encoding="ascii") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def index(r):
    return int(r["line"]), int(r["lo"]), r["station"], int(r["n"])


def ck(r):
    return *index(r), int(r["peak"])


def case_id(r):
    return r["station"] + r["peak"]


def local(r):
    return int(r["file"]), r["station"]


def an_event(r):
    return r["n"] == "192" and r["verified"] == "1"


def union(seq):
    out = []
    for a, b in sorted(seq):
        if not out or a > out[-1][1]:
            out.append([a, b])
        else:
            out[-1][1] = max(out[-1][1], b)
    return out


def anchored(r, remote, first):
    tag = (int(r["line"]), int(r["lo"]), "B" if r["station"] == "A" else "A")
    origin = first[tag] + tag[1] * 16000
    span = int(r["duration"]) * 16000
    opt = []
    for i in "12":
        u = remote[tag + (int(r["a" + i]),)]
        opt.append(
            shift.options(
                [f - origin for f in u],
                Q(r["pred" + i]) - origin,
                r["factor" + i],
                span,
                1 if r["station"] == "A" else -1,
                2,
            )
        )
    if float(r["frac"]) < 0.5:
        opt.reverse()
    out = []
    for u, v in [opt, opt[::-1]]:
        exact = [f for a, c, f in u if a <= 0 <= c]
        lines = union(
            [(a, c) for a, c, h in v if any(abs(h - f) >= 192 for f in exact)]
        )
        out.append(union(shift.away(lines)))
    return out[0], union(out[0] + out[1])


class Catalog:
    def __init__(self):
        self.events = {r["id"]: r for r in read("events")}
        self.meta = {local(r): r for r in read("recordings")}
        self.blocks = {(int(r["line"]), int(r["lo"])): r for r in read("blocks")}
        self.counts = {index(r): r for r in read("counts")}
        self.candidates = {
            ck(r): dict(r, duration="26" if r["lo"] == "60" else "20")
            for r in read("candidates")
        }
        self.remote = collections.defaultdict(list)
        self.first = {}
        for q in read("remote"):
            tag = (int(q["line"]), int(q["lo"]), q["station"])
            self.remote[tag + (int(q["group"]),)].append(int(q["frame"]))
            self.first[tag] = int(q["first"])
        for r in self.candidates.values():
            tag = (int(r["line"]), int(r["lo"]), "B" if r["station"] == "A" else "A")
            if tag not in self.first:
                assert r["p1"] == r["p2"] == "-1"
                self.first[tag] = 0

    def audit(self):
        assert (
            len(self.events) == 29
            and len(self.meta) == 1836
            and len(self.blocks) == 918 * 9
        )
        assert len(self.counts) == 784 and len(self.candidates) == 366
        extra = [r for r in self.blocks.values() if 572 <= int(r["file"]) < 3000]
        assert len(extra) == 726 * 9 and all(r["directions"] == "0" for r in extra)
        assert sum(r["B"] == "-" for r in extra) == 722 * 9
        assert len({local(r)[0] for r in self.counts.values()}) == 40
        assert all(
            r["directions"] == "0"
            for r in self.blocks.values()
            if int(r["file"]) >= 3000
        )
        print(
            "Roster 918 pairs. 190 parent, 726 additional + 2 unusual starts. No eligible training in the latter groups."
        )
        for phase in ("parent", "forward"):
            for n in (192, 128):

                def match(r, phase=phase, n=n):
                    return (r["lo"] == "60") == (phase == "forward") and int(
                        r["n"]
                    ) == n

                totals = [
                    sum(int(r[col]) for r in self.counts.values() if match(r))
                    for col in ("peaks", "strict", "both", "all_gates")
                ]
                sub = [r for r in self.candidates.values() if match(r)]
                t = shift.controls(sub, self.remote, self.first, match, 2)
                lines = [anchored(r, self.remote, self.first) for r in sub]
                extra = [
                    shift.peak([z for m in lines for z in m[i]])[0] for i in (0, 1)
                ]
                assert t[0] == totals[2] == len(sub) and t[2] == totals[3]
                if n == 192:
                    assert totals == (
                        [46771, 336, 137, 22]
                        if phase == "parent"
                        else [7119, 52, 23, 7]
                    )
                    assert t[4] == 1 and extra == (
                        [4, 5] if phase == "parent" else [3, 3]
                    )
                    assert max(t[6:]) == 0
                print(
                    phase,
                    n,
                    "triggers, strict, two clocks, verified:",
                    *totals,
                    "best common shift, strong fixed, either fixed:",
                    t[4],
                    *extra,
                )
        for day in sorted({r["day"] for r in self.counts.values()}):
            rows = [
                r for r in self.counts.values() if r["day"] == day and r["n"] == "192"
            ]
            primary = sum(int(r["all_gates"]) for r in rows if r["lo"] != "60")
            forward = sum(int(r["all_gates"]) for r in rows if r["lo"] == "60")
            print(
                "UTC",
                day,
                "triggers",
                sum(int(r["peaks"]) for r in rows),
                "parent",
                primary,
                "forward",
                forward,
            )
        assigned = {case_id(r): r for r in self.candidates.values() if an_event(r)}
        assert set(assigned) == set(self.events)
        used = []
        minimum = []
        floors = []
        gains = []
        weak = []
        for k, r in self.events.items():
            src = assigned[k]
            i = int(r["file"])
            s = r["station"]
            assert all(
                src[t] == r[t]
                for t in ["line", "file", "station", "peak", "t1", "t2", "p1", "p2"]
            )
            obs = self.meta[i, s]
            assert obs["name"] == r["name"] and obs["sha256"] == r["sha256"]
            a, b, c, g = [
                int(r[t])
                for t in ["single_lower", "two_upper", "subset_lower", "subset_gain"]
            ]
            assert 0 < g < c < 1000000 and 0 < b < a < 1000000
            floors.append(a - b)
            gains.append(g)
            follow = self.candidates[ck(dict(src, n="128"))]
            assert follow["verified"] == "1" and all(
                follow[t] == src[t] for t in ["a1", "a2", "p1", "p2", "g1", "g2"]
            )
            used.append((i, s, int(r["peak"])))
            remote = "B" if s == "A" else "A"
            used.extend((i, remote, int(r[t])) for t in ("p1", "p2"))
            u = certificate.disjoint(*certificate.pair(r, "local"))
            v = certificate.disjoint(*certificate.pair(r, "far"))
            if not (u and v):
                weak.append(k)
                certificate.exception(r)
            else:
                speed = motion.prove(r)[-1]
                assert speed > 133
                minimum.append(speed)
        assert weak == ["A2654384"] and len(minimum) == 28
        assert (
            min(
                abs(x - y)
                for (i, s, x), (j, t, y) in itertools.combinations(used, 2)
                if i == j and s == t
            )
            == 352
        )
        assert (
            len({r["day"] for r in assigned.values()}) == 6
            and len({r["file"] for r in assigned.values()}) == 11
        )
        print(
            "29 non-overlapping selections, 6 dates, 11 recording pairs. All partner identities recur at 128."
        )
        print(
            "Supplied pressure gaps (minimum ppm):",
            min(floors),
            "and across all 3-channel subsets:",
            min(gains),
        )
        print(
            "Horizontal model, 28 direct motion inequalities >",
            math.floor(min(minimum) * 100) / 100,
            "m/s.",
        )
        print(
            "One vertical exception requires the extra water and interface assumptions in proof.md."
        )
