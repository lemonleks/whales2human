# Does anything change for sperm whales when the moon rises?

Plan of 25 December 2026, @NikitaZhidkov with Claude Code (Claude Opus 5.6). Pushed before the score.

## Question

When two whales do the same thing, one may have heard the other, or both may live through the same night. The second is the rival in nearly every study here. Moonrise is such a shared cause with an exact time: it strikes all whales at once, and no whale can bring it about.

**In the two hours after the moon has risen into a dark night, are sperm whales that were clicking at a sea floor recorder heard more, less or as before?** The comparison is the same clock time on nights near by, when the moon was already up or still down all through those hours.

The way it could work is known. In the Ligurian Sea a layer of krill sank to 75 to 100 m when the moon rose, at 1 to 2 cm a second, and waited while a lunar eclipse lasted ([Tarling and others 1999, abstract](https://pure.uhi.ac.uk/en/publications/the-effect-of-a-lunar-eclipse-on-the-vertical-migration-behaviour)). Squid and fish follow such food, dolphins and whales follow squid and fish.

- **A yes** gives a clean example of a shared cause, with its size, that has to be taken off tests of listeners at night.
- **A no** says that moonrise moves the share of time with clicks by less than a fifth, and that such tests need not fear it at that size.

## Closest results

| Work | What it says | What is new here |
| --- | --- | --- |
| [Cohen and others 2023](https://doi.org/10.3354/meps14396), read in full. **The same Atlantic table** | The phase of the moon mattered most for dolphins. Common dolphins were heard more at new moon on most sites. Sperm whales differ from site to site, "but a preference for the full moon at night could be seen" | The step at moonrise. They compare bright weeks with dark weeks |
| [T-2802](https://github.com/DenisSergeevitch/whales2human/pull/2802) by @boris-timofeenko. **The same Gulf table** | Sperm whales are heard 25 to 35% less before sunrise over 700 to 1,100 m. A side vote at moonrise: **+0.2% (error 7.5%) on 233 nights** at GC and MC (+8% and −8%), moonset +5% (error 6.9%) on 161 nights | It took all nights, with or without whales, only bright moons, and the hours before and after as the comparison. So **the Gulf is partly seen** and cannot be the independent half |
| Simonis 2017, a thesis, as cited by Cohen 2023 | Off California Risso's dolphins were heard more before moonrise than with the moon up | Other kind, other sea. A step at moonrise is thus no new idea for dolphins |
| [T-1365](../../theories/failed/moon.md), [T-2770](https://github.com/DenisSergeevitch/whales2human/pull/2770) | Codas on 383 dates and whalers' sightings do not follow the phase of the moon | Clicks, and the minute of moonrise |
| [T-2760](https://github.com/DenisSergeevitch/whales2human/pull/2760) | In the Atlantic table 31% of the sperm whale pieces are missing while dolphins click | A rival, see below |

We found no study that times sperm whale clicks by moonrise.

## Explanations that foretell different numbers

| Cause | Moonrise, dark | Moonset, dark | Moonrise and moonset by day | Pieces without dolphins |
| --- | --- | --- | --- | --- |
| Moonlight | a step | **the opposite step** | none | the same step |
| Tide of half a day | a step | **the same step**: the moon needs one such tide from rise to set | the same as at night | the same |
| Tide of a full day, or a clock inside the whale that keeps the moon's time | a step | the opposite step | **the same as at night** | the same |
| Dolphins react to the moon and hide whale clicks | a step | the opposite | less | **gone** |
| Hour of the night, season | none: same clock time, nights before and after | | | |
| Picking hours with whales | none: the comparison is picked in the same way | | | |

With a thin moon (under 30% lit) a step made by light should be small. There are too few such cases to vote on, so this is only printed. Lines with fewer than 20 cases are left out of the print.

## Data

| | Atlantic, held out | Gulf of Mexico, partly seen |
| --- | --- | --- |
| Table | Cohen, Frasier, Baumann-Pickering and Hildebrand 2023, [10.6076/D1WS32](https://doi.org/10.6076/D1WS32), copy [Zenodo 10017459](https://zenodo.org/records/10017459), CC0 | Hildebrand 2019, [GRIIDC R4.x267.180:0012](https://doi.org/10.7266/n7-qbmn-tq98), CC0, and for dolphins Hildebrand, Frasier and Wiggins 2021, [R6.x805.000:0016](https://doi.org/10.7266/n7-r2jy-s126), CC0 |
| Recorders | 11 on the slope, 450 to 1,210 m | MC, GC, DT, 800 to 1,300 m |
| Years | May 2016 to April 2019 | May 2010 to July 2017 |
| Holds | clicks per 5 minutes and kind | the same, silent pieces written out as 0 |
| Time | universal, by the sun ([T-2808](https://github.com/DenisSergeevitch/whales2human/pull/2808)) | universal, marked Z |

Checksums: [inputs.sha256](inputs.sha256). **Seen before this plan:** the numbers of T-2802 above, the results of Cohen 2023, and counts of cases. No program of ours has read a piece after a true moonrise or moonset for its result.

**The moon** is computed by [sky.py](sky.py) from the largest terms of Meeus 1998, for each recorder. Against 1,644 rises and sets by [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/) at four of the recorders in 2010, 2016, 2017 and 2018 it is off by half a minute on average and 1.2 minutes at most.

## The method, step by step

1. **Piece with clicks:** the table has a number above 0. The smallest number is 17 to 50 in the Atlantic (by recorder) and 1 in the Gulf. A Gulf piece is recorded if 240 of its 300 seconds were kept. A piece is dolphin-free if no dolphin of the table is listed (Atlantic: common dolphin, two Risso's types, pilot whale. Gulf: *Stenella*, Risso's, pilot whale at MC).
2. **Case:** a moonrise (upper edge on the horizon, refraction included), rounded to the nearest border between two pieces. The hour before and the two hours after are recorded without a gap, and in all 36 pieces the sun is more than 15 degrees below the horizon. **Whales were there:** at least 3 of the 12 pieces before have clicks. The moon is **bright** if 30% or more of the disc is lit, otherwise thin.
3. **Outcome:** the share of the 24 pieces after with clicks.
4. **Comparison windows:** the same recorder and the same clock time on each night from 45 days before to 45 days after, under the conditions of step 2, with the moon neither rising nor setting from two hours before to two hours after that clock time. **The same picking:** the hour before falls in the same class (3 to 5, 6 to 8, 9 to 11 or 12 pieces with clicks). Mean of the earlier nights and mean of the later nights, then the mean of the two. With nights on one side only, that side. A case without any comparison window is left out and counted.
5. **Change:** the sum of the shares after over all cases, divided by the sum of the expected shares, minus 1. −20% means a fifth fewer pieces with clicks.
6. **Moonset** in the same way. **Turn** = (change at moonrise − change at moonset) / 2. Light shows in the turn, a half-day tide cancels in it.
7. **By day:** the same with the sun above the horizon in all 36 pieces.
8. **Without dolphins:** only dolphin-free pieces count, before, after and in the comparison, and at least half of the pieces after must be free.
9. **Dolphins:** steps 2 to 7 for common dolphins in the Atlantic, for *Stenella* in the Gulf.
10. **Error:** the larger of two. (a) Whole lunar months, from new moon to new moon, drawn anew 2,000 times, all recorders of a sea together. (b) The scatter of the same number with 32 **false moons**: the true moon moved by 4 to 11 or 18 to 25 days either way, leaving out every window with a true moonrise or moonset ([errors.csv](results/errors.csv), fixed now). Range = change give or take 1.96 errors.

**Two choices were made with false moons and made-up whales, before any score.** "Within ten days" was the first idea. It leaves half of the cases without a comparison on both sides, so the reach is 45 days and ten days is a check. And at first each night was read at five clock times. That made a false +2 to +4%: short visits counted too much. With one time a night the mean is −0.3% on made-up nights and −0.1% with false moons.

## How many cases

All rows and recorders: [count.txt](results/count.txt). Bright moon in the dark:

| | Atlantic, sperm whales | Gulf, sperm whales | Atlantic, common dolphins |
| --- | ---: | ---: | ---: |
| Moonrises at all recorders, day and night, recorded or not | 11,638 | 7,770 | 11,638 |
| In full darkness and recorded without a gap | 2,819 | 1,203 | 2,819 |
| The animal clicked in 3 of the 12 pieces before | 315 | 329 | 1,063 |
| With a comparison | 259 | 298 | 1,022 |
| **of these with a bright moon** | **230** on 136 dates in 36 lunar months | **245** on 222 dates in 73 months | **877** on 228 dates in 38 months |
| Moonsets, bright moon | 159 on 100 dates | 200 on 175 dates | 641 on 180 dates |
| By day, bright: rises, sets | 355, 421 | 255, 275 | 126, 189 |
| Dolphin-free: rises, sets | 100, 72 | 164, 137 | |

So the claim rests on the hours in which whales clicked: 11% of the dark moonrises in the Atlantic and 27% in the Gulf. MC alone gives 169 of the 245 Gulf cases. *Stenella* in the Gulf has 113 rises and 125 sets, too few for a vote.

## The rule

For **sperm whales**, both seas together unless named. A range is "clear" if it leaves out 0.

**Yes**, if all hold:

1. The turn in the Atlantic is clear. This is the held-out sea.
2. The change at moonrise is clear and has the sign of the turn.
3. The change at moonset has the other sign.
4. The turn in the Gulf has the same sign, and the turn of both seas is clear.
5. By day the turn is less than half as large, or has the other sign. Otherwise it is a tide or an inner clock.
6. Without dolphins at least half of the turn is left. Otherwise dolphins hide the clicks.

**No**, if the Atlantic turn is not clear, the range at moonrise lies within ±20% and the range of the turn within ±15%.

**Undecided** otherwise, with the reason. If 1 holds and another point fails, the page names the point and claims no effect of light.

A fifth was chosen because the losses this project argues about are of that size or larger: 31% while dolphins click, 25 to 35% before sunrise in the Gulf.

For **dolphins**, the Atlantic alone: points 1, 2, 3 and 5, and the same limits for a no. If dolphins turn and whales do not, the test has shown that it can see the moon.

## Could the rule see a change, and can it be fooled?

32 sets a row, the whole rule on each ([trials.txt](results/trials.txt)). *Real tables*: the true records with the 32 false moons, and a change planted by hand while the false moon is up. *Made-up*: whales and dolphins with runs of clicks, a rhythm of the night, seasons and the real gaps, under the true moon.

| World | Sperm whales: yes | no | undecided |
| --- | ---: | ---: | ---: |
| Real tables, nothing planted | 1 | 27 | 4 |
| 15% fewer pieces with clicks while the moon is up | 19 | 0 | 13 |
| **20% fewer** | **28** | **0** | 4 |
| 30% more, added next to pieces with clicks (shows as +15%) | 26 | 0 | 6 |
| 20% fewer, growing with the height and phase of the moon | 3 | 7 | 22 |
| 30% fewer, growing in the same way | 13 | 0 | 19 |
| Dolphins halved by the moon, hiding 31% of whale pieces | 0 | 28 | 4 |
| Made-up, nothing planted | 0 | 32 | 0 |
| Made-up, 20% fewer while the moon is up | 32 | 0 | 0 |
| Made-up, strong half-day tide at all recorders | 0 | 7 | 25 |
| Made-up, strong full-day tide | 0 | 10 | 22 |
| Made-up, dolphins halved, hiding 31% | 0 | 30 | 2 |
| Made-up, dolphins cut by 90%, hiding 60% | 0 | 0 | 32 |

| World | Dolphins: yes | no | undecided |
| --- | ---: | ---: | ---: |
| Real tables, nothing planted | 0 | 32 | 0 |
| 20% fewer dolphins while the moon is up | 27 | 0 | 5 |

- **The smallest change it finds well is a step of a fifth** (28 of 32). A step of 15% is found in 19 of 32 and never called "no".
- **A slow change is seen badly.** When 30% are lost only under a high, well-lit moon, the two hours after a rise lose 15% on average. A "no" is about the average of two hours, not about midnight under a full moon.
- **False yes:** 1 of 32 with the real tables. The 32 false moons share the same whales, so this rate is rough.
- The error (b) comes from the same false moons as the first row, so that row is a check of the rule, not an independent one.

**Changed on the way, before any score:** in a first draft of the rule the change at moonrise led and the turn was a check. Its error in the Atlantic is 8.4%, that of the turn 6.2% (both seas 5.3 and 3.3%), and only the turn parts light from a half-day tide. So the turn leads now, and the change at moonrise has to agree.

## Checks printed beside it, none of them votes

Comparison within 10 days and on both sides. First and second hour apart. All nights, whales there or not. 20 clicks or more. Each recorder left out. Thin moon. And the **mirror in time**: the same moment 3 hours before the moon rises, where nothing should happen.

Cloud would be a further check (no step under thick cloud). It is not planned, as it asks something only after a yes.

## What it cannot show

- It hears clicks, not whales. "Heard less" may be fewer whales near by, fewer clicks, or a hunt at a depth from which the recorder hears them worse.
- No whale is told from another, and nothing here concerns one whale that hears another.
- A moonrise in the dark comes only in the two weeks after full moon, a moonset only in the two weeks before.
- A change that needs a high moon and more than two hours is missed. So is one that is opposite at different recorders.
- Nothing is said about depth, codas or company.

## Commands

NumPy and SciPy. BINS is a file you make yourself, 6 MB.

```sh
python3 -I sky.py almanac FILE..                                       # tables of JPL Horizons, results/almanac.txt
python3 -I moonrise.py read ATLANTIC_DIR SPERM_ZIP DOLPHIN_ZIP BINS    # results/read.txt
python3 -I moonrise.py count BINS                                      # results/count.txt
python3 -I moonrise.py errors BINS > results/errors.csv                # false moons
python3 -I moonrise.py trials BINS 32 1 real:0 made:0 ...              # results/trials.txt
python3 -I moonrise.py score BINS results/cases.csv                    # the one score, results/score.txt
python3 -I moonrise.py again results/cases.csv                         # the answer from the table of cases alone
```

## Note after the score, 25 December 2026

Nothing above was changed. Two programs were added, both after the score: [after.py](after.py) (checks, [output](results/after.txt)) and [check.py](check.py) (second count from the source files, [output](results/check.txt)). "MC, GC, DT, 800 to 1,300 m" and "450 to 1,210 m" are the depths the owners and T-2802 give, we did not check them.

```sh
python3 -I after.py BINS
python3 -I check.py ATLANTIC_DIR SPERM_ZIP
```

## Note after the review, 25 December 2026

The text above is as it was before the score. These points in it are wrong or incomplete:

- **Closest results.** Simonis 2017 is not only about another kind. The thesis also covers common dolphins, our control animal, and that part is a paper: [Simonis and others 2017](https://doi.org/10.3354/meps12247), with a term for before, during and after the moon is in the sky. Missing are [Merkens and others 2019](https://doi.org/10.3354/esr00960), [Barile and others 2021](https://doi.org/10.3354/meps13594) and [Shabangu and Yemane 2026](https://doi.org/10.3389/fevo.2026.1918874) on sperm whales and the moon. All are on the [result page](../../theories/failed/moonrise.md#earlier-work).
- **Why a fifth.** The loss before sunrise in the Gulf lasts about half an hour, while this test averages two hours. A loss of 35% in the first half hour alone lowers our number by 9.5% and is mostly missed by the rule ([output](results/after_review.txt)).

Added: [review_check.py](review_check.py), the count of a second agent from this text ([output](results/review_check.txt)), and [after_review.py](after_review.py), its points worked out again with our programs ([output](results/after_review.txt)).

```sh
python3 -I review_check.py ATLANTIC_DIR SPERM_ZIP DOLPHIN_ZIP    # about 10 minutes
python3 -I after_review.py BINS                                  # about 10 minutes
```
