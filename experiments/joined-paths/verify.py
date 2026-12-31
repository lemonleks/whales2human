"""Independent exact check using reference locators and probabilities from #5255 only."""
import csv
import sys
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

EXP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP / "recheck-joint-start-next-recorder"))
import check as previous

T = Q(1, 100)
G = Q(401, 1000)
MODES = "local joiner prefix strict corroborated".split()


def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def num(s):
    try:
        return Q(s)
    except (ValueError, ZeroDivisionError):
        return None


def near(value, actual):
    assert abs(Q(value) - actual) < Q("0.0000000001"), (value, actual)


class Listing:
    def __init__(self, path):
        previous.inputs(path)
        self.rows = dict(enumerate(read(path / "retag.csv"), 2))
        self.start, self.gaps, self.f = {}, {}, {}
        self.record = defaultdict(list)
        for i, r in self.rows.items():
            n = num(r["nClicks"])
            self.start[i], self.f[i] = num(r["TsTo"]), num(r["Focal"])
            self.gaps[i] = [num(r[f"ICI{k}"]) for k in range(1, int(n))] if n in range(3, 42) else []
            if self.start[i] is not None:
                self.record[r["Tag"], r["REC"]].append(i)
        self.risk = {int(r[k]) for r in read(EXP.parent / "tools/shared-clicks.csv")
                     if r["table"] == "S19A" for k in ("line", "other_line")}
        edges = defaultdict(list)
        for r in read(EXP.parent / "tools/coda-pairs.csv"):
            if r["table"] == "S19A":
                a, b = int(r["line"]), int(r["other_line"])
                clean = r["part"] == "0" and r["click_twice"] in ("", "0")
                lag = Q(r["other_tag_later_s"])
                edges[a, self.tag(b)].append((b, clean, lag))
                edges[b, self.tag(a)].append((a, clean, -lag))
        self.edges = edges
        self.link = {}
        for (i, tag), items in edges.items():
            j, clean, lag = items[0]
            if (not clean or len(items) != 1 or len(edges[j, self.tag(i)]) != 1
                    or not self.train(i) or not self.train(j)):
                continue
            if (abs(self.start[j] - self.start[i] - lag) <= T
                    and max(abs(self.gaps[i][k] - self.gaps[j][k]) for k in (0, 1)) <= T):
                self.link[i, tag] = j

    def train(self, i):
        return self.start[i] is not None and self.gaps[i] and all(x is not None and x > 0 for x in self.gaps[i])

    def tag(self, i):
        return self.rows[i]["Tag"]

    def reliable(self, i):
        return (self.train(i) and self.f[i] in (0, 1) and num(self.rows[i]["Whale"]) is not None
                and min(self.gaps[i]) > Q(".001") and i not in self.risk)

    def alternative(self, case, mode, guard=G, delta=0):
        i, a, join = (case[k] for k in ("line", "alternate", "joiner_line"))
        rec, bout = self.rows[a]["REC"], self.rows[a]["Bout"]
        possible, mandatory = {}, []
        for n in self.record[self.tag(a), rec]:
            t = self.start[n] - self.start[a] - delta
            if not (1 - guard < t <= 16 + guard):
                continue
            m = self.link.get((n, self.tag(i)))
            if m and mode == "prefix" and self.rows[m]["REC"] == self.rows[i]["REC"] and self.start[m] <= self.start[i] + 1:
                continue
            if m == join:
                if mode in ("joiner", "corroborated"):
                    continue
                if (mode == "strict" and bout and self.rows[n]["Bout"] == bout
                        and {self.f[m], self.f[n]} == {0, 1} and {m, n}.isdisjoint(self.risk)
                        and len(self.gaps[n]) == len(self.gaps[m]) and min(self.gaps[n] + self.gaps[m]) > Q(1, 1000)
                        and all(abs(x-y) <= Q(1, 500) for x, y in zip(self.gaps[n], self.gaps[m]))):
                    continue
            if 1 + guard < t <= 16 - guard:
                mandatory.append(n)
            value = "WC"
            if self.reliable(n) and self.rows[n]["Bout"] and self.rows[n]["Bout"] == bout:
                if m and self.reliable(m) and self.f[n] + self.f[m] < 2:
                    value = "CW"[int(self.f[m])]
                if (not self.edges.get((n, self.tag(i))) and mode != "corroborated"
                        and self.f[n] == 1):
                    value = "C"
            possible[n] = value
        kept = {n for n in possible if all(self.start[n] <= self.start[k] + T for k in mandatory)}
        options = set() if mandatory else set("WC")
        for n in kept:
            options.update(possible[n])
        return "".join(x for x in "WC" if x in options), kept, int(not mandatory)


def range_for(rows, assignments):
    by_arm = Counter(d["cue"] for d in rows)
    if len(by_arm) < 2:
        return None
    diff = [Q(0), Q(0), Q(0)]
    for d in rows:
        possible = assignments[d["line"]]
        scale = (100 if d["cue"] > 0 else -100) * Q(1, by_arm[d["cue"]])
        scores = [scale * (int(v == "C") - Q(d["p"])) for v in possible]
        diff[0] += scale * (d["y"] - Q(d["p"]))
        diff[1] += min(scores)
        diff[2] += max(scores)
    return diff


def verify(inputs, source):
    listing = Listing(inputs)
    panel, _ = previous.compare(inputs)
    census = {int(r["opener"]): r for r in read(source / "endpoints.csv")}
    assert len(panel) == len(census) == 52
    checks = {}
    for mode, ms in product(MODES, (0, 401)):
        status = {}
        for c in panel:
            i = c["line"]
            outcome, kept, absent = listing.alternative(c, mode, Q(ms, 1000))
            row = census[i]
            assert outcome == row[mode if ms else mode + "_nominal"]
            if ms:
                assert kept == set(map(int, row[mode + "_starts"].split()))
                assert int(row[mode + "_missing"]) == absent
            status[i] = outcome
        checks[mode, ms] = status
    totals = read(source / "contrasts.csv")
    for row in totals:
        scope = row["panel"]
        if scope.startswith("without"):
            rows = [c for c in panel if c["date"] not in scope.split("_")]
        elif scope.startswith("only_"):
            rows = [c for c in panel if c["date"] == scope[5:]]
        elif scope == "mutual":
            rows = [c for c in panel if c["mutual_joiner"]]
        else:
            assert scope in ("all", "attachment") and all(r["attachment"] == "1" for r in census.values())
            rows = panel
        options = checks[row["mode"], int(row["guard"])]
        diff = range_for(rows, options)
        if diff is None:
            assert not row["low"] and not row["high"]
        else:
            for field, value in zip(("reference", "low", "high"), diff):
                near(row[field], value)
        for arm, sign in (("C", .5), ("W", -.5)):
            members = [c for c in rows if c["cue"] == sign]
            n = sum(len(options[c["line"]]) == 1 for c in members)
            assert n == int(row[arm + "_known"]) and len(members) == int(row[arm + "_n"])
    links = read(source / "links.csv")
    indices = [int(x["opener"]) for x in links]
    assert len(set(indices)) == len({x["second"] for x in links}) == len(links)
    alternatives = defaultdict(list)
    for bits in product((False, True), repeat=len(indices)):
        outcomes = dict(checks["local", 401])
        for i, on in zip(indices, bits):
            if on:
                outcomes[i] = checks["joiner", 401][i]
        _, l, h = range_for(panel, outcomes)
        alternatives[sum(bits)].append((l, h))
    for row in read(source / "subsets.csv"):
        values = alternatives[int(row["n_links"])]
        assert len(values) == int(row["assignments"])
        assert sum(hi < 0 for _, hi in values) == int(row["stable"])
        for j, k in enumerate(("low", "high")):
            near(row["min_" + k], min(a[j] for a in values))
            near(row["max_" + k], max(a[j] for a in values))

    for row in read(source / "segments.csv"):
        left, right = Q(row["left_ms"]) / 1000, Q(row["right_ms"]) / 1000
        members = [d for d in panel if row["recorders"] == listing.tag(d["line"]) + "/" + listing.tag(d["alternate"])]
        assert len(members) == int(row["cases"])
        for delta in {left, (left + right) / 2}:
            support = [Q(0), Q(0)]
            for c in members:
                options = listing.alternative(c, row["mode"], Q(0), delta)[0]
                sign = Q(100, 29) if c["cue"] > 0 else Q(-100, 23)
                contributions = [sign * (int(k == "C") - Q(c["p"])) for k in options]
                support[0] += min(contributions)
                support[1] += max(contributions)
            near(row["low_part"], support[0])
            near(row["high_part"], support[1])
    print("Independent endpoint and exact-fraction check passed.")
    print("52 paired events, 120 contrast rows, 2048 link subsets, 128 clock segments.")


if __name__ == "__main__":
    verify(*(Path(x) for x in sys.argv[1:]))
