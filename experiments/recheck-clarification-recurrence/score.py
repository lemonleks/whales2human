"""Frozen Map Task clarification comparison. See plan.md."""

from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import random
import re
from statistics import mean
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

DIGEST = "d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416"
ROOT = "maptaskv2-2/Data/"
NITE = "{http://nite.sourceforge.net/}"
QUESTION = {"check", "query_yn", "query_w"}
REPLY = {"reply_y", "reply_n", "reply_w"}
RESPONSE = REPLY | {"clarify"}
ROLES = ("g", "f")
TICK = 10_000
TENTH = TICK // 10
LINK = re.compile(r"id\(([^)]+)\)(?:\.\.id\(([^)]+)\))?")
ASCII = re.compile("[a-zA-Z]")


def bad(node):
    return node.get("meta") == "true_meta" or node.get("aban") == "true_aban"


def read(archive, path):
    return ET.fromstring(archive.read(ROOT + path))


def ids(nodes):
    nodes = tuple(nodes)
    index = {row.attrib["id"]: pos for pos, row in enumerate(nodes)}
    if len(nodes) != len(index):
        raise ValueError("Duplicate ID")
    return nodes, index


def references(node, tables):
    for child in node.findall(NITE + "child"):
        filename, bounds = child.attrib["href"].split("#")
        match = LINK.fullmatch(bounds)
        if match is None:
            raise ValueError("Unexpected pointer syntax")
        first, last = match.groups()
        rows, index = tables[filename]
        lo, hi = index[first], index[last or first]
        if hi < lo:
            raise ValueError("Reversed pointer")
        yield from rows[lo:hi + 1]


def tick(raw):
    t = Decimal(raw) * TICK
    if not t.is_finite() or t < 0 or t != int(t):
        raise ValueError("Unsupported unshifted timestamp")
    return int(t)


def participants(archive):
    speakers = {row.attrib["id"] for row in read(archive, "corpus-resources/maptask-participants.xml").iter("speaker")}
    maps = {row.attrib["id"] for row in read(archive, "corpus-resources/maptask-landmarks.xml").iter("map")}
    graph = defaultdict(set)
    dialogues = {}
    for conv in read(archive, "corpus-resources/maptask-corpus.xml").iter("conv"):
        people = {}
        for child in conv:
            filename, link = child.attrib["href"].split("#")
            match = LINK.fullmatch(link)
            if filename != "maptask-participants.xml" or not match or match[2] or match[1] not in speakers:
                raise ValueError("Invalid participant pointer")
            people[child.attrib["role"]] = match[1]
        if tuple(sorted(people)) != ("f", "g") or len(conv) != 2 or conv.attrib["map"] not in maps:
            raise ValueError("Invalid conversation metadata")
        a, b = people["g"], people["f"]
        graph[a].add(b)
        graph[b].add(a)
        dialogues[conv.attrib["id"]] = a
    groups = {}
    for speaker in sorted(graph):
        if speaker in groups:
            continue
        stack = [speaker]
        while stack:
            person = stack.pop()
            if person not in groups:
                groups[person] = speaker
                stack.extend(graph[person])
    sizes = Counter(groups.values())
    if len(dialogues) != 128 or len(sizes) != 16 or set(sizes.values()) != {4}:
        raise ValueError("Unexpected dialogue or quartet count")
    return {dialogue: groups[speaker] for dialogue, speaker in dialogues.items()}


@dataclass(frozen=True)
class Unit:
    key: str
    start: int
    end: int
    lexical: bool


@dataclass(frozen=True)
class Entry:
    key: str
    role: str
    kind: str
    label: str
    bad: bool
    start: int
    end: int
    units: tuple


@dataclass(frozen=True)
class Case:
    dialogue: str
    quartet: str
    moves: tuple
    a_start: int
    b_end: int
    role: str
    subtype: str
    count: int
    span: int
    pace: int
    positive: bool
    recurrence: bool
    full: bool


def merged(intervals):
    spans = []
    for lo, hi in sorted(intervals):
        if spans and lo <= spans[-1][1] + TENTH:
            spans[-1] = (spans[-1][0], max(hi, spans[-1][1]))
        else:
            spans.append((lo, hi))
    return spans


def analyse(archive, dialogue, quartet, shift, counts, audit=None):
    entries, units, labels, move_tables = [], {}, {}, {}
    coverage, prior = {}, {}
    memberships, unit_owners = defaultdict(set), Counter()
    for role in ROLES:
        stem = dialogue + "." + role
        offset = shift if role == "f" else 0
        timed = stem + ".timed-units.xml"
        table = ids(read(archive, "timed-units/" + timed))
        intervals, starts = [], []
        for node in table[0]:
            if node.tag not in {"tu", "sil", "noi"}:
                continue
            start, end = (tick(node.attrib[k]) + offset for k in ("start", "end"))
            if end < start:
                raise ValueError("Reversed timestamp")
            if end > start:
                intervals.append((start, end))
            if node.tag == "tu":
                key = node.attrib["id"]
                if key in units:
                    raise ValueError("Duplicate timed unit across roles")
                unit = units[key] = Unit(key, start, end, bool(ASCII.search("".join(node.itertext()))))
                if unit.lexical and end > start:
                    starts.append(start)
        coverage[role], prior[role] = merged(intervals), sorted(starts)
        moves = stem + ".moves.xml"
        move_tables[moves] = ids(read(archive, "moves/" + moves))
        for node in move_tables[moves][0]:
            key = node.attrib["id"]
            if key in labels:
                raise ValueError("Duplicate move across roles")
            labels[key] = node.get("label", "")
            children = tuple(sorted({units[x.attrib["id"]] for x in references(node, {timed: table})
                                     if x.tag == "tu"}, key=lambda u: (u.start, u.end, u.key)))
            unit_owners.update(u.key for u in children)
            if children:
                entries.append(Entry(key, role, node.tag, labels[key], bad(node),
                                     children[0].start, max(u.end for u in children), children))
    for unit in units.values():
        if not unit_owners[unit.key]:
            entries.append(Entry(unit.key, "", "barrier", "", False, unit.start, unit.end, (unit,)))
    move_vocabulary = {
        value.text.strip() for code in read(archive, "maptask.xml").iter("code")
        if code.get("name") == "move" for attr in code if attr.get("name") == "label" for value in attr
    }
    games = {}
    tree = read(archive, f"games/{dialogue}.games.xml")
    parents = {child.attrib["id"]: node.attrib["id"]
               for node in tree.iter("game") for child in node.findall("game")}
    for node in tree.iter("game"):
        key = node.attrib["id"]
        if key in games:
            raise ValueError("Duplicate game")
        members = {x.attrib["id"] for x in references(node, move_tables) if x.tag == "move"}
        games[key] = (node.get("type"), bad(node), members)
        for member in members:
            memberships[member].add(key)

    entries.sort(key=lambda entry: entry.start)
    tied = Counter(entry.start for entry in entries)
    ordered_units = sorted(units.values(), key=lambda unit: unit.start)
    unit_starts = [unit.start for unit in ordered_units]
    strict, relaxed = [], []
    for a, b, c in zip(entries, entries[1:], entries[2:]):
        if any(tied[x.start] != 1 for x in (a, b, c)):
            counts["tied starts"] += 1
            continue
        if any(x.kind != "move" for x in (a, b, c)) or a.role != c.role or a.role == b.role:
            counts["not alternating move triple"] += 1
            continue
        if b.label not in QUESTION or c.label not in RESPONSE:
            counts["wrong question or answer class"] += 1
            continue
        common = memberships[b.key] & memberships[c.key]
        if not common:
            counts["no direct link"] += 1
            continue
        label = "clarify" if c.label == "clarify" else "plain"
        counts[("linked", label)] += 1
        reply_family_ok = c.label == "clarify" or ((b.label == "query_w") == (c.label == "reply_w"))
        if not reply_family_ok:
            counts[("reply family", label)] += 1
            continue
        if any(len(memberships[x.key]) != 1 for x in (a, b, c)):
            counts[("nonunique membership", label)] += 1
            continue
        game = next(iter(common))
        kind, flagged, members = games[game]
        if flagged or kind != b.label or sum(labels[item] in QUESTION for item in members) != 1 or sum(
            labels[item] in RESPONSE for item in members
        ) != 1:
            counts[("game flags, type or uniqueness", label)] += 1
            continue
        parent = parents.get(game)
        strict_parent = parent is not None and memberships[a.key] == {parent} and not games[parent][1]
        if not strict_parent:
            counts[("missing direct parent link", label)] += 1
        else:
            counts[("strict link", label)] += 1

        def mark(stage):
            counts[("relaxed", stage, label)] += 1
            if strict_parent:
                counts[("strict", stage, label)] += 1

        if any(x.bad or x.label == "uncodable" or x.label not in move_vocabulary for x in (a, b, c)):
            mark("move quality")
            continue
        lexical = [tuple(u for u in x.units if u.lexical) for x in (a, b, c)]
        if any(len(items) < floor for items, floor in zip(lexical, (3, 1, 3))):
            mark("too few lexical units")
            continue
        if any(unit_owners[u.key] > 1 for x in (a, b, c) for u in x.units) or any(
            u.end <= u.start for items in lexical for u in items
        ) or any(v.start <= u.start or v.start < u.end for items in lexical for u, v in zip(items, items[1:])):
            mark("ambiguous lexical boundaries")
            continue
        if not all(TENTH <= gap <= 10*TICK for gap in (b.start - a.end, c.start - b.end)):
            mark("pause")
            continue
        allowed = {u.key for entry in (a, b, c) for u in entry.units}
        if any(u.key not in allowed and u.end > u.start and u.end > a.start
               for u in ordered_units[:bisect_left(unit_starts, c.end)]):
            mark("external overlapping speech")
            continue
        if a.start < 10*TICK:
            mark("short history")
            continue
        if not all(any(lo <= a.start - 10*TICK and hi >= c.end for lo, hi in coverage[r]) for r in ROLES):
            mark("coverage")
            continue
        starts = [tuple(u.start for u in items) for items in lexical]
        gaps_a, gaps_c = (tuple(y - x for x, y in zip(starts[i], starts[i][1:])) for i in (0, 2))
        span_a, span_c = sum(gaps_a), sum(gaps_c)
        recurrence = (len(gaps_a) == len(gaps_c) and 10 * span_c >= 11 * span_a
                      and min(gaps_c) >= min(gaps_a)
                      and 5 * sum(abs(x * span_c - y * span_a) for x, y in zip(gaps_a, gaps_c))
                      <= span_a * span_c)
        short = len(starts[1]) < len(starts[0])
        pace = bisect_left(prior[a.role], a.start) - bisect_left(prior[a.role], a.start - 10*TICK)
        case = Case(dialogue, quartet, (a.key, b.key, c.key), a.start, b.end, a.role, b.label,
                    len(starts[0]), span_a, pace, label == "clarify", recurrence, recurrence and short)
        relaxed.append(case)
        if strict_parent:
            strict.append(case)
        mark("eligible")
    return strict, relaxed


def cell(case):
    return case.dialogue, case.role, case.subtype


def matching(rows):
    positives = sorted((x for x in rows if x.positive), key=lambda x: (x.dialogue, x.b_end, x.a_start, x.moves))
    controls = defaultdict(list)
    for x in rows:
        if not x.positive:
            controls[cell(x)].append(x)
    used, pairs, unmatched = set(), [], []
    mixed = len({cell(x) for x in positives} & set(controls))
    funnel = Counter()
    for case in positives:
        pool = [x for x in controls[cell(case)] if x not in used]
        stages = (
            ("ordinary_available", lambda x: True),
            ("count_band", lambda x: (case.count >= 6) == (x.count >= 6)),
            ("duration", lambda x: max(case.span, x.span) <= 2 * min(case.span, x.span)),
            ("local_time", lambda x: abs(case.b_end - x.b_end) <= 120*TICK),
            ("prior_pace", lambda x: (case.pace >= 10) == (x.pace >= 10)),
            ("no_shared_move", lambda x: not set(case.moves).intersection(x.moves)),
        )
        for stage, keep in stages:
            pool = [x for x in pool if keep(x)]
            if pool:
                funnel[stage] += 1
        if not pool:
            unmatched.append(case)
            continue
        control = min(pool, key=lambda x: (abs(case.b_end - x.b_end), x.b_end, x.a_start, x.moves[0]))
        used.add(control)
        pairs.append((case, control))
    return pairs, unmatched, mixed, funnel


def summaries(pairs):
    cells = defaultdict(list)
    for positive, ordinary in pairs:
        cells[(positive.quartet, positive.dialogue)].append(
            (positive.recurrence, ordinary.recurrence, positive.full, ordinary.full))
    by_quartet = defaultdict(list)
    for (quartet, _), rows in cells.items():
        by_quartet[quartet].append(tuple(Fraction(sum(col), len(col)) for col in zip(*rows)))
    return {q: tuple(mean(col) for col in zip(*rows)) for q, rows in by_quartet.items()}


def scores(rows):
    r_tp, r_fp, f_tp, f_fp = (mean(col) for col in zip(*rows))
    j = f_tp - f_fp
    return r_tp, r_fp, f_tp, f_fp, j, (j - (r_tp - r_fp)) / 2


def summarise(label, rows, audit=None):
    pairs, unmatched, mixed, funnel = matching(rows)
    dialogues = len({a.dialogue for a, _ in pairs})
    quartets = summaries(pairs)
    support = len(pairs) >= 30 and dialogues >= 12 and len(quartets) >= 8
    counts = Counter(a.quartet for a, _ in pairs)
    result = dict(pairs=len(pairs), dialogues=dialogues, quartets=len(quartets), support=support)
    print(f"{label}: pairs={len(pairs)} dialogues={dialogues} quartets={len(quartets)} "
          f"support={'yes' if support else 'no'}")
    print(f"  eligible clarify={sum(x.positive for x in rows)} plain={sum(not x.positive for x in rows)} "
          f"mixed_cells={mixed} unmatched_clarify={len(unmatched)}")
    print("  calipers " + " ".join(f"{key}={value}" for key, value in funnel.items()))
    if audit is not None:
        audit[label] = {
            "pairs": [
                {"dialogue": a.dialogue, "clarify": a.moves, "ordinary": b.moves,
                 "recurrence": [a.recurrence, b.recurrence], "full": [a.full, b.full]}
                for a, b in pairs
            ],
            "unmatched_clarify": [(x.dialogue, x.moves) for x in unmatched],
            "unmatched_ordinary": [
                (x.dialogue, x.moves) for x in sorted(
                    {x for x in rows if not x.positive} - {b for _, b in pairs},
                    key=lambda x: (x.dialogue, x.b_end, x.moves)
                )
            ],
        }
    if not pairs:
        return result
    print(f"  raw recurrence hits={sum(a.recurrence for a, _ in pairs)} "
          f"alarms={sum(b.recurrence for _, b in pairs)} "
          f"full hits={sum(a.full for a, _ in pairs)} alarms={sum(b.full for _, b in pairs)}")
    ordered = sorted(quartets)
    weighted = scores([quartets[q] for q in ordered])
    print("  weighted " + " ".join(f"{key}={float(value):+.6f}" for key, value in zip(
        ("recall_r", "alarm_r", "recall_f", "alarm_f", "J_full", "D"), weighted
    )))
    rng = random.Random(20261230)
    draws = [scores([quartets[rng.choice(ordered)] for _ in ordered])[4:] for _ in range(10_000)]
    bounds = tuple((sorted(x)[249], sorted(x)[9749]) for x in zip(*draws))
    print("  bootstrap " + " ".join(f"{k}=[{float(lo):+.6f},{float(hi):+.6f}]"
                                    for k, (lo, hi) in zip(("J_full", "D"), bounds)))
    biggest = min(ordered, key=lambda q: (-counts[q], q))
    omissions = {}
    for i, group in enumerate(ordered, 1):
        rest = [quartets[q] for q in ordered if q != group]
        if rest:
            omissions[group] = scores(rest)[4:]
            j, d = omissions[group]
            print(f"  omit-quartet {i:02}: pairs_removed={counts[group]} J_full={float(j):+.6f} "
                  f"D={float(d):+.6f}" + (" largest" if group == biggest else ""))
    result.update(point=weighted[4:], bounds=bounds, omissions=omissions, biggest=biggest)
    return result


def verdict(nominal, shifts):
    if not nominal["support"]:
        return "INSUFFICIENT MATCHED SUPPORT"
    j_bounds, d_bounds = nominal["bounds"]
    if (j_bounds[0] > Fraction(1, 10) and d_bounds[0] > Fraction(1, 40)
        and all(min(values) > 0 for values in nominal["omissions"].values())
        and all(x["support"] and min(x["point"]) > 0 for x in shifts)):
        return "SELECTIVE AND IMPROVED"
    if j_bounds[1] <= Fraction(1, 10) and nominal["omissions"][nominal["biggest"]][0] <= Fraction(1, 10):
        return "MEANINGFUL SPECIFICITY RULED OUT FOR THESE LABELS"
    if d_bounds[1] <= Fraction(1, 40):
        return "MEANINGFUL INCREMENT FROM SHORTNESS RULED OUT FOR THESE LABELS"
    return "INCONCLUSIVE"


def main(path, audit_path=None):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected Map Task archive digest")
    audit = {} if audit_path else None
    outcomes = []
    with ZipFile(path) as archive:
        license_text = archive.read("maptaskv2-2/00LICENSE.txt").lower()
        if b"licenses/by-sa/4.0" not in license_text and b"attribution-sharealike 4.0" not in license_text:
            raise ValueError("Unexpected archive terms")
        groups = participants(archive)
        print(f"Dialogue inventory: {len(groups)} dialogues, {len(set(groups.values()))} quartets")
        for shift in (0, -TENTH, TENTH):
            strict, relaxed, counts = [], [], Counter()
            for dialogue, group in sorted(groups.items()):
                a, b = analyse(archive, dialogue, group, shift, counts)
                strict.extend(a)
                relaxed.extend(b)
            print(f"Clock {shift / TICK:+.2f} s")
            for key, value in sorted(counts.items(), key=lambda item: str(item[0])):
                print("  " + (" / ".join(key) if isinstance(key, tuple) else key) + f": {value}")
            outcomes.append(summarise(f"strict {shift/TICK:+.2f}", strict, audit))
            summarise(f"no-parent {shift/TICK:+.2f}", relaxed, audit)
    print("Verdict:", verdict(outcomes[0], outcomes[1:]))
    if audit_path:
        audit_path.write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) == 3 else None)
