# Plan: does a hunting whale make slow clicks more often in company?

Written on 2026-12-25, before any count below was made for 2023 to 2025. Owner @1nkfox, with a Claude Code agent. Follows [T-2122](../../discoveries/slow-click-audience.md) by @abarsegov and uses its tables.

## Question

Three answers are on the table.

- **More.** Off Kaikoura, males followed through whole dives made slow clicks at a higher rate when more whales were heard around them ([Fernandes 2016](https://doi.org/10.26021/8676), a thesis of which we could read only the abstract). T-2122 does not mention it.
- **As many.** T-2122 set recordings with slow clicks against others an hour or two away. Each other whale changed the odds by x1.02 (0.87 to 1.21): "no audience effect".
- **Fewer.** The figure of T-2122 has a dashed line. If every whale made slow clicks as often as a lone one, 49% of the recordings with six whales would hold some, and 11% do. Read like that, each whale in company makes far fewer.

T-2122 counts recordings with slow clicks, whoever makes them. We count the calls of the hunting whales themselves and ask how they grow with the number N of whales that hunt: **calls in a recording = rate of its day x N^g**.

| g | Meaning | At six whales, each one makes |
| ---: | --- | --- |
| 0 | a company calls like one whale | a sixth of the slow clicks of a lone one |
| 1 | every whale at its own pace | as many |
| 1.6 | an audience effect as large as T-2122 looked for, odds x1.25 for each other whale | three times as many |

The sound is the usual clicks of other whales. The behaviour is slow clicks of a whale that hunts in the same recording of 5 or 9 minutes. Both are counted in the same recording. So this is no forecast, and it does not tell who heard whom.

## Seen before

This is not a blind test. The recordings are those of T-2122 and [T-2038](../../discoveries/slow-click-listeners.md), and we have read everything published on them: for all seasons the score, the share of recordings with slow clicks by N, and the score split by whether the caller also hunts (x0.91) or not (x1.03).

Not published and not seen by us for 2023 to 2025: the calls of hunting whales by N, who calls beside a lone whale, and what the published score would be under each of the three answers.

2022 was used to make this plan ([output](development.txt)): g 0.70 (0.29 to 1.09), 130 calls.

**Two ideas that failed on 2022:**

- Made-up callers, drawn inside blocks of six hours, gave T-2122's score as x0.92 where whales ignore company. That came from our way of drawing: controls lay outside the block. Drawn inside the published sets they give x1.00, as T-2122 assumed.
- Large companies might come at times when few whales make slow clicks. Then the slope should be gone within a day. It is about the same inside 6 hours (0.61), a day (0.70) and a week (0.79).

## Data

[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks), Northeast Channel, from the tables only. No sound is read again. `2023` is AMAR700, February 2023 to February 2024. `2024` is AMAR370, April 2024 to April 2025.

| Table | Rows 2022, 2023, 2024 | SHA-256 begins with |
| --- | ---: | --- |
| `slow-listeners/SEASON-bouts.csv` | 439, 332, 298 | 878f60ef, 173ab141, 65db8ffb |
| `slow-listeners/SEASON-recordings.csv` | 3654, 3030, 2695 | 22ec33ad, fdcc87b1, 62cef8f0 |
| `slow-audience/SEASON-around.csv` | 3654, 3030, 2695 | 10e63583, b502355a, c810d492 |

## Count

1. **Hunting whale:** a direction in `around.csv`. T-2122 lists one if it has 30 clicks or more within 6 degrees and 20 intervals of 0.25 to 1.6 s, 13 degrees or more from the next. N is their number in the recording.
2. **Caller:** the bouts of a recording in `bouts.csv` are taken in order of their beginning. A bout less than 15 degrees from any bout of an earlier caller belongs to the first such caller. The direction of a caller is that of its first bout.
3. **Call of a hunting whale:** m is 1 if a hunting whale of the recording lies less than 6 degrees from the caller, else 0. A caller that does not hunt can have one there by chance: p is the share of the 61 turns by 30, 35, ... 330 degrees after which it would. The caller counts as (m - p) / (1 - p) calls, which is 0 on average for one that does not hunt. y is the sum over the callers of a recording.
4. **Blocks:** days in UTC, each season by itself, recordings of up to 400 s apart from longer ones. Recordings without a hunting whale are left out.
5. **g** solves: sum over recordings of y ln N = sum over blocks of (y of the block) x (mean of ln N in the block with weights N^g). This is the Poisson likelihood with a free rate for each block.
6. **Interval:** 2.5 and 97.5 percentiles of 2,000 draws of whole weeks. A week is seven days counted from 1 January 1970, for each season, as in T-2122. Weeks with a hunting whale are drawn.

## Rule

[`company.py score 2023 2024`](company.py), once, both seasons together.

**1. Decides.** Fewer than 100 calls or 12 weeks: no verdict.

- **More in company** if the lower end is above 1.
- **Not more in company** if the upper end is below 1.6. Otherwise undecided.
- Besides, **fewer for each whale** if the upper end is below 1, and **not one voice** if the lower end is above 0.

**2. Is the published score at odds with one voice?** In each published set, a recording with slow clicks and those without 1 or 2 hours away at the same minute, the caller is replaced by any whale that hunts in one of these recordings, drawn with weight N^(g - 1). Others are the whales more than 90 degrees from it. 300 made-up studies with g = 1 and 300 with g = 0, mean of their log odds. The published score excludes one voice if its lower end, 0.87, is above the value expected for g = 0.

**3. Is the dashed line right?** It takes all slow clicks heard with one hunting whale for calls of that whale. In recordings longer than 400 s with N = 1 we count how many of the callers are that whale, as under 3 above. If the whole interval lies below one half, most are others, and the line is wrong by its own words. With `first` the share of these recordings with slow clicks and `own` the calls of that whale for each of them, the line at six becomes 1 - (1 - first)(1 - own)^5 in place of 1 - (1 - first)^6.

**Reported without a vote:** blocks of 6 hours and of a week, a match within 15 degrees, rows of 7 slow clicks or more, directions closer than 30 degrees taken as one whale, long recordings only, each season alone, the calls of hunting and of other whales by N.

**We expect** "not more in company" and "not one voice", about x0.75 for the published score under one voice, and that most slow clicks heard beside a lone whale are not its own.

## What the test can see

Made-up callers on the lists of 2022, taken twice to stand for two seasons ([output](power.txt)). A third of the callers of each day are its hunting whales, the others come from any direction.

| True g | More in company | Not more | Fewer for each whale | One voice excluded |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0% | 100% | 100% | 2% |
| 0.5 | 0% | 100% | 82% | 90% |
| 0.7 | 0% | 100% | 44% | 100% |
| 1 | 2% | 88% | 3% | 100% |
| 1.3 | 44% | 30% | 0% | 100% |
| 1.6 | 90% | 3% | 0% | 100% |

So an effect as large as T-2122 looked for is found in 90% of studies and missed as "not more" in 3%. A smaller one, g = 1.3, is a matter of luck. The real seasons may hold more or fewer calls than 2022.

## What it cannot tell

- **Why g is below 1, if it is.** Whales may hold back in company, or larger companies may hold more whales that never make slow clicks, such as females. [Mostly large males](../../discoveries/crowd-pace.md) are heard at this place, so the second is less likely, and we cannot exclude it.
- **Whales that make slow clicks and do not hunt** in that recording. They were two thirds of the callers in 2022.
- **Crowds.** Two whales less than 13 degrees apart are one in the tables. A caller next to another whale may then miss its own entry. The reading with 15 degrees covers that. Rows of slow clicks are found about as well in a crowd as beside one whale (84 to 92%, T-2122).
- **Chance rows.** Up to a quarter of the rows of slow clicks may be chance (T-2038). If they come from the clicks of hunting whales they pull g towards 1.
- **Another place.** These are the same recordings as in T-2122, one place, and the same whales may return.

## Outcome, 2026-12-25

Scored once with `company.py` as frozen in 842215c68. [Output](test.txt).

1. g **0.33 (-0.10 to 0.78)**, 167 calls in 82 weeks. **Not more in company, fewer for each whale.** One voice is **not excluded**, against our expectation. The seasons differ: 2023 -0.13 (-0.58 to 0.27), 2024 0.99 (0.15 to 1.96). "Fewer" hangs on 2023: 2022 and 2024 together give 0.80 (0.42 to 1.22).
2. With one voice the published score would be x0.74, at its own pace x0.97. Its lower end, 0.87, is above 0.74, so **it excludes one voice** for whales more than 90 degrees from the caller.
3. Of 68 callers beside a lone hunting whale 18.0% (7.7 to 29.4%) are that whale: **most are others**. The line at six is 17.4% (11.0 to 24.2%) in place of 44.6%, and 11.2% are seen.

Our run of the published score gives x1.03 (0.87 to 1.22) where the page has x1.02 (0.87 to 1.21). By rule 2 a caller has one direction, that of its first bout. The published program measures the 90 degrees from every bout. This changes 2 of 421 sets, and with every bout our point is the published x1.02 too.

[`recount.py`](recount.py), written from this text, gives the same counts and points ([output](recount.txt)). What was looked at after the score is in [`after.py`](after.py) and [`hidden.py`](hidden.py).
