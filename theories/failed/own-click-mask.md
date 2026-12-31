# T-3473 · S19A has too few overlaps to use a click hidden under the listener's own click as a natural experiment

Stage 5 · Cause · exploratory · 26 December 2026, [corrected the same day](#corrected-after-review) · @aklto with Claude Code (Claude Opus 5.5, corrections with Claude Opus 5.6) · PR [#3473](https://github.com/DenisSergeevitch/whales2human/pull/3473) · [plan, committed before the score](../../experiments/cause-own-click-mask/plan.md) · [output](../../experiments/cause-own-click-mask/score.txt) · [replay and all later checks](../../experiments/cause-own-click-mask/README.md)

**The idea.** We wanted something that hides part of a call from one listener by accident. When another whale's coda overlaps the tag wearer's own coda, some of its clicks land within 20 ms of one of the wearer's own clicks. We assumed that the wearer cannot hear a click that arrives together with its own much louder one. Whether that happens depends on millisecond timing, so it could act like a coin toss.

**The S19A tag table has too few overlaps for it.** Of 673 overlaps on 14 dates 281 can be scored. The wearer's next coda has the other coda's type in 10.7% of them, where codas of other whales far away in time on the same tag would give 8.2%. That is an excess of 2.5 points (+0.9 to +6.1). If collisions removed all copying, the fall would be about 6.2 points (2.1 to 14.9, [below](#how-much-room-is-there-for-an-effect)). The smallest fall this sample could detect is 15.3 points by the planned error and 10.8 to 12.0 by a later check. The planned power check, F, compares 2.5 with 15.3 and says "too weak". Only near the top of the range would the sample do.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired the excess is 1.8 points (+0.4 to +4.4), and 1.0 (−1.2 to +3.3) with the joined codas cut apart too. The type is the outcome here, so the table without the 77 changed rows decides: 1.9 points (+0.2 to +4.4) in 262 overlaps. "Too weak" stays.

**By the planned rule Stage 5 `found` is not passed, and the progress bar does not move.** The rule needs four conditions, and two fail. F is not one of them.

| Condition of the planned rule | Result | |
| --- | --- | --- |
| A1 · Collisions occur as often as the timing implies | 331 collided overlaps against 335.9 expected from shifting the other coda by 25 to 100 ms. Ratio 0.985 (0.863 to 1.171) | passes |
| A2 · Collided and clean overlaps are alike once the expected collision chance is equal, every p ≥ .01 | After a collision the other coda has 1.02 more clicks (p = .0002) and shares the wearer's type 12.7 points less often (p = .005) | **fails**, but so do 19 of 20 tables with a random phase |
| Effect · The wearer copies the other type less after a collision, interval wholly below zero and p ≤ .05 | 21 of 166 copies after a collision, 9 of 115 without. Stratified difference +4.9 points (−11.2 to +11.7), one-sided p = .88 | **fails**, no fall is shown |
| Placebo · No difference in a type the wearer chose before any collision | −14.6 points (−26.8 to +9.7) | passes, the interval contains zero |

Intervals resample whole dates (95%). Two warnings belong to this table:

- **A2's failure does not show that collided and clean overlaps differ.** We found after the score that the test as planned fails even when the phase *is* a coin toss ([below](#why-the-failed-balance-test-says-little)). Whether a collision is as good as random stays open.
- **The plan reads the effect only if A1 and A2 both pass.** A2 fails, so that row is given for completeness. Nothing about copying or hearing follows from it.

## What was already known

**A1 is a re-check.** [T-2538](../current/double-marks.md) ([#2538](https://github.com/DenisSergeevitch/whales2human/pull/2538)) had already compared the clicks of other whales with those of the wearer in this table, on the same 14 dates. Of its 2,353 codas of other whales, 337 have a click within 20 ms of one of the wearer's, against 331 when her clicks are moved by 60 to 400 ms. Within 1 ms it is 154 against 25. Two earlier studies saw the same marks. [T-319](../current/interference.md) found them first: in 282 overlapping pairs of five-click codas, 27 had inner clicks within 10 ms against 28.17 expected, and 20 of the 27 were closer than 0.1 ms. It is inconclusive about spacing. [T-2524](../current/second-voice.md) counted them in all 965 overlapping pairs.

**Copying had been tested too.** The [guide on coda choice](../current/coda-choice-summary.md) lists the studies. The nearest is [T-1443](wearer-heard-type.md), also on S19A. Knowing the type a wearer had just heard did not improve the forecast of its next type (−0.029 bits on 155 returns, −0.002 on 145 after faulty input was removed). A copy rate above about 22% is excluded if each return is a separate decision, and not if a whole tag shares one. A coda that began *after* the wearer's return matched it as often as the one heard before. Our 2.5 points have no such control, so they may be shared types and not copying.

**A whole call missing from a listener's tag is a different route, and it was tried.** The [T-2304 follow-up](../current/receiver-listing.md) ([#2519](https://github.com/DenisSergeevitch/whales2human/pull/2519)) asked whether a second whale moves differently before a call that its tag lists than before one it does not. It found no matched pair and is inconclusive. [T-1487](../current/deaf-surface.md) showed that whole exchanges are missing from the tables while a tag is at the surface, most likely because nobody annotated them. Our own open [#3272](https://github.com/DenisSergeevitch/whales2human/pull/3272) builds on these two. On the four tag pairs of its plan, in the stretches where both tags list codas and both whales are at 5 m or deeper, all 160 calls of one wearer are listed on the other tag, so there is no missed group. Two pairs that its plan left out give 20 such calls, and none is listed. Its page cannot say whether the tag missed them or nobody annotated them.

**This study differs in the instrument and the unit.** It hides single clicks and not a whole call, needs one tag and not two, and scores another whale's coda that overlaps the wearer's (20 tags, 14 dates). New here are the wearer's next type after collided and clean overlaps, the size a detectable effect would need, and the reason why the planned balance test cannot judge the coin toss. The recordings are the same, so it adds no independent observations.

## Why the failed balance test says little

A2 compares overlaps with the same expected chance of a collision. The plan takes that chance from shifts of 25 to 100 ms around the *actual* position and leaves out the 25 ms on either side. So it depends on where the clicks really fell. If a click collides, the colliding stretch lies in the part left out and the chance comes out low. If it does not, the stretch is counted and the chance comes out high. Moved over ±100 ms, the same coda gets a chance that is 0.15 lower where its clicks collide than where they do not (lower in 89% of 669 codas). Among overlaps with an equal *computed* chance, the collided ones therefore tend to have the higher true chance, and so more clicks and more often another type. In the lowest band of the real table 56 of 77 overlaps collide, where the computed chances add up to 7.3.

**The control.** We moved every coda of another whale by its own random −100 to +100 ms and repeated the whole planned test. In such tables the phase is random by construction. **A2 still fails in 381 of 400 of them**, and in 36 of 40 when `score.py` itself does the scoring. With a chance that is fixed for each coda and does not use the actual position, such tables fail in 31 of 400, and the mean gaps shrink to −1.5 points and +0.18 clicks. All of this is post hoc ([output](../../experiments/cause-own-click-mask/posthoc3.txt), [separate recount](../../experiments/cause-own-click-mask/check4.txt), 37 of 40).

| Planned statistic | Real table | Random phase, mean (95% of 4,000 tables) | p about that mean |
| --- | ---: | ---: | ---: |
| Same type as the wearer, collided minus clean | −12.7 points | −11.7 (−18.8 to −4.5) | .79 |
| Clicks in the other coda, collided minus clean | +1.02 | +0.56 (+0.22 to +0.88) | .009 |
| Placebo | −14.6 points | −15.9 (−26.0 to −6.0) | .78 |
| Effect | +4.9 points | 0.0 (−7.6 to +7.6) | .21 |
| A1 ratio | 0.985 | 1.013 (0.935 to 1.093) | .50 |

- **The type gap is what a random phase gives.** So is the placebo gap. It is the type gap again on the 348 cases in which the wearer started first, and with an expected value of −15.9 and not zero it is no check in this design.
- **About half of the click gap is too.** The rest is borderline: p is .009, .018 and .007 in three ways of moving the codas, .01 in the recount, and .02 to .12 with finer bands, inside single dates or in a regression. It is one of six covariates, so we read it as a hint.
- **Without bands no difference in type appears.** Collisions are as frequent as the chance implies for overlaps of the same type (143 against 146.5) and of another type (188 against 189.4, [output](../../experiments/cause-own-click-mask/posthoc.txt)).
- Other bands, a regression or resampled dates use the same computed chance and share the fault. The sixth covariate, later or earlier date, can never fail, because labels are shuffled inside dates.

## What A1 can and cannot say

A1 passes. The table still has a fault. Marks under 1 ms apart are 7.1 times as common as timing implies (192 against 26.9), and those 1 to 20 ms apart are too rare (358 against 511). Together they come to 550 against 538.

That is what we would see if two clicks a few milliseconds apart were often entered at one time. Such a pair is still within 20 ms, so the collision label stays right. T-2538 reached this reading because the doubled clicks fit the rhythm of both codas, and says the fault "looks mostly harmless". Neither study checked the sound.

Two variants in the output seemed to speak against A1. They cannot decide it. We made a table in which every collision label is right and only near pairs are merged, at the observed rates. Merging never changes a label, so the planned ratio stays 1 there by construction. The variants do not:

| Ratio of collisions to expectation | Real table | Made-up harmless table |
| --- | ---: | ---: |
| Only marks 1 to 20 ms apart count | 0.709 (0.606 to 0.860) | 0.789 |
| The 152 overlaps with a mark under 1 ms dropped | 0.676 (0.579 to 0.854) | 0.794 |

Both variants fall well below 1 with nothing wrong in the labels. The real ratios are somewhat lower still, with intervals that include the made-up ones. The table alone cannot separate merged near misses from clicks given to the wrong whale.

## How much room is there for an effect?

The plan said a collision could take away at most the overall excess of 2.5 points. That was wrong, because 59% of the eligible overlaps are already collided. If a collision removed all copying, the whole excess would come from the clean 41%, and there it would be 6.2 points (14.9 at the upper end of the interval). Measured directly, the excess after clean overlaps is +1.6 points (−1.9 to +6.8), and after collided ones +3.1 (+0.3 to +7.5). All of these stay below 15.3, so F keeps its verdict.

**A second look at the 15.3 points.** The spread of the effect over the random tables gives a smaller detectable effect, 10.8 to 12.0 points. That is still well above 2.5 and 6.2, but below the 14.9 at the upper end of the interval. So the sample could show a complete loss of copying only if the true overall excess were about 4.4 to 4.9 points or more, with an estimate of 2.5 and an interval up to 6.1.

**How many overlaps would do?** For 80% power to see a fall of 6.2 points, about 1,700 eligible overlaps by the planned error and about 900 to 1,100 by the spread of the random tables. That is three to six times the 281 we have. For a fall of 2.5 points it is about 10,400, and 1,800 to 87,000 over the interval of the excess.

**No fall and no rise is shown.** The interval of the effect reaches from −11.2 to +11.7 points, so a fall of 6.2 fits it as well as no change. With a 30 ms window the figure is −1.2.

## Units, overlap and coverage

- A case is one non-wearer coda (`Focal` 0) that overlaps a wearer coda (`Focal` 1) in one recording. sw133b has no `Focal` and is left out (157 rows). Nothing was excluded as a duplicate or echo. The plan's 674 counted pairs of codas, and one other coda overlaps two wearer codas.
- **Shared events.** In 6 cases the same overlap is also a case on another tag of that day, and in 10 it is one with the roles swapped. With one tag per date (585 cases, 14 tags) every verdict is the same.
- **Disputed wearers.** 109 of the 1,423 wearer codas are credited to two wearers on one day, and [our rules](../../experiments/README.md#which-recordings-count) ask to exclude them. The planned score kept them. Without the 11 cases that use one, every verdict is the same.
- **Attachment.** By the [deployment table of T-1632](../../experiments/behaviour-labels/deployments.csv) 7 cases, all of 16 April 2014, reach into time when the tag was off the whale. Without them, and without them and the 11, every verdict is the same.
- **Dates.** The 7 dates before 2015-04-01 are development dates and the 7 from then on have been scored by earlier studies, including 2016-04-24 (2 cases), which the S01 file lacks. All are spent. On the development dates A2 fails. On the later ones it passes by the planned rule, with 135 overlaps and 72 eligible.
- **Missing answers.** In 38 of 319 eligible cases no wearer coda is listed within 10 s (22 after a collision, 16 without). They are left out and not counted as "no copy". The table is a partial annotation (T-1487), so this is not silence.
- **Windows.** With 10 ms A1 and A2 pass and the effect condition fails (+2.6 points, −11.3 to +12.5). With 30 ms A2 fails. `found` is not passed in any run.

## Limits

- **Masking is assumed.** We have no source and no measurement for how long a whale's own click hides an arriving one. The 20 ms are a guess.
- That a collision acts only through hearing cannot be tested here. Movement, depth and caller identity were not tested as rivals.
- **The expected chance depends on the collision itself**, as shown above, so this design has no working balance test. The control assumes that a move of up to 100 ms changes nothing but the phase.
- With 14 dates, one of them holding 39% of the cases, resampled intervals are rough.
- It does not show that whales ignore overlapping clicks. It shows that this table is too small to ask them this way.

## What would reopen it

Sound from two tags of one group, where a collision is measured on the waveform and not on listed marks. Then an outcome with a much larger association than type copying, or several times as many overlaps. The balance test needs an expected chance that does not use the actual position, or a comparison with randomly moved codas as above, fixed before the score.

## Corrected after review

26 December 2026, before a pull request was opened. Three AI agents reviewed the branch against the data, one after the other. The planned numbers and the verdict did not change. Earlier versions in this branch said the following.

**Withdrawn after the third review**, because the planned test gives the same picture with a random phase:

- *"Collided and clean overlaps are not alike."* A2 fails by the planned rule, but that does not show it. The pull request text also said that a collision *"is no coin toss"*.
- *"The click-count gap survives"* and *"the type gap is borderline"*, said of resampled dates (+0.57 to +1.51 clicks, −22.6 to +1.5 points). The figures are right. Resampling dates does not remove the fault of the expected chance.
- *"Measured from their true centre A2 still fails."* That was the centre of the shuffled labels and not of a random phase.
- *"The wearer does not copy less after a collision."* No fall is shown, which is less. The page also did not say that the plan reads this outcome only if A1 and A2 pass.

**Corrected after the second review:**

- *"The balance failure does not hold with whole dates resampled."* Only the type gap had been tested that way.
- *"F alone rules out the test."* The planned rule does not contain F. It fails on A2 and on the effect. F says that the sample is too small.
- *"The type gap is absent on the later dates"* and *"sits mostly in the early dates."* Not shown.
- *"A1 passes only because two errors cancel."* The made-up table shows that a harmless fault gives a similar picture.
- *"The most a collision could take away is 2.5 points."* It is 6.2.
- *One tag per date still leaves a coda under two wearers.* It does not.
- T-2538, T-319, T-1443, T-1487 and the T-2304 follow-up were missing or only named.
- [#3183](https://github.com/DenisSergeevitch/whales2human/pull/3183) (merged on 26 December) was described as being about coda starts that nearly coincide. It is about codas of one date with nearly equal click gaps and has no bearing here.

The [plan](../../experiments/cause-own-click-mask/plan.md) stays as committed. It contains four of these errors: the expected chance, the ceiling on F, #3183, and 13 dates without sw133b (there are 14, since sw133a has the same date).

## Closest work

Beside the studies above: [T-451](../current/click-avoidance.md) asked whether the wearer moves its next click away from another whale's inside codas. It is inconclusive, and the fitted shift pointed toward the other click. [T-2655](near-collision.md) found no sign of a 30 ms dodge in hunting clicks. [T-15](count-copy.md) tested copying of the click count in the first half second. Open [#317](https://github.com/DenisSergeevitch/whales2human/pull/317) retired copying of the type just heard. Open [#3319](https://github.com/DenisSergeevitch/whales2human/pull/3319) asked whether clicks fall in the middle of the other train's gaps, which bears on whether the phase is an accident. By its own account the prediction failed: 56 of 441 overlapping pairs rank in the best tenth.

Data: [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant (2026), field recordings by the Dominica Sperm Whale Project, retagged table SHA-256 `17b37605…`.
