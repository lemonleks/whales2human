"""Score persistent heading departures at scheduled exposure boundaries."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime, timedelta
import gzip
import hashlib
import io
import itertools
import json
import math
from pathlib import Path
from random import Random
from statistics import mean
import subprocess


BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
SOURCE = "experiments/tagged-course/norway/headings.csv.gz"
SHA256 = "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b"
ACTIVE = set("CAS CAS2 HPAS HPAS_ds HPASF-C HPASS-C HPASS-D MPAS MPASS-C PAS_mf XHPAS-C XHPAS-D".split())
SILENT = {"NSF", "NSS"}
LINKS = (
    "sw05_199a sw05_199b sw05_199c",
    "sw16_134a sw16_134b sw16_135a sw16_136a",
    "sw17_182a sw17_182b",
    "sw17_186a sw17_186b",
    "sw19_241a sw19_241b",
    "sw19_244a sw19_245a",
    "sw19_248a sw19_248b",
    "sw19_250a sw19_250b",
    "sw19_253b sw19_253c",
    "sw19_255b sw19_255c sw19_255d",
    "sw19_259a sw19_259b",
)
MINUTE = timedelta(minutes=1)


@dataclass(frozen=True)
class Minute:
    session: str
    sonar: str
    usable: str
    heading: float
    pitch: float
    depth: float


@dataclass(frozen=True)
class Window:
    at: datetime
    features: tuple
    heading: float
    slope: float
    later: tuple

    @property
    def measured(self):
        return all(math.isfinite(x) for pair in self.later for x in pair)


def number(value):
    return float(value) if value.strip() else math.nan


def read_table():
    path = Path(SOURCE)
    data = path.read_bytes() if path.exists() else subprocess.check_output(
        ["git", "show", f"{BASE}:{SOURCE}"]
    )
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError("Unexpected heading extract digest")
    tracks = defaultdict(dict)
    duplicate = defaultdict(set)
    blocked = {}
    with gzip.GzipFile(fileobj=io.BytesIO(data)) as stream:
        for row in csv.DictReader(io.TextIOWrapper(stream, encoding="utf-8")):
            tag = row["tag"]
            at = datetime.fromisoformat(row["start_utc"])
            if row["sonar"] == "yes":
                blocked[tag] = min(blocked.get(tag, at), at)
            if at in tracks[tag]:
                duplicate[tag].add(at)
            tracks[tag][at] = Minute(
                row["session"], row["sonar"], row["usable"], number(row["heading_deg"]),
                number(row["pitch_deg"]), number(row["least_depth_m"]),
            )
    return tracks, duplicate, blocked


def cluster_tracks(tracks):
    bounds = {
        tag: (min(track).date(), (max(track) + MINUTE - timedelta(microseconds=1)).date())
        for tag, track in tracks.items()
    }
    parent = {tag: tag for tag in tracks}

    def root(tag):
        while parent[tag] != tag:
            tag = parent[tag]
        return tag

    def unite(a, b):
        a, b = sorted((root(a), root(b)))
        parent[b] = a

    for a, b in itertools.combinations(sorted(tracks), 2):
        lo_a, hi_a = bounds[a]
        lo_b, hi_b = bounds[b]
        if max(lo_a, lo_b) <= min(hi_a, hi_b):
            unite(a, b)
    for group in LINKS:
        for a, b in itertools.combinations(sorted(set(group.split()) & tracks.keys()), 2):
            unite(a, b)
    members = defaultdict(list)
    for tag in sorted(tracks):
        members[root(tag)].append(tag)
    return {
        tag: f"{min(bounds[x][0] for x in tags)}/{','.join(tags)}"
        for tags in members.values()
        for tag in tags
    }


def wrap(angle):
    return (angle + 180) % 360 - 180


def make_window(at, rows):
    first, middle, last = rows[:3]
    if any(
        not all(map(math.isfinite, (r.heading, r.pitch, r.depth))) or abs(r.pitch) > 60
        for r in (first, middle, last)
    ):
        return None
    u = wrap(middle.heading - first.heading)
    v = wrap(last.heading - middle.heading)
    depth = [max(0.0, r.depth) for r in (first, middle, last)]
    features = (depth[2], depth[1] - depth[0], depth[2] - depth[1], last.pitch, u, v)
    slope = mean(max(-45, min(45, x)) for x in (u, v))
    later = tuple((r.heading, r.pitch) for r in rows[5:7])
    return Window(at, features, last.heading, slope, later)


def clean_window(track, duplicate, at):
    times = [at + i * MINUTE for i in range(-4, 3)]
    if any(t not in track or t in duplicate for t in times):
        return None
    rows = [track[t] for t in times]
    return rows if all(r.usable == "yes" for r in rows) else None


def trial_kind(row):
    if row.session in ACTIVE and row.sonar == "yes":
        return "active"
    if row.session in SILENT and row.sonar == "no":
        return "silent"
    return None


def protocol_window(rows, row):
    return (
        rows is not None
        and rows[3].session != row.session
        and all(r.sonar == "no" for r in rows[:4])
        and all((r.session, r.sonar) == (row.session, row.sonar) for r in rows[4:])
    )


def errors(window, alpha):
    return [
        wrap(heading - window.heading - steps * alpha * window.slope)
        for steps, (heading, _) in zip((3, 4), window.later)
    ]


def pitch_weight(pitch):
    return max(0.0, min(1.0, (80 - abs(pitch)) / 20))


def departure(window, alpha, weighted=True):
    r1, r2 = errors(window, alpha)
    half = abs(r1) == 180 or abs(r2) == 180
    if half or r1 * r2 <= 0:
        return 0.0, half
    scores = [
        abs(residual) * (pitch_weight(pitch) if weighted else 1.0)
        for residual, (_, pitch) in zip((r1, r2), window.later)
    ]
    return min(scores), half


def quiet_fits(references, groups):
    alphas = (0, 0.25, 0.5, 0.75, 1)
    training = defaultdict(list)
    for tag, windows in references.items():
        training[groups[tag]].extend(w for w in windows if w.measured)
    loss = {
        group: [
            mean(abs(r) for w in windows for r in errors(w, alpha))
            for alpha in alphas
        ]
        for group, windows in training.items() if windows
    }
    return {
        group: min(
            alphas,
            key=lambda alpha: (mean(loss[g][alphas.index(alpha)] for g in folds), alpha),
        )
        for group in set(groups.values())
        if (folds := sorted(loss.keys() - {group}))
    }


def matching_distance(a, b):
    differences = [abs(x - y) for x, y in zip(a[:4], b[:4])]
    differences += [abs(wrap(x - y)) for x, y in zip(a[4:], b[4:])]
    scaled = [x / scale for x, scale in zip(differences, (100, 30, 30, 25, 35, 35))]
    return sum(x * x for x in scaled) if max(scaled) <= 1 else None


def matched(window, references):
    candidates = []
    for ref in references:
        age = (window.at - ref.at) / MINUTE
        if 7 <= age <= 720:
            distance = matching_distance(window.features, ref.features)
            if distance is not None:
                candidates.append((distance, age, ref))
    selected = []
    for _, _, ref in sorted(candidates, key=lambda item: item[:2]):
        if all(abs(ref.at - used.at) >= 7 * MINUTE for used in selected):
            selected.append(ref)
        if len(selected) == 3:
            break
    return selected


def evaluate(kind, tag, group, window, references, alpha, first=False):
    record = {"kind": kind, "tag": tag, "group": group, "at": window.at.isoformat(), "first": first}
    controls = matched(window, references)
    record["references"] = [w.at.isoformat() for w in controls]
    if not controls:
        return dict(record, status="no match")
    if alpha is None:
        return dict(record, status="no training group")
    if not window.measured or any(not w.measured for w in controls):
        return dict(record, status="missing endpoint")
    active, active_half = departure(window, alpha)
    control = [departure(w, alpha) for w in controls]
    raw_active, _ = departure(window, alpha, weighted=False)
    raw_control = mean(departure(w, alpha, weighted=False)[0] for w in controls)
    return dict(
        record, status="scored", alpha=alpha, score=active, baseline=mean(y for y, _ in control),
        component_scores=[y for y, _ in control], delta=active - mean(y for y, _ in control),
        raw_delta=raw_active - raw_control,
        strict=all(abs(pitch) <= 60 for w in [window, *controls] for _, pitch in w.later),
        half_case=active_half, half_refs=sum(h for _, h in control),
    )


def grouped(records, field):
    tags = defaultdict(list)
    for row in records:
        tags[(row["group"], row["tag"])].append(row[field])
    groups = defaultdict(list)
    for (group, tag), values in sorted(tags.items()):
        groups[group].append(mean(values))
    return {g: mean(x) for g, x in sorted(groups.items())}


def statistics(group_scores):
    values = list(group_scores.values())
    n = len(values)
    if not n:
        return {"groups": group_scores, "mean": None, "interval": None, "p_flip": None, "omissions": {}}
    observed = mean(values)
    rng = Random(53)
    draws = sorted(mean(values[rng.randrange(n)] for _ in range(n)) for _ in range(10000))

    def quantile(p):
        rank = p * (len(draws) - 1)
        left = int(rank)
        return draws[left] + (rank - left) * (draws[left + 1] - draws[left])

    omissions = {
        g: mean(v for k, v in group_scores.items() if k != g)
        for g in group_scores if n > 1
    }
    tail = sum(
        mean(sign * value for sign, value in zip(signs, values)) >= observed - 1e-12
        for signs in itertools.product((-1, 1), repeat=n)
    )
    return {
        "groups": group_scores, "mean": observed, "interval": [quantile(.025), quantile(.975)],
        "p_flip": tail / 2 ** n, "omissions": omissions,
    }


def run():
    tracks, duplicate, blocked = read_table()
    groups = cluster_tracks(tracks)
    eligible = {}
    references = defaultdict(list)
    exclusions = Counter()
    exclusions_by_arm = defaultdict(Counter)
    for tag, track in sorted(tracks.items()):
        if tag == "sw19_255d" or not any(x.usable == "yes" for x in track.values()):
            continue
        for at, row in sorted(track.items()):
            prev = track.get(at - MINUTE)
            kind = trial_kind(row)
            candidate = kind and (prev is None or prev.session != row.session)
            baseline = (
                row.session == "Baseline" and row.sonar == "no"
                and at + 3 * MINUTE <= blocked.get(tag, datetime.max)
            )
            if not candidate and not baseline:
                continue
            rows = clean_window(track, duplicate[tag], at)
            if candidate and protocol_window(rows, row):
                exclusions[kind + " timeline supported"] += 1
                window = make_window(at, rows)
                if window is not None:
                    eligible[tag, at] = kind, window
                else:
                    exclusions_by_arm[kind]["bad prehistory"] += 1
            elif candidate:
                exclusions_by_arm[kind]["clock or label support"] += 1
            if baseline and rows and all((r.session, r.sonar) == ("Baseline", "no") for r in rows):
                window = make_window(at, rows)
                if window:
                    references[tag].append(window)

    alphas = quiet_fits(references, groups)
    records = []
    firsts = set()
    for (tag, at), (kind, window) in eligible.items():
        group = groups[tag]
        alpha = alphas.get(group)
        first = kind == "active" and tag not in firsts
        if kind == "active":
            firsts.add(tag)
        record = evaluate(kind, tag, group, window, references[tag], alpha, first=first)
        records.append(record)
        if record["status"] != "scored":
            exclusions_by_arm[kind][record["status"]] += 1
        if kind != "active" or record["status"] != "scored":
            continue
        lead_at = at - 6 * MINUTE
        lead_rows = clean_window(tracks[tag], duplicate[tag], lead_at)
        lead = make_window(lead_at, lead_rows) if lead_rows and all(r.sonar == "no" for r in lead_rows) else None
        if lead is None:
            exclusions_by_arm["lead"]["clock, label or history support"] += 1
            continue
        earlier = evaluate("lead", tag, group, lead, references[tag], alpha)
        earlier["active_at"] = record["at"]
        records.append(earlier)
        if earlier["status"] == "scored":
            earlier["paired"] = record["delta"] - earlier["delta"]
        else:
            exclusions_by_arm["lead"][earlier["status"]] += 1

    active = [r for r in records if r["kind"] == "active" and r["status"] == "scored"]
    silent = [r for r in records if r["kind"] == "silent" and r["status"] == "scored"]
    lead = [r for r in records if r["kind"] == "lead" and r["status"] == "scored"]
    strict = [r for r in active if r["strict"]]
    first = [r for r in active if r["first"]]
    by_arm = defaultdict(list)
    for r in active + silent:
        by_arm[r["group"], r["tag"], r["kind"]].append(r["delta"])
    paired = [
        {"tag": tag, "group": group, "delta": mean(v) - mean(by_arm[group, tag, "silent"])}
        for (group, tag, kind), v in by_arm.items()
        if kind == "active" and (group, tag, "silent") in by_arm
    ]
    panels = {
        "active": (active, "delta"), "active case": (active, "score"), "active reference": (active, "baseline"),
        "silent": (silent, "delta"), "lead": (lead, "delta"), "paired lead": (lead, "paired"),
        "paired silent": (paired, "delta"), "strict pitch": (strict, "delta"),
        "unweighted": (active, "raw_delta"), "first": (first, "delta"),
    }
    comparisons = {}
    for name, (items, field) in panels.items():
        comparisons[name] = dict(
            statistics(grouped(items, field)), n=len(items), tags=len({r["tag"] for r in items})
        )
    main, pre, flat = (comparisons[k] for k in ("active", "paired lead", "strict pitch"))
    if min(len(s["groups"]) for s in (main, pre, flat)) < 6:
        verdict = "INCONCLUSIVE"
    elif (
        main["mean"] >= 10 and main["interval"][0] > 0
        and min(main["omissions"].values()) > 0 and pre["mean"] > 0 and flat["mean"] > 0
    ):
        verdict = "SUPPORTED"
    else:
        verdict = "UNSUPPORTED"
    paired_silent = comparisons["paired silent"]
    return {
        "verdict": verdict,
        "silent_blocks_specificity": len(paired_silent["groups"]) >= 4 and paired_silent["mean"] <= 0,
        "comparisons": comparisons, "records": records, "timing": dict(exclusions),
        "exclusions": {arm: dict(counts) for arm, counts in exclusions_by_arm.items()},
        "alpha": {g: a for g, a in sorted(alphas.items()) if g in main["groups"]},
    }


def self_test():
    at = datetime(2026, 1, 1, 12)
    trajectory = [330, 350, 10, 30, 50, 70, 90]

    def example(offsets, omitted=0, now=at):
        headings = trajectory[:3] + [omitted, omitted] + [
            x + y for x, y in zip(trajectory[5:], offsets)
        ]
        return make_window(now, [Minute("Baseline", "no", "yes", h, 0, 200) for h in headings])

    ordinary = example((0, 0))
    planted = example((40, 40), omitted=180)
    brief = example((40, 0))
    refs = [example((0, 0), now=at - 15 * MINUTE)]
    assert ordinary.heading == planted.heading and ordinary.slope == planted.slope == 20
    assert matched(ordinary, refs) == matched(planted, refs) == matched(brief, refs)
    for window, expected in ((ordinary, 0), (planted, 40), (brief, 0)):
        assert evaluate("active", "tag", "group", window, refs, 1)["delta"] == expected
    assert abs(wrap(180)) == 180 and pitch_weight(70) == 0.5
    assert matching_distance((0, 0, 0, 0, 179, 179), (0, 0, 0, 0, -179, -179)) < .01
    print("SELF_TEST continuing=0 planted=40 brief=0 choices unchanged")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--json", action="store_true", help="emit private case-level evidence")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    result = run()
    if args.json:
        print(json.dumps(result, sort_keys=True, allow_nan=False))
        return
    print(f"VERDICT {result['verdict']} silent_blocks_specificity={result['silent_blocks_specificity']}")
    print(f"TIMING {result['timing']}")
    for name, panel in result["comparisons"].items():
        effect = "unscored" if panel["mean"] is None else (
            f"{panel['mean']:+.6f} deg [{panel['interval'][0]:+.6f}, {panel['interval'][1]:+.6f}]"
        )
        print(f"{name}: {effect} n={panel['n']} tags={panel['tags']} groups={len(panel['groups'])}")
    print(f"EXCLUSIONS {result['exclusions']}")
    main_panel = result["comparisons"]["active"]
    print(f"ACTIVE_GROUPS {main_panel['groups']} sign_flip={main_panel['p_flip']}")
    print(f"ACTIVE_OMISSIONS {main_panel['omissions']}")


if __name__ == "__main__":
    main()
