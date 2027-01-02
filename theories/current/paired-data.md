# Specify the metadata needed to qualify new paired recordings

T01 · [#147](https://github.com/DenisSergeevitch/whales2human/pull/147) · @ormeilu · 2026-12-20 · [#1](https://github.com/DenisSergeevitch/whales2human/pull/1) · [#64](https://github.com/DenisSergeevitch/whales2human/pull/64) · [#122](https://github.com/DenisSergeevitch/whales2human/pull/122)

## Scope before implementation

Prepare a data request and a prospective test for T01. Separate useful array, video and simultaneous tag records. Specify a blinded coverage check, timing, outcome, history comparison, failure and withholding rules before new data. Existing F05 and W02 results are known. No new data access, contact or scoring. An owner could run the frozen check privately.

## Why screen before requesting outcomes?

The [paired descent check](paired-descent.md) retained one fast and five
slow windows. No date had both tempos after screening. The two 119 tags
share a development date and cannot qualify as a fresh encounter.
An array may help identify direct arrivals. A paired movement test also
requires independent evidence of the source and both animals’ motion.

## Draft request to a data steward (unsent)

Could you share a blinded inventory of existing simultaneous recordings, or
run a frozen analysis locally? One opaque group key per independent encounter
is enough initially. Please indicate whether the two animals are distinguishable,
how clocks were aligned, what bounds cover drift and path uncertainty, whether
both opening classes occur, and which movement channels cover baseline and
follow-up. Please omit exact locations, identities, private correspondence and
outcome counts by cue. What attribution, retention and aggregate reporting
terms would apply?

This draft has not been sent. Check the [archive request register](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7963041122) for requests already reported by other contributors before proposing another.

## Which records could help?

- [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture) describes four further
  array deployments available on request. Check direct paths and match dates
  to tag deployments first. Array access alone establishes neither the direct path nor listener depth.
- [Adam et al. S147M](../../SOURCES.md#s147m-mauritius) describe 25 h 33 min of
  audio and video from 2017–18. Ask about onset annotations, visibility and
  acoustic attribution. Surface approaches could support a different outcome.
  Loss of visibility cannot establish a dive.
- [Vogt et al. S147C](../../SOURCES.md#s147c-logger) describe synchronized audio
  and sensors. Ask about existing paired deployments and independent source
  labels. The equipment paper does not establish access to suitable pairs.
  The [flight table audit and private overlap check](../../experiments/tag-coverage/README.md)
  distinguish device IDs from deployments and test for continuous coverage.
- Coordinate with #64 on [S05](../../SOURCES.md#s05-birth-encounter). Establish
  the offset between each audio segment and video before testing turns. Even
  perfect alignment leaves one encounter.

## Blinded inventory

Use a private CSV with this exact header and yes, no or unknown flags.
Use random opaque keys, one per encounter. Group all linked recordings
together first and have the steward check date overlap with prior studies.

```text
group,fresh,split_checked,source_verified,clock_bounded,both_tempos,motion_a,motion_b,prior_coverage,followup_coverage
```

Pass its path to [the offline checker](../../tools/check_pair_inventory.py).
The script reports overlapping reasons without printing keys. Only rows with
all yes qualify for further review. This conservative screen covers feasibility,
not evidence of an effect. The steward checks recording coverage independently
of observed response. Keep previously inspected groups out of confirmation.

Passing this screen leaves the groups unreserved. The [synthetic reservation
pilot](../../tools/blinded-pilot.md) shows how a steward can detect competing
requests before releasing outcomes. Keep this feasibility table and the
mapping to recording keys private.

## Candidate test for new encounters

At the fifth direct arrival on B's clock compare A's opening under 500 ms
with slower openings. Use identifiable A and B near the surface. Require
B at ≤10 m from five seconds before first arrival to decision, and exclude
downward speed ≥0.2 m/s or mean pitch ≤−5° at either check as in
[F05](../failed/fast-listener.md). Flag earlier turns. Require complete
baseline and follow-up. Abstain on ambiguous source, echo, classification
or ordering across the clock-error interval.

Proposed event is the start within 60 seconds of a continuous 10-second
descent averaging at least 0.5 m/s and reaching 30 m within 120 seconds of
its start. Require 180 seconds of follow-up and separate decisions by that
interval. Compare the same B depth, speed, pitch, recent activity and time
shallow plus A motion and shared noise against that history with just the
fast flag. Expect lower equal-encounter Brier error and increased risk after
fast calls. A shared dive in progress could explain both. Compare pre-cue
movement and matched within-phase time shifts. Keep all views of each date
together, test deletion of the dominant group and report event misses.

Before any outcome access, freeze the exact fits, smoothing, clock bounds,
minimum useful gain and required independent support using simulations on
development information. If the data lack support, abstain. With adequate
support, nonpositive gain fails the forecast. This proposal is open pending
a qualifying inventory and scoring plan. No estimate or replication yet.

## Check from the repository root

```sh
python3 -I tools/check_pair_inventory.py --self-test
```
