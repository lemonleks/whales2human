# T-4475 · Could the comparison have been available in time?

Exploratory audit, @stanislavliepa with OpenAI Codex · 29 December 2026

On exactly the Norwegian S2648R tag days of [#4475](../before-dive/forecast.md)
and [#4430](../../theories/current/norway-coda-dives.md), a useful
**earlier-cycle** rule should save error across the entire supported
roster and more at coda minutes than at matched earlier minutes,
whereas an association requiring later coverage can disappear when
support is cut off at the sound. This specifically tests a selection
mechanism acknowledged by @weals-theater. The earlier-cycle scores are
unknown. The 28/14 general loss and 23/13 retrospective gain, and
other work on these tags including the 2019 paired date, are known.

Checked LOG, open PRs, SOURCES, [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062),
the [encounter rules](../../tools/encounter-register.md) and
[failed forecast](../../theories/failed/before-dive.md). [#5017](https://github.com/DenisSergeevitch/whales2human/pull/5017)
addresses own codas off the Azores. This audit asks what information
a tag record supplied by the decision time. A mark could be from
the wearer, another whale or a miscoded sound. There is no independent
caller, propagation estimate or verified recipient and no claim of hearing.
Do not infer silence. The nominal issue time assumes an annotated onset
can be recognized by the next minute. We cannot check live recognition.

## Reconstruct exactly before interpretation

Use [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
Burslem, Miller and Isojunno, 3S field and acoustic audit teams,
[OSF version 1](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1),
CC BY 4.0, SHA-256
`22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`.
Use the pinned primitive reader by @codeproger, no execution of R objects.
Exclude sw19_255d for failed depth. Credit @sergekzhr for the sound
table offset, @weals-theater for [the forecast](../before-dive/forecast-plan.md)
and [same-tag check](../before-dive/support-plan.md), @sergey-nechaev and
@Tenischev for the earlier controls. Use the actual [matching code](../before-dive/reference.py)
and [forecasts](../before-dive/forecast.py), then independently reconstruct
the selection and forecasts. Reproduce both parent scores to printed
precision or resolve discrepancies before interpreting.

* Sort deployments by label. Use minute k from the first minute timestamp,
  rounded seconds differences / 60 to the nearest integer, blanks for
  missing minutes. One holdout group per first eight characters of
  deployment name. Keep the 33 groups intact, including simultaneous
  tags. All control days other than a held-out day may train, including
  later dates. The new restriction is on the held-out tag's own record.
* Depth is depth_first. One-minute steps ≥13.5 m down score 1,
  ≥13.5 m up score −1, otherwise 0. For the outcome use the mean
  of twelve steps from t+6 to t+18. At minute a let t=a+2.
  Keep a≥30 with a known phase and complete depths a−30 through
  a+20 inclusive. Reject if a CODA other than original clang or
  trumpet starts before a+1 and ends at or after a−30. Include
  doubtful CODA marks. Start is sfromtot minus deployment origin
  in minutes. Use duration in seconds, missing as zero. A start
  in [a+1,t) makes one positive minute regardless of multiplicity.
  Other eligible minutes are unmarked controls.
* Reconstruct phase forward at a. A depth gap clears state, resets
  the top clock and advances cycle. A prior-minute maximum ≥200 with
  current depth >22.5 starts a dive. Depth ≤22.5 or prior minimum
  ≤22.5 resets top, ends a dive if active and then advances cycle and
  sets the return clock. Otherwise depth ≥200 also starts a dive.
  In a dive use the step's sign and age since top, with initial top
  at zero. Outside a dive require a prior return and take age since
  return. Separate surface (≤22.5) from shallow. Match phase and
  sign of summed last three step indicators through a. Also match any
  ship activity over the preceding 60 whole minutes, truncated at zero.
  Ship activity means Session other than Baseline or Post-prefixed,
  UPAS outside empty or None, or SON > 0.
* Except surface, require depth within max(25 m, 15% of target).
  In dive match age within 10 min. At surface or shallow below
  20 min of age match below 20 and within 1 or 5 min respectively.
  For rest age ≥20 require ≥20. Within each control tag cycle use
  nearest age then earliest, except average all matches for long rests.
  Average cycles equally within day and days equally. Require ten
  cycles over at least three other days. For every other training coda
  similarly exclude both its day and the held-out day. Average observed
  minus predicted across eligible training codas by day then equally
  across at least eight days. Add this one offset without clipping.
  No restriction to training codas with a prior same-tag match.

## New decision rule

On the target's own tag repeat control matching at a in another cycle.
Require control reference b ≤ a−54. This makes its outcome end by a−34.
Pick minutes within cycle as above, then retain only controls having
their own supported cross-day forecasts. Use no other tags of this day.
Give minutes equal weight within eligible cycles, cycles within a
target, targets within day and days equal weight.

1. Reproduce parent with |b−a|≥54. Split into earlier only, later only,
   both and neither. Report the paired coda gain G and gain C from
   applying the same offset to controls as if marked. Gain is baseline
   squared error minus adjusted squared error. Recalculate G, C and
   G−C with only earlier cycles. Show later-cycle checks on matched
   subsets. No causal interpretation of subgroup differences.
2. **Primary policy** over every supported coda minute in the full
   roster. Use the offset only when earlier support exists, else use
   unchanged baseline. Keep the original day weights even on days
   with no change. Compare always, never and any-time support. Report
   the policy gain and earlier G−C after removing each of 33 days
   from training, control eligibility and scoring and refitting.
   Include contrasts by date. Check an earlier-outcome diagnostic
   t−18 to t−6 with the same fitting times and supports, relearning
   the offset on that outcome.
3. Check what happens if depth need only be complete through a+1
   when issuing at t. Keep all other filters and training data.
   Count extra eligible coda minutes without follow-up and report
   their earlier-support decisions. Bound policy gain over the full
   supported issuance roster for any missing outcome in [−1,1].
   No retrospective use of future support in this branch.

## What could this study detect?

For a positive audit require at least eight earlier-supported days
(the parent specificity floor), a lower policy gain bound above zero
and positive G−C on measured cases, with positive measured policy
gain and G−C in every valid day deletion and no failed deletion.
Below this support leave the policy unresolved. Otherwise retire
the proposed stable policy if it fails. Report any gain restricted
to known days and the influence of one day rather than counting
overlapping minutes as independent. Even a pass calls for independent
tags with assigned sources. This tests selection and predictability
on reused days and cannot establish the absence of a listener response.
