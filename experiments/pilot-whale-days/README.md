# Some of the whales at Blake Escarpment were pilot whales. The findings hold without them

@lemonleks with Claude Code (Claude Opus 5.6) · [#0000](https://github.com/DenisSergeevitch/whales2human/pull/0000) · DATE · A check of published numbers, no new test

**On 32 of 171 days the animals that were taken for sperm whales were most likely pilot whales.** This is Blake Escarpment, November 2018 to December 2020, the place that most findings about hunting groups rest on. They are only 5% of the whales, but 19% of the days, and nearly all tests there count or draw days.

**Without these days nearly everything stays.** We ran eleven published programs again. Of their 159 intervals four change sides at zero. The one that matters: in the planned test of [shared depth](../../discoveries/shared-depth.md), what is left after the range is taken out falls from +0.19 (0.04 to 0.54) to **+0.08 (-0.01 to +0.29)**. That page already said that this season alone does not show it.

## How we know

Hunting pilot whales can click as steadily as sperm whales, about twice a second from one direction. Three signs tell them apart. The days were chosen by the first alone.

| | 32 days `other` | 108 days `sperm` |
| --- | ---: | ---: |
| Whales with the row of pulses inside each click that only sperm whales have | 5 of 229 | 1,951 of 4,177 |
| Share of a day's recordings in whose hour the detectors of JASCO heard sperm whales | 11% | 52% |
| the same for pilot whales | 29% | 2% |
| the same for dolphins | 60% | 14% |
| 20 pictures each, first reader: not a sperm whale, sperm whale, cannot tell | 16, 1, 3 | 3, 7, 10 |
| second reader | 7, 5, 8 | 0, 19, 1 |
| whistles or calls seen by either | 10 | 2 |

- **The rule** is that of [the table of whale minutes](../../tools/whale-minutes.md#are-they-all-sperm-whales): under 15% of the whales of the day have clear pulses, and their clicks are high (median share of energy below 4 kHz under 0.68). [Every day](../whale-minutes/days.csv).
- **The readers**, two AI models (GPT-6.3 Astra and Claude Fable 5.2), saw 12 seconds of sound and the 16 loudest clicks of one followed animal, without its day or our label ([answers and key](blind)). They are cautious, but where they decide they agree with the label in 23 of 27 and 26 of 31 pictures.
- **JASCO's hourly list** ([source](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata)) was made by other people with other programs.

## What changes

| Published finding | Before | Without the 32 days |
| --- | ---: | ---: |
| [Shared course](../../discoveries/shared-course.md), common velocity, m²/s² | +0.173 (0.062 to 0.263), 31 days | +0.192 (0.076 to 0.292), 27 days |
| [Side by side](../../discoveries/side-by-side.md), -1 is beside | -0.50 (-0.60 to -0.28) | -0.49 (-0.61 to -0.14) |
| [Shared depth](../../discoveries/shared-depth.md), planned season | +0.36 (0.15 to 0.79) | +0.36 (0.15 to 0.86) |
| **the same, range taken out** | **+0.19 (0.04 to 0.54)** | **+0.08 (-0.01 to 0.29)** |
| the same beyond strangers at the same range, three seasons, days alike | +0.29 (0.13 to 0.44) | +0.31 (0.14 to 0.47) |
| [Neighbours and the next two minutes](../../discoveries/group-keeps-course.md), three seasons, given the whale's own movement | +0.23 (0.14 to 0.32) | +0.23 (0.14 to 0.32) |
| [Shared pace](../../discoveries/shared-pace.md), 2018-2020 | +0.49 (0.37 to 0.60) | +0.49 (0.36 to 0.61) |
| [What lasts an hour](../../discoveries/shared-hour.md): course, depth, pace | +0.30, +0.25, +0.36 | +0.31, +0.23, +0.37 |
| [Pace 3 km apart](../../discoveries/shared-reach.md) | +0.41 (0.16 to 0.92) | +0.41 (0.15 to 0.95) |

[All 159 lines, before and after](before-after.txt), a star where an interval changes sides at zero. If the 31 days that cannot be told are left out as well, the same lines hold ([output](before-after-open.txt)). A second model replayed some 130 numbers of 20 pages with its own scripts and came to the same. It also found one more line that moves: 24 to 48 hours apart the shared course can now reach +0.20, as high as for whales heard together (+0.19), so that check no longer speaks against a current.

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
- Other places: off Cape Hatteras few whales show pulses too, but there the reason is distance. They stand at the horizon, their clicks have lost their high part, and their rhythm is that of hunting sperm whales. On 3 to 5 October 2018, which carry much of [that finding](../../discoveries/shared-course-hatteras.md), the clicks reach 20 kHz as those of sperm whales do.

## Replay

Half a minute, needs numpy, scipy and numba:

```sh
cd experiments/pilot-whale-days
python3 without_days.py > before-after.txt
python3 without_days.py open > before-after-open.txt
python3 even_only.py > even-only.txt
```
