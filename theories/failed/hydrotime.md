# T-760 · Does a recent nonwearer start still locate a wearer return after controlling for movement?

**Pressure correction, 27 December 2026 · [#3815](https://github.com/DenisSergeevitch/whales2human/pull/3815).**
[@sergey-nechaev's T-2032](../../experiments/fault-audit/README.md#same-verdict-but-a-sentence-no-longer-holds) found that H1
gains on later dates after pressure repair. We reproduce
**−0.01218 / +0.00805 nats**. Both miss the 0.01 target and
the braking slope used later is negative. One wait enters
[13 of 14 comparisons on 119b](../../experiments/pressure-signs/README.md),
once as target and 12 times as an alternative. Refitting carries
the effect to the later dates. The same fault affects
[T-732](depthreach.md). All four decisions stand. Results below
use the original unrepaired records.

**The best movement feature pointed the wrong way. Rising tag activity helped locate an imminent wearer return. Moving both acceleration windows a second earlier removed most of the gain. Adding the nonwearer start improved the refitted model on later dates and worsened it on development. One date with no within-comparison variation in that feature reversed the development average.**

[Plan](../../experiments/hydrotime-plan.md) · [Replay](../../experiments/README.md#hydrotime) · [#760](https://github.com/DenisSergeevitch/whales2human/pull/760) · @weals-theater with OpenAI Codex · 2026-12-21

Exploratory follow-up to [T02](../current/shared-rhythm.md) and [#737](https://github.com/DenisSergeevitch/whales2human/pull/737), [#740](https://github.com/DenisSergeevitch/whales2human/pull/740), [#465](https://github.com/DenisSergeevitch/whales2human/pull/465), [#37](https://github.com/DenisSergeevitch/whales2human/pull/37), [#683](https://github.com/DenisSergeevitch/whales2human/pull/683) and [#744](https://github.com/DenisSergeevitch/whales2human/pull/744). These dates and sensor streams have been studied repeatedly. The score and decision criteria are unchanged.

| Test | Prediction | Gain, development / later in nats | Verdict |
| --- | --- | --- | --- |
| H1 | Vertical braking anticipates return | −0.04782 / −0.00322 | Failed |
| H2 | Righting anticipates return | −0.00001 / +0.00798, negative slopes | Failed |
| H3 | Quieter acceleration predicts return | +0.16669 / +0.15944 with the opposite slope | Reversed |
| H4 | Other onset adds to movement | −0.00930 / +0.03674 | Failed |

## Design

The [wearer-join comparison](https://github.com/DenisSergeevitch/whales2human/pull/737) reported excess starts after another voice. A whale could already be preparing to call. That could produce both movement and vocal timing. Here the question is **which observed wait ended now**, given that all candidate waits end within 30 seconds. This is a retrospective ranking with a different population and controls. It cannot estimate an unconditional return rate or reverse the earlier claim.

Take consecutive marked wearer rows, without bridging over disputed credits. Require the same REC, a known first ending from 2–41 clicks and positive intervals, and a strictly positive wait up to 30 s from ending to next onset. At every return compare all longer qualifying waits on the same tag at that exact elapsed time. Different candidate waits can be in different segments of the same date. Exclude tied target waits, no alternatives and incomplete or nonfinite required windows. Condition on these endpoints only for selection. Predictors use samples and marks strictly before each candidate instant.

Fit the conditional probability of choosing each candidate proportional to the exponential of its linear score. Fit by minimizing summed negative log probability plus five times squared slope length after standardizing on training candidate rows. Compare the full fit with four separate refits each missing one term. Each predicts higher probability of a return as its feature increases.

- **H1.** Vertical braking. Subtract absolute vertical speed over the last two seconds from that over the previous two seconds, using the last sample strictly before each boundary.
- **H2.** Righting. Subtract current absolute wrapped roll from that two seconds ago.
- **H3.** Quieter acceleration. Subtract the latest one-second log mean length of successive tag acceleration differences from that in the preceding second. Add 1e−10 before logs.
- **H4.** Recent onset. Flag a nonwearer start in the past second including the left edge, excluding the return itself.

Keep current depth and pitch, initial speed, initial absolute roll, initial log motion, wearer starts in the last 12 s, nonwearer starts 1–12 s back and nonwearer endings in two bins (0–2 and 2–12 s). Each omission retains all three competing terms. An ending is a retrospective annotation proxy, with future-dependent segmentation possible. Test each term against substituting its value eight seconds earlier with the remaining columns fixed. H4 also excludes the last 0.2 s in a separate fit.

## Split and uncertainty

Score each of five development dates using the other four for training. Fit on all five to score the five already used later dates. Average losses within dates, then across dates equally. Omission ranges drop one scored date at a time without refitting. They measure sensitivity to dates, not sampling confidence. Use one recorder per date. Segments can share encounters and animals recur across dates.

## What timing tells us

Uniform odds give mean losses of 2.85851 and 2.42311 nats. The full fit was worse on development, better later. Gain is omission minus full loss. Each race contributes the negative natural logarithm of the probability assigned to the true return. Lower loss is better. Earlier means shifting only the tested term. Each H needed a positive slope throughout, at least 0.01 nats gain in both sets, improvement on a majority of dates and lower loss than uniform odds and the earlier cue. Coverage required 20 races across three dates per set with ten races varying in that term. All passed coverage.

| Set | H | Omit | Full | Earlier | Gain | Omission range | Dates won |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Development | H1 | 2.860015 | 2.907835 | 2.861126 | -0.047820 | -0.06036 / -0.00103 | 1 |
| Development | H2 | 2.907824 | 2.907835 | 2.953882 | -0.000011 | -0.00842 / +0.00633 | 3 |
| Development | H3 | 3.074521 | 2.907835 | 3.086322 | +0.166686 | +0.12474 / +0.19241 | 5 |
| Development | H4 | 2.898536 | 2.907835 | 2.898385 | -0.009299 | -0.01566 / +0.00546 | 3 |
| Later | H1 | 2.181355 | 2.184579 | 2.182073 | -0.003225 | -0.00482 / +0.00034 | 2 |
| Later | H2 | 2.192557 | 2.184579 | 2.205984 | +0.007978 | -0.00256 / +0.01788 | 3 |
| Later | H3 | 2.344019 | 2.184579 | 2.343367 | +0.159440 | +0.13227 / +0.23118 | 4 |
| Later | H4 | 2.221316 | 2.184579 | 2.224995 | +0.036737 | +0.03027 / +0.04753 | 4 |

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired the last H2 range is −0.0024 to +0.0179. Only with the joined codas cut apart too it is +0.0006 to +0.0163, a gain without any one date.

Per-date gains in nats and slopes per training standard deviation follow.

| Date and tag | N | H1 | H2 | H3 | H4 | Slopes in order |
| --- | --- | --- | --- | --- | --- | --- |
| 2014-04-24 · 114b | 22 | -0.00325 | +0.03362 | +0.33447 | -0.06833 | +0.0200 / -0.0547 / -0.4598 / +0.1332 |
| 2014-04-29 · 119b | 14 | -0.23498 | +0.00815 | +0.06378 | +0.00027 | -0.0679 / -0.0880 / -0.4830 / +0.1207 |
| 2015-03-19 · 078a | 63 | -0.00306 | +0.00007 | +0.10418 | -0.00207 | +0.0241 / -0.0933 / -0.4902 / +0.1404 |
| 2015-03-26 · 085a | 175 | +0.00234 | -0.02536 | +0.09645 | +0.00748 | +0.0070 / -0.1391 / -0.4726 / +0.1242 |
| 2015-03-31 · 090b | 26 | -0.00014 | -0.01654 | +0.23455 | +0.01616 | +0.0128 / -0.1128 / -0.4408 / +0.1191 |
| 2015-04-01 · 091a | 42 | -0.00191 | +0.01414 | +0.19486 | +0.04813 | +0.0132 / -0.0909 / -0.4731 / +0.1235 |
| 2015-04-07 · 097a | 11 | -0.01747 | +0.05011 | +0.25547 | +0.04835 | +0.0132 / -0.0909 / -0.4731 / +0.1235 |
| 2015-04-10 · 100b | 49 | +0.00057 | -0.01418 | +0.26812 | +0.03105 | +0.0132 / -0.0909 / -0.4731 / +0.1235 |
| 2016-05-12 · 133a | 23 | +0.00314 | +0.02145 | -0.12753 | -0.00643 | +0.0132 / -0.0909 / -0.4731 / +0.1235 |
| 2016-05-13 · 134a | 14 | -0.00045 | -0.03164 | +0.20627 | +0.06259 | +0.0132 / -0.0909 / -0.4731 / +0.1235 |

## What survived each omission

**H1 failed.** On the unrepaired records loss rose in both sets. On line 3604 a 2.64 m/s braking estimate accompanied a loss increase from 2.188 to 4.973 nats. The loss on this date drove much of the average.

**H2 failed.** The slope was negative throughout. On line 1667 a 0.763 rad decrease in bank accompanied worse loss, from 4.137 to 4.550 nats.

**H3 reversed.** The negative slope helped on five then four dates. On line 1914 a log reduction of −2.256 (rising motion) helped, from 5.312 to 3.323 nats. A positive 1.073 on line 1353 hurt, from 2.760 to 4.014. Conditional on the earlier level, the model used more activity near return. The observed association does not establish a deliberate signal.

**H4 failed.** Only 57 / 300 and 50 / 139 target moments had another start in the prior second. The coefficient was always positive but the gain was inconsistent. On line 1353 the recent start helped, from 4.408 to 4.014 nats. A model that excludes starts in the final 0.2 s had losses 2.90288 and 2.19754. These are between the full fit and the omission on each set. Even on a date without within-race variation the loss can change because other coefficients are refitted.

## Why check the last second?

The [additional plan](../../experiments/hydrotime-audit.md) followed the original scores. Move both H3 windows, including the baseline log level, earlier. Separately use absolute changes of acceleration vector length at zero lag, or remove the earlier log level from both fits at zero lag. The table gives gains over omitting H3 for each version. Other features still reach the return. These are timing diagnostics of the original term.

| Date tag | 0.2 s | 0.5 s | 1 s | Length only | No initial level |
| --- | --- | --- | --- | --- | --- |
| 114b | +0.22581 | +0.17763 | -0.05068 | +0.32493 | -0.03836 |
| 119b | -0.00715 | -0.07297 | +0.00160 | -0.09751 | +0.00812 |
| 078a | +0.12367 | +0.08057 | +0.00031 | +0.14079 | +0.08664 |
| 085a | +0.04182 | +0.01716 | -0.00383 | +0.12084 | +0.06494 |
| 090b | +0.15168 | -0.01067 | -0.00363 | +0.12039 | +0.23564 |
| 091a | +0.11697 | -0.00264 | +0.00527 | +0.20966 | +0.20810 |
| 097a | +0.17936 | +0.06641 | -0.00100 | +0.37948 | +0.17466 |
| 100b | +0.24963 | +0.13013 | -0.00265 | +0.23317 | +0.20397 |
| 133a | -0.11508 | -0.06648 | +0.00064 | +0.01009 | -0.11940 |
| 134a | +0.15879 | +0.09183 | +0.00024 | +0.28635 | +0.21883 |

The mean gains at 0.2, 0.5 and 1 s fell to 0.10717, 0.03834 and −0.01125 on development and 0.11793, 0.04385 and 0.00050 later. Using changes in length retained gains of 0.12189 and 0.22375. Removing the initial level retained 0.07139 and 0.13723. The last second carries information even when rotation of a constant-length vector would not. Motion during call preparation, tag filtering across a boundary and annotation timing remain plausible explanations. We cannot establish a response to another voice.

The first audit command tried to remove a column under its original index after substitution and stopped with a missing index. The corrected run drops the substituted column. All original output lines reproduce byte for byte. This check does not rescue H3 or test a new directional prediction.

## What changed when a date left training?

Thanks to [@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/760#issuecomment-7921459996) for distinguishing score deletion from training deletion. Their return-time categories, motion window and sample differ. Their influential date is absent here. The original ranges above delete **scores only**. We added a [refit plan](https://github.com/weals-theater/whales2human/blob/e0414acc3ad2f0293f7c64881affe97a586bb8b2/experiments/hydrotime-audit.md) after seeing those scores, then a [decomposition plan](https://github.com/weals-theater/whales2human/blob/bdd8ea2dac1c586e67f8c8ed8cbb1e6af5e58a22/experiments/hydrotime-audit.md) after seeing the refits.

Remove each development date from both training and scoring. Refit scaling and all slopes on three dates for each remaining development test and on four for the same five later dates. Each entry is a gain over a separately fitted omission in nats. A later date only contributes scores.

| Removed | H4 development, score only | H4 development, refit | H4 later, refit | H3 refit, development / later | H3 one second earlier, refit |
| --- | --- | --- | --- | --- | --- |
| 114b | +0.00546 | +0.00817 | +0.03456 | +0.08955 / +0.17954 | +0.00414 / −0.00608 |
| 119b | −0.01169 | −0.00911 | +0.03669 | +0.19516 / +0.15178 | −0.02002 / +0.00009 |
| 078a | −0.01111 | −0.04105 | +0.03973 | +0.24121 / +0.17502 | −0.01751 / +0.00041 |
| 085a | −0.01349 | −0.00410 | +0.03316 | +0.10504 / +0.15331 | −0.03612 / +0.00181 |
| 090b | −0.01566 | −0.02040 | +0.03629 | +0.13789 / +0.15378 | −0.00896 / −0.00028 |

The immediate H3 slope remained negative in every fit. Each delayed gain stayed below 0.01. H4 broke the stability prediction. Removing 24 April 2014 (114b) reversed its development gain even before retraining. The new development gain remained below 0.01.

**Why can the biggest H4 loss occur on a date with zero variation in H4?** The 22 comparisons on 114b all have constant H4 within each candidate set. A common shift cancels when converting scores to probabilities. Full and omission fits have different slopes on the other terms. The entire −0.06833 nats on 114b comes from that refitting.

For the original ten test dates set only the standardized H4 contribution to zero at scoring, keeping the full model's other coefficients fixed. The first column below subtracts full loss from this masked loss. The second subtracts masked loss from the separately trained omission loss. Their sum recovers the original comparison before rounding.

| Equal-date mean | H4 at fixed slopes | Remaining refit difference | Original gain |
| --- | --- | --- | --- |
| Development | +0.009658 | −0.018957 | −0.009299 |
| Later | +0.034962 | +0.001775 | +0.036737 |

The expected negative development sign failed for the fixed term. Masking changed no loss by more than 1e−10 on the 75 constant comparisons. At 119b only one of 14 varied. At 133a the fixed term cost 0.03549 nats. A mask leaves a model trained with H4, so the original refitted comparison remains the test of incremental prediction. H4 still fails. An independent Newton implementation on the same risk sets reproduced all the displayed refit and component gains within 0.000001 nats before rounding.

## Coverage and limits

The 1,048 / 430 rows contain 6,014 / 2,547 marked clicks. Of 391 / 174 wearer marks, 386 / 169 adjacent pairs lose 48 / 7 to disputes, 31 / 17 across segments and 2 / 1 to duration or endpoint rules. This leaves 305 / 144 waits in 37 / 22 segments. Each of five dates per set loses its longest wait as target. There were no tied target waits or missing required windows. The remaining 300 / 139 races use 18,425 / 2,714 candidate rows, including true returns. A single interval can enter 175 / 49 times. H1 to H4 improved individual losses on 186, 123, 174 and 99 development races and 63, 92, 95 and 69 later races. The three motion terms varied in every race, H4 in 247 / 117.

Use [S19A, Assayag et al. and DSWP](../../SOURCES.md#s19a-retagged-deployment) and [S06, Jacobs et al.](../../SOURCES.md#s06-depth-and-posture). Focal matches role 1. Screen disputed wearer credits as in [T-207](../../experiments/translator/README.md#selection-and-motion-labels), including the five further pairs. Exclude them from assigned history. Nonwearer marks indicate a possible source and the tag wearer a potential recipient. Roles are local. Neither direct sound paths nor echoes were resolved. The recorder does not establish hearing, a response or a specific caller. Risk sets condition on future returns. Neither a gap in marking nor an inactive control establishes silence.

OpenAI Codex designed and ran the comparison twice with identical output. Independent decimal-clock risk sets and Newton fits reproduced 439 races and all primary losses within 3e−6 nats and the audit date losses within 2e−6. A separate computation checks the same data. Separate vocal preparation from sensor filtering with synchronized raw motion and independently timed calls.
