# Plan: does a goose's answer tell whether that goose goes along?

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · 24 December 2026 · written before any answer was set against any flight of the birds that are scored

## Question

A greylag goose starts to call and shake its head: it wants to fly. Other geese answer. Some of them then take off with it, some stay. **Does the answer of one named goose tell what that same goose does next?**

This is the project's central question in a species where every animal is known by name and the act is plain to see. For sperm whales we rarely know either. The result is a yardstick. It says nothing about whales by itself.

Two calls are noted for every attempt. The preprint names them *Locomotion* and *Pre-flight*, the table *recruitment* and *departure*:

- **common call**: a cackle of middle range, "I want to move";
- **loud call**: a single louder note, given by some birds shortly before take-off.

## Closest results

- **Mostafa, Briefer, McElligott and Adreani 2026**, [preprint](https://doi.org/10.64898/2026.10.26.761644), read in full: the more birds call, the likelier an attempt succeeds (483 of 587) and the bigger the flock. It counts flocks. It does not ask whether the bird that answered is the bird that flew. All field work, videos and names are theirs.
- [T-2406](../../theories/current/meerkat-control.md) and [T-2629](../../theories/failed/voice-or-mover.md) asked meerkats a like question by position tags. [T-2544](../../theories/failed/companion-gain.md) gave the measure used here, "squared error taken off", for sperm whales. No page here uses birds that leave with names on both sides.

## Rivals, and what separates them

| Rival | What it predicts | Check |
| --- | --- | --- |
| Mates and families answer and fly together whatever is said | A link only among companions | Companions of the starter are left out of both tests |
| A loud flock is a flock about to leave, and takes silent birds too | No difference between birds at the same departure | Test B compares birds only within one departure; test A holds the number of other callers equal |
| Some birds call much and fly much | The bird's habit on other dates does as well as today's answer | Habit held equal, and habit put in place of the answer |
| Near birds hear, are heard, and follow more | Silent birds are simply far away | Test A uses only the *nearest* bird, noted at the first signal before anyone answered. Test B uses only birds whose softer call was heard, so a louder one would have been heard too |
| An answer says "soon", not "now" | Birds that called and stayed leave at the next departure | Counted, no vote |

**Cannot be separated with this table.** Calls have no times. All were given between the first signal and the first take-off, so an answer given after the start cannot enter. But a bird that has made up its mind may call *because* it is about to go. A yes means "the answer foretells", not "the answer moves" anyone. What a bird did in the seconds before it called is not in the table, so the planned mirror "before the first call" cannot be run. The people who noted calls from video knew who flew.

## Data

[Zenodo 17691992](https://doi.org/10.5281/zenodo.17691992), version 6 of 23 November 2025, CC BY-ND 4.0. Only counts are published here, no part of the table. `Flight_masterfile.csv`, 193,677 bytes, SHA-256 `b8349ffca7a9d29035c5d25e17f15128b11db4ed01769d3cb9e491220e0ba300`. 651 attempts, 30 dates from September to November 2021, Grünau, Austria.

## Rules

1. **Names.** Lower case, 66 misspellings mapped by hand (`SPELL` in the program), lists cut at commas, semicolons, slashes, "&", "and" and " - ". Entries such as "Dorothea clan" or "kids" name nobody and are dropped, and a list of fliers with one counts as incomplete.
2. **Departures that count.** The starter is named, both call lists are filled in, the attempt succeeded, and **all fliers are named**: the noted flock size is not above the number of names.
3. **Companion.** Bird and starter are companions if (a) the table once names them mate, trio, parent, offspring, family or sibling; or (b) on *another* date they were in a flock noted as just "1 pair" or "family"; or (c) both have such a link to the same third bird; or (d) on other dates they were in the same flock in at least half of the flocks that held either, with three or more flocks. Companions are left out.
4. **Test A, answered or silent.** Records: the nearest neighbour or neighbours of a starter that flew. Answer: named in either call list. Outcome: named among the fliers. Held equal, by straight-line fit: log(1 + other callers), and how often the two flew together on other dates (0 if fewer than three flocks).
5. **Test B, loud or common call.** Records: every bird in the common-call list, whether or not the starter itself flew. Answer: also in the loud-call list. Held equal: the departure itself, so only birds at one and the same departure are compared, and the same tie to the starter.
6. **Difference.** After taking out what is held equal, the extra share that flew among birds with the answer, in points of 100. **p**: the sum of each *date* gets a random sign 4,000 times, two-sided. **Range**: dates drawn again 4,000 times.
7. **Score that stands beside the whales.** Squared error taken off: each date forecast from the other dates by a straight line on other callers and tie, with and without the answer.

## Decision, for each test

| Verdict | Rule |
| --- | --- |
| **Yes** | Difference above 0, p < .025 (two tests share .05) and error taken off above 0 |
| **No** | Not yes, and the upper end of the 95% range is below 15 points |
| **Undecided** | Anything else |

A yes that falls to p ≥ .05 when the bird's habit on other dates is held equal is reported as *habit not excluded*. If A and B differ, both are reported and neither stands for the other.

Rows without a vote, all to be reported: habit held equal; habit in place of the answer; unnamed fliers allowed (not named = stayed); only one neighbour named (A); starter not "Alone" (A); the same bird with and without the loud call (B); birds that stayed, gone at the next departure or not (B); each date and each bird left out; how many dates it takes to see the difference; and C, all neighbours in all attempts with companions and failures, which mixes in the rivals above.

## Counts, seen before the plan

Of 651 attempts: 50 have no named starter, 107 ended with nobody flying, 20 name no fliers, 178 name only some. **296 are complete**; the starter flew in 275.

| | Records | With the answer | Flew, all together | Departures | Dates | Birds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | **60** | 28 | 27 | 52 | 21 | 43 |
| B | **598** | 93 | 280 | 201 | 30 | 124 |
| B, departures with both kinds of call *and* both outcomes | 118 | | | 22 | 13 | |

So the condition of the claim is rare. Most nearest neighbours are companions. Beside a starter that flew, with all fliers named, 248 of 256 companions flew with it whatever they said: too few stayed to ask them anything.

**What else was seen.** Of 1,318 fliers that were neither starter nor neighbour, 873 are in the common list, 242 in the loud list and 346 (26%) in neither. This was looked at to learn whether the lists of callers were simply copied from the fliers. They were not. (The preprint says the common call "was emitted by all the identified flying individuals". Its table does not name them all as callers.) It is half of an answer for test B's birds: we know how many fliers called, not how many callers stayed, and nothing about loud against common. The scout's note guessed 12 to 15 points. No answer of a nearest neighbour, and no loud against common call, was set against its flight.

## Can the rule work? Made-up flights on the real lists

Who was there and who called is real. Flights are drawn anew, 400 times a row. In B each departure keeps its number of fliers and families go together. [Output](trial.txt).

| Made-up flock | A: yes | A: no | B: yes | B: no |
| --- | ---: | ---: | ---: | ---: |
| No link | 2% | 22% | 2% | 68% |
| No link, birds and days differ | 2% | 22% | 0% | 73% |
| No link, birds follow the number of other callers | 2% | 24% | 1% | 70% |
| **Artefact:** birds that call much fly much | 1% | 18% | 5% (0% with habit held equal) | 23% |
| **Artefact:** one answer in five of birds that stayed went unnoted | 6% | 6% | 4% | 42% |
| **Artefact:** two in five went unnoted | **25%** | 1% | **15%** | 18% |
| Link of 22 points in A, 10 in B | 18% | 0% | 22% | 14% |
| 33 and 14 points | 47% | 1% | 47% | 3% |
| 42 and 17 points | 68% | 0% | 72% | 0% |
| 59 and 22 points | 96% | 0% | 96% | 0% |

- False alarms stay at or below 2% a test, except for the planted artefacts.
- **Test A is small.** It will find only a strong link, near 45 points or more. An *undecided* there is likely and says little.
- Neither test can tell a real link from calls that were noted less often for birds that stayed. If 40% were missed, a false yes comes in one of four (A) or seven (B).

## Replay

```sh
python3 -I goose.py Flight_masterfile.csv count
python3 -I goose.py Flight_masterfile.csv trial 400
python3 -I goose.py Flight_masterfile.csv score
```

Needs numpy. No random choice enters the counts.

**Note, 24 December 2026, after the score.** "Only counts are published here" above is not exact. The later check, [check.txt](check.txt), part 2a, also shows five single records, three of them with the quoted note. [S2755G](../../SOURCES.md#s2755g-greylag-geese-calling-to-fly) lists them. Seen by @DenisSergeevitch in review. No rule and no number changes.
