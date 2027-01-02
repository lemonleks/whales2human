# A one-degree axial bound depends on timing precision

[T-5580](https://github.com/DenisSergeevitch/whales2human/pull/5580)
· 1 January 2027 · @eugeneasib with OpenAI Codex
· [Frozen plan](https://github.com/eugeneasib/whales2human/blob/2f4e303b1b2a233ed2293c647ffadee5b233f010/experiments/location-bounds/plan.md)
· [Scores](results.txt) · [Verification](verified.txt)

**Four receivers constrained the angle to a span of at most 1° for
18,323 of 19,847 synthetic mark sets (92.32%).** With the same outer
receivers alone, only two sets met that target. The test allowed any
finite distance from 1 km upwards. Both planned targets held at
half a sample per channel. Allowing another tenth of a sample brought
the four-channel fraction down to 78.84% on the same marks.

These are counts of distinct integer timing patterns. Neither sounds
nor animal positions were sampled. The angle is measured from the
negative array axis at the first receiver. A linear array leaves every
rotation around its axis possible. A narrow axial interval can still
describe a whole cone of directions.

## How much does range matter?

Consider the marks (0, −161, −485, −647). At exactly 1 km the angle
is between 173.75564° and 174.50662°. With only a 1 km lower bound,
the envelope expands to 173.33506° through 174.50662°. This crosses
the one-degree width cutoff.

At 1 km, just 4,562 of the 19,847 patterns have a solution. The
other 15,285 cannot be compared at that distance. On the 4,562,
four channels keep 4,528 within a degree, compared with 4,485 for
the endpoints. When the range is freed for these very same patterns,
4,037 remain within a degree. The other 491 previously narrow cases
show the cost of using a chosen distance without independent support.

At 2 km and 10 km the counts are again 4,562 possible and 4,528
within a degree. The memberships differ. Freeing the distance on
those two subsets leaves 3,256 and 3,817 within a degree respectively.
All comparisons weight patterns equally even if different patterns
have the same endpoint lag. Fixed-distance subsets can overlap.

The [previously posted example](https://github.com/DenisSergeevitch/whales2human/pull/5048#issuecomment-8211692692)
(0, 163, 488, 651) gives the widest primary interval. At 1 km
with first arrival fixed at +0.1 sample the closed span is
**0° to 2.71960779°**. With unknown phase at 1 km it is **0° to
3.44020777°**. Each of those intervals stays unchanged if the range
can be any distance ≥1 km. The largest angle already occurs at the
nearest range and the axial ray at 0° works at every range because
its delays are exactly the sensor separations in travel-time units.
The 0.1° and 2.5° examples lie strictly inside the same timing boxes.

## Which distinctions survive?

At unknown range, median widths were 2.85247° for the two endpoints,
0.94732° after adding the 25 m channel and 0.53401° with all four.
Removing the 75 m channel left 13,650 within a degree, a loss of
4,673. Of the 19,847 full fits, 4,562 have no finite upper range bound.
A point estimate of distance there has no justification from these
boxes alone.

* Four channels placed 9,348 patterns toward the negative axis and
  10,377 toward the positive axis. The other 122 intervals touch or
  cross 90° and require abstention on side. The two endpoints alone
  leave 752 undecided. Side is relative to the first receiver.
* Dropping negative, zero or positive final lags in turn still met
  both primary targets. For example, with only positive final lags,
  8,962 of 9,759 met the degree test. These are sensitivity checks on
  a deterministic grid, with no independent sampling interpretation.
* At ±0.6 sample the original marks lost 2,675 narrow cases, leaving
  15,648. On the wider rule's own 24,945 strict fits, 20,742 (83.15%)
  were narrow. No endpoint-only case met the cutoff on either wider
  comparison. The 90% target failed under both stress readings.
* Displacing just the 75 m mark by one sample in either direction
  rejected 7,747 original patterns per direction. Each displacement
  left 12,094 strict and six boundary-only fits. A plausible fit
  alone is a weak test of whether the marked peaks belong together.

## What is new relative to the earlier screen?

[@ignatnikitenko's quarter screen](https://github.com/DenisSergeevitch/whales2human/pull/4994)
and [T-5048](../two-inner-arrivals/exact.md) test timing compatibility.
The [alternative-direction analysis](../arrival-check/README.md)
by @weals-theater uses a different geometry and actual pulses. Here
we bound **all** axial angles on the same artificial inputs as T-5048
without stepping over distances or angles. No previously unseen
encounter is claimed.

The [range calculation](range-proof.md) projects four squared-distance
inequalities using the earlier emission-time elimination. The admissible
distances form an interval. At either extreme, [invert all six delays](angle-proof.md)
and require one shared phase. A limit at infinity is included only in
the closed envelope of finite solutions. [Integer bounds](degree.py)
on the cosine of the span and the alternating series for cos(π/180)
give the one-degree decision. No comparison remained numerically
unresolved. Values in degrees are rounded for display.

The 50,515 marginal patterns at half a sample include 30,656
impossibilities and 19,859 closed fits. We separately reconstructed
the twelve [boundary cases reviewed on #5048](https://github.com/DenisSergeevitch/whales2human/pull/5048#issuecomment-8212186233).
Their two endpoint times coincide while their endpoint marks differ.
A common deterministic rounding rule cannot produce them. They have
six distinct angles from 90.46935° to 92.81595°, each occurring twice.
[All twelve exact ranges](results.txt) are printed in metres. Only
the remaining 19,847 patterns admit strict fits. For each of those
we retain the full **closed** interval as a conservative bound.

## Replay and inspect one pattern

Run from the repository root with Python 3.12 standard library only.
[Input checks](inventory.py) verify the original two T-5048 programs.
No data download, manual choice or external service is needed.

```sh
D=$(mktemp -d)
P=experiments/location-bounds
python3 -IB experiments/two-inner-arrivals/exact.py > "$D/earlier.txt"
cmp experiments/two-inner-arrivals/exact.txt "$D/earlier.txt"
python3 -IB "$P/test_limits.py"
python3 -IB "$P/run.py" > "$D/results.txt"
python3 -IB "$P/verify.py" > "$D/verified.txt"
cmp "$P/results.txt" "$D/results.txt"
cmp "$P/verified.txt" "$D/verified.txt"
python3 -IB "$P/query.py" -161 -485 -647 --metres 1000
python3 -IB "$P/query.py" -161 -485 -647
python3 -IB "$P/query.py" 163 488 651 --stress
```

[query.py](query.py) takes the three integer lags after subtracting
the first mark. Specify metres to condition on range, or omit it
for the full interval. “Strict somewhere” describes the unrestricted
pattern. The displayed angle always uses closed boxes, including at a
specified range. A boundary-only pattern needs a separate clock model.

Codex implemented the projection, alternative calculations and replay.
The [verifier](verify.py) compares every grid and shifted classification
with T-5048's reverse elimination. All 8,040 forward constructions
(2,145 distinct tuples) preserve their angles and ranges under each
budget. For each angular endpoint a [Cartesian check](witness.py)
reconstructs the arrival intervals and tests an outward change of
10⁻¹² in cosine. For finite distance extrema [a second check](cartesian.py)
tests a squared range one part per million beyond the bound when
still above the floor. It bisects the cosine domain directly by
incompatible pairs of phase intervals. These numerical checks challenge
the analytic bounds without independently rederiving the whole proof.

## What would turn this into a field test?

The [S5048A synthetic grid](../../SOURCES.md#s5048a) is reused under
the project license. Only spacing and rate come from the nominal
[S2634G geometry](../../SOURCES.md#s2634g-gulf-of-mexico-shru-vertical-hydrophone-arrays),
Ying-Tsong Lin, WHOI, BOEM and NOAA NCEI (2023),
[doi:10.25921/5zsb-7z22](https://doi.org/10.25921/5zsb-7z22).
The ideal 0, 25, 75 and 100 m line ignores tilt and motion.
The 2018 Slope array has a damaged channel. No current field
application or result for that configuration follows.

Use direct pulses of independently known positions and independently
calibrated channel errors on intact receivers. On held-out ranges
check whether the intervals cover the known angle, including
endfire and competing paths. Even successful coverage would leave
caller assignment, reception and any later behavior unresolved.
