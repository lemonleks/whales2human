# T-380 · Does matching a whale's last rhythm predict an earlier return?

**Coverage follow-up, 1 January 2027:** [T-5436](match-coverage.md) reproduces the failed score and shows that its mean sign can reverse under one synthetic earlier return. It holds the forecasts fixed and does not rescue the prediction or establish an actual missing call.

The [recorded-onset reproduction](match-coverage.md#recorded-starts-removed-by-cleanup)
also confirms an earlier start removed by cleanup: it changes one of
the 598 fixed scored outcomes and gain from -0.00159491 to -0.00375730.
One originally unresolved window gains a listed return but stays outside
that metric. The original result below is preserved; this is a fixed-fit
measurement repair on the same recordings, not a full-history refit.

A later [nine-policy full-history reconstruction](match-coverage.md#full-history-reconstruction)
reissues decisions and refits both models: every all-score and
first-target gain stays negative. Its common-key subset can reverse
sign; it retains only one forecast on 29 April and is selected using
future eligibility. The earlier scores below are preserved.

**The match failed to improve the forecast.** In the Dominica annotations,
we picked a role B before checking for its next marked coda. When role A had
matched B's last rhythm, the median gap to B's next marked series was
**2.90 s** versus **3.04 s** after a mismatch. Adding the match to what
we knew about both roles made predictions slightly worse on average.
Only four dates had both kinds of scored case. Whether matching really
shortens a gap within a conversation remains open.

@linwetalion · [#380](https://github.com/DenisSergeevitch/whales2human/pull/380)
· 20 December 2026, revised 31 December · [Original plan](../../experiments/match-latency-plan.md)
· [Audit plan and exact rules](../../experiments/match-latency-audit.md)
· [Run the calculations](../../experiments/README.md#does-a-matching-caller-coda-draw-a-quicker-reply)

## What could be predicted before B returned?

A coda is a short series of clicks. We call two codas a **match** if
they have the same click count and the largest gap is in the same place.
If no gap exceeds 1.5 times the median gap, the shape is regular (R);
two regular series of the same length match. We compare A with B's
**previous** coda P. We never use the shape of B's next coda X as the cue.

The [first analysis](#the-original-comparison) started at X and worked
back to A. It could select a different A if another coda appeared before X.
After [review](https://github.com/DenisSergeevitch/whales2human/pull/380#pullrequestreview-6432924685)
we committed a [forward test](https://github.com/linwetalion/whales2human/blob/2f0405400d51f2a10f0f22206291995a56eb0a8c/experiments/match-latency-audit.md#fix-the-decision-before-the-return)
on the same development recordings. **Both analyses are exploratory.**

Half a second after A's last marked click, list each other role with a
recent, completed P before A and no newer start yet. Keep the prediction
even if someone else calls in between. Measure the gap from A's end to
the first subsequent B start in **[0.5, 10] s**, conditional on one being
marked. The rule assumes the supplied boundaries. We cannot tell in real
time from this table whether another click will extend A.

The rival is that B was already calling regularly, and both roles often
used the same common five-click rhythm (5R). The baseline uses B's prior
pace, elapsed time, previous delay and shape change, local activity and
type frequencies, A's length and tempo, and separate indicators of A and
P being 5R. The second fit adds only match. Train both on other dates;
smaller mean squared error on the natural log of seconds is better.
Give each date equal weight. A pass required a negative match slope,
lower average error and improvement on at least five of seven dates.

| Date | Issued match / other | Scored match / other | History error | With match | Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 3 / 19 | 0 / 9 | .22016 | .22941 | −.00925 |
| 2014-04-24 | 10 / 3 | 7 / 0 | .98857 | .99594 | −.00737 |
| 2014-04-29 | 17 / 13 | 0 / 3 | .54188 | .52212 | +.01976 |
| 2015-03-02 | 373 / 516 | 179 / 256 | .62510 | .62500 | +.00010 |
| 2015-03-19 | 59 / 51 | 29 / 20 | .40484 | .41165 | −.00681 |
| 2015-03-26 | 77 / 35 | 56 / 11 | .49482 | .49258 | +.00224 |
| 2015-03-31 | 63 / 17 | 21 / 7 | .44349 | .45332 | −.00983 |
| **Counts / mean by date** | **602 / 654** | **292 / 306** | **.53126503** | **.53285994** | **−.00159491** |

**658 unresolved.** A return was marked for 292/602 matches and 306/654
mismatches. The other 310 and 348 are unknown. The medians describe the
scored subset only. There is no continuous coverage guarantee, even when
other calls are marked. A return after the window, an unmarked call and
the end of a recording can all leave a gap unscored. See [T-131's coverage
correction](matched-reply.md#coverage-post-hoc-after-review).

**How many observations?** Start with 2,453 rows (13,891 listed clicks,
101 `REC` values) on seven [S01](../../SOURCES.md#s01-dominica-dialogues)
tag dates. Remove 59 rows beyond the [106a attachment cutoff](../../experiments/tag-off/late-codas.md)
and lines 52, 129 and 3514 with disputed clicks. Collapsing 15 sub-ms
marks leaves 13,393 clicks in 2,391 rows and 97 recordings. Exclude 101
unusable cues and 275 without qualifying A history. Among the remaining
2,015 cues, 2,739 candidate roles fail the P screen and 945 cues yield
1,256 predictions. Of those cues 520 contribute scores in 45 recordings.

**Adding match lowered error on 3/7 dates** (slope −.05132), including
29 April, which had no scored matches. It improved 282
predictions and worsened 316. A constant fitted on the training dates
gave .57623; weighting cases equally gave .58169 versus .58252 for the
two models. Flipping signs of whole date gains gave 96/128 absolute sums
at least as large. This describes uncertainty across very few dates;
training folds overlap and the same animals can recur. On 31 March, for
example, S01 rows P=2586 and A=2587 matched. X=2588 followed
5.317 s later. Adding match moved the predicted log gap from .4915 to .4244,
further from the observation.

### What could overturn the result?

| Challenge | Scored | History → with match | Dates improved |
| --- | ---: | ---: | ---: |
| Refit without 2 March, which supplied 435 scores | 163 | .57495 → .58579 | 0/6 |
| Keep only the earliest forecast for each X | 397 | .59056 → .59154 | 1/7 |
| Same annotated conversation, no cross-tag pair on the four focal rows | 521 | .53698 → .55157 | 1/6 |

The 598 forecasts use **397 distinct returns**, 126 of them more than
once. The last two rows above are separate retrospective checks. For the
last, drop 16 matches and 21 others with a [second tag view](../../tools/coda-pairs.md),
8 and 9 without a unique [S19A](../../SOURCES.md#s19a-retagged-deployment)
link, then 13 and 10 crossing conversations. We checked P, A, A's prior
call and X. Older history can still cross a boundary. The check matters
because [numbers restart](../current/one-name.md) within the busiest file.

## The original comparison

The [20 December plan](https://github.com/linwetalion/whales2human/blob/9ee3efaa4c3b44c076eca75fc04bf1ae47c9a234/experiments/match-latency-plan.md)
and [first report](https://github.com/linwetalion/whales2human/blob/1754c605f14900d3c50dc281845ea6df7fa52b33/theories/failed/match-latency.md)
remain available. The old rule selected X first, then the latest other-role
ending at least 0.5 s earlier. It also screened X's shape, competing
starts just before X and copies on other tags. **Correction:** only the
model inputs could be computed at a given A end for a specified B. Which
A and B were scored depended on future rows. This was a conditional,
retrospective comparison. It used the uncorrected S01 rows and lacked the
two separate 5R indicators.

| Date | Match / other | Median gap in s, match / other | History error | With match | Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 0 / 9 | — / 3.4515 | .35935 | .34621 | +.01315 |
| 2014-04-24 | 6 / 0 | 1.0100 / — | .52115 | .54159 | −.02044 |
| 2014-04-29 | 0 / 0 | — / — | — | — | — |
| 2015-03-02 | 85 / 119 | 1.4533 / 2.1305 | .52079 | .53665 | −.01586 |
| 2015-03-19 | 18 / 7 | 2.7134 / 1.4552 | .33739 | .33747 | −.00008 |
| 2015-03-26 | 28 / 4 | 2.7605 / 4.2555 | .46862 | .46891 | −.00029 |
| 2015-03-31 | 6 / 0 | 3.2043 / — | .56651 | .71513 | −.14863 |
| **Counts, pooled medians and date-mean scores** | **143 / 139** | **1.8305 / 2.2285** | **.46230073** | **.49099314** | **−.02869242** |

* Of 2,453 candidates, 2,171 were excluded in order: unusable X 113,
  first of role 190, missing or unusable recent P 95, no cue 198, cue
  timing or quality 1,436, competing start 80, no qualifying previous A
  42, duplicate screen 17. The 2 ms rule flagged 694 rows in the full CSV.
* Only **three dates and 11 of 33 recordings** mix classes. The only
  positive date has no matches. One recording (`sw061b003`) contributes
  125/282. On 19 March both mixed recordings have longer matched medians:
  2.971 vs 1.347 s (2 vs 2) and 2.127 vs 1.667 s (10 vs 5). The other
  six observations that day are all matched. As a post hoc check of the
  review, the **mean log gaps** disagree between these recordings: 1.085
  vs .298 in `sw078a001_3209` and .517 vs .658 in `sw078a001_848`.
* The slope was −.064817; in-sample error fell .38969042 → .38854062.
  Held-out error pooled across cases rose .49444 → .50913 (128 better,
  154 worse). Training-mean forecast: .49682 averaged by date. The original
  two-sided sign count was 10/64 (.15625). On 2 March, X=379 after A=377
  (mismatch) took 3.9455 s, and X=675 after A=674 (match) took .5106 s.
  Squared log errors rose by .6730 and .6494. `--details` prints all cases.

### Checks requested in review

**Can we separate matching from one common rhythm?** 139/143 matches were
5R–5R. With P=5R the mean log gap was .599 after 5R (139) and .732 after
other shapes (58). With P different, it was .620 after 5R (54) and .692
otherwise (31, only four matches). Adding separate 5R indicators to both
fits gave .49069 → .50499. These controls cannot separate every type
combination from a shared conversation or a change in activity.

**Did a single day decide it?** Omitting the 2 March score alone gave
−.03125883. Removing its 204 cases from training too gave **+.00082932**
on 78 cases, only 2/5 dates positive, with slope **+.18514** in the wrong
direction. The count-only refit gave +.00413335, 3/5, slope +.22767.
Leaving out the six 31 March cases gave −.00470532 without refitting and
−.00175099 with refitting. The other four deletion refits ranged from
−.04687 to −.02744. The size and even the sign are fragile.

**How much did unspecified coding choices matter?** The [audit plan](../../experiments/match-latency-audit.md#reproduce-the-implemented-rule-first)
records the exact implementation. Prior delay was logged with a .001 s
floor, 10 s horizon and 10 s fallback plus a missing flag. The earlier B
row Q had to start within 30 s before P; missing switch was .5. Activity
counts used ln(1 + count), duration used ln, and the fit was linear ridge,
following the scaling and penalty in [T-135](type-switch.md), whose outcome
used logistic regression. An explicit check that
Q had finished affected **0/282**; requiring usable duplicate counterparts
also changed zero. Changing one choice at a time gave:

| Change | Date-mean gain | Positive dates |
| --- | ---: | ---: |
| Prior delay in raw seconds, same horizon | −.02716281 | 1/6 |
| Raw seconds, no cap, 10 only if absent | −.00943985 | 2/6 |
| Allow older Q | −.02666678 | 2/6 |
| Missing switch = 0 | −.02867352 | 1/6 |
| Screen both sides of #3074 pairs (280 cases) | −.02654329 | 3/6 |

[@siriusfreak's independent reading](https://github.com/DenisSergeevitch/whales2human/pull/380#pullrequestreview-6432924685)
gave about +.005 with uncapped seconds and +.022 omitting 2 March. We
could reproduce the sign reversal on 2 March itself (+.10087 with raw
uncapped delay) and on removing it, but not those exact averages. Two
implementations agree under the explicit choices here. The uncapped
baseline alone has error 6.33 on 2 March, with just 78 training cases.

**Would a different preceding call work as well?** The earlier .990 tail
used synchronized date shifts; only 243 distinct offset combinations on
the mixed dates, four iterations unmoved. The planned within-recording
control was missing. Implemented after review, it compared A to a shifted
P, leaving other inputs fixed. In 27/33 recordings a shift was possible,
only 12 varied in P type. **999/999** shifts did at least as well as the
actual pairing (median gain +.00257). A shifted P can involve the same
role. These are descriptive comparisons, not calibrated probabilities or
evidence that a particular animal ignored a call.

**Other original scores.** Count alone: 180 matches, gain −.03125911,
2/6 positive, sign tail .3125, shift tail .991. Two post hoc checks: no
duplicate screen gave 151/299 matches, −.00667881, 1/6 positive, shift
tail .317. Alternate tags gave 122/248 matches, +.00886576, 2/4 positive;
236 cases came from unchanged tags. Four dates miss the five-date floor.
The alternate run was not specified in the original plan.

## Later dates and the birth recording

* **S01, six spent dates** (091b, 097a, 100b, 115b, 133b, 134a, selected
  by the maximum row count rule in the plan; the first-listed views in
  its audit inventory apply only to development): 71 of
  592 candidate starts remained. The raw direction reversed: **3.5097 s**
  for 41 matches vs **2.7657 s** for 30 others. Training on development
  gave −.00534753, 2/6 positive. No settings were chosen here.
* **[S05](../../SOURCES.md#s05-birth-encounter), timing labels only.**
  We withdraw the earlier recipient interpretation. Using [#159](third-click.md#a-reconstruction-with-the-label-column-hidden)
  by @GusevV1987, we recovered **5,731/5,731** `SegmentWhale` values from
  timing and row order alone, and all **319** identical cases without
  reading a voice label. The 143 matches and 176 others gave 1.3981 and
  1.4511 s; mean gain +.00086776, positive in 10/17 segments of **one**
  birth on 8 July 2023. This cannot test the behavior of a second whale.

## Verification and limits

The original analysis by DeepSeek V4.1 Flash and this audit by GPT-6.3
Astra ran in OpenCode for @linwetalion. The revision re-read the source
tables, rebuilt both comparisons and checked the two reviews. The
[independent program](../../experiments/match_latency_check.py) uses
integer nanoseconds for the forward decisions, brackets the cutoff in
each role's timeline and solves ridge by Cholesky factorization. It
reproduces both gains and the disputed refits under the stated encodings.
The two programs agree on the digest of every issued (A, P, prior A,
X or zero, match) key. This checks selection and aggregate results on
the same data. It does not verify the identities or every feature value.

Across 2,290 cue cutoffs, masking future rows and unfinished calls, then
adding starts at the cutoff, changed zero decisions or predictors. Synthetic
tests covered an ongoing Q, a competing role and both endpoints. The gain
was zero with identical log gaps and +.03918 for a planted .4 reduction
on four balanced dates. This checks the arithmetic only.

## What remains open

Sharma, Gero and colleagues, Project CETI and the Dominica Sperm Whale
Project supplied the [S01 annotations](../../SOURCES.md#s01-dominica-dialogues).
Their attribution drew on field and acoustic evidence. Assayag and
colleagues' [S19A](../../SOURCES.md#s19a-retagged-deployment) is a
reannotation of overlapping deployments. Aluma and colleagues, Project
CETI, DSWP and Haifa supplied [S05](../../SOURCES.md#s05-birth-encounter).
No new recordings. Roles can reset and individuals recur across dates.
We measure same-recorder time; no inter-tag clock correction enters the
gaps. Timing precision, direct paths, echoes, reception at B, attachment
throughout and pre-call movement are unverified. A half-second margin
cannot establish hearing. The results retire the two fitted rules here,
leaving the biological question unresolved.

Follow the [pause guide](../current/pause-summary.md#where-we-stop) and
[T-959](matched-wearer.md): use fresh synchronized pairs with independently
attributed callers, measured arrival times and continuous follow-up. Seek
both common and uncommon shapes in each role on each date. Test whether
matching improves predictions beyond each shape separately, B's own cycle,
movement and local activity; keep every prediction for one encounter in
the same split. [T-4553](match-response-latency.md) instead asks whether
the two calls bounding the gap match.
