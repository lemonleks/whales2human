# T-1044 · Did an unusually timed fifth click predict a larger roll?

**The forecast failed.** On five later dates the timing cue made the
three-second forecast of another whale's roll worse on four dates and
raised average squared error by **4.08%**. Three observations had a
large influence. Leaving out both of the sparsest dates turned the loss
into a **0.28% gain**, still short of the planned 2%. The evidence
rules out success by this rule on these dates. It leaves open whether
whales respond to unexpected timing.

[@Waland2](https://github.com/Waland2) with OpenAI Codex ·
[#1044](https://github.com/DenisSergeevitch/whales2human/pull/1044) ·
[plan before scoring](https://github.com/Waland2/whales2human/blob/708d466bc0fa004869a3d7102b8d44a48c985e9d/experiments/fifth-rank-plan.md) ·
[decision log](../../experiments/fifth-rank-plan.md) ·
[replay](../../experiments/README.md#fifth-click-error-and-roll).
Exploratory reuse of existing encounters under [T01](../current/dive-intention.md).

## What would the fifth click add?

Suppose an opening usually leads to a fifth click at about 200 ms.
A 30 ms miss might be ordinary after a variable opening and exceptional
after a regular one. We predicted that **a miss ranking higher among
similar openings would precede more roll**, even given the size of the
miss. A shared activity or a turn already underway might explain both
the timing and the movement.

[#756](https://github.com/DenisSergeevitch/whales2human/pull/756)
estimated uncertainty **before** click five. Here the possible cue
arrives **at** click five. Earlier roll tests used
[tempo](https://github.com/DenisSergeevitch/whales2human/pull/31),
[rhythm changes](https://github.com/DenisSergeevitch/whales2human/pull/32),
[pulses](https://github.com/DenisSergeevitch/whales2human/pull/536) or
[successive first gaps](https://github.com/DenisSergeevitch/whales2human/pull/666).

Following the [#743 correction](https://github.com/DenisSergeevitch/whales2human/pull/743),
we restricted Sharma et al.'s [S01](../../SOURCES.md#s01-dominica-dialogues)
catalogue to 2005–12. Exactly 4,374 five-or-more-click calls on 80 dates
had four initial gaps of at least 10 ms. **Zero dates and zero call IDs**
overlapped any of the 3,933 [S19A](../../SOURCES.md#s19a-retagged-deployment)
rows from Assayag et al. and the Dominica Sperm Whale Project.

Find 24 historical calls nearest in their first three log gaps. Predict
the next log gap by the median and take the 90th minus 10th percentile
as width. Rank the actual absolute error against the 24 distances from
that median, with half credit for ties. Rank 1 means the miss exceeded
all 24. This is an analyst's reference distribution. We have no measure
of what a whale expected.

## What the recorder showed

Use the fifth arrival attributed to a nonwearer on the potential
recipient's tag. Measure how far the tag rolled from its starting angle
at one, two and three seconds, taking the largest absolute change by
the shorter arc. Each angle averages the preceding 0.4 seconds
circularly. Predict the natural log of one plus this change in degrees.

The history model H knows both preceding three-second movements, current
posture and depth, recent turning and depth change, marked activity,
all four gaps, their total duration, the historical median, width,
neighbour distance and **raw absolute log error**. H + rank adds one
number. The [plan](../../experiments/fifth-rank-plan.md) fixes the ridge
fit and controls. Early forecasts hold out whole dates, also withholding
both dates of the same known wearer together (078a and 085a). The model
trained on all early dates supplies every later forecast. No known
wearer ID spans the two panels, but unidentified whales may recur.
Later dates were previously studied. Fit settings stayed fixed.

| Panel | Events / dates | Repeat prior movement | H | H + rank | Rotate rank and refit | Gain vs H | 95% date bootstrap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Early | 419 / 6 | .542618 | .623607 | .616451 | .626450 | +1.15% | −0.86 to +2.69% |
| Later | 68 / 5 | 1.256745 | .917821 | .955225 | .908104 | −4.08% | −18.78 to +0.67% |

Lower mean squared error is better. Average within date, then give each
date equal weight. The intervals resample whole paired date scores
10,000 times with the fits held fixed. With few dates, recurring animals
and overlapping training folds they describe sensitivity only. The rank
coefficient was positive in every fit. Neither panel cleared 2%. On
early dates repeating the last movement beat both fitted forecasts.

| Date | Tag | Cases | Width vs miss¹ | Covered¹ | H | H + rank | Helped / hurt |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 1 | — | 1 | .40607 | .41925 | 0 / 1 |
| 2014-04-29 | 119a | 30 | .464 | 23 | .59598 | .59868 | 13 / 17 |
| 2015-03-02 | 061b | 217 | .398 | 112 | .99874 | .96286 | 145 / 72 |
| 2015-03-19 | 078a | 49 | .031 | 30 | .46949 | .46021 | 27 / 22 |
| 2015-03-26 | 085a | 68 | .443 | 39 | .62911 | .62817 | 33 / 35 |
| 2015-03-31 | 090a | 54 | .350 | 47 | .64226 | .62953 | 35 / 19 |
| 2015-04-01 | 091b | 6 | −.746 | 5 | .25430 | .24515 | 4 / 2 |
| 2015-04-10 | 100b | 34 | .601 | 30 | .47064 | .47625 | 18 / 16 |
| 2016-04-12 | 103a | 1 | — | 0 | .24113 | .33459 | 0 / 1 |
| 2016-04-24 | 115b | 25 | .595 | 22 | .38708 | .38752 | 14 / 11 |
| 2016-05-13 | 134a | 2 | −1 | 1 | 3.23595 | 3.33261 | 0 / 2 |

¹ Pearson correlation of width with absolute log error, and number inside
the median ± half width. The two-case correlation has no useful precision.
The interval covered 252/419 and 58/68 by event. The wide variation by
date limits interpretation of the rank. On later dates it improved
36/68 individual predictions, yet the larger misses outweighed the wins.

## Could a different weight save the forecast?

For each event subtract the rank predicted by H's training features
from the observed rank. Call this difference r. The script checks that
H + rank equals H plus the fitted rank coefficient times r. Allow one
common nonnegative coefficient b chosen **after seeing all outcomes**
in a panel. With C the mean of r × (observed − H) and V the mean of
r², the loss is H's loss − 2bC + b²V.

On later dates **C = −.064577 and V = .043540**. Every positive weight
increases loss. Giving each event equal weight also gives a negative C
(−.006886) and a 1.28% loss at the fitted weight. Even a mixture of
these two weighting schemes has its minimum at zero. This bound applies
only to this additive correction to these fixed predictions. The early
best possible saving of 3.20% would still lose to repeating prior motion.

- **Sparse dates.** Dropping one scored date at a time left +0.26 to
  +1.68% early and −6.68 to −2.15% later. A post hoc joint omission of
  103a and 134a left 65 events on three dates. Loss fell from .370673
  to .369641. Even the best positive weight could save only 0.33%.
  The three-date subset also misses the coverage minimum.
- **Dominant date.** Removing 061b and refitting gave −0.12% early
  and −2.26% later. Giving each event equal weight instead gave +2.65%
  early, with 061b supplying 217/419 observations.
- **Already moving?** Moving all sensor windows 12 seconds earlier
  gave −0.22% and −0.32%. Below 5° of preceding roll, the apparent
  early gain of 2.50% (175 cases) became a 1.73% loss (32). A post hoc
  audit excluding steep pitch throughout follow-up retained 408 and 67
  cases with gains of +1.80% and −4.08%.

  *Added 30 December 2026 by @egbred, audit by @sergey-nechaev
  ([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
  with the [drifting posture put
  right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides)
  the windows 12 seconds earlier give +1.63% on the later dates, not
  −0.32%. Without 061b the early dates give +0.06%, not −0.12%. This is a
  forecast of roll, and the roll of the repair [failed its
  checks](../../experiments/posture-audit/README.md#what-this-cannot-clear),
  so the new numbers are open. The forecast still fails.

- **Right event?** The table rotates ranks one place per date, including
  in training. A [second control](https://github.com/Waland2/whales2human/commit/c1573ec33c10820fa9bb668d8853b4ef16daf1ae)
  added after development keeps fits fixed and averages loss across
  every cyclic position of the entire correction in each recording
  segment. Of the early and later cases, 410/419 and 66/68 respectively
  had at least one substitute.
  Actual pairings beat this control early (.616451 vs .623781) and lost
  later (.955225 vs .937810). Rearrangement can break the association
  with the individual opening.

## Tracking the misses

Back-transformed degrees for [S19A](../../SOURCES.md#s19a-retagged-deployment)
lines, header counted as one. Two maximal ranks led to corrections in
the predicted direction with opposite consequences for error. The two
134a cases show why a single date matters.

| Line | Rank | Previous | H | H + rank | Observed |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2781 | 1 | 6.96 | 7.23 | 7.64 | 16.29 |
| 3119 | 1 | 13.67 | 20.84 | 22.83 | 12.36 |
| 3906 | .875 | 4.43 | 5.62 | 5.50 | 38.50 |
| 3909 | .75 | 38.86 | 20.78 | 21.58 | 2.56 |

An individual prediction can decrease despite a high rank because the
other predictors already anticipate some of that rank.

## Which calls could be assigned?

We used one tag on each of 13 dates and omitted the disputed
[133 clock](../../experiments/translator/README.md). Of 3,933 annotations,
905 were outside these views. Starting from 3,028, the following
exclusions apply in order. No case survived on 114b or 097a.

| Panel | All | Role | Short or invalid prefix² | Competing click | Release buffer | Missing trace | Steep start | Too close | Kept |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Early | 2462 | 955 | 279 | 600 | 16 | 0 | 133 | 60 | 419 |
| Later | 566 | 195 | 49 | 113 | 0 | 0 | 135 | 6 | 68 |

² Require five marks with four gaps ≥10 ms and total span ≤2 s. Use
Focal 0, local Whale >1, IDN 0. Reject other annotated clicks from
100 ms before onset through decision. Stop reconstructing competing
trains at the first invalid gap or end of stored intervals. The
annotations can miss clicks. Use [Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture)
file seconds, last available sample (10 Hz or 12.5 Hz on 134a), and
[W02 release buffers](../../experiments/dive.py) where available.
Exclude absolute pitch ≥60° at either decision clock. Take decisions
at least three seconds apart. History can overlap. The 47 early and
eight later segments are not independent encounters.

Only **15 early and zero later** openings also matched exactly one
wearer prefix on a different tag that day, with no rival wearer match
and all four gap differences below 2 ms. Across 13 matches on 119a/b
and two on 078a/c the onset offset ranges were 0.9 and 0.5 ms. On these
15 cases H scored .359087 vs .359748 with rank. Matching can recover
the same sound twice without proving who made it. Clock offset and
propagation remain confounded. Local labels cannot exclude echoes,
and arrival at a tag cannot establish perception or tag attachment.
The forecast assumes the published roles and call boundaries are
available. We did not test live recognition of the five clicks.

Retire this particular forecast. The next discriminating test needs new
synchronized tag pairs with independently localized direct arrivals,
both movement histories and repeated examples of similar raw misses
after openings of different predictability.
