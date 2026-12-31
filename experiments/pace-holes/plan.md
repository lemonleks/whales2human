# Can short records and single gaps hide a change of hunting pace?

31 December 2026 · Owner @weals-theater · Performed by: @weals-theater (with OpenAI Codex)

**Exploratory coverage audit.** [T-5205](../../theories/failed/pacific-pace-follow.md)
by @iegorov553 found a ten-second following slope of −0.01716 among
2,089 pairs (1,813 targets). The 98.75% interval ended at +0.03732.
The authors and [reviewers](https://github.com/DenisSergeevitch/whales2human/pull/5205)
already noted the exclusions. Of the pairs eligible from the past, 92
had a large target step and 823 lacked a qualifying target. How far can
the measured slope move if we use the short lists and bridge only gaps
of one bin? A link between detection and pace, or shared foraging
conditions, could change the answer without any listening.

The benchmark is **+0.044**, the mean measured T1 slope printed for a
coupling of 0.08 in the [parent simulation](../pacific-pace-follow/power.txt).
It is a scale for a point estimate, neither a significance cutoff nor a
conversion to a biological effect. I expect isolated gaps to be insufficient
to reach it. I read the published plan, code, reviews, counts and examples,
including examples of large opposite movements, before this plan. I have
not scored the extensions. No absence claim, progress check or new power
calculation. See the [listener guide](../../theories/current/listener-summary.md).

## One spent set

Use all 31 2024 click tables in the [manifest](../pacific-pace-follow/inputs.sha256)
at 971c68309e60c84f57757a9465ce6bdea3a924f6 (manifest SHA-256
`1365552818711eca361a6ebfe38321957481c797723be8ee7cb36a0fa6c1952b`
with LF). Check all hashes before scoring. [S-ONC-BOX](../../SOURCES.md#s-onc-box-ocean-networks-canada-box-arrays),
Ocean Networks Canada Society, CC BY 4.0. Use @abarsegov's
[T-4259](../pacific-boxes/README.md) derived clicks, as in T-5205, with
recordings also used in T-4368. No new audio, split, training or reserve.
No corresponding entry found in the [fault list](../../tools/known-faults.csv).
Use the original gate, which [lost some crowded files](../pacific-boxes/refill.py).
Tracks and their labels use finished 600 s stretches. File limits, echo,
masking and tracking loss can mimic a pause. No paired tags, identity,
verified direct paths, movement or travel times to a recipient. Use the
single array clock per stretch with no offset. Times are rounded to ms.
No claim about order at an animal or about live prediction.

## Rebuild T1 up to its target, copying the [parent rules](../pacific-pace-follow/plan.md)

* Keep `what == kept`. Within place, stretch and track, stably sort by
  `round(float(second)*1000)`. Keep the first and each arrival >120 ms
  after the preceding **raw** arrival. Bin b is [10b,10b+10) s for b=0..59.
  Keep consecutive differences with both ends inside, in seconds (ms times
  0.001), between 0.30 and 2.00 inclusive. Keep those within ±25% of their
  median, endpoints included. Let n be the remaining count, p the natural
  log of their median, undefined for none. Reliable means n≥5.
* At t=10b s for b=2..59, take each ordered pair of distinct tracks A
  and B within place and stretch. On each track require reliable bins
  b−2 and b−1 with absolute step ≤0.30. Use only [t−20,t) for circular
  mean bearing (≥5 arrivals each, separation ≥15°) and veto any two
  arrivals across tracks ≤5 ms apart there.
* Apply the [prefix echo check](../pacific-pace-follow/check.py) with A
  first. Use arrivals strictly before t. With ≥12 on each track, start
  at the later first arrival. Take successive full 60 s slices, discarding
  the remainder unless there is no full slice, then take the partial one.
  For each [s,e) with ≥12 arrivals on each track form every A arrival a
  in it with B arrival h before t and |h−a|<8 s. For each slope j×0.0003,
  j=−5..5, find the most h−a−slope×(a−s) in any closed interval 20 ms wide.
  Flag if this reaches 40% of the smaller within-slice count. Reject if
  at least one and at least half the eligible slices flag.
* x=pA[b−1]−pA[b−2]. Fit y=pB[b]−pB[b−1] by weighted least squares on
  1, pB[b−1]−pB[b−2], pB[b−1], x. Report the coefficient on x. Weight
  each companion 1/k where k qualify for this B, b, place and stretch.
  This target has one shared y. Freeze histories and membership before
  restoring outcomes. Do not propagate restorations into future histories.
  Overlapping windows and reciprocal pairs are dependent. Join all kept
  stretch dates in UTC across sites into runs with gaps ≤1 day, before
  eligibility. Omit one whole contributing run at a time and refit.
  These ranges describe leverage, not population confidence limits.

## From measured steps to conditional limits

1. **Replay.** Require reliable target b and |y|≤0.30. Stop on disagreement
   with the published counts above, 25 contributing runs or slope rounded
   to five decimals. Stop on failed hashes or calculation errors.
2. **Large steps.** Include all reliable targets, clipping y to [−0.30,0.30].
3. **Short lists.** Additionally keep n=3 or 4, same clipping. Three is the
   shortest list whose median can resist one extreme interval. Count targets
   and pairs by n (0,1,2,3,4,≥5) and separate zero from nonzero click counts
   when n=0. Check the proxy on every distinct replay target, comparing
   clipped steps using only the first three or last three retained intervals
   with all retained intervals. Give median and 90th percentile absolute
   error (nearest rank). This checks truncation only.
4. **Single gaps, primary.** Add targets with n<3 only when the next bin
   b+1 exists in that stretch and is reliable and
   |d|=|pB[b+1]−pB[b−1]|≤0.60. Allow y anywhere between 0 and d subject
   to |y|≤0.30 and |d−y|≤0.30. Reference d/2. This assumes continuing pace
   without overshoot. Check the assumption by hiding each replay target
   with such flanks and counting how often its observed y lies outside
   (tolerance 1e−12). Count missing next bins, unreliable next bins and
   infeasible steps separately. Future information enters only this audit.
5. **Challenges, no vote.** Repeat 4 from 2 treating all n<5 as unknown.
   Separately, after 3, let every n<3 have any y in [−0.30,0.30] keeping
   pB[b−1]+y in [ln(0.30),ln(2.00)]. Use reference zero. This last stress
   test postulates a pace even at possible stops. Neither reference is
   evidence for a missing value.

For fixed rows the slope is linear in the outcomes. Sum its coefficients
over companions first. For each unknown target choose the endpoint giving
the larger contribution for the maximum, the other for the minimum.
Report both, the reference slope and the least number of targets that must
depart from reference to reach +0.044. Add the largest available gains
first, reporting zero if already reached and impossible if insufficient.
Also report the smallest root mean square change from reference across
all unknown targets reaching that benchmark when feasible. Solve for
increments equal to a common nonnegative multiplier times each coefficient,
clipped to the allowed increments. Use bisection to 1e−10 in slope or better.

**Decision.** On 4, if the full maximum and all run-deletion maxima are
below +0.044, isolated gaps under these assumptions are insufficient.
If all meet or exceed it, the benchmark is possible in each fit. Otherwise
the answer depends on the run. Abstain for no variable gaps, fewer than
two runs or a singular fit. Maxima may use different completions. Even
attainability says nothing about the actual missing outcomes.

**Timing control, no vote.** For each ordered pair within a stretch with
L≥6 eligible times before target screening, rotate the ordered x values
by floor(L/2) positions forward with wrap. This moves each by ≥30 s and
keeps pair and local pace distribution. Drop shorter pairs and reweight
companions in the subset. On 4 and the final stress test report slopes for
actual and rotated x, and bounds for their difference using the *same* y
in both fits (subtract coefficients before optimizing). The rotation can
use later data and preserves neither trends nor exact activity at cutoff.

Run `python3 -I -B experiments/pace-holes/audit.py` from the repository
root. Rebuild the main counts and bounds separately, check synthetic
examples by enumeration and publish per-run influence and source locators
for decisive examples. Independent tags and known continuous coverage are
needed to separate track loss from a change of behavior.
