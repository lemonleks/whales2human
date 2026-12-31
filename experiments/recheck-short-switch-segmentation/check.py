"""Independently rebuild switch streams and replay the primary endpoint grid."""

import argparse
import itertools
import json
import random
import shutil
import sys
import tempfile
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import CUT, DRAWS, SEEDS, TIE, VIEWS, Mark, seed_for, setup


def streams(group, states):
    by_bout = defaultdict(list)
    selection = dict(states)
    for bout, variants in group:
        line = variants[0][0].line
        by_bout[bout].extend(variants[selection.get(line, 0)])
    segments = []
    for track in by_bout.values():
        track.sort(key=lambda mark: (mark.start, mark.line, mark.part))
        boundaries = {i for i, mark in enumerate(track) if not mark.usable}
        for index in range(1, len(track)):
            if track[index].start - track[index - 1].start <= TIE:
                boundaries.update((index - 1, index))
        begin = 0
        for i in range(len(track) + 1):
            if i == len(track) or i in boundaries:
                if i - begin >= 4:
                    segments.append(track[begin:i])
                begin = i + 1
            elif i > begin:
                distance = track[i].start - track[i - 1].start
                if distance < track[i - 1].duration or distance > 10:
                    if i - begin >= 4:
                        segments.append(track[begin:i])
                    begin = i
    segments.sort(key=lambda track: (track[0].start, track[0].line, track[0].part))
    return segments


def table(group, states, floor, phase):
    blocks, observed = [], {}
    for track in streams(group, states):
        marks = [floor.Mark(i, m.role, m.start, m.duration, True)
                 for i, m in enumerate(track)]
        gaps, bounds, _ = phase.space(marks, True)
        lengths = []
        for i, mark in enumerate(track[1:]):
            prev = track[i]
            step = mark.start - prev.start
            pause = step - prev.duration
            is_target = i >= 2 and prev.role != mark.role
            if is_target:
                observed[mark.line, mark.part] = pause
            lengths.append((prev.role, mark.role, float(step), float(pause), is_target))
        blocks.append((tuple(lengths), tuple(bounds.items())))
        if len(gaps) != len(lengths):
            raise ValueError("independent run length differs from parent")
    return blocks, observed


def shifted_count(blocks, rng):
    short = 0
    for coordinates, bounds in blocks:
        for _ in range(100000):
            shifts = {r: rng.uniform(low, high) if low < high else low for r, (low, high) in bounds}
            local = 0
            for left, right, step, gap, is_target in coordinates:
                delta = shifts[right] - shifts[left]
                moved = gap + delta
                if moved < 0 or step + delta > 10:
                    break
                if is_target and moved < 2.5:
                    local += 1
            else:
                short += local
                break
        else:
            raise ArithmeticError("independent sample could not place a run")
    return short


def local_grid(rec, group, floor, phase):
    states = [[(variants[0][0].line, option) for option in range(len(variants))]
              for _, variants in group if len(variants) > 1]
    for combination in itertools.product(*states):
        blocks, observed = table(group, combination, floor, phase)
        hits = sum(gap < CUT for gap in observed.values())
        control = []
        for seed in SEEDS:
            rng = random.Random(seed_for(seed, rec))
            control.append(sum(shifted_count(blocks, rng) for _ in range(DRAWS)) if hits or observed else 0)
        yield tuple(option for _, option in combination), len(observed), hits, control


def synthetic(floor, phase):
    def m(line, role, start, length):
        return Mark(line, 1, role, Decimal(start), Decimal(length), True)
    first = m(2, "a", "0", "1")
    second = m(3, "a", "3", "1")
    before = m(4, "a", "6", "1")
    earlier_end = before._replace(duration=Decimal(".4"))
    after = m(5, "b", "9.2", "1")
    later = m(6, "a", "12", "1")
    proposed = [("1", ((first,),)), ("1", ((second,),)), ("1", ((before,), (earlier_end,))),
                ("1", ((after,),)), ("1", ((later,),))]
    _, original = table(proposed, ((4, 0),), floor, phase)
    _, changed = table(proposed, ((4, 1),), floor, phase)
    if not (original[5, 1] < CUT <= changed[5, 1] and original[6, 1] == changed[6, 1]):
        raise ValueError("synthetic tests did not preserve the expected moving and fixed gaps")


def baseline_delta(retag, root, groups, parent):
    source = root / parent.floor.parent.S19A[0]
    source.parent.mkdir()
    shutil.copyfile(retag, source)
    original = {}
    for rec, marks in parent.floor.read_marks(root).items():
        if rec[1] not in VIEWS:
            continue
        for run in parent.floor.runs(marks, False):
            for i, (before, after) in enumerate(itertools.pairwise(run)):
                if i >= 2 and before.role != after.role:
                    original[after.line, 1] = after.start - before.start - before.duration
    kept = {}
    for group in groups.values():
        kept.update(table(group, (), parent.floor, parent.phase)[1])
    lost = sorted(original.keys() - kept.keys())
    gained = sorted(kept.keys() - original.keys())
    crossed = sorted(key for key in original.keys() & kept.keys()
                     if (original[key] < CUT) != (kept[key] < CUT))
    print(f"all-kept baseline vs published: lost {lost}; gained {gained}; crossed {crossed}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("dialogue", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    expected = {}
    if args.cases:
        doc = json.loads(args.cases.read_text(encoding="utf-8"))
        expected = {tuple(row["recording"]): row["states"] for row in doc["grid"]}
    with tempfile.TemporaryDirectory() as folder:
        _, parent, _, _, _, groups, _ = setup(args.retag, args.dialogue, Path(folder))
        synthetic(parent.floor, parent.phase)
        baseline_delta(args.retag, Path(folder), groups, parent)
        records = 0
        extrema = [[0, 0] for _ in SEEDS]
        for rec, group in groups.items():
            variants = list(local_grid(rec, group, parent.floor, parent.phase))
            records += len(variants)
            if expected:
                previous = [(tuple(row["states"]), row["count"], row["short"], row["draws"])
                            for row in expected[rec]]
                if variants != previous:
                    raise ValueError(f"independent grid differs for {rec}")
            for panel in range(len(SEEDS)):
                values = tuple(row[3][panel] - DRAWS * row[2] for row in variants)
                extrema[panel][0] += min(values)
                extrema[panel][1] += max(values)
        for seed, (low, high) in zip(SEEDS, extrema, strict=True):
            print(f"independent seed {seed} {low / DRAWS:+.6f} to {high / DRAWS:+.6f}")
        print(f"INDEPENDENT PASS {records} local states; moving and invariant synthetic anchors")


if __name__ == "__main__":
    main()
