# Does knowing the first gap help on different wearers?

T-945 · [#945](https://github.com/DenisSergeevitch/whales2human/pull/945)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan before scoring](https://github.com/weals-theater/whales2human/commit/b37f86a237a305edd060b3360ab64f6b39dc8301)
· [Replay](../../experiments/README.md#holding-out-wearers)
· [Separate fit](../../experiments/wearer_transfer_check.py)

**Retire the broad prediction that identifying the first gap reliably
improves this forecast on other wearers.** On 46 windows from other
tags, training without the scored wearers or dates gave an error of
.091829 with the true first gap. Averaging the predictions with each
of the three gaps labeled first gave .091601. The difference is
small and uncertain. A restricted comparison reverses the ranking.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
the word "retire" hangs on a few faulty rows. With [every click listed
once](../../experiments/s19a-rows/README.md) the first gap beats all
four controls on both full panels, the average order by .001323 on the
46 other windows (.000154 with the joined codas cut apart too). By the
frozen rule the prediction would be open, still far from the 1% over
each control that it needs to advance. But this forecast also reads
the drifting posture. With [that put
right](../../experiments/posture-audit/README.md) as well the first
gap loses to the average order on all three tables, by .0016 to .0022.
On the better records it stays retired.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#2118](https://github.com/DenisSergeevitch/whales2human/pull/2118)):* on
the published rows the word also hangs on [which sensor was
wrong](../../experiments/compass-audit/README.md#five-verdicts-hang-on-the-sensor)
on 106b and 114b. If it was the accelerometer, the first gap beats all
four controls, the average order by .000434, and is open by the rule. If
it was the magnetometer, it loses to the average order by .002614 and to
the whale's own history by .000757, and is retired. The audit thinks the
accelerometer more likely. With the drifting posture put right it is
retired, as the note above says.

## Why check both identity and order?

[#916](https://github.com/DenisSergeevitch/whales2human/pull/916) found a
1.25% gain for the first-gap ratio. [#921](https://github.com/DenisSergeevitch/whales2human/pull/921)
strengthened movement history and [#936](https://github.com/DenisSergeevitch/whales2human/pull/936)
controlled for the unordered gaps and span, with a mixed result on
two dates left out earlier. Those comparisons reused wearers across
dates. The average of three separately trained models in #936 also
depends on fitting three different slopes. Here we use one fitted
model. Its order control is exactly the prediction at the mean of
the three **log** gaps. Thus the difference between the two forecasts
is the fitted first-gap coefficient times the deviation from that
mean. This changes position information alone within that model.

Take the same [S19A](../../SOURCES.md#s19a-retagged-deployment) role
assignments and [S06](../../SOURCES.md#s06-depth-and-posture) windows.
P is the latest eligible marked wearer opening in the same recording
within 60 s. Its fourth mark must precede the onset of A, a coda
marked as the other local role. Require unique onsets, four marks,
three initial gaps ≥10 ms and no competing wearer credit for P at
the same count with every gap differing by less than 2 ms. No
marked wearer onset from one second before A to A's fourth mark.
At that mark predict the largest Euclidean displacement from the
first subsequent acceleration vector divided by the sum of step
lengths, zero for zero path. Use 61 samples starting on the next
native tick, then every 0.1 s for six seconds. Use the nearest native
sample, ties later, on the one 12.5 Hz tag 134a. Elsewhere 10 Hz.
Keep cutoffs at least 6.1 s apart per tag.

History uses logged time between starts, both log opening spans,
log first gap of P, sorted log gaps of A, squared log span of A and
the prior six seconds of pressure, angles and acceleration as in #936.
Add the log first gap of A, expecting a positive slope. The available
P interval also makes the log ratio a linear combination. The claim
concerns position in the #936 model. Also compare a training median
and averaging losses when substituting every other same-tag first
gap. In the retrospective check, keep the acoustic inputs, shift
the target to the six seconds ending at the cutoff tick, and take
sensor history from the preceding six seconds, sharing one endpoint.
That outcome may include A and is unavailable as a prospective test
of the effect of A.

## Selection and forecasts

The 12 original tags had 216 candidate openings, with 15 excluded
for coverage and 64 for spacing. Of 67 on eight alternate tags, 20
failed spacing and one was a singleton. Of 14 in May 2016, two
failed spacing. On 133b none of 157 marks qualified as a paired
opening. The [S01](../../SOURCES.md#s01-dominica-dialogues) dialogue
clock check repeats #936. Keep S19A times, including on 133a.
Require two retained windows per tag for testing. Five of six
alternate dates also occur on original tags. The panels share
animals and recordings. Never pool them as independent observations.

Train only on original tags. First exclude the test date. Then
exclude all wearer IDs occurring on the scored panel and date,
based on P. This removes additional original training rows in
four original folds, one alternate fold and one May fold. The
31 March alternate fit loses 39 more of 115 training windows.
An unidentified caller might still recur. Ridge 10 on training
SD units, free intercept, unclipped forecasts. Average absolute
error by date, giving every held date the same weight.

| Panel | Windows / dates / P / IDs | Date only, history | Date only, first | Date + ID, history | Date + ID, first | Average order | Median | Substitution |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Original | 137 / 9 / 106 / 7 | .141765 | .140880 | .150637 | .150421 | .151084 | .166790 | .160006 |
| Alternate | 46 / 6 / 40 / 6 | .092319 | .090852 | .093503 | .091829 | .091601 | .135137 | .106508 |
| May | 12 / 2 / 8 / 2 | .161745 | .160189 | .160813 | .159200 | .161709 | .134602 | .162552 |
| Original, first per P | 106 / 9 / 106 / 7 | .161097 | .159545 | .166594 | .165735 | .165878 | .175139 | .170185 |
| Alternate, first per P | 40 / 6 / 40 / 6 | .097323 | .093399 | .098470 | .094397 | .096102 | .137302 | .114117 |
| May, first per P | 8 / 2 / 8 / 2 | .160884 | .159576 | .160513 | .159195 | .158463 | .153032 | .160617 |

Only the first two full panels have ≥30 windows and ≥5 dates. Mean
standardized slopes for the future were +.054169 and +.060524.
The gain over history for the preceding window was +.000049 and
+.000052 respectively, below both future gains. The training median
beat the first-gap forecast on both May dates.

### By date after both exclusions

| Panel | Date | Test | Train before → after ID veto | History | First | Average order |
|---|---|---:|---|---:|---:|---:|
| Original | 2014-04-16 | 4 | 133 → 133 | 0.168953 | 0.177075 | 0.169547 |
| Original | 2014-04-29 | 7 | 130 → 130 | 0.148462 | 0.148807 | 0.150116 |
| Original | 2015-03-02 | 39 | 98 → 98 | 0.145759 | 0.142990 | 0.141982 |
| Original | 2015-03-19 | 11 | 126 → 98 | 0.161589 | 0.160598 | 0.162846 |
| Original | 2015-03-26 | 28 | 109 → 98 | 0.186192 | 0.181045 | 0.183406 |
| Original | 2015-03-31 | 22 | 115 → 115 | 0.159957 | 0.161341 | 0.164515 |
| Original | 2015-04-01 | 11 | 126 → 115 | 0.153150 | 0.147185 | 0.153345 |
| Original | 2015-04-07 | 11 | 126 → 115 | 0.126984 | 0.131909 | 0.130198 |
| Original | 2015-04-10 | 4 | 133 → 133 | 0.104688 | 0.102839 | 0.103805 |
| Alternate | 2014-04-16 | 5 | 133 → 133 | 0.060835 | 0.048553 | 0.049802 |
| Alternate | 2014-04-24 | 6 | 137 → 137 | 0.031536 | 0.032309 | 0.043301 |
| Alternate | 2015-03-19 | 2 | 126 → 126 | 0.094407 | 0.100957 | 0.087808 |
| Alternate | 2015-03-31 | 12 | 115 → 76 | 0.138726 | 0.132805 | 0.134800 |
| Alternate | 2015-04-01 | 12 | 126 → 126 | 0.119956 | 0.121056 | 0.116811 |
| Alternate | 2015-04-10 | 9 | 133 → 133 | 0.115559 | 0.115293 | 0.117082 |
| Omitted | 2016-05-12 | 5 | 137 → 137 | 0.110742 | 0.106410 | 0.112299 |
| Omitted | 2016-05-13 | 7 | 137 → 133 | 0.210884 | 0.211990 | 0.211119 |

On 1 April 2015 the alternate wearer reached .554108 on S19A lines
2785 and 2787 (header included). The first-gap forecast gave .666011,
history .641649 and average order .614518. On 19 March the alternate
test had only two windows, yet that date gets the same weight as
31 March with twelve. This matters when the mean advantage is tiny.

| Panel and reference | Dates first won | Gain | 95% range | Omission range |
|---|---:|---:|---|---|
| Original history | 5/9 | +.000216 | −.002722 to +.002834 | −.000503 to +.001258 |
| Original average order | 6/9 | +.000663 | −.001892 to +.002864 | −.000024 to +.001687 |
| Alternate history | 3/6 | +.001674 | −.002634 to +.006870 | −.000447 to +.003319 |
| Alternate average order | 4/6 | −.000228 | −.006297 to +.005295 | −.002472 to +.002356 |
| Alternate average order, first per P | 4/6 | +.001705 | −.000561 to +.003909 | +.001034 to +.002459 |

Positive gain favors the observed first gap. Drop one held date or
draw 9,999 bootstrap samples of fixed date scores, seed 43916.
With few dates, overlapping training sets, repeated animals and
prior selection, these are descriptive ranges. Missing one control
on a supported full panel meets the recorded failure rule even
though four of six dates favor the cue. This is insufficient to
claim the order-free predictor is generally better.

## Can WhaleLM supply an independent set?

After scoring, we audited a public workbook with the same number
of codas as [WhaleLM, Appendix B.3](../../SOURCES.md#s945w-whalelm).
That report describes 3,948 codas from the Dominica Sperm Whale
Project and a deployment set of 41 tags on 25 individuals. It
cites Sharma et al. [Dataset 2](https://www.nature.com/articles/s41467-024-47221-8)
also reports 3,948. The [earlier preprint](https://doi.org/10.1101/2024.10.31.621071)
anticipated data and code release upon publication. We could not
locate a public WhaleLM release with synchronized raw motion, call
times and role labels. A matching size cannot establish version
identity or an independent deployment.

The [S81A AllCodas workbook](../../SOURCES.md#s81a-april-annotations)
has 3,948 unique IDs, 4931 through 8878 without holes, across 23
tags. All 3,933 S19A IDs match an S81A entry on tag, recording and
click count. Start times differ by at most 4 × 10⁻¹² seconds in the
files. The 15 additional IDs have one click in nine cases and two
in six, with matching counts in the S01 DominicaCodas table. Thus
all 3,877 S81A entries with four or more clicks were already covered
by S19A IDs. The separate S01 dialogues CSV has 3,840 records and
22 REC prefixes. We did not equate these three catalogues with
WhaleLM. This audit compares coverage, without using S81A roles
or changing the scored sample. Short events could still matter
as vetoes if their source were resolved.

## Limits and checks

An independent feature and split implementation with an explicit
intercept and raw-unit QR verified 68 date rows on shared windows.
Its first run overwrote the before/after flag with a history vector.
After correcting the checker, the largest discrepancy was below
9 × 10⁻¹⁶. The primary predictions were unchanged.

The result concerns sensor change and annotation timing. A moving
tag, common activity and uncertain clock alignment remain plausible.
It cannot establish reception, intent, or movement through water.
A decisive follow-up would use synchronized new encounters and
independently localized callers, with held-out wearers, an
order-preserving comparison and no reuse of earlier wearer calls.
