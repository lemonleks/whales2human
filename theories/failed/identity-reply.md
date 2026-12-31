# T-189 · Does an identity coda bring the other whale's next coda sooner?

**Retire this forecast.** Knowing that the caller had just produced the 1+1+3 rhythm did not help forecast when the whale it had been calling with would start its next coda. On seven development dates, adding the label changed the date-averaged error by **−0.0007 log10 units** (a slight loss). **349 of 1,000** within-recording label shuffles did at least as well. The fitted effect pointed the **wrong way** (slightly *later* replies after 1+1+3) in **all 7** folds. A 2023 encounter scored by an ICI-based label was flat (mean gain +0.0002 across 17 recordings, 9 of 17 positive). *Review correction:* that encounter's speaker numbers are reconstructed from timing and row order ([#159](https://github.com/DenisSergeevitch/whales2human/pull/159)), so it is reported only as an **annotation-consistency check**, not as independent recipient or transfer evidence. The earlier version called it an independent-encounter test. *Review correction (post hoc):* the scored exclusion screen was wider than the plan's. Under the plan's own rule the gain is −0.0005 (343/1,000 shuffles as good, 0/7 negative coefficients), and the forecast still fails ([details](#exclusions-reconciled)).

@Takexito · [#189](https://github.com/DenisSergeevitch/whales2human/pull/189) · [Frozen plan](../../experiments/identity-reply-plan.md) · [Replay](../../experiments/README.md#identity-coda-reply)

## The idea and its rival

Dominica's EC1 clan uses the five-click 1+1+3 rhythm as a clan identity coda ([Gero, Whitehead and Rendell 2016](../../SOURCES.md#s24g-identity-cues)). Clan-marking codas have been argued to act as symbolic markers ([Hersh et al. 2022](../../SOURCES.md#s02-pacific-codas)). If a 1+1+3 is a social signal to a listener, a whale that has just been calling might answer it sooner than other coda types.

The rival is shared activity. 1+1+3 codas could be concentrated in dense exchanges where every whale calls quickly regardless of what it hears. The baseline therefore uses only behaviour that had **finished** by the caller's last click (t0):

- the recipient's time since its own last coda ended;
- the recipient's last start-to-start interval;
- the caller's coda duration;
- whether the recipient's last coda was itself a 1+1+3.

The full model adds the caller's 1+1+3 label. The outcome is log10 of the time from t0 to the recipient's next coda start, scored up to 10 s.

The recipient is the other local role whose most recent coda had ended last before t0, at most 10 s earlier. Roles are local to a recording.

## Result by date

Leave one development date out ([S19A](../../SOURCES.md#s19a-retagged-deployment) labels and timing, one tag per [S01](../../SOURCES.md#s01-dominica-dialogues) development date). Mean absolute error is in log10 seconds. Gain = baseline − full, so positive values favour the identity cue. Coefficient is the fitted 1+1+3 term. Negative would mean faster replies.

| Tag (date) | Scored | Baseline | With 1+1+3 | Gain | Coefficient |
| --- | ---: | ---: | ---: | ---: | ---: |
| sw106a (2014-04-16) | 26 | 0.4969 | 0.5007 | −0.0038 | +0.0304 |
| sw114b (2014-04-24) | 14 | 0.2919 | 0.2943 | −0.0024 | +0.0254 |
| sw119b (2014-04-29) | 7 | 0.2350 | 0.2349 | +0.0001 | +0.0223 |
| sw061b (2015-03-02) | 555 | 0.3054 | 0.3049 | +0.0005 | +0.0189 |
| sw078a (2015-03-19) | 71 | 0.2897 | 0.2898 | −0.0001 | +0.0236 |
| sw085a (2015-03-26) | 158 | 0.2688 | 0.2687 | +0.0002 | +0.0096 |
| sw090b (2015-03-31) | 78 | 0.2707 | 0.2698 | +0.0009 | +0.0127 |
| **Equal dates** | **909** | | | **−0.0007** | **0/7 negative** |

The plan required all four of the following. All four failed. (This table uses the conservative exclusion screen that was scored. The plan's own, narrower rule is a post hoc sensitivity [below](#exclusions-reconciled): there (b) passes with 5/7 dates, and (a), (c) and (d) still fail.)

- (a) A positive gain above the shuffle 95th percentile. The 95th percentile was +0.0010, and the observed gain was −0.0007.
- (b) A positive gain on at least 5 of 7 dates. Observed: 4.
- (c) A negative coefficient in at least 5 folds. Observed: 0.
- (d) Survival without 2 March 2015. Dropping sw061b from **training and testing** and refitting over the other six dates gave −0.0015, with 2/6 positive and 1/6 negative coefficients. 360/1,000 shuffles did at least as well.

The size of the effect is negligible either way. A coefficient of +0.02 log10 is about a 5% longer wait.

## Descriptive latencies by date

These are not forecasts. "Unknown" means no recipient coda was annotated within 10 s. The tables are partial annotations, so an unknown is **not** silence and is never scored as a non-reply. The annotated rate is scored / (scored + unknown).

| Tag | Coda rows | Scored 1+1+3 / other | Unknown 1+1+3 / other | Median s 1+1+3 / other | Annotated rate 1+1+3 / other |
| --- | ---: | ---: | ---: | ---: | ---: |
| sw106a | 105 | 5 / 21 | 6 / 10 | 2.563 / 3.578 | 0.455 / 0.677 |
| sw114b | 50 | 14 / 0 | 4 / 0 | 1.556 / NA | 0.778 / NA |
| sw119b | 94 | 4 / 3 | 4 / 3 | 2.572 / 2.772 | 0.500 / 0.500 |
| sw061b | 1,270 | 352 / 203 | 67 / 61 | 2.395 / 2.586 | 0.840 / 0.769 |
| sw078a | 182 | 53 / 18 | 20 / 1 | 2.487 / 2.492 | 0.726 / 0.947 |
| sw085a | 427 | 116 / 42 | 32 / 3 | 2.831 / 2.784 | 0.784 / 0.933 |
| sw090b | 295 | 55 / 23 | 23 / 10 | 2.911 / 3.532 | 0.705 / 0.697 |

Medians are shorter after 1+1+3 on five of six dates with both classes. The forecast nevertheless gains nothing once the recipient's own recency and pace are in the baseline. Pooled over dates, the mean log10 latency was actually **longer** after 1+1+3, at 0.3354 (n 599) versus 0.2996 (n 310). These are about 2.16 s and 1.99 s as geometric means. This pooled contrast is dominated by sw061b and is only a description. Medians and means disagree because the two latency distributions differ in shape, not by a simple shift.

**Bound on missing annotation.** Placing every unknown at the 10 s horizon is a bound, not an estimate of silence. Under that bound the gain was −0.0012, and the coefficient was negative in only 1/7 folds.

## Transfer and the 2023 annotation check

**Later dates, same archive.** The models were fitted once on all seven development dates. The 1+1+3 coefficient was +0.0228. Later dates qualified with at least 5 scored triggers of each class.

| Tag | 1+1+3 / other | Baseline | With 1+1+3 | Gain |
| --- | ---: | ---: | ---: | ---: |
| sw091b | 7 / 39 | 0.4011 | 0.4005 | +0.0006 |
| sw100b | 47 / 24 | 0.3034 | 0.3008 | +0.0026 |
| sw133b | 32 / 12 | 0.3942 | 0.3942 | +0.0001 |
| sw134a | 10 / 5 | 0.4159 | 0.4133 | +0.0026 |

sw097a (2 / 9) and sw115b (0 / 16) did not qualify. These small gains come from a model that predicts **slower** replies after 1+1+3. They therefore do not support the proposed direction. These dates were already scored for other questions, so this is a transfer check, not an unseen test.

**8 July 2023 ([S05](../../SOURCES.md#s05-birth-encounter)), annotation-consistency check only.** The plan treated this as an independent encounter. Open PR [#159](https://github.com/DenisSergeevitch/whales2human/pull/159) (data only, another contributor) shows that S05 `SegmentWhale` numbers are reconstructed from timing and row order rather than independent speaker identities, and withdraws the birth encounter as recipient evidence. Our own S05 rows are consistent with that. Start times carry repeating decimals (for example 310.149310833333 s), and near-identical codas sit on different segment numbers a few ms apart (CETI23-288 rows 3361–3362). A "caller" and "recipient" here may therefore be one whale or one coda on two tracks. This run checks only whether the development-fit model behaves the same way on another annotation. It is **not** a test of a listener, and it cannot count toward the verdict in either direction. The encounter has a different year, recorder and annotation team, and it has no type labels. A five-click coda was called 1+1+3 when `min(ICI1, ICI2) / max(ICI3, ICI4) > 1.20`. That threshold was chosen only to match S19A labels on the development tags, which it did for 2,334 of 2,423 codas. No latency was consulted. Across 17 recordings there were 1,291 scored 1+1+3 triggers and 1,115 others (earlier version 1,290 and 1,115; see [time precision](#time-precision-and-ties)). The development-fit model gained **+0.0002** on average and was positive on 9 of 17 recordings, ranging from −0.0021 to +0.0039 (earlier version −0.0023 to +0.0039). All 17 recordings are one encounter, and the roles within it are not independent identities.

## Exclusions, reconciled

Every coda row on a selected tag is either an event (scored or unknown) or excluded at its first failed check.

| Sample | Coda rows | Events (scored + unknown) | No recipient | Recipient inactive > 10 s | Recipient history short | Recipient already calling, plan step 3 (1+1+3 / other) | Extra conservative screen, not in plan (1+1+3 / other) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development, 7 tags | 2,423 | 1,153 (909 + 244) | 290 | 348 | 174 | 288 / 125 | 19 / 26 |
| Later, 6 tags | 589 | 253 (203 + 50) | 132 | 46 | 49 | 55 / 37 | 7 / 10 |
| S05, 17 recordings (annotation check only) | 5,731 | 2,932 (2,406 + 526) | 74 | 1,189 | 530 | 477 / 358 | 65 / 106 |

The S19A table has 3,933 rows. In addition to the 3,012 rows above, 134 rows on sw103a (12 April 2016) carry no 1+1+3 label, so that date cannot be scored. The remaining 787 rows are alternate tag views of the same dates and are not used.

**Deviation from the plan, found in review.** Plan step 3 excludes a trigger only when a recipient coda *starts strictly inside* the caller's coda. The scored code also excluded a trigger when the recipient's earlier coda was still running at t0, or when a recipient coda started exactly at t0. That wider screen was not in the plan and was not reported in the earlier version. It removed 45 more development triggers (19 after 1+1+3, 26 after other; for example S19A rows 23, 40 and 72 on sw061b, header = row 1) and 17 on later dates. The earlier version of this table merged both screens as 307 / 151 (development), 62 / 47 (later) and 543 / 465 (S05). Its S05 row also read 2,931 (2,405 + 526) events, 1,190 inactive and 528 short history before the [time-precision fix](#time-precision-and-ties). The conservative screen stays as the primary analysis because it is what was scored. The planned rule is shown below as a labelled post hoc sensitivity.

On the development tags, the recipient had already started a coda strictly inside the caller's coda after 288 of 1,062 1+1+3 triggers (27%) and 125 of 549 others (23%). The extra screen removed a further 19 and 26. Those responses, if they are responses, had begun before t0 and are excluded rather than scored. The earlier version gave the merged counts, 307 (29%) and 151 (28%).

**Planned-rule sensitivity (post hoc).** Applying step 3 as written keeps the 45 development triggers. That gives 1,198 events and 944 scored triggers (615 1+1+3, 329 other). The leave-one-date-out gain is **−0.0005**. It is positive on 5/7 dates, so criterion (b) passes under this rule. The coefficient is negative in 0/7 folds. 343/1,000 shuffles did at least as well (95th percentile +0.0010). Without sw061b the gain is −0.0014 (2/6 positive, 349/1,000). With unknowns at 10 s it is −0.0010. Criteria (a), (c) and (d) still fail, so the forecast **fails under both rules**. Later dates gave +0.0002, +0.0027, −0.0000 and +0.0012 on sw091b, sw100b, sw133b and sw134a. The development-fit coefficient was +0.0194, still wrong-signed. In S05 the planned rule gives 3,103 events (3,104 before the precision fix) and a recording-averaged gain of +0.0003, positive on 10/17.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired this coefficient is +0.0075, still wrong-signed. Only with the joined codas cut apart too it is −0.0235, the planned sign, on 167 cases. The gain stays near zero (−0.0002 and +0.0005). No support, as before.

### Time precision and ties

*Post hoc, after review.* Event and recipient choices compare end times with t0, and S05 intervals carry float noise of about 10⁻¹⁴ s. The earlier version added intervals with Python's built-in `sum`. Python 3.12 compensates that sum and older versions do not, so the published counts depended on the interpreter. Both scripts now compute every end time as `math.fsum(start, intervals)` rounded to 1 ns. That is below the 0.1 µs resolution of S19A times and far above the noise. Times that are equal after rounding are ties. A coda ending exactly at t0 counts as finished. A coda starting exactly at t0 does not start after t0. Among tied recipient ends, the later CSV row is the recipient.

The S19A results do not change at printed precision. S05 changes in five events, each a tie within 10⁻¹³ s between a recipient's end and t0 (CSV rows, header = 1). CETI23-288 row 3360 (276.59265 s, tied with rows 3361–3362) and CETI23-282 row 1828 leave the events. CETI23-282 row 1822, CETI23-289 row 3677 and CETI23-293 row 5574 join them. S05 events go from 2,931 to **2,932**. With plain left-to-right addition (Python before 3.12), only row 3360 moves and the total is 2,930. The S05 mean gain stays at +0.0002 (9/17), and the planned-rule S05 gain stays at +0.0003 (10/17).

The log terms needed a 1 ms floor 4 times across the S19A tags. In S05 the floor was needed 168 times (165 in the earlier version), where a recipient coda ended within 1 ms of the caller's last click. In S05 that could reflect one coda marked on two tracks. The floor affects only the baseline features, and it is shared by both models.

## What this cannot exclude

- **Who heard what.** Latency is measured at one tag. The wearer may be the caller or the recipient, so travel time differs between cases. *Post hoc correction after review:* the earlier version treated every local role 1 as the wearer without checking other tag views. It reported medians of 2.671 s after 1+1+3 versus 3.036 s otherwise when role 1 was the recipient (171 / 132), and 2.487 s versus 2.670 s when another role was the recipient (428 / 178). Those figures are a **local-role split**, not evidence about the wearer. Following the [launch duplicate rule](../../experiments/README.md#which-recordings-count) and the screen in [latest-gap](latest-gap.md#checking-both-tags), we now compare all [S19A](../../SOURCES.md#s19a-retagged-deployment) tag views on each date. Both role-1 rows are flagged when they have equal click counts (≥ 2) and every gap within 2 ms. That gives 58 links touching 109 rows: sw119a/b 37 + 37, sw091a/b 8 + 11 and sw090a/b 8 + 8. On the development tags, only 6 sw090b events (3 scored) used a flagged row as trigger, recipient history or reply. The sw119b flagged rows sit in single-role recordings that were never events. With those events removed, the medians were 2.667 s versus 3.022 s when the wearer was the recipient (170 / 131), and 2.487 s versus 2.679 s otherwise (428 / 177). The screen is conservative and can also catch chance matches. Passing it does not prove that a role-1 row is the wearer, and a recorder hearing a coda does not show that the recipient heard it. The split remains descriptive. A post hoc rerun of the primary leave-one-date-out without the 6 events gave the same −0.0007 gain, 4/7 positive dates and 0/7 negative coefficients, so the verdict is unchanged.
- **Missing annotation.** About a fifth of events had no annotated recipient coda within 10 s. The bound above does not change the verdict, but neither analysis can tell an unanswered coda from an unannotated one.
- **Shared state.** The baseline is a linear model of the recipient's recent pace. A finer-scale shared state could still mask a real cue. Equally, the short raw medians after 1+1+3 are *consistent with* shared activity, but this comparison does not identify that as the cause.
- **Seven development dates, one dominant.** sw061b contributes 555 of 909 scored triggers. The sensitivity run removing it agrees with the failure.

## Independent check

A second implementation, [`identity_reply_check.py`](../../experiments/identity_reply_check.py), was written by a separate agent from the plan text and a list of operational definitions, without reading the main script. It uses its own parser and brute-force loops. It reproduced every development and later-date count, every exclusion, every S05 recording count, the 1.20 threshold (2,334/2,423), all per-date mean absolute errors to five decimals, the fold coefficients and the sensitivity run without sw061b. It did not repeat the shuffle test.

It flagged one input quirk. S19A zero-based data index 394, which is CSV row 396 counting the header (sw061b, `sw061b002_14375`), lists 54 clicks, but the table has only 40 interval columns. Both scripts use the 40 intervals present. Their sum of 3.0214 s matches the row's `Duration`.

It also noted that sw114b has no scored trigger of the other class, so its fold tests only the shift in level. The check reuses the same recordings, so it is a calculation check, not a replication.

## Next decisive test

The test needs paired tags where both animals carry a tag and the recipient's own clicks are attributed without a local role label, on new dates with complete annotation windows. Compare the recipient's latency after 1+1+3 with latency after other codas *from the same caller in the same bout*. Then a whole-bout shared state cannot produce the contrast.
