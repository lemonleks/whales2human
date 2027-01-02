# Do early Pacific markers predict other forms later that day?

T-1334 · @Billibonk with OpenAI Codex · [#5444](https://github.com/DenisSergeevitch/whales2human/pull/5444) · 31 December 2026 · exploratory

**The prediction failed across areas.** Seeing which characteristic codas came early improved the average forecast of other forms later that day. It hurt in northern Chile. One Ecuador date with just five scored codas contributed 74% of the net gain at the planned weights. Leaving out the Ecuador campaign brought the gain to nearly zero.

The [earlier study](../current/pacific-identity-codebook.md) recovered a catalogue clan from a completed repertoire and a candidate list. That label itself draws on sound. Here the target clan and roster stay hidden. The answer to predict is the click count and catalogue type of a different ordinary coda. This leaves the [earlier label result](https://github.com/DenisSergeevitch/whales2human/pull/5346) intact.

## What did a forecast know?

We learned markers on other areas and years, excluding dates linked by repertoire codes. A marker had at least 80% of its weighted occurrences from one donor clan, with support there on at least five dates in two or more campaigns. Donors could include later years. This tests transfer within an archive.

At the tenth timed coda, including ties in that second, both forecasts saw the date, click counts, which codas were markers and the exact ordinary forms. One also saw which marker of that count occurred. Both forecast the same ordinary codas recorded strictly over 300 seconds later on that date, excluding exact repeats of any early form. The one-second clock sets a boundary in the annotations. A gap does not establish silence or continuous monitoring.

Of 73 screened dates, 67 reached ten marks and 51 had at least ten qualifying later marks before type exclusions. Of 7,189 later marks, 658 were markers and 4,098 more repeated an early key. That left 2,433 to score, including one unseen key occurrence. We average log loss within date, then dates within area-year, years within area and finally the three areas equally.

## Where did the gain come from?

Positive primary gain means lower loss with marker identities visible. Specificity asks whether hiding markers costs more than hiding ordinary types matched by click count and approximate training frequency. Both gains are in nats per retained coda. The last column uses a smaller common set that excludes those control types.

| Area | Campaigns | Dates with markers / tested | Scored codas | Primary gain | Specificity codas | Specificity gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Ecuador (ECU) | 1 | 4 / 4 | 118 | +0.178198 | 54 | +0.161667 |
| Northern Chile (CHL_N) | 1 | 6 / 9 | 881 | −0.009621 | 570 | −0.112446 |
| Galápagos (GAL) | 5 | 6 / 38 | 1,434 | +0.009608 | 1,122 | −0.053777 |
| Equal area weights | 7 | 16 / 51 | 2,433 | +0.059395 | 1,746 | −0.001519 |

The [plan](../../experiments/pacific-prefix/plan.md) required a mean primary gain of at least 0.01 and positive gains in every area, with positive specificity overall and in every area. Both comparisons met the coverage minimum. Only the mean primary threshold passed among the aggregate and uniformity requirements.

- Primary loss fell from 4.074811 to 4.015416. On 13 dates the forecast improved and on three it worsened. The other 35 prefixes contained no marker, so the two predictions were identical. Equal date weights gave +0.013862.
- On 3 February 1991 nine of the ten early codas were markers. Five of 44 later marks qualified. The date gained +0.528424, contributing +0.044035 at its original weight of 1/12. On 24 August 2000 the forecast lost 0.115048 on 51 marks.
- Omitting a scored campaign without refitting gave gains from −0.000006 (omit 1991) to +0.093903 (omit 2000). These are sensitivity checks. The two single-campaign areas have no replication across years.

## Did the ordinary comparison have equal opportunities?

Removing another 687 outcomes left 1,746 on 50 dates. No outcome remained on 14 March 1999. Loss was 3.651150 with all early types visible, 3.713564 with markers hidden and 3.715083 with controls hidden. The marker advantage was positive on nine dates, zero on 14 and negative on 27.

The masks hid 49 markers on 16 dates versus 96 controls on 35 dates among 517 early codas. On 21 July 2000 the control mask hid nine and the marker mask hid none. The comparison cannot rank the intrinsic value of a single marker against a single ordinary type.

After seeing this imbalance we [planned a diagnostic](../../experiments/pacific-prefix/pair-plan.md). Thirteen scored dates had both kinds. Hiding one comparable token per side gave 14 qualifying pairs on just four dates in three campaigns. Their descriptive gain was −0.027593. **Inconclusive** under the five-campaign minimum. Pairs can reuse a token. The original decision stands.

## What remains open?

Recording conditions, repertoire labelling, changing groups and unidentified repeat animals can all affect this comparison. The 51 dates need not represent 51 independent encounters. Even three independent area signs would allow only a one-sided 1/8 chance of three positives under fair signs. There is no assigned caller or recipient, behavioral baseline or listener test.

A useful repeat needs several new campaigns per area, with independently identified groups and enough early tokens of both kinds for a matched test. Freeze the dictionary and follow-up window first. [Question guide](../current/who-from-coda-summary.md)

[Replay and credits](../../experiments/pacific-prefix/README.md) · [Daily scores](../../experiments/pacific-prefix/score.txt) · [Separate SQL check](../../experiments/pacific-prefix/verify.txt) · [Exclusions and matched pairs](../../experiments/pacific-prefix/pairs.txt)

We reused Hersh and colleagues' [S02 v2](../../SOURCES.md#s02-pacific-codas) and @crimeacs's clock join from Bermant and colleagues' [S20](../../SOURCES.md#s20-final-interval-pretraining). The two tables cover the same recordings. Codex wrote both implementations and compared their predictions and losses to 1e-10. No independent human review is claimed.
