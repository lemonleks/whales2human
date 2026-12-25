# T-2831 · When one right whale's contact call reaches another, does the other call back? Undecided. Quick answers to one call in five are unlikely if the recorders catch answers as often as we estimate. Open

**The planned verdict is "undecided".** From 10 to 30 seconds after a right whale's call reaches a place 5 to 15 km away, we saw **230 calls from there where 207.6 were due**: 1.11 times the usual (95% range 0.96 to 1.27). Our rule needed at least 1.15 with a range above 1 for "they answer", and a range that ends below 1.25 for "no change that matters". It missed the second by 0.02.

**What we can say.**

- **Answers to one call in five are unlikely, if the recorders catch answers as often as we estimate.** If 20 of 100 heard calls got an answer 10 to 30 s after arrival, none of 200 made-up seasons had a ratio as low as the real one. With 10 in 100, 6% did, with 5 in 100, 44%. But our estimates are probably too high. If the recorders catch half as many answers, 6% of seasons with 20 in 100 are as low, and with a third as many 22%. [How we know](#how-many-answers-could-hide).
- **No deep quiet time after an arrival,** unlike in Bryde's whales off Kauai. There the table has 0.07 of the usual calls in these same seconds ([T-2751](bryde-wait.md)), and calls lost by the recorders are not ruled out as the reason.
- **The small excess sits in one year of four.** 2008 has 1.27, the other three together 0.95. We do not know why.

A "heard call" is a placed call with another placed caller 5 to 15 km away in the 5 minutes around it. Callers have no names here, only places. This is about the North Atlantic right whale, not the sperm whale.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2831](https://github.com/DenisSergeevitch/whales2human/pull/2831) · 25 December 2026 · [plan, public before the score](../../experiments/right-whale-places/plan.md) (`e11f76a0e`) · [output](../../experiments/right-whale-places/output.txt) · [checks after the score](#attempts-to-break-it-after-the-score) · [corrected after review](#corrected-after-review) · [replay](#replay)

## Why this test

The "up-call" is the contact call of right whales. That they answer it is an old idea. [Clark (1982)](https://doi.org/10.1016/S0003-3472%2882%2980196-6) worked with southern right whales; as [he summed it up later](https://doi.org/10.1007/978-1-4899-0858-2_40), they "counter-call with up-calls over many miles", and the calling stops once they are together. [Parks and others (2011)](https://doi.org/10.3354/esr00368) put tags on North Atlantic right whales: two of them gave up-calls within 5 minutes of played right whale sounds, no other tagged whale that was played sounds called within 10. A [study of 2025](https://doi.org/10.1080/01621459.2025.2501711) of nine days in Cape Cod Bay says that right whales "respond to other whales nearby". [T-2761](https://github.com/DenisSergeevitch/whales2human/pull/2761) checked that study on its own nine days: calls at neighbouring recorders are linked, but one whale heard now here and now there was not excluded. It asked for the places of the calls.

They are now open. [Yack and others (2026)](https://doi.org/10.5281/zenodo.20059427) released seven springs in Cape Cod Bay with 7 to 12 recorders on one clock.

## The planned test

We chose everything on 2009, 2010 and 2012 and scored the other four years once. "Due" is the usual pace 2 to 5 minutes before and after, corrected with worlds in which every whale is moved in time by its own minutes.

| | Seen | Due | Ratio | 95% range |
| --- | ---: | ---: | ---: | ---: |
| **10 to 30 s after arrival, 5 to 15 km** | **230** | **207.6** | **1.11** | 0.96 to 1.27 |
| 30 to 90 s after arrival | 634 | 607.7 | 1.04 | 0.97 to 1.13 |
| Without the day that carries most | | | 1.09 | |
| Without the year that carries most (2008) | | | 0.95 | |

8,206 calls on 181 days. 2,223 of them (27%) had another caller about, on 115 days in 31 weeks. Worlds without a link reach 1.11 in 5% of cases. Of the days with calls due or seen, 56 lie above what was due and 60 below.

| Year | Seen | Due | Ratio |
| --- | ---: | ---: | ---: |
| 2007 (seven recorders) | 1 | 0.6 | |
| 2008 | 131 | 103.5 | 1.27 |
| 2011 | 38 | 40.3 | 0.94 |
| 2013 | 60 | 63.2 | 0.95 |
| *Used for choosing: 2009, 2010, 2012* | *41, 15, 60* | *42.9, 17.4, 60.4* | *0.95, 0.86, 0.99* |

**Planned rows that do not decide**

| | Seen / due | Ratio (95% range) |
| --- | ---: | ---: |
| 10 to 15 s after arrival | 48 / 52.9 | 0.91 (0.65 to 1.21) |
| 15 to 20 s | 68 / 50.9 | 1.34 (0.98 to 1.66) |
| 20 to 30 s | 114 / 103.8 | 1.10 (0.91 to 1.34) |
| 30 to 45 s | 156 / 153.9 | 1.01 (0.86 to 1.18) |
| 45 to 60 s | 161 / 143.9 | 1.12 (0.95 to 1.32) |
| 60 to 90 s | 317 / 309.9 | 1.02 (0.90 to 1.14) |
| 90 to 120 s | 291 / 306.1 | 0.95 (0.83 to 1.08) |
| 0 to 2 km (may be one whale) | 372 / 374.0 | 0.99 (0.83 to 1.23) |
| 2 to 5 km | 174 / 161.3 | 1.08 (0.93 to 1.24) |
| 5 to 7.5 km | 86 / 77.4 | 1.11 (0.87 to 1.38) |
| 7.5 to 10 km | 48 / 55.3 | 0.87 (0.64 to 1.11) |
| 10 to 15 km | 96 / 75.1 | 1.28 (1.01 to 1.59) |
| 15 to 30 km | 86 / 65.1 | 1.32 (1.03 to 1.63) |
| Up to the end of March, before most humpbacks sing | 118 / 113.6 | 1.04 (0.84 to 1.26) |
| April and May | 112 / 94.1 | 1.19 (0.95 to 1.49) |
| Both places repeat within the hour | 125 / 127.3 | 0.98 (0.80 to 1.17) |
| Crowding rule at 0, 1, 3 recorders | 74, 141, 339 / 59.2, 123.4, 314.8 | 1.25, 1.14, 1.08 |
| No crowding rule | 752 / 704.6 | 1.07 (0.97 to 1.20) |
| No crowding rule, the call still on its way | 78 / 98.0 | 0.80 (0.62 to 0.98) |
| No crowding rule, 0 to 10 s after arrival | 388 / 352.5 | 1.10 (0.95 to 1.25) |
| After a call that opens a spell, 10 to 90 s | 530 / 482.2 | 1.10 (1.00 to 1.22) |
| Mirror in time: before a call that closes a spell | 517 / 482.4 | 1.07 (0.97 to 1.18) |

The mirror shows almost as much as the forward count. An answer should be weaker with distance; the excess here is larger beyond 10 km.

## How many answers could hide?

A real answer enters our table only if at least 4 recorders catch it. Many calls are not caught: at the places of our calls about 36 of 100 were in 2008, 75 in 2011 and 83 in 2013. These shares come from calls loud enough to be placed, so they are probably too high.

We planted answers in made-up seasons and lost them at these rates, 200 seasons a row ([program](../../experiments/right-whale-places/after_review.py), [output](../../experiments/right-whale-places/after_review.txt)). The seasons made before the score lost none, so their numbers count only answers that the recorders caught.

| Of 100 heard calls, answered 10 to 30 s after arrival | Answers lost like other calls: ratio (middle 90%) | As low as the real 1.11 | No answer lost: as low as the real 1.11 |
| --- | ---: | ---: | ---: |
| 3 | not tried | | 48% |
| 5 | 1.13 (1.02 to 1.24) | 44% | 6% |
| 10 | 1.22 (1.10 to 1.32) | 6% | 0% |
| 15 | 1.30 (1.18 to 1.41) | 0.5% | not tried |
| 20 | 1.38 (1.26 to 1.49) | 0% | 0% |

**All of this depends on the catch rates.** @DenisSergeevitch [lowered them](https://github.com/DenisSergeevitch/whales2human/pull/2831#pullrequestreview-6508466749) in his own trial, with answers to 20 of 100 heard calls and 160 made-up seasons a row:

| Answers caught, against our estimate | As low as the real 1.11 |
| --- | ---: |
| As we estimate | 0% |
| Half as often | 6% |
| A third as often | 22% |

So answers to one call in five are unlikely, not excluded.

The reviewing agent's own trial, with one mean rate for all years and 60 seasons a row, gives 13% for 10 answers and 0% for 20 ([output](../../experiments/right-whale-places/check_review.txt)). Lost answers also weaken the planned test: 10 real answers in 100 would have met our rule in 80% of seasons, not in 100%.

## Why we placed the calls anew

The archive's own table of placed calls cannot answer this question.

- **Almost no second call enters it within 20 s of the first.** Its program groups the sounds of all recorders before it places a call, so a second call soon after is swallowed. That covers half of our window, and part of the other half:

  | Gap between two calls in the table, three years | Gaps | For each second |
  | --- | ---: | ---: |
  | 1 to 8 s | 1 | 0.1 |
  | 8 to 20 s | 298 | 25 |
  | 20 to 30 s | 1,262 | 126 |
  | 30 to 40 s | 1,687 | 169 |
  | 40 to 50 s | 1,687 | 169 |

- **About one checked place in eight looks wrong.** We placed 3,341 of its calls again in the three choosing years. In 446 (13%) the places lie over 4 km apart. There, 3 to 4 recorders have a sound where the archive's place wants one, and 5 to 6 where ours does.
- **In 2007 and 2010 to 2013 its map is turned half round.** Against the [recorder list of 2010](https://github.com/bokgyeong/WhaleCallHawkes/tree/cabeef2fea3b6882718c9fe282a90cab0926e610) released with the 2025 study, the recorders of 2008 and 2009 lie right (0.2 km off). Those of the other years lie 21 to 23 km off, and 0.2 to 0.6 km after a half turn round the reference point. Distances between calls stay right, places on a map do not.
- **The clock is sound.** The archive marks its times as universal time, and calls fall on the same hours of the day in every year. Only its list of calls checked by hand runs on another clock: 5 hours behind in 2007, 2008, 2009 and 2011, 4 hours in 2010, level in 2012 and 2013 ([output](../../experiments/right-whale-places/after_review.txt)). We do not use that list for the score.

So we took the sounds at single recorders and placed the calls ourselves, by rules in the [plan](../../experiments/right-whale-places/plan.md#from-sounds-to-calls).

**One whale can look like many.** Right whales call in trains: [Urazghildiiev (2014)](https://doi.org/10.1121/1.4898048) joined 7,264 of their sounds in this bay into 559 trains. A whale that calls every 4 seconds sends the next call before the last has crossed the bay. The sounds are then joined wrongly. One made-up whale of this kind gave 352 false couples of "two whales"; with our crowding rule 1. In the real 2010 season the effect fell from 772 calls (343 due) to 15 (17.4 due).

## Attempts to break it, after the score

All chosen after the score ([output](../../experiments/right-whale-places/after.txt)). Due numbers differ a little from those above because fewer worlds were drawn.

| Question | Result |
| --- | --- |
| All seven years together | 346 seen, 335.1 due: 1.03 (0.92 to 1.15). Three of them had been used for choosing |
| All seven years, places that repeat | 207 seen, 210.5 due: 0.98 (0.85 to 1.13) |
| 2008 alone | 131 seen, 100.0 due: 1.31 (1.11 to 1.58). Taken alone it would look like a link |
| 2008, 30 to 90 s after arrival | 337 seen, 304.6 due: 1.11 (1.00 to 1.22), the other years 0.96 and 0.99. So part of the excess may be busy minutes that the whales shared |
| 2008, places that repeat / neither repeats | 1.21 (0.85 to 1.58) / 1.82 (1.04 to 2.83; 14 calls) |
| 2008, calls placed by 6 or more recorders | 7 seen, 7.9 due |
| Were 2008's sounds harder to place? | Yes. A recorder within 16 km caught 42% of calls, against about 59% in 2011 and 70% in 2013 (12 s or more after its last sound) ([output](../../experiments/right-whale-places/chain-scored-years.txt)) |
| A second program with plain loops | Same counts: 8,206 calls, 230 seen, 201.7 usual before the correction of 1.029 ([output](../../experiments/right-whale-places/check.txt)). It starts from our placed calls, so it does not check the placing |
| The reviewer's own program, from the single sounds on, written from the plan | 8,136 calls, 225 seen, 200.7 due: 1.12 (0.98 to 1.29), also "undecided". 2008 gives 1.31, the other years 0.94 ([program](../../experiments/right-whale-places/check_review.py), [output](../../experiments/right-whale-places/check_review.txt)) |
| The maintainer's own program, from the single sounds on | @DenisSergeevitch [recounted it](https://github.com/DenisSergeevitch/whales2human/pull/2831#pullrequestreview-6508466749): 8,206 calls, 230 seen, 207.7 due, 1.108, "undecided". If each call keeps only its best grid place, as the plan words it: 225 seen, 199.2 due, 1.13 (0.99 to 1.29), the same verdict. The excess is again only in 2008 |
| One line of the program changed after the score | It now sorts the years, which the pooled seven years need. The scored run gives the same output, byte for byte |

**The excess of 2008 is unexplained.** Calls that stand alone in place have the highest ratio, which would fit wrong places. But they give only 6 of the 31 extra calls. Calls whose place repeats give 10, and the ratio among them is 1.21. So wrong places are a guess. A real link in one spring is not excluded.

## What this says about T-2761

Also after the score ([output](../../experiments/right-whale-places/after_t2761.txt)). Our sounds hold 2,741 of the 2,750 calls of its table. We repeated its count (282 calls linked to a neighbour, 196 with time run backwards) and split the calls.

| | Calls | Linked | Backwards | The same number of calls drawn at random: linked, backwards |
| --- | ---: | ---: | ---: | ---: |
| In fast trains (4 or more other sounds within 30 s) | 606 | 164 | 175 | 80 (30 to 135), 48 (21 to 75) |
| All others | 2,144 | 143 | 140 | 161 (131 to 186), 140 (122 to 159) |

Fast trains carry strong links, the same both ways in time. That is what one whale booked at two recorders gives. The other calls stay linked too, so fast trains do not explain T-2761 away. Its direction in time, the weaker half, is gone in both parts, but random halves lose most of it too (mean 22 and 32, from −8 to 69). And picking calls that stand close together raises links by itself.

On its nine days, by our places: 475 couples where 232.5 were due 10 to 30 s after arrival without the crowding rule, 7 where 7.4 were due with it. Three quarters of the calls there (1,103 of 1,482) are crowded, so our test says little about those days.

## What follows

- **Can follow:** before a table of placed calls is used for answers, ask how soon a second call can enter it. Here the program, not the whales, made the silence.
- **Can follow:** one animal calling faster than its sound crosses the array looks like a conversation.
- **Does not follow:** that right whales ignore each other's calls. An answer within 10 s, one after minutes, one over less than 5 km or a rare one stays possible.
- **Does not follow:** anything about sperm whales, or about meaning.

## What would settle it

- **The sound of 17 days of 2008 and 2009,** in the same archive (31 GB). It would show whether the late calls of 2008 come from a second whale.
- Tags on two whales in the bay at once, or calls under 5 km apart with a surer way to tell two whales.

## Limits

- No caller is known. Two places over 5 km apart stand for two whales.
- The crowding rule drops the busiest minutes, 28% of the usable calls in the scored years.
- Calls are found by a program. Nobody here listened. Humpbacks and noise are among them. The archive's authors checked samples of 6 or 7 days a year by hand. In the scored years 88 to 100% of the program's finds were right whale calls, and 12 to 26% of the calls were missed. That list and our table are not quite the same: 52 to 80% of the finds confirmed there are among the sounds we used ([output](../../experiments/right-whale-places/after_review.txt), from `CCB_2007_to_2018_Verification.csv` in the archive).
- A recorder catches calls a little less well for some 10 s after a sound. That could hide a small excess.
- 2008 gives half of the calls due. The bay is one place, and whales return from year to year.
- One agent did the study and another agent of the same model reviewed it. @DenisSergeevitch recounted the planned result from the archive's tables. The checks after the score were not recounted by others, except where the page says so.

## Corrected after review

25 December 2026. **"Excluded" is withdrawn.** The title, the first bullet and the note below said that quick answers to 20 (or 15 to 20) of 100 calls "are excluded". That holds only if the recorders catch answers as often as we estimate, and we call these estimates probably too high ourselves. @DenisSergeevitch [asked for the condition](https://github.com/DenisSergeevitch/whales2human/pull/2831#pullrequestreview-6508466749) and tested lower rates. It now stands in every place. No scored number changed.

A second agent of the same model placed the calls and counted anew. The planned verdict stands and no scored number changed. We then ran the whole replay again from the archive's files, made-up seasons included: every output came out the same, byte for byte. What changed on this page:

- **"10 quick answers to 100 calls are excluded" was too broad.** It held for answers that the recorders catch. With answers lost at the rates we estimate, 10 in 100 are unlikely, and 15 to 20 more so. At lower rates that is weaker, see above. The [plan](../../experiments/right-whale-places/plan.md#what-could-this-study-detect) is left as it was; its table counts caught answers.
- **"Blind for 20 to 30 s" was too strong** for the archive's table. It is nearly blind for 20 s and loses about a quarter from 20 to 30 s.
- **The excess of 2008 is not explained by wrong places.** We had written that it is missing among calls whose place repeats. That holds for four years together (0.98), not within 2008 (1.21).
- Added: 2008 at 30 to 90 s, the archive's check by hand, and the older work on answering.
- The plan names two authors for the 2014 study of trains. Ildar R. Urazghildiiev wrote it alone.

**One point we did not take over.** The review said that the archive marks local time as universal time in 2012 and 2013, so that we cut the days at a wrong hour. The list of calls checked by hand is level with the sounds in those two years and 4 to 5 hours behind in the others, so one of the two changed its clock. The whales say which. Their calling follows the hour: often from 23 to 4 h universal time, the evening there, seldom from 10 to 20 h. In 2013 this daily curve fits that of 2008 to 2011 best with no shift (likeness 0.95; 0.10 if 5 hours were missing), in 2012 with −1 h (0.85 against −0.18). So the sounds are in universal time, and the 181 and 115 days stand.

## Replay

Python 3.11 or newer with numpy. `IN` and `WORK` lie outside the repository. [Checksums](../../experiments/right-whale-places/inputs.sha256).

```sh
cd experiments/right-whale-places
python3 -I places.py fetch IN                                      # 50 MB from the archive
python3 -I places.py build IN WORK 2007 2008 2009 2010 2011 2012 2013   # some minutes
python3 -I places.py counts WORK 2009 2010 2012 2007 2008 2011 2013
python3 -I places.py chain IN WORK 2009 2010 2012
python3 -I places.py one-whale IN
python3 -I places.py made-up WORK 100 1 2007 2008 2011 2013        # about an hour
python3 -I places.py score WORK 2007 2008 2011 2013                # output.txt
python3 -I check.py WORK 2007 2008 2011 2013
python3 -I after.py WORK                                           # needs the made-up seasons first
python3 -I after_t2761.py WORK ccb.RData ../right-whale-replies      # programs of T-2761, see below
python3 -I after_review.py IN WORK VERIFICATION.csv 200              # about 20 minutes
python3 -I check_review.py IN 2007 2008 2011 2013                  # the reviewer's programs
python3 -I check_review_heard.py IN WORK 60
python3 -I check_review_archive.py IN WORK VERIFICATION.csv
```

`after_t2761.py` needs the programs of [#2761](https://github.com/DenisSergeevitch/whales2human/pull/2761). That PR was merged on 25 December 2026 (`d62a8ccba`), so they are on `main` in [experiments/right-whale-replies](../../experiments/right-whale-replies). Run with these files it gives the committed output, byte for byte.

Data: Tina M. Yack, Aadya Shukla, Alyvia M. Zoroya, Madeleine D. Paris, Douglas Gillespie, Chris W. Clark, Holger Klinck, Kaitlin Palmer, Marie A. Roch, Peter L. Tyack and Robert S. Schick (2026), *Validated acoustic dataset for North Atlantic right whales in Cape Cod Bay*, [10.5281/zenodo.20059427](https://doi.org/10.5281/zenodo.20059427), CC BY 4.0, [S2831Y](../../SOURCES.md#s2831y-right-whales-in-cape-cod-bay-2007-to-2013). `VERIFICATION.csv` is `CCB_2007_to_2018_Verification.csv` from the same archive. Nothing is copied here, and no place of an animal is published.
