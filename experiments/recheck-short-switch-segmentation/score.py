"""Enumerate the documented row-grouping choices for the T-1268 timing deficit."""

import argparse
import csv
import hashlib
import io
import itertools
import json
import random
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from typing import NamedTuple

PIN = "9d359f3acc23e6c5b003edc1489df3cf0dbfdd4c"
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DEPLOY = "experiments/galapagos-ocean/extensions/dominica/deployments.csv"
VIEWS = frozenset("""sw106a sw114b sw119a sw061b sw078a sw085a sw090a sw091b
    sw097a sw100b sw103a sw115b sw133a sw134a""".split())
CUT = Decimal("2.5")
TIE = Decimal(".010")
DRAWS = 999
SEEDS = (261231, 261232)
CLOCK = 3228


class Mark(NamedTuple):
    line: int
    part: int
    role: str
    start: Decimal
    duration: Decimal
    usable: bool


class Trial(NamedTuple):
    states: tuple
    count: int
    short: int
    draws: tuple
    failed: tuple

    def value(self, panel):
        return self.draws[panel] - DRAWS * self.short

    def interval(self, panel):
        low = self.value(panel)
        return low, low + self.failed[panel]


def pinned(path):
    return subprocess.check_output(["git", "show", f"{PIN}:{path}"])


def load_table(raw, digest=None):
    if digest is not None and hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"input does not match SHA-256 {digest}")
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline="")))


def dependencies(tmp):
    scripts = ("shared_pause", "pause_floor", "pause_phase", "switch_distribution")
    for path in [*(f"experiments/{name}.py" for name in scripts), DEPLOY,
                 "experiments/s19a-rows/mend.py"]:
        target = tmp / path
        target.parent.mkdir(exist_ok=True, parents=True)
        target.write_bytes(pinned(path))
    sys.path[:0] = [str(tmp / "experiments"), str(tmp / "experiments/s19a-rows")]
    import mend
    import switch_distribution as parent
    return mend, parent


def guard(tmp, path, parent, rows, changed, dates):
    original = tmp / parent.floor.parent.S19A[0]
    original.parent.mkdir()
    shutil.copyfile(path, original)
    views, _, _, tables, dates_by_line = parent.reconstruct(tmp)
    selected = []
    for choices in views.values():
        tag = max(choices, key=lambda name: (len(choices[name]), name))
        selected.extend(line for line in choices[tag] if line in dates_by_line)
    if not parent.scan("published guard", tables, selected):
        raise ValueError("published guard no longer passes")
    target = [sum(t[line] < float(CUT) for line in selected) for t in tables]
    if (len(selected), target[0], sum(target)) != (356, 230, 242595):
        raise ValueError("published short counts differ")

    groups = defaultdict(list)
    lines = itertools.count(2)
    floor = parent.floor
    for line, row in enumerate(rows, 2):
        for part in changed.get(line, [row]):
            tag = part["Tag"]
            start = Decimal(str(part["TsTo"]))
            duration = Decimal(str(part["Duration"]))
            before_cut = tag not in floor.parent.FLAGS or start < floor.parent.FLAGS[tag] - 30
            role = part["Whale"].strip()
            usable = bool(role) and part["Focal"] in ("0.0", "1.0") and before_cut
            match = floor.Mark(next(lines), role, start, duration, usable)
            groups[dates[tag], tag, part["REC"]].append(match)
    roster = defaultdict(lambda: defaultdict(list))
    for (day, tag, rec), marks in sorted(groups.items()):
        for run in floor.runs(marks, False):
            for left, right in list(itertools.pairwise(run))[2:]:
                pause = right.start - left.start - left.duration
                roster[day][tag].append((left.role != right.role, pause))
    scored = []
    for options in roster.values():
        tag = max(options, key=lambda name: (len(options[name]), name))
        scored.extend(pause for switched, pause in options[tag] if switched)
    received = (sum(gap < CUT for gap in scored), len(scored))
    print(f"published split observed {received[0]}/{received[1]}; reported 240/366")
    return received


def alternate_clock(parts, rows):
    # Same keyed ordering and tie rule as pinned mend.py --s01 for this row.
    result = [parts[0]]
    for part in parts[1:]:
        candidates = [row for row in rows if row["REC"][:6] == part["Tag"]
                      and row["Whale"] == part["Whale"]]
        def key(row):
            distance = abs(float(row["TsTo"]) - float(part["TsTo"]))
            gaps = sum(abs(float(row[f"ICI{i}"] or 0) - float(part[f"ICI{i}"] or 0)) > .002
                       for i in (1, 2, 3))
            return distance > 1, gaps, distance
        start = min(candidates, key=key)["TsTo"]
        result.append(dict(part, TsTo=start))
    return result


def build(rows, cuts, clicks, split, exact, dates, flags):
    groups = defaultdict(list)
    for line, row in enumerate(rows, 2):
        tag = row["Tag"]
        if tag not in VIEWS:
            continue
        alternatives = [clicks.get(line, [row])]
        if line in cuts:
            alternatives.append(split[line])
        if line == CLOCK:
            alternatives.append(exact)
        cutoff = Decimal(flags[tag] - 30) if tag in flags else Decimal("Infinity")
        def end(part):
            return Decimal(str(part["TsTo"])) + Decimal(str(part["Duration"]))
        attached = all(end(part) < cutoff for source in [[row], *alternatives] for part in source)
        states = []
        for option in alternatives:
            marks = []
            for number, part in enumerate(option, 1):
                start = Decimal(str(part["TsTo"]))
                duration = Decimal(str(part["Duration"]))
                role = part["Whale"].strip()
                usable = bool(role) and part["Focal"] in ("0.0", "1.0")
                usable = usable and Decimal(str(part["nClicks"])) >= 2 and duration > TIE
                marks.append(Mark(line, number, role, start, duration, usable))
            states.append(tuple(marks))
        if not attached:
            barrier = Mark(line, 1, "", Decimal(row["TsTo"]), Decimal(0), False)
            states = [(barrier,)]
        groups[dates[tag], tag, row["REC"]].append((row["Bout"], tuple(states)))
    return dict(sorted(groups.items()))


def runs(group, states, blocked):
    bouts = defaultdict(list)
    choices = iter(states)
    for bout, alternatives in group:
        chosen = alternatives[next(choices)] if len(alternatives) > 1 else alternatives[0]
        if chosen[0].line in blocked:
            original = alternatives[0][0]
            chosen = (original._replace(usable=False),)
        bouts[bout].extend(chosen)
    ready = []
    for arrivals in bouts.values():
        marks = sorted(arrivals, key=lambda mark: (mark.start, mark.line, mark.part))
        tied = {mark for left, right in itertools.pairwise(marks)
                if right.start - left.start <= TIE for mark in (left, right)}
        run = []
        for mark in marks:
            excluded = not mark.usable or mark in tied
            if run:
                step = mark.start - run[-1].start
                if excluded or not run[-1].duration <= step <= 10:
                    if len(run) >= 4:
                        ready.append(run)
                    run = []
            if not excluded:
                run.append(mark)
        if len(run) >= 4:
            ready.append(run)
    ready.sort(key=lambda run: (run[0].start, run[0].line, run[0].part))
    return ready


def seed_for(seed, rec):
    payload = "|".join((str(seed), *rec)).encode("utf-8")
    return int.from_bytes(hashlib.sha256(payload).digest(), "big")


def spaces(timing, phase, path_runs):
    blocks, anchors = [], {}
    for run in path_runs:
        # Sampling indexes do not depend on artificial ordinal IDs in the timing code.
        marks = [timing.Mark(index, m.role, m.start, m.duration, True)
                 for index, m in enumerate(run)]
        gaps, box, _ = phase.space(marks, True)
        switch = tuple(i for i, gap in enumerate(gaps) if i >= 2 and gap.a != gap.b)
        if switch:
            blocks.append((gaps, box, switch))
        else:
            # Such a run still consumes RNG draws in the parent's sampler.
            blocks.append((gaps, box, ()))
        for i in switch:
            mark = run[i + 1]
            anchors[mark.line, mark.part] = gaps[i].pause
    return blocks, anchors


def trial(rec, group, states, blocked, timing, phase, panels=SEEDS):
    path_runs = runs(group, states, blocked)
    blocks, anchors = spaces(timing, phase, path_runs)
    short = sum(gap < CUT for gap in anchors.values())
    sums, uncertainty = [], []
    for seed in panels:
        rng = random.Random(seed_for(seed, rec))
        total = failed = 0
        for _ in range(DRAWS):
            for gaps, box, switches in blocks:
                try:
                    shifted = phase.sample(gaps, box, rng)
                except ArithmeticError:
                    failed += len(switches)
                    continue
                total += sum(shifted[i] < float(CUT) for i in switches)
        sums.append(total)
        uncertainty.append(failed)
    return Trial(states, len(anchors), short, tuple(sums), tuple(uncertainty)), anchors


def grid(group, blocked):
    sizes = [len(options) for _, options in group if len(options) > 1]
    if blocked is None:
        return itertools.product(*(range(size) for size in sizes))
    return [tuple(0 for _ in sizes)]


def main_grids(groups, timing, phase, blocked=frozenset()):
    results = {}
    for rec, group in groups.items():
        local = []
        for states in grid(group, None):
            local.append(trial(rec, group, states, blocked, timing, phase)[0])
        results[rec] = local
    return results


def endpoint(results, panel, side, excluded_date=""):
    pick = min if side == "minimum" else max
    key = lambda row: row.value(panel)
    return {rec: pick(rows, key=key) for rec, rows in results.items() if rec[0] != excluded_date}


def aggregate(picks, panel):
    return {
        "eligible": sum(row.count for row in picks.values()),
        "observed": sum(row.short for row in picks.values()),
        "expected_numerator": sum(row.draws[panel] for row in picks.values()),
        "deficit_numerator": sum(row.value(panel) for row in picks.values()),
        "unresolved_width": sum(row.failed[panel] for row in picks.values()),
    }


def compact(total):
    return (f"{total['observed']}/{total['eligible']} short vs "
            f"{total['expected_numerator'] / DRAWS:.6f}; deficit "
            f"{total['deficit_numerator'] / DRAWS:+.6f}")


def summarize(label, results, dates=None):
    cases = {}
    for panel, seed in enumerate(SEEDS):
        minimum = endpoint(results, panel, "minimum")
        maximum = endpoint(results, panel, "maximum")
        uncertain = sum(row.failed[panel] for rows in results.values() for row in rows)
        lower, upper = aggregate(minimum, panel), aggregate(maximum, panel)
        if uncertain:
            left = sum(min(row.interval(panel)[0] for row in rows) for rows in results.values())
            right = sum(max(row.interval(panel)[1] for row in rows) for rows in results.values())
            print(f"{label} seed {seed}: unresolved enclosure {left / DRAWS:+.6f} to {right / DRAWS:+.6f}")
        else:
            print(f"{label} seed {seed} minimum {compact(lower)}")
            print(f"{label} seed {seed} maximum {compact(upper)}")
        cases[str(seed)] = (minimum, maximum)
        for day in dates or ():
            low = aggregate(endpoint(results, panel, "minimum", day), panel)["deficit_numerator"]
            high = aggregate(endpoint(results, panel, "maximum", day), panel)["deficit_numerator"]
            print(f"omit {day} seed {seed} conditional deficit {low / DRAWS:+.6f} to {high / DRAWS:+.6f}")
    return cases


def named_worlds(groups, results, cuts, timing, phase):
    kept = {rec: rows[0] for rec, rows in results.items()}
    split, alternate = {}, {}
    for rec, local in results.items():
        zero = local[0].states
        ones = (1,) * len(zero)
        split[rec] = next(row for row in local if row.states == ones)
        lines = [choices[0][0].line for _, choices in groups[rec] if len(choices) > 1]
        clock = tuple(2 if line == CLOCK else 1 for line in lines)
        alternate[rec] = next(row for row in local if row.states == clock)
    omitted = {rec: trial(rec, group, kept[rec].states, cuts, timing, phase)[0]
               for rec, group in groups.items()}
    for panel, seed in enumerate(SEEDS):
        for name, selection in (("kept", kept), ("split", split), ("split S01 clock", alternate),
                                ("joined rows omitted", omitted)):
            print(f"{name} seed {seed} {compact(aggregate(selection, panel))}")
    return kept, split, alternate


def compare_anchors(left, right):
    common = left.keys() & right.keys()
    return {
        "crossed": sorted(anchor for anchor in common if (left[anchor] < CUT) != (right[anchor] < CUT)),
        "lost": sorted(left.keys() - right.keys()),
        "gained": sorted(right.keys() - left.keys()),
    }


def describe(groups, results, witnesses, worlds, timing, phase):
    kept, split, alternate = worlds
    details = {}
    for panel, seed in enumerate(SEEDS):
        choices = {"all kept": kept, "all split": split, "all split S01 clock": alternate,
                   "minimum": witnesses[str(seed)][0], "maximum": witnesses[str(seed)][1]}
        panel_details = {}
        for name, picks in choices.items():
            entries = []
            tally = defaultdict(int)
            for rec, pick in picks.items():
                data, anchors = trial(rec, groups[rec], pick.states, frozenset(), timing, phase, (seed,))
                if (data.count, data.short, data.draws[0], data.failed[0]) != (
                    pick.count, pick.short, pick.draws[panel], pick.failed[panel]
                ):
                    raise ValueError("global witness recount differs")
                base = spaces(timing, phase, runs(groups[rec], kept[rec].states, frozenset()))[1]
                changes = compare_anchors(base, anchors)
                for field, marks in changes.items():
                    tally[field] += len(marks)
                lines = [states[0][0].line for _, states in groups[rec] if len(states) > 1]
                entries.append({"recording": rec, "choices": list(zip(lines, pick.states)),
                                "eligible": pick.count, "observed": pick.short,
                                "expected_numerator": pick.draws[panel],
                                "anchor_changes_from_kept": changes,
                                "anchors": [[*anchor, str(gap)] for anchor, gap in sorted(anchors.items())]})
            print(f"anchors seed {seed} {name}: {tally['crossed']} changed, "
                  f"{tally['lost']} lost, {tally['gained']} gained")
            panel_details[name] = {"total": aggregate(picks, panel), "records": entries}
        details[str(seed)] = panel_details
    grid_records = [
        {"recording": rec,
         "choices": [states[0][0].line for _, states in groups[rec] if len(states) > 1],
         "states": [row._asdict() for row in local]}
        for rec, local in results.items()
    ]
    return {"witnesses": details, "grid": grid_records}


def setup(path, dialogue, tmp):
    rows = load_table(path.read_bytes(), S19A)
    alternate = load_table(dialogue.read_bytes(), S01)
    print(f"verified S19A={S19A[:12]} S01={S01[:12]} project={PIN[:12]}")
    mend, parent = dependencies(tmp)
    dates = {row["tag"]: row["date"] for row in load_table(pinned(DEPLOY),
                                                          parent.floor.DATE_SHA)}
    cuts = {int(row["line"]): [int(n) for n in row["clicks"].split()]
            for row in load_table(pinned("experiments/s19a-rows/rows.csv")) if " " in row["clicks"]}
    clicks = mend.mend(rows, cuts, "clicks")
    split = mend.mend(rows, cuts)
    exact = alternate_clock(split[CLOCK], alternate)
    groups = build(rows, cuts, clicks, split, exact, dates, parent.floor.parent.FLAGS)
    blocked = {int(row[field]) for row in load_table(pinned("tools/shared-clicks.csv"))
               if row["table"] == "S19A" for field in ("line", "other_line")}
    return rows, parent, dates, cuts, split, groups, blocked


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("retag", type=Path)
    cli.add_argument("dialogue", type=Path)
    cli.add_argument("--cases", type=Path)
    args = cli.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        rows, parent, dates, cuts, split, groups, blocked = setup(args.retag, args.dialogue, tmp)
        guard(tmp, args.retag, parent, rows, split, dates)
        timing, phase = parent.floor, parent.phase
        results = main_grids(groups, timing, phase)
        choice_count = sum(len(options) > 1 for group in groups.values() for _, options in group)
        recordings = sorted({rec[0] for rec in groups})
        print(f"coverage {len(rows)} S19A rows; {len(recordings)} reused dates; {len(groups)} RECs; "
              f"{choice_count} retained joined rows; {sum(map(len, results.values()))} local states")
        witnesses = summarize("mixed", results, recordings)
        worlds = named_worlds(groups, results, cuts, timing, phase)
        summarize("shared-mark omission", main_grids(groups, timing, phase, blocked))
        details = describe(groups, results, witnesses, worlds, timing, phase)
        if args.cases:
            args.cases.write_text(json.dumps(details, indent=2) + "\n", encoding="utf-8")
        print("witness recount PASS")


if __name__ == "__main__":
    main()
