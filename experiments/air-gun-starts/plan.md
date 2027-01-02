# Plan: do sperm whales fall silent when the shooting begins?

@lemonleks with omp (Claude Opus 5.6). Written on 30 December 2026, **before anybody of us compared how often whales are heard round the starts or stops at the four test stations**. Program: [starts.py](starts.py). Another model broke [the earlier versions](#what-another-model-broke).

## Question

Ships that look for oil and gas fire air guns about every ten seconds, line after line, for weeks. We know from [T-2565](../../discoveries/air-guns.md) that a hunting sperm whale off eastern Canada does not keep step with the single shots. But that test took only whales that kept clicking. Its last line asks what comes next: **do the whales fall silent when the shooting begins?**

The ships also stop, mostly for a few hours. So the shooting begins again and again. At four recorders on the sea floor we count 320 starts with at least two hours without shots before and two hours with shots after. **We compare the two hours before a start with the two hours after it.**

- **A loss:** after a start fewer minutes have a loud whale. The whales may be silent then, or swim or turn away, or the shots may hide some of their clicks. We cannot tell which
- **No loss of a fifth:** on average a start does not take away a fifth of these minutes. It does not say that the shooting is harmless

**We expect no loss of a fifth,** for the reasons below.

## Known before

- **Off Scotland** Swift and others compared the hour before and after a ship began or ended its lines, with a hydrophone towed near the ship: [no significant difference](https://www.europeancetaceansociety.eu/sites/default/files/Proceeding%20No%2013.pdf#page=139) (1999, page 136). They print neither the number of starts nor the size of the difference
- **In the Gulf of Mexico** Gordon and others did the same with whales that people saw at the surface, up to two hours each way, 29 starts within 100 miles: [no significant change](https://digital.library.unt.edu/ark:/67531/metadc955157/m2/1/high_res_d/3599.pdf) in heading, time at the surface or number seen (2006, section 8.2)
- **Off Norway** Madsen and others recorded males for five hours on three days with shots. One heard the first shot of a line and [clicked on](https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/04/madsen_et_al_2002c1.pdf)
- **In the Indian Ocean** sperm whales [may have stopped](https://doi.org/10.1121/1.410120) at faint shots from a ship more than 300 km away (Bowles and others 1994, as Madsen and others cite it)
- **The makers of our recordings** write that their find of sperm whales in the Flemish Pass all year round ["calls for an investigation into the potential effects of seismic airgun sounds"](https://www.esrfunds.org/sites/esrf/files/2023-03/esrf215_delarue_j_et_al.pdf) on them (Delarue and others 2018, section 4.2.1)
- **T-2565 itself:** 55% of the recordings with shots have a whale, and 51% of all others. So the whales are not silent for weeks. These totals mix ships, places and seasons, and they say nothing about a start

We looked for a test of repeated starts on fixed recorders, in reports and papers from Canada, the USA, Britain, Norway, South Africa, Brazil and Australia, and found none.

## Recordings

JASCO's recorders for the Environmental Studies Research Fund, [open at NOAA](https://doi.org/10.25921/sbnr-8505): 11 min 18 s at 8,000 Hz, one every 20 minutes, in the same three seasons as T-2565 (14 August to 7 November 2015, 19 May to 14 November 2016, 17 May to 20 July 2017).

| | Stations | What we have seen |
| --- | --- | --- |
| **Test** | 13, 15, 17, 19, at 1,282 to 2,000 m | [The table of T-2565](https://github.com/lemonleks/whales2human/releases/tag/air-gun-pause-tables) with shots and whales has been public since 24 December. For this plan we read only its shots. Nobody of us has compared its whales with starts or stops. The totals [below](#known-before) are public |
| Development | 14 and 16 | Everything, with this program ([below](#development)) |
| Shallow | 7, at 78 m on the Grand Banks | Nothing. The authors' list has no day with sperm whales there. It says "none" for 51 days of these seasons and does not judge the other 280 |

**T-2565 left out the days on which the authors' list has no sperm whale,** 186 station days of the test stations. A day that the whales left would be missing. So the same program now reads these days, too, and all of station 7. Such a day may still have whales: by the report the list finds 51 to 72% of the recordings with sperm whales at these stations.

## What is counted

- **Shots and whales** are found by the program of T-2565, unchanged. With shots: 20 or more regular shots in a row. Without: fewer than 8. All others are unclear. Whales: the program looks for the clicks of one whale in each of the eleven minutes, between 2 and 3.8 kHz
- **New:** a recording without regular shots is unclear, too, if its low sound swings by more than 13 dB (4% of them). Then up to two unclear recordings between two of the same kind count as that kind
- **A start:** six recordings in a row without shots, at most three unclear ones, six in a row with shots. All twelve must be there, from the same recorder
- **A whale that counts** is loud. Its strength is what a tenth of its clicks exceed, and it must stand 14 dB or more over the loudest background of the twelve recordings of its start, middle value of the minutes of each ([loud.py](loud.py)). So a faint whale that only the quieter side can hear does not count
- **The measure:** the share of the minutes with such a whale, in the six recordings after the start minus the six before it. Each start counts the same
- **Its error** comes from leaving out each calendar week, at all stations at once, because they can hear the same ship

## Rule

- **A loss,** if the difference is below zero by more than 2.24 errors (one-sided 1.25%, as in T-2565)
- **No loss of a fifth,** if the share with shots exceeds 80% of the share without them by more than 2.24 errors. A fifth, because Miller and others found [19% fewer buzzes](https://doi.org/10.1016/j.dsr.2009.02.008) in tagged whales near air guns, too few whales to be sure
- Both can be true: a loss, of less than a fifth. If neither is, the answer is **undecided**

**An answer counts only if it stands twice:** by itself, and after these three corrections at once.

1. **The time of day.** The shooting may begin more often at hours at which the whales click more or less anyway. We take the whales 3 to 30 days earlier or later than the shots, at the same hours, 4,000 times. The mean of these differences is taken off, in proportion to the whales that count
2. **Laid whales.** Do the shots themselves hide clicks? Into one minute of each of the twelve recordings we lay the clicks of a real whale, the same one before and after the start, equally strong on both sides: as high over the loudest background as it was found over its own. The clicks come from stations 14 and 16, from recordings without shots. A laid whale counts if half of its clicks have a click of the found row within 5 ms, and if it comes out 14 dB strong. If it counts more or less often after the start, the share with shots is corrected by this factor. Its error goes into the error of the count, week by week
3. **False whales.** Shots could also look like a whale. At station 7 the program counts "whales" before and after each start. What they take away or add, at the limits (2.24 errors), goes against the answer. Station 7 is shallow and only a sample of what shots can feign. If it has fewer than ten starts, or starts in fewer than five weeks, the answer is undecided

**How often is the rule wrong?** `starts.py made` tries it on the minutes of the count, but blind: for each calendar week a coin decides whether the two sides of all its starts change places. Then a part of the recordings on the second side is silenced. If "a loss" comes up in more than 2.5% of 2,000 trials without a loss, it cannot be the answer. The same holds for "no loss of a fifth" with a fifth silenced.

## Beside the count, no verdict

- **Stops:** the two hours before against the two after. A stop and the next start often share one short pause, so they are no second witness
- **Slow changes:** two hours after at least four hours of shooting, against two hours after at least eight without, in the same week, at the same recorder and time of day. A whale that swims away for half a day would show only here. We expect wide limits
- All whales, also the faint ones. Hours two to six after a start. Starts after eight hours or more without shots (some 35)
- Each station and year, the louder and the fainter half of the shots, starts without a shot in the click band, starts at which the noise there stays within 1 dB ([levels by JASCO](https://doi.org/10.25921/hkvj-6k95))
- No bridging, no unclear recording between the two sides, only the days of T-2565
- Two readers who do not know the time judge pictures of minutes with and without a whale

## What it cannot tell

- **Whether whales left earlier and stayed away.** Half of the pauses last less than 3.5 hours. If a whale stays silent for longer than the pause, both sides of the start have lost it. The slow comparison looks for this, with less power
- **Whether a whale fell silent or swam away.** A recorder hears both alike
- **One whale of several.** A minute counts as soon as one whale is found
- **The first shots of a survey.** Only some eleven starts come after a day or more without shots. The whales may be used to them
- **How far the ship was,** or how loud a shot was at the whale
- **Faint and distant whales.** They do not count. The count of all whales stands beside it
- **What is outside of the program's reach.** A minute with a whale is a minute in which it finds a row of clicks. The corrections cover what we could think of, not everything

## Development

Stations 14 and 16, 24,190 recordings, 70 starts in 31 weeks ([output](development.txt)). We looked at everything here, also at versions that we dropped.

- **Starts:** −3.8 points of 22.8% (−9.1 to +1.4), undecided. Whales of 12 dB or more: −3.3 of 26.6% (−8.4 to +1.7), of 16 dB or more: −3.5 of 18.0% (−9.2 to +2.3), all whales, also the faint ones: −2.8 of 30.5% (−8.5 to +2.9). Stops, all whales: +1.6 (−3.3 to +6.6)
- **Slow:** −16.5 points (−39.1 to +6.2), from 63 comparisons in ten weeks
- **Laid whales** ([420](laid-development.csv)): from 13 dB on, 81 to 96% of them are found, as often with shots as without. Of those that count there are 1.024 times as many with shots (0.959 to 1.089)
- **Mistakes of the rule:** "a loss" in 1.8% of the trials without a loss, "no loss of a fifth" in 1.4% of those with a fifth silenced
- **How sure can it be?** The error is 2.3 points with 70 starts in 31 weeks. With 320 starts in 46 weeks it should be smaller, if the test stations are alike

These stations share dates and ships with the test. They helped to build the program and are no second proof.

## What another model broke

GPT-6.3 Astra got the first version at 19:46 UTC, the second at 20:16, two repairs until 20:41 and the last one at 22:14, with the shots of the test stations and invented whales. What we changed:

- **Starts and stops were one count.** Whales that leave and come back hours after the last shot are missing on both sides of a short pause, so the count said "no loss" of whales that had left. Now only starts decide, and the slow comparison is named
- **"Hours two to six" was to show that whales leave.** With such whales it found the loss in 4 of 100 trials. It is now beside the count
- **A louder sea hides faint whales.** We laid whales into the sound and corrected the count by them, in four ways. Each time he built a sea that broke the correction, the last one with more whales where the noise rises and fewer where it falls. So now the count itself takes only whales that are loud enough for all twelve recordings of their start, and the laid whales only check what is left
- **12 dB were not enough.** The loudest clicks of a whale can pass the limit while the softer ones sink in the noise and its row breaks. The laid whales do not show it, because most of them are louder. He raised the sea after the 320 starts by 1 dB, with whales that do nothing, and got "a loss" in 147 of 1,000 trials, with 14 dB in 41. So the limit is 14 dB now. At the real starts the band of the clicks is 0.25 dB louder with shots than before (error 0.12, [levels by JASCO](https://doi.org/10.25921/hkvj-6k95))
- **False whales** were compared as a difference, but one false minute on both sides also makes a loss of a fifth look smaller. Now they count against 80%, too
- **The limits came from whole seasons turned round.** Now they come from calendar weeks, nothing is joined over the end of a season or a change of the recorder, and the turned days are only a correction
- **The corrections were made one at a time.** A case passed each of them and failed all together
- **The rule was tried on all whales and used on the loud ones.** Now it is tried on the same minutes that are counted
- **JASCO's levels** were put to the wrong recordings where these begin at 19, 39 and 59 minutes. They now go by the begin of each recording

## Order

1. This plan is public
2. GitHub's runners read the days that were left out and station 7 (public logs, nothing about whales is printed)
3. `starts.py table`, then `loud.py` for the 320 starts on the runners, then `starts.py made`, and their outputs become public
4. `starts.py tell`, once
5. Readers, figures, page
