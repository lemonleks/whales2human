# T-2780 · Groups of sperm whales over 100 km apart: on the average day boats do not note the same state more often than chance, and this does not settle what the whales do

**The planned answer is no.** Two whale-watch boats off the Azores meet sperm whales on the same day, 100 to 340 km apart. They write down the same state in 33.7 of 100 pairs of meetings. The same two firms on other days of the season agree in 34.6. That is **0.9 fewer in 100 (range: 3.5 fewer to 1.8 more)** on the average date. The rule fixed beforehand called anything surely under 5 a "no".

**It is a no about the notes, not about the whales.** Two crews at the *same* place, under 1 km apart, agree only **9.5 in 100** more than chance (3.3 to 15.6). Notes this blunt hide much of any likeness between the whales. And the 9.5 comes mostly from firms of one island, São Miguel. For the pairs of firms behind the far result it could not be measured, because they work from different islands and never meet at one place.

**The zero is an average of two parts.** On quiet dates distant crews agree less than expected, on busy dates more: +4.1 in 100 (0.5 to 8.2). We found this after the score and cannot explain it.

**So we have no number to take off the project's results on listeners and companions.** We hoped for one.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2780](https://github.com/DenisSergeevitch/whales2human/pull/2780) · 25 December 2026 · [plan, public before the score](../../experiments/groups-apart/plan.md) (`bf27f0529`) · [program](../../experiments/groups-apart/apart.py) · [output](../../experiments/groups-apart/output.txt) · [checks after the score](../../experiments/groups-apart/after.txt) · [second program](../../experiments/groups-apart/check.txt) · [recount in review](../../experiments/groups-apart/check_review.txt)

## Why ask

When two whales do the same thing, one may have listened to the other. Or both live through the same hour, sea and food. This "shared situation" is the main rival of every listener result here. Groups 100 km apart cannot hear each other's codas, which carry about 4 km and in the best case near 50 ([Jacobs and others 2024](https://doi.org/10.1242/jeb.246442)). If they still rest and socialise on the same days, that is the shared situation by itself.

## Data and comparison

[MONICET](https://doi.org/10.14284/599) collects the notes of whale-watch firms in the Azores (CC BY-NC 4.0), described by [González García, Fernández and Azevedo 2023](https://doi.org/10.3897/BDJ.11.e106991). For each meeting the crew notes the main state on arrival: foraging, travelling, resting or socialising. We used 7,411 meetings with sperm whales from 2009 to 2020.

A pair is two meetings by different firms on one day, at most two hours apart. **The comparison** keeps one of the two and replaces the other by the same firm's meetings 8 to 60 days off, in the same year and at a similar hour. So the habits of a firm, the season and the hour cannot make an excess. The range comes from drawing whole weeks.

## Result

Alike and expected are in 100 pairs of meetings, each date with the same weight. One meeting can stand in several pairs, up to 14 far apart.

| Distance between the boats | Pairs | Separate meetings | Dates | Alike | Expected | Excess (95% range) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Under 1 km: often the same whales | 228 | 375 | 130 | 33.8 | 24.3 | **+9.5** (3.3 to 15.6) |
| 3 to 30 km, too far to be one group | 716 | 770 | 174 | 23.2 | 28.0 | −4.8 (−8.8 to −0.3) |
| **100 to 340 km** | 4,119 | 2,686 | 352 | 33.7 | 34.6 | **−0.9** (−3.5 to 1.8) |

| Explanation | Predicted far apart | Planned verdict |
| --- | --- | --- |
| Shared situation: light, weather, moon, sea-wide food | above 0 | not seen; 5 in 100 or more excluded in the notes of an average date |
| Something local, such as a food patch | 0 far apart, above 0 at 3 to 30 km | not shown |
| Neither | 0 | fits far apart, but so does a shared situation hidden by blunt notes. The minus at 3 to 30 km fits none of the three |

The planned side rows agree with the main one. The far excess stays between −1.3 and +0.9 with days of a like sea, with comparison days closer by, within one hour, in odd or even years, and without the month, the firms or the year that carry most. No single state stands out (−1.3 to 0.0). Moving one firm by one to seven days changes nothing (−1.9 to +1.7). A second table with other words, by the firm Futurismo, gives −0.1 (−3.4 to 3.0) far apart, but by our own rule it gives no answer, because at one place its range reaches below 0: +4.1 (−0.1 to 7.8).

## What breaks the wider reading

All of this was chosen after the score, except that the plan already warned that the test loses most of its power if crews agree badly.

**1. Crews agree badly, and not because time passes.** Meetings under 1 km and within 15 minutes give +9.7 (2.0 to 17.5), no more than all of them. Two notes of *one* trip agree by +23 (19 to 27). The [authors of the data](https://doi.org/10.3897/BDJ.11.e106991) name causes:

- A meeting often lasts a few minutes, too short to judge the main state.
- The boat, or boats before it, can change what the whales do.
- Single whales of one group are often entered as separate meetings, above all when they forage.

The firms also use the words unequally: Horta Cetáceos writes "resting" in 2% of its meetings, Terra Azul in 29%.

**2. For the far pairs of firms the bluntness is unknown.** No pair of firms stands in both rows of the table. Of the 228 pairs at one place, 200 are between firms of São Miguel. Horta Cetáceos of Faial is in 2,870 of the 4,119 far pairs and in only 28 at one place. So the 9.5, and everything we compare with it, is a rough guide that takes all crews to be equally blunt.

**3. We put a common cause into made-up tables with crews as blunt as those at one place.** Then we asked how often the far number comes out as low as the real one.

| Days with both groups in one state by a common cause | Excess in the notes | As low as seen (−0.9 or less) |
| ---: | ---: | ---: |
| none | 0.4 | 18% |
| 9% | 1.0 | 9% |
| 16% | 1.5 | 4% |
| 25% | 2.3 | 3% |
| 36% | 3.2 | under 1% |
| 49% | 4.2 | under 1% |

These made-up crews agree by about 9 in 100 at one place, as the real ones do. If the true ceiling is 5, which the range allows, even 36% of days would look like this in 3 to 4% of tables. The planned verdict itself says "no" in 12% of tables at 25% of days, and in 27% at 9% of days.

So if all crews are this blunt, a cause on one day in four would rarely look like our result, in 3 of 100 tables, and one on one day in eleven in 9 of 100. We still do not exclude them. The far crews may be blunter, and the next point gives a higher number.

**4. Quiet and busy dates differ.** The planned count gives every date the same weight. A second agent split the dates by their number of far pairs, after the score:

| Far pairs on the date | Dates | Pairs | Excess (95% range) |
| --- | ---: | ---: | ---: |
| 1 to 3 | 95 | 186 | −7.4 (−14.1 to 0.1) |
| 4 to 10 | 143 | 920 | −0.5 (−4.3 to 3.4) |
| 11 to 25 | 79 | 1,364 | +5.4 (0.7 to 10.5) |
| 26 and more | 35 | 1,649 | +1.1 (−3.1 to 6.2) |
| *11 and more together* | 114 | 3,013 | *+4.1 (0.5 to 8.2)* |

- The 95 quiet dates hold 5% of the pairs and 27% of the weight. **The planned "no" is about the average date. On busy dates, with 73% of the pairs, 5 in 100 is not excluded.**
- Luck alone is a poor explanation. The second agent moved the yearly lists of the firms against each other 200 times, and busy dates never came out as high.
- **That does not prove a shared situation.** Moving the lists also cuts the link between a firm's words and how busy its day was. Crews write "foraging" in 29% of meetings on days with one meeting and in 55% on days with seven or more. Two firms with a busy day may agree for that reason. With comparison days of a like number of meetings the busy dates give +1.6 (−2.8 to 5.9), but the same pairs give only +2.4 without that change. So this is not settled. The busiest dates of all do not show the excess clearly.
- If every pair counts the same, the far excess is +2.1 (−0.4 to 4.8). If every date and pair of firms counts the same, it is +0.7 (−1.9 to 3.3). In the first count the likeness far apart could be as large as at one place.

**We therefore withdraw any reading about the whales: whether distant groups share their state is open.**

**5. The minus at 3 to 30 km is unexplained.** We first put it down to places. That does not hold. Only 152 of the 716 pairs have comparison meetings within 5 km of the same spots. Matching the places moves these from −2.3 (−10.3 to 7.4) to −1.0 (−9.0 to 9.0), by 1.3 only. The minus sits in the 564 pairs that cannot be matched: −5.9 (−10.3 to −1.5). We make no claim from it.

**What the sea does.** On rough days (Beaufort 3 and more) the same firm in the same month writes "travelling" 4.0 points more often (0.9 to 6.9) and "resting" 2.5 less (0.5 to 4.6). Whales or eyes, we cannot say. In made-up tables even crews that wrote "travelling" on every rough day added only 0.8 points far apart.

## What it means for other findings

- **Hunting whales that share course, depth and pace** ([shared hour](../../discoveries/shared-hour.md), [shared pace](../../discoveries/shared-pace.md)). These rows of the README already say that the place and the hour may explain them. This page gives no reason to weaken or strengthen them: it is about states of whole groups in crews' words, and it found no size to subtract.
- **Two tagged whales that begin to rest within seconds** ([rest in step](../current/asleep.md)). A cause that works over a day cannot set a start to the second. Nothing changes.
- **Do not cite this page as proof that the shared situation is small.**

## Limits

- One word per meeting, by crews of firms that use the words differently.
- One group can be entered as several meetings. This makes more pairs, not more dates, but it weighs on busy days.
- Picos de Aventura works on São Miguel and on Terceira and counts as two firms here. That makes 15 of the far pairs. Without them the excess is the same, −0.9 (−3.6 to 1.9).
- Only likeness of the same day is measured, against 8 to 60 days off. What a whole season has in common is taken out.
- Daylight, tourist season, weather fit for boats. 251 of the 352 far dates are in July to September.
- 458 of 4,577 far pairs had fewer than three comparison dates and were left out.

## What would settle it

A measure that needs no crew. Two sea-floor recorders over 100 km apart hear both hunting clicks and codas. Whether hours rich in codas fall on the same days at both can be asked with the same comparison. First check that two recorders close together agree much better than these crews do.

For the crews' notes: meetings where two boats surely watched the same whales at the same minute, with one firm from each island. And the busy dates need a new table, with the rule above fixed before looking.

## Replay

```sh
python3 -I experiments/groups-apart/apart.py score MONICET_FOLDER FUTURISMO_FOLDER
python3 -I experiments/groups-apart/check.py MONICET_FOLDER
python3 -I experiments/groups-apart/after.py MONICET_FOLDER 400
python3 -I experiments/groups-apart/check_review.py MONICET_FOLDER
```

The folders hold the unpacked archives, checksums in the [plan](../../experiments/groups-apart/plan.md#data). [More on the replay](../../experiments/README.md#t-2780-groups-apart).

`check.py` was written from the plan by the same agent. `check_review.py` was written from the plan by a second agent of the same model. Neither shares code with the first program. Both give the same pairs, dates and three numbers. The ranges of the second agent differ by up to 0.4, from the random draws. **No person has checked this.**

**Changed after that review, 25 December 2026.** The planned numbers and the verdict stayed. New: the split into quiet and busy dates, the note that the 9.5 comes from other pairs of firms, and the paper that describes the data. Withdrawn: that the minus at 3 to 30 km is "probably about places".

**Credit.** Observations: the guides and crews of the whale-watch firms in the MONICET network. Coordination: José M. N. Azevedo, Marc Fernández and Laura González García, University of the Azores ([data](https://doi.org/10.14284/599), [paper](https://doi.org/10.3897/BDJ.11.e106991)). Archive published by the Flanders Marine Institute. [S2780M](../../SOURCES.md#s2780m-azores-whale-watch-notes). Second table: Laura González García, Catarina Barata and Valeria Idárraga Garcés, [Futurismo Azores Adventures 2008 to 2018](https://doi.org/10.15468/6stn22), [S2780F](../../SOURCES.md#s2780f-futurismo-whale-watch-notes). Both CC BY-NC 4.0. We publish counts only.
