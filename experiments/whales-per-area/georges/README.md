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

**Seen afterwards, and it says more than the rule: the table's spring at this place is not confirmed by the sound.** We asked the same of all recorders on which our programs had listened ([program](confirmed.py), [output](confirmed.txt)). The fair comparison is the same year, the same analysis and the same months, because the sea is louder in spring:

| February to May 2023, days with sperm whales in NOAA's table | Days on which we follow one | Recordings a day |
| --- | ---: | ---: |
| Entrance of the Gulf | 8 of 13 | 14 |
| Jordan Basin | 3 of 6 | 5 |
| **Western end of Georges Basin** | **0 of 43** | 8 |

In other years it is less clear. Over all eight other recorders and years we follow a whale on 356 of 524 such days from June to January, but only on 22 of 88 from February to May, and at the entrance in spring 2024 on 4 of 54. There the table marks many days on which we can follow nobody.

- We follow a whale on six days of 2023, all after 13 June, and the table says "no" on each. Two of them (14 June, 5 July) come from directions that stand still all year, so they are something on the recorder. The rest is five recordings on four days: 22 July, 10 September, 26 and 27 October. Three of these have the pulses inside their clicks that only sperm whales have ([bearings](bearings-2023.csv), [pulses](pulses-2023.csv.gz))
- If a steady row of one minute is enough, not three, there are 26 recordings on 13 days, 12 of them from 22 July to 27 October. In the 344 recordings of the table's days there is one, and it is hardly a whale: its clicks come without any beat ([program](minutes_2023.py), [rows](minutes-2023.csv))
- The rows of the table were not exchanged between recorders: at the three others of 2023 the own row fits best ([output](rows.txt), [program](rows.py) public before the count)

**What clicked on the 43 days, we do not know.** On them the sea was quieter and our programs have more single clicks than on the days between, in April 206 against 20 in a recording. The table rests on another stream of the same recorder, of which the archive has one minute in ten. It may hear faint whales that we cannot follow, or something else. Only its makers can tell.

**So we take back what we wrote about this place from the table alone,** in [spring near Jordan Basin](../spring-2025/README.md): that whales are here in spring and not in late summer. What we hear is the other way round, as on the map.

## What it does not say

That no sperm whale was there in spring. We ask for a row of steady clicks from one direction for three minutes. The sea is louder then: in 2022 and 2024 in the middle of each month -61 to -69 dB, against -66 to -71 from July to October. On 60 recordings in which another program had followed a whale ours does so in all 60, but they were chosen because whales were easy to follow in them.

## A "no" in NOAA's table

On the nine recorders and years above the table says "no" on 2,261 days on which we listened to 5 to 15 recordings. **On 386 of them we follow a sperm whale, on 327 one with clear pulses.** A day with "yes" is mostly a day with a whale. A day with "no" is not a day without.

## Run it again

`python3 georges.py .` gives [score.txt](score.txt), `python3 beside.py .` [beside.txt](beside.txt), `python3 year_2023.py .` [year-2023.txt](year-2023.txt), `python3 confirmed.py .` and `python3 rows.py .` the two comparisons with the table (numpy, pandas), in seconds. From the sound: `draw_georges.py`, `setup_georges.py`, `listen_georges.py`, `shape_georges.py` ([arms](shape.txt), [2023](shape-2023.txt)), then [second_2021.py](../spring-2021/second_2021.py) and `listen_georges.py` once more for the recordings with a whale, `bearings.py`, `heard.py`, `machines.py`. For 2023 with `GEORGES=2023` in the environment. 366 GB pass through, about an hour and a half.

Recordings: AEON, University of New Hampshire, `AMAR509`, `AMAR679` and `AMAR501`, kept by NOAA. Days: NOAA's [Passive Acoustic Cetacean Map](https://www.fisheries.noaa.gov/resource/data/passive-acoustic-cetacean-map), counts only. Made by Claude Code (Opus 5.6) for @lemonleks. GPT-6.3 Astra attacked the plan before the count.
