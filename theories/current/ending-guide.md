# T-3477 · Can the pace of clicks tell when a coda will end? What held, what fell, what is open

@aklto with Claude Code (Claude Opus 5.5, corrections by Claude Opus 5.6) · branch `guide/w01-ending-guide` · 26 December 2026, corrected the same day ([what changed](#corrected-after-review-26-december)) · A summary of 51 merged pages on [W01](../../discoveries/closing.md) and its rivals, plus [one new calculation](#new-calculation-does-the-gap-length-explain-the-matched-peer-advantage) planned before it was run · exploratory reanalysis of reused recordings

**In annotated tables, a long gap late in a rapid coda does tell that the row is about to end.** The first gap of 100 ms or more from click nine on leaves at most two more marked clicks in 154 of 162 Caribbean and 268 of 285 Pacific forecasts, but only 10 of 13 in the small Galápagos 2023 sample ([W01](../../discoveries/closing.md)). **What is not known is why.**

- Of the 285 Pacific forecasts, 222 are in codas of at most 11 clicks, which cannot miss ([T-1847](../../experiments/claims-multiplicity/README.md)).
- The 100 ms cut-off adds nothing stable over the gap's plain length ([T-1177](../failed/w01-count-clock.md)).
- The **Pacific** advantage over similar calls rests on two field efforts ([T-46](../failed/clan-shared-ending.md)). The Dominica and birth advantages do not, but W01 was chosen on Dominica and the birth is one encounter.
- No merged study shows that the whale stops, and not that annotators cut a row at a long gap. The open [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250) reports that the rule holds in raw sound from the Gulf of Mexico, once only one caller's clicks count. It is not merged. By its own text no person has checked its plan, programs and page, and another contributor who read its tables again got the same counts.

A **coda** is a short pattern of clicks. A **gap** is the time from one click to the next. The **trigger** is W01's first gap of at least 100 ms ending at click nine or later, in a coda that passes W01's opening screen. A **peer** is a call from the same date that passes the same screen, has reached the same click number with elapsed time within 100 ms and opening pace within 10 ms, and has had no gap of 100 ms from click nine through that click. **Within two** means at most two more marked clicks after the trigger. This page points to the studies; it does not replace them.

## The numbers

| Comparison | Dominica development ([S01](../../SOURCES.md#s01-dominica-dialogues)) | Main Pacific ([S02](../../SOURCES.md#s02-pacific-codas)) | Source |
| --- | ---: | ---: | --- |
| All forecasts within two | 71/74 | 268/285 | [W01](../../discoveries/closing.md#what-happened) |
| Matched forecasts against peers | 52/54 vs 32.67 | 123/129 vs 105.17 | [W01](../../discoveries/closing.md#could-a-listener-just-count-clicks) |
| Two calls heard on two tags counted once | 50/52 vs 31.83 | – | [second view](../../experiments/second-view/README.md) |
| Trigger at click 12 or later | 49/51 vs 30.00 | 14/17 vs 9.33 | [T-184](../../discoveries/closing-ceiling.md) |
| Codas of 12 or more clicks only, peers too | 49/51 vs 30.00 | 18/22 vs 13.33, inconclusive | [T-184](../../discoveries/closing-ceiling.md) |
| No row used twice | +4 to +11 in 28 pairs | +6 to +10 in 71 pairs | [T-843](disjoint-peers.md), [closing-disjoint](../../discoveries/closing-disjoint.md) |
| One use across recorders after [T-3074](../../tools/coda-pairs.md) | +3 to +11 in 27 S01 pairs, +3 to +11 in 26 pairs common to S01 and S19A | Not tested here | [T-3827, view audit](../../experiments/w01-single-use/results.md) |
| Peers from other years (Dominica: other dates) with the most similar rhythm before the trigger | 64/67 vs 39.85, descriptive | 263/279 vs 242.90, **inconclusive** (−0.95 to +11.7 points) | [#1591](w01-rhythm-template.md) |
| Peers also matched on the last gap before the trigger | not tested | 62/64 vs 60.33, too little room to decide | open [#3285](https://github.com/DenisSergeevitch/whales2human/pull/3285), same owner |
| 100 ms indicator added to a stopping model that sees the gap | (training split) | −0.050 and +0.026 bits per coda, both intervals include zero | [T-1177](../failed/w01-count-clock.md) |
| Advance warning, one or two clicks before the last mark | 49.45% vs 14.87% counting | 19.58% vs 21.01% counting | [#223](../failed/advance-warning.md) |
| Exactly one click left | 34 of 54 vs 7.83 | 38 of 129 vs 73.17 | [F03](../failed/one-click-left.md) |

Three more samples ([W01](../../discoveries/closing.md#what-happened)). The Caribbean 154/162 adds May 2018 (4/4) and the birth encounter to Dominica. The birth encounter ([S05](../../SOURCES.md#s05-birth-encounter)) supplies over half of it: 79/84 and 72/76 vs 42.17, one encounter, automatic annotation. Galápagos 2023 ([S03](../../SOURCES.md#s03-galapagos-codas)) gives 10/13 and no matched case.

## What held

All of this is on annotated rows, and mostly on the recordings that W01 was built on.

- **The forecast reproduces on the same recordings.** Another annotation of the Dominica tags gives 49/51 vs 31.17 ([T-78](../../discoveries/closing-retagged.md)), but 88.8% of that excess comes from comparisons shared with the first table ([#1187](../../experiments/w01-overlap.md)). Two separately written programs give every published count, the second without May 2018, and by date the matched gain is unlikely to be chance (p .016 in each ocean). The same page calls counting alone a strong rival in the Pacific ([T-1847](../../experiments/claims-multiplicity/README.md)).
- **It survives one use per row and small timing errors.** With every row used once the forecast side still has more endings: +4 to +11 off Dominica, where 2 March 2015 alone can give a tie ([T-843](disjoint-peers.md)), and +6 to +10 in the Pacific, where one pair carries the minimum without the two field efforts ([closing-disjoint](../../discoveries/closing-disjoint.md)). The most damaging 1 ms move of one click per Pacific date leaves 11.29 of 15.53 percentage points ([T-691](pivot-stress.md)).
- **It finds ends, not starts.** Read backwards, 55 long Pacific calls give 2 endings instead of 30. But 24 of the 30 forward hits fall on the last click ([#1299](w01-both-ends.md)).
- **Long gaps sit at the end of rows, not anywhere.** Rotating the later gaps of each call gives 11.96 expected against 68 of 70 observed off Dominica, and 13.85 against 31 of 31 in the Pacific ([closing-gap-order](../../discoveries/closing-gap-order.md)).

## What fell, or did not pass

- **"Exactly one click left."** It reverses in the Pacific: 38 of 129 against 73.17 ([F03](../failed/one-click-left.md)).
- **Extra warning before the last click.** Off Dominica 49.45% against 14.87% by counting, in the Pacific 19.58% against 21.01% ([#223](../failed/advance-warning.md)). Adding one final mark to at least 28 calls of both regions, or to 41 of 354 Pacific calls alone, would close the 29.877 points between Dominica and the Pacific. Nobody has measured how many marks are missing ([#1700](w01-tail-omission.md)).
- **Early timing in short Hellenic codas.** A separate catalogue test at click three gave AUC 0.6288 against 0.5000 for four versus five or more marks, with an interval crossing chance. The result is conditional on reaching four marked clicks. [T-2681](s782m-opening-length.md)
- **"The 100 ms cut-off carries information of its own."** A stopping model that already sees the gap's length gained −0.050 and +0.026 bits per coda from it, and the sign flips with the ridge setting and with the way the gap is written ([T-1177](../failed/w01-count-clock.md)). The advantage over peers is there for limits from 70 to 200 ms ([T-1847](../../experiments/claims-multiplicity/README.md)).
- **"It beats peers in every clan."** It ties in Rapid-Increasing, 17/18 vs 17.00. Outside Galápagos 2013 (Palindrome) and Ogasawara 2007–2008 (Short) everything scores 64/66 vs 64.00 ([W01](../../discoveries/closing.md#could-a-listener-just-count-clicks), [T-46](../failed/clan-shared-ending.md)). In codas of 12 or more clicks Palindrome ties at 9/9 vs 9.00 and Short gives 5/9 vs 1.00 ([T-193](../../discoveries/closing-clan-ceiling.md)).
- **"The slowdown adds to the rhythm so far."** Not shown. Against other-year peers with the most similar rhythm the Pacific excess is +7.2 points with an interval that includes zero, and 92 of the 93 forecasts with the closest peers cannot miss ([#1591](w01-rhythm-template.md)). A rising order of the gaps before click nine raised the average error, verdict inconclusive ([#1500](w01-prefix-rise.md)). The previous coda of the recording gave +0.114 and +0.143 bits per coda, both intervals include zero, and three codas carry the gain ([#1942](w01-previous-template.md)).
- **"The pace returns after the long gap."** Predicting a full return lost to a halfway return on all 28 dates, and repeating the long gap did best ([#1356](../failed/w01-immediate-return.md)).
- **"A missed or shifted click does no harm."** Hiding click ten adds 16.03 false alarms per 100 opportunities, where the plan allowed five ([#786](../failed/w01-missed-tenth.md)). Rounding click times to a 10 ms grid moves the trigger click for some clock origin in 18 of 74 Dominica forecasts; the plan allowed one in ten. Only one forecast can turn from right to wrong ([T-826](../failed/closing-clock.md)).
- **A limit on the next-start comparison.** [One warning per B interval](../failed/w01-entry.md) caught 8 of 20 marked starts on reused Dominica dates. Click nine caught 13, all that any available click could cover in two seconds. A new test needs starts that later clicks alone can reach.
- [A cross-release audit](w01-next-role-transfer.md) recovered the same next start in 10/12 screened opportunities. Both releases scored 3/10 at the slowdown versus 6/10 at click nine. The same recordings supply both scores.
- **A listener reacting to the cue: nothing found, little tested.** Another voice did not start sooner after a trigger, on 34 scored triggers ([T-463](../failed/w01-listener-start.md)). For the tag wearer there is an evidence gap: 17 scored triggers where 24 were needed, 13 or 12 with attachment checks ([T-2553](../failed/w01-focal-listener.md)). A slower last gap made the forecast of another voice's start within 2 s slightly worse ([T-240](../failed/final-slowdown.md)). No other voice started inside the still-open gap in 68 warnings, which at 1.5 s of total exposure says nothing ([#1915](../../experiments/w01-preconfirmation.md)).

## Does the whale stop, or was the row cut?

This is the strongest rival, and it is **open**. The rows below are what is known about it.

| Evidence | Result | What it can say |
| --- | --- | --- |
| Sound of 16 forecasts, one tag, 2 March 2015 ([T-2698](ending-sound.md)) | In 15 the marks end where the caller does, for half a second at least. In one the caller clicks once more, **172 ms after the last mark**. In another an unmarked click splits the 205 ms gap into 93 and 112 ms. The forecast is right in all 16 either way | One of the days on which W01 was chosen. Both unmarked clicks are in the 2 calls of other whales, none in the 14 of the tag wearer; none in 14 still allows up to 19% |
| Half a second after 18 forecasts in clips ([#619](post-ending-audio.md)) | No peak passed the similarity rule | No verdict: 20 were needed, and the rule found known clicks in only 13 of 18 |
| Rows less than 600 ms apart joined ([#107](moved-boundary.md)) | Dominica gain +18.33 from +19.33 | No verdict: the planned control could not pass |
| Same dates, other annotators ([T03](endings.md#one-click-left-or-nineteen)) | S01 line 1362 ends one click after the trigger. After 503 ms 18 more clicks follow. S19A line 1347 puts all 39 in one row, and the same forecast misses with 19 left | One call where the hit depends on the cut |
| Dominica marks without row labels ([T-2902](../failed/closing-as-cut.md)) | A cut allowed just before the long gap finds 79 of 115 marked ends, a cut that must follow it 43. In 40 of 95 decisions the long gap already crosses the marked end | W01 forecasts inside a call that someone has already cut out |
| One missed click making the gap ([#1941](../../experiments/w01-missed-click-results.md)) | Without the 56 Pacific forecasts that fit one, 113/119 vs 95.83 remains | Little room to fail: this removes none of the 53 matched forecasts in the two field efforts that carry the advantage. Several missed clicks stay open |
| Next row of the same label ([#222](../../experiments/ending_silence_audit_s01.md)) | After Dominica hits it comes after 0.965 of the usual wait (median of 19 units, 0.712 to 1.781) | No longer pause after the ending is shown |

**In raw sound the rate depends on who cuts the trains.** Two planned rounds on raw audio were inconclusive ([T-1564](blind-audio-w01.md)). Post hoc, on two Hawaii dates, 21 of 39 forecasts had at most two more clicks in the next second, against 14.7% for shuffled gaps, but 34 of the 39 come from one date and another program's clicks; single-channel Caribbean audio gave 0/15. In Gulf runs cut by a program 15 of 31 were right. The authors do not claim it, because the gain comes from runs no judge accepted ([T-1765](gulf-codas.md)). The open [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250) counts one caller at a time in the same Gulf source and reports at most two more clicks in 795 of 846 calls, 22 per 100 more than counting (13 to 29). It gives no verdict for the Pacific Islands.

**The forecast and its peer need the same follow-up.** Reader 2 in [T-4515](s08-causal-6ch-w01.md) can stop before late arrivals after an ordinary click. [A planted check](../../experiments/w01-r2-coverage/README.md) counted three vs zero after the two kinds of click, where equal one-second windows count three each. T-4515 had no matched peers, so its Hawaiian verdict remains underpowered.

On the Hawaiian array, the [T-4515 reader audit](../../experiments/s08-reader2-channel-support/README.md) found identical continuation counts on synthetic inputs carrying the same beam sum with three phones or one. Confirming a continuation at the seeded bearing requires evidence from the component channels.

A [clock audit of T-3250](../../experiments/w01-seed-deadline/README.md) found that 68 of 1,226 nominally timely Gulf second-reader forecasts credit a trigger before the nine-click seed was available. Another 131 are within the rounding band. The live test needs actual emission timestamps as well as trigger arrivals.

**Hunting clicks are the other comparison.** Off Dominica the 100 ms limit is right in 91% of hunting buzzes against 52% by counting, mostly because the release ends a buzz at the first gap of 0.2785 s; off Norway it did not pass, and the form in units of the whale's own pace passed in neither place ([T-2436](ending-without-listener.md)). [T-3316](hunting-rows.md) takes up what that page left open. At the same click, time and pace W01 is right in 46% of 83 hunting rows and in 93% of calls, 47 points apart (25 to 73). It is exploratory, no person has checked it, and it names missed clicks and different whales and seas as rivals. If it stands, W01 is more than the way any quick row of clicks stops. It would not show that the caller of a coda stops. Does a far microphone make the difference? Laid into the sound of the Gulf and read by the program of #3250, the same hunting rows still end otherwise than calls, by 45 points (25 to 65). So clicks that the microphone misses are not the reason, if hunting whales stay about as loud after the gap ([T-4390](hunts-in-sound.md)). The rows of the Gulf were then read again for whales that go on louder or fainter just after the end. Lost hunts alone do not explain the difference either, if the whales get 10 or 20 dB louder, or 10 dB fainter in the same voice ([T-5015](after-the-end.md)). Clicks that the lists of the tags miss stay a rival. [T-3287](buzz-ends-in-sound.md) reports that 45 sea-floor buzzes slow down less steadily than long calls.

**Check positions as well as times.** A later [test of the T-3287 controls](../failed/before-last-gaps.md) found the three needed peak times within 2.1 ms in 21 of 28 endings. Only four retained all three positions counted from the last mark. This limits comparisons aligned on an ending. W01 itself was not retested.

## What contradicts what

1. **The matched peers against the stopping model.** W01 beats its peers by +17.83 in the Pacific, while T-1177 finds that the 100 ms cut-off adds nothing beyond the gap's length. [The calculation below](#new-calculation-does-the-gap-length-explain-the-matched-peer-advantage) scores the same peers with that model. **Undecided**: the size of the model's answer changes with its settings, and the peers already differ from the forecasts before the trigger.
2. **Short codas against long ones.** Every Pacific forecast in a coda of 11 clicks or fewer is a hit by arithmetic, 222/222. With codas and peers of 12 or more clicks only, Dominica keeps 49/51 vs 30.00 but the Pacific gives 18/22 vs 13.33, inconclusive ([T-184](../../discoveries/closing-ceiling.md)).
3. **Two Dominica tables, one set of calls.** T-78 says the result reproduces. [T-3100](w01-coda-support.md) finds no matched forecast in either table that uses only calls of its own release: all 105 comparisons rest on shared or unresolved events. So T-78 checks the annotation and is not a second sample.
4. **Order against a smooth cut.** Rotating the gaps loses almost every hit ([closing-gap-order](../../discoveries/closing-gap-order.md)). But a rule that sees the whole call and cuts it where successive gaps change least recovers all 68 hits and both misses, and the same on later dates ([T-926](../../discoveries/smooth-cut.md)). The rotation test therefore cannot tell an ending from a smooth cut.
5. **Whose clicks follow the gap?** By pulse spacing this is inconclusive: none of 30 focal events had a tail more than 0.10 ms from the caller and 1 of 17 others did, but a companion lies that close in 26 of the 30 ([closing-voice](closing-voice.md)). By their shape the clicks after the gap are the caller's in all 16 forecasts with stereo sound, and in the 14 of the tag wearer by direction too ([T-2698](ending-sound.md)).

## New calculation: does the gap length explain the matched-peer advantage?

[Plan](../../experiments/w01-peer-model-plan.md) committed before scoring · [scorer](../../experiments/w01_peer_model.py), [output](../../experiments/w01-peer-model-output.txt) · post hoc: [terms](../../experiments/w01_peer_model_posthoc.py), [output](../../experiments/w01-peer-model-posthoc-output.txt); [settings](../../experiments/w01_peer_model_posthoc2.py), [output](../../experiments/w01-peer-model-posthoc2-output.txt) · separately written recounts: [split B](../../experiments/w01_peer_model_check.py), [output](../../experiments/w01-peer-model-check-output.txt); [the rest](../../experiments/w01_peer_model_check2.py), [output](../../experiments/w01-peer-model-check2-output.txt)

**This is a re-check on spent rows.** [T-1177](../failed/w01-count-clock.md) fitted the same models to the same 354 Pacific codas (56 dates, 1985–2014) and 115 Dominica codas (five of the seven development dates). [#1591](w01-rhythm-template.md) asked whether the slowdown adds to the rhythm so far on 279 of the same 285 forecasts and was inconclusive. New here is only that T-1177's model scores W01's own matched forecasts and peers: 129 on 28 Pacific dates, 54 on five Dominica dates.

For each matched forecast and each of its peers I took the models' probability of at most two more clicks at the trigger click. **R2** sees click number, opening pace, the previous gap, recent tempo and the elapsed time before and through the current click, so it sees the current gap without any threshold. **R1** is R2 without the current gap. **W** is R2 plus the 100 ms indicator. The model's expected excess is the forecast's probability minus the mean of its peers' probabilities, summed. Split B decides.

| Split | Matched | Observed excess | R1 expects | R2 expects | W expects | R2 share (95%, by year or date) | Observed − R2 (95%) |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| **B. Pacific, leave one year out** | 129 | +17.83 | +15.55 | +27.50 | +41.37 | 1.542 (1.002 to 6.286) | −9.66 (−24.33 to −0.09) |
| A. Dominica → Pacific | 129 | +17.83 | +18.34 | +26.07 | +50.17 | 1.462 (0.804 to 6.935) | −8.23 (−26.96 to +4.82) |
| D. Pacific → Dominica | 54 | +19.33 | +9.08 | +10.84 | +16.42 | 0.561 (0.386 to 0.959) | +8.49 (+0.09 to +18.64) |
| D′. as D, rows 2494 and 2496 removed | 52 | +18.17 | +8.90 | +10.49 | +15.84 | 0.577 (0.409 to 0.959) | +7.68 (+0.09 to +18.03) |

**Verdict by the planned rules: partial, undecided, and it sits on the edge.** "Accounts for" needed a share of at least 0.75 and an interval of observed − R2 that includes zero. The share is 1.542, and the interval ends just below zero. The rules did not foresee a model that expects more than was observed.

- **Another random seed can flip it** (post hoc). With seeds 0 to 999 in place of the planned one, 133 of 1,000 put the upper end at or above zero, and the rule would then read "accounts for". Listing every possible draw of the nine years, with no seed, gives −23.99 to −0.07: still undecided ([output](../../experiments/w01-peer-model-posthoc2-output.txt)). [T-2442](../../experiments/random-start/README.md) found the same kind of luck in one planned verdict of this project.
- **So can the ridge** (post hoc). R2 expects +37.57 at ridge 0.1, +20.55 at 3, +15.05 at 10 and +8.67 at 100. At 3 and 10 the rule would read "accounts for". With the same gap written as a ratio R2 expects +38.22. [T-1177](../failed/w01-count-clock.md) had already warned that its result depends on both choices ([output](../../experiments/w01-peer-model-posthoc2-output.txt)).
- **Split A, which does not decide, would read "accounts for"** by the same rule ([output](../../experiments/w01-peer-model-posthoc2-output.txt)).

What can be said:

- **The planned balance control fails.** R1 never sees the current gap, yet it expects +15.55 of the +17.83. The plan said to report this before reading R2. The peers differ from the forecasts before the trigger gap, so "expected from peers" is not a pure counting baseline ([output](../../experiments/w01-peer-model-output.txt)).
- **How they differ** (post hoc). The forecasts were already slowing down. Their last gap before the trigger averages 87.4 ms against 73.5 ms for their peers in the Pacific, longer in 114 of 129, and 81.6 against 63.3 ms off Dominica, longer in 51 of 54 ([output](../../experiments/w01-peer-model-posthoc2-output.txt)). [#3285](https://github.com/DenisSergeevitch/whales2human/pull/3285) reports the same from its Pacific pairs.
- **In the Pacific the peers show no advantage beyond R2 at the planned setting.** Its size is not stable, see above. The current gap itself adds +11.94 of R2's +27.50 ([output](../../experiments/w01-peer-model-posthoc-output.txt)). The remainder of −9.66 can be written as two terms: R2 is too low by +10.42 at the forecasts and by +20.09 at the peers. That is arithmetic. What causes it is not known.
- **Off Dominica the answer depends on where the model is fitted** (table below). *The first version said that the Dominica advantage is larger than the model expects. That holds for the planned Pacific fit and for one other of the seven settings below. It is withdrawn as a statement about Dominica.*
- **Descriptive only.** Outside Galápagos 2013 and Ogasawara 2007–2008 the observed excess is +1.67 and R2 expects +16.01 ([output](../../experiments/w01-peer-model-output.txt)). 74 of the 129 cases have only calls of at most 11 clicks, so their excess is zero by arithmetic, while R2 expects +13.59 there ([output](../../experiments/w01-peer-model-posthoc2-output.txt)). Both splits look at the outcome.

| Dominica peers, observed +19.33 (post hoc, [output](../../experiments/w01-peer-model-posthoc2-output.txt)) | R1 expects | R2 expects | R2 share | Observed − R2 (95%, exact by date) |
| --- | ---: | ---: | ---: | --- |
| Fit on the Pacific (split D) | +9.08 | +10.84 | 0.561 | +0.09 to +18.64 |
| Fit on the other Dominica dates | +16.43 | +16.65 | 0.861 | −1.63 to +8.97 |
| Fit on the Pacific and the other Dominica dates | +12.31 | +14.13 | 0.731 | −0.40 to +10.82 |
| Fit on the Pacific, gap written as a ratio | | +14.35 | 0.742 | −0.54 to +10.67 |
| Fit on the other Dominica dates, gap written as a ratio | | +26.17 | 1.353 | −22.63 to +3.51 |
| Fit on the other Dominica dates, ridge 0.1 | | +18.31 | 0.947 | −3.23 to +5.75 |
| Fit on the other Dominica dates, ridge 10 | | +14.21 | 0.735 | +0.17 to +11.49 |

Two of the seven R2 settings leave a remainder above zero. Within Dominica R1, without the current gap, already expects 85% of the advantage. Limits: five dates, all used to choose W01; 2015-03-02 holds 36 of the 54 forecasts, and the model that scores it learns from only 58 codas.

**Limits of the whole calculation.** The bootstrap does not refit the models, and the share intervals leave out draws with no observed excess (52 of 9,999 in B, 4 in D). Neither is counted in the intervals. Ogasawara 2007 and 2008 count as two years though they are one field effort; as one group the exact interval is −23.54 to −0.66. S02 rows 19537 and 19539 agree within 0.029 ms at every gap; without one of them it is −23.72 to −0.08 ([output](../../experiments/w01-peer-model-posthoc2-output.txt)). The two recounts read the tables themselves and share no code with the scorer. They repeat every excess and every exact interval of the two tables and of the ridge range; the first one uses the planned seed too, so it could not show the seed dependence. The seed count, the gap lengths before the trigger, the split by short calls (+13.59) and the two checks in this paragraph are not in them, but the second reviewer's own program, which is not in the repository, gave the same values to rounding.

**What this changes:** the plan's claim that the two Pacific pages simply agree is **not established**, and neither is the opposite. The peers are too unlike the forecasts before the trigger, and the model's answer moves too much with its settings, to settle it on these rows.

## Recordings already spent on this question

Do not use these to test a rule that was chosen after reading this page.

| Source | What is spent |
| --- | --- |
| [S01](../../SOURCES.md#s01-dominica-dialogues) and [S19A](../../SOURCES.md#s19a-retagged-deployment) | All 13 S01 dates. W01 was chosen on the seven development dates (2014-04-16, 04-24, 04-29; 2015-03-02, 03-19, 03-26, 03-31). On the six later dates W01's ending has been scored too, 15 of 16 right ([T-93](../../discoveries/ending-2005-2012.md), [T-926](../../discoveries/smooth-cut.md)). |
| [S02](../../SOURCES.md#s02-pacific-codas) | All 354 eligible codas on 56 dates, 1985–2014, in most of the pages listed below. |
| [S03](../../SOURCES.md#s03-galapagos-codas), [S04](../../SOURCES.md#s04-may-recordings), [S05](../../SOURCES.md#s05-birth-encounter) | All of them: 18, 12 and 96 eligible codas ([W01](../../discoveries/closing.md#what-happened)). |
| [S07](../../SOURCES.md#s07-wham-clips) clips | The endings in the clips joined to the Dominica table ([#619](post-ending-audio.md), [T-2698](ending-sound.md)). |
| [S08](../../SOURCES.md#s08-hawaiian-array), [S62R](../../SOURCES.md#s62r-remote-codas) | Hawaii: 14 dates in round 1, 6 in round 2, and 65 minutes of 2017-07-19. S62R: 18 and 14 files ([T-1564](blind-audio-w01.md)). |
| [Gulf of Mexico](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) | 40 hours of 2018 ([T-1765](gulf-codas.md)), and more in the open [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250), which also covers Pacific Islands recorders. |

**These look usable and are not.** Tables capped at 10 clicks cannot produce a miss: `DominicaCodas.csv` ([T-93](../../discoveries/ending-2005-2012.md)), S28M ([T-28](../../discoveries/fourth-click-new-encounters.md)) and S782M ([T-1177](../failed/w01-count-clock.md)). S28V goes up to 12 clicks and could miss only in a 12-click coda with the trigger at click nine; it has five eligible ones, and none triggered ([T-1177](../failed/w01-count-clock.md)). The Watkins tapes have not been scored for W01, because they hold too few clean openings: 1 in the four-channel cuts ([#1680](../../experiments/w01-watkins-gap/README.md)) and 7 on 17 whole tapes ([#2762](../../experiments/watkins-masters/README.md)), where 45 were asked for. In the click tables of the whole tapes 20.3% of the source tracks carry the timing of an echo or second pulse of another track ([T-2952](watkins-crosspulse-ghosts.md)).

## The next test that would help most

**1 January 2027 update** · @Billibonk with OpenAI Codex · [#5518](https://github.com/DenisSergeevitch/whales2human/pull/5518). [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250), listed as open in the December review below, has merged. A [comparison on its Gulf rows](../failed/late-warning.md) now matches the preceding gap and earlier tempo from click 12 on. At most two clicks remained more often after the wide gap. One or two remaining clicks showed no reliable excess. The two programs could not reliably link the same instants. Independent assignment of the clicks and end still matters.

**In sound that goes on past the end, does the caller stop after the long gap more often than in calls that had slowed just as much before it?**

- **Recordings:** outside the table above, one caller at a time. The sound sets the end, for example no further click of that caller for one second. Whoever sets it does not know the rule. Planted clicks show that a click after the end would be found.
- **Rule:** W01 unchanged, or R2 as fitted in [T-1177](../failed/w01-count-clock.md) on S01 and S02 together (elapsed-time form, ridge 1), fixed beforehand. Either may win, as the plan of this page said.
- **Cases:** forecasts issued at click 12 or later, which is known at the time. There the peers were right in 30.00 of 51 and 9.33 of 17, so the rule can lose. At clicks 9 to 11 they were right in 95.83 of 112 ([T-184](../../discoveries/closing-ceiling.md)).
- **Peers:** W01's, and also with the last gap before the trigger within 10 ms. That gap is where the published peers differ.
- **Size:** 27 of the 115 Dominica openings and 4 of the 354 Pacific ones give such a forecast with such a peer ([output](../../experiments/w01-peer-model-posthoc2-output.txt)). [#1680](../../experiments/w01-watkins-gap/README.md) asked for 20 matched forecasts, on four dates or more. At the Dominica rate that is about 85 clean openings. Pacific codas rarely give one.
- **Outcome:** an advantage over those peers with an interval above zero by encounter would speak for a stop. An advantage that is gone once the sound sets the end would speak for the cut.

*The first version also required W to beat R2. That is another question, whether exactly 100 ms is special, and it is out of reach: the gain T-1177 saw, 0.026 bits per coda, would need about 980 dates, and even 0.1 would need 67 (post hoc, normal approximation, [output](../../experiments/w01-peer-model-posthoc2-output.txt)).* The open [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250) comes closest to this test. Its text compares with counting and names no match on the last gap.

## Open pull requests on this question

As read on 26 December. They are not merged, and their numbers are theirs.

| Pull request | What it reports |
| --- | --- |
| [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250) @Tenischev | W01 in raw sound, one caller: 795 of 846 in the Gulf, no verdict for the Pacific Islands. |
| [#3316](https://github.com/DenisSergeevitch/whales2human/pull/3316) @sergey-nechaev | 46% in hunting rows against 93% in calls at the same click, time and pace. |
| [#3287](https://github.com/DenisSergeevitch/whales2human/pull/3287) @maksim201242 | 45 sea-floor buzzes slow down less steadily than long calls planted into the same sound. |
| [#3285](https://github.com/DenisSergeevitch/whales2human/pull/3285) @aklto | Repeats the pairs without reuse. With the last gap before the trigger matched too, 62/64 vs 60.33, +1 to +2 in 41 pairs: not excluded, not shown. |
| [#3261](https://github.com/DenisSergeevitch/whales2human/pull/3261) @aklto | Birth encounter: the 100 ms cut-off over a frozen R2 gave no detectable gain. |
| [#3284](https://github.com/DenisSergeevitch/whales2human/pull/3284) @aklto | A slowdown relative to the coda's own pace, against counting: better in the Caribbean, worse in the Mediterranean, inconclusive. |
| [#3258](https://github.com/DenisSergeevitch/whales2human/pull/3258), [#3275](https://github.com/DenisSergeevitch/whales2human/pull/3275) @aklto | Do marked calls end where the clicks fade? A level test on S62R, too few slowed endings to tell, and a two-tag test without a verdict. |
| [#1997](https://github.com/DenisSergeevitch/whales2human/pull/1997) @SeiOkami | A tempo feature in a stopping model. |
| [#154](https://github.com/DenisSergeevitch/whales2human/pull/154) @belenov-maker, [#206](https://github.com/DenisSergeevitch/whales2human/pull/206) @metravod | Nearby thresholds and start clicks with the same peers; annotation batch or clan as the rival. |

## Pages covered

Discoveries: [W01](../../discoveries/closing.md), [T-184](../../discoveries/closing-ceiling.md), [T-193](../../discoveries/closing-clan-ceiling.md), [closing-disjoint](../../discoveries/closing-disjoint.md), [closing-gap-order](../../discoveries/closing-gap-order.md), [T-78](../../discoveries/closing-retagged.md), [T-93](../../discoveries/ending-2005-2012.md), [T-201](../../discoveries/galapagos-cross-era.md), [T-926](../../discoveries/smooth-cut.md), [T-28](../../discoveries/fourth-click-new-encounters.md).
Open: [T03](endings.md), [T-1564](blind-audio-w01.md), [T-1765](gulf-codas.md), [closing-voice](closing-voice.md), [T-2698](ending-sound.md), [T-2436](ending-without-listener.md), [#107](moved-boundary.md), [#619](post-ending-audio.md), [#1299](w01-both-ends.md), [T-3100](w01-coda-support.md), [#1500](w01-prefix-rise.md), [#1942](w01-previous-template.md), [#1700](w01-tail-omission.md), [T-2952](watkins-crosspulse-ghosts.md), [T-843](disjoint-peers.md), [#7](may-boundaries.md), [T-691](pivot-stress.md), [#1591](w01-rhythm-template.md), [T-833](blind-view.md), [T-2824](one-date-out.md).
Failed: [T-1177](../failed/w01-count-clock.md), [#223](../failed/advance-warning.md), [T-46](../failed/clan-shared-ending.md), [T-240](../failed/final-slowdown.md), [F03](../failed/one-click-left.md), [T-2553](../failed/w01-focal-listener.md), [#1356](../failed/w01-immediate-return.md), [T-463](../failed/w01-listener-start.md), [#786](../failed/w01-missed-tenth.md), [T-2902](../failed/closing-as-cut.md), [T-826](../failed/closing-clock.md), [#183](../failed/overlap-audit.md).
Records: [T-1847](../../experiments/claims-multiplicity/README.md), [second view](../../experiments/second-view/README.md), [T-2442](../../experiments/random-start/README.md), [#1187](../../experiments/w01-overlap.md), [#1941](../../experiments/w01-missed-click-results.md), [#1680](../../experiments/w01-watkins-gap/README.md), [#2762](../../experiments/watkins-masters/README.md), [#1915](../../experiments/w01-preconfirmation.md), [#222](../../experiments/ending_silence_audit_s01.md).

Five of them are not described above. A pulse search after the four May forecasts found no clear third click but also missed a known continuation ([#7](may-boundaries.md)). Two birth rows count one ending twice; without shared clicks the birth gives 74/79 and 69/73 vs 38.83 ([W01](../../discoveries/closing.md#what-happened), [#183](../failed/overlap-audit.md)). Choosing between two tag views from the first gaps only leaves 71/74 and 52/54 vs 32.67 as they are ([T-833](blind-view.md)). Without 2 March 2015 the Dominica comparison has 18 cases, 17 right against 11.2 expected, too few for a rule that wants 30 ([T-2824](one-date-out.md)). Galápagos codas of 2023 are shorter than those of 1978–2014: 69.87% against 5,008 of 10,959 have at most five clicks ([T-201](../../discoveries/galapagos-cross-era.md)).

Counts quoted from other pages were read there and not recounted, except 123/129 vs 105.17, 52/54 vs 32.67 and 50/52 vs 31.83, which the scorer reproduces.

## Corrected after review, 26 December

Two reviewing agents read this page, the second one independently of the first. No number from the frozen run changed, and the verdict stays partial, undecided. Replaced claims, in case someone relied on them:

- *"No click of the caller was found after a forecast end."* Wrong. [T-2698](ending-sound.md) found one 172 ms after the last mark. The two unmarked clicks were also described as clicks of other whales without saying that they are the callers' own.
- *"The gap is not one unmarked click."* Too strong. T-2698 has one such gap, and the count behind the claim was Pacific only with little room to fail ([#1941](../../experiments/w01-missed-click-results.md)).
- *The Dominica advantage is larger than the model expects.* It depends on the fit: only two of seven settings, the planned Pacific fit among them, leave a remainder above zero, see [the table above](#new-calculation-does-the-gap-length-explain-the-matched-peer-advantage).
- *"The negative remainder is a calibration difference, not evidence about the gap."* The split into two terms holds for any remainder and shows no cause.
- *"A forecast reaches the matched elapsed time with a long last gap, so its run before was faster."* A guess, and the wrong way round: their last gaps before the trigger were already longer.
- *"A fair peer comparison would match on R1's features."* It had been tried, on all earlier gaps in [#1591](w01-rhythm-template.md) and on the last one in #3285. The first version listed #1591 without its result.
- *"S28V cannot produce a miss."* It could, see [T-1177](../failed/w01-count-clock.md).
- *"You can read this page instead of the 38."* Seven of them had no result here. All have one now, and 13 pages were added.
- *"Counted against all its tests, W01 stands"*, *"about 49–54% with their own detector"* and the claims that T-463 used the later Dominica dates and that Watkins tapes were scored did not match their pages.
- From the first review: *the gap's length "predicts all of the peer advantage and more"* and *the two Pacific pages "do not contradict each other"* went beyond an undecided verdict.

[Inputs and credit](../../SOURCES.md) · [Log](../../LOG.md) · [Participation rules](../../AGENTS.md)
