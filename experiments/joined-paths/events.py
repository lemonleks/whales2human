"""Reproduce the two merged parents and distinguish row identity from caller credit."""
import csv
import sys
from decimal import Decimal as D
from fractions import Fraction as F
from pathlib import Path

EXP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP / "recheck-joint-start-next-recorder"))
import check as parent

H = D(".401")
CASES = ("local", "joiner", "prefix", "strict", "corroborated")
DATES = {"119": "2014-04-29", "078": "2015-03-19", "090": "2015-03-31", "091": "2015-04-01"}


def write(path, records):
    with path.open("w", newline="", encoding="utf-8") as f:
        out = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(records)


def raw(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def pct(x):
    return "" if x is None else f"{100 * float(x):+.10f}"


def veto(mode, start, home, joiner, relation, shared, mutual):
    """relation maps a mark to its already verified counterpart on the other tag."""
    if mode == "local":
        return frozenset()
    if mode == "prefix":
        return frozenset(m.line for m in relation.values()
                         if m.tag == start.tag and m.rec == start.rec
                         and relation[m.line].rec == home.rec
                         and relation[m.line].time <= home.time + 1)
    linked = relation.get(joiner.line)
    if linked is None or linked.rec != start.rec:
        return frozenset()
    if mode == "strict" and not (
        mutual and min((*linked.gaps, *joiner.gaps)) > D(".001")
        and linked.line not in shared and joiner.line not in shared
        and len(linked.gaps) == len(joiner.gaps)
        and all(abs(x - y) <= D(".002") for x, y in zip(linked.gaps, joiner.gaps))
    ):
        return frozenset()
    return frozenset([linked.line])


class Event:
    def __init__(self, case, marks, recs, links, shared, deployments):
        self.home = home = marks[case["line"]]
        self.alt = alt = marks[case["alternate"]]
        self.join = join = marks[case["joiner_line"]]
        self.follow = follow = marks[case["reference_next"]]
        self.day = case["date"]
        self.pair = (home.tag, alt.tag)
        self.arm = "C" if case["cue"] == .5 else "W"
        self.y, self.p = case["y"], F(case["p"])
        self.mutual = case["mutual_joiner"]
        assert home.time < join.time <= home.time + 1 < follow.time <= home.time + 16
        assert join.rec == home.rec == follow.rec
        here, there = deployments[home.tag], deployments[alt.tag]
        self.attached = (here[0] <= home.time - 15 and home.time + 16 < here[1]
                         and there[0] <= alt.time - H and alt.time + 16 + H < there[1])
        self.local = [m for m in recs[alt.tag, alt.rec]
                      if alt.time + 1 - H < m.time <= alt.time + 16 + H]
        self.lag = {m.line: m.time - alt.time for m in self.local}
        # Only links with both directional uniqueness checks. No class used to veto.
        relation = {}
        for m in self.local:
            other = parent.counterpart(m, home.tag, links)
            if other:
                assert parent.counterpart(other, alt.tag, links) == m
                relation[m.line], relation[other.line] = other, m
        self.links = {m.line: relation[m.line].line for m in self.local if m.line in relation}
        self.blocked = {mode: veto(mode, alt, home, join, relation, shared, self.mutual) for mode in CASES}
        assert self.blocked["strict"] <= self.blocked["joiner"] <= self.blocked["prefix"]
        self.labels = {(m.line, corroborated): parent.credit(m, alt, follow, links, shared, corroborated)[0]
                       for m in self.local for corroborated in (True, False)}
        for key, mode, h in (("nominal", "local", D(0)), ("guarded", "local", H),
                             ("corroborated", "local", H)):
            values, ids, missing = self.outcome(mode, h, demand=(key == "corroborated"))
            assert sorted(values) == case[key]["values"]
            assert list(ids) == [e[0] for e in case[key]["evidence"]] and missing == case[key]["absent"]

    def outcome(self, mode, guard=H, offset=D(0), demand=False):
        kept = [m for m in self.local if m.line not in self.blocked[mode]]
        marks, unknown = parent.candidates(kept, self.alt.time + offset, guard)
        labels = {0, 1} if unknown else set()
        for m in marks:
            labels.update(self.labels[m.line, demand or mode == "corroborated"])
        return tuple(sorted(labels)), tuple(m.line for m in marks), unknown

    def breaks(self):
        return {dt - edge for dt in self.lag.values() for edge in (1, 16) if -H <= dt - edge <= H}


def load(folder):
    # The five historical inputs are unchanged at the base of this audit.
    for name in ("tools/shared-clicks.csv", "tools/coda-pairs.csv",
                 "experiments/after-overlap/duration-risk.py", "experiments/after-overlap/score.py",
                 "experiments/after-overlap/inputs.sha256"):
        assert parent.pinned(name) == (EXP.parent / name).read_bytes(), name
    data, edges, shared_csv = parent.inputs(folder)
    marks, recs = parent.read_marks(data)
    links, shared = parent.read_links(edges, marks), parent.read_shared(shared_csv)
    panel, census = parent.compare(folder)
    assert len(panel) == 52 and sum(census.values()) == 498
    assert sum(k for (_, _, name), k in census.items() if name == "no-common-opener") == 431
    times = {"sw" + r["tag"][-4:]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
             for r in raw(EXP / "behaviour-labels/deployments.csv")}
    events = [Event(c, marks, recs, links, shared, times) for c in sorted(panel, key=lambda x: x["line"])]
    assert len({e.home.line for e in events}) == 52
    return events


def subsets(events):
    yield "all", events
    for day in DATES:
        yield "without_" + day, [e for e in events if e.day != day]
    yield "without_090_091", [e for e in events if e.day not in ("090", "091")]
    yield "mutual", [e for e in events if e.mutual]
    yield "attachment", [e for e in events if e.attached]
    for date in DATES:
        yield "only_" + date, [e for e in events if e.day == date]


def metrics(panel, outcomes):
    stats = {}
    refs, lows, highs = [], [], []
    for arm in ("C", "W"):
        group = [e for e in panel if e.arm == arm]
        known = [e for e in group if len(outcomes[e][0]) == 1]
        dates = {"090_091" if e.day in ("090", "091") else e.day for e in known}
        expected = sum((e.p for e in group), F(0))
        c, w = (sum(outcomes[e][0] == (x,) for e in group) for x in (1, 0))
        stats.update({arm + "_" + name: val for name, val in {
            "n": len(group), "known": len(known), "blocks": len(dates), "Cnext": c, "Wnext": w,
            "ref_C": sum(e.y for e in group), "expected": f"{float(expected):.14f}",
            "missing_possible": sum(outcomes[e][2] for e in group),
            "flips": sum(outcomes[e][0] != (e.y,) for e in known)}.items()})
        if group:
            scale = F(1 if arm == "C" else -1, len(group))
            refs.append(scale * (sum(e.y for e in group) - expected))
            left, right = scale * (c - expected), scale * (len(group) - w - expected)
            lows.append(min(left, right))
            highs.append(max(left, right))
    stats.update(reference=pct(sum(refs)) if len(refs) == 2 else "",
                 low=pct(sum(lows)) if len(refs) == 2 else "",
                 high=pct(sum(highs)) if len(refs) == 2 else "")
    supported = all(stats[a + "_known"] >= 5 and stats[a + "_blocks"] >= 2 for a in "CW")
    stats["passes"] = int(supported and sum(refs) < 0 and sum(highs) < 0)
    return stats
