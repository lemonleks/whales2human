"""Independently replay matching and contrasts from the pinned S2648R rows."""
from collections import defaultdict
import csv
from datetime import datetime, timedelta
import gzip
import hashlib
import io
import itertools
import json
from math import floor, fsum, isclose, isfinite, nan
from pathlib import Path
import subprocess
import sys


ARCHIVE = "experiments/tagged-course/norway/headings.csv.gz"
REVISION = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
DIGEST = "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b"
SONAR = "CAS CAS2 HPAS HPAS_ds HPASF-C HPASS-C HPASS-D MPAS MPASS-C PAS_mf XHPAS-C XHPAS-D".split()
LINKS = (
    ("05", "199a 199b 199c"), ("16", "134a 134b 135a 136a"),
    ("17", "182a 182b"), ("17", "186a 186b"), ("19", "241a 241b"),
    ("19", "244a 245a"), ("19", "248a 248b"), ("19", "250a 250b"),
    ("19", "253b 253c"), ("19", "255b 255c 255d"), ("19", "259a 259b"),
)
STEP = timedelta(seconds=60)


def average(values):
    values = list(values)
    return fsum(values) / len(values)


def signed(angle):
    return angle - 360 * floor((angle + 180) / 360)


def load():
    path = Path(ARCHIVE)
    contents = path.read_bytes() if path.is_file() else subprocess.check_output(
        ["git", "show", REVISION + ":" + ARCHIVE]
    )
    if hashlib.sha256(contents).hexdigest() != DIGEST:
        raise ValueError("Heading extract does not match pin")
    by_tag = defaultdict(lambda: defaultdict(list))
    with io.StringIO(gzip.decompress(contents).decode("utf-8")) as plain:
        for entry in csv.DictReader(plain):
            by_tag[entry["tag"]][datetime.fromisoformat(entry["start_utc"])].append(entry)
    return by_tag


def encounters(table):
    day_tags = defaultdict(set)
    first = {}
    for tag, rows in table.items():
        dates = sorted(rows)
        first[tag] = day = dates[0].date()
        last = (dates[-1] + STEP - timedelta(microseconds=1)).date()
        while day <= last:
            day_tags[day].add(tag)
            day += timedelta(days=1)
    neighbors = {tag: set() for tag in table}
    extra = ({f"sw{year}_{suffix}" for suffix in tags.split()} & table.keys() for year, tags in LINKS)
    for members in itertools.chain(day_tags.values(), extra):
        for tag in members:
            neighbors[tag].update(members)
    grouped = {}
    for tag in sorted(neighbors):
        if tag in grouped:
            continue
        pending = [tag]
        reached = set()
        while pending:
            here = pending.pop()
            if here not in reached:
                reached.add(here)
                pending.extend(neighbors[here] - reached)
        label = f"{min(first[x] for x in reached)}/{','.join(sorted(reached))}"
        grouped.update(dict.fromkeys(reached, label))
    return grouped


def segments(track):
    for center in sorted(track):
        slots = [track.get(center + i * STEP, ()) for i in range(-4, 3)]
        if all(len(slot) == 1 and slot[0]["usable"] == "yes" for slot in slots):
            yield center, [slot[0] for slot in slots]


def measurements(rows):
    def quantities(r):
        names = "heading_deg", "pitch_deg", "least_depth_m"
        return tuple(float(r[name]) if r[name].strip() else nan for name in names)

    prefix = [quantities(row) for row in rows[:3]]
    if any(not all(map(isfinite, r)) or abs(r[1]) > 60 for r in prefix):
        return None
    past_head, past_pitch, past_depth = zip(*prefix)
    z0, z1, z2 = (max(z, 0) for z in past_depth)
    w = [signed(y - x) for x, y in zip(past_head, past_head[1:])]
    trend = fsum(sorted((-45, m, 45))[1] for m in w) / 2
    return ((z2, z1 - z0, z2 - z1, past_pitch[-1], *w),
            past_head[-1], trend, [quantities(r)[:2] for r in rows[-2:]])


def observed(sample):
    return all(isfinite(v) for r in sample[-1] for v in r)


def predictions(sample, gain):
    _, last_heading, trend, follow = sample
    return [
        signed(head - (last_heading + factor * gain * trend))
        for factor, (head, _) in zip((3, 4), follow)
    ]


def endpoint(sample, gain, weighted):
    left, right = residual = predictions(sample, gain)
    if (left > 0 and right > 0) or (left < 0 and right < 0 and min(left, right) > -180):
        pitches = [min(80, max(60, abs(p))) for _, p in sample[-1]]
        weights = [(80 - p) / 20 for p in pitches] if weighted else [1, 1]
        return min(abs(r * w) for r, w in zip(residual, weights))
    return 0.0


def comparison(at, case, ref, gain):
    distance = {}
    part, *_ = case
    for when, other in ref.items():
        if not at - 720 * STEP <= when <= at - 7 * STEP:
            continue
        # Compare azimuth differences on the circle and all other predictors linearly.
        changes = [x - y for x, y in zip(part, other[0])]
        components = [abs(v) for v in changes[:4]] + [abs(signed(v)) for v in changes[4:]]
        scaled = [v / caliper for v, caliper in zip(components, [100, 30, 30, 25, 35, 35])]
        if all(v <= 1 for v in scaled):
            distance[when] = sum(v ** 2 for v in scaled)
    chosen = []
    while distance and len(chosen) < 3:
        min_gap = min(distance.values())
        best = max(when for when, gap in distance.items() if gap == min_gap)
        chosen.append(best)
        distance = {when: gap for when, gap in distance.items() if abs(best - when) >= 7 * STEP}
    report = {"references": [when.isoformat() for when in chosen]}
    if not chosen:
        return dict(report, status="no match")
    if gain is None:
        return dict(report, status="no training group")
    others = [ref[t] for t in chosen]
    if not all(map(observed, [case] + others)):
        return dict(report, status="missing endpoint")
    active = endpoint(case, gain, True)
    control = [endpoint(o, gain, True) for o in others]
    return dict(
        report, status="scored", alpha=gain, score=active, baseline=average(control),
        component_scores=control, delta=active - average(control),
        strict=not any(abs(pitch) > 60 for sample in [case] + others for _, pitch in sample[-1]),
        raw_delta=endpoint(case, gain, False) - average(endpoint(o, gain, False) for o in others),
        half_case=any(abs(x) == 180 for x in predictions(case, gain)),
        half_refs=sum(any(abs(x) == 180 for x in predictions(o, gain)) for o in others),
    )


def replay():
    table = load()
    group = encounters(table)
    reference = defaultdict(dict)
    lead_pool = defaultdict(dict)
    trials = defaultdict(list)
    for tag, track in sorted(table.items()):
        if tag == "sw19_255d":
            continue
        first_signal = min(
            (t for t, copies in track.items() if any(row["sonar"] == "yes" for row in copies)),
            default=datetime.max,
        )
        for at, rows in segments(track):
            sample = measurements(rows)
            if sample is None:
                continue
            flags = [r["sonar"] for r in rows]
            labels = [r["session"] for r in rows]
            if flags == ["no"] * 7:
                lead_pool[tag][at] = sample
                if labels == ["Baseline"] * 7 and at + 3 * STEP <= first_signal:
                    reference[tag][at] = sample
            if flags[:4] != ["no"] * 4 or len(set(labels[4:])) != 1 or labels[3] == labels[4]:
                continue
            mode = labels[4]
            if mode in SONAR and flags[4:] == ["yes"] * 3:
                trials[tag].append((at, "active", sample))
            elif mode in ("NSF", "NSS") and flags[4:] == ["no"] * 3:
                trials[tag].append((at, "silent", sample))

    samples = defaultdict(list)
    for tag in reference:
        samples[group[tag]] += [r for r in reference[tag].values() if observed(r)]
    loss = {
        g: [average(abs(error) for sample in rows for error in predictions(sample, i / 4))
            for i in range(5)]
        for g, rows in samples.items() if rows
    }
    verified = {}
    for tag, events in trials.items():
        fold = group[tag]
        held = [scores for k, scores in sorted(loss.items()) if k != fold]
        gain = min(range(5), key=lambda i: average(x[i] for x in held)) / 4 if held else None
        found_first = False
        for at, kind, sample in events:
            first = kind == "active" and not found_first
            found_first |= kind == "active"
            record = comparison(at, sample, reference[tag], gain)
            record.update(group=fold, first=first)
            key = tag, at.isoformat(), kind
            verified[key] = record
            back = at - 6 * STEP
            if kind == "active" and record["status"] == "scored" and back in lead_pool[tag]:
                earlier = comparison(back, lead_pool[tag][back], reference[tag], gain)
                earlier.update(group=fold, first=False, active_at=at.isoformat())
                if earlier["status"] == "scored":
                    earlier["paired"] = record["delta"] - earlier["delta"]
                verified[tag, back.isoformat(), "lead"] = earlier
    return verified


def summarize(records, keep, field):
    measurements_by_group = defaultdict(lambda: defaultdict(list))
    for (tag, at, kind), row in records.items():
        if row["status"] == "scored" and keep(kind, row):
            measurements_by_group[row["group"]][tag].append(row[field])
    return {
        group: average(average(values) for values in tags.values())
        for group, tags in measurements_by_group.items()
    }


def compare(actual, expected, key=None):
    if isinstance(expected, float):
        assert isclose(actual, expected, abs_tol=1e-10, rel_tol=1e-12), (key, actual, expected)
    elif isinstance(expected, list):
        assert len(actual) == len(expected), key
        for a, b in zip(actual, expected):
            compare(a, b, key)
    else:
        assert actual == expected, (key, actual, expected)


def main():
    independently = replay()
    result = json.loads(subprocess.check_output(
        [sys.executable, "-I", "-B", str(Path(__file__).with_name("score.py")), "--json"],
        encoding="utf-8",
    ))
    reported = {(x["tag"], x["at"], x["kind"]): x for x in result["records"]}
    assert reported.keys() == independently.keys(), (reported.keys() - independently.keys(), independently.keys() - reported.keys())
    for key, own in independently.items():
        for field, expected in own.items():
            compare(reported[key][field], expected, key + (field,))

    def in_arm(arm):
        return lambda kind, row: kind == arm

    panels = {
        "active": (in_arm("active"), "delta"), "active case": (in_arm("active"), "score"),
        "active reference": (in_arm("active"), "baseline"), "silent": (in_arm("silent"), "delta"),
        "lead": (in_arm("lead"), "delta"), "paired lead": (in_arm("lead"), "paired"),
        "strict pitch": (lambda kind, row: kind == "active" and row["strict"], "delta"),
        "first": (lambda kind, row: kind == "active" and row["first"], "delta"),
        "unweighted": (in_arm("active"), "raw_delta"),
    }
    for panel, (condition, field) in panels.items():
        groups = summarize(independently, condition, field)
        actual = result["comparisons"][panel]
        assert groups.keys() == actual["groups"].keys(), panel
        for group in groups:
            compare(actual["groups"][group], groups[group], (panel, group))
        if groups:
            compare(actual["mean"], average(groups.values()), panel)
    paired_by_tag = defaultdict(lambda: defaultdict(list))
    for (tag, at, kind), row in independently.items():
        if kind in ("active", "silent") and row["status"] == "scored":
            paired_by_tag[row["group"], tag][kind].append(row["delta"])
    paired_by_encounter = defaultdict(list)
    for (group, tag), arms in paired_by_tag.items():
        if len(arms) == 2:
            paired_by_encounter[group].append(average(arms["active"]) - average(arms["silent"]))
    paired = {g: average(values) for g, values in paired_by_encounter.items()}
    panel = result["comparisons"]["paired silent"]
    assert panel["groups"].keys() == paired.keys()
    for group in paired:
        compare(panel["groups"][group], paired[group], ("paired silent", group))
    if paired:
        compare(panel["mean"], average(paired.values()), "paired silent")

    values = list(result["comparisons"]["active"]["groups"].values())
    if values:
        main = result["comparisons"]["active"]
        tail = sum(
            average(-v if bit else v for bit, v in zip(mask, values)) >= main["mean"] - 1e-12
            for mask in itertools.product((False, True), repeat=len(values))
        )
        compare(main["p_flip"], tail / (2 ** len(values)), "exact sign-flip")
    print(f"CHECK_PASS {len(independently)} case decisions, {len(values)} primary groups, matched times and contrasts agree")


if __name__ == "__main__":
    main()
