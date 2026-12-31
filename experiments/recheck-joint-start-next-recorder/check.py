"""Replay the fixed T-1806 clock and compare listed endpoints across tags."""
import argparse
import csv
import hashlib
import importlib.util
import io
import json
import subprocess
import tempfile
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from dataclasses import dataclass
from decimal import Decimal as D, InvalidOperation
from pathlib import Path

BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
DIGEST = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
ALTERNATE = {
    "sw119a": ("sw119b",), "sw078a": ("sw078c", "sw078b"),
    "sw090a": ("sw090b",), "sw091b": ("sw091a",), "sw100b": ("sw100a",),
}
GUARD = D(".401")
TIE = D(".010")
UNKNOWN = frozenset((0, 1))


def pinned(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"])


def rows(raw):
    return csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))


def number(value):
    try:
        x = D(value.strip())
    except InvalidOperation:
        return None
    return x if x.is_finite() else None


@dataclass(frozen=True)
class Mark:
    line: int
    tag: str
    rec: str
    bout: str
    focal: int | None
    role: D | None
    time: D | None
    gaps: tuple

    @property
    def complete(self):
        return self.time is not None and len(self.gaps) >= 2 and all(
            gap is not None and gap > 0 for gap in self.gaps
        )


def read_marks(raw):
    marks = {}
    recordings = defaultdict(list)
    for line, row in enumerate(rows(raw), 2):
        size = number(row["nClicks"])
        count = int(size) if size is not None and size == int(size) and 3 <= size <= 41 else 0
        gaps = tuple(number(row[f"ICI{k}"]) for k in range(1, count))
        focal = number(row["Focal"])
        mark = Mark(line, row["Tag"].strip(), row["REC"].strip(), row["Bout"].strip(),
                    int(focal) if focal in (0, 1) else None, number(row["Whale"]),
                    number(row["TsTo"]), gaps)
        marks[line] = mark
        if mark.time is not None:
            recordings[mark.tag, mark.rec].append(mark)
    for marks_in_rec in recordings.values():
        marks_in_rec.sort(key=lambda mark: (mark.time, mark.line))
    return marks, recordings


def read_links(raw, marks):
    links = defaultdict(list)
    for row in rows(raw):
        if row["table"] != "S19A":
            continue
        left, right = (marks[int(row[key])] for key in ("line", "other_line"))
        if (left.tag, right.tag) != (row["tag"], row["other_tag"]):
            raise ValueError(f"Pair list does not address S19A marks {left.line}/{right.line}")
        shift = D(row["other_tag_later_s"])
        damaged = row["part"] != "0" or row["click_twice"] not in ("", "0")
        links[left.line, right.tag].append((right, shift, damaged))
        links[right.line, left.tag].append((left, -shift, damaged))
    return links


def read_shared(raw):
    return {int(row[key]) for row in rows(raw) if row["table"] == "S19A"
            for key in ("line", "other_line")}


def counterpart(mark, tag, links):
    edges = links.get((mark.line, tag), ())
    if len(edges) != 1:
        return None
    other, shift, damaged = edges[0]
    if (damaged or len(links.get((other.line, mark.tag), ())) != 1 or
            not (mark.complete and other.complete)):
        return None
    ons = abs(other.time - mark.time - shift) <= TIE
    gaps = all(abs(a - b) <= TIE for a, b in zip(mark.gaps[:2], other.gaps[:2]))
    return other if ons and gaps else None


def choose_anchor(opener, links):
    for tag in ALTERNATE.get(opener.tag, ()):
        other = counterpart(opener, tag, links)
        if (other and opener.focal is not None and other.focal is not None
                and (opener.focal, other.focal) != (1, 1)):
            return other
    return None


def discontinuity(anchor):
    low, high = anchor.time - GUARD, anchor.time + 16 + GUARD
    return (anchor.tag == "sw078c" and high >= 16346 or
            anchor.tag == "sw091a" and low <= 6432 <= high)


def candidates(marks, anchor_time, guard):
    issue, deadline = anchor_time + 1, anchor_time + 16
    earliest_certain = next((m.time for m in marks if issue + guard < m.time <= deadline - guard), None)
    kept = [m for m in marks if issue - guard < m.time <= deadline + guard
            and (earliest_certain is None or m.time <= earliest_certain + TIE)]
    return kept, earliest_certain is None


def sound_credit(mark, shared):
    return (mark.complete and mark.line not in shared and mark.focal is not None
            and mark.role is not None and all(gap > D(".001") for gap in mark.gaps))


def credit(mark, anchor, ref, links, shared, corroborated):
    partner = counterpart(mark, ref.tag, links)
    if partner is None:
        relation = "unmatched"
    elif partner.line == ref.line:
        relation = "same"
    else:
        relation = "replacement"
    dual = bool(partner and mark.focal == partner.focal == 1)
    if not (sound_credit(mark, shared) and mark.bout and mark.bout == anchor.bout):
        return UNKNOWN, relation, dual
    if partner is not None:
        if dual or not sound_credit(partner, shared):
            return UNKNOWN, relation, dual
        return frozenset((1 - partner.focal,)), relation, dual
    if links.get((mark.line, ref.tag)):
        return UNKNOWN, "link-conflict", dual
    if mark.focal == 1 and not corroborated:
        return frozenset((1,)), relation, dual
    return UNKNOWN, relation, dual


def window(marks, anchor, ref, links, shared, guard, corroborated=False):
    possible, absent = candidates(marks, anchor.time, guard)
    alternatives = set(UNKNOWN) if absent else set()
    evidence = []
    for mark in possible:
        values, relation, dual = credit(mark, anchor, ref, links, shared, corroborated)
        alternatives.update(values)
        evidence.append((mark.line, sorted(values), relation, dual))
    return {"values": sorted(alternatives), "evidence": evidence, "absent": absent,
            "bracket": bool(marks and marks[-1].time >= anchor.time + 16 + guard)}


def replay_parent(input_dir):
    with tempfile.TemporaryDirectory() as tmp:
        staging = Path(tmp)
        for name in ("score.py", "duration-risk.py", "inputs.sha256"):
            (staging / name).write_bytes(pinned(f"experiments/after-overlap/{name}"))
        spec = importlib.util.spec_from_file_location("duration_risk", staging / "duration-risk.py")
        duration = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(duration)
        parent_log = io.StringIO()
        ledger = staging / "parent.csv"
        with redirect_stdout(parent_log):
            duration.main(input_dir, ledger)
        cases = list(rows(ledger.read_bytes()))
        scored = sum(row["status"].startswith("scored:y") for row in cases)
        if (len(cases), scored) != (498, 483) or "rho_end=-0.705942 " not in parent_log.getvalue():
            raise ValueError("Published #2049 case totals or coefficient differ")

        # Reconstruct the original pair and next-row IDs, which the ledger omits.
        score = duration.score
        codas, _ = score.read_s19a(input_dir)
        score.mark_disputed(codas)
        study = score.Study(duration.deduplicate([c for c in codas if c.tag in duration.VIEWS]))
        pairs = {case.line: case for case in study.pairs_all}
        out = []
        for row in cases:
            case = pairs[int(row["source_line"])]
            if not row["status"].startswith("scored:y"):
                out.append((case, row, None, None))
                continue
            next_mark = case.home.outcome(case.t + 1)
            y = int(row["status"][-1])
            if next_mark.t != D(row["next_start"]) or 1 - next_mark.focal != y:
                raise ValueError(f"Pinned parent endpoint mismatch at {case.line}")
            p = min(D(".99"), max(D(".01"), D(row["p_nonwearer"])))
            out.append((case, row, y, p))
        return out


def inputs(input_dir):
    raw = (input_dir / "retag.csv").read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("S19A digest differs")
    return (raw, pinned("tools/coda-pairs.csv"), pinned("tools/shared-clicks.csv"))


def compare(input_dir):
    raw, edge_raw, shared_raw = inputs(input_dir)
    marks, recordings = read_marks(raw)
    links, shared = read_links(edge_raw, marks), read_shared(shared_raw)
    panel, census = [], Counter()
    for case, row, y, p in replay_parent(input_dir):
        key = (case.date, case.cue)
        if y is None:
            census[key + (row["status"],)] += 1
            continue
        opener = marks[case.line]
        alternate = choose_anchor(opener, links)
        if alternate is None:
            census[key + ("no-common-opener",)] += 1
            continue
        if discontinuity(alternate):
            census[key + ("clock-discontinuity",)] += 1
            continue
        census[key + ("paired",)] += 1
        # The endpoint scans below cannot revise the selected opener or fixed parent inputs.
        ref = marks[case.home.outcome(case.t + 1).line]
        joiner = marks[case.pair[1].line]
        partner = counterpart(joiner, alternate.tag, links)
        mutual = bool(partner and partner.rec == alternate.rec and partner.bout
                      and partner.bout == alternate.bout and {partner.focal, joiner.focal} == {0, 1})
        local = recordings[alternate.tag, alternate.rec]
        panel.append({"date": case.date, "cue": case.cue, "line": case.line,
                      "alternate": alternate.line, "reference_next": ref.line, "y": y, "p": str(p),
                      "mutual_joiner": mutual, "joiner_line": joiner.line,
                      "nominal": window(local, alternate, ref, links, shared, D(0)),
                      "guarded": window(local, alternate, ref, links, shared, GUARD),
                      "corroborated": window(local, alternate, ref, links, shared, GUARD, True)})
    return panel, census


def metrics(panel, field):
    comp = [c for c in panel if c["cue"] == .5]
    wearer = [c for c in panel if c["cue"] == -.5]
    if not comp or not wearer:
        return None
    def mean(arm, value):
        return sum(D(value(c)) - D(c["p"]) for c in arm) / len(arm)
    ref = mean(comp, lambda c: c["y"]) - mean(wearer, lambda c: c["y"])
    low = mean(comp, lambda c: min(c[field]["values"])) - mean(wearer, lambda c: max(c[field]["values"]))
    high = mean(comp, lambda c: max(c[field]["values"])) - mean(wearer, lambda c: min(c[field]["values"]))
    return ref, low, high


def metric_line(label, panel, field):
    value = metrics(panel, field)
    if value is None:
        print(f"{label} n={len(panel)} contrast=undefined (empty arm)")
        return
    ref, low, high = value
    print(f"{label} n={len(panel)} reference={ref:+.6f} alternate=[{low:+.6f},{high:+.6f}] "
          f"shift=[{low-ref:+.6f},{high-ref:+.6f}]")


def group(date):
    return "090+091" if date in ("090", "091") else date


def summarize(panel, census):
    print("PARENT ledger=498 scored=483 rho_end=-0.705942")
    for (date, cue, gate), count in sorted(census.items()):
        print(f"CENSUS {date} {cue:+.1f} {gate}={count}")
    for field in ("nominal", "guarded", "corroborated"):
        metric_line(field.upper(), panel, field)
        certain = [c for c in panel if len(c[field]["values"]) == 1]
        metric_line(f"{field.upper()}_CERTAIN", certain, field)
        for cue in (.5, -.5):
            arm = [c for c in panel if c["cue"] == cue]
            transitions = Counter((c["y"], "".join(map(str, c[field]["values"]))) for c in arm)
            relations = Counter(",".join(sorted({rel for _, _, rel, _ in c[field]["evidence"]})) or "none"
                                for c in arm)
            print(f"ARM {field} {cue:+.1f} n={len(arm)} transitions={dict(sorted(transitions.items()))} "
                  f"relations={dict(sorted(relations.items()))} absent={sum(c[field]['absent'] for c in arm)} "
                  f"bracket={sum(c[field]['bracket'] for c in arm)} "
                  f"dual={sum(any(e[3] for e in c[field]['evidence']) for c in arm)}")
    metric_line("MUTUAL_JOINER", [c for c in panel if c["mutual_joiner"]], "guarded")
    for date in sorted({c["date"] for c in panel}):
        metric_line(f"DATE {date}", [c for c in panel if c["date"] == date], "guarded")
        metric_line(f"OMIT {date}", [c for c in panel if c["date"] != date], "guarded")
    metric_line("OMIT 090+091", [c for c in panel if group(c["date"]) != "090+091"], "guarded")
    support = []
    for cue in (.5, -.5):
        arm = [c for c in panel if c["cue"] == cue and len(c["guarded"]["values"]) == 1]
        support.append((len(arm), len({group(c["date"]) for c in arm})))
    print(f"SUPPORT guarded_certain={support}")
    value = metrics(panel, "guarded")
    if value is None or value[0] >= 0 or any(n < 5 or blocks < 2 for n, blocks in support):
        verdict = "inconclusive: credit or encounter support"
    elif value[2] < 0:
        verdict = "negative sign stable on paired listings"
    elif value[1] >= 0:
        verdict = "negative sign excluded on paired listings"
    else:
        verdict = "direction unresolved across admissible endpoints"
    print(f"VERDICT {verdict}")


def self_test():
    def mark(line, tag, t, focal):
        return Mark(line, tag, "r", "b", focal, D(1), D(t), (D(".1"), D(".1")))
    anchor = mark(1, "B", "0", 0)
    ref = mark(2, "A", "3", 1)
    same = mark(3, "B", "3", 0)
    later = mark(4, "B", "4", 1)
    other = mark(5, "A", "4", 0)
    dual = mark(6, "B", "3", 1)
    links = {
        (3, "A"): [(ref, D(0), False)], (2, "B"): [(same, D(0), False)],
        (4, "A"): [(other, D(0), False)], (5, "B"): [(later, D(0), False)],
    }
    assert window([same, later], anchor, ref, links, set(), GUARD)["values"] == [0]
    changed = window([later], anchor, ref, links, set(), GUARD)
    assert changed["values"] == [1] and changed["evidence"][0][2] == "replacement"
    links[(6, "A")], links[(2, "B")] = [(ref, D(0), False)], [(dual, D(0), False)]
    tested = window([dual, later], anchor, ref, links, set(), GUARD)
    assert tested["values"] == [0, 1] and tested["evidence"][0][3]
    edge = mark(7, "B", "1", 1)
    assert candidates([edge, later], D(0), D(0)) == ([later], False)
    assert candidates([edge, later], D(0), GUARD) == ([edge, later], False)
    near = mark(8, "B", "4.010", 0)
    assert candidates([later, near], D(0), D(0)) == ([later, near], False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--case-list", type=Path, help="write a derived audit to a private path")
    args = parser.parse_args()
    self_test()
    panel, census = compare(args.inputs.resolve())
    summarize(panel, census)
    if args.case_list:
        args.case_list.write_text(json.dumps(panel, indent=2) + "\n", encoding="utf-8")
