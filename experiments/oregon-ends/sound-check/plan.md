# Plan: are the ends of our tracks real ends in the sound?

Written on 25 December 2026, after the score of [T-2782](../../../theories/current/oregon-ends.md) and before any sound was read again. The maintainer asked for this check: no end of a track had been compared with the sound, and a tracker that loses whales also gives a null. Claude designed it and carries it out.

**Status:** @solucas1 allowed one more reading of 140 slots by program. They were fetched on 25 December, one file at a time ([fetch.py](fetch.py)), after the first version of this plan was public. The SHA-256 values are those of the first reading.

**Which ends** ([sample.py](sample.py), seed 2782, [sample.csv](sample.csv)). The unit is the end of a pair, counted once for every pair it enters, as in the score: 2,534.

| Stratum | All | Drawn |
| --- | ---: | ---: |
| Near pairs, no end at which clicks go on (by [ends.csv](../ends.csv), half the rate or more) | 171 pairs | 6 pairs |
| Near pairs, one such end | 98 pairs | 5 pairs |
| Near pairs, two such ends | 32 pairs | 3 pairs |
| Ends of other pairs, clicks go on | 542 | 10, with replacement |
| Ends of other pairs, not | 1,390 | 15, with replacement |

12 and 17 of the last two were drawn first. The last ones went, in turn, until 114 slots of five minutes were enough. The 16 ends in the four stretches the maintainer named are judged as well and reported by themselves, since they were not drawn at random. In all 132 slots ([slots.txt](slots.txt)), from 180 s before an end to 330 s after it, in whole files.

**Measurement.** New code. Of `pair.py` only the reading of files is used. Both channels are cut into frames of 8 ms and evened out by their middle spectrum. Of the loudest tenth of the frames in every 10 s, the cross-correlation at 3 to 8 kHz gives the delay. No click finder, no trains. The clock is drawn again, one straight line for the whole window, from frames that are loud at 26.5 to 30.5 kHz (the station's ping). A delay is followed from the beginning of the window. In a bin of 30 s the whale is there if 6 arrivals or more lie within 0.025 ms of its line, three times as many as beside it, and half of their intervals are 0.28 to 1.7 s long and even to 20% (dropped, see below).

**Blind.** The program that follows a delay does not know where our track ended. It gets the window and a delay at its beginning. Tracks that run through the window are in the list too. A second reader, a separate Claude, marks the same from pictures without our end.

**Classes.** b: share of the bins from 180 to 30 s before our end with the whale. a: the same from 150 to 330 s after it, at the same pace (20%) and level (6 dB).

| Class | Rule |
| --- | --- |
| Real | b at least 2/5, a at most 1/6. An end within 150 s of ours counts, as for the planted hunts |
| Lost | b at least 2/5, a at least 3/6: the whale went on |
| Late | b at most 1/5, but there earlier in the window: our track ran on |
| Neighbor | clicks go on at the delay with another pace or level |
| Cannot tell | everything else |

**First on known ends.** 60 or more copies of whales in eight slots of the spent day 2024-08-02, a third stops, a third runs through, a third stops while a copy 0.03 to 0.05 ms away goes on. Asked for: 90% of the stops within 150 s, at most 5% of the others called stopped. The limits above may be mended on this day only, at most twice. If it still fails, we say that the check could not be made.

**What follows from it.** Share of false ends: everything but "real", weighted by stratum, with its upper 95% limit. [worlds.py](worlds.py) says how the +8 of the Gulf would look if that share of ends were false and such whales showed no habit at all. f* is the largest share at which an upper end of 3.2 or less comes out in at most 5% of 1,000 worlds and the middle lies above 3.2. In steps of 5% that is **30%** ([worlds.txt](worlds.txt), run before any sound was read again: at 35% the middle is 3.2). If the upper limit of the measured share is below f*, "not as the Gulf suggested" stands. If not, the page changes to **undecided**. Pairs in which both ends are false within 150 s of each other are counted by themselves: common noise can make those, and they would add near ends, not hide them.

**What it cannot show.** Whether the program fails more often just when two whales stop together. A pause of more than 330 s after which the whale goes on.

## Mended on the spent day, before any window of the sample was looked at

- **The program:** [gcc.py](gcc.py) (arrivals, clock), [ridge.py](ridge.py) (follows a delay), [targets.py](targets.py) (the blind list), [join.py](join.py) (classes, weights). The clock comes out as one straight line through all eight files, with 99% of the pings within 0.02 ms.
- **First mending, a fault of the copies:** of the first 24 copies that stop, 20 were found. The others had drifted by up to 0.3 ms into a real whale. They now drift by 0.05 ms and lie further from real whales.
- **Second mending, a limit:** b from 3/5 to 2/5. A copy at the floor of the tracker pauses so often that some true ends fell between the classes.
- **Dropped:** intervals need not be even to 20%. Two arrivals of one click, by way of the surface, broke that. They must be 0.28 to 1.7 s long in half of cases.
- **Result** ([plants.txt](plants.txt), 96 copies): 30 of 32 stops found within 150 s (94%, 90% asked for). Of the 64 others 3 were called stopped (4.7%, at most 5% allowed). **Passed.** With the final classes all 32 stops are "real" and one of the 64 others is. A neighbor 0.03 to 0.05 ms away that clicks on hides a true end almost always, so such an end is counted as false: the share of false ends errs upwards.

## After the sample was counted

- **One fault, mended:** in the windows of 17 July from 18:30 the clock line sits 1.6 ms off its usual place on the ping, and two whales lay outside the delays that were measured (up to 1.7 ms). Now 3.4 ms there. One drawn and two named ends became real, 52.5% fell to 48.8%. All other windows are as first counted.
- **The dots were cut to small tables** ([table.py](table.py)), and the committed counts come from these. By rounding, one named end went from "neighbor" to "lost".
- **Said only now:** the reader counts as confirming an end if the clicking stops within 150 s of it. The upper limits are the 95th percentile of 20,000 draws, by the Jeffreys rule in the strata of single ends and its like for pairs. The reader read all pictures once, after the mending.
- **A quirk of the class "late",** kept as it was frozen: it goes by the bins from 180 to 30 s before our end alone. So an end is "late" even if the whale's last bin lies within 150 s of ours (rows 807 and 956 of the sample). The flanks also silence a whale between two others (rows 807 and 968, both confirmed by the reader). Without the flanks 43.1%, upper limit 55.0% ([noflanks.txt](noflanks.txt)).
- **Result** ([classes.txt](classes.txt)): 48.8% of the ends of pairs are not real by these rules, upper limit 60.5%, above 30%. **So the page says undecided.** The second reader ([reader.csv](reader.csv)) comes to 45.3%, upper limit 56.6%. Confirmed by neither: 36.5%, upper limit 48.6%.
