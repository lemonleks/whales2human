# Western end of Georges Basin, 2022 to 2024: "cannot tell", and no whale followed from February to May

**We had expected sperm whales here in spring, because NOAA's table has them in spring 2023. In three years of sound we followed none from February to May.** Our own rules, public before each count, say "cannot tell" both times: whales are too rare here for a verdict.

| Recordings drawn by lot | February to May | July to October |
| --- | ---: | ---: |
| 2022 and 2024, a whale followed in | 0 of 2,080 | 7 of 1,968, four of them no whale (see below) |
| 2023, the control | 0 of 1,024 | 6 of 984, one of them no whale |

## The first count, 2022 and 2024

In 5,100 recordings our programs follow a whale in 8. The eighth is from November. By the [rule](plan.md) (8acf73f60e, additions 7d7e1751b2, scored once on 27 December 2026, 01:21 UTC) this is **"cannot tell"**: the ratio is 0 with 95% limits up to 1.78 ([output](score.txt)).

Four of the eight are hardly a whale. On 28 July 2022 they come from one direction within 0.8 degrees over 14 hours ([table](machines.csv)). Whatever it was, it did not move. The other four are single recordings on four days, two of them with the pulses of a sperm whale ([visits](beside.txt)).

## The control year, 2023

NOAA's table has sperm whales here on 44 of 108 days from February to May 2023 and on no day after 14 May. If we can follow whales on such days, our two empty springs mean something.

**By the [rule](year_2023.py) (6945de95d3, counted once at 01:51 UTC): "cannot tell"** ([output](year-2023.txt)). On these days we followed no whale in any of 344 recordings. The upper limit is 1.07%, and that would still allow 9 recordings with a whale in the other two springs.

**Seen afterwards: we cannot confirm the table's spring at this place.** Of its 43 whole days with whales we have 344 recordings, an hour of sound a day, and in none of them we followed a whale for three minutes. Is that much? The fair comparison is the same year, the same analysis and the same months ([program](confirmed.py), [output](confirmed.txt)):

| February to May 2023, days with sperm whales in NOAA's table | We follow one, with all that we heard | With one recording by lot in every six hours |
| --- | ---: | ---: |
| Entrance of the Gulf | 8 of 13 (124 minutes a day) | 3 of 13 (30 minutes) |
| Jordan Basin | 3 of 6 (67 minutes) | 1 of 6 (32 minutes) |
| **Western end of Georges Basin** | **0 of 43** (61 minutes) | **0 of 43** (30 minutes) |

The first column flatters the other two: there we had heard more, and a part of it because it had many clicks. From the second these recordings are missing. The truth lies between. In other years we follow few in spring as well: over all eight other recorders and years on 22 of 88 such days from February to May, by lot on 9 of 86, and on 355 of 523 in the other months.

- We follow a whale on six days of 2023, all after 13 June, and the table says "no" on each. Two of them (14 June, 5 July) come from directions that stand still all year, so they are something on the recorder. The rest is five recordings on four days: 22 July, 10 September, 26 and 27 October. Three of these have the pulses inside their clicks that only sperm whales have ([bearings](bearings-2023.csv), [pulses](pulses-2023.csv.gz))
- If a steady row of one minute is enough, 45 recordings have one ([program](minutes_2023.py), [rows](minutes-2023.csv)). We leave out what comes from four directions that stand still (6 degrees around bearing and height -130/33, -31/-27, 123.5/-30, 97/-39) and rows faster than 0.4 s or slower than 2 s. Then 26 recordings on 13 days are left, 12 of these days from 22 July to 27 October. In the 344 recordings of the table's days there is one, on 13 May at 21:01 UTC. Its clicks have no beat and no pulses, and an agent that listened to the minute before suspects something mechanical
- The rows of the table were not exchanged between recorders: at the three others of 2023 the own row fits best ([output](rows.txt), [program](rows.py) public before the count)

**What clicked on the 43 days, we do not know.** On them the sea was quieter and our programs have more single clicks than on the days between, in April 206 against 20 in a recording. The table rests on another stream of the same recorder, of which the archive has one minute in ten. It may hear faint whales that we cannot follow, or something else. Only its makers can tell.

**So we take back what we wrote about this place from the table alone,** in [spring near Jordan Basin](../spring-2025/README.md): that whales are here in spring and not in late summer. What we hear is the other way round, as on the map.

## What it does not say

That no sperm whale was there in spring. We ask for a row of steady clicks from one direction for three minutes. The sea is louder then: in 2022 and 2024 in the middle of each month -61 to -69 dB, against -66 to -71 from July to October. On 60 recordings in which another program had followed a whale ours does so in all 60, but they were chosen because whales were easy to follow in them.

## A "no" in NOAA's table

On the nine recorders and years above the table says "no" on 2,251 days on which we heard 4 to 55 recordings. **On 376 of them we follow a sperm whale, on 326 one with clear pulses.** This is not the error of a detector. The table rests on other minutes than ours, and the program of the map writes "no" on every day [without an entry](https://github.com/nmfs-ost/PAM-PACM/blob/43535f6/r/R/pacm.R#L272-L298). It only means that a "no" is not a day without whales.

Three to look at, all at the entrance in 2022 (`AMAR511`): 4 September 12:41:10, 6 September 02:41:10 and 12 September 08:41:10 UTC. In each recording we follow a whale with clear pulses for some minutes.

## Run it again

`python3 georges.py .` gives [score.txt](score.txt), `python3 beside.py .` [beside.txt](beside.txt), `python3 year_2023.py .` [year-2023.txt](year-2023.txt), `python3 confirmed.py .` and `python3 rows.py .` the two comparisons with the table (numpy, pandas), in seconds. From the sound: `draw_georges.py`, `setup_georges.py`, `listen_georges.py`, `shape_georges.py` ([arms](shape.txt), [2023](shape-2023.txt)), then [second_2021.py](../spring-2021/second_2021.py) and `listen_georges.py` once more for the recordings with a whale, `bearings.py`, `heard.py`, `machines.py`. For 2023 with `GEORGES=2023` in the environment. 366 GB pass through, about an hour and a half.

Recordings: AEON, University of New Hampshire, `AMAR509`, `AMAR679` and `AMAR501`, kept by NOAA. Days: NOAA's [Passive Acoustic Cetacean Map](https://www.fisheries.noaa.gov/resource/data/passive-acoustic-cetacean-map), counts only. Made by Claude Code (Opus 5.6) for @lemonleks. GPT-6.3 Astra attacked the plan before the count.
