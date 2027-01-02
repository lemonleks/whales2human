"""Audit outcome-based companion selection on the published T-2405 dive roster."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, replace
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from math import prod
from pathlib import Path
from statistics import median
import subprocess


SOURCE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d:experiments/up-together/dives.csv"
DIGEST = "9a72544b91ca200d9db8b70e3905960f76bc344816eed11281f455d4b26eadc6"
PANELS = (
    ("March", "2007-03-27T21:50:00Z", "2007-03-30T00:00:00Z",
     (4400837, 4405841, 4405843, 4405963)),
    ("April", "2007-04-03T01:41:00Z", "2007-04-10T06:00:00Z",
     (4400829, 4405883, 4405910, 4405922)),
)


@dataclass(frozen=True)
class Dive:
    tag: int
    index: int
    start: int
    end: int

    @property
    def duration(self):
        return self.end - self.start

    @property
    def key(self):
        return f"{self.tag}:{self.index}"


@dataclass(frozen=True)
class Candidate:
    dive: Dive
    history: tuple
    gap_relation: str
    forecast4: int


@dataclass(frozen=True)
class Issue:
    receiver: Dive
    history: tuple
    own4: int
    candidates: tuple


def utc(text):
    value = datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp()
    if not value.is_integer() or not text.endswith("Z"):
        raise ValueError(f"expected integer UTC seconds: {text}")
    return int(value)


def read():
    data = subprocess.check_output(["git", "show", SOURCE])
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("manifest checksum mismatch")
    reader = csv.DictReader(data.decode("utf-8").splitlines())
    if reader.fieldnames != ["whale", "leaves", "turns", "back", "deepest_m"]:
        raise ValueError("unexpected header")
    spans = defaultdict(list)
    for row in reader:
        spans[int(row["whale"])].append((utc(row["leaves"]), utc(row["back"])))
    if sum(map(len, spans.values())) != 2106:
        raise ValueError("unexpected row count")
    records = {}
    for tag, rows in spans.items():
        rows.sort()
        if any(start >= end for start, end in rows) or any(
            start <= prev_start or start < prev_end
            for (prev_start, prev_end), (start, _) in zip(rows, rows[1:])
        ):
            raise ValueError(f"invalid chronology: {tag}")
        records[tag] = tuple(Dive(tag, i, *span) for i, span in enumerate(rows, 1))
    return records


def gap_relation(previous_a, a, previous_b, b):
    if all(max(previous_a.end + shift, previous_b.end) < min(a.start + shift, b.start)
           for shift in (-120, 120)):
        return "overlap"
    if a.start + 120 <= previous_b.end or b.start <= previous_a.end - 120:
        return "disjoint"
    return "ambiguous"


def previous(records, dive):
    return records[dive.tag][dive.index - 2] if dive.index > 1 else None


def own_history(records, b, last_b):
    rows = records[b.tag]
    pairs = [
        (last, now) for last, now in zip(rows[:b.index - 2], rows[1:b.index - 1])
        if b.start - 43200 <= now.start and now.end < b.start and last.end < now.start
    ][-8:]
    gap = b.start - last_b.end

    def distance(pair):
        last, now = pair
        return abs(now.start - last.end - gap) + abs(last.duration - last_b.duration), -now.start

    return tuple(now for _, now in sorted(pairs, key=distance)[:3])


def candidate(records, b, last_b, a, own4, gates):
    last_a = previous(records, a)
    if last_a is None or last_a.end >= a.start:
        gates["candidate_no_gap"] += 1
        return None
    relation = gap_relation(last_a, a, last_b, b)
    if relation == "ambiguous":
        gates["candidate_ambiguous"] += 1
        return None
    recent = [
        dive for dive in records[a.tag][:a.index - 1]
        if a.start - 43200 <= dive.start and dive.end < a.start
    ][-5:]
    history = tuple(dive for dive in recent if dive.duration > b.start - a.start)
    if len(history) < 2:
        gates["candidate_no_history"] += 1
        return None
    # Store predictions in quarter seconds so all averaging and error sums are exact.
    peer2 = 2 * a.start + median([2 * dive.duration for dive in history])
    return Candidate(a, history, relation, own4 // 2 + int(peer2))


def issue_at(records, starts, tags, b, blocked, gates):
    ongoing = []
    for tag in tags:
        if tag == b.tag or frozenset((tag, b.tag)) == blocked:
            continue
        index = bisect_right(starts[tag], b.start) - 1
        if index >= 0:
            a = records[tag][index]
            if a.start <= b.start - 300 and a.end > b.start:
                ongoing.append(a)
    ongoing.sort(key=lambda a: (-a.start, a.tag))
    gates[f"ongoing_{len(ongoing)}"] += 1
    if not ongoing:
        return None
    last_b = previous(records, b)
    if last_b is None or last_b.end >= b.start:
        gates["B_no_gap"] += 1
        return None
    history = own_history(records, b, last_b)
    if len(history) < 3:
        gates["B_no_history"] += 1
        return None
    own4 = 4 * (b.start + median([dive.duration for dive in history]))
    possible = [candidate(records, b, last_b, a, own4, gates) for a in ongoing]
    if possible[0] is None:
        gates["P_ineligible"] += 1
        return None
    eligible = tuple(item for item in possible if item is not None)
    gates[f"qualified_{len(eligible)}"] += 1
    if len(eligible) < 2:
        return None
    return Issue(b, history, own4, eligible)


def choose(ends, target):
    # Candidates are already ordered by descending start and then ascending tag ID.
    return min(range(len(ends)), key=lambda i: abs(ends[i] - target))


def score(issue):
    b = issue.receiver
    ends = tuple(item.dive.end for item in issue.candidates)
    q = choose(ends, b.end)
    tied = sum(abs(t - b.end) == abs(ends[q] - b.end) for t in ends) > 1
    offsets = [
        [item.dive.start + row.duration for row in item.history] for item in issue.candidates
    ]
    errors4 = tuple(abs(4 * b.end - item.forecast4) for item in issue.candidates)
    hits = Counter(choose(replacement, b.end) for replacement in product(*offsets))
    control_num = sum(errors4[i] * count for i, count in hits.items())
    control_den = prod(map(len, offsets))
    return (q, tied, abs(4 * b.end - issue.own4), errors4[0], errors4[q],
            control_num, control_den, tuple(hits[i] for i in range(len(ends))))


def prefix_payload(issue):
    return [
        issue.receiver.key, issue.receiver.start, issue.own4, [d.key for d in issue.history],
        [[c.dive.key, c.dive.start, c.gap_relation, c.forecast4, [h.key for h in c.history]]
         for c in issue.candidates],
    ]


def scenarios(panel):
    name, _, _, tags = panel
    yield name, None, frozenset(), None
    if name == "March":
        yield name + "_omit_4405963", 4405963, frozenset(), None
        yield name + "_omit_pair", None, frozenset((4405841, 4405963)), None
    for tag in tags:
        for delta in (-120, 120):
            yield f"{name}_shift_{tag}_{delta:+d}", None, frozenset(), (tag, delta)


def collect(records, panel, omit, blocked, shift):
    _, low, high, tags = panel
    low, high = utc(low), utc(high)
    tags = tuple(tag for tag in tags if tag != omit)
    if shift is not None:
        tag, seconds = shift
        shifted = tuple(replace(row, start=row.start + seconds, end=row.end + seconds)
                        for row in records[tag])
        records = {**records, tag: shifted}
    starts = {tag: [dive.start for dive in records[tag]] for tag in tags}
    gates = Counter()
    issues = []
    for tag in tags:
        for b in records[tag]:
            if low <= b.start < high:
                gates["indexed"] += 1
                issue = issue_at(records, starts, tags, b, blocked, gates)
                if issue is not None:
                    issues.append(issue)
    return gates, issues


def mean_rows(rows):
    error_columns = zip(*rows)
    return tuple(sum(col, Fraction()) / len(col) for col in error_columns)


def display(value):
    return "undefined" if value is None else f"{float(value):+.6f}"


def verdict(group_counts, gain, deletions):
    if sum(group_counts) < 24 or sum(n >= 4 for n in group_counts) < 3:
        return "INSUFFICIENT_SUPPORT"
    return "MEETS_TARGET" if gain >= 1 and all(d > 0 for d in deletions) else "MISSES_TARGET"


def evaluate(label, gates, issues, details, case_handle):
    serial = []
    by_tag = defaultdict(list)
    signs = Counter()
    audit_rows = []
    for issue in issues:
        q, tied, own4, p4, q4, num, den, hits = score(issue)
        c4 = Fraction(num, den)
        by_tag[issue.receiver.tag].append((own4, p4, q4, c4))
        signs["Q_changed"] += q != 0
        signs["Q_changed_FA_tied"] += q != 0 and p4 == q4 and (
            issue.candidates[0].forecast4 == issue.candidates[q].forecast4
        )
        signs["Q_forecast_changed"] += (
            issue.candidates[0].forecast4 != issue.candidates[q].forecast4
        )
        signs["all_FA_equal"] += len({a.forecast4 for a in issue.candidates}) == 1
        signs["Q_changed_all_FA_equal"] += (
            q != 0 and len({a.forecast4 for a in issue.candidates}) == 1
        )
        signs["Q_distance_tied"] += tied
        signs["distinct_FA_total"] += len({a.forecast4 for a in issue.candidates})
        for key, diff in (("Q", p4 - q4), ("control", p4 - c4)):
            signs[key + ("_better" if diff > 0 else "_worse" if diff < 0 else "_ties")] += 1
        payload = prefix_payload(issue)
        serial.append([payload, issue.receiver.end, [a.dive.end for a in issue.candidates],
                       q, int(tied), own4, p4, q4, num, den, hits])
        audit_rows.append({
            "prefix": payload, "B_return": issue.receiver.end,
            "A_returns": [a.dive.end for a in issue.candidates], "P_index0": 0,
            "Q_index0": q, "Q_distance_tied": tied,
            "errors4": [own4, p4, q4], "control_error4_num": num, "control_tuples": den,
            "control_candidate_wins": hits,
        })
    digest = sha256(json.dumps(serial, separators=(",", ":")).encode()).hexdigest()
    print(f"{label} n={len(issues)} signature={digest}")
    print(f"{label} gates " + " ".join(f"{k}={v}" for k, v in sorted(gates.items())))
    if not by_tag:
        print(f"{label} errors=undefined D=undefined control_D=undefined")
        return
    means = {tag: mean_rows(rows) for tag, rows in sorted(by_tag.items())}
    avg = mean_rows(list(means.values()))
    n_tags = len(means)
    del_q, del_c = [], []
    for excluded in means if n_tags > 1 else ():
        _, p, q, c = mean_rows([row for tag, row in means.items() if tag != excluded])
        del_q.append((p - q) / 240)
        del_c.append((p - c) / 240)
    own, p, q, c = (val / 240 for val in avg)
    print(f"{label} B_only={display(own)} P={display(p)} Q={display(q)} "
          f"control={display(c)} P_gain={display(own-p)} Q_gain={display(own-q)} "
          f"D={display(p-q)} control_D={display(p-c)}")
    print(f"{label} comparisons " + " ".join(f"{k}={v}" for k, v in sorted(signs.items())))
    if details:
        for (tag, (a, b, q_tag, c_tag)), i in zip(means.items(), range(n_tags)):
            delete = f"{display(del_q[i])}/{display(del_c[i])}" if del_q else "undefined"
            print(f"{label} B={tag} n={len(by_tag[tag])} B_only={display(a/240)} "
                  f"P={display(b/240)} Q={display(q_tag/240)} control={display(c_tag/240)} "
                  f"D={display((b-q_tag)/240)} control_D={display((b-c_tag)/240)} "
                  f"omit_B_D={delete}")
    all_a = {c.dive.key for i in issues for c in i.candidates}
    history_a = {h.key for i in issues for c in i.candidates for h in c.history}
    history_b = {h.key for i in issues for h in i.history}
    print(f"{label} sources B_tags={n_tags} A_tags={len({c.dive.tag for i in issues for c in i.candidates})} "
          f"A_dives={len(all_a)} A_history={len(history_a)} B_history={len(history_b)} "
          f"control_total_tuples={sum(row['control_tuples'] for row in audit_rows)}")
    if label == "March":
        group_counts = [len(cases) for cases in by_tag.values()]
        print(f"verdict observed={verdict(group_counts, p-q, del_q)} "
              f"control={verdict(group_counts, p-c, del_c)}")
    if case_handle:
        for row, issue in zip(audit_rows, issues):
            row.update({"scenario": label, "case_weight_den": n_tags * len(by_tag[issue.receiver.tag])})
            print(json.dumps(row, separators=(",", ":")), file=case_handle)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, help="optional JSON Lines audit outside the worktree")
    args = parser.parse_args()
    records = read()

    def report(handle):
        for panel in PANELS:
            for label, omit, blocked, shift in scenarios(panel):
                gates, issues = collect(records, panel, omit, blocked, shift)
                evaluate(label, gates, issues, label == panel[0], handle)

    if args.cases is None:
        report(None)
    else:
        with args.cases.open("w", encoding="utf-8", newline="\n") as handle:
            report(handle)


if __name__ == "__main__":
    main()
