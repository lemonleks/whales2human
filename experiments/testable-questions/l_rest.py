"""Counts starts and ends of drifting rest with shallow moments to compare, and the sound that covers them. Opens no outcome: no number or time of any coda.

Usage: python3 -B l_rest.py IN
"""

import gzip
import struct

import numpy as np
import pandas as pd
from inputs import dates, path


def runs(mask):
    # Half-open, including a run truncated by either end of the record.
    return np.flatnonzero(np.diff(mask.astype(int), prepend=0, append=0)).reshape(-1, 2)


assert runs(np.array([1, 1, 0, 1])).tolist() == [[0, 2], [3, 4]]
labels = pd.read_csv(path("tags-bouts.csv"), usecols=["tag", "start_s", "end_s", "behaviour", "behaviour_b", "phase", "tag_position"])
records = {}
for tag, b in labels.groupby("tag"):
    assert np.array_equal(b.start_s.values[1:], b.end_s.values[:-1])
    b = b.loc[b.index.repeat(b.end_s - b.start_s)]  # one row for each second
    rest = b.behaviour.eq("drift_rest").to_numpy()
    phase = b.phase.map({"surface": 1, "shallow": 2}).fillna(0).to_numpy()
    ok = b.tag_position.eq("ok").to_numpy() & (phase > 0)
    bouts = runs(rest)
    assert np.all(bouts[:, 1] - bouts[:, 0] >= 60)
    records[tag[-4:]] = (b.start_s.iloc[0], bouts, rest, phase, ok, b.behaviour_b.eq("drift_rest").to_numpy())

# Register lists deployments with a coda table, not reviewed time intervals.
day = dates("S06")
cluster, last = {}, None
for d in sorted({day[t] for t in records}):
    cluster[d] = cluster[last] if last and (pd.Timestamp(d) - pd.Timestamp(last)).days <= 3 else d
    last = d


def totals(label, tags):
    days = {day[t] for t in tags}
    print(f"{label}: {len(tags)} on {len(set(tags))} tags, {len(days)} dates, {len({cluster[d] for d in days})} blocks of dates")


raw = [t for t, (_, bouts, *_) in records.items() for _ in bouts]
totals("Dominica S06 v2 / T-1632 contiguous drift stretches (one potential edge per side)", raw)
print("Hours of labelled drift:", round(sum(v[2].sum() for v in records.values()) / 3600, 2))
# Check the deployment identifiers only. Times or presence of nearby codas are outcomes.
dialogues = set(pd.read_csv(path("tags-dialogues.csv"), usecols=["REC"]).REC.str[2:6])
marks = set(pd.read_csv(path("s19a.csv"), usecols=["Tag"]).Tag.str[-4:])
for source, ids in [("S01", dialogues), ("S19A", marks)]:
    assert ids == dates(source).keys()
    totals("Drift stretches on " + source + " deployments", [t for t in raw if t in ids])
# @astandrik PR #2 WhAM proposed placements: audio, not an audit of every shallow moment.
clips = pd.read_csv(path("tags-clips.csv"), usecols=["tag", "start_s", "end_s"])


def count(w, edge):
    print(f"\n{edge}; {w} s each side. Same tag, same adjacent phases; no control reused within this test.")
    complete, stable, listed, matched, sound, covered_controls = ([] for _ in range(6))
    for tag, (origin, bouts, rest, phase, ok, other) in records.items():
        audio = np.zeros(len(rest), bool)
        # Merge overlapping audio clips before requiring complete seconds.
        end = -np.inf
        for a, b in clips.loc[clips.tag == tag, ["start_s", "end_s"]].sort_values("start_s").values:
            if a > end:
                start = a
            end = max(end, b)
            audio[max(0, int(np.ceil(start)) - origin) : max(0, int(np.floor(end)) - origin)] = True
        # No detected drift by either method, not proof of activity. Keep controls
        # clear of the test windows as well as of drift itself.
        free = ok & ~rest & ~other
        for a, b in bouts:
            free[max(0, a - w) : b + w] = False
        total = np.cumsum(np.r_[0, free])
        candidates = np.flatnonzero(total[2 * w :] - total[: -2 * w] == 2 * w) + w
        for a, b in bouts:
            t = a if edge == "start" else b
            if t < w or t + w > len(ok):
                continue
            complete.append(tag)
            # The last condition: no second drift in the outer half.
            if not ok[t - w : t + w].all() or not ok[a:b].all() or rest[t - w : t + w].sum() != w:
                continue
            stable.append(tag)
            if tag not in marks and tag not in dialogues:
                continue
            listed.append(tag)
            control = candidates[(phase[candidates - 1] == phase[t - 1]) & (phase[candidates] == phase[t])]
            if audio[t - w : t + w].all():
                sound.append(tag)
                if any(audio[u - w : u + w].all() for u in control):
                    covered_controls.append(tag)
            if control.size:
                u = control[np.argmin(abs(control - t))]
                matched.append(tag)
                candidates = candidates[abs(candidates - u) >= 2 * w]
    totals("On tag both sides", complete)
    totals("Shallow, position ok, isolated edge", stable)
    totals("Same deployment has a coda table", listed)
    totals("With posture-only control", matched)
    totals("Full edge audio in 47-clip S07 index", sound)
    totals("Full clip audio at edge and control", covered_controls)
    if matched:
        blocks = pd.Series([cluster[day[t]] for t in matched]).value_counts()
        print("Posture matches without largest block:", blocks.sum() - blocks.max())
        print("If every posture block qualified, minimum two-sided exact sign p:", 2 ** (1 - len(blocks)))
        if len(blocks) == 6:
            # At .05 only six signs in the same direction reject. This concerns
            # the chance of a positive contrast, not the size of a rate change.
            win = next(q / 10000 for q in range(5000, 10001) if (q / 10000) ** 6 + (1 - q / 10000) ** 6 >= 0.8)
            print("80% power would require directional probability", win, "(grid 0.0001).")
    print("S01/S19A continuous coda audit missing. True two-sided coverage, audited controls, eligible and fresh follows unknown.")


for width in (60, 30):
    for side in ("start", "end"):
        count(width, side)

# Independent, coarser Norway screen. Only the pre-2019 S148M release, not S2648R.
# XDR positions in the pinned Rd. Read only the tag, elapsed time, depth and pitch vectors.
buf = gzip.decompress(path("tags-minutes.Rd").read_bytes())
n = 26165
names = [b"Start_UTC", b"Tag_ID", b"sfromtot", b"depth_first", b"depth_mean", b"pitch_mean"]
assert b"".join(struct.pack(">II", 0x40009, len(k)) + k for k in names) in buf
assert struct.unpack_from(">II", buf, 218218) == (16, n)
tags = np.frombuffer(buf, dtype=[("header", "S8"), ("id", "S9")], count=n, offset=218226)["id"]
assert all(int(t[2:4]) < 19 for t in np.unique(tags))


def vector(pos):
    assert struct.unpack_from(">II", buf, pos) == (14, n)
    return np.frombuffer(buf, ">f8", count=n, offset=pos + 8)


elapsed, depth, pitch = vector(663031), vector(1081687), np.degrees(vector(1291015))
assert np.nanmax(abs(pitch)) <= 90
print("\nNorway S148M, pre-2019 only:", len(np.unique(tags)), "tags. Coarse posture proxy, not T-1632.")
shallow = (depth >= 1) & (depth <= 50)
adjacent = (tags[1:] == tags[:-1]) & np.isclose(np.diff(elapsed), 60)
for tilt in (60, 70):
    # At least two adjacent minutes steep in the same direction. Mean depth 1–50 m,
    # changing by <=6 m per minute. Windows cannot cross a tag change or clock gap.
    steep = (abs(pitch) >= tilt) & shallow
    drifts = runs(adjacent & steep[:-1] & steep[1:] & (pitch[:-1] * pitch[1:] > 0) & (abs(np.diff(depth)) <= 6))
    # These are minute boundaries, not exact onset times. Stay away from all
    # candidate drifts and match mean depths on each side within five metres.
    free = shallow & np.isfinite(pitch) & ~steep
    for a, b in drifts:
        free[max(a - 1, 0) : b + 2] = False
    for side in ("start", "end"):
        controls = np.flatnonzero(adjacent & free[:-1] & free[1:]) + 1
        matched = []
        for a, b in drifts:
            t = a if side == "start" else b + 1
            if t == 0 or t == n or not adjacent[t - 1]:
                continue
            candidates = controls[(tags[controls] == tags[t]) & (abs(depth[controls - 1] - depth[t - 1]) <= 5) & (abs(depth[controls] - depth[t]) <= 5)]
            if candidates.size:
                u = candidates[np.argmin(abs(candidates - t))]
                controls = controls[abs(controls - u) >= 2]
                matched.append(tags[t][:-1])
        print(f"{tilt} degrees: {side} with shallow control: {len(matched)} on {len(set(matched))} dates")
    starts, ends = (sum(int(0 <= i < len(adjacent) and adjacent[i]) for i in edge) for edge in (drifts[:, 0] - 1, drifts[:, 1]))
    print(f"{tilt} degrees: {len(drifts)} stretches, {len({tags[a][:-1] for a, _ in drifts})} deployment dates; with one adjoining minute starts {starts} ends {ends}")
print("S148M lacks a coda audit. S2648R mixed archive left closed. Audited edge/control overlap unknown.")
