# T-2854 · When the moon rises, sperm whales are heard about as before

**No change of a fifth.** In the two hours after the moon had risen into a dark night, sperm whales that were clicking near a sea floor recorder were heard in about as many 5-minute pieces as on nearby nights at the same clock time: 3% more, range −7 to +14%. The dolphins of the Atlantic did not change either (−1%, −9 to +7%). The answer "no" was fixed in advance to mean this: no change of a fifth or more, averaged over the two hours.

**What it means here.** When two whales do the same thing, it may be that both only live through the same night. Moonrise is such a shared cause with an exact time. For clicking, a study at night need not fear that it moves the average of the next two hours by a fifth. A smaller effect, a slower one or one that lasts only half an hour stays possible. Dolphins are heard less under a bright moon, as we saw after the score ([below](#is-the-test-blind-to-the-moon)).

@NikitaZhidkov with Claude Code (Claude Opus 5.6) · [#2854](https://github.com/DenisSergeevitch/whales2human/pull/2854) · 25 December 2026 · [plan, public before the score](../../experiments/moonrise/plan.md) ([bde259075](https://github.com/NikitaZhidkov/whales2human/commit/bde2590757becb9f78d9431e16539b0546ae4d3e)) · [score, run once](../../experiments/moonrise/results/score.txt) · [checks after the score](../../experiments/moonrise/results/after.txt) · [second count](../../experiments/moonrise/results/check.txt) · [reviewer's count](../../experiments/moonrise/results/review_check.txt) · [after the review](../../experiments/moonrise/results/after_review.txt)

A second agent of the same model checked the study and counted it again from the plan. Several sentences were narrowed afterwards ([what changed](#choices-and-slips)). No person has checked it.

## Result

| | Sperm whales, both seas | Atlantic (held out) | Gulf of Mexico | Common dolphins, Atlantic |
| --- | ---: | ---: | ---: | ---: |
| Moonrises used, dates | 475 | 230, 136 dates | 245, 222 dates | 877, 228 dates |
| Moonsets used, dates | 359 | 159, 100 dates | 200, 175 dates | 641, 180 dates |
| Pieces with clicks after moonrise, expected | | 45.3%, 45.1% | 70.8%, 67.4% | 49.7%, 50.3% |
| **Change after moonrise** | **+3%** (−7 to +14) | +0% (−16 to +17) | +5% (−6 to +16) | **−1%** (−9 to +7) |
| Change after moonset | −1% (−10 to +8) | −4% (−22 to +13) | +1% (−8 to +9) | +5% (−5 to +16) |
| **Turn**, half of rise minus set | **+2%** (−4 to +9) | +2% (−10 to +14) | +2% (−4 to +8) | **−3%** (−11 to +4) |
| Turn by day, where the moon gives no light | −1% (−3 to +2) | +0% (−4 to +5) | −2% (−5 to +2) | +1% (−14 to +17) |

A "no" needed the range at moonrise within ±20% and that of the turn within ±15%.

The **turn** matters because the causes differ in it. Light goes on at moonrise and off at moonset, so its effect changes sign. The half-day tide stands about the same at both, so it cancels. With a bright moon neither shows here.

## How it was measured

- **Atlantic:** 11 recorders on the slope off the United States, 2016 to 2019, by [Cohen, Frasier, Baumann-Pickering and Hildebrand 2023](https://doi.org/10.6076/D1WS32) ([S2854C](../../SOURCES.md#s2854c-toothed-whales-at-eleven-atlantic-recorders)).
- **Gulf of Mexico:** 3 recorders, 2010 to 2017, by [Hildebrand 2019](https://doi.org/10.7266/n7-qbmn-tq98) ([S397G](../../SOURCES.md#s397g-gulf-click-classes)) and, for dolphins, [Hildebrand, Frasier and Wiggins 2021](https://doi.org/10.7266/n7-r2jy-s126) ([S2854G](../../SOURCES.md#s2854g-dolphins-at-the-three-gulf-recorders)). All three tables are CC0. The Gulf tables are marked as universal time. The Atlantic table names no clock, but universal time fits it: the dolphins' clicking is then centred within about an hour of midnight by the sun at all 11 recorders.
- **A case** is a moonrise with the sun far below the horizon, at least 30% of the disc lit, and whales heard in 3 or more of the 12 pieces before.
- **The comparison** is the same recorder and clock time up to 45 nights before and after, with the moon up all the time or down all the time. The hour before had to hold about as many pieces with clicks. So hours picked for their whales are compared with hours picked in the same way.
- **The error** comes from 32 false moons, moved by 4 to 25 days, or from whole lunar months drawn anew, whichever is larger.
- **The moon** agrees with the tables of [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/) ([S2854H](../../SOURCES.md#s2854h-rises-and-sets-of-the-moon)) to 1.2 minutes.

**Left out.** Whales were there before 644 dark, fully recorded moonrises. 87 had no night to compare with, 82 had a thin moon (shown below), 475 were used. For moonsets it is 569, 67, 143 and 359. [All counts](../../experiments/moonrise/results/count.txt).

**How much this covers.** Whales clicked before 11% of the dark moonrises in the Atlantic and 27% in the Gulf. The result is about these hours. For all hours see "whales there or not" below.

## Could the test have seen a change?

Changes were planted in the real tables before the score, 32 sets each.

| Planted | Found | Wrongly called "no" |
| --- | ---: | ---: |
| Nothing | 1 (false yes) | |
| 15% fewer pieces while the moon is up | 19 | 0 |
| **20% fewer** | **28** | **0** |
| 30% fewer, but growing slowly with height and phase of the moon | 13 | 0 |
| 20% fewer, growing slowly | 3 | 7 |

So a quick and lasting change of a fifth would have been seen in about nine of ten cases, a slow one often not. Made-up tides and dolphins that hide whale clicks never gave a "yes" for whales in 160 sets.

**A short loss is missed.** This was tried after the score. When 35% of the pieces with clicks are lost in the first half hour only, the two-hour number falls by 9.5%, and the rule says "yes" in 2 of 32 sets, "no" in 11 and is undecided in 19. The reviewer's program says "no" in 18, because the loss lies right at the limit. In the Gulf whales are heard 25 to 35% less for about that long before sunrise ([T-2802](https://github.com/DenisSergeevitch/whales2human/pull/2802)), so such a thing exists. We therefore looked at the first half hour after moonrise:

| First half hour | Change after moonrise | Turn |
| --- | ---: | ---: |
| Sperm whales, both seas | +1% (−8 to +9) | −1% (−6 to +4) |
| Sperm whales, Atlantic (held out) | −1% (−19 to +17) | −2% (−15 to +10) |
| Common dolphins, Atlantic | 0% (−7 to +7) | −2% (−8 to +4) |

Both seas together leave little room for a loss of a tenth in that half hour. The Atlantic alone still allows almost a fifth.

## Is the test blind to the moon?

This was asked after the score. [Cohen and others 2023](https://doi.org/10.3354/meps14396) found in this same Atlantic table that common dolphins are heard more around new moon at night, while the patterns of sperm whales differed from site to site, with some preference for the full moon. We compared hours with a bright, high moon to hours without a moon, at the same clock time within 15 nights.

| Bright moon up against no moon | Change |
| --- | ---: |
| Common dolphins, Atlantic | **−16%** (−29 to −3) |
| Sperm whales, both seas | +3% (−1 to +7) |
| Sperm whales, Atlantic, Gulf | +14% (−5 to +33), −4% (−11 to +4) |

**Dolphins are heard less under a bright moon. We saw no drop at moonrise, but the two numbers do not differ clearly.** A quick drop of 16% would have made a turn of about −13%. We saw −3%. The gap is 10 points (−3 to +22), so it may be chance. A quick drop of up to about a tenth stays possible. So does a slow change over the night, or a difference between whole nights. The drop under a bright moon fits the finding of Cohen and others and is no independent support, as the table is the same.

## What we tried against the "no"

**Planned**

| Check | Sperm whales: moonrise | turn | Dolphins: moonrise | turn |
| --- | ---: | ---: | ---: | ---: |
| As planned | +3 | +2 | −1 | −3 |
| Comparison within 10 days, nights on both sides | +7 | +6 | +4 | −3 |
| First hour only | +2 | 0 | −1 | −3 |
| Second hour only | +4 | +4 | −1 | −4 |
| All nights, whales there or not | +4 | +3 | 0 | −3 |
| Only pieces with 20 clicks or more | +1 | +4 | −1 | −3 |
| Only pieces without dolphins, both seas | +8 (−4 to +20) | +5 (−2 to +12) | | |
| The same, Atlantic alone (100 moonrises, 72 moonsets) | **+19 (−1 to +40)** | **+12 (−3 to +27)** | | |
| Leaving out one recorder at a time | +2 to +5 | +1 to +3 | −3 to +1 | −5 to −1 |
| Mirror: the same 3 hours before the moon rises | +1 | −1 | +5 | +2 |

In percent. **Without dolphins the Atlantic alone is too wide for a "no".** It allows a rise of a fifth or more. That matters, because it is the held-out sea and dolphins hide whale clicks there.

Without MC, which gives a third of all cases, the change is +2 and +3%.

With a thin moon the change is +12% (−5 to +29) after moonrise and +15% (0 to +29) after moonset, from 82 and 143 cases. Light could not do that, since both have the same sign. The same sign at both is what a half-day tide would give. With so few cases, one range of many that just leaves out 0, we cannot tell it from chance.

**Chosen after the score**

- **A second program**, with other code and another formula for the moon, starts from the source files. It finds 477 and 359 cases, +3.4% at moonrise and +2.1% for the turn.
- **Number of clicks** instead of pieces with clicks (logarithm): +4% (−9 to +16), turn +4% (−6 to +13). This scale is flat: half as many clicks in every piece would show as only −13% in the Atlantic and −18% in the Gulf. So the check excludes a halving, but not clearly a loss of a third.
- **Recorders** do not differ more than chance (2.1, about 9 expected). The error for single recorders is large, so this is weak.
- **The third and fourth hour:** +10% (−3 to +24) after moonrise, turn +11% (+1 to +21). This is one of about 20 late looks and only a hint.

**A lean, not a finding.** Most of these numbers for sperm whales are a little above 0. A few per cent more clicks under the moon would fit all of them, and the preference for the full moon that Cohen and others saw at some sites. But that is the same Atlantic table, and the Gulf does not show it (−4% under a bright moon, −11 to +4). Fewer dolphins, whose clicks hide whales in this table ([T-2760](https://github.com/DenisSergeevitch/whales2human/pull/2760)), could make a small part of it.

## Earlier work

We found no study that times sperm whale clicks by moonrise. The nearest ones ([S2854L](../../SOURCES.md#s2854l-whale-sounds-and-the-moon)):

| Study | What it says |
| --- | --- |
| [Simonis and others 2017](https://doi.org/10.3354/meps12247), **common dolphins**, two recorders off California | In the cool months their clicks were commonest on dark nights and in the dark hours before or after the moon was up, rarer while it was up. In the warm months this was weaker. So a link with the moon's place in the sky is no new idea for our control animal |
| Simonis 2017, a thesis, as cited by Cohen and others | Risso's dolphins off California were heard more before moonrise than later in the night |
| [Merkens, Simonis and Oleson 2019](https://doi.org/10.3354/esr00960), **sperm whales**, 13 sites in the Pacific | The day of the lunar month mattered at many sites, but "there was no consistent trend at any spatial scale" |
| [Barile and others 2021](https://doi.org/10.3354/meps13594), **sperm whales** off western Ireland | The day of the lunar month explained very little: it stayed in 3 of 13 models |
| [Shabangu and Yemane 2026](https://doi.org/10.3389/fevo.2026.1918874), **sperm whales** at the Prince Edward Islands and off South Africa | Uses the height of the moon, its light and cloud. At the islands night hours with a bright moon up "had a greater influence" on their sounds. Off South Africa it differed from site to site and by season |
| [Cohen and others 2023](https://doi.org/10.3354/meps14396), our Atlantic table | See [above](#is-the-test-blind-to-the-moon) |

[T-2802](https://github.com/DenisSergeevitch/whales2human/pull/2802) by @boris-timofeenko had a side vote on moonrise in the same Gulf table: +0.2% (error 7.5%) on 233 nights. We found that only while planning. So the Gulf is a repeat with whales picked beforehand, and the Atlantic is the new half. The [plan](../../experiments/moonrise/plan.md#closest-results) lists the other work.

## What it does not show

- **Clicks, not whales.** Fewer whales that click more would look like no change.
- Nothing about depth, codas or company. Whales may hunt higher or lower once the moon is up.
- **A dip of half an hour** can hide in the average of two hours ([above](#could-the-test-have-seen-a-change)).
- **Two hours only**, and only in the weeks around full moon, as other moons do not rise in the dark. A moon that has just risen is still low and weak.
- A change of 10 to 14% upward is not excluded. In the Atlantic alone, counting only pieces without dolphins, neither is a rise of a fifth or more.
- Nothing here concerns one whale that hears another.

## Next

The hint in the third and fourth hour can be tested with one number fixed in advance (turn, two to four hours after) on recorders not used here. For hunting depth, tags that stay on for weeks would be needed.

## Choices and slips

- "Within ten days" was the first idea for the comparison. It left too few cases and became a check. A first version read five clock times a night and printed a false +2 to +4%. Both were settled on false moons before the score.
- In a first draft of the rule the change at moonrise led. The turn took its place before the score, because its error is smaller and only it parts light from tide.
- Cloud was not used.
- The table of all [7,974 cases](../../experiments/moonrise/results/cases.csv) is in the repository, so the answer can be worked out again without the archives: `python3 -I moonrise.py again results/cases.csv`.
- **After the review, 25 December.** No number of the score changed, and the answer by the rule stays. The first version said that dolphins follow the moon "but not with a jump at moonrise". The data do not show that, so it is withdrawn. It also said that night studies need not fear a jump "at that minute", which the average of two hours cannot tell. The Atlantic numbers without dolphins, the scale of the click count and the half-day tide were not named. The work of Simonis, Merkens, Barile, Shabangu and their colleagues was missing.
