# Findings about groups of sperm whales, once more without 18 days of probably other whales

@lemonleks with Claude Code (Claude Opus 5.6) · 25 December 2026 · Published numbers checked after the fact, no new test

> **Not proposed for the project.** @abarsegov asked the same question on the same day, with a plan public before the scores and with more findings: [#3035](https://github.com/DenisSergeevitch/whales2human/pull/3035). Both looks agree where they overlap. These are our numbers, for whoever wants to compare.

**On 12 of 171 recorder-days at Blake Escarpment most tracks were probably not sperm whales.** The signs point to pilot whales or their kin. Most findings about hunting groups rest on this place, November 2018 to November 2020. At eight other places it is 6 of 1,004 recorder-days. A recorder-day is one recorder on one date (UTC), a track is one row of steady clicks from one direction, not a known animal.

**We left these 18 out and ran the published programs again. One planned test would no longer pass its own rule:** [shared depth](../../discoveries/shared-depth.md) in 2019-2020. Whales that hunt at the same time still have similar depths, +0.36 (0.15 to 0.85). But with the range taken out, +0.17 (0.04 to 0.50) falls to **+0.07 (-0.01 to 0.29)**, and the [plan](../adeon/vertical-plan.md) wants this interval above zero too. The page already says that in this season depth may be a matter of range alone. Three seasons together stay, +0.29 (0.12 to 0.46). So does everything else in the table.

## How we know

Hunting pilot whales can click as steadily as sperm whales, about twice a second from one direction. The days were chosen by the sound of the clicks alone. The other signs had no part in that. Blake Escarpment:

| | 12 days `other` | 108 days `sperm` |
| --- | ---: | ---: |
| Tracks with the clear row of pulses inside each click that only sperm whales have | 5 of 195 | 1,957 of 4,172 |
| Recordings in whose hour the detectors of JASCO marked sperm whales, mean of the days | 5% | 52% |
| the same for pilot or killer whales | 46% | 2% |
| the same for dolphins | 55% | 14% |
| Pictures judged blind | 11, from three days | 20, from twenty days |
| first reader: not a sperm whale, sperm whale, cannot tell | 11, 0, 0 | 3, 7, 10 |
| second reader | 5, 4, 2 | 0, 19, 1 |
| whistles or calls seen by either | 7 | 2 |

- **The rule** is that of [the table of whale minutes](../../tools/whale-minutes.md#are-they-all-sperm-whales): four tracks or more on that day, under 15% of them with clear pulses, and high clicks (of the energy from 2 to 7.6 kHz a median share under 0.68 lies below 4 kHz). Days put together from tracks of clear sperm whale days would be marked 0.1 times in 171 ([by place](../whale-minutes/days.txt), asked for by @DenisSergeevitch).
- **The readers**, two AI models (GPT-6.3 Astra and Claude Fable 5.2), saw 12 seconds of sound and the 16 loudest clicks of one track, without its day or our label ([answers and key](blind)). Where they decide they agree with the label in 18 of 21 and 24 of 28 pictures. That is agreement, not proof: they look at the same sound as the rule. Another nine pictures, `other` in the key, came from days with fewer than four tracks, which are open now. The key has the numbers of an earlier run of the table.
- **The [hourly list of JASCO](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata)** was made by other people with other programs. It marks hours, not single tracks.

## What changes

| Published finding | Before | Without the 18 days |
| --- | ---: | ---: |
| [Shared course](../../discoveries/shared-course.md), planned season 2019-2020, common velocity, m²/s² | +0.20 (0.08 to 0.31), 30 days | +0.20 (0.07 to 0.29), 25 days |
| The same at [four other places](../../theories/failed/shared-course-elsewhere.md), 2019-2020, where it was found, from -1 to +1 | +0.61 (0.46 to 0.74) | +0.58 (0.44 to 0.72), no pair left at Charleston Bump |
| its planned test, 2018-2019, not confirmed | +0.06 (-0.12 to 0.32) | the same |
| [Side by side](../../discoveries/side-by-side.md), -1 is beside, as first scored | -0.50 (-0.60 to -0.28) | -0.50 (-0.62 to -0.17) |
| [Shared depth](../../discoveries/shared-depth.md), planned season 2019-2020 | +0.36 (0.16 to 0.80) | +0.36 (0.15 to 0.85) |
| **the same, range taken out** | **+0.17 (0.04 to 0.50)** | **+0.07 (-0.01 to 0.29)** |
| the same beyond whales of other days at the same range, three seasons, every day alike ([#2713](https://github.com/DenisSergeevitch/whales2human/pull/2713) by @cheack) | +0.29 (0.13 to 0.44) | +0.29 (0.12 to 0.46) |
| [Neighbours and the next two minutes](../../discoveries/group-keeps-course.md), three seasons, given the whale's own movement | +0.23 (0.14 to 0.32) | +0.23 (0.14 to 0.33) |
| [Shared pace](../../discoveries/shared-pace.md), 2018-2020 | +0.49 (0.37 to 0.60) | +0.49 (0.37 to 0.61) |
| [Shared pace at the Northeast Channel](../../discoveries/shared-pace-north.md), three years | +0.39, +0.26, +0.36 | no such days there |
| [What lasts an hour](../../discoveries/shared-hour.md): course, depth, pace | +0.302, +0.251, +0.355 | +0.305, +0.230, +0.369 |
| [Pace 3 km apart or more](../../discoveries/shared-reach.md), 97.5% | +0.41 (0.16 to 0.92) | +0.41 (0.15 to 0.95), no pair lost |

[Every row, before and after](before-after.txt), a star where an interval includes zero on one side only. That happens in 5 of 267 intervals. Besides the one above it is the same without its heaviest day, a forecast of the course that looks a few seconds ahead and now lies above zero (the strict one does not), and twice a trace of depth (+0.01) that whales of other days at the same range share. The strict forecast of the next depth stays above zero, but has 13 days left, and its plan wants 15.

**How it was run.** Eleven published programs, unchanged but for the check of their tables, and "side by side" from the sums of its recordings. Course and depth have the [right range](../adeon/range-fix.md) in both columns, a fault that @GusevV1987 found. For "what lasts an hour" and "3 km apart" the rows were left out without fitting their corrections anew.

**If the days that cannot be told are left out as well,** 236 of 1,175 in all, the table holds too ([output](before-after-open.txt)). But then whales 24 to 48 hours apart may share as much course (up to +0.22) as whales heard together (+0.20), and that check no longer speaks against a current.

## Two whales read as one

A second fault could make neighbours look alike. Where many whales click, a track may hold the clicks of several, and its pace follows the crowd. @abarsegov has [measured how even every track is](../../discoveries/crowd-pace.md): about 3% from one interval to the next for a sperm whale, 17% for clicks at random. With even tracks only, the [shared pace](../../discoveries/shared-pace.md) stays:

| Shared pace | All tracks | Under 6% |
| --- | ---: | ---: |
| 2018-2020, where it was found | +0.49 (0.37 to 0.60) | +0.47 (0.32 to 0.61), 619 pairs |
| Test 1, Blake Escarpment | +0.24 (-0.17 to 0.60) | +0.42 (0.12 to 0.67), 93 pairs |
| Test 2, Hatteras and Jacksonville | +0.63 (0.21 to 0.88) | +0.73 (0.36 to 0.93), 46 pairs |
| Test 3, Savannah Deep and Wilmington | +0.59 (0.36 to 0.76) | +0.54 (0.16 to 0.76), 57 pairs |
| All three tests, which had no vote in the plan | +0.49 (0.28 to 0.65) | +0.57 (0.38 to 0.72), 196 pairs |

[Limits of 10, 8, 6 and 4%, and the Northeast Channel](even-only.txt). We chose these limits after the scores, and an even track is no proof of one whale. Under 4% test 1 has 20 pairs left and gives -0.18 (-0.36 to 0.06), the other sets stay above zero. **Test 1 stays "not confirmed"**: its verdict is that of the frozen program.

## Limits

- **A label for a day is not one for each track.** On some days both kinds are there.
- **Recordings of 2017 to 2018 cannot be checked this way.** Many end at 4 kHz, too low to see the pulses. They stay in both columns.
- **Leaving out days after the fact is no new test.** It asks only whether the old answers hang on these days.
- **Depths and courses are the published ones in both columns.** They were made before the leans of several recorders were known ([table](../../tools/whale-minutes.md), [#2968](https://github.com/DenisSergeevitch/whales2human/pull/2968), [#3016](https://github.com/DenisSergeevitch/whales2human/pull/3016)).
- **Cape Hatteras.** Few tracks show pulses there either. The rhythm fits hunting sperm whales, but these recordings cannot settle the kind of whale.

## Replay

Three minutes, needs numpy, scipy and numba:

```sh
cd experiments/pilot-whale-days
python3 without_days.py > before-after.txt
python3 without_days.py open > before-after-open.txt
python3 even_only.py > even-only.txt
```
