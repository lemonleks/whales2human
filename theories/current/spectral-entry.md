# Does the sound spectrum predict who starts next?

[T-58 · #58](https://github.com/DenisSergeevitch/whales2human/pull/58)
· @vezmenov · 2026-12-20 · exploratory

**No improvement across dates. Transfer inconclusive.** Another
voice started next after 99 of 198 *i* series (50%) versus 112 of
266 *a* series (42%). But a model without either spectral label
already gave the first group higher chances, averaging 48% versus
38%. The simple difference does not show that the label helped a
forecast.

## Predicting the next marked role

Use [Assayag et al.'s timing and roles](../../SOURCES.md#s19a-retagged-deployment),
[Beguš et al.'s categories](../../SOURCES.md#s58b-spectral-labels)
and [Jacobs et al.'s sensors](../../SOURCES.md#s06-depth-and-posture).
The letters denote spectral categories, with no assumption about
meaning. The cue is the label of the tag wearer's completed series.
At 400 ms after its end, conditional on the next marked series starting
within six more seconds in the same recording, predict whether another
voice starts it. No other series can start from the wearer's first
click through the decision.

The baseline knows the wearer's timing pattern, pressure, pitch and
recent movement, the previous role, and how recently and frequently
both roles started. The update adds just an indicator for *i*. See
the [frozen logistic fits and guards](../../experiments/spectral-entry-plan.md).
Training uses the other development dates, never transfer. Average
squared probability error (Brier score) within date, then give
each date one vote. The percentages above instead describe pooled
cases. The fitted coefficient on all seven dates was −.118 versus
a predicted positive direction. All seven held-out fits also had
negative coefficients.

| Development tag | Other after a | Other after i | Baseline | Add label |
| --- | ---: | ---: | ---: | ---: |
| 2014 106a | 1/10 | 0/1 | .088331 | .088215 |
| 2014 114b | 2/12 | — | .125246 | .128761 |
| 2014 119b | 2/9 | 0/4 | .175435 | .175713 |
| 2015 061b | 66/123 | 64/93 | .212456 | .212884 |
| 2015 078a | 13/22 | 8/16 | .220919 | .220150 |
| 2015 085a | 22/59 | 13/39 | .206143 | .206256 |
| 2015 090a | 6/31 | 14/45 | .172687 | .172176 |
| **Mean by date** | | | **.171602** | **.172022** |

Only three dates improved, including one with a single *i*. Four
had at least five cases per category. Savings ranged from −.000618
to +.000096 after dropping one test date from the mean. Removing
061b before refitting gave +.000017 on 248 cases. Neither approached
the +.005 floor. Nine mixed tag and timing-type groups contained
358 cases. Rotating labels within these groups and refitting 999
times gave an upper tail of .493. This control retains differences
in prevalence by date and type but need not preserve every bout.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides)
the forecast loses whichever date is dropped, by .000669 at most and
.0000002 at least. The result stays.

- On 061b rows 177 → 178 of the timing CSV, another voice began
  .9615 s after an *i* series ended. The update lowered its chance
  from .2213 to .2053. On 085a rows 1752 → 1753 after *a*, the
  wearer continued, yet the chance of a switch rose from .5728 to
  .5942. On 061b rows 1158 → 1159 after *i*, the same wearer
  started again and the lower forecast (.5594 vs .5828) helped.
- Requiring at least a second from end to next start left 441
  cases and cost .000346. On the 404 cases labeled by both methods,
  382 agreed. Manual and automatic labels cost .000600 and .000877
  respectively against the same refitted baseline.

## Coverage and the missing test

Seven [development dates](../../experiments/README.md#which-recordings-count)
contributed 101 recording IDs, 2,461 series and 14,002 stored click
positions. Choose one tag per date. Of 950 wearer series, remove 70
invalid, conflicting or disputed anchors, 75 missing or ineligible
labels, 81 without an in-window next mark, 250 with an intervening
start, six missing sensor coverage and four ambiguous outcomes, in
that order. The remaining 464 cases span 60 recordings. A 54-click
row with just 40 stored intervals was caught before scoring. See
the [input correction](../../experiments/spectral-entry-plan.md#input-correction-before-the-first-score).

April 12, 2016 (103a) has 14 recording IDs, 134 series, 659 stored
click positions, **zero manual labels on 47 wearer series**. Manual
transfer cannot be scored. We kept this failure and specified a
[secondary analysis](../../experiments/spectral-entry-plan.md#empty-manual-transfer-before-seeing-forecast-scores)
before viewing forecast errors. Use the automatic labels alone when
the source assigns all clicks the same category.

- Development retains 407 cases from 60 recordings. The corresponding
  exclusions are 70, 181, 74, 209, five and four. The mean error
  rose from .167003 to .167942. Gains stayed negative under every
  test date deletion. Rotation tail .614.
- On 103a, 26 labels were uncertain, seven cases had no next mark
  in range and seven were underway. Seven cases across five
  recordings remained. One switch after three *a* calls and none
  after four *i* calls. Error fell from .155899 to .154310, short
  of the target and in the opposite fitted direction (−.029).
  Rotation tail .256. The only switch (3105 → 3106) became slightly
  less likely, .05227 to .05195. The small gain on this date does
  not validate the manual forecast.

## What remains open

This predicts a local recorded role. Several animals can supply
the other role. Earlier movement is for the wearer, not each
possible recipient. Partial annotation, overlapping calls, distance,
unresolved echoes and shared activity can change who is detected.
We checked marks within 2 ms and duplicate wearer histories across
tags. Roles, timing types, recording boundaries and labels are
retrospective. We cannot establish audibility, intent or a real-time
classifier. These dates have been used for other questions including
[#19](https://github.com/DenisSergeevitch/whales2human/pull/19)
and [#37](https://github.com/DenisSergeevitch/whales2human/pull/37).
The cue and outcome differ from [#56](https://github.com/DenisSergeevitch/whales2human/pull/56).
No spent launch date was used. A decisive test needs new paired tags
with each animal's movement, an independent acoustic assignment and
a spectrum measured before the next start.

Codex designed and ran the study. A separate selection from all three
CSVs and the sensor traces matched every manual and automatic pair.
An independent BFGS optimization matched all their probabilities
within 0.000001. A fresh environment and checkout reproduced the
[report](../../experiments/README.md#spectral-entry-test) byte for byte.
