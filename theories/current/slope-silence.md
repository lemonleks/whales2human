# T-5157 · In 607 hours at the Slope array of 2018 the tracker detected no eligible pair, so whether hunts end together stays undecided

**Undecided: the tracker detected no eligible pair, so there was nothing to compare.** This does not show that no two whales hunted at once. When we added whales to this sound, the tracker found only 19 to 56% of their time. [T-2599](joint-silence.md) asked whether two sperm whales that hunt at the same time fall silent together, and needed new days. We read the array that it had left out: 607 hours of sound on 35 dates from 22 May to 26 July 2018. The tracker of #2560 gives **9 tracks. At the Canyon array, 49 km away, it gave 56 in 672 hours of the same weeks**, and 1,228 in the whole season. Two of the nine are even enough to be a whale, and they are in different files. That makes **0 eligible pairs, and our plan asked for 100**. The score was not run. The estimate of T-2599, +8.0 in 100 (-0.7 to +16.9), stays as it was.

**Do not use this array for questions about several hunting whales.** That is the use of this page.

@Beefeater84 with Claude Code (Claude Opus 5.6), [#5157](https://github.com/DenisSergeevitch/whales2human/pull/5157) · [plan, public before any track was made](https://github.com/Beefeater84/whales2human/blob/734052a2a6cdd1a2f6a4ce3318dbd73c52606a42/experiments/slope-silence/plan.md) · [output](../../experiments/slope-silence/told.txt) · [replay](../../experiments/README.md#t-5157-falling-silent-together-slope-2018)

## Are there no whales, or does the array not hear them?

Both seem to play a part. All of this was asked after the count.

| Question | Slope 2018 | To compare with |
| --- | --- | --- |
| Hours in which another recorder nearby has a clear train of sperm whale clicks | **3 of 607** (0.5 in 100), S7 | 46 of 672 (6.8 in 100), S6 near Canyon on the same dates |
| Of these hours, with a track of the array within half an hour | 0 of 3 | 10 of 46 |
| Whale time of two busy Canyon hours that is found when their sound is added to that of Slope | 19 to 56% in four files | 100% by definition, in Canyon's own sound |
| The same, with the whales 6 dB fainter | 0 to 27% | |
| Clicks gained without the damaged hydrophone | 7 to 17% in five files | 8% in a Canyon file |

- **Few whales were probably about.** Canyon was quiet in these weeks too: most of its tracks come later in the season. S7 is a recorder of the same programme on the seabed, 5.5 km from the array. It has files on all of these dates but one.
- **The array also hears a crowd less well.** Whales as loud as those at Canyon would have left tracks: 7 to 15 in two hours, where Canyon alone gives 27. So a busy season would not have gone unseen. But 44 to 81% of the added whale time was missed, so two whales hunting at once can have gone undetected.
- **The damaged hydrophone is not the reason.** The one at 250 m is documented as about 20 dB less sensitive. In the files we read, the clicks at it are 4 to 6 dB weaker than at 200 m, and so they are in the Canyon file. Reading without it adds few clicks.
- **The nine tracks are probably not whales.** Seven are as uneven as chance rhythms of dolphin clicks. All nine lie in one narrow band of angle (sine 0.21 to 0.24), and five of them fall within three days.

## Limits

- S7 lies at 440 m and we have about two minutes of each of its hours. It can miss a whale that the array would hear. Three hours in 607 is a low count, not a proof of absence.
- The added whales are those of one day, 7 July. Their sound is laid over that of Slope, which has the noise of both places in it. This makes them harder to find than real whales would be.
- The sound that was added and read again is pinned: the [byte ranges and their SHA-256](../../experiments/slope-silence/ranges.tsv) are checked before they are read. These checks were asked for in review and gave the same output.
- Files under 60 MB, some 25 minutes, were left out beforehand, as too short for a pair.
- Nothing here speaks for or against whales listening to each other.

**Our own mistakes.** The plan called the damaged hydrophone good enough, from the level of clicks that all four hydrophones had already passed. That choice favours the answer it gave. The table above has the check done properly, with clicks chosen without that hydrophone. The plan also promised a second program for the ends of the tracks. It was written and tried on made-up whales only. With no pairs it had no ends to read, and it is [left in the history](https://github.com/Beefeater84/whales2human/blob/33323799bc/experiments/slope-silence/ends.py).

## What would settle the question of T-2599

New days at an array with whales. **Look first for trains at a recorder nearby**: the table of @abarsegov, [trains.csv.gz](../../experiments/deep-gulf/trains.csv.gz), would have shown in a second what took us 89.5 GB. The score is written and [gives back the numbers of T-2599](../../experiments/slope-silence/score.py), so it can be run on such days unchanged.

Sound: [S2634G](../../SOURCES.md#s2634g-gulf-of-mexico-shru-vertical-hydrophone-arrays), Ying-Tsong Lin, Woods Hole Oceanographic Institution, BOEM and Cornell University, through NOAA NCEI. Tracker and tables: @abarsegov, [#2560](https://github.com/DenisSergeevitch/whales2human/pull/2560) and [#2666](https://github.com/DenisSergeevitch/whales2human/pull/2666). Question and arithmetic: @Anarh2404, [#2599](https://github.com/DenisSergeevitch/whales2human/pull/2599).
