# Plan: how many sperm whales are there near three recorders of the Gulf of Maine, and does the map used for permits fit?

@lemonleks with Claude Code (Opus 5.6). First version 26 December 2026, 18:30 UTC. Changed the same day at 19:10, 19:35, 21:37 and 22:10 UTC, see [the end](#changed-before-anything-was-counted). At 21:37 UTC the first lot had been listened to (done at 20:28 UTC) and the second was running, and nobody had looked at what is in them.

## Question

[whale-distances](../whale-distances/README.md) tells how far away a whale is. So whales can be counted per area: those nearer than 5 km lie in a circle of 78.5 km². We compare with the map of the Marine Geospatial Ecology Laboratory at Duke University (Roberts and others 2022, [version 8.1](https://seamap.env.duke.edu/models/Duke/EC/)), which is used in the USA to work out how many whales a survey or a wind farm would disturb ([an example](https://www.federalregister.gov/d/2024-23259)). It is a mean of 1998 to 2019, mostly from planes and ships, by month. Its authors [write](https://seamap.env.duke.edu/seamap-models-files/Duke/EC/Sperm_whale/v8.1/SPWH_v8.1_report.pdf) that the whole area was surveyed mainly in summer, "making it difficult to model seasonal dynamics with high confidence", and that surveys by sound may give more data for such maps.

| Whales per 100 km² on the map, within 5 km | December to May | June to November |
| --- | --- | --- |
| Entrance (Northeast Channel) | 0.205 | 0.450 |
| 85 km inside | 0.041 | 0.176 |
| Jordan Basin | 0.005 | 0.011 |

The two halves of the year are those of [Nolan and others 2025](https://doi.org/10.1121/10.0037993), who heard sperm whales in Georges Basin in 87% of the hours from June to November 2023 and in 8.6% from December to May.

## Recordings

Eight stays of recorders with four hydrophones, 2022 to 2025, 214,776 recordings of 5 or 9 minutes, three an hour ([draw.py](draw.py)).

- **Heard before:** 12,615, chosen because somebody had heard clicks near that hour, or for ships. They count as they are.
- **Drawn:** one recording by lot in every six hours of every day from those that we had not heard, 11,896. Each stands for all others of its six hours.
- **Drawn again:** from December to May one more in every six hours at the entrance and three more 85 km inside, 9,403 ([draw_more.py](draw_more.py)).

So hours with and without clicks are in it with their true share. Programs: those of [whale-distances](../whale-distances/) at 8a664b59, unchanged. If a drawn recording cannot be fetched, the others drawn from its six hours stand for it. Nine days of 2023 at `AE22023-705`, 85 km inside, count for nothing, neither as time nor as a sea without whales: mechanical pulses are heard there, and [table.py](../whale-distances/table.py) drops every track of these days.

## The count

[count.py](count.py). A whale is a row of steady clicks from one direction that lasts three minutes or more. Its minutes nearer than 5 km, over all minutes recorded, over the area: that is the number of whales **that click and are followed** at any moment. There are more whales than that. Some are silent, some are missed, and nobody can count here how many never click.

Lone whales nearer than 4 km are looked for again 20, 40 and 60 minutes away, in 762 recordings of the hour before or after (`again.csv`), and at the same place on other days. This tells how often a whale that clicked a moment ago is followed again. It is printed beside the count and corrects nothing.

## Four comparisons

How many whales there are hangs on three things that we know only roughly: distances (the area goes with the square), silent whales, missed whales. In a ratio of two seasons or places they cancel, as far as they are the same in both. So the map is judged by ratios:

1. Entrance: December to May over June to November
2. 85 km inside: the same
3. Jordan Basin over 85 km inside, on the days on which both had a recorder
4. 85 km inside over the entrance, on the days on which both had one

The map is taken for the same months in the same shares. Its span goes from one lower limit over the other upper limit to the reverse. This is wider than its own error.

**"The map does not fit"** only if all of this holds. Otherwise: no contradiction shown, which is not the same as "it fits".

- **Limits.** Our 98.75% limits lie outside the whole span of the map (so all four together are right in 95%). Weeks are drawn again within each recorder, 4,000 times. A lot that found *k* recordings with near whales could as well have found another number: in each try one drawn from a gamma distribution of *k* + ½ takes its place. So a lot without a whale does not count as a sea without one. Draws without any bound stay in
- **Each recorder** (1, 2) or **each calendar year** (3, 4) alone lies on the same side of what the map says for just its months, if it has an hour of near whales or more
- **Without the strongest week** of the side that carries the difference the limits are still outside. The days of this week are left out at both places, and the map is taken for the months that are left
- **Whales with clear pulses only,** as only sperm whales have them: still outside the span
- **Two places** (3, 4): still outside if every distance is wrong by its whole limit against us. For two seasons at one place (1, 2) the same number is shown and has no vote, because an error of distance is much the same in both. If it is not outside, the first sentence of the result says that it leans on this
- **Put right for whales that are missed.** [mixed.py](mixed.py) adds the sound of up to 40 real near whales of each recorder to drawn recordings of both seasons and lets all programs run on the sum. The share of their minutes that is found again nearer than 5 km corrects each season of each place, with the error of this share. The limits are still outside

In each of these "outside" means: on the side on which the count itself is. If one of them cannot be looked at, because something is missing, the comparison is not judged at all.

**If the map were right,** how often would these rules say that it does not fit? In 500 made-up seas for each comparison, twice, whales were added to the recordings that nobody had heard until the ratio was that of the map, singly or six recordings in a row. Then the lot was drawn from them as it was. Not once in 4,000, and again not once with the program as it is now (all rules but the last, which needs the recordings).

**If the map were wrong,** how often would the rules see it? The same made-up seas, with a true ratio that is so many times that of the map, 60 for each number and each length of run ([output](if-the-map-were-off.txt), worked out at 22:38 UTC, before the count, and no rule was changed after it):

| "Does not fit", single recordings / runs of six | 1/8 | 1/4 | 1/2 | 2 | 4 | 8 |
| --- | --- | --- | --- | --- | --- | --- |
| Entrance, December to May over June to November | 0 / 0% | 0 / 0% | 0 / 0% | 0 / 0% | 3 / 0% | 100 / 100% |
| 85 km inside, the same | 33 / 15% | 3 / 2% | 0 / 0% | 0 / 0% | 0 / 0% | 100 / 100% |
| Jordan Basin over 85 km inside | 100 / 100% | 0 / 0% | 0 / 0% | 0 / 0% | 0 / 0% | 5 / 2% |
| 85 km inside over the entrance | 100 / 100% | 0 / 0% | 0 / 0% | 0 / 0% | 0 / 0% | 0 / 0% |

So **"no contradiction shown" would also come out if the map were wrong by a factor of four.** The rules ask for much and see only a gross error.

The absolute numbers stand beside, without a verdict.

## Readings without a vote

Whales per area in rings around the recorder. Circles of 3, 4, 6 and 8 km. Each month. The circle is small: we speak of three circles of 78.5 km², not of the Gulf. The map is a mean of 22 years before ours. A difference can be a mistake of the map, a change since then, or a feature of the place.

## What was known before

This is a count, no blind test. We knew the distances of 3,547 whales in recordings heard before, most from days that were chosen for their whales. If there were no whale at all in the drawn recordings, comparison 2 would give 0.011 (0.002 to 0.051) and 3 would give 3.2 (1.3 to 8.2), and by the rules so far the map would not fit in both. At the entrance the distances of most known whales are still to be worked out, so 1 and 4 are open. What the drawn recordings add, we do not know.

**Looked at on 26 December, 19:35 UTC, after the rules and before the count:** the daily table that NOAA shows for the same recorders, made by JASCO and the University of New Hampshire with other programs ([noaa_days.py](noaa_days.py), [output](noaa-days.txt)). 85 km inside it has sperm whales on 1 of 376 days from December to May and on 98 of 448 from June to November. In Jordan Basin on 39 of 379 and 54 of 490. Days with whales are not whales per area, and the table [misses days](../aeon-season/README.md#a-trap-in-noaas-table). No rule was changed after it.

@yesetsissenov found the season at the entrance first in [#1675](https://github.com/DenisSergeevitch/whales2human/pull/1675): trains of clicks on 111 of 145 days from June to December and on 16 of 153 from January to May. Counting whales per area with fixed recorders is known for deeper water, for example [Solsona-Berga and others 2024](https://doi.org/10.3354/meps14693) and [Ward and others 2012](https://doi.org/10.1111/j.1748-7692.2011.00560.x). There the distance to which whales are heard comes from a model. Here each whale has its own.

## Changed before anything was counted

An adviser (GPT-6.3 Astra) read the first version ([a7e16beb56](https://github.com/lemonleks/whales2human/blob/a7e16beb56/experiments/whales-per-area/plan.md)) and showed from the known numbers alone:

- **The winter lot was too thin.** One recording stood for 18. With whales on few days, 41 recordings with a whale could all have been missed in one of ten lots, and drawing weeks again would not have shown it. Now there is a second lot, and the limits contain what a lot can miss
- **Some checks stood in the text and not in the rule.** Now they are conditions
- **"Years" were stays of a recorder.** Now they are calendar years, and two places are compared on common days
- **"At most 1/*a* times as many" was too much.** Whales that never click cannot be counted. The sentence is gone
- **The test with planted clicks did not test distances.** Now whole recordings are added up

A second reading of the program at 19:15 UTC, with small made-up tables, found that it did not do all that the plan said. Repaired, and the tables are now its test ([test_count.py](test_count.py)):

- **The gamma distribution was only added** to what a lot had found, for *k* = 0. Now it takes the place of *k*
- **Missed whales were put right with the mean of two seasons.** Now each season by itself. A whale found on two tracks at once counted twice, now once
- **Each year was held against the map of all years together.** Now against the map of its own months
- **A check that could not be made counted as passed.** Now there is no verdict without it
- **The made-up seas always gave the lot one hit for a run of whales.** Now the lot is drawn from them

A third reading at 21:25 UTC, by the same adviser, again from the program alone. Repaired at 21:37 UTC:

- **Nine noisy days counted as days without whales.** `table.py` drops all tracks of them, and their time stayed in the count: 267 recordings that stand for 648, of which 504 lie between December and May. That would have made the winter 85 km inside too empty. Now the days are out on both sides, also of the comparison with another place and of the recordings to which whales are added. The reading with them is printed beside it
- **Draws without a bound were thrown away.** If few of the added whales are found again, in some draws none is, and then nobody can say how many there are at most. With 4 of 40 this happens in 1.5% of draws, more than the 0.6% that the limits leave at one end. Now they stay
- **The figure could not be drawn,** a slip in [figure.py](figure.py)

A fourth reading at 21:55 UTC, again by the adviser and from the program alone. Repaired at 22:10 UTC:

- **The strongest week was left out at one place only,** and the map was still taken with its month. In a made-up sea with one week in September and one in November this gave "does not fit" for a count that lies inside the span of the map for November. Now the days go at both places and the map follows. The sea is one of the tests
- **The reading that takes the noisy days as days without whales** had left them out all the same where two places are compared

At 22:40 UTC, still before the count: the table of what the rules can see, and the word "true" is gone from the output about distances of whales that were mixed in, because their distance was estimated, too. Before the count [a program](complete.py) asks whether everything was heard.
