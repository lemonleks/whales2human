# Plan: how near is the next group of sperm whales?

2026-12-25 · @NikitaZhidkov with Claude (Opus 5.6) through Claude Code · written before any distance between two meetings was computed

## Question

A survey ship has met sperm whales. How much likelier than usual is it to meet others on the rest of that day's track, 5 to 20, 20 to 50 and 50 to 100 km away, compared with 100 to 200 km away?

**Why here.** Many pages call whales "together", "alone" or "a separate encounter" by a distance somebody chose. If meetings cluster over tens of km, two groups 15 km apart are not two independent cases. No sound, caller or listener is tested.

**Closest results.** [T-2778](https://github.com/DenisSergeevitch/whales2human/pull/2778) asked it of whaling ships. Their noon positions blur everything below 50 km, and it stayed undecided. [T-2744](https://github.com/DenisSergeevitch/whales2human/pull/2744) showed that survey tables of the Gulf give the ship's place, not the whales'. In print, Nathalie Jaquet's [thesis of 1996](https://dalspace.library.dal.ca/items/75ec96d2-6e78-43f3-a13b-83ea40c064ff), chapter 5, listened from a sailing boat in the South Pacific: 62 meetings with groups, the highest rate 9 to 72 km after the last one, a lower level at 150 to 300 km, little beyond 300 km. She called the clumps super-aggregations, 10 to 70 km across. She compared with one constant rate, so good waters and weather were not taken out. We found no later estimate that uses the searched track of ship surveys.

## What each explanation predicts

Rate = meetings per km searched, over what sea state and the same waters in other years let expect, divided by the same at 100 to 200 km.

| Explanation | 5-20 km | 20-50 km | 50-100 km | dolphins and other whales on the same track | same places, other years |
| --- | --- | --- | --- | --- | --- |
| Groups lie by chance | 1 | 1 | 1 | 1 | 1 |
| Small islands, a few km | raised | about 1 | 1 | 1 | 1 |
| Clumps of 10 to 70 km (Jaquet) | raised | raised | about 1 | 1 | 1 |
| Whole regions of hundreds of km | about 1 | 1 | 1 | 1 | 1 |
| Fog and wind that come and go | raised | raised | raised | **raised** | 1 |
| Fixed good spots | raised | raised | about 1 | 1 | **raised** |
| One group logged twice | raised | about 1 | 1 | 1 | 1, and gone if pairs that one group could have swum are left out |

## Data

**Sample 1, Pacific.** The full log of 55 ship surveys of NOAA's Southwest and Pacific Islands Fisheries Science Centers, 1986 to 2020, as shipped with the R package [LTabundR](https://github.com/PIFSC-Protected-Species-Division/LTabundR) (Eric Keen, Amanda Bradford and colleagues), file `data/noaa_10km_1986_2020.rda`, commit `5f00b83c` of 24 September 2026, CC0. It holds the ship's place every few minutes, whether people were searching, the sea state, and angle and distance of each sighting, so **here the whales' own place is known**. We read it as data with our own reader ([rread.py](rread.py)). Nothing in it is run.

**Sample 2, Atlantic and Gulf of Mexico.** 41 ship surveys of the Northeast and Southeast Centers, 1991 to 2024, through GBIF ([list with DOI](atlantic-surveys.txt), [fetch.py](fetch.py)), read 25 December 2026. The datasets are marked CC0, single rows CC BY-NC 4.0, so we copy no rows. No searched track is given. We rebuild it from all 39,160 rows of whales, dolphins, turtles, birds and litter: the ship is taken to have searched in a straight line between two rows of one day. Places are the ship's, there is no sea state.

The two samples share no survey. Checksums in [inputs.sha256](inputs.sha256). Dropped: the Polarstern sets (rows are nearly all counts of zero) and "Song of the Whale" (a boat that follows sperm whales by ear, so its track is no search).

| | Pacific | Atlantic and Gulf |
| --- | ---: | ---: |
| searched km | 558,459 | 124,081 |
| days, surveys | 4,266, 55 | 1,155, 41 |
| rows with sperm whales | 875 | 1,275 |
| meetings used (made while searching, near-repeats merged) | 691 | 1,081 |
| days with a meeting, with two or more | 483, 128 | 432, 242 |
| other whales and dolphins used | 22,267 | 8,005 |

## Rules

**Searched track.** Pacific: steps between two log lines marked on effort, at most 1 hour, 40 km and 40 km/h. Atlantic: steps between two rows of one survey and date, at most 2 hours and 30 km/h (1 minute at least is counted). Steps are cut into pieces of at most 1 km. A date is the ship's local date.

**Meeting.** A sighting with sperm whales (code 046, also in mixed schools; `Physeter macrocephalus`) made on effort. Rows of one day less than 2 km from the last kept one are one meeting. In the Pacific its place is the ship's place moved by course + bearing and distance (5 sightings lack one, they keep the ship's place). **Others** are sightings without sperm whales of at least one named kind or type; unidentified large whales and cetaceans are left out, they may be sperm whales.

**Expected.** Every 1-km piece carries one made-up sighting, in the Pacific at the angle and distance of a real sighting drawn at random (seed 1), in the Atlantic at the ship. Its expected number is length x sea state x place.
- *Sea state*: Beaufort 0-2, 3, 4, 5, 6 and more, unknown. Meetings over those expected if each survey met them at its own even rate, with 1 added above and below.
- *Place*: meetings per km (after sea state) within 300 km in **other years**, by cells of one degree, with 1,000 km at the overall rate added.

**Count.** For every meeting: the later meetings of that day (Y) and the expected number on the later track of that day (E) by distance from the first meeting. Rings 0-5, 5-10, 10-20, 20-50, 50-100, 100-200 km. **0 to 5 km is shown and not read.** Near = 5 to 20 km. All later meetings count, not only the next. Rate = sum Y / sum E. N, M and P are the rates at 5-20, 20-50 and 50-100 km, each over the rate at 100-200 km.

**Controls, counted alike.**
- *Sight*: others after a sperm whale meeting, with their own expected numbers.
- *Fixed place*: meetings of other years around each meeting.
- *Not the same group*: only pairs, and only track, farther than 2 km + 5.5 km for each hour since the first meeting (sperm whale groups travel 3 to 5.5 km/h, Jaquet 1996).

**Limits**: 95%, from 1,000 redraws of whole surveys.

## Decision, for each sample alone

- **near: yes** if N, N over N of the others, and N over N of other years all have a lower limit above 1. **no** if the upper limit of N is below 1.5. Else undecided.
- **two groups, not one seen twice** if N in the "not the same group" count has a lower limit above 1. Without it the yes stands only as "or the same group again".
- **steep** (small islands) if near and (M - 1) - half of (N - 1) has an upper limit below 0.
- **wide clump** (tens of km) if M, and M over M of the others, have a lower limit above 1. Steep and wide clump can both hold: a peak on a broad foot.
- **"Count two groups as separate from X km on"**: the smallest X of 10, 20 and 50 such that every ring from X to 100 km has an upper limit below 1.5 against 100 to 200 km. If none, we name no distance.

Sample 1 answers. Sample 2 is a second, cruder try of the same rule on other surveys, waters and years. The finding is called "seen in both" only if both say yes. If they differ, both are shown and the wording stays open.

Shown without a verdict: every ring, the share of meetings followed by another within the next 5, 10, 20, 50 and 100 km of searched track, the next day, the mirror (track and meetings before the first one), the survey that carries most left out, and the classes of T-2778 (0-50, 50-100 and 100-200 km against other years).

## What was seen before this plan

Rows, dates, positions, sea state, searched km, days with two or three meetings (the scout and we), and how many km were searched in each ring. **No distance between two meetings, no Y.**

Meetings expected later the same day if the rate were even everywhere: Pacific 5-20 km 8, 20-50 km 15, 50-100 km 18, 100-200 km 10. Good waters raise all of them.

## Trials on made-up seas

[synthetic.py](synthetic.py), outputs [Pacific](synthetic-pacific.txt), [Atlantic](synthetic-atlantic.txt). Kept: every km searched, sea state, the broad map of rich waters, the number of meetings, real angles and distances of sightings. Invented: where and when whales are met. 200 trials for the first five seas, 60 for the others. "x3" means that one standard deviation makes meetings three times as likely. "25 km" and so on is the rough width of a patch. Clumps last ten days. N and M are medians with the 10 to 90% range.

**Sample 1, Pacific**

| Invented sea | N 5-20 km | M 20-50 km | near: yes | near: no | steep | wide clump | a distance is named |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| independent | 0.96 (0.60-1.74) | 1.01 (0.64-1.48) | 2% | 24% | 0% | 3% | 24% |
| days differ (x2) | 0.99 (0.70-1.51) | 1.04 (0.76-1.46) | 2% | 26% | 0% | 2% | 32% |
| sight comes and goes within hours | 1.62 (0.99-2.51) | 1.28 (0.82-1.86) | 4% | 3% | 0% | 6% | 18% |
| the same, three times stronger on sperm whales | 2.64 (1.70-4.57) | 1.61 (1.02-2.83) | 50% | 0% | 10% | 22% | 17% |
| fixed good spots, 25 km | 2.30 (1.50-3.48) | 1.18 (0.68-1.76) | 10% | 0% | 26% | 2% | 16% |
| one group logged twice (15%) | 1.25 (0.77-1.82) | 0.99 (0.74-1.64) | 5% | 13% | 2% | 5% | 15% |
| islands, 10 km | 2.68 (1.76-5.08) | 0.96 (0.64-1.68) | 62% | 0% | 55% | 2% | 22% |
| clumps, 40 km, x3 | 2.82 (2.04-4.33) | 1.50 (1.07-2.09) | 85% | 0% | 23% | 15% | 10% |
| clumps, 40 km, x5 | 7.46 (4.74-12.74) | 2.29 (1.49-3.82) | 100% | 0% | 83% | 55% | 8% |
| clumps, 70 km, x3 | 2.92 (1.82-4.98) | 1.97 (1.27-3.22) | 85% | 0% | 3% | 50% | 15% |
| regions, 550 km, x3 | 1.09 (0.79-1.49) | 1.18 (0.84-1.50) | 2% | 20% | 0% | 5% | 18% |

**Sample 2, Atlantic and Gulf**

| Invented sea | N 5-20 km | M 20-50 km | near: yes | near: no | steep | wide clump | a distance is named |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| independent | 1.00 (0.84-1.27) | 1.00 (0.81-1.29) | 2% | 64% | 0% | 4% | 68% |
| days differ (x2) | 0.98 (0.80-1.22) | 0.98 (0.78-1.23) | 1% | 64% | 0% | 2% | 69% |
| sight comes and goes within hours | 1.36 (1.06-1.69) | 1.09 (0.88-1.39) | 6% | 10% | 3% | 4% | 58% |
| the same, three times stronger on sperm whales | 2.05 (1.58-2.67) | 1.29 (0.98-1.67) | 72% | 0% | 40% | 18% | 40% |
| fixed good spots, 25 km | 1.82 (1.31-2.47) | 1.08 (0.83-1.49) | 6% | 0% | 54% | 9% | 45% |
| one group logged twice (15%) | 1.01 (0.85-1.38) | 1.03 (0.85-1.28) | 5% | 58% | 0% | 2% | 68% |
| islands, 10 km | 1.42 (1.11-2.19) | 0.96 (0.71-1.42) | 40% | 7% | 18% | 5% | 48% |
| clumps, 40 km, x3 | 2.17 (1.73-3.02) | 1.28 (1.07-1.65) | 97% | 0% | 47% | 20% | 45% |
| clumps, 40 km, x5 | 4.03 (2.78-6.69) | 1.72 (1.21-2.69) | 100% | 0% | 90% | 55% | 22% |
| clumps, 70 km, x3 | 2.35 (1.75-3.26) | 1.85 (1.34-2.45) | 98% | 0% | 0% | 68% | 23% |
| regions, 550 km, x3 | 1.11 (0.87-1.38) | 1.10 (0.90-1.47) | 8% | 30% | 0% | 3% | 47% |

**What this says before the score.**
- With no link, a false "near: yes" comes out in 2%, a false "wide clump" in 3 to 4%, a false "steep" in 0%. N, M and P are 1 on average.
- Days that differ, good spots that never move and one group logged twice are kept out mostly: false yes in 1 to 10%.
- **Artefact that the rule does not catch:** sight that comes and goes within hours and changes meetings with sperm whales three times as strongly (on a log scale) as those with other kinds. It gives a false yes in 50% and 72%. So a yes will not rule out such sight. If sight changes all kinds alike, the false yes is 4 to 6%.
- Clumps 40 or 70 km wide are found in 85 to 100%, islands of 10 km in 62% (Pacific) and 40% (Atlantic).
- **The Pacific sample can hardly say "no"** (24% when no link exists), because few km were searched 100 to 200 km on. The Atlantic one can (64%).
- "Wide clump" is found in only 15 to 68% of the seas with clumps of 40 to 70 km. A missing "wide clump" is therefore no evidence against them.
- A distance from which groups can be counted as separate is named in 68% of Atlantic seas without a link, but in only 24% in the Pacific. In seas with 40 km clumps (x3) it is wrongly given as 10 km in 0% and as 20 km in at most 5%.
- Regions of 550 km that fill together do not show, as said below.

## What this cannot show

- Nothing below 5 km, and nothing about who belongs to whom. A clump may be company or a shared patch of food.
- Regions of hundreds of km that fill together raise all rings alike and do not show in N, M or P.
- In the Pacific the ship left its line to look at most groups and came back later. In the Atlantic, whales of one spread-out group may be written as several rows some km apart.
- The search of people on a ship is a daytime one, and a group under water for an hour is missed.

## Replay

    python3 -I fetch.py atlantic-surveys.txt rows.jsonl
    python3 -I prepare.py noaa_10km_1986_2020.rda rows.jsonl FOLDER
    python3 -I synthetic.py FOLDER pacific 200,60      # and atlantic
    python3 -I score.py FOLDER

Needs numpy and scipy.

## Notes after the score and the review, 25 December 2026

Nothing above was changed. What we would now write differently:

- **"Two groups, not one seen twice" does not test what it says.** It only leaves out pairs that one group could have *swum*. One group spread over 5 km or more around its middle and written as several rows mostly passes it, in 92 to 100% of made-up seas with one more row per group ([spread.txt](spread.txt), [review_spread.txt](review_spread.txt)). Read it as "not the same whales met again later". The risk is named under "What this cannot show", but the trials did not cover it.
- **Closest results.** We missed Whitehead and others 2012, [doi:10.1007/s10764-012-9598-z](https://doi.org/10.1007/s10764-012-9598-z), whose Figure 2 gives the rate of meeting whales by distance from the last meeting in both oceans, and also Jaquet and Gendron 2002 and Lettevall and others 2002. They are on the result page.
- **"41 ship surveys".** They are 40 cruises. `AMAPPS_NOAA/NMFS_NEFSCBoat2011` (nearly all seabirds) and `AMAPPS Northeast Shipboard Cruise Summer 2011` share 36 dates and the same places.
- **"Song of the Whale" was dropped as a boat that follows sperm whales by ear.** That is our understanding, not checked in its papers. `Gomex Sperm Whale Survey 2000`, a cruise devoted to sperm whales, was kept, which is not consistent.
- **"Places are the ship's".** Not in all rows of GoMMAPPS 2017, 2018 summer, 2018 winter and AMAPPS Southeast 2016, which jump faster than a ship.
- The rates without these surveys are in [recheck.txt](recheck.txt). The verdicts "near", "steep" and "wide clump" stay. The rule for a separate distance names 50 km without the two cruises of 2000 and 2011, or without AMAPPS Northeast 2016.
