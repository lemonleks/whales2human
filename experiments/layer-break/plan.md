# Does a change in pursuit depth predict a break on the other tag?

27 December 2026 · @ormeilu with OpenAI Codex · exploratory ·
[Movement and hunting](../../theories/current/listener-summary.md)

The closest gap forecast [T-175 corrected by #3344](../../theories/failed/paired-lull.md)
and [#3698](https://github.com/DenisSergeevitch/whales2human/pull/3698)
share all four 2019 pairs below. If the **depths at which A buzzes**
matter beyond both whales moving through a changing layer, increasing
separation specifically at marked minutes should improve B's two-minute
gap forecast even against a shifted A trajectory at the same final depth.

T-175 used a break on A, T-442 a single flag weighted by distance for a
new start, [T-326](../../theories/failed/buzz-layer-depth.md) the first
pursuit depth and [T-481](../../theories/current/layer-stay.md) staying
at depth. I have seen those results, the correction, the comment on
#3698 about always predicting no start, and the simulated common layer
in [#3590](https://github.com/DenisSergeevitch/whales2human/pull/3590).
No outcomes selected for this question yet. Checked the log, open work
and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No fresh dates claimed or reserved.

## Observations

Use [Wensveen et al. S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
at 0a36e4c7, with the [T-2964 repair](../buzz-marks/README.md)
verified in [T-3375](../../theories/current/buzz-key.md). Run
[plots.py](../buzz-marks/plots.py) read then repair on the pinned
Appendix B [S300F](../../SOURCES.md#s300f-norwegian-depth-plots) and
minute files S160W and [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
(the latter for panel matching only, no earlier clocks used). Use its
filled flags (140 zeros on 244a and 117 on 255b become starts).
Repeat from scratch with its dropped baseline (original marks, exclude
dives missing at least five) and with the original. No model states.
Baseline can include later hours after exposure. No unexposed claim.

Both directions of sw19_241a/b (29 Aug), 244a/245a (2 Sep), 255b/c
(12 Sep), 259a/b (16 Sep), first overlap UTC. Hold out each whole pair
against the other three, including overnight, both directions, plots
and reannotations. No other tags, including same-animal doubles,
failed pressure on 255d or disputed starts on 243a. Use field wearer
assignments independent of the forecast. One minute flag per wearer
for at least one audited rapid click train start, depth_first as depth
proxy, fluken as strokes. Neither raw pulse attribution, echoes, masks,
attachment at each instant, range nor direct arrival at B can be
verified here. The cue is observable by an analyst. Depth need not be
audible. Order below is nominal only.

## One decision per B row

Round datetime to nearest tenth second UTC. Contiguous 60 s bins,
left closed. At B boundary t use nine completed B minutes ending at t,
require last flag 1 and finite depth at t. As in the
[T-175 plan](../paired-lull-plan.md) the latest scheduled A minute
must end by t−90 s, even before B's qualifying minute. No backfill.
Use that and five preceding A bins. Both histories require baseline,
binary BUZZ_pres and finite depth and strokes throughout. Require a
mark in each three-minute A half. No other depth limits. Match each A
depth to B's first scheduled depth at or after that A bin's start
(nearest to its midpoint, later on ties). Require all six in B history.
Y=1 if B has two zero flags from t through t+120 s exclusive.
Score only two contiguous binary baseline bins, otherwise count as
unknown by cue sign. Zero allows ongoing pursuits or missed starts.
Neither zero nor missingness means no motion. Separately tabulate
absolute pressure-depth change ≥50 m from t to t+120 among gaps with
finite endpoints and baseline throughout those three rows. Leave all
other movement unknown. This is displacement, not a cessation label.

For each half take mean absolute A–B depth gap at marked A minutes
minus its mean over all three minutes. Subtract early excess from
late excess to get X in metres. This removes a shift common to all
minutes in a half. Positive X predicts a break. No claim to measure
the prey field. Compare these fixed probabilities:

- H is mean Y of 25 nearest scored training rows, Manhattan distance
  using B depth at t /200, nine B flags individually, last two B
  one-minute depth increments through t /50 and last two B stroke
  counts /5. Break ties by one-based original B table position.
- C repeats H's search adding last A depth /200, last A strokes /5,
  mark counts in each A half and last A flag, plus early and late
  mean absolute gaps (all minutes) /100 each and each animal's late
  minus early mean depth /50 on those six aligned samples.
- F = C + .10 × (sign X − mean training sign among C neighbours),
  clipped to [0,1]. Sign is −1,0,+1 with |X| ≤ 1e−8 m treated as zero.
  This tests a ten-point change per step, following T-175's fixed
  adjustment size. Compare also constant zero, one and train prevalence.
  Abstain with fewer than 25 training rows.

For a diagnostic only, substitute every other qualifying six-bin A
history on that tag ending at least six minutes earlier or later and
within 50 m of the observed last A depth. Require the same A fields
and marks in both halves, no B condition on donors. Translate all six
depths rigidly to match the observed last A depth exactly. Recompute
only sign X against the actual B samples. Average squared losses over
donors per case, compare F and C on those same cases. No donor means
no control. Report earlier-only too. Future donors are never forecasts.

## Decision and sensitivity

Score mean squared probability error within pair then equal pairs.
Seek ≥.001 saving vs C (as in [T-442](../../theories/failed/buzz-layer.md)),
strict gains over H, constants and matched shifts, positive vs C on
three pairs and after dropping each test pair without refit. Require
four scored pairs and four with controls for a candidate. A loss vs C
retires the update on this sample, other misses are inconclusive.
Rebuild with A clocks ±15 s (stress, not bounds), and report gains
using the original fits where B already climbed ≥50 m in its final
minute and elsewhere. Change target flags including the cutoff and
verify forecast invariance. Print exclusions, per-pair results, signs,
all misses at probability ≥.5 and check independently from source rows.
Run python -I experiments/layer-break/score.py ORIGINAL FILLED DROPPED
on the three Rdata paths.

**What could this study detect?** Even four independent positive signs
give only 1/16 one-sided under fair signs, 1/8 without one pair.
At .05 no such sign test can detect even a universal improvement.
These reused dates can test whether this fixed ten-point update beats
its competitors here. They cannot exclude a listener effect or pass
a Listener check. An independent test needs new synchronized close
pairs with observed prey, reception, coverage and ongoing movement.
