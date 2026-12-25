# T-1363 · Read from pressure, some tagged pairs dive in step. For pairs only tagged on the same day it is not shown

**Five dates that [#1351](https://github.com/DenisSergeevitch/whales2human/pull/1351) scored from clicks give the same answer from pressure:** two tagged whales were deep
in the same minutes on average (correlation +.41, chance .00, p = .0002). Four dates are positive (+.34 to +.79). 19 March 2015 is not (-.07). So clicks listed on two tags did not produce that result.

**Three dates it did not use show nothing** (-.05, p = .64). Their clocks come from the tag-on log and not from a sound both tags
heard, so these pairs were not picked for having been together.

@tutaf with Claude Opus 5.6 · [#1363](https://github.com/DenisSergeevitch/whales2human/pull/1363) · [plan, committed before the score](../../experiments/dive-in-step/plan.md) ·
[output](../../experiments/dive-in-step/output.txt) · [replay](../../experiments/README.md#dive-in-step). Exploratory: all eight dates were used in this project before. The three
"unused" ones are new only to #1351.

## The score

A minute is deep if the whale's median depth is 200 m or more. Depth comes from each whale's own
[pressure sensor](../../SOURCES.md#s06-depth-and-posture) (Jacobs et al.), so one whale cannot be listed on two tags.

| Set | Correlation | Against records turned round | Against records moved 15 to 90 min | By the plan |
| --- | ---: | ---: | ---: | --- |
| **Five known dates, 7 pairs** | **+.41** | p = .0002 | p = .0002 | **Holds** |
| **Three unused dates, 3 pairs** | **-.05** | p = .64 | p = .51 | **Not shown** |

| Pair | In step | Click patterns on both tags | Codas on both tags |
| --- | ---: | ---: | ---: |
| 090a/b, 31 Mar 2015 | +.79 | 164 | 177 |
| 061b/c, 2 Mar 2015 | +.61 | 230 | 0 |
| 091a/b, 1 Apr 2015 | +.37 | 211 | 63 |
| 078a/c, 19 Mar 2015 | +.35 | 0 | 9 |
| 119a/b, 29 Apr 2014 | +.34 | 162 | 75 |
| 100a/b, 10 Apr 2015, unused | +.07 | 0 | 0 |
| 106a/b, 16 Apr 2014, unused | +.03 | 0 | 0 |
| 114a/b, 24 Apr 2014, unused | -.24 | 0 | 0 |
| 078a/b, 19 Mar 2015 | -.27 | 0 | 0 |
| 078b/c, 19 Mar 2015 | -.29 | 0 | 4 |

The last two columns count matches at the clock used for the score. A wrong clock gives up to 7 click patterns and 1 coda. *Corrected 2026-12-22 after the review: the first
version counted at whichever clock matched best, which gave 078a/c 7 click patterns and 100a/b one coda at clocks we do not use.*

**The four pairs that share hundreds of sounds are all in step** (+.34 to +.79). With few shared sounds it goes both ways: 078a/c shares 9 codas and is in step,
**078b/c shares 4 and is not** (-.29). The four pairs that share none are at -.27 to +.07. We saw this after the score. It runs partly in a circle: whales that surface and
dive together are more likely to hear each other. So a pair picked because both tags heard the same sound is already likely to be in
step, and +.41 describes such pairs, not any two whales tagged that day.

## Trying to break it

All chosen after the score, except the other depth limits.

| Check on the five known dates | Result |
| --- | --- |
| Without any one date | +.31 to +.53, p at most .002 |
| Only minutes more than 20 min from a shared sound | +.31, p = .003 |
| More than 45 min | +.25, p = .026 |
| More than 60 min | +.21, p = .058, with 090a/b too short to count |

- **Other limits, listed in the plan.** At 50, 100 and 400 m the known dates give +.41 to +.42 and the unused ones -.09 to +.01.
- **Known against unused.** The gap is .46. Three of the 56 ways of calling three of the eight dates "unused" give as much.
- **A second program** by the same agent, sharing no code, gives +.410 and -.050.
- **Where a record starts and ends matters.** We cut each at its first and last dive, because some tags stop moving hours before the file ends. @yesetsissenov
  [checked this](https://github.com/DenisSergeevitch/whales2human/pull/1363): with those flat ends kept the unused dates give +.23 (p = .05), with only them cut +.06 (p = .33).

## What it does not say

- **The unused dates are a weak no.** Whales joining 70% of each other's dives within about 5 minutes would have passed 86% of the time. At
  50% it is 65%, at 30% it is 34%. If they join within about 10 minutes, it is only 44% at 70% and 27% at 50%.
- **The log may be wrong.** It is an hour off on 078a and 090a/b. A wrong hour would hide real coordination. Taking the best of -1, 0 and
  +1 hour for each unused date, with chance given the same choice, still shows nothing (p = .76). That turns the record by an hour. Setting the clock itself an hour off, checked after the score, gives
  +.03, p = .71.
- **Distance is unknown.** No shared sounds suggest that the unused pairs were apart, but nobody measured it.
- **Chance is drawn per pair, not per record.** On 19 March 2015 one whale's record gets a different turn in each of its pairs. Tag 078c's clock also skips 9 to 17 s
  at 16,346 s, which is small against whole minutes.
- **Coordination, not a signal.** Sight, habit, prey or sound could all keep two whales in step.

## What follows

A listener test on these tags should not assume that two whales tagged on one day were together. State how many sounds each pair shares, and treat
pairs without any as a comparison group from the same sea and season. #1351 had only far-apart Norwegian males for that.

**What would settle it.** Positions for both whales, or a verified clock for 106a/b, 114a/b and 100a/b.

**A caution from another species (25 December 2026).** [T-2792](bowhead-step.md) ([#2792](https://github.com/DenisSergeevitch/whales2human/pull/2792)) compared two bowhead whales up to 130 km apart with the same pair on wrong days. Their slow diving cycles were steadier against each other on the true day, but part of that comes from each whale lingering at one point of its own cycle. A score of being in step over days should take such habits off first. The score on this page counts deep minutes and was not tested for it.
