# T-1587 · A short heard-coda IPI and the wearer rising (small callers untested)

22 December 2026 · @aklto with Claude Code (Opus 5.5) · [#1587](https://github.com/DenisSergeevitch/whales2human/pull/1587) · track [T01](../current/dive-intention.md) (listener stage) · **exploratory** · revised after a second independent review and a further review (post hoc)
· [Frozen plan](../../experiments/small-caller-rise-plan.md)
· [Replay](../../experiments/README.md#small-caller-and-the-wearer-rising)

Replaced title: "A small caller's coda and the wearer rising". On tag 061b,
which holds over half of the labelled anchors, the label tested here mostly
marks IPI values inconsistent with the caller's other codas (likely misreads),
not small callers (see below).

**Not supported, for the label as defined. Small callers were not really
tested.** We asked whether a tag wearer moves differently over the next 30 s
after a heard coda whose inter-pulse interval (IPI) in the S19A table is at
least 0.6 ms below the wearer's own, compared with a heard coda at an
adult-sized IPI. We predicted that the wearer would rise. The forecast
already used the wearer's depth, its vertical speed over the last 5 s and
30 s, its pitch, its own calling and the bout's activity. Adding the label did
not help. The equal-date gain in mean squared error was **−0.177 m²**
(−0.64% of the baseline). It was positive on **1 of 4** scored dates. The
rotation p was **0.569** (999 draws). The fitted effect was **−0.03 m** of
extra rise. This verdict follows from the frozen rule.

**What the label picks up** (post hoc, after a second independent review
and a further review;
[output](../../experiments/small-caller-rise-posthoc-output.md)). Tag 061b
holds 34 of the 64 labelled anchors. There the label mostly marks IPI values
inconsistent with the caller's other codas (likely misreads), not small
whales. 166 of the 170 short codas come from callers (the annotators' `REC` ×
`Whale` label) whose median IPI is 2.57–3.18 ms. That is adult-sized and
within 0.6 ms of the wearer's 3.09 ms. In 127 of the 170, the same caller has
a coda with a valid IPI above the threshold within 10 s. The short codas'
pulses are less regular: their median within-coda SD of valid IPIs is
0.196 ms, against 0.028 ms for the other heard codas and 0.007 ms for the
wearer's own. Still, 65 of the 170 have consistent pulses (SD ≤ 0.1 ms). All
170 lie at or below 2.49 ms, where
[#748](https://github.com/DenisSergeevitch/whales2human/pull/748)'s blind
audit of this same tag found the table wrong with probability 0.375
(≤1.692 ms) and 0.429 (1.692–2.717 ms), almost always too low. Those rates
predict about 69 of the 170 wrong (41%), so #748 alone does not show that
most are misreads; that reading rests on the caller pattern. Other tags
differ: on 085a, 35 of the 46 short codas come from callers whose median IPI
is also short. Only 14 of the 64 labelled anchors, none of them on 061b, come
from a caller whose median IPI is also small ("caller-median small"), and
only 6 from a caller with at least 3 valid codas, at least 80% of them short
(the strict tier). Both are too few to score: 2 and 1 scored dates,
INCONCLUSIVE under the plan rule. So this was a test of a noisy IPI label.
**Whether a heard coda from a confirmed small caller changes the wearer's
movement remains untested.**

Replaced: "On these tags a short table IPI is mostly a misread IPI, not a
small whale" (it holds on 061b, not on 085a) and "median within-coda IPI SD
is 0.393 ms, against 0.030 ms" (that SD kept placeholder IPIs such as 65535).
"Caller-confirmed" is renamed "caller-median small" throughout.

The design is also weak for a rise after small callers. A uniform 2 m rise
is detected if every labelled anchor rises (post hoc, first round). If only
the 14 caller-median-small anchors rise, 2 m is not detected, 5 m passes the
rule (p 0.030), and 10 m fails again, because the frozen label then
mispredicts the dates whose labelled anchors got no plant. The 5 m pass is
optimistic: 8 of the 14 anchors fail the strict tier (Q2). Under the review's
version of the caller median (10 anchors), none of 2, 5 or 10 m passes. On
the 6 strict-tier anchors only 10 m passes (Q3).

Replaced: "Read the result as 'no transferable rise detected on essentially
one informative tag.' It does not show that small callers have no effect.
Post hoc checks of the within-date contrasts and of a calf-range cue (IPI
≤2.0 ms) point the same way." The calf-range cue rests on the same table IPIs
and has the same problem. Also replaced: "A uniform planted rise of 2 m on the
same anchors would have passed the rule". That holds only for the noisy label.

Both arms of the comparison contain a heard coda, so "a call happened" is held
fixed. This avoids the 80% cue prevalence that limited
[T-1174](heard-coda-surfacing.md).

## Counts

The unit is an **anchor**: the end of a heard (`Focal` 0) coda that falls at
least 30 s after the previous anchor on the same tag. The 30 s outcome windows
on one tag therefore never overlap. Tags on one date may hear the same coda, so
we keep each date's tags together when scoring by date.

- There are 23 tags with S06 prh files. We excluded four: 078b (9 wearer
  codas), 115b (7), 114a (1 wearer coda, no heard codas) and 133b (no `Focal`
  labels). The remaining 19 tags on 13 dates give **347 eligible anchors**,
  and **64** of them have a short-IPI heard coda in the previous 10 s (S=1).
- The S=1 anchors are concentrated. Tag 061b on 2015-03-02 holds **34 of 64**.
  The others are 085a (11), 103a (7), 078a (5), 091a (2), 119b (2), 106a (1),
  090a (1) and 134a (1).
- **Four dates were scored**, each with at least 3 anchors in both arms.

| Date | Anchors | S=1 | Mean 30 s change after S=1 / S=0 (m, + deeper) | Gain (m²) |
| --- | ---: | ---: | --- | ---: |
| 2015-03-02 | 114 | 34 | +1.03 / +1.13 | −0.6893 |
| 2015-03-19 | 22 | 5 | −2.73 / +4.48 | −0.0134 |
| 2015-03-26 | 43 | 11 | −1.46 / +1.26 | −0.0052 |
| 2016-04-12 | 17 | 7 | +23.69 / +3.26 | +0.0007 |
| **Equal date weight** | | | | **−0.1768** |

Gain is the baseline MSE minus the MSE with the cue, so a positive value
favours the cue. Each date is predicted from models fitted on the other 12
dates. The raw means for 2015-03-19 and 2015-03-26 lean toward rising, but the
baseline already predicts that difference from the wearer's own state.

**Four dates; the labelled anchors come from three wearers at most** (post
hoc, after the second review).
The S=1 anchors on the scored dates come from Atwood (061b), Fork (078a on
2015-03-19 and 085a on 2015-03-26) and an unidentified whale (103a), by the
S19A `Name` field. Tweak's tag 078c adds 4 S=0 anchors to 2015-03-19. Fork
also wears 090b on 2015-03-31, which is not scored. On 2015-03-26, 30 of the
46 short codas come from one caller (`REC` sw085a001_1109, `Whale` 4, median
IPI 2.325 ms against Fork's 3.32 ms), which is in the cue window of 4 of that
date's 11 S=1 anchors.

**2016-04-12 (tag 103a).** The raw means differ: the wearer went deeper
after short-IPI codas (+23.7 m against +3.3 m). Once the wearer's own state is
accounted for (R2 below), both arms went deeper than forecast: the S=1
anchors by 0.54 m and the S=0 anchors by 2.82 m (Q8). So the S=1 anchors rose
2.28 m relative to the S=0 anchors, not relative to the forecast. That is the
predicted direction, but with 7
against 10 anchors (permutation p 0.56) it is neither support nor a
counterexample. The date's gain is +0.0007 m². Replaced: "**Counterexample.**
On 2016-04-12 (tag 103a), the wearer went deeper after small-caller codas …
This is the opposite of the prediction." The raw difference is explained by
the wearer's state. Across all anchors, the fitted cue coefficient is a
negligible −0.03 m.

## Checks

| Check | Result |
| --- | --- |
| Rotation: S labels shifted circularly along each tag's time-ordered anchors (999 draws, seed 20261222) | null mean −0.1946, 95th percentile +0.3470, **p = 0.569** |
| Pre-trend placebo: outcome depth(t) − depth(t−30), features at t−30 | G_pre −0.2574 on the same four dates. The cue does not "predict" the past either |
| Delete each scored date and refit | −0.7689 to −0.2796, 0/3 every time |
| Small threshold 0.4 / 0.8 ms | −0.6542 (1/5, 98 S=1) / −0.2099 (2/4, 58 S=1) |
| One tag per date (most anchors) | −0.0687 (2/4) |
| Drop heard codas within 2 s of a wearer coda | −0.8477 (1/3, 261 anchors, 42 S=1) |
| Anchors at depth(t) ≥ 10 m | −0.1504 (1/3, 276 anchors) |
| Separate recount (pandas, `numpy.linalg.lstsq`, own prh reader; same agent, separate code) | 347 / 64 anchors, the same four date gains to four decimals, G −0.1768, 1/4, β −0.029, G_pre −0.2574, rotation p 0.595 (199 draws), NOT SUPPORTED |

### How large an effect could the design see? (post hoc)

We wrote [small_caller_rise_power.py](../../experiments/small_caller_rise_power.py)
after the result. It imports the scorer unchanged. It subtracts a planted rise
δ from the outcome on the real S=1 anchors and reruns the frozen rule, with a
199-draw rotation.

| Planted rise | G (m²) | Dates positive | Rotation p | Frozen rule |
| ---: | ---: | ---: | ---: | --- |
| 0 m | −0.1768 | 1/4 | 0.615 | not passed |
| 1 m | +0.2983 | 4/4 | 0.105 | not passed |
| 2 m | +1.2274 | 4/4 | 0.005 | passed |
| 3 m | +2.6107 | 4/4 | 0.005 | passed |

So the design would detect an extra rise of about 2 m in 30 s **if every
labelled anchor rose by it**. It would probably miss an extra rise of 1 m.
The plant shifts every S=1 anchor by the same amount, which is easier to
detect than a variable response. Most labelled anchors come from callers
with an adult-sized median IPI (Q1), so the relevant plant is on the
caller-median-small anchors only (Q3 below), where 2 m is not detected.
Replaced: "So on these anchors the design would detect an extra rise of
about 2 m in 30 s" and "probably adult callers with misread IPIs"

### Checks added after an independent review (post hoc)

A reviewer raised five problems. The cue might mostly be ordinary adult
variation in IPI. The pooled leave-one-date-out gain cannot see effects that
differ from date to date. The near-surface floor could favour the null. Anchor
attrition was not reported. And the power check's placebo gate is passed
trivially. We wrote
[small_caller_rise_review.py](../../experiments/small_caller_rise_review.py)
after all of the results above. It imports the scorer unchanged. The earlier
output and the verdict are unchanged.

| Check | Result |
| --- | --- |
| R1 · Calf-range cue: a heard coda IPI of 0.8–2.0 ms, absolute | 42 S=1 anchors, 3 scored dates. Gain **−0.6268** (2/3 positive: +0.0326, +0.0102; 2015-03-02 −1.9233). Coefficient **+0.28 m**, meaning deeper, the wrong direction. It uses the same table IPIs, so it has the same misread problem as the frozen label |
| R2 · Within-date contrast: mean baseline residual for S=1 minus S=0, baseline fitted on the other dates | 2015-03-02 −0.34 m, 2015-03-19 +0.40 m, 2015-03-26 +0.57 m, 2016-04-12 −2.28 m. Within-date permutation p is 0.56–0.78 on every date. The anchors within a date are not independent, so this is only a guide |
| R3 · Depth floor 0.5 m instead of 2 m | 364 anchors, 67 S=1, gain −0.1604 (1/4), coefficient +0.05 m |
| R4 · Attrition | 2,310 heard codas on the 19 tags. 386 candidate anchors after the 30 s rule. 347 eligible. 39 dropped for depth outside 2–300 m, missing depth or pitch, or the end of the prh |
| R5 · Short-coda IPIs on 061b (signature 3.09 ms) | 170 codas, spread from 1.10 to 2.50 ms. 121 fall in the bins up to 2.00 ms (0.05 ms bins). Replaced reading: "So this is not one cluster just under the adult range", taken earlier to mean calf or juvenile range. The second review shows they come from adult-sized callers and sit where #748 finds this tag's table often too low (Q1) |

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides)
R1 is positive on one of three dates, not two. R3 is positive on three of
four, not one, with a coefficient of −0.035 m. In the check that deletes
each scored date, two of three dates gain without 19 March 2015, before
none. The planned forecast still loses .107 on average, so the result
stays: not supported.

R2 shows no date where the label clearly worked. With 5 to 34 labelled
anchors per date and p 0.56–0.78, it cannot rule one out either. On
2016-04-12 the residual contrast points the predicted way (−2.28 m), but only
relative to the S=0 anchors: both arms went deeper than forecast (Q8). Replaced:
"R2 answers the concern about effects that differ between dates … No date
shows a contrast that the pooled test could have missed." In the power check
(above), the placebo gate passes automatically because G_pre is negative and
was hard-coded at its observed value. Planting a rise does not change the
pre-trend outcome, but the gate still adds nothing there.

### Checks added after a second independent review (post hoc)

A second reviewer found that on 061b the label mostly picks up IPI values
inconsistent with the caller's other codas, so the title claimed a test of
small callers that was not run. We wrote
[small_caller_rise_posthoc.py](../../experiments/small_caller_rise_posthoc.py)
after all of the above. It imports the scorer unchanged and re-reads the same
S19A table for the annotators' caller label (`REC` × `Whale`, the local
roles also used in [T-105](../current/entry-phase.md)), `nClicks`, `ICI1`–`ICI3`, `TagOnTime`
and `Name`. Its output is saved in
[small-caller-rise-posthoc-output.md](../../experiments/small-caller-rise-posthoc-output.md).
A caller label is a role number local to one recording, not a verified
identity. A caller's median IPI uses valid IPIs only (0.8–4.5 ms, the scorer's
rule). The review's version also kept placeholder values such as 65535; where
it differs, its result is given as "all IPIs". A further review found that the
within-coda SD had also kept placeholder IPIs, that #748's band edges are
1.692 and 2.717 ms (not 1.69 and 2.72), and that some caller-median-small
callers are weak. The script now takes the SD over valid IPIs only, uses
#748's edges, adds the strict tier and Q8, and its output was regenerated.
The rows below give the new values, with the old ones as "Replaced".

| Check | Result |
| --- | --- |
| Q1 · Who sets the label on 061b | 170 short codas, IPI 1.10–2.49 ms: 67 at ≤1.692 ms and 103 at 1.692–2.717 ms, the two bands where #748 found this tag's table wrong with probability 0.375 and 0.429. Those rates predict 69 wrong (41%). 166 of 170 come from callers whose median IPI is 2.57–3.18 ms (21 callers in all). In 127, the same caller has a valid IPI above the threshold within 10 s (136 if IPIs above 4.5 ms count, as in the review). Median within-coda SD of valid IPIs 0.196 ms (short codas), 0.028 (other heard), 0.007 (wearer); 65 of the 170 short codas have SD ≤ 0.1 ms. Example: `REC` sw061b00, `Whale` 2 (median 2.73 ms) gives 2.58, 1.70\*, 2.86, 2.15\*, 2.26\*, 3.20 ms over 32 s (\* short). Replaced: 66 and 104 codas (edges 1.69 and 2.72 ms); SDs 0.393 and 0.030 ms (placeholders kept) |
| Q1 · All 19 tags | 308 short codas. 237 come from callers with an adult-sized median (250 with all IPIs), 166 of them on 061b. On 085a, 35 of 46 come from callers whose median is also short. 307 lie at or below 2.717 ms |
| Q2 · Caller-median small cue: a short coda whose caller's median IPI is also short | 14 of 64 S=1 anchors (085a 7, 103a 6, 091a 1; none on 061b or 078a). 2 scored dates, G −3.1677 (0/2): **INCONCLUSIVE** (fewer than three dates). All IPIs: 10 anchors, 1 scored date, INCONCLUSIVE. Several are weak. 3 anchors (085a 1089.4 s, 091a 7000.4 s, 103a 4386.6 s) rest on a caller whose only valid coda is the short one. 3 (103a, `REC` sw103a002_11740, `Whale` 2) rest on a caller whose 21 valid codas split into 11 at 1.39–2.13 ms and 10 at 2.92–3.51 ms, next to the wearer's 3.05 ms: the 061b pattern, with one coda tipping the median. The 4 anchors that valid-IPI medians add to the review's 10 (103a 4386.6 s and these 3) are the weakest. Replaced: "caller-confirmed" |
| Q2 · Also consistent pulses (that coda's valid-IPI SD ≤ 0.1 ms) | 10 anchors (085a 6, 103a 4), 2 scored dates, G −0.7140 (0/2): INCONCLUSIVE. All IPIs: 8 anchors, 1 scored date. Replaced: 8 anchors, G −0.1318 (all IPIs 6), from SDs that kept placeholders |
| Q2 · Strict tier: a short coda from a caller with ≥ 3 valid codas, ≥ 80% of them short | 6 anchors: 085a 4 (`REC` sw085a001_1109, `Whale` 4: all 30 valid codas short, median 2.325 ms) and 103a 2 (callers with 3 of 3 and 5 of 5 short). 1 scored date (2015-03-26, gain −1.9393): INCONCLUSIVE. These look most like real small callers, but their IPIs were not checked against audio |
| Q3 · Rise planted only on the caller-median-small anchors, frozen label kept, 199 rotations | 2 m: G +0.1652, 3/4, p 0.185, not passed. 5 m: +0.8872, 4/4, p 0.030, passed. 10 m: +2.6480, 2/4 (2015-03-02 −1.8652, 2015-03-19 −0.3677), p 0.005, not passed. All IPIs (10 anchors): 2 m +0.0316 (3/4, p 0.275), 5 m +0.3703 (4/4, p 0.090), 10 m +1.0049 (2/4, p 0.040); none passed. Strict tier (6 anchors): 2 m −0.0482 (3/4, p 0.420), 5 m +0.1622 (4/4, p 0.155), 10 m +0.5601 (4/4, p 0.045), so only 10 m passes. The 5 m pass on 14 anchors is optimistic: 8 of them fail the strict tier |
| Q4 · Tweak, a juvenile male ([S-T18](../../SOURCES.md#s-t18-tag-wearers), as used in [T-238](young-depth.md)), heard on Fork's tag | Matching codas across 078c and 078a on click count and ICI1–3 (within 2 ms) gives 9 pairs at a clock offset of −3599 s. Tweak's own codas at 721–726 s on 078c appear on 078a at 3188–3193 s as `Focal` 0, IPI 2.867–2.942 ms. Fork's threshold is 3.267 − 0.6 = 2.667 ms, so they are not labelled short. Of the 19 tags, only 133a's threshold (2.892 ms) would reach the lowest of them |
| Q5 · Wearers and callers of the scored dates | See "Four dates; the labelled anchors come from three wearers at most" under [Counts](#counts): Atwood, Fork twice and an unidentified whale, plus Tweak with S=0 anchors only; one caller gives 30 of 46 short codas on 2015-03-26 |
| Q6 · Heard codas that may be the wearer's own (IPI within 0.10 ms of the signature, the abstain band of [T-403](size-reply.md)) | 793 of 2,310 heard codas; 367 of them start within 5 s of a wearer coda. These set 56 anchors (49 S=0, 7 S=1). Without them: 291 anchors, gain −0.2335 (0/4). With the band alone: 123 anchors (114 S=0, 9 S=1); without them −0.2323 (0/4). Some will be other adults of the wearer's size. Example: 078a at 3262.7 s, `Focal` 0, IPI 3.258 ms against Fork's 3.267, between wearer codas at 3259.6 and 3263.1 s |
| Q7 · Census rule against the scorer's rule | The census used a strict "<" and no 0.8 ms floor; the scorer uses "≤" and 0.8–4.5 ms. The counts agree on all 19 tags. No heard IPI is below 0.8 ms. One 061b coda sits exactly on the threshold (2.4917 ms); the census counts it only through floating-point rounding |
| Q8 · Residuals by arm on the scored dates (R2 split; + = deeper than forecast) | 2016-04-12: S=1 +0.54 m, S=0 +2.82 m, so the S=1 anchors rose only relative to S=0. 2015-03-02 −0.28 / +0.06 m, 2015-03-19 −1.51 / −1.91 m, 2015-03-26 −1.51 / −2.08 m |

Q4 means the plan's gloss of the label as "calf or juvenile sized" does not
hold: a known juvenile heard by an adult female is not labelled. The threshold
is relative to the wearer, and Tweak's IPI is within 0.6 ms of Fork's. Q6
concerns mostly the S=0 arm (49 of its 56 anchors; 114 of 123 with the band
alone). Replaced: "Q6 concerns only the S=0 arm." It is a label problem of
the kind checked in
[#1179](https://github.com/DenisSergeevitch/whales2human/pull/1179).

## What this cannot show

- **Small callers.** This is the main limit. On 061b the label mostly marks
  IPI values inconsistent with the caller's other codas (Q1), and the
  caller-median-small and strict-tier anchors are too few to score (Q2). The
  plan glossed the label as "calf or juvenile sized" (plan, line 12). That is
  not supported: most labelled codas come from adult-sized callers, and a
  known juvenile heard by an adult wearer is not labelled (Q4). Replaced:
  "Caller size is inferred, not known. IPI on another whale's coda can be
  misread … (#748 estimates about 22% wrong on one S19A tag). A misread adult
  IPI would dilute the contrast." The 22% is #748's overall rate on 061b, the
  same tag as here. In the range of this label it is 38–43%, almost always
  too low. That predicts about 69 of the 170 short codas on 061b wrong (41%),
  so #748 alone does not show that misreads make most of the label. The
  caller pattern (Q1) suggests that most are misreads, but caller labels that
  mix two whales could give the same pattern. Replaced: "so misreads do not
  merely dilute the label: they make most of it." We did not check the IPIs
  against audio.
- **Reused recordings.** This owner and others have already used every date
  ([T-1174](heard-coda-surfacing.md), #876, #877 and the
  [recordings that count](../../experiments/README.md#which-recordings-count)).
  The 0.6 ms threshold and the 30 s horizon were chosen after a census of the
  cue alone, without looking at any movement. This is an exploratory negative
  result and cannot be confirmed here.
- **One dominant date and few wearers.** 2015-03-02 holds 34 of 64 S=1
  anchors and the largest negative gain. Deleting it leaves 0/3 positive
  dates. The labelled anchors on the four scored dates come from at most
  three wearers, Fork on two of the dates (Tweak adds only S=0 anchors), and
  one caller sets most short codas on 2015-03-26.
- **Shared situation.** Even a positive result could not have separated a
  response to the call from the wearer and the other whale simply being in
  the same place. The pre-trend placebo checks only whether the movement had
  already begun.
- **Coverage.** Only annotated heard codas define anchors. Time without
  annotation is not treated as silence. The heard pool also holds codas that
  may be the wearer's own (Q6). Most of the anchors they set (49 of 56) are
  in the S=0 arm.
- **Recount scope.** The same agent wrote the recount, in separate code. It
  reproduces the anchors, the primary gain, the date signs, the coefficient,
  the pre-trend placebo and the verdict. Its rotation p (0.595, 199 draws,
  another seed) is not the scorer's 0.569. It only falls on the same side of
  both thresholds. The recount reimplements the same prh handling: the
  release cuts, the median filter and the pitch-sign rule from
  `heard_coda_surfacing.py`. So it checks the code, not the input
  conventions. It does not recompute the sensitivities, the power check or
  the post hoc review checks.
- **Choices made after the census.** The census script was committed only
  with the results, although the plan quotes its output. The census printed
  counts at 0.3 and 0.6 ms, and 0.6 ms was chosen. Its rule (strict "<", no
  0.8 ms floor) differs from the scorer's, with the same counts (Q7). The
  0.8 ms IPI floor and the 10 s cue window were set without separate
  justification. Only cue counts were read, but these are still choices made
  on the same tags.
- **Order of commits.** The plan (`5cfcf7d4b`, 13:39:43) and the 285-line
  scorer (`c11e4e342`, 13:40:28) were committed 45 s apart. The order is
  right, but the record cannot show that the plan was written before the
  scorer was drafted.
- **Split.** The plan did not list dates by split. All 13 dates are reused,
  and the four scored dates follow from a count rule applied after the run.

## Related work

- [T-403](size-reply.md) (merged, [#403](https://github.com/DenisSergeevitch/whales2human/pull/403))
  is the closest. It used the same cue, a heard coda's S19A IPI relative to
  the wearer's, on the same tags, with a reply outcome (a wearer coda within
  3 s) and a larger-caller arm. It failed.
  [#748](https://github.com/DenisSergeevitch/whales2human/pull/748) ships
  `audio_ipi_bound_t403.py` for it and finds that on 2 March 2015 the size
  classes carry many table errors. Here the outcome is depth change and the
  arm of interest is the smaller caller.
- [#748](https://github.com/DenisSergeevitch/whales2human/pull/748) (merged;
  earlier listed here as open) audits table IPIs against audio on 061b. Its
  error rates in this label's range are the main reason the label does not
  measure caller size (Q1).
- [T-1136](../current/calf-path.md) (merged,
  [#1136](https://github.com/DenisSergeevitch/whales2human/pull/1136)) asks
  whether a heard fourth click reached the calf Jonah before she slowed her
  ascent on 2016-05-12.
  There the young whale is the wearer, with a known identity. Here Jonah's tag
  133b is excluded (no `Focal` labels); that date adds only 4 S=0 anchors
  from 133a.
- [T-1183](../current/juvenile-support.md) (merged,
  [#1183](https://github.com/DenisSergeevitch/whales2human/pull/1183))
  compares younger and adult callers using the S27G and S27K age labels,
  which do not depend on IPI. That is the kind of caller identity this test
  lacks.
- [T-238](young-depth.md) and [T-287](../current/young-tilt.md) (merged,
  [#238](https://github.com/DenisSergeevitch/whales2human/pull/238) and
  [#287](https://github.com/DenisSergeevitch/whales2human/pull/287)) use
  Tweak's and Jonah's depth and tilt on these S06 tags, with the young whale
  as the listener. Here the wearers are mostly adults and the young whale
  would be the caller.
- [#353](https://github.com/DenisSergeevitch/whales2human/pull/353) (open)
  predicted that an adult would stay at its depth after closely spaced pulses.
  It used ten alerts on published depth plots from one other date, and the
  prediction failed. Here the cue is a heard coda's IPI relative to the
  wearer's, taken from S19A, with S06 depth on 19 tags, a rotation null and a
  pre-trend placebo.
- [#289](https://github.com/DenisSergeevitch/whales2human/pull/289) (open)
  tested the reverse direction: adult-like clicks and a calf's ascent.
- [T-429](../current/heard-call.md) (merged,
  [#429](https://github.com/DenisSergeevitch/whales2human/pull/429); earlier
  listed here as open) asks whether the wearer's movement reveals any heard
  companion call, and finds movement before the call as clear as after.
  [#1163](https://github.com/DenisSergeevitch/whales2human/pull/1163) (open)
  covers calf roll after a buzz.
- [T-1174](heard-coda-surfacing.md) and
  [T-514](../current/surface-chorus.md) compared a heard coda with no heard
  coda. Here both arms contain a heard coda.

Data: [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
provides the `Focal` labels, times, IPIs and caller labels, built on
[Sharma et al., CETI and DSWP, S01](../../SOURCES.md#s01-dominica-dialogues).
[Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture) provides depth
and pitch. [Tønnesen et al., S-T18](../../SOURCES.md#s-t18-tag-wearers)
lists Tweak as a juvenile (cited only).
