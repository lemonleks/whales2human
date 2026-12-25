# Reply or silence · Does a predictable ending bring the tag wearer in?

25 December 2026 · @danissimov with Claude Fable 5.2 (Claude Code) · exploratory, every date used before · written and committed before any outcome of this question was computed

## Question

When another whale's call ends about when its opening suggested, does the tag wearer start a call in the next five seconds more often than after a call that ended unexpectedly early or late?

In human conversation a listener comes in on time because the end of the turn can be foreseen. [T03 · anticipated ending](../../theories/failed/anticipated-ending.md) showed that the first two gaps of a sperm whale call forecast its length. Among wearer starts that did follow, that forecast did not say **when**. It left open whether the wearer starts **at all**. This plan tests that.

## What is already known, and what differs here

- [T-240](../../theories/failed/final-slowdown.md) and the series after it (T-254, T-258, T-259, T-262, T-263, T-265) asked whether a property of a call draws a start by any other voice within 2 s on the S01 table. All failed. Their cues were properties of the call itself: its last gap, tempo, rarity, regularity, first gap. None used how far the call departed from a forecast of its own ending.
- [T-124](../../theories/current/reply-gap.md) found that a wearer's starts 0.25 to 2 s after another voice's call are about half as common as chance.
- [T-1487](../../theories/current/deaf-surface.md) showed that a missing mark is not silence, most of all near the surface.
- [T-1661](../../theories/failed/closing-word.md) asked whether a type of call silences the wearer for a minute.

Three things differ. The cue is the **surprise of the ending**, measured against a forecast from other dates. The one who may answer is the **wearer only**, whose own calls a tag records best. And the test says in advance what size of effect it could find.

## Data

[S19A](../../SOURCES.md#s19a-retagged-deployment), the retagged table of Assayag, Gero, Paradise and Diamant (2026), recorded by the Dominica Sperm Whale Project. SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Reader, date groups, known repeat wearers and release times are those of [coda-boundary/score.py](../coda-boundary/score.py). One tag per date: development `106a 114b 119a 061b 078a 085a 090a`, later `091a 097a 100b 103a 115b 133a 134a`. **B** is the tag wearer (role 1). **A** is any other role. Times are in whole microseconds.

## Cases

One case for each call A that passes all of these, in this order:

1. A is by a role other than the wearer. All its declared gaps are present, it has at least three gaps, and every gap is from 15 to 600 ms.
2. No other call in the recording starts within 2 ms of A's start.
3. No wearer call overlaps A: none starts at or before A's last click while ending at or after A's first.
4. The wearer started a call in the 60 s before A's first click, in the same recording. This asks that the wearer was calling and being annotated.
5. A's last click plus 5 s is not later than the last annotated start in the recording.
6. On a tag with a listed release time, A's last click plus 5 s is before that time less 30 s.
7. None of the wearer calls used in rule 4, and none starting in the 5 s after A's last click, has disputed credit (the same gaps credited to the wearer on two tags of the date, within 2 ms).

Several cases may share one wearer start. Cases are not treated as independent: every average is first taken inside a date.

**Counts made before this plan, without any outcome:** 426 development and 69 later cases. By date: 13, 5, 24, 277, 36, 37, 34 and 9, 17, 13, 15, 6, 5, 4. Rule 3 removes 570 calls and rule 4 removes 637. In 46 cases another non-wearer call is still in progress at A's last click.

## Outcome and decision time

The forecast is made at A's last click. **y = 1 if any wearer call starts later than A's last click and not later than 5 s after it.** Otherwise 0. A zero means no annotated start. It does not prove silence.

## Cue

For each call the **expected length** is the mean natural log of total duration of the 32 nearest reference calls. Reference calls are all non-wearer calls passing rule 1 on the reference dates. Distance is the squared difference in the logs of the first gap plus that of the second gap, rounded to 12 decimals, ties by source line. If fewer than 32 exist, all are used.

**Ending surprise** = absolute value of (log of A's duration − expected length). This is the primary cue. The **signed** difference is the second cue, scored by the same rule and reported beside it. It cannot rescue the first.

Reference dates never include the date being scored or another date of its wearer. For a training case, they also exclude that case's own date and wearer. So no call helps to set its own expectation, and the scored date helps to set nobody's.

## Forecasts

- **Baseline**, all known at A's last click: log of (1 + seconds since the wearer's latest start); number of wearer starts in the previous 30 s; number of non-wearer starts in the previous 30 s, A excluded; log of A's duration; log of A's first gap; log of A's second gap; log of A's number of clicks; 1 if another non-wearer call is in progress.
- **Full** adds the cue. Since the baseline already holds the length and the opening, a gain can only come from the departure from expectation.
- Both use the ridge of `coda-boundary/score.py`: training-population scaling, penalty 10, intercept not penalised, output clipped as there.
- **Split.** Each development date is scored by a fit on the other development dates, less any date of the same wearer. Later dates are scored by a fit on the development dates, less any date of the same wearer.
- **Loss.** Squared error of the forecast probability. Gain = 100 × (1 − full loss / baseline loss).

## Averages and support

- **Primary average:** mean over dates with at least 10 cases, each date weighted equally. Also shown: all dates equally, and each case equally.
- **A panel is supported** with at least 60 cases, at least 3 dates of 10 or more, and at least 10 cases with each outcome.
- **Slope:** the coefficient of the cue in a fit on all development cases.
- **Shift control:** inside each recording, give each case the cue of every other case in turn and average the loss. Recordings where all cues are equal are left out.

## Decision, fixed now

- **Pass:** primary gain of at least 2% on both panels, both supported, more than half of the primary dates positive in each, a **negative** development slope (more surprise, fewer starts), and a lower loss than the shift control on both.
- **Fail:** a primary gain of zero or less on a supported panel, or a development slope of zero or more with development supported.
- **Inconclusive:** anything else.

## How much the test can see

Before scoring, the program invents outcomes on the real cases and runs the rule. Every case gets chance 0.30 of a start, plus half the planted difference if its surprise is below the median of its date and minus half if above. Planted differences 0, 0.05, 0.10 and 0.20, 200 tries each, fixed seed 20261225. Reported: how often the pass conditions and the fail conditions are met on development, and on both panels. These runs use no real outcome. They will be committed before the score.

## Side views, no effect on the verdict

- Horizons (0.25, 2] s and (2, 5] s.
- Cases with no other voice in progress at A's last click.
- Without `sw061b`, which holds 277 of the 426 development cases.
- Rule 4 widened to 300 s.

## Second count

`check.py` will not import the scorer or `coda-boundary`. It will rebuild the cases from decimal times, recompute the cue, and compare every case with the scorer's private case file. It then counts wearer starts after the more and the less surprising half of each date and gives a two-sided permutation p inside dates.

## Limits known now

- All 14 dates were used before, also for wearer start times. Nothing here can confirm.
- `sw061b` dominates development. The later panel has 69 cases and no date above 17.
- Roles are the source authors' labels. No A call has a verified caller. We do not know that B heard A.
- The expected length uses A's complete annotated duration, so the cue exists only at A's last click.

## Amendment A · added before any real outcome was computed

The planted runs above were made first ([output](results/power.txt)). They use invented outcomes only. They show that the rule as first frozen cannot see what it is meant to see:

| Planted difference in the chance of a start | First rule passes | First rule fails |
| ---: | ---: | ---: |
| none | 0 of 200 | 182 of 200 |
| 0.10 | 2 of 200 | 152 of 200 |
| 0.20 | 11 of 200 | 112 of 200 |

A fail would be the usual outcome whatever the whales do. A first replacement that kept equal weight for each date did no better (44 passes of 200 at 0.20), because `sw061b` holds 277 of the 426 development cases and five small dates carried five sixths of the weight. The verdict is therefore moved, **before scoring**, to this statistic. The first rule is still computed and printed in full.

- Inside each date, replace the cue by its rank from 0 to 1, ties sharing the mean rank.
- **Link** = mean over all cases of (outcome − baseline forecast, centred inside its date) × (rank − ½). The baseline forecast is the held-out one defined above. Each case counts once, so a date counts by its size.
- Permute the ranks inside each date, 9,999 times for the score, seed 20261225. The one-sided p is the share of permutations with a link at or below the real one. The prediction is a **negative** link.
- **Fail:** development p above .05.
- **Pass:** development p of .05 or less, a negative development link without `sw061b`, and a negative link on the later dates.
- **Inconclusive:** development p of .05 or less, but one of the two signs is not negative.

| Planted difference | Pass | Fail | Inconclusive |
| ---: | ---: | ---: | ---: |
| none | 6 of 200 | 189 | 5 |
| 0.05 | 38 | 147 | 15 |
| 0.10 | 89 | 81 | 30 |
| 0.20 | 183 | 4 | 13 |

**A fail will therefore speak against a difference of 0.20 in the chance of a start between the more and the less surprising half. It will say little about 0.10 and nothing about 0.05.** With no effect the development p falls under .05 in 11 of 200 tries.

What this costs: the verdict now leans on `sw061b`. The sign without that date is part of the pass rule and both weightings are reported.

**Corrections to the text above, also before scoring.** Another non-wearer call is in progress at A's last click in 44 cases, not 46. The programs are `reply.py` (scorer) and `check.py`; the second count compares cases, outcomes and cues with the scorer and gives an unadjusted contrast inside dates, not the link.
