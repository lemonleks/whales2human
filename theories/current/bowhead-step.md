# T-2792 · Do bowhead whales far apart dive in step, or only keep the same clock?

**The planned test says yes, but the yes is fragile.** Two bowhead whales tagged in Greenland in April 2010 were up to 130 km apart. The offset between their slow diving cycles was steadier on the true day than when one record was moved by whole days: first of 17 days in one week and first of 19 in another (joint p 0.003, limit 0.02). By the plan that is more than a shared clock gives.

**A stricter count does not give a yes.** Each whale also tends to linger near a favourite point of its own cycle, and that alone raises our score. With that part taken off, p is 0.155 and the first week falls to place 8 of 17. The review added this count after the result. It finds made-up linked whales almost as often as the planned one (84% against 90%).

**That one whale followed the other is not shown.** The match rests on days when both whales had slowed down, not on days when both kept a daily rhythm. Depth itself did not match better: for three days of the first week one whale stayed deep while the other stayed shallow.

This is one pair in one spring. No calls were recorded, so nothing here is about sound.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2792](https://github.com/DenisSergeevitch/whales2human/pull/2792) · 25 December 2026 · [plan, public before the score](https://github.com/NikitaZhidkov/whales2human/blob/bdac94b982da562380783f1033d450373e149dc0/experiments/bowhead-step/plan.md) · [output](../../experiments/bowhead-step/score.txt) · [review](../../experiments/bowhead-step/review_check.txt). A second agent of the same model did the review. No person has checked the work.

## The claim we tested

[Podolskiy, Teilmann and Heide-Jørgensen (2024)](https://doi.org/10.1103/PhysRevResearch.6.033174) read depth recorders on twelve bowhead whales in Disko Bay. Two of them, BW05 and BW10, were tagged at the same time and swam 5 to 352 km apart. The authors report that the two kept in step for up to a week while within about 130 km, the furthest a bowhead's call may carry, and lost step when BW05 left the bay. Their abstract gives about 100 km. They prefer the reading that the whales heard each other, and say plainly that food following the daily light is the other one.

"In step" is not about single dives. A whale spends some hours diving deep and some near the surface, and then the cycle starts again. Its *phase* is the point it has reached in that cycle, like the hand of a clock. Two whales are in step when one hand stays a fixed distance behind the other, even if one whale dives much deeper.

**We did not have the depth files.** They are in the journal's supplement. The page loads that list through a browser script beside a check for robots, and we did not go round it. We read the authors' curves from the figures of the article (CC BY 4.0). Our reading matches their printed difference between the whales with a median error of 0.03 of a cycle.

## Result

A whole-day shift keeps the hour of day and takes away the company. The *lock* is 1 when the two phases keep a perfectly fixed offset and 0 when they keep none.

| Days with the whales within 130 km | True day | Wrong days, middle | Wrong days, highest | Place of the true day |
| --- | ---: | ---: | ---: | ---: |
| 1 to 8 April | 0.45 | 0.20 | 0.38 | 1 of 17 |
| 19 to 25 April | 0.55 | 0.26 | 0.42 | 1 of 19 |

The lock is moderate. Made-up whales that take over each other's state within four hours reach 0.67. With 100 km in place of 130 km, a side reading of the plan, the true day is again first (0.41 of 19 days, 0.64 of 20, joint p 0.003).

The authors' other two signs say little:

- **A flat difference for up to a week.** By our measure their printed curve is flat for 6.3 days. Four of 16 wrong days are at least as flat (4.6 to 7.5 days). Our own reading gave 9.6 days on the true day, longer than any wrong day, but it miscounts whole cycles, so we go by the printed curve. Wrong days can only be read our way, so this comparison is rough. Made-up whales with no link stay flat for 8.8 days.
- **Out of step beyond 130 km.** The lock there was 0.06, place 12 of 13. Wrong days are low too (middle 0.19), so BW05 was out of step with everybody.

## Why the yes is fragile

| Check | 1 to 8 April | 19 to 25 April | Joint p | Chosen |
| --- | --- | --- | ---: | --- |
| **The planned test** | 0.45, place 1 of 17 | 0.55, place 1 of 19 | **0.003** | plan |
| BW10 held, BW05 moved | 0.45, place 8 of 17 | 0.55, place 1 of 19 | 0.062 | plan, side reading |
| Same whales from Figure 4, a coarser picture | 0.41, place 3 of 22 | 0.44, place 4 of 23 | 0.069 | plan, side reading |
| The same on the wrong days of the main test | 0.41, place 2 of 17 | 0.45, place 3 of 19 | 0.043 | after the score |
| The same, BW10 held | 0.41, place 7 of 17 | 0.45, place 7 of 19 | 0.39 | after the score |
| **Without each whale's favourite phase** | 0.29, place 8 of 17 | 0.36, place 2 of 19 | **0.155** | review, after the score |
| The same, BW10 held | 0.29, place 6 of 17 | 0.36, place 2 of 19 | 0.108 | review, after the score |

**Favourite phases.** If each whale lingers near one point of its cycle for its own reasons, the offset between them looks steady although neither attends to the other. The stricter lock subtracts what the two habits give by themselves. It then puts the first week in the middle of the wrong days. It is not a blind measure: it says yes for 84% of made-up pairs that copy each other within four hours and for 1.9% of pairs without a link. Among linked made-up pairs that pass the planned test, only 12 of 567 score as badly on the stricter one as the real pair ([review_made_up.txt](../../experiments/bowhead-step/review_made_up.txt)). So do few unlinked ones (1 of 12), so this weakens the yes without turning it into a no.

**The match comes from slow days.** The review cut each week in two after looking at the curves:

| Days | Cycles a day, BW05 and BW10 | Lock | Place of the true day |
| --- | --- | ---: | ---: |
| 1 to 4 April | 0.84 and 0.89 | 0.36 | 13 of 21 |
| **4 to 8 April** | 0.57 and 0.55 | 0.63 | **2 of 20** |
| 19 to 21 April | 0.92 and 1.22 | 0.53 | 7 of 22 |
| **21 to 25 April** | 0.56 and 0.37 | 0.62 | **1 of 21** |

While both whales went through about one cycle a day, the true day was nothing special. It stood out when both had slowed to about half a cycle a day and stayed near one phase. This is not a picture of two whales repeating a daily pattern together.

## Why "one followed the other" is not shown

**Depth itself did not match better on the true day** (rank correlation, Figure 4, after the score): −0.27 in the first week, last of 17 days, and +0.40 in the second, third of 19, joint p 0.41.

- **The first week is a difference in level that lasts for days, not opposite hours.** On 4 to 6 April BW05 stood at 265 to 296 m on the article's depth measure and BW10 at 106 to 122 m. With the running mean of 24 hours taken off, the rise and fall within the day matched weakly (+0.21), still worse than on 15 of 16 wrong days.
- The authors say themselves that the whales aimed at different depths.

We asked made-up whales what to expect:

| Made-up pairs that pass the planned test | Number | Depth correlation below 0 in the first week | Other whale held: p above 0.05 |
| --- | ---: | ---: | ---: |
| Linked, copying within 2 to 8 hours, or one following the other | 700 of 1,000 | 0 | 21 |
| Linked, and each with the real whale's depth level of the day (review) | 259 of 400 | 4, none below −0.27 | not run |
| Not linked, same clock | 28 of 1,500 | 10 | 9 |
| Not linked, a strong shared cause that changes from day to day | 120 of 250 | 22 | 10 |

So the first week of the real pair does not look like whales that copy each other, even when the made-up whales are given the real difference in level ([review_levels.txt](../../experiments/bowhead-step/review_levels.txt)). It looks more like the few unlinked pairs that pass. A link in timing alone, without regard to depth, was not simulated and stays possible. That is closer to what the authors propose.

## What does not explain the yes

These checks were chosen after the score. They use the planned lock, so none of them answers the two objections above.

- **A common reaction to tagging.** Both whales were tagged on the evening of 31 March. Without the first one, two or three days the joint p is 0.009, 0.014 and 0.008.
- **The common end of the records.** Without the last day it is 0.015.
- **One single day.** With any one day left out, the true day is first or second in its week. Several slow days together do carry the result, as shown above.
- **The picture.** Black dots cover red ones, but only on the true day. When wrong days get the same cover, the true day is still first in both weeks, also with other colour limits ([check.txt](../../experiments/bowhead-step/check.txt)).
- **Our reading of the curves.** With the authors' printed difference on the same columns the lock is 0.40 and 0.55, still above every wrong day, in the first week only just (0.38).
- **Being close.** On the days 80 to 130 km apart the lock is 0.65 and 0.56, but the pieces are two days long and the places are 4 of 21 and 2 of 22 (p 0.043). This is weak support for the distance in the claim.

## Other whales

- **Strangers.** Read from Figure 4, BW05 matched BW09, a whale of 2011, as well as BW10 or better in 11 of 20 placements in the first week and 0 of 21 in the second. With BW01, a whale of 2008, it was 6 of 24 and 11 of 26. Whales that never met can look equally in step.
- **The third whale.** BW07 carried a tag from 19 to 23 April 2010. It was not in step with BW05 (place 13 of 22) or BW10 (13 of 25). The authors also saw less than a day.
- **Too little to tell.** BW08 (March 2010) fits only 1 and 3 placements and matched BW05 as well as BW10 did in 0 and 1 of them. BW12 (2018) fits one, and did not.
- The pair of May 2018 shares under three days and was not scored.

## Limits

- **A yes cannot name the cause.** Food, ice or weather that changes from day to day for the whole bay would also favour the true day. Made-up whales with a strong cause of that kind and no link pass in 44 to 48% of runs. The whales' own clock alone passes in 1 to 3%.
- One pair, about nine slow cycles of each whale in the two weeks together.
- The stricter lock and the split into slow and daily stretches were chosen by the reviewer after the result was known. They are reasons for doubt, not a second verdict.
- We had seen the printed result of the true day, and a small printed inset that hinted at no difference between days. The answer went against the hint.
- The curves come from pictures. The first thing to do with the depth files is to repeat this test, with the stricter lock fixed in advance.
- **Settled in the program, not in the plan's text.** [read_figures.py](../../experiments/bowhead-step/read_figures.py) was committed with the plan, but the plan leaves out some constants of the reading. Distance: 0 km is row 1334; the line is ink with every colour below 110 and less than 60 apart; the dotted line (rows 1213 to 1217) and two columns each side of the axis ticks are skipped. Figure 4: 1 March is column 121.5 and 92 days are 1,676 columns; the crop of each whale and the ink rules stand in the program. The review reached the main count from the plan's text and had to read the row of 0 km off the figure.
- **Dates, without effect here.** Figure 4 stands two days earlier than Figures 6 and 7 for the same whales. [Table 1 of the 2013 study of these tags](https://animalbiotelemetry.biomedcentral.com/articles/10.1186/2050-3385-1-15/tables/1) gives 31 March for BW05 and 19 April for BW07, which fits Figures 6 and 7. We read that table as text taken from the web page, not from the printed page, so check it before calling this a slip.

## Next test

First the same pair from the depth files, with single dives. Then several whales tagged in one bay for weeks, with a sound recorder there. If a whale follows another, step should be lost when a pair moves apart *and* be kept with a third whale that stays near. If the bay sets the pace, all whales in it stay in step whatever the distance between them.

## Replay

```sh
pdfimages -png -f 5 -l 6 article.pdf fig      # version 26.02.0; checksums are in the plan
cd experiments/bowhead-step
python3 -I read_figures.py fig-002.png fig-000.png curves.npz
python3 -I score.py curves.npz                # score.txt
python3 -I after.py curves.npz                # after.txt
python3 -I after_depth.py fig-002.png curves.npz
python3 -I check.py fig-002.png               # a second reading, written apart
python3 -I made_up.py 1500                    # made_up.txt; add 9 for the last cases only
python3 -I after_made_up.py 250
python3 -I review_check.py fig-002.png fig-000.png   # the review: a count from the plan's text, then its own checks
python3 -I review_made_up.py 200
python3 -I review_levels.py curves.npz 100
```

Data and figures: E. A. Podolskiy, J. Teilmann and M. P. Heide-Jørgensen, *Physical Review Research* 6, 033174 (2024), CC BY 4.0. The pictures and the curves read from them are not in this repository, only scores and a few daily means.
