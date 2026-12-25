# T-970 · What could this repository's listener tests have detected?

**Corrected after review: this audit bounds no listener effect and claims no median.** The [maintainer's review](https://github.com/DenisSergeevitch/whales2human/pull/970#pullrequestreview-6453515189) found four errors in the first version. The first version's claims are kept [below](#what-the-first-version-said-and-why-it-is-withdrawn), marked as withdrawn.

- **The first extraction missed half of what it was looking for.** After the reread, **12 of 69** listener tests state a two-group comparison in their summary, not 6 of 49. The 25 pages first recorded as "no result stated" all state one below a byline.
- **The published ratio is not an effect a test would reliably find.** It is the smallest *observed* result that would have been significant. A true effect of exactly that size is found 51% to 67% of the time.
- **A stricter figure, still optimistic:** the true risk ratio a test would find 80% of the time runs from 1.11× to 7.23× over the eleven tests where it is defined. It treats cases as independent, and they are not.
- **No median is claimed**, now by the [plan](listener-power-plan.md)'s second rule: an independent check that disagrees with more than 10% of the extraction means no median.

What stands is narrower. 57 of 69 listener tests (83%) do not state a two-group comparison as their result, and the twelve that do are small enough that most could not reliably find a 1.5× effect.

## Why a third route

A failure is informative only if the test could have detected the effect. Two attempts to settle this did not. [T-89](../theories/failed/positive-control.md) ran a positive control on data with a documented response and scored 1 of 31 cues. [#478](https://github.com/DenisSergeevitch/whales2human/pull/478) tried a second design and also failed. [#955](https://github.com/DenisSergeevitch/whales2human/pull/955), open and unmerged, tried to read power off the log's verdicts and abstained, because two blind readings of the prose disagreed on 16.8%.

This route is arithmetic. Where a page publishes its denominators, some limits on what it could have resolved are a calculation.

## What was measured

The unit is one page in [theories/failed/](../theories/failed/) at `main` commit `9fd51e07`. Its primary comparison is the one stated in its opening summary. Four figures per page, the first fixed by the plan and the other three added after review:

| Figure | What it is |
| --- | --- |
| Minimum detectable risk ratio (MDRR) | With the comparison group held as published, the smallest cue-group rate that reaches p < 0.05 by a two-sided Fisher exact test, as a ratio to the comparison rate. The smallest significant *observed* result. |
| Power at a stated effect | With both groups drawn at the published sizes and the comparison group at its published rate, the share of samples in which the same test reaches p < 0.05 in the predicted direction. Exact, no simulation. |
| Found 80% of the time | The smallest true risk ratio with power of at least 80%. |
| Observed ratio | The published cue rate over the published comparison rate, with a 95% log interval. |

## Dispositions after the reread

Every page has a row in [listener-power-rows-reviewed.csv](listener-power-rows-reviewed.csv), with its first disposition beside the corrected one. The first table, [listener-power-rows.csv](listener-power-rows.csv), is kept unchanged as the input of the frozen script.

| Disposition | First version | After the reread |
| --- | ---: | ---: |
| Listener test stating a two-group comparison | 6 | **12** |
| Listener test stating none (an error metric, or a single proportion) | 43 | **57** |
| Opening paragraph is a byline, no result stated | 25 | **0** |
| Out of scope (caller's own behaviour, source attribution, annotation, tooling) | 11 | **16** |
| **Total** | **85** | **85** |

The 25 "byline" pages were an extraction error: the first pass read the first paragraph, and on those pages the result is the paragraph after the byline. Reread, 17 are listener tests stating no two-group comparison, 4 are out of scope ([count-order](../theories/failed/count-order.md), [remote-voice](../theories/failed/remote-voice.md), [syntax](../theories/failed/syntax.md), [waveforms](../theories/failed/waveforms.md)) and 4 state a two-group comparison. Three of those four were named in the review ([repeated-buzz](../theories/failed/repeated-buzz.md), [size-reply](../theories/failed/size-reply.md), [return-competition](../theories/failed/return-competition.md)); the fourth is [trio-effort](../theories/failed/trio-effort.md).

The other 43 in-scope pages were then searched for two fractions before their first section heading. Eight matched and were read. Two state a two-group comparison that the first pass missed ([buzz-direction](../theories/failed/buzz-direction.md), [matched-reply](../theories/failed/matched-reply.md)), and one is about the caller's own dive state and is out of scope ([dive-state](../theories/failed/dive-state.md)). The scope of the remaining 35 was not rechecked at that point.

**Scope rechecked after the second review.** The [second review](https://github.com/DenisSergeevitch/whales2human/pull/970#pullrequestreview-6454815127) found two scope rows wrong in opposite directions. [third-click](../theories/failed/third-click.md) forecasts another voice's third click and had been excluded as a forecast of the same voice; it is a listener test stating no two-group comparison. [one-click-left](../theories/failed/one-click-left.md) forecasts how the same voice's own sequence ends and had been counted as a listener test; it is out of scope. The two cancel, so the table above is unchanged: 12, 57 and 16. The scope of all 85 pages was then checked again from each page's title and opening summary: the 16 out-of-scope pages and one-click-left from their first paragraphs, the 69 others from the title and the bolded result. No further row changed. Two calls are borderline and are left as they were, with the reason in the table: [masked](../theories/failed/masked.md) stays out, because it reconstructs a hidden coda from codas on both sides and is not a forecast, though the information it adds is other voices; [level-delay](../theories/failed/level-delay.md) stays in, though its test is about which tag a possible reply reached first. Moving either would change the denominator by one and no result. An earlier version of this page said "every page was reread". That was not true then: 35 pages had not been checked for scope.

All twelve quotations appear in their pages, compared with line breaks collapsed and bold marks removed.

## The twelve

Cases are treated as independent in every column. That is an optimistic bound; the [next section](#what-the-pages-publish-about-dependence) says why.

| Page | Cue group | Comparison | MDRR | Power at MDRR | Power at 1.5× | Power at 2× | Found 80% of the time | Observed (95%) |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [buzz-direction](../theories/failed/buzz-direction.md) T-368 | 30/258 | 21/153 | 1.61× | 53% | 39% | 91% | 1.84× | 0.85× (0.50 to 1.43) |
| [fast-listener](../theories/failed/fast-listener.md) F05 *(seen before the plan)* | 0/9 | 2/28 | 6.22× | 67% | 3% | 6% | 7.23× | 0×, no interval |
| [matched-reply](../theories/failed/matched-reply.md) T-131 | 192/243 | 180/223 | 1.09× | 52% | — | — | 1.11× | 0.98× (0.89 to 1.07) |
| [overlap](../theories/failed/overlap.md) T-11 | 12/24 | 12/24 | 1.67× | 61% | 34% | 100% | 1.78× | 1.00× (0.57 to 1.76) |
| [repeated-buzz](../theories/failed/repeated-buzz.md) T-179 | 85/560 | 44/272 | 1.38× | 53% | 76% | 100% | 1.53× | 0.94× (0.67 to 1.31) |
| [resurfacing](../theories/failed/resurfacing.md) T-53 | 24/42 | 0/9 | undefined | | | | | comparison rate is 0 |
| [return-competition](../theories/failed/return-competition.md) T02 | 93/115 | 548/1,136 | 1.21× | 51% | 100% | 100% | 1.29× | 1.68× (1.51 to 1.87) |
| [sixth-click](../theories/failed/sixth-click.md) T-38 | 20/57 | 37/289 | 1.92× | 56% | 23% | 63% | 2.26× | 2.74× (1.72 to 4.36) |
| [size-reply](../theories/failed/size-reply.md) T-403 | 11/41 | 94/226 | 1.47× | 60% | 67% | 100% | 1.58× | 0.65× (0.38 to 1.09) |
| [thirdvoice](../theories/failed/thirdvoice.md) T-51 | 29/56 | 48/132 | 1.47× | 55% | 60% | 100% | 1.63× | 1.42× (1.01 to 2.00) |
| [timing-risk](../theories/failed/timing-risk.md) T-156 | 94/275 | 65/234 | 1.31× | 52% | 90% | 100% | 1.43× | 1.23× (0.95 to 1.60) |
| [trio-effort](../theories/failed/trio-effort.md) T-372 | 44/96 | 53/96 | 1.28× | 56% | 98% | — | 1.36× | 0.83× (0.63 to 1.10) |

A dash means the effect would need a rate above 100%.

**The MDRR is found about half the time.** Power at a true effect equal to the MDRR is 51% to 67%. A test that "could have detected 1.5×" in the first version's sense misses a real 1.5× effect almost every other time.

**A 1.5× effect would be reliably found in three of ten.** Where 1.5× is possible, power reaches 80% only for timing-risk, trio-effort and return-competition. For sixth-click it is 23% and for fast-listener 3%.

**A doubling would not be found everywhere.** Sixth-click finds a real doubling 63% of the time and fast-listener 6%. The other seven where a doubling is possible find it at least 91% of the time, if cases were independent.

**The observed interval is what a null bounds, not the MDRR.** Timing-risk observed 1.23× and its interval reaches 1.60×, so it does not exclude a 1.5× effect. Thirdvoice reaches 2.00× and overlap 1.76×. Sixth-click observed 2.74×, so it cannot bound an effect below 1.92×. Under independence the tighter nulls are matched-reply (upper end 1.07×), size-reply (1.09×), trio-effort (1.10×), repeated-buzz (1.31×) and buzz-direction (1.43×). Matched-reply's counts are lower bounds on an outcome its page now calls unobserved, so its interval describes the annotation and not the whales.

**Three would pass a naive test, and their pages were right to reject them.** The same Fisher test on the published tables gives p = 0.0001 for sixth-click, p = 0.0020 for resurfacing and p < 0.0001 for return-competition. Sixth-click was retired because rearranging similar calls within the same recordings produced about as many double sixths. Resurfacing was retired because the movement model had already placed all nine fast cases at its lowest probability. Return-competition's own summary gives the like-for-like count, 548 of 675 starts by someone other than the caller, which is the same 81% as the cue group. Nothing in the table is a finding these pages missed.

## What the pages publish about dependence

The table counts cases. The pages themselves say the cases are not independent trials.

**Matched pairs.** Overlap is 24 matched pairs and none is discordant. The right test is on discordant pairs, and it needs at least six, all in one direction, to reach p < 0.05. An MDRR of 1.67× does not describe that design. Trio-effort is 96 matched pairs with 43 discordant, 17 against 26 (exact sign test p = 0.22).

**One date.** Two pages publish their counts by date, and in both one date is most of the sample.

| Page | Pooled | Every date's margins fixed | 2 March 2015 alone | All other dates |
| --- | --- | --- | --- | --- |
| timing-risk | 94/275 vs 65/234, p 0.13 | 94 vs 83.6 expected, p 0.049 | 324 of 509 cases: 72/162 vs 48/162, p 0.008 | six dates: 22/113 vs 17/72, p 0.58 |
| thirdvoice | 29/56 vs 48/132, p 0.054 | 29 vs 22.9 expected, p 0.043 | 145 of 188 cases: 26/42 vs 41/103, p 0.018 | four dates: 3/14 vs 7/29, p 1.00 |

Both pooled comparisons are one date's difference plus a few small dates that show none. A date is one encounter, so neither table holds hundreds of independent forecasts, and neither p value here is a reason to reopen a forecast its page retired on held-out scores.

**The rest.** The two Norwegian buzz pages draw all their cases from four tag pairs. Size-reply reports a tag-stratified difference with a date bootstrap from −0.477 to +0.098. No date-level or paired version was computed for the other pages, so their figures stay labelled as optimistic.

## What the first version said, and why it is withdrawn

Kept for the record. The frozen script still prints these numbers from the first table.

| First version | Status |
| --- | --- |
| "Of 49 listener tests on record as failures, six state a two-group proportion comparison." | Wrong count. Twelve of 69 do. |
| "25 pages: opening paragraph is a byline, no result stated." | Extraction error. All 25 state a result. |
| "Four of the five could have detected a 1.3× to 1.9× increase at p < 0.05." | Misnamed. Those ratios (1.31×, 1.47×, 1.67×, 1.92×, and 6.22× for fast-listener) are the smallest significant observed results. A true effect of that size is found 52% to 61% of the time in those four. |
| "Those four nulls are real evidence against effects larger than that." | **Withdrawn.** |
| "A doubling of a listener response rate would not have gone unseen in any of them." | **Withdrawn, and false:** sixth-click finds a real doubling 63% of the time. |
| "The audit abstains: 6 extracted, below the 10 required." | The count was wrong. With twelve, the first rule no longer applies; the second does. |

**The plan's median, shown and not claimed.** Over the eleven defined tests the median MDRR is 1.47× (1.42× without fast-listener), and the median effect found 80% of the time is 1.58× (1.55×). The plan would read a median at or below 2 as "the nulls are evidence of absence". That reading is not claimed, for three reasons. The plan's second rule voids the median when a check disagrees with more than 10% of the extraction, and the review found 6 of 12 two-group pages missing. The reread was done with the results known. And the MDRR does not measure what that reading needs.

## What this measurement misses

The plan read only each page's stated result, so that extraction could not drift into hunting for a favourable table. The first version reported that 65 of the 79 pages outside its six contain two or more `k of n` patterns somewhere in their body. That survey was not repeated against the twelve.

So the claim stays narrow: 57 of 69 listener tests do not state a two-group proportion comparison **as their result**. In most of them numbers exist further down the page, mixed with other tables. [Sustained-lead](../theories/failed/sustained-lead.md) is an example: its summary gives a verdict in words and its first table gives 17/24 against 64/93. Picking the primary comparison out of a page's interior is the judgement that [#955](https://github.com/DenisSergeevitch/whales2human/pull/955) measured at 16.8% disagreement between two readers.

## What this cannot show

- **No median and no bound on any listener effect.**
- Every figure assumes independent cases and takes the published comparison rate as the truth. Real sensitivity is worse, because eligibility and coverage remove cues before any of this applies. [T-89](../theories/failed/positive-control.md) lost 30 of 31 that way.
- It **cannot revive a failed hypothesis**. These pages retired their forecasts on held-out scores and controls that a two-by-two table does not see.
- The **disposition of each page is one reader's judgement**. It was wrong on 30 of 85 pages the first time: 28 found in the first reread and two scope rows found by the maintainer. The two-group extraction was reread in full on the 25 misread pages and by pattern on the other 43. Scope was checked on all 85 from the title and opening summary, not from the full text.
- Twelve tests are not a description of a 69-test literature.

## Next test

**Mark the primary comparison on each page**: cue group, comparison group, successes, totals, and the unit they count (case, matched pair, recording date). With the unit stated, the right calculation for each page is mechanical and [#955](https://github.com/DenisSergeevitch/whales2human/pull/955)'s classification is unnecessary. Report the observed interval beside each null, at the date level where dates repeat.

## Later: beside a call with a known effect

*Added 2026-12-25 in [#2763](https://github.com/DenisSergeevitch/whales2human/pull/2763).* [T-2763](../theories/failed/grunt-yardstick.md) drew approaches of baboons in the numbers of these twelve tests and twelve more. At the odds published for a listening olive baboon (x1.59) one of the 24 would notice the link, at x1.73 four. The strongest odds in the tables (x4.5, x0.30) show up in most of them. The warnings above hold there too: some of the twelve saw a raw difference and were right to reject it, and four of them ([buzz-direction](../theories/failed/buzz-direction.md), [fast-listener](../theories/failed/fast-listener.md), [repeated-buzz](../theories/failed/repeated-buzz.md), [trio-effort](../theories/failed/trio-effort.md)) rest on three or four dates, tag pairs or whales. No figure on this page changes.

## Replay

```sh
python3 -I experiments/listener_power.py
python3 -I experiments/listener_power_review.py
python3 -I experiments/listener_power_review.py --self-test
```

The first command is the frozen script on the first table and still prints the first version's six tests. The second reads the corrected table and prints the dispositions, the power table, the median that is not claimed, the paired tests and the date-level tests. No external material, no network, no third-party package.

[Plan](listener-power-plan.md) · [Corrected dispositions and quotations](listener-power-rows-reviewed.csv) · [First table](listener-power-rows.csv) · [#955](https://github.com/DenisSergeevitch/whales2human/pull/955) (unmerged) · [T-89](../theories/failed/positive-control.md)

**Note, 24 December 2026.** [T-2642](../theories/current/largest-hidden-effect.md) went back to the coda tables and the depth records to get what the published pages could not give: an upper limit for each act of a listener, tried on planted answers first. Two of four acts can be bounded.
