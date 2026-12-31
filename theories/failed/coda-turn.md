# T-1931 · Companions were not shown to change course together more after codas

**Not shown.** Companions off Dominica [change course together within the same ten minutes](../current/course-minutes.md). After codas we saw no more of it than without: agreement +0.24 and +0.25.
**The difference went the other way** (-0.065, p = .89, limit .02; 104 of 444 moments came after codas).
**The test could have seen a strong role.** Common changes three times as large after codas would have been found in 91% of tries, twice as large in 41%. In plain turns: a common lasting turn of 60 degrees after each bout of codas would have been found in 58% of tries, 90 degrees in 85%, **30 degrees in 3%**.

*Corrected 2026-12-24.* Some depth records of S06 run on after the tag had come off the whale and floated up ([#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953) by @boris-timofeenko), and some hold sensor faults ([#1927](https://github.com/DenisSergeevitch/whales2human/pull/1927) by @sergey-nechaev). We ran the programs again with the records cut there and the faults mended, by [cut/sitecustomize.py](../../experiments/two-companions/cut/sitecustomize.py) ([output](../../experiments/two-companions/corrected-records.txt)). Still not shown: -.056 against +.004, p = .85 (404 moments, 99 after codas). As first published p = .89.

@Danikanik · [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, public before the score](../../experiments/coda-turn/plan.md) · [output](../../experiments/coda-turn/output.txt) · [replay](../../experiments/README.md#coda-turn)

## The test

Body direction of nine tagged whales on four dates of 2015, six pairs ([S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al. 2024, CC BY 4.0). Codas of the same dates from the table of Assayag et al. ([S19A](../../SOURCES.md#s19a-retagged-deployment), link only). The common part is what both courses of the next ten minutes share and neither whale's own last half hour foretells. Its mean without codas is +0.093. Chance: the coda list of each date moved round its own time.

| Coda listed | Common part, with less without | p | Moments after codas |
| --- | ---: | ---: | ---: |
| **In the ten minutes before (decides)** | **-0.065** | **.89** | 104 of 444 |
| In the 5 minutes before | -0.041 | .74 | 66 |
| In the 20 minutes before | -0.029 | .72 | 152 |
| In the same ten minutes as the turn | -0.063 | .90 | 102 |
| In the ten minutes after the turn | -0.003 | .54 | 101 |
| Before, both whales deeper than 200 m | -0.001 | .48 | 26 of 195 |
| Before, one of them higher | -0.085 | .87 | 78 of 249 |

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev ([#4587](https://github.com/DenisSergeevitch/whales2human/pull/4587)):* with the [drifting posture put right](../../experiments/posture-audit/second-round.md) the common part with both whales deeper than 200 m is +0.042, not -0.001. The result stays: not shown, *p* = .76 in the row that decides.

Leaving out any one date changes nothing (-0.053 to -0.081). The turns are not larger after codas either, whatever their direction (p = .78).

A second program shares no code and uses no forecast. It compares the change of course of both whales from one ten minutes to the next: +0.03 after codas less without, p = .40.

The turns in degrees were planted in the real headings after an internal review ([review.py](../../experiments/coda-turn/review.py), 60 tries each). The planned power added a constant to the score. With .2 added after the real codas the test says yes (p = .010), with .1 it does not (p = .25).

## What this means for the question of the project

- Whales that swim together turn together **without a coda in most cases**: 340 of the 444 moments had none in the ten minutes before, and the agreement there is much the same.
- Small turns after codas stay open. What keeps the two on one course has to be looked for in the clicks of the hunt, in sight or touch, or in what both perceive of the prey.
- The earlier negative tests asked about single codas and the turning of one listener ([T-369](rare-turn.md)). This one asks about what both do.

## Limits

- Six pairs, four dates, all used before in this project.
- One tag near the surface hears codas badly, and codas of far whales are listed too. A coda that only one of the two heard is counted like one that both heard.
- Ten minutes is long. An answer of seconds would be diluted.
- The plan says ten tags. Nine enter the six pairs.
- Both programs were written by the same agent.
