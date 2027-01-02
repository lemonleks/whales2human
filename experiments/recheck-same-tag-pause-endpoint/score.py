"""Reconstruct paired annotation endpoints for the frozen pause audit."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import hashlib
import io
from pathlib import Path
import random
import re
import subprocess

BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
FAULTS = "d54b9e8e33d73790ac58f35e8a3a958ce19efc8e"
EXT = "experiments/galapagos-ocean/extensions/dominica/"
RAW_HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TIE = Decimal(".010")
SHORT = Decimal(".6")
SPLIT = Decimal("2.5")
END = Decimal("10")
NEIGHBORS = {"2015-03-31", "2015-04-01"}


def ensure(condition, reason):
    if not condition:
        raise ValueError(reason)


def blob(pin, path, expected=None):
    data = subprocess.check_output(["git", "show", f"{pin}:{path}"])
    if expected is not None:
        digest = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
        ensure(digest == expected, f"Wrong blob for {path}")
    return data


def sha(data):
    return hashlib.sha256(data).hexdigest()


def rows(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline="")))


def dec(value):
    try:
        result = Decimal(value.strip())
    except InvalidOperation:
        return None
    return result if result.is_finite() else None


def tag(value):
    return re.sub(r"^sw\d{2}_", "sw", value.strip())


def gap_band(gap):
    if gap is None or not SHORT <= gap <= END:
        return ""
    return "short" if gap < SPLIT else "long"


def span(row):
    count = dec(row["nClicks"])
    if count is None or not 2 <= count <= 41 or count != int(count):
        return None
    values = [row[f"ICI{i}"].strip() for i in range(1, 41)]
    active = [dec(value) for value in values[:int(count) - 1]]
    if any(value is None or value < Decimal(".001") for value in active):
        return None
    if any(value and dec(value) != 0 for value in values[int(count) - 1:]):
        return None
    length = sum(active)
    duration = dec(row["Duration"])
    return length if duration is not None and abs(duration - length) <= Decimal(".001") else None


@dataclass(frozen=True)
class Mark:
    line: int
    tag: str
    rec: str
    onset: Decimal | None
    span: Decimal | None
    focal: Decimal | None
    voice: str


def order_marks(marks):
    ordered = sorted(marks, key=lambda item: (item.onset, item.line))
    following = {}
    tied = set()
    for left, right in zip(ordered, ordered[1:]):
        following[left.line] = right
        if right.onset - left.onset <= TIE:
            tied.update((left.line, right.line))
    return following, tied


def endpoint(anchor, following, ties, faults, risky, defective):
    mark = following.get(anchor.line)
    if mark is None:
        return None, None, None, ["edge"]
    gap = mark.onset - anchor.onset - anchor.span
    reasons = []
    if mark.line in ties:
        reasons.append("tie")
    if not gap_band(gap):
        reasons.append("outside")
    if mark.focal not in (0, 1) or not mark.voice:
        reasons.append("unknown-label")
    if mark.span is None:
        reasons.append("invalid-train")
    if mark.line in faults:
        reasons.append("fault")
    if mark.line in risky:
        reasons.append("dual-credit")
    if mark.line in defective:
        reasons.append("defective-link")
    if mark.voice and mark.focal in (0, 1) and (mark.voice == anchor.voice) != (mark.focal == 1):
        reasons.append("role-conflict")
    result = None if reasons else int(mark.focal == 0)
    return mark, gap, result, reasons


def in_attachment(mark, limits):
    start, stop = limits[mark.tag]
    end = mark.onset + mark.span + END
    if not start <= mark.onset <= end < stop:
        return False
    if mark.tag == "sw091a" and mark.onset <= 6432 <= end:
        return False
    return mark.tag != "sw078c" or end < 16346


def inputs(retag_path):
    cache = {}
    manifest = dict(line.split()[::-1] for line in blob(BASE, EXT + "outputs.sha256").decode().splitlines())
    for name in ("dialogue_context.csv", "retag_context.csv", "deployments.csv"):
        data = blob(BASE, EXT + name)
        ensure(sha(data) == manifest[name], f"Wrong hash for {name}")
        cache[name] = rows(data)
    retag_bytes = retag_path.read_bytes()
    ensure(sha(retag_bytes) == RAW_HASH, "Wrong hash for retag")
    return (
        cache["dialogue_context.csv"], cache["retag_context.csv"],
        cache["deployments.csv"], rows(retag_bytes),
        rows(blob(BASE, "tools/coda-pairs.csv", "e53c56648399f475e24362a5442157bb6596e90f")),
        rows(blob(BASE, "experiments/behaviour-labels/deployments.csv", "ae798904cb481f66eba65af4ebf4f6c482e9cdde")),
        rows(blob(FAULTS, "experiments/s19a-rows/rows.csv", "7138223b62b4a8869ad4e5764afc3c8036bdc17a")),
    )


def crosswalk(dialogue, retag_context, retag):
    ensure(len(retag) == 3933, "Wrong retag count")
    contexts = {int(item["row"]): item for item in retag_context}
    ensure(len(retag_context) == 3933 and set(contexts) == set(range(2, 3935)), "Bad retag context lines")
    ensure(all(tag(row["Tag"]) == contexts[line]["tag"] for line, row in enumerate(retag, 2)), "Retag context tag disagreement")
    ensure(len(dialogue) == 3840 and {int(item["row"]) for item in dialogue} == set(range(2, 3842)), "Bad dialogue lines")
    ship = [int(item["ship_row"]) for item in dialogue if item["ship_row"]]
    ensure(len(ship) == len(set(ship)) == 1083 and min(ship) > 0, "Wrong workbook bridge count")
    links = set()
    for item in dialogue:
        if not item["retag_row"]:
            continue
        line = int(item["retag_row"])
        ensure(line in contexts and line not in links, "Nonunique retag bridge")
        other = contexts[line]
        ensure(item["ship_row"] and item["ship_row"] == other["ship_row"] and item["tag"] == other["tag"], "Bridge key disagreement")
        links.add(line)
    ensure(len(links) == 1077, "Wrong retag bridge count")
    return contexts


def link_inventory(pairs):
    duplicate = defaultdict(set)
    defective = set()
    for row in pairs:
        table = row["table"]
        if table not in ("dialogues", "S19A") or tag(row["tag"]) == tag(row["other_tag"]):
            continue
        locators = {int(row["line"]), int(row["other_line"])}
        duplicate[table].update(locators)
        if table == "S19A" and (int(row["part"]) != 0 or row["click_twice"].strip()):
            defective.update(locators)
    return duplicate, defective


def raw_series(retag):
    marks = {}
    series = defaultdict(list)
    for line, row in enumerate(retag, 2):
        mark = Mark(line, tag(row["Tag"]), row["REC"].strip(), dec(row["TsTo"]), span(row), dec(row["Focal"]), row["Whale"].strip())
        marks[line] = mark
        series[mark.tag, mark.rec].append(mark)
    following = {}
    ties = set()
    spoiled = set()
    for key, group in series.items():
        if any(item.onset is None for item in group):
            spoiled.add(key)
            continue
        next_marks, near = order_marks(group)
        following.update(next_marks)
        ties.update(near)
    return marks, following, ties, spoiled


def score_cases(data):
    dialogue, retag_context, deployments, retag, pairs, attachment, faults_table = data
    contexts = crosswalk(dialogue, retag_context, retag)
    duplicates, defective = link_inventory(pairs)
    dates = {item["tag"]: item["date"] for item in deployments}
    limits = {tag(item["tag"]): (dec(item["on_whale_s"]), dec(item["off_whale_s"])) for item in attachment}
    faults = {int(item["line"]) for item in faults_table}
    risky = {line for line, item in contexts.items() if item["dual_credit"] == "1"}
    marks, following, ties, spoiled = raw_series(retag)
    cases = []
    for item in dialogue:
        line = int(item["row"])
        band = gap_band(dec(item["next_gap_s"]))
        relation = item["next_role"]
        case = dict(s01=line, date=dates[item["tag"]], tag=item["tag"], rec="", retag=item["retag_row"], next_retag="", band=band,
                    s01_gap=item["next_gap_s"], s01_role=relation, next_gap="", next_band="", next_role="", linked_successor=0,
                    state="", reasons="", weight=0)
        cases.append(case)
        if not item["ship_row"]:
            case["state"] = "no-workbook"
            continue
        if not item["retag_row"]:
            case["state"] = "no-retag"
            continue
        mark = marks[int(item["retag_row"])]
        case["rec"] = mark.rec
        context = contexts[mark.line]
        known_duplicate = line in duplicates["dialogues"] or mark.line in duplicates["S19A"]
        flags = [item[k] for k in ("view_risk", "dual_credit", "retag_risk")] + [context[k] for k in ("view_risk", "dual_credit")]
        if known_duplicate or "1" in flags:
            case["state"] = "ambiguous-anchor-view"
        elif mark.tag in ("sw133a", "sw133b"):
            case["state"] = "may-12-screen"
        elif not mark.rec or (mark.tag, mark.rec) in spoiled:
            case["state"] = "unusable-rec"
        elif (mark.focal != 1 or not mark.voice or mark.line in ties or mark.span is None or mark.line in faults
              or item["single_click"] != "0" or item["duration_flag"] != "0"):
            case["state"] = "invalid-anchor"
        elif mark.tag not in limits or None in limits[mark.tag] or not in_attachment(mark, limits):
            case["state"] = "attachment-or-clock"
        elif relation not in ("same", "other"):
            case["state"] = f"s01-{relation}"
        elif not band:
            case["state"] = "s01-outside" if item["next_gap_s"] else "s01-gap-missing"
        else:
            successor, gap, response, reasons = endpoint(mark, following, ties, faults, risky, defective)
            case["state"] = "unresolved" if reasons else "resolved"
            case["reasons"] = ";".join(reasons)
            if successor is not None:
                case["next_retag"] = successor.line
                case["next_gap"] = str(gap)
                case["next_band"] = gap_band(gap)
                case["linked_successor"] = int(successor.line in duplicates["S19A"])
            if response is not None:
                case["next_role"] = "other" if response else "same"
    return cases


def grouped(cases):
    groups = defaultdict(lambda: defaultdict(list))
    for item in cases:
        groups[item["date"]][item["band"]].append(item)
    return {key: value for key, value in sorted(groups.items()) if value["short"] and value["long"]}


def rates(cases):
    n = len(cases)
    original = sum(case["s01_role"] == "other" for case in cases)
    substitute = sum(case["next_role"] == "other" for case in cases)
    unknown = sum(not case["next_role"] for case in cases)
    return Fraction(original, n), Fraction(substitute, n), Fraction(substitute + unknown, n)


def contrasts(bands):
    short, long = rates(bands["short"]), rates(bands["long"])
    return short[0] - long[0], short[1] - long[2], short[2] - long[1]


def means(triples):
    return tuple(sum(part, Fraction(0)) / len(triples) for part in zip(*triples))


def retention(triple):
    if not triple:
        return ()
    original, lower, upper = triple
    return lower - original / 2, upper - original / 2


def pct(values):
    return " ".join(f"{100 * float(value):+.2f}" for value in values) or "none"


def bootstrap(triples):
    rng = random.Random(1268)
    draw = [means(rng.choices(triples, k=len(triples))) for _ in range(5000)]
    sorted_columns = [sorted(part) for part in zip(*draw)]
    return [tuple(part[index] for index in (124, 4874)) for part in sorted_columns]


def diagnostics(cases, groups):
    for name, selected in (
        ("paired-resolved", [item for item in cases if item["state"] == "resolved"]),
        ("same-pause-band", [item for item in cases if item["state"] == "resolved" and item["band"] == item["next_band"]]),
    ):
        panels = grouped(selected)
        detail = [item for band in panels.values() for group in band.values() for item in group]
        delta = means([contrasts(bands) for bands in panels.values()])
        changes = Counter((item["band"], item["s01_role"], item["next_role"]) for item in detail)
        print(f"{name} n={len(detail)} dates={len(panels)} contrast {pct(delta[:2])}")
        for band in ("short", "long"):
            print(f"{name} {band} same-other={changes[band, 'same', 'other']} other-same={changes[band, 'other', 'same']}")
    migrating = Counter((item["band"], item["next_band"]) for item in cases if item["state"] == "resolved")
    print("resolved band table", dict(sorted(migrating.items())))
    for band in ("short", "long"):
        votes = [item for group in groups.values() for item in group[band]]
        print(f"{band}: anchors={len(votes)} original-other={sum(item['s01_role']=='other' for item in votes)} "
              f"alternate-other={sum(item['next_role']=='other' for item in votes)} "
              f"alternate-same={sum(item['next_role']=='same' for item in votes)}")
    records = {(item["tag"], item["rec"]) for item in cases}
    successors = [item["next_retag"] for item in cases if item["next_retag"]]
    print(f"represented recordings={len(records)} tags={len({tag for tag, _ in records})} "
          f"distinct successors={len(set(successors))} repeats={len(successors)-len(set(successors))} "
          f"linked resolved successors={sum(item['linked_successor'] for item in cases if item['state']=='resolved')}")
    print("unresolved reasons", dict(sorted(Counter(item["reasons"].split(";")[0] for item in cases if item["reasons"]).items())))


def aggregate(cases):
    selected = [item for item in cases if item["state"] in ("resolved", "unresolved")]
    groups = grouped(selected)
    triples = {date: contrasts(bands) for date, bands in groups.items()}
    main = means(list(triples.values()))
    print(f"inventory S01={len(cases)} linked={sum(bool(item['retag']) for item in cases)}")
    print("anchor states", dict(sorted(Counter(item["state"] for item in cases).items())))
    for state in ("no-workbook", "no-retag", "ambiguous-anchor-view"):
        strata = Counter((item["date"], item["band"], item["s01_role"]) for item in cases if item["state"] == state)
        print(f"{state} by date, band, relation", dict(sorted(strata.items())))
    main_cases = []
    omissions = []
    resolved = Counter()
    resolved_dates = 0
    for date, bands in groups.items():
        reduced = means([value for key, value in triples.items() if key != date])
        omissions.append(retention(reduced))
        n = []
        for band in ("short", "long"):
            votes = bands[band]
            count = sum(bool(item["next_role"]) for item in votes)
            resolved[band] += count
            n.append(count)
            for item in votes:
                item["weight"] = str(Fraction(1, len(groups) * len(votes)))
            main_cases.extend(votes)
        resolved_dates += all(n)
        print(f"{date} {len(bands['short'])}/{len(bands['long'])} resolved={n[0]}/{n[1]} "
              f"contrasts {pct(triples[date])} omit-retention {pct(omissions[-1])}")
    uncovered = Counter((item["date"], item["band"]) for item in selected if item["date"] not in groups)
    print("one-band dates", dict(sorted(uncovered.items())))
    no_adjacent = retention(means([value for date, value in triples.items() if date not in NEIGHBORS]))
    omissions.append(no_adjacent)
    pooled = defaultdict(list)
    for date in sorted(NEIGHBORS & groups.keys()):
        for band in ("short", "long"):
            pooled[band].extend(groups[date][band])
    merged = [value for date, value in triples.items() if date not in NEIGHBORS]
    if pooled:
        merged.append(contrasts(pooled))
    print(f"omitting dm090+dm091 retention {pct(no_adjacent)}")
    print(f"pooling dm090+dm091 contrasts {pct(means(merged))}")
    print(f"primary anchors={len(main_cases)} dates={len(groups)} resolved-in-both={resolved_dates}")
    print(f"primary contrasts {pct(main)} pp")
    print(f"primary retention {pct(retention(main))} pp")
    if main:
        print(f"alternate minus original {pct([main[1]-main[0], main[2]-main[0]])} pp")
        print("date bootstrap intervals", [pct(pair) for pair in bootstrap(list(triples.values()))])
    diagnostics(main_cases, groups)
    eligible = main and main[0] > 0 and resolved_dates >= 5 and min(resolved.values()) >= 20
    all_retention = [retention(main), *omissions]
    verdict = "unresolved"
    if eligible and all(bound and bound[0] > 0 for bound in all_retention):
        verdict = "retains-half"
    elif eligible and all(bound and bound[1] < 0 for bound in all_retention):
        verdict = "sensitive"
    print(f"verdict {verdict}")


def self_test():
    def case(original, alternate):
        return {"s01_role": original, "next_role": alternate}

    original = {"short": [case("other", "other")], "long": [case("same", "same")]}
    reverse = {"short": [case("other", "same")], "long": [case("same", "other")]}
    missing = {"short": [case("other", "")], "long": [case("same", "same")]}
    ensure(contrasts(original) == (1, 1, 1), "Agreement test")
    ensure(contrasts(reverse) == (1, -1, -1), "Reversal test")
    ensure(retention(contrasts(missing)) == (Fraction(-1, 2), Fraction(1, 2)), "Unknown test")
    ensure([gap_band(Decimal(value)) for value in (".5999", ".6", "2.5", "10", "10.001")] == ["", "short", "long", "long", ""], "Band boundaries")
    anchor = Mark(2, "sw061b", "x", Decimal(0), Decimal(1), Decimal(1), "a")
    doubtful = Mark(3, "sw061b", "x", Decimal(2), Decimal(1), None, "b")
    later = Mark(4, "sw061b", "x", Decimal(3), Decimal(1), Decimal(0), "b")
    moved = Mark(4, "sw061b", "x", Decimal(9), Decimal(1), Decimal(0), "c")
    for last in (later, moved):
        next_rows, ties = order_marks([last, anchor, doubtful])
        chosen, gap, response, reasons = endpoint(anchor, next_rows, ties, set(), set(), set())
        ensure(chosen == doubtful and gap == 1 and response is None and reasons == ["unknown-label"], "Must not replace doubtful mark")
    tied = Mark(5, "sw061b", "x", Decimal("2.010"), Decimal(1), Decimal(0), "b")
    next_rows, ties = order_marks([anchor, tied, doubtful])
    ensure(endpoint(anchor, next_rows, ties, set(), set(), set())[-1][0] == "tie", "Inclusive tie")
    dupes, defects = link_inventory([dict(table="S19A", tag="sw061b", other_tag="sw061c", line="2", other_line="99", part="1", click_twice="")])
    ensure(dupes["S19A"] == defects == {2, 99}, "Both candidate views")
    print("synthetic agreement, reversal, missing endpoint and timing checks passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retag", type=Path, required=True)
    parser.add_argument("--details", type=Path)
    args = parser.parse_args()
    self_test()
    cases = score_cases(inputs(args.retag))
    aggregate(cases)
    if args.details:
        with args.details.open("w", newline="", encoding="utf-8") as stream:
            output = csv.DictWriter(stream, fieldnames=cases[0])
            output.writeheader()
            output.writerows(cases)


if __name__ == "__main__":
    main()
