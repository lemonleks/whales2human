# W01 · When the clicks slow down, how many are left?

**A long gap near the end of a rapid sequence often leaves room for at most two more clicks.** We first noticed this in Caribbean annotations. We then applied the same rule to the Pacific. One Pacific sequence continued for thirteen clicks after the forecast.

## Try it by ear, or by hand

Imagine the first eight gaps, in milliseconds, are **42, 44, 41, 46, 45, 50, 67, 110**. This constructed example reaches click nine on the 110 ms gap. Make the forecast now. If the sequence ends on click nine, ten or eleven, the forecast is correct.

The exact [rule](../experiments/closing.py) uses the following steps.

1. Wait until click nine. Require each of the first eight gaps to be at least 15 ms, and the first two to be at most 230 ms.
2. Take the median of the first six gaps. If either of the first two gaps is at least 100 ms, instead use the six immediately after the larger one. Resolve a tie in favor of the first.
3. Keep a median from 30 through 60 ms. Starting with the gap **ending at click nine**, take the first gap of at least 100 ms. Predict zero, one or two further clicks. If it never occurs, abstain.

## What happened

| Source | Eligible | No forecast | Correct / forecasts | Dates with forecasts |
| --- | ---: | ---: | ---: | ---: |
| [Dominica development](../SOURCES.md#s01-dominica-dialogues) | 115 | 41 | 71 / 74 | 5 |
| [Retagged Dominica annotations](../SOURCES.md#s19a-retagged-deployment) | 109 | 39 | 65 / 70 | 5 |
| [May 2018](../SOURCES.md#s04-may-recordings) | 12 | 8 | 4 / 4 | 2 |
| [July 2023 birth encounter](../SOURCES.md#s05-birth-encounter) | 96 | 12 | 79 / 84 | 1 |
| [Main Pacific collection](../SOURCES.md#s02-pacific-codas) | 354 | 69 | 268 / 285 | 47 |
| [Separate Galápagos sample](../SOURCES.md#s03-galapagos-codas) | 18 | 5 | 10 / 13 | 6 |

The Caribbean result is **154/162 forecasts** out of 223 eligible starts. One birth encounter supplies over half the forecasts; [a T03 rescore](../theories/current/endings.md#third-check-w01-on-the-birth-encounter-without-quick-same-layer-follow-ups) tests it without quick same-layer follow-ups. We chose the two-click allowance after seeing Caribbean outcomes. We fixed it before transferring it to the two Pacific collections. Both archives had been used for other questions.

**Two birth rows count the same ending.** In [S05](../SOURCES.md#s05-birth-encounter)
rows 2005 and 2006, the same gap crosses the threshold and both
annotations end on the same next mark. The [shared-click audit](../theories/failed/overlap-audit.md#where-the-same-ending-counted-twice)
withheld every birth row sharing any time with another row in its
segment. This leaves **74/79** in that encounter and **149/157**
across the Caribbean. The matched birth comparison becomes 69/73 vs
38.83 expected. The original counts below are by annotation.

**Two Dominica calls count twice as well.** In [S01](../SOURCES.md#s01-dominica-dialogues)
rows 2206 and 2494 are one call heard on two tags, and so are 2208 and 2496.
By the clocks of the tags each pair starts within a millisecond of the
same moment, but two of its clicks were marked 5 to 12 ms apart, and the
rule for second views below allows 2 ms. With each call counted once,
Dominica has 113 eligible calls and **69/72**. Its matched comparison
becomes 50/52 vs 31.83 expected. Together with the birth rows withheld
above this leaves **147/155** across the Caribbean.
[Recount](../experiments/second-view/README.md)

## Could a listener just count clicks?

At the same click number, take up to three similar calls from the same date and collection. Their elapsed time must be within 100 ms and starting pace within 10 ms. They must not yet have crossed 100 ms from click nine onward. Rank them by the difference in elapsed time plus four times the pace difference. Use their fraction ending within two clicks as the expectation for each matched forecast.

Three details of the [program](../experiments/closing.py), spelled out later:

- **A peer passes steps 1 to 3 itself,** including the median from 30 through 60 ms. Without that the Pacific row below would read 137/144 against 117.17.
- **The gap that ends at the forecast click counts.** A peer whose own gap there is already 100 ms does not qualify. If it did, the Pacific row would read 208/218 against 197.5.
- **A Dominica or May call seen on two tags of one date counts once.** The first view in file order stays. Views match if they have the same number of clicks and every gap agrees within 2 ms. Two calls slip through, [see above](#what-happened).

Both Pacific figures come from a [rebuild from the text](../experiments/from-words/README.md).

| Matched subset | Ended within two | Expected from peers |
| --- | ---: | ---: |
| Dominica development | 52 / 54 | 32.67 |
| [Retagged Dominica](closing-retagged.md) | 49 / 51 | 31.17 |
| May 2018 | 2 / 2 | 0.00 |
| July birth encounter | 72 / 76 | 42.17 |
| Main Pacific | 123 / 129 | 105.17 |

The Pacific comparison shrinks to **86.3% versus 70.8%** when all 28 matched dates count equally. Nine dates favored the forecast, eighteen tied and one favored the peers. No separate Galápagos call met the matching conditions. The raw fraction includes many calls that were short enough to succeed at click nine regardless of their gaps.

One Pacific comparison call appeared 15 times. With each row allowed
[one use across both roles](closing-disjoint.md), at most 71 pairs fit.
In every such set the side that slowed has 6 to 10 more endings within
two clicks. Without both field efforts below, one pair carries the
minimum of +1 in 41 pairs.

Split by vocal clan, the Pacific advantage over peers comes from two field efforts: Palindrome calls from Galápagos in 2013 (42/42 against 32.00) and Short calls from Ogasawara in 2007–2008 (8/11 against 0.83). Everything else scores 64/66 against 64.00, and Rapid-Increasing ties its peers at 17/18 against 17.00. This re-splits the same rows ([T-46](../theories/failed/clan-shared-ending.md), [#46](https://github.com/DenisSergeevitch/whales2human/pull/46)).

The [retagged Dominica reproduction](closing-retagged.md) preserved the frozen rule on the same encounters and passed its preregistered date-robustness criteria. It supports annotation reproducibility, not independent biological replication.

We can forecast how the annotation ends. Consistent rules for cutting a recording into calls could help generate the result. In raw sound from the Gulf of Mexico they did not: a program without any rule about endings put together the clicks that seem to come from one caller, also past the end. Read afterwards, the forecast was right in **795 of 846** calls, +22 of 100 (13 to 29) over matched calls ([T-3250](own-clicks.md)). That test is retrospective: later clicks helped to choose the earlier ones. At the moment of the forecast, with nothing later heard, 767 of 918 were right, and with a second reader only 733 of 1,226. So as a live forecast W01 stays open in raw sound. A click that the program misses leaves a gap that looks just like the sign. For the raw sound of the Pacific Islands (754 of 930) that test gives no verdict. A tenth of a second is a useful threshold to test. We have no evidence for a strict biological boundary or a word meaning “finished.”

[Hunting buzzes](../theories/current/ending-without-listener.md) run at about 18 ms, so step 3 above passes over most of them. With any opening up to 60 ms the limit of 100 ms was right in 91% off Dominica, against 52% from the number of clicks alone, which is not the comparison with similar calls used here. But a buzz ends there by definition at the first gap of 0.2785 s, so this is mostly a forecast of the cut and not of the whale's stop. Off Norway it did not pass, and the planned main form, in units of the whale's own pace, passed in neither place. The counts on this page stand. But a slowdown before the end does not by itself show a signal to listeners.

A [voice check](../theories/current/closing-voice.md) compared the pulse spacing of the clicks after the gap with the coda's earlier clicks. It found no focal tail beyond 0.10 ms from the caller's own spacing and none attributable to a companion alone; it could have missed one in 26 of 30 focal events because companions share the caller's spacing. Whether the forecast counts the caller's own clicks stays open. In raw sound, read afterwards, it holds in the Gulf of Mexico on clicks that a reader, a program, assigns to one caller because they sound alike, are about as loud and come by the same way ([T-3250](own-clicks.md)). But one microphone cannot prove who made them, and two whales side by side with one voice would be one there. [The sound of 16 forecasts](../theories/current/ending-sound.md), all from one tag on one day, shows clicks after the gap that have the shape of the caller's earlier ones. It also holds two clicks of quieter whales that nobody marked, one of them after the last mark. The forecast is right in all 16, with these clicks or without them.

A [learned stopping model](../theories/failed/w01-count-clock.md) that already sees the current gap's length, through elapsed time before and after it, gained nothing stable from the 100 ms threshold on held-out Pacific dates (−0.050 and +0.026 bits per coda; both intervals include zero). That tests the threshold as a feature, not the matched-peer comparison above. Scoring those matched peers with the same model ([ending guide](../theories/current/ending-guide.md#new-calculation-does-the-gap-length-explain-the-matched-peer-advantage)) is undecided by its frozen rules. In the Pacific the model expects +27.50 against +17.83 observed, but that size moves from +8.67 to +38.22 with its settings. Of the Dominica +19.33 it expects 56% when fitted on the Pacific and 86% when fitted on the other Dominica dates (post hoc). The peers already differ from the forecasts before the trigger gap: their last gap before it is shorter, 73.5 against 87.4 ms in the Pacific (post hoc). So the matched comparison does not isolate the long gap.

The [previous coda in the same recording](../theories/current/w01-previous-template.md) gave no stable gain over that same stopping model either. The average was positive (+0.114 and +0.143 bits per coda), but both year intervals include zero, more dates lost than won, and three codas carry the whole average (by year, mostly 1989). The trigger added nothing stable beyond it. Inconclusive; the counting rival is not ruled out.

The same stopping model and the same model with the trigger, fitted on Dominica development and Pacific codas, were then [scored once on the 2023 birth encounter](../theories/failed/w01-birth-rival.md), which neither had seen. The trigger changed held-out loss by −0.032 bits per coda (recording interval −0.118 to +0.041). It was negative under every planned ridge, form and weighting. **Failed: no detectable gain on this held-out encounter, so the rival is not ruled out.** Post hoc, W does better than the stopping model at the 79 clicks where the trigger fires and worse at the other 636, where the trigger is zero and W differs only through refitted coefficients. Leaving out the two smallest recordings keeps the gain negative (−0.002); cuts chosen by outcome or by recording size can turn it positive. One encounter, automated annotation, and part of the Caribbean data the two-click allowance was chosen on, so this is not the blind test on new dates that T-1177 asked for.

W01's general idea, that a gap twice as long as the earlier ones marks the end, was [tested on codas of 3 to 10 clicks](../theories/failed/slowdown-heldout.md) against the same kind of rival. Both models were fitted on the Pacific and scored on two other seas. The model with the slowdown term did better in the Caribbean in 2019–2020 (+1.6%) and worse in the Mediterranean (−5.3%). Inconclusive. The Caribbean gain is not evidence for the slowdown: only 1.1% of the clicks there come after one, and 91% of the gain arises at the others (post hoc). Fitted within the Mediterranean afterwards, the slowdown added less than 1%. That test does not cover W01's rapid codas of 9 or more clicks.

A [template of the nearest catalogue codas](../theories/current/shape-template.md) was tested on catalogue codas of 3–10 clicks, which cannot test the 100 ms rule itself. It beat an additive counting rival, adapted from the stopping model above, on later Dominica years (+0.390 bits per coda) but not in the Pacific (−0.050, interval spans zero). Post hoc, the same template on that rival's own information gave back the whole gain (+0.392), so the gain does not show that rhythm adds to counting, elapsed time and tempo. A frozen addendum on the 2023 Galápagos codas did not clear zero either (+0.161, interval from −0.016). Inconclusive; Stage 2 settled is not passed.

[Rejoining rows](../theories/current/moved-boundary.md) less than 600 ms apart left the Dominica gain over peers at +18.33, from +19.33. The planned check on that test could not pass as written, so it gives no verdict. The birth labels count overlapping calls, so they cannot show one caller continuing.

A [per-clan length split](closing-clan-ceiling.md) (T-193, [PR #193](https://github.com/DenisSergeevitch/whales2human/pull/193)) of the 129 matched cases gives PALI 9/9 vs 9.00 and SH 5/9 vs 1.00 on ≥12-click forecasts. The SH excess includes +2 on 2007-10-11 and 2008-09-23 and −1 on 2013-05-22. That split describes these samples and does not establish the cause of the clan difference. See also the [ceiling algebra](https://github.com/DenisSergeevitch/whales2human/pull/93).

A [length split](closing-ceiling.md) (T-184, [PR #184](https://github.com/DenisSergeevitch/whales2human/pull/184)) of the matched rows uses the final annotated length, which is unknown at forecast time: Pacific ≤11-click forecasts give 105/105 vs 89.83 and ≥12-click forecasts 18/24 vs 15.33. Grouped by trigger click, Pacific forecasts at clicks 9–11 give 109/112 vs 95.83 and at click 12 or later 14/17 vs 9.33. The restricted Pacific estimate is inconclusive. Annotation effects and a regional difference remain open.

A [timing stress test](../theories/current/pivot-stress.md) moved at most one interior click by 1 ms on each of the 28 matched Pacific dates. Rebuilding the matches left 11.29 percentage points of the 15.53-point advantage, counting any lost date as zero. A single change to a reused comparison call could affect six forecasts. This checks the same table under simulated errors.

[Run this from original tables](../experiments/README.md#start-with-one-file) · [Why the exact prediction failed](../theories/failed/one-click-left.md) · [Test the boundary](../theories/current/endings.md) · [Clan length-split qualification](closing-clan-ceiling.md)

On the narrower question of warning **before** the last marked click (one or two clicks still to come), the slowdown beat two controls on the Dominica development dates but not in the main Pacific collection. See the [advance-warning comparison](../theories/failed/advance-warning.md).
