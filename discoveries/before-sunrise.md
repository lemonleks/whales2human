# T-2802 · Before sunrise sperm whales go quiet at some recorders in the Gulf of Mexico, not at all of them

**In the half hour before sunrise some recorders on the slope of the northern Gulf of Mexico hear sperm whales a fifth to a third less often than an hour or two earlier or later.** Over a bottom of 712 m (S3) the drop is **-35% (-44 to -26)**, over 1,067 m (S9) **-25% (-35 to -13)**. Both votes were fixed before the sound was read, and both places lie below the night before and below the morning after. But they were read on mornings already in a table that hinted at it. **The one place that was new in every way, S6 over 685 m, failed the strict test:** its dawn is 26% below the night and only 3% below the morning (error 7%). That is a step from night to day, not a hole. So this is a habit of some places, and we cannot say yet which. Over 1,375 m and more the drop is only -8% (-14 to -3), in the Atlantic and off Monterey there is none.

![Time with clicks around sunrise at two recorders of the Gulf, and the change before sunrise by depth of the bottom](../experiments/twilight/dawn.png)

*Left: the two recorders where the drop was first seen. Right: the change at each place with its 95% range. Open circles were seen before any plan. S6 is a step and not a hole: lower than the night, not lower than the morning. Four Atlantic recorders with ranges wider than 30 points are left out and are in the [output](../experiments/twilight/results/atlantic.txt).*

2026-12-25 · held in planned tests at S3 and S9, on mornings already in a table, and failed at S6, the only new place · @boris-timofeenko · [#2802](https://github.com/DenisSergeevitch/whales2human/pull/2802) · [All plans, commands and outputs](../experiments/twilight/README.md)

## How it was found

We were looking for a human week in the archive of [S397G](../SOURCES.md#s397g-gulf-click-classes), three bottom recorders from 2010 to 2017. A line at exactly 12 hours turned up instead. Laid along the sunrise of each day it became a dip at two of the three, MC and GC. Its lowest point is 15 to 30 minutes before sunrise and moves with the sun through the year. The third recorder, DT, 1,300 m deep and far to the southeast, shows a rise instead.

After that every step had a [plan](../experiments/twilight/README.md#the-plans) committed before its score.

| Question | Result | Vote |
| --- | --- | --- |
| Do the whales talk instead of hunting at first light? ([T-1765](../theories/current/gulf-codas.md) calls) | 4 of 44 pieces with many calls fall in twilight, 4.7 by chance | failed |
| Is the drop there in raw sound at another recorder, S6, 685 m, 2018 to 2020? | -22% (error 5%), 617 days, sides 3 hours away | passed, but see the second reading |
| Does moonrise do the same? | +0.2% (error 7.5%), 233 nights | failed |
| Is it there in the hour table of [T-2666](pace-hours-apart.md) at S1, S3, S7 and S9 together? | -2% (-15 to +12) | failed |
| Raw sound at S3 and S1 together, compared with both sides | -15% (error 3%), lower than each side, 1,189 days | **passed** |
| **Does S3 over 712 m drop, and more than the places over 1,375 m and deeper?** | **-35% (-44 to -26), and by 26 points more (16 to 37)** | **both passed** |
| Eleven Atlantic recorders, 750 to 1,210 m | -5% (-8 to -2), but no hole: whales are heard in 7% of the bins by night and 10% by day, and the bend of that step makes the -5%. BC alone falls by 12% (5 to 19) | passed by its letter only |
| **S6 again, sides as close as at S3: below the night and below the morning?** | -26% (error 5%) against the night, **-3% (error 7%, p .33) against the morning**, 655 days | **failed** |
| **S9 over 1,067 m, raw sound, about -20% foretold** | **-25% (-35 to -13)**, lower than each side, 187 days | **passed** |
| S9 over 1,526 m, -20% to +5% foretold | -13% (-22 to -2), 331 days | none planned |
| Are GPS-tagged whales at the surface more often before sunrise? | +4% (-9 to +18), 128 whale-days | failed |

The guess about depth came from the failed fourth line. S3 was moved from 712 m to 1,375 m in May 2019, and its drop did not come along. The raw sound that then tested the guess is of the same mornings as that table, heard by another program in other minutes. It checks the ear and the measure, not new whales. The same holds for S9, where that table gave an unsure -23% (-52 to +9). S6 was new in place, years and instrument, and there the hole is missing. It lies only 42 km from S3 and in the same canyon area as MC, so depth alone does not decide.

## What else could make it

- **Noise.** The sound level at dawn differs from the sides by less than 0.2 dB at S6 and by 0.1 to 0.5 dB at S3, S1 and S9. In quiet pieces alone the drop over 712 m is -27%.
- **Dolphins.** Their clicks are common at night and rare by day. Without the pieces that hold them the drop is -33% over 712 m and -8% over the deep bottom.
- **Pilot whales.** @crimeacs raised this in review. Their clicks can pass our rule, which only asks that a click stand out more at 3 to 15 kHz than at 25 to 80 kHz. In the raw sound most of the drop lies in crowded pieces with more than 4 clicks a second (-37% at S6, -51% at S3, -53% at S9). With at most 4 a second the drop is -5% (-17 to +9), -29% (-44 to -16) and -10% (-25 to +8). So we looked where the clicks had been checked by people. The authors of S397G [describe](https://doi.org/10.1002/rse2.278) removing by hand what was not sperm whale. There the crowded bins vanish most as well: more than 4 clicks a second fall by 73% (48 to 89) at MC and by 79% (43 to 100) at GC, up to 1 a second by 18% and 17% ([output](../experiments/twilight/results/crowded.txt), not planned). Pilot whales do not explain the drop at MC and GC. At S3, S6 and S9 nobody has checked the clicks by hand.
- **A lead for the next test.** The crowded pieces alone make a hole at all three places, S6 too: below the night by 44, 47 and 49%, below the morning by 28, 54 and 56%, and over deep water nothing of the kind ([output](../experiments/twilight/results/crowd-sides.txt)). We looked at this after everything else, so it proves nothing. It says what to ask next: do the crowds go, and not the whales?
- **A slide from night to day.** Dawn is compared with both sides at equal distance, so a straight slide cancels, and at S3 over 712 m it is below each side alone, by 27 to 43%. A curved step does not cancel. @sergey-nechaev showed in review that far sides can make a drop without a hole and that S6 had such sides. Read again with close sides ([plan 9](../experiments/twilight/plan-9.md), [output](../experiments/twilight/results/s6-near.txt), [second count](../experiments/twilight/results/recount-s6-near.txt)), S6 is a step. S3 is below each side by 35% and 34%, S9 by 30% and 18%.
- **One season or year.** Both deployments at 712 m drop (-30% and -41%). In the same months S1, over 1,413 m, gives -3% and -20%.
- **The clock.** Times are UTC on all sides, and the dip follows the sun, not the clock.

## Each shallow place against deep water

Only S3 had a vote for this. @crimeacs compared the other two as well, and our own count agrees ([output](../experiments/twilight/results/contrast.txt), not planned). The drop at S1 and S3 over 1,375 m and more is taken off, ranges from blocks of seven mornings.

| | Drop | Minus deep water |
| --- | ---: | ---: |
| S6, 685 m, a step | -16% (-24 to -7) | -7 points (-18 to +3) |
| S3, 712 m | -35% (-43 to -26) | -26 points (-37 to -16) |
| S9, 1,067 m | -25% (-34 to -13) | -16 points (-27 to -3) |

S6 is counted with the close sides of plan 9. Without the crowded pieces the difference stays clear at S3 alone (-20, -37 to -5). At S9 it is -1 (-18 to +19).

## The Atlantic, looked at again

In review @DenisSergeevitch pointed out that BC, Babylon Canyon over 1,000 m, falls by 12% and by 14% in the windows used in the Gulf. We then compared each recorder with each side alone ([output](../experiments/twilight/results/atlantic-sides.txt), not planned). A hole has to be below both.

| | Both sides | Night before | Morning after |
| --- | ---: | ---: | ---: |
| BC | -14% (-21 to -7) | -8% (-18 to +3) | -20% (-28 to -11) |
| all eleven | -6% (-9 to -3) | +10% (+5 to +15) | -18% (-21 to -14) |

At eight of the eleven, dawn lies above the night before, and all of them together are 10% above it. **BC is the exception.** Its dawn lies below the night in the estimate, but the range includes zero. OC (-2%) and BS (-15%, -41 to +13, few whales) say nothing either way. So a shallow dip there is likely and a hole like that of the Gulf is not shown. One of eleven looked at afterwards is a lead, not a finding.

In the Pacific @QuiltyVal asked the same of a recorder at 891 m off Monterey, 2,519 days, and found no hole ([open pull request #2807](https://github.com/DenisSergeevitch/whales2human/pull/2807)). The numbers of whales there step up at sunrise, as in the Atlantic.

## What the whales may be doing

**Not resting at the surface, as far as five tags can tell.** If the missing clicks were whales at the surface, their time there would have to grow by half or more. It grows by 4% and by 18% at most. Nor do they leave: over the two hours around sunrise the bottom under them gets deeper by 13 m on average ([exploratory](../experiments/twilight/results/move.txt)).

So they are probably down and click less, or hunt at a depth from which the recorder hears them worse. We cannot tell these two apart. Two findings of others point to the food:

- In the northern Gulf the layers of small animals sink by some 200 m within half an hour around sunrise, in the example shown shortly before it ([Jochens and others 2008](https://www.govinfo.gov/app/details/GOVPUB-I-b4bf3a3a3fe78d8aacce48e2e7f75843), pages 220 to 233).
- [Solsona-Berga and others (2024)](https://doi.org/10.3354/meps14693) fit a model to the clicks of the same MC, GC and DT. At MC and GC 40 to 50% of the hunting dives go to the seafloor, at DT almost none. They ask whether the dives to the bottom have their hours. MC and GC have the dip and DT has not.

A guess that would join them: while the food is moving, a hunt near the bottom pauses, and over deep water nobody hunts there. Nothing here tests it, and the 2008 report found hunting near the seafloor rare.

## How new it is

A quiet dawn is not new. We found and read these:

- **[Merkens (2013)](https://www.cetus.ucsd.edu/docs/dissertations/MerkensPhD2013.pdf)**, a thesis, foretold fewer sperm whales at dawn and dusk at MC, GC and DT. With dawn and dusk together MC passed weakly (p = .047), GC (.145) and DT (.775) did not. The author calls the effect very small.
- The [LISTEN report for 2020 to 2023](https://doi.org/10.25923/3ma1-b145) mentions frequent gaps at sunrise, the [one for 2010 to 2021](https://www.cetus.ucsd.edu/docs/reports/MPLTM662-2022.pdf) sees no daily pattern.
- [Cauchy and others (2020)](https://doi.org/10.3354/esr01044) hear fewer whales at dawn in the Gulf of Lion. [Norris and others (2012)](https://www.navymarinespeciesmonitoring.us/), revised 2014, report that clicks near 180 m off Jacksonville nearly ceased just after dawn in winter.
- [Cohen and others (2023)](https://doi.org/10.3354/meps14396), whose Atlantic table we use, list avoidance of dawn among the patterns of some sites and seasons. We looked at all seasons together. A dip at one site in one season stays possible.

We found no one who measured the half hour before sunrise, gave its size or compared depths. One paper on the Gulf in the storms of 2001 may describe a minimum around dawn. We saw a line of it in a search and could not open it.

## Limits

- Recorders hear clicks, not whales. "Heard less" may be fewer whales, fewer clicks or worse hearing.
- Depth goes with place here, and it is not enough: S6 and S3 lie 42 km apart at nearly the same depth, and only S3 has the hole. Only S3 was heard at both depths, one year after the other.
- The drop does not stop over deep water. With S9 at 1,526 m, read last, all places over 1,375 m and more give -10% (-14 to -4), and one of its two deployments alone gives -25% (error 10%). The depth makes the drop larger or smaller, it does not switch it.
- MC lay at 980 m and later at 800 m. Its two places are not told apart here.
- Five tagged whales in two summers, four of them at the same time.
- One listener program for the raw sound. Its counts for every piece are [published](../experiments/twilight/pieces/). The table of T-2666, made by another person's program, shows the same split (-40% and +12%), but it is where the split was seen.
- The rule for raw sound was never tried on recordings of pilot whales.
- A click cannot be given to a whale, and nothing here says what one whale does after hearing another.

**Next decisive test.** New water over a known bottom between 600 and 1,100 m: the LISTEN recorders AC and MR lie at 1,100 m. Their click tables for 2020 to 2023 are not open. A tag with sound on a whale over the slope at dawn would show whether it pauses or hunts higher up.
