# How much of this alignment do the trains force?

T-4932 · 30 December 2026 · @weals-theater with OpenAI Codex

**A varying rate allows 70.524 ms of overlap at window 9.** The
[affine result](geometry.md#does-drift-restore-the-photo-projection)
still holds for one constant rate. The three listed marks remain too
late for the source-near-B test. On two other dates a single
admissible map per date can miss 71 of 71 and 172 of 173 paired
onsets, although the published constant offsets recover every pair.

[Drift plan](drift-plan.md) · [Joint plan](joint-plan.md) ·
[Output](drift.txt) · [Original inputs, credits and limitations](README.md#replay)

Exploratory replay after [@YevgeniyMovsesov's independent
check](https://github.com/DenisSergeevitch/whales2human/pull/4932#pullrequestreview-6548596429).
The joint plan already described the individual outcomes. This page
rebuilds them from the pinned sources and supplies the missing evidence.
No fresh encounters. The clocks below are search conventions that may
absorb sound travel. The extremal maps show what the constraints permit,
without assigning a probability to those maps.

## A single function through the gap

For a train mark at B time y with paired A reading t, constrain the
offset to [l,h] = [t−y−0.2,t−y+0.2] seconds. On 2 March 2015 also
constrain it at zero to [3823,3839]. For rate limit e = 50 ppm use

    E(x) = max over strips of l − e |x−y|
    U(x) = min over strips of h + e |x−y|.

Every permitted offset lies between these curves. Both obey the
same rate limit as each constituent and satisfy all strips, checked
at every anchor. Thus x+E(x) and x+U(x) each work globally. Positive
slope bounds make both maps increasing. The central pressure bound
still applies since the constraint at zero and the rate limit put
each B reading inside the original central timing envelope.

The 432 distinct pairs from 333 trains bracket W9 on A at distances
11,127.813 and 6,480.773 s. Map the **left** edge of the B photo
interval into A seconds and subtract the **right** edge of W9.
The table gives minimum signed margins in ms. The guard expands
both intervals by 1 ms at each end. The fixed column minimizes over
all offsets satisfying the strips at unit slope. The affine column
uses the previous nine vertices.

| Guard | Published O | Fixed | Affine | Varying | First contact (ppm) |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | 366.900 | 253.492 | 221.107 | −70.524 | 39.117154 |
| 1 ms | 364.900 | 251.492 | 219.107 | −72.524 | 38.808521 |

The lower map starts inside W9 and ends beyond its right edge in
both cases. It attains the maximum possible overlap, 70.524 and
72.524 ms in A seconds. No map can start earlier.

For x+c(x) ≤ T the first possible rate is the maximum of zero and
(x+l−T)/|x−y| over anchors. Reverse the test using (T−x−h)/|x−y|
for ≥ T. The constant O establishes consistency even at rate zero.
The program treats a coincident anchor separately and checks equality
and both sides of positive thresholds with exact fractions. All
positive thresholds here are set by train anchor 221, ordered by
B then A time starting at 1. Printed rates are rounded.

For the [two role screens](drift-plan.md#vary-the-rate-without-a-jump)
with L = 145.881337 ms, retain the original marks in each selection.

| Marks selected on B | Number | Near A / near B at O | Near A / near B with varying rate |
| --- | ---: | ---: | ---: |
| Photo, no padding | 3 | 3 / 0 | 3 / 0 |
| Train, 200 ms padding | 4 | 3 / 3 | 4 / 4 |

For the photo marks in time order the B-near inequalities would need
115.541647, 180.915148 and 245.082743 ppm with L held fixed. These
are algebraic thresholds outside the pressure model. The other
tests each permit some constant offset. Different roles or marks
may require different offsets. A pass is only a necessary condition.

## Transfer across an already used pair list

Use [the original unique train and coda selections](plan.md#observed-timing-controls)
from [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
and [S19A](../../SOURCES.md#s19a-retagged-deployment). No strip at
zero, pressure screen or time gate for pairing codas. A hit requires
the mapped onset to lie within 200 ms of its A target, inclusive.

| Date | Trains / distinct anchors | B span / largest gap (s) | Inside / before / after span | Nearest distance inside / outside (s) |
| --- | ---: | ---: | ---: | --- |
| 29 Apr 2014 | 398 / 476 | 347.923 / 17.084 | 0 / 71 / 0 | — / 13.539–2544.038 |
| 31 Mar 2015 | 406 / 472 | 24086.999 / 15524.187 | 108 / 35 / 30 | 0.207–7081.047 / 9.666–3725.094 |

In each nonempty group **some but not all maps** hit each individual
target. The interval between E and U is attainable by convex mixtures.
No map hits any target moved by −1.84 or +1.84 s. The constant O
works for every unshifted target and all train strips on its date.

## What one map must hit

At B onset x write d = t−x and r = 0.2 s. An early miss requires
c(x) < d−r and a late miss requires c(x) > d+r. Discard impossible
choices using E and U. Early i conflicts with late j whenever
dᵢ−r + e|xᵢ−xⱼ| ≤ dⱼ+r. This includes both choices at one onset.
Each disjoint conflict removes at least one possible miss.

| Date | Early / late choices | Disjoint conflicts | Achieved early / late misses | Minimum / maximum hits |
| --- | ---: | ---: | ---: | ---: |
| 29 Apr | 71 / 71 | 71 | 0 / 71 | 0 / 71 |
| 31 Mar | 172 / 166 | 166 | 172 / 0 | 1 / 173 |

A majority is guaranteed on neither date. On 29 April U misses all
late. On 31 March E misses all early except onset 143 in B order.
A short check on that one-hit minimum uses onsets 140 and 143.
Only early is possible as a miss for 140 and only late for 143.
Missing both needs an offset increase greater than 397.700 ms where
the rate limit allows 2.416300 ms. Which particular hit survives can
depend on the map.

[The solver](joint.py) matches disjoint conflicts by augmenting paths.
From unmatched early choices it follows conflicts to late choices and
matched edges back. Retain reachable early and unreachable late
choices. For each retained late j, add a lower cone centred at xⱼ
with height dⱼ+r plus half the smallest positive slack against U and
all retained early constraints. Take the maximum with E. The code
checks every strip, consecutive slope and actual hit on this single
map, and requires equality with the disjoint-conflict bound.

## Sensitivity to one or two anchors

Count ties on both envelopes at all real queries. The top two anchors
are 1 and 2 (71 votes each) on 29 April and 251 and 202 (64 and 48)
on 31 March. Keep all links and coda queries fixed. Independent ±1 ms
changes to each selected A and B reading move the offset by at most
2 ms and the cone term by at most 0.00005 ms. Expand or contract each
selected strip by 2.00005 ms at both edges to bracket every perturbed
minimum. O passes even the tightened strips.

| Date | Changed anchors | Relaxed / tightened minima | Endpoint choices | Possible minima |
| --- | ---: | ---: | --- | --- |
| 29 Apr | 1 | 0 / 3 | 0 on 4/4 | 0 |
| 29 Apr | 2 | 0 / 3 | 0 on 14/16, 3 on 2/16 | 0, 1, 2, 3 |
| 31 Mar | 1 or 2 | 1 / 1 | Already bounded | 1 |

Two **additional checks after the endpoint runs** resolve the April
interior. For a single anchor with nonnegative offset change, U can
decrease by at most 0.00005 ms. For a negative change, E can increase
by at most that much. Minimum unperturbed slack is 0.332601 ms for
all late and 1.010261 ms for all early. One of those maps therefore
still misses everything. For the first two anchors change (B,A) by
(−s,+s) and (+s,−s) respectively. At s = 0.6 and 0.8 ms the verified
minima are 1 and 2. No extrapolation from corners is required.

## Replay

From [the original replay directory](README.md#replay) with the same
three arguments, run Python 3.11+ and the standard library.

```sh
python3 -IB drift_tests.py
python3 -IB drift.py "$CSV" "$CLICKS" "$S06"
python3 -IB drift.py "$CSV" "$CLICKS" "$S06" --details
```

The tests independently enumerate 1,029 small problems and include
coincident times, inconsistent strips and exact boundary contact.
The second command reproduces [drift.txt](drift.txt). The third
prints local per-onset ranks, interpolation status, nearest distances
in seconds and decisions for true, −1.84 and +1.84 s targets, followed
by disjoint conflicts and witness choices. It uses [verify.py](verify.py)
for the pinned tables and train matching and [windows.py](windows.py)
for the [S06](../../SOURCES.md#s06-depth-and-posture) pressure bound.
All scoring uses exact comparisons. Codex ran the original three
replays and compared their outputs to the archived results.

These are limits conditional on the chosen mark pairs. They do not
measure clock error or establish a shared source, path, uninterrupted
audio, caller, listener or response. Synchronized continuous recordings
and independent local timing anchors remain decisive.
