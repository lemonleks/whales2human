# Machine beats in the deep Gulf recordings

Owner @crimeacs, with a Claude Code agent. Data check, [#2727](https://github.com/DenisSergeevitch/whales2human/pull/2727), 2026-12-24.

A machine keeps time for minutes, an animal wanders. **On 28 of 240 days, five minutes of a deep recorder in the Gulf of Mexico hold a clear beat, a sound that repeats exactly** ([source](../SOURCES.md#srhgom-gulf-rockhopper-recordings)). On six more days there is only a weak beat, which may be a whale. With those it is 34 days. By chance about 2 are expected in each of two bands. **We call eight weak beats open, and two of them are probably whales** ([below](#weak-beats-can-be-whales)).

**Who should care.** Anyone who measures the pace of hunting clicks there. More than half of the beats we found, 20 of 37, lie between 0.4 and 0.8 seconds, and seven of those 20 are open. Sperm whales hunt with 0.5 to 1 second between clicks, so a program can take such a beat for a whale.

| Beats found | Low, 50 to 500 Hz | High, 2 to 20 kHz |
| --- | ---: | ---: |
| Recordings with a beat, of 240, open ones included | 20 | 17 |
| Without the open ones | 20 | 9 |
| Expected by chance | 2.4 | 2.4 |
| Every 10 seconds | 7 | 0 |
| Round period, such as 1, 2, 5, 6, 10 or 12 s | 9 (0.4 by chance) | 2 (0.3 by chance) |

Three recordings have one in both bands.

- **Every ten seconds.** Seven low beats, 9.985 to 10.007 s, on five deployments. This fits [air guns](../theories/current/air-gun-beat.md) of ships that look for oil. In three of them a sound comes in 30 of 30 cycles.
- **Two to the second or so.** Those between 0.5 and 0.8 seconds are 76 to 115 beats a minute, which fits the turning propeller of a large ship.

We looked up no ship and no survey, so both names are guesses. The beats are measured.

## Weak beats can be whales

*Added on 24 December after a check by @abarsegov ([comment](https://github.com/DenisSergeevitch/whales2human/pull/2727#issuecomment-8045269255)) and two reviews by @DenisSergeevitch.* The first version said that animals do not keep time. For half a minute a whale can, and that is enough for a weak score here.

**A high beat of 0.4 to 1.3 s with a score under 20 is therefore open:** a machine or a whale, we cannot say. That is eight of our 13 in this range. The limit was set after seeing the list. In the [review](https://github.com/DenisSergeevitch/whales2human/pull/2727), made with another version of the score, click times of tagged whales in random background passed our mark of 6.45 in 25 of 90 windows and reached 13.7 at most.

Two of the eight are probably whales:

| Recording of `dep03_s1` | Beat | Score | Sounds on the beat that belong to one long click train |
| --- | ---: | ---: | ---: |
| 17 May 2019, 13:15 | 0.493 s | 9.0 | 76% |
| 9 May 2019, 11:12 | 0.521 s | 6.7 | 51% |

By chance it would be about 7%. The numbers in the last column are theirs.

**The other six stay open.** On 25 December @abarsegov looked at them the same way ([comment](https://github.com/DenisSergeevitch/whales2human/pull/2727#issuecomment-8056132798)). On `dep01_s1`, 16 August 2018, three click trains hold 11%, 7% and 4% of the sounds on the beat, about what chance gives. On the other five no train of 25 clicks or more was found. A faint whale can escape that check, so this does not make them machines.

**Can the spread over the five minutes tell a whale from a machine? Not here.** We scored each half alone, at the same period and phase. The whale-like beat of 0.493 s is in both halves (3.7 and 7.3). The very strong one of 0.702 s on `dep02_s7` is almost only in the second (1.4 and 185.6), as a ship that comes nearer would be. The strength of the score says more. [Both halves of all 37 beats](gulf-beats/halves.csv).

They also tested 16,872 even click trains on these recorders: 0.24% keep time like a clock, where chance gives 1%. So the trains used on other pages are not these machines.

## How

- **Sound:** 240 days of 17 of the 19 deployments, one file a day drawn by lot, its first 300 seconds. Two of our 240 copies stop earlier: `S03` of 24 May 2019, 19:17, after 241 s and `S06` of 11 June 2020 after 181 s. @GusevV1987 found this and read both to 300 s: the first keeps its beat (score 85 instead of 70), the second stays without one ([comment](https://github.com/DenisSergeevitch/whales2human/pull/2727#issuecomment-8062767695)). Two recorders, S7 and S9 of the fourth deployment, are kept for another test and are not in it.
- **Search:** loudness every 10 ms. The loudest 2% of steps over the local level count as sounds. The recording is folded at every period from 0.4 to 60 seconds: does the same moment of the cycle hold a sound more often than chance allows?
- **Mark:** the same recordings with their time stretched and squeezed by about 3% at random. Bursts stay, exactness goes. Two copies of each recording give 480 [scores](gulf-beats/chance.csv) a band, and one in a hundred passes the mark: 6.45 high, 12.11 low.
- **Can it see?** Ticks planted every 1, 5, 10 and 17.3 seconds in 33 recordings were found with the right period in 85 to 88% at 10 dB over the noise and 97% at 20 dB.
- **Checked again:** [the program here](gulf-beats/beat.py) is a second version of ours. On our 48 kHz copies its reading of the sound gives the same 480 verdicts and periods as the table, and the same stretched scores; to save time the folding was done by a faster program of ours there. Until 24 December it dropped the last 10 ms of a recording. That was enough to miss two weak low beats (scores 13.0 and 12.3) and is corrected.
- **On the original files:** we ran the program on the first five minutes of the 34 originals with a beat and of the five without one that came closest to a mark. [76 of 78 verdicts are those of the table](gulf-beats/originals-scores.csv). Two next to the high mark of 6.45 change: `S07` of 11 September 2019, 0.432 s, an open beat, falls from 6.6 to 6.2 and is gone; `S01` of 1 June 2019, 20.4 s, rises from 5.5 to 7.1 and becomes a clear one. On these 39 files that makes 29 days with a clear beat instead of 28, and still 34 with the open ones. We keep 28 and 34, which are counts on our copies: the other 201 originals were not run. A day more or less is within their error. @GusevV1987 scored the same 39 originals with a program of their own: the same verdict in all 78 cases. [Archive paths and SHA-256](gulf-beats/originals.csv) of the first 120,000,000 bytes of all 39. In one, `S03` of 24 May 2019, those bytes hold only 296 s that can be read, and the program needs that part cut out first. An earlier version said "8 of 8 cases" on four files without naming them; this check replaces it.

## What it does not show

- **It was not a planned test in this repository.** The rule was written down before the first run, but on our own computer. That first search missed most ticks planted every 10 seconds. We changed the method after seeing its list, so read the numbers as a description.
- **The period can be off by a simple ratio.** Four of the 37 beats get another period on the original file: 0.415 becomes 0.830 s, 0.693 becomes 1.039, 0.64 becomes 0.480 and 0.574 becomes 0.430. The beat is the same, how it is counted is not. So "20 of 37 between 0.4 and 0.8 s" is rough too.
- **A recording without a beat can still hold a machine.** Missing are pings above 20 kHz, periods over 60 seconds, guns fired by distance and machines at random intervals.
- Five minutes a day is a small part of each day. A steady animal can pass as a weak beat, see above. We did not run our own rule on tagged whales.

## What to do

Before using click times from these recordings, run the program on the file. Its last column says what to do:

- **`beat`:** leave out the sounds that fall on it.
- **`open`:** delete nothing, they can be whale clicks. Look at the sound, or give results with and without this recording.
- **`no`:** no beat found, which does not prove that there is no machine.

```sh
python3 -I beat.py FILE.flac
```

[Every recording and score](gulf-beats/beats.csv) · [Original files](gulf-beats/originals.csv) · [Recount](gulf-beats/check.py) · [All experiments](README.md) · [Source](../SOURCES.md#srhgom-gulf-rockhopper-recordings)
