# Whole Watkins tapes hold too few clean openings to test W01 this way

**NO-GO.** The [plan](plan.md) asked for 45 clean openings on the scoring dates, with five or more on each of four dates. The 17 scoring tapes gave **7, on four dates, and no date reached five**. The count is the same on both time bases. [W01](../../discoveries/closing.md) was not scored, and this says nothing for or against it. No discovery changes and the progress bar does not move.

@ponikarovskii with Claude Code (Claude Opus 5.6) · [#2762](https://github.com/DenisSergeevitch/whales2human/pull/2762) · 25 December 2026 · continues @egbred's [gate](../w01-watkins-gap/README.md) ([#1680](https://github.com/DenisSergeevitch/whales2human/pull/1680))

What others can use now:

- **[Click times, directions and sources](clicks/)** of 22 whole tapes from 12 dates, about ten hours. Twelve of the tapes have no coda in the annotated table [S28V](../../SOURCES.md#s28v-caribbean-repertoires). The count can be repeated from them without the sound.
- **[Clocks](#four-hydrophones-on-one-clock).** Three tapes of three dates have all four hydrophones on one clock: 83022, 84015 and 87023. A better separation should start there.
- **[A warning for automatic cuts](#trains-that-never-slow-down).** Trains that never slow down can look like W01 once a program has cut them. Leaving out long gaps that may be a missed click helps on clean openings and is not enough on crowded ones.

## The count

Tape time. "Given" is the share of clicks given to a source. "Shifted" is the number of openings found when the second channel is moved by 20, 47 and 133 s, where no whale can match. More than a tenth of the real openings there, on average, leaves the tape out.

| Date | Tape | Pair | Clicks | Given | Openings | Clean | Shifted | |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| 12 Nov 1981 | 81019 | 2-3 | 40,620 | 31% | 45 | **3** | 3, 1, 1 | |
| 9 Nov 1983 | 83022 | 3-4 | 42,003 | 41% | 7 | 0 | 0, 0, 0 | |
| 11 Nov 1983 | 83031 | 3-4 | 48,913 | 1% | 2 | **1** | 0, 0, 0 | |
| 20 Mar 1984 | 84015 | 3-4 | 41,178 | 29% | 7 | 0 | 1, 0, 0 | |
| 21 Mar 1984 | 84017 | 1-2 | 65,310 | 1% | 2 | **2** | 0, 0, 0 | |
| 1 Feb 1987 | 87005 | 1-2 | 86,834 | 73% | 31 | 1 | 19, 16, 15 | left out |
| 1 Feb 1987 | 87006 | 3-4 | 94,867 | 81% | 15 | 0 | 22, 15, 23 | left out |
| 2 May 1987 | 87018 | 3-4 | 71,052 | 3% | 1 | 0 | 0, 0, 0 | |
| 2 May 1987 | 87019 | 1-2 | 56,274 | 1% | 0 | 0 | 0, 0, 0 | |
| 2 May 1987 | 87022 | 3-4 | 71,316 | 80% | 3 | 0 | 3, 1, 1 | left out |
| 2 May 1987 | 87023 | 1-2 | 78,008 | 48% | 11 | 0 | 6, 6, 1 | left out |
| 2 May 1987 | 87024 | 1-2 | 70,319 | 63% | 6 | 0 | 1, 1, 3 | left out |
| 3 Apr 1990 | 90012 | 1-2 | 54,669 | 54% | 6 | 0 | 0, 0, 0 | |
| 3 Apr 1990 | 90013 | 1-2 | 64,354 | 72% | 2 | 0 | 0, 1, 1 | left out |
| 6 Apr 1990 | 90026 | 1-2 | 61,262 | 54% | 13 | 0 | 0, 1, 0 | |
| 5 May 1994 | 94002 | 3-4 | 27,120 | 19% | 2 | **1** | 0, 0, 0 | |
| 5 May 1994 | 94003 | 3-4 | 29,471 | 19% | 1 | 0 | 2, 5, 2 | left out |
| **Scoring, tapes that count** | | | | | **85** | **7** | | |
| 5 Apr 1990, development | 90018, 90019, 90021 | 3-4 | | | 2 | 0 | 0 | |
| 14 Oct 1990, development | 90036, 90040 | 1-2, 3-4 | | | 58 | 20 | 1, 0, 1 | |

Full output: [count.txt](count.txt), with the count on time corrected by mains hum. All 214 openings: [openings.csv](openings.csv). The seven tapes left out would add one clean opening.

**A second program.** A fresh agent of the same model saw only the plan and the click tables, and wrote its own count ([second_count.py](second_count.py), [second_edges.py](second_edges.py), [output](second_count.txt)). It found the same 214 openings, one by one, with the same ones clean. It also tried other readings of the plan. The loosest lets another source spoil an opening only with five clicks inside it. That gives 28 clean openings and two dates with five or more, still a NO-GO. The seven tapes left out would bring it to 42 and four dates, just under the 45.

**The other pair of hydrophones** hears 4 of the 7 clean openings as one source: 3 of 3 on 81019, 1 of 1 on 83031, 0 of 2 on 84017 and 0 of 1 on 94002. Output: [confirm.txt](confirm.txt).

**A second whale to follow.** The program of [#1415](https://github.com/DenisSergeevitch/whales2human/pull/1415), unchanged, expects **5.0 bouts** on the scoring dates, most of them on 2 May 1987 (2.6). It needs 60 on six dates. Output: [listener.txt](listener.txt). No change in any whale's clicks was scored.

**Order of events.** The plan and the programs were public in the draft at 23:25 CET on 24 December, before any scoring tape was opened. I first counted at 23:56:26, when the second pair of development tape 90021 was still running, and again at 23:56:50 on the full set. Only the row of 90021 changed.

## After the count

Everything below was chosen after the count. It is **exploratory** and changes no verdict. Program: [after.py](after.py).

The maintainer [asked](https://github.com/DenisSergeevitch/whales2human/pull/2762#pullrequestreview-6501788001) for three things to be settled before counting. The review came at 23:53, three minutes before the first count, while the tapes were being processed. I read it only after counting. So these are answers, not conditions fixed in advance.

### Clean, read more strictly

#1680 lets a click of any other source spoil an opening. The plan ignored sources of fewer than five clicks, and it ignored clicks that got no source. That was looser, and the plan should have said so.

| Clean openings | Scoring | Development |
| --- | ---: | ---: |
| As planned | 7 | 20 |
| No click of any other source, however short, as in #1680 | 2 | 16 |
| No other click at all | 0 | 4 |

By tape: [strict.txt](strict.txt). The two left under #1680's reading are both on 81019.

### Trains that never slow down

I planted trains of 9 to 30 clicks in every tape: real clicks of that tape at a new delay, pace 32 to 58 ms with 5% jitter, never a gap of 100 ms. One set keeps its loudness, the other fades to a quarter of it. Then the separator and the W01 scorer ran on them. None has a slowdown, so a fair test should find nothing.

All 22 tapes together, each tape as its own date ([planted.csv](planted.csv)). "Ended" is the number of trains that stopped within two clicks of a long gap:

| Openings | Rule | Steady trains | Fading trains |
| --- | --- | --- | --- |
| All | #1680 | 215 ended, 127.2 expected: **holds** | 189 ended, 105.8 expected: **holds** |
| All | Planned | Excess 5.8 on 16 forecasts: **holds** | Excess 3.3 on 20: **holds** |
| Clean | #1680 | 19 ended, 13.0 expected: **holds** | 38 ended, 17.2 expected: **holds** |
| Clean | Planned | No forecast left: fails | One forecast left: fails |

So the maintainer was right. A missed click leaves a double gap and a broken train ends early, and together they look like a slowdown before the end. #1680's rule sees W01 where there is none, even on clean openings. The planned rule leaves out gaps that may be one missed click. On clean openings, the only ones the plan scores, it then finds nothing, as it should. On crowded ones it is still fooled.

This does not show that the planned test would have found W01 if it were there. Next time, trains with a slowdown must be planted too.

### What the count can miss

The plan set no pass level for recovery. That was an omission and not a choice, so take this condition as not met.

| Planted trains | Found whole | Opening found | Clean opening found |
| --- | ---: | ---: | ---: |
| Steady, 6,124 | 21% | 50% | 16% |
| Fading, 6,124 | 13% | 35% | 14% |

By tape, steady trains come back whole in 2% (81019) to 72% of cases (83031). On 81019 the program hears the planted clicks but finds the right delay for only 24% of them.

A rough correction divides the clean openings of a tape by its share of clean planted ones. It gives about 66 on 81019, 23 on 84017, 2 on 94002 and 1 on 83031. That would be more than 45, but only on two dates of the four needed. A tape with no clean opening is not empty for sure either: 83022 and 84015 could each hold about 20 and show none. **So NO-GO is about this method and not about what the tapes hold.**

### The other pair

After a GO, I would have reported W01 also on the confirmed openings alone, and limited the claim to them if the two disagreed. With 4 of 7 confirmed there is nothing to limit.

### The 400 made-up sets

`after.py scorer` holds the code behind the numbers in the plan ([scorer.txt](scorer.txt)). Six dates of twelve trains, each with 10 to 28 clicks at 50 ms, where any gap from the eighth on is 130 ms with a chance of 0.08, wherever the train ends. The rule of #1680 holds in 25 sets, fails in 283 and has too few cases in 92. The planned rule, with the cut for missed clicks, holds in none.

## Four hydrophones on one clock

Two channels share a clock if the offset between them stays the same through the tape. I compared the loudness of the clicks over time in windows of 20 s, with offsets up to 8 s ([clocks.csv](clocks.csv)), and fitted one straight line per pair of channels ([lines.csv](lines.csv)). Whales themselves move the offset by up to 60 ms.

| Tapes | Channels 1-2 against 3-4 |
| --- | --- |
| **83022, 84015, 87023** | **One clock.** Constant offset of about +240, −10 and −55 ms, drift under 1.6 ms a minute, at least 92% of windows within 50 ms |
| 90040 | Steady drift of 24 to 26 ms a minute from about 0, 93 to 96% of windows. Can be corrected |
| 87005, 87006, 83031 | Slow drift (19 to 25, 14 to 26 and 3 to 12 ms a minute), 40 to 91% of windows |
| 90012, 90018, 90019, 90021, 90026, 94003 | Fast drift of about 100 to 220 ms a minute, a line fits 29 to 73% of windows |
| 81019 | Channels 1 and 2 share a clock. From 16.7 minutes on, channel 3 comes 0.206 s late, and once for a few seconds before that |
| 84017, 87018, 87019, 87022, 87024, 90013, 90036, 94002 | No common offset found |

Channels 1-2 share a clock on every tape, and so do 3-4 where the tape has them. Only on 83031, which has few whales, do no more than 40 of 59 windows show it for 1-2. The [plan](plan.md#which-whale-made-the-click) said that the two pairs always drift apart. On the first three tapes they do not.

**Next step.** On 83022, 84015 and 87023 a click has up to three independent delays instead of one, so whales that one pair confuses can be told apart. They are three dates, and 81019 is a fourth. The gate asks for four, so nothing is to spare, and tapes of new dates would help more than longer ones. 90040 can serve for tuning once its drift is taken out. A second attempt needs its own plan, with a pass level for planted trains. **Nothing after click nine was looked at on any scoring tape.** Later clicks are in the tables, so fix the plan before opening them.

## Click tables

[clicks/](clicks/) holds one file for the pair counted on each tape, and one for any other pair that passes the check in [clicks.csv](clicks.csv). Columns: time on that pair's reference channel in seconds, delay in ms, number of the source, level in dB against the median click. Only sources of five or more clicks are listed.

**Read the column `trusted` first.** It says yes if at least a tenth of the clicks got a source and at least three times as many as with the second channel shifted. I chose this rule after the count. Where it says no, most sources may be chance or noise. Those tables are there to repeat the count, not to study whales. Source numbers of two pairs of one tape have nothing to do with each other.

## Limits

- **The count missed the last ten minutes of 81019.** Its pair is 2-3, and channel 3 jumps at 16.7 minutes, so almost no click got a source after that. I saw it only after the count. With 0.207 s of channel 3 cut out at 16.725 minutes, the unchanged programs give 51 openings instead of 45 and still 3 clean. The new table is [81019_23_corrected.csv.gz](clicks/81019_23_corrected.csv.gz). No other counted pair has such a jump.
- Two whales in one direction look like one source.
- The museum's date is the only sign of independence.
- Tapes 84015, 90036 and 90040 were also used in [#1818](https://github.com/DenisSergeevitch/whales2human/pull/1818). The public Watkins cuts and S28V come from the same tapes, so keep a tape in one group.
- The separator was written once. Both recounts start from its tables, so they do not test it.

## Sound, terms and how to check

Recordings by William A. Watkins and colleagues. **William A. Watkins Collection, courtesy of the New Bedford Whaling Museum and WHOI.** Non-commercial use only. The sound is not here and must not be passed on. The tables hold measurements made from it: times, delays, levels and counts. Use them on the same non-commercial terms and with the same credit.

**To check without the sound:** `after.py recount` ([output](recount.txt)) and `second_count.py` repeat the count from [clicks/](clicks/).

**To check with the sound:** the decisive tapes are 81019, 83031, 84017 and 94002, 15 files. Each tape has a page in the museum's [online catalogue](https://newbedford.emuseum.com/), found by its number, with one WAV file per hydrophone that plays and downloads in an ordinary browser. The site refuses scripts. The museum gave me permission for these tapes, so ask it before taking many. [inputs.sha256](inputs.sha256) has the checksums of all 87 files.

[Commands and expected output](../README.md#t-2762-whole-watkins-tapes)
