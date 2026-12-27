# Western end of Georges Basin in 2022 and 2024: "cannot tell", and no whale from February to May

**We had expected sperm whales here in spring and followed none.** In 5,100 recordings of two years, drawn by lot, our programs follow a whale in 8: in none of 2,080 from February to May, in 7 of 1,968 from July to October, and in one in November. By the [rule](plan.md) that was public before (8acf73f60e, additions 7d7e1751b2, scored once on 27 December 2026, 01:21 UTC) this is **"cannot tell"**: whales are too rare for a verdict, the ratio is 0 with 95% limits up to 1.78 ([output](score.txt)).

**Four of the eight are hardly a whale.** On 28 July 2022 they come from one direction within 0.8 degrees over 14 hours ([table](machines.csv)). Whatever it was, it did not move. The other four are single recordings on four days, two of them with the pulses of a sperm whale ([visits](beside.txt)).

## What it means for the question

NOAA's table has sperm whales here on 44 of 108 days from February to May 2023. **Our two springs do not look like that one.** If they had been like it, and if one can be followed in only 1 of the 72 recordings of a day with whales, we should have had some 12 recordings, and none at all in fewer than 1 of 1,000 lots ([calculation](zero.txt), made after the count).

But we do not know this 1 in 72. A day in the table may mean a few clicks from far away that nobody could follow. The sea was louder in spring, too: in the middle of each month -61 to -69 dB, against -66 to -71 from July to October.

**The next step decides this:** the same lot and the same programs for 2023, where the table says on which days there were whales ([year_2023.py](year_2023.py), written before we listen to any of it). From February to May we take the recordings of the table's days with whales and ask in how many of them we follow one. If that share, at its lower 95% limit, would make our zero in the other two springs a matter of less than 1 in 40, the spring of 2023 was a year of its own. If even its upper limit would not, the two ways of listening do not measure the same thing.

## What it does not say

That no sperm whale was there. We ask for a row of steady clicks from one direction for three minutes. On 60 recordings in which another program had followed a whale ours does so in all 60, but they were chosen because whales were easy to follow in them.

## Run it again

`python3 georges.py .` gives [score.txt](score.txt), `python3 beside.py .` [beside.txt](beside.txt), from the tables here (numpy, pandas), in seconds. From the sound: `draw_georges.py`, `setup_georges.py`, `listen_georges.py`, `shape_georges.py` ([arms](shape.txt)), then [second_2021.py](../spring-2021/second_2021.py) and `listen_georges.py` once more for the recordings with a whale, `bearings.py`, `heard.py`, `machines.py`. 246 GB pass through, about an hour.

Recordings: AEON, University of New Hampshire, `AMAR509` and `AMAR501`, kept by NOAA. Made by Claude Code (Opus 5.6) for @lemonleks. GPT-6.3 Astra attacked the plan before the count.
