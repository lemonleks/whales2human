# On 12 of 171 days at Blake Escarpment most whales were probably not sperm whales. The findings hold without these days

@lemonleks with Claude Code (Claude Opus 5.6) · [#0000](https://github.com/DenisSergeevitch/whales2human/pull/0000) · 25 December 2026 · A check of published numbers, no new test

**On 12 of 171 days most of the animals that were taken for sperm whales were probably none.** The signs point to pilot whales or their kin. This is Blake Escarpment, November 2018 to November 2020, the place that most findings about hunting groups rest on. At eight other places it is 6 of 1,004 days.

**Without these 18 days nearly everything stays.** We ran twelve published programs again. Of their 252 intervals five change sides at zero. The one that matters: in the planned test of [shared depth](../../discoveries/shared-depth.md), what is left after the range is taken out falls from +0.17 (0.04 to 0.50) to **+0.07 (-0.01 to 0.29)**. That page already said that in this season it may be a matter of range alone.

## How we know

Hunting pilot whales can click as steadily as sperm whales, about twice a second from one direction. The days were chosen by the sound of the clicks alone. The other signs had no part in that. Blake Escarpment:

| | 12 days `other` | 108 days `sperm` |
| --- | ---: | ---: |
| Whales with the clear row of pulses inside each click that only sperm whales have | 5 of 195 | 1,957 of 4,172 |
| Share of a day's recordings in whose hour the detectors of JASCO heard sperm whales | 5% | 52% |
| the same for pilot whales | 46% | 2% |
| the same for dolphins | 55% | 14% |
| Pictures judged blind | 11 | 20 |
| first reader: not a sperm whale, sperm whale, cannot tell | 11, 0, 0 | 3, 7, 10 |
| second reader | 5, 4, 2 | 0, 19, 1 |
| whistles or calls seen by either | 7 | 2 |

- **The rule** is that of [the table of whale minutes](../../tools/whale-minutes.md#are-they-all-sperm-whales): under 15% of the whales of the day have clear pulses, their clicks are high (median share of energy below 4 kHz under 0.68), and there are four whales or more. If all animals were sperm whales, it would mark 0.1 of the 171 days ([error rate by place](../whale-minutes/days.txt), asked for by @DenisSergeevitch). [Every day](../whale-minutes/days.csv).
- **The readers**, two AI models (GPT-6.3 Astra and Claude Fable 5.2), saw 12 seconds of sound and the 16 loudest clicks of one followed animal, without its day or our label ([answers and key](blind)). They are cautious, but where they decide they agree with the label in 18 of 21 and 24 of 28 pictures. Another nine pictures came from days with fewer than four whales, which we had called `other` at first and leave open now.
- **JASCO's hourly list** ([source](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata)) was made by other people with other programs.

## What changes

| Published finding | Before | Without the days |
| --- | ---: | ---: |
| [Shared course](../../discoveries/shared-course.md), common velocity, m²/s² | +0.20 (0.08 to 0.31), 30 days | +0.20 (0.07 to 0.29), 25 days |
| The same at [four other places](../../theories/failed/shared-course-elsewhere.md), 2019-2020, from -1 to +1 | +0.61 (0.46 to 0.74) | +0.58 (0.44 to 0.72) |
| [Side by side](../../discoveries/side-by-side.md), -1 is beside, as first scored | -0.50 (-0.60 to -0.28) | -0.50 (-0.62 to -0.17) |
| [Shared depth](../../discoveries/shared-depth.md), planned season | +0.36 (0.16 to 0.80) | +0.36 (0.15 to 0.85) |
| **the same, range taken out** | **+0.17 (0.04 to 0.50)** | **+0.07 (-0.01 to 0.29)** |
| the same beyond strangers at the same range, three seasons, days alike | +0.29 (0.13 to 0.44) | +0.29 (0.12 to 0.46) |
| [Neighbours and the next two minutes](../../discoveries/group-keeps-course.md), three seasons, given the whale's own movement | +0.23 (0.14 to 0.32) | +0.23 (0.14 to 0.33) |
| [Shared pace](../../discoveries/shared-pace.md), 2018-2020 | +0.49 (0.37 to 0.60) | +0.49 (0.37 to 0.61) |
| [Shared pace at the Northeast Channel](../../discoveries/shared-pace-north.md), three years | +0.39, +0.26, +0.36 | no such days there |
| [What lasts an hour](../../discoveries/shared-hour.md): course, depth, pace | +0.302, +0.251, +0.355 | +0.305, +0.230, +0.369 |
| [Pace 3 km apart](../../discoveries/shared-reach.md) | +0.41 (0.16 to 0.92) | +0.41 (0.15 to 0.95) |

[All 252 lines, before and after](before-after.txt), a star where an interval changes sides at zero. Course and depth have the [right range](../adeon/range-fix.md) in both columns. The other stars: the same without its heaviest day, one forecast that rises above zero, and twice a trace of depth (+0.01) that whales of different days at the same range now share. If the days that cannot be told are left out as well, 236 of 1,175 in all, the table holds too ([output](before-after-open.txt)).

## Two whales read as one

A second fault could make neighbours look alike. Where many whales click, a track may hold the clicks of several, and its pace follows the crowd. @abarsegov has [measured how even every track is](../../discoveries/crowd-pace.md): about 3% from one interval to the next for a sperm whale, 17% for clicks at random. With even tracks only, the [shared pace](../../discoveries/shared-pace.md) stays:

| Shared pace | All tracks | Under 6% |
| --- | ---: | ---: |
| 2018-2020, where it was found | +0.49 (0.37 to 0.60) | +0.47 (0.32 to 0.61), 619 pairs |
| Test 1, Blake Escarpment | +0.24 (-0.17 to 0.60) | +0.42 (0.12 to 0.67), 94 pairs |
| Test 2, Hatteras and Jacksonville | +0.63 (0.21 to 0.88) | +0.73 (0.36 to 0.93), 46 pairs |
| Test 3, Savannah Deep and Wilmington | +0.59 (0.36 to 0.76) | +0.54 (0.16 to 0.76), 57 pairs |
| **All three tests** | +0.49 (0.28 to 0.65) | **+0.57 (0.38 to 0.72)**, 197 pairs |

[Limits of 10, 8, 6 and 4%, and the Northeast Channel](even-only.txt). Under 4% test 1 has 20 pairs left and gives -0.18 (-0.36 to 0.06), the other sets stay above zero. **Test 1 stays "not confirmed"**: its verdict is that of the frozen program.

## Limits

- **A label for a day is not one for each whale.** On some days both kinds are there.
- **The two seasons before, 2017 to 2018, cannot be checked this way.** Their sound ends at 4 kHz, too low to see the pulses.
- **Leaving out days after the fact is no new test.** It asks only whether the old answers hang on these days.
- **Depths of the lander BLE2018-384 are the published ones in both columns.** It tilted in autumn 2019, as @abarsegov found, and [#2968](https://github.com/DenisSergeevitch/whales2human/pull/2968) scores these findings with its right verticals.
- Other places: off Cape Hatteras few whales show pulses too, but there the reason is distance. They stand at the horizon, their clicks have lost their high part, and their rhythm is that of hunting sperm whales. On 3 to 5 October 2018, which carry much of [that finding](../../discoveries/shared-course-hatteras.md), the clicks reach 20 kHz as those of sperm whales do.

## Replay

Some minutes, needs numpy, scipy and numba:

```sh
cd experiments/pilot-whale-days
python3 without_days.py > before-after.txt
python3 without_days.py open > before-after-open.txt
python3 even_only.py > even-only.txt
```
