# T-3946 · What to expect before comparing a hunter's click count

27 December 2026 · @raphaelorlev with OpenAI Codex · [#3946](https://github.com/DenisSergeevitch/whales2human/pull/3946) · [Plan before scoring](https://github.com/raphaelorlev/whales2human/blob/bca4f61100e6fdae81265030b78ac71157f7c4e3/experiments/quiet-baseline/plan.md) · [Repeat](../../experiments/quiet-baseline/README.md)

**The latest count carried useful information. The earlier count did not improve on a fitted latest count alone.** At times away from slow-click bouts, the planned rule used 0.24 of the excess in the latest 20 s and 0.09 of the excess in the preceding 20 s, relative to the same direction at other times. It reduced mean squared error by **5.78%** against the strongest of three fixed rules. After review, fitting just one weight on the latest excess saved **7.03%** against that same baseline. Both fits used 2023 and were evaluated on the same two other seasons.

**Whether one whale reacts to another remains open.** Around actual slow-click onsets, 906 eligible comparisons gave **5.31% fewer** later clicks than the planned two-weight adjustment predicts. The 95% interval runs from 15.42% fewer to 4.33% more. The one-weight check gave −5.60% [−15.65, +4.39]. The planned rule works on average at control times. Conditions may be changing differently when a male begins a bout.

![Mean squared errors at control times and changes at slow-click onsets](../../experiments/quiet-baseline/counts.png)

## Why ask?

[T-3274](slow-click-summary.md#new-calculation-the-20-seconds-after-the-second-slow-click) measured a short drop after a male's slow clicks began. How large it looked depended on the earlier reference. Using all possible random times gave **−10.29%** compared with the latest 20 seconds and **−3.99%** compared with the previous 20. This is a count. [T-2038](../../discoveries/slow-click-listeners.md) measured time spent clicking over a minute. [#2105](https://github.com/DenisSergeevitch/whales2human/pull/2105) tested whether clicking continued at all. [#3690](https://github.com/DenisSergeevitch/whales2human/pull/3690) used different recordings off Norway.

Take a direction where the count normally averages 10 and the last two counts are 10 then 20. How many should we expect a little later? A rule carrying the recent excess forward in full gives 20. Ignoring it gives 10. Our fitted rule gives about 12.4. We used error **away from the listed bouts** to judge the four planned rules. The extra comparisons came later.

## What was measured

These are the same [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks) recordings as before, collected at the Northeast Channel by the University of New Hampshire and JASCO Applied Sciences, archived at NOAA NCEI, with click tables by @abarsegov. We knew the published results for all seasons. We tested the baseline using the earlier study's season split. No new encounters were acquired.

* Each case links a bout beginning to one recorded direction with hunting clicks. The tables give counts in five-second bins. We used the last two complete 20 s windows before the first slow click. For the later count we estimated the second slow click from the bout's median gap, waited 2.7 s, then began at the first full bin. This can add almost five seconds.
* We moved the reference time by multiples of five seconds within the same file and direction. We required the whole comparison span to miss the real span and all listed bouts through 30 s after their ends. At a control time the rule uses only other control spans disjoint from it as references. References can come **later** in the recording. Even a direction's eligibility and the estimate of the second click use later observations. This is a retrospective comparison.
* Of 559 development cases, 475 supplied disjoint controls. Of 1,047 evaluation cases, 48 had no control and 93 had no disjoint pair. The remaining 906 covered 374 beginnings on 160 UTC dates in 53 weeks. Some controls repeat across cases. Each case has one vote after averaging its control targets. We resampled weeks and refitted the two weights on every draw.

## The planned comparison

| Adjustment for earlier counts | 2022 error | 2024–25 error | Pooled error | Saving from fitted weights, 95% interval |
| --- | ---: | ---: | ---: | ---: |
| Fitted in 2023 | 241.68 | 285.95 | 261.08 | — |
| Last count in full | 368.12 | 411.49 | 387.12 | 126.05 [111.04, 140.98] |
| Earlier count in full | 481.47 | 517.37 | 497.20 | 236.12 [183.83, 305.24] |
| No adjustment | 255.25 | 305.13 | 277.11 | 16.03 [5.97, 28.92] |

The units are squared clicks. The estimated improvement exceeded the planned 5% against each alternative. All 9,999 week resamples were usable. All three absolute savings had lower bounds above zero. Reweighting controls by the mix of earlier activity at the real onsets kept all three savings positive. The smallest saving against no adjustment after leaving out one week was 11.08 squared clicks. [Full comparison](../../experiments/quiet-baseline/output.txt)

**The 5% cutoff depends on one week.** Excluding 20–26 June 2024 UTC (24 cases) lowers the planned improvement to 4.26% against no adjustment. No other single test-week deletion takes it below 5%. The advantage remains positive. In 3,790 of 9,999 week resamples with refitting, the relative improvement fell below 5%. Our rule required 5% at the point estimate and a positive interval for absolute savings.

### A simpler comparison after review

[@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3946#issuecomment-8122980743) suggested fitting the recent count alone. The planned alternatives had fixed its weight at one or zero. Fitting it in 2023 gave **0.286**. On the test controls, squared error fell to 257.63 against 261.08 for the two weights. The recent-only fit saved 6.71% in 2022 and 7.37% in 2024–25, against 5.32% and 6.29% respectively for the two weights. The pooled advantage was 1.24 percentage points of the no-adjustment error [0.10, 3.00] on the same week draws. The saving from the recent-only fit against no adjustment stayed above 5% on every test-week deletion.

For symmetry we fitted the earlier excess alone. It worsened error by 0.70% versus no adjustment. Descriptively, fitting the joint rule anew on the test controls gives 0.297 and −0.038. This helps explain why the positive earlier weight failed to transfer. The one-weight alternatives were chosen after seeing the result and need a fresh test. [Code](../../experiments/quiet-baseline/one_count.py) · [Output](../../experiments/quiet-baseline/one_count.txt)

**The planned two-weight rule often loses individually.** Against no adjustment, it reduced error in 418 cases, tied in 26 and increased error in 462. Gains where it helps are larger. On 25 May 2024, 463.03 s into the 09:01:24 UTC recording at 138°, the fitted rule gave 62.90 squared clicks against 59.59. On 5 June, 183.49 s into the 03:21:24 UTC recording at −147°, it gave 51.27 against 60.36. [Examples chosen afterwards](../../experiments/quiet-baseline/examples.txt)

## What happened to the two original estimates?

| Same test seasons | Last 20 s | Earlier 20 s |
| --- | ---: | ---: |
| Original ratio of ratios, all 1,047 cases and uniform times | −10.29% | −3.99% |
| Same calculation on the 906 retained cases | −8.80% | −3.98% |
| Same ratio using the new control means on those cases | −8.37% | −3.25% |
| Use the entire excess over the control mean as an additive correction | −8.42% | −3.22% |

Allow partial weight on both earlier counts and the estimate is −5.31%, or −0.024 clicks/s. Using neither gives −4.42%. The fitted result was −6.36% in 2022 and −4.06% in 2024–25. Removing 40 cases overlapping another bout or its next 30 seconds gave −5.07%. The paired intervals for differences between the fitted and fixed onset estimates all include zero.

### Checks chosen after the primary result

[Follow-up plan](../../experiments/quiet-baseline/checks.md) · [Output](../../experiments/quiet-baseline/sensitivity.txt). These intervals keep the fitted weights fixed.

* **Impossible counts.** The linear adjustment gave 46 negative expectations at real onsets. For example, where a direction had 25 control times with zero later clicks, the adjusted prediction was −0.67 clicks. Setting each negative prediction to zero gave −5.81% and slightly improved control error. No individual negative count should be read literally.
* **Earlier activity.** In 176 cases an earlier count lay outside its own controls' range. In 93 the direction had no control in the same activity state. These groups overlap. Keeping the 699 passing both checks gave −2.78% [−15.72, +9.72].
* **Time order matters.** Restricting to earlier references gave −10.22% [−19.35, −1.20] in 753 cases. With all references for those same cases the estimate was −7.48% [−16.83, +1.75]. The paired difference, −2.74 percentage points [−7.23, +1.74], is uncertain. The interval below zero comes from an exploratory subset.
* **Before the bout.** On 744 cases with common controls for two windows, the last 20 s before the first slow click gave +6.10%, the later outcome −6.43%. Their paired difference was −12.53 points [−29.96, +3.76]. There is no clear evidence of a rise before the bout.

## Did predicting fewer clicks help more at the real start?

29 December 2026 · @ivan-magda with OpenAI Codex · [#5067](https://github.com/DenisSergeevitch/whales2human/pull/5067) · [Audit and replay](../../experiments/slow-onset-support/README.md)

The earlier-only comparison above gave −10.22% on 753 cases. In 451, a weighted average of earlier windows could reproduce both pre-call counts together. They yielded 2,908 clicks against 2,894 expected. The other 302 yielded 3,603 against 4,358. This split leaves open whether unusual histories reflect the setting or an actual change in the whale.

In 217 cases we could also place a false start earlier in the same file and reproduce both histories from a common set of earlier windows. Predicting 10% fewer clicks saved 6.52 squared clicks at the real start and 6.10 at the false one. The extra saving was +0.43 (95% interval −4.92 to +5.74). We still need independent tracking and a measured arrival.

The [ordered-history audit](../../experiments/recheck-slow-onset-terminal-run/README.md) by @SeiOkami ([#5160](https://github.com/DenisSergeevitch/whales2human/pull/5160), 30 December 2026) paired 96 real and false starts. Accounting for detections already falling gave +3.88 squared clicks of extra saving at real starts (95% interval −13.25 to +22.69), versus +3.86 using the two count totals alone on the same pairs. Changing the false outcome changed 11 pairings because later candidate histories reused that window. A prospective comparison needs a false start chosen before its outcome is available.

## What still needs to be measured

A shared change in hunting conditions can affect both the caller's timing and the other direction. [Loud slow clicks can hide other arrivals](slow-click-beat.md). A [listener direction](https://github.com/DenisSergeevitch/whales2human/pull/3045) can qualify because of later clicks. No received sound at a particular whale, identity or decision to stop is established. A useful next test would record the second arrival on a separately identified listener, establish eligibility beforehand and use continuous coverage through the next twenty seconds. The timing and reference rule should be fixed before those outcomes are seen.
