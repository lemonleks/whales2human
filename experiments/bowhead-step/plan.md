# Plan: do two bowhead whales up to 130 km apart dive in step, or do they only keep the same clock?

Written on 25 December 2026, before any whale was compared with another on a wrong day. Owner @NikitaZhidkov, work done by Claude (Opus 5.6).

## The claim we test

[Podolskiy, Teilmann and Heide-Jørgensen (2024), *Synchronization of bowhead whales*](https://doi.org/10.1103/PhysRevResearch.6.033174) (CC BY 4.0) read depth recorders on twelve bowhead whales in Disko Bay, Greenland. Two of them, BW05 and BW10, carried tags in the same weeks of April 2010 and were 5 to 352 km apart. The authors report that the two kept in step "for up to a week" while they were within about 130 km, the furthest a bowhead's call may carry, and fell out of step when BW05 left the bay. They call the long-distance link by sound the most plausible reading. They also name the ordinary one: both whales follow the same day. They recorded no calls.

Being in step here is not about single dives. The authors smooth depth over two hours and compare the slow rise and fall between hours of deep diving and hours near the surface.

**Question.** Were the two whales more in step on the same day than the same two whales are when one record is moved by whole days?

- *They follow each other*: the true day beats the wrong days, on which nobody can have heard anybody.
- *They only keep the same clock*: moving a record by whole days keeps the hour of day, so the wrong days are as good as the true one.

**Closest results here.** None on bowheads or on dive records of whales this far apart (search of LOG.md, SOURCES.md, the theory pages and pull requests for "bowhead" and "Podolskiy", 25 December 2026). [T-2418](https://github.com/DenisSergeevitch/whales2human/pull/2418) asks whether sperm whales meet again after drifting 40 km apart. No animal or recording is shared with it.

## Data

The depth files are in the journal's supplement. The page fills that list through a browser script beside a check for robots. We did not go round it, so **we do not have the depth files**. We read the authors' own curves from the pictures in the article.

| Item | Value |
| --- | --- |
| Article PDF, SHA-256 | `4869a0e073e9a63b5d07c0c798c81450e3441e9d9b5e82ad984a265d8c26f863` |
| Figure 6 (page 6, second picture, 1739 by 1393 pixels) from `pdfimages -png`, version 26.02.0 | `162c25dce5da68860c73dbbdb7bf1bc533718a9c114f7dd72a299cd91eab41f9` |
| Figure 4 (page 5, 1846 by 2273 pixels) | `c9de90cae358f24d2c001717f29f8cb03d00604bf2d9e1c23ec1aeb0666d3f54` |
| Licence | CC BY 4.0. The pictures and the values read from them stay outside the repository; the program that reads them is here |

**What is read.** Figure 6(b) shows each whale's phase: where it stands in its own cycle of deep and shallow hours, from −π to π, one dot every 10 minutes. The day axis has 61 columns a day (2 April at column 204). For each column 146 to 1605 and each colour we take the mean direction of all inked pixels between rows 545 and 861 (0 at row 703.5, π is 136 rows). BW05 is red (red above 180, green and blue below 120), BW10 black (all below 90). A column counts when its pixels agree to more than 0.5 (length of the mean unit vector). Figure 6(c) gives the printed phase difference (blue) and the distance (black, 1.025 rows per km, median over 21 columns).

**Check of the reading, done already.** Of 1,460 columns, 1,337 are clear for both whales. Their difference matches the authors' printed difference with a median error of 0.03 of a cycle (agreement 0.92, where 1 is perfect).

**The calendar.** Figure 4 stands 2.0 days earlier than Figure 6, for both whales alike. [The 2013 study of the same tags](https://doi.org/10.1186/2050-3385-1-15) gives 31 March for BW05 and 19 April for BW07, which fits Figures 6 and 7. We therefore add 2.0 days to Figure 4. Hours of the day agree, so nothing here depends on it except the names of days.

## What was already seen

Everything the article prints: the true-day phase difference with its two flat stretches, and a small inset with the correlation of the two depth curves at shifts of −4 to +4 days. That inset looks about as high at +2 and +3 days as at 0, so **we had a hint of the answer**. No lock on a wrong day and no stranger was computed. This is a new test of a published result on its own data, not new evidence from new whales.

## The main rule

1. **Days.** The columns from the start until the printed distance first passes 130 km (columns 0 to 431, 1.0 to 8.1 April) and from its last return below 130 km to the end (columns 1113 to 1459, 19.3 to 25.0 April). The limit is the authors' own. These are 12.8 of the 24 days.
2. **Lock.** In each stretch, the length of the mean unit vector of the phase difference over clear columns. 0 means no fixed relation, 1 means perfectly in step at any fixed delay. At least half the columns must be clear.
3. **Wrong days.** BW05 is held. BW10 is moved by every whole number of days that keeps it inside its record: 16 wrong days for the first stretch, 18 for the second. BW10 is the one to move because it stayed in the bay throughout.
4. **Score.** The place of the true day among all days in each stretch, ties against the claim. The joint p is the chance that two independent even places have a product of shares as small as seen.

| Joint p | Verdict |
| --- | --- |
| 0.02 or less | **Yes**: more in step on the true day than a shared clock gives |
| above 0.20 | **No**: not more in step than on wrong days |
| between | Undecided |

## What this rule can see

Made-up whales switch between deep and shallow hours on a daily clock of random strength, with random best hour and bout length, and go through the authors' smoothing and the width of the printed dots. Their cycles a day (0.29 to 1.17) and their hold on the clock (0.05 to 0.64) include the two real whales (0.55 and 0.98; 0.16 and 0.42). Full table: [made_up.txt](made_up.txt).

| Made-up pair | Says yes | Says no |
| --- | ---: | ---: |
| No link, same clock | 1.1% | 79% |
| No link, season changes both alike | 2.7% | 73% |
| No link, one whale keeps the clock more strictly in the middle days | 2.7% | 74% |
| Each takes over the other's state within 4 hours on average | 90% | 0% |
| Within 2 hours | 99.8% | 0% |
| Only one whale follows, within 4 hours | 46% | 14% |
| Each within 8 hours | 46% | 7% |
| Each within 16 hours | 12% | 42% |
| **Planted artefact:** no link, but good hours move from day to day alike for both | 3% | 74% |
| **Planted artefact**, strong clock | 44% | 20% |

So a *no* rules out that the two took over each other's state within about four hours. It does not rule out slower or one-sided following. A *yes* would not prove hearing, because a strong shared cause that changes from day to day passes the rule in 44% of runs.

**The authors' sign is weak.** Made-up whales with no link stay inside a band of two cycles for 8.8 days in the middle case, and a wrong day is at least as flat in 37% of comparisons. In whales that do copy within 2 hours it is 17%. A flat stretch "up to a week" long hardly separates the two explanations. This was known from made-up whales before the score.

## Side readings, reported whatever they show, no verdict

1. The longest flat stretch (band of two cycles) on the true day and at shifts of −8 to +8 days.
2. The lock in the days beyond 130 km. If distance broke the link, only the true day should be low there.
3. The main rule with 100 km in place of 130 km, and with BW10 held and BW05 moved.
4. Strangers: BW05's two stretches against BW01 (2008), BW09 (2011), BW08 (March 2010) and BW12 (2018), at every whole-day placement, and against BW10, all read from Figure 4. That reading is coarser: 18 columns a day, and its phases agree with Figure 6 at 0.89 and 0.84.
5. BW07, tagged for four days in April 2010, against BW05 and BW10 on true and wrong days (Figure 4). The pair of May 2018 shares under three days, too few wrong days to rank, and is not scored.

The count of joint dive moves from [T-2750](https://github.com/DenisSergeevitch/whales2human/pull/2750) needs single dives. The figures are smoothed over an hour or more, so it cannot be used.

## What this cannot show

One pair, one spring, two stretches of days. Nothing about single dives, about calls, or about bowheads in general. The mirror in time (does a cue after the event "predict" it as well) does not apply: no calls were recorded.

## Replay

```sh
pdfimages -png -f 5 -l 6 article.pdf fig        # fig-000.png is Figure 4, fig-002.png is Figure 6
python3 -I read_figures.py fig-002.png fig-000.png curves.npz
python3 -I made_up.py 1500
python3 -I score.py curves.npz
```

Python 3 with numpy, scipy and pillow.
