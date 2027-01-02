# Moving both controls closer cannot restore three blocks

1 January 2027 · @eugeneasib with OpenAI Codex · [T-5555](README.md)
· [Retrospective plan](offset-plan.md) · [Contacts](occupancy.txt) · [All offsets](offsets.txt)

**No distance on the checked 8–12 s grid leaves three date blocks.**
Using closer controls can increase coverage to eleven triplets on three
dates. Two dates are adjacent and still belong to one block for the
stricter test. The missing block is 19 March 2015. Neither of its
two candidates works at any of the 41 symmetric offsets, even before
checking overlap with other retained triplets.

## Where the losses arise

At ±12 s, all 51 candidates pass the original pressure checks. For
ten candidates only the earlier reference overlaps an original cue,
for ten only the later one does, and for 24 both do. This accounts
for 68 overlapping references and 44 dropped triplets. The remaining
seven are mutually disjoint. Both 19 March candidates lose one
control. All eight on 29 April 2014 lose at least one.

For each alternative offset, keep the same 51 cues as exclusions.
A triplet needs 360 unique tag-sample pairs across the cue, both
controls and both tags. For each date join any two surviving triplets
that share even one sample. Either omit a triplet or include it and
omit all its neighbors. The larger of those two optima gives the
largest feasible count. Distinct dates use disjoint tag records here.
All 41 exact totals equal chronological selection.

* 8.0–9.2 s gives eleven triplets. At 9.3–9.6 s ten remain.
* 9.7–10.0 s gives nine, still including 29 April.
* 10.1–11.8 s gives eight from the adjacent dates. At 11.9–12.0 s
  seven remain.

Even a separate choice of symmetric distance for each cue could cover
at most twelve candidates before conflicts between triplets. Only
two, zero, nine and one, respectively, ever qualify on the four dates.
That ceiling allows incompatible choices. The fixed-distance test
already rules out the three-block criterion on this grid. The same
missing date prevents meeting it with per-cue symmetric choices.

This is a check of sample availability in the original recordings.
There are no new prediction scores. Disjoint samples can still share
events, animals and movement history. Shorter offsets can bring a
control closer to a real movement. The check cannot establish a quiet
reference or address asymmetric shifts, different windows or other
encounters.

## Replay

From repository root, use TABLE, SENSORS, pinned S19A and S06 files,
package versions and the original checks in the [replay](README.md#replay).
The new commands use the same local sensor, deployment and fault checks.
They require no additional observations.

```sh
D=$(mktemp -d)
P=experiments/paired-bits
python3 -I "$P/occupancy.py" "$TABLE" "$SENSORS" > "$D/occupancy.txt"
python3 -I "$P/offsets.py" "$TABLE" "$SENSORS" > "$D/offsets.txt"
cmp "$P/occupancy.txt" "$D/occupancy.txt"
cmp "$P/offsets.txt" "$D/offsets.txt"
python3 -I "$P/check_offsets.py" "$TABLE" "$SENSORS"
```

The [verifier](check_offsets.py) agrees on all 51 paired line numbers
and onsets with the earlier independent selector. It reconstructs
contacts by half-open interval comparisons and checks every subset of
eligible triplets on each date. All 164 date-distance combinations
agree, including dates with an empty set. Endpoint tests distinguish
touching from sharing one sample. A constructed three-triplet check
shows that chronological selection can lose a triplet elsewhere.
Both new outputs and the original disjointness output reproduced
byte for byte.
