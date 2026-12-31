# T-358 · Does a Caribbean dialect predict the next change in depth?

**The opening distinguished two repertoires, but adding it made the
movement forecast slightly worse.** On seven recording days, mean
absolute error rose from **0.6371 to 0.6407 m**. On one other day
the model increased all 27 estimates of how far the wearer would
move vertically. Only ten improved.

@Waland2 with OpenAI Codex · [PR #358](https://github.com/DenisSergeevitch/whales2human/pull/358)
· [First plan](https://github.com/Waland2/whales2human/blob/aa47503931198f002c6a72f86824d11be31802cd/experiments/clan-depth-plan.md)
· [Decision log](../../experiments/clan-depth-plan.md)
· [Replay and all misses](../../experiments/README.md#t-358-caribbean-dialect-and-depth)

## Why use two clans in the same waters?

A difference between oceans could reflect the recording sites.
[Gero and colleagues](../../SOURCES.md#s358g-unit-labels) described
two vocal clans off Dominica. I asked whether an opening more typical
of the common EC1 repertoire predicts a **smaller absolute change in
another whale's depth**. Staying at a similar depth might help keep
a group together. A simpler explanation is that both whales are
already in the same phase of a dive.

I used [Vachon and colleagues’ catalogue](../../SOURCES.md#s28v-caribbean-repertoires)
to compare the first four gaps with 2005–12 examples in nine EC1
social units and two EC2 units. I averaged similarity within each
unit, then across units. The [fixed score](../../experiments/clan-depth-plan.md#one-feature-fixed-outside-the-movement-data)
is positive for greater resemblance to EC1. Near zero can mean an
opening is unlike both. No completed coda type is needed.

- Of 18,063 catalogue rows, 5,284 met the year and unit rules.
  Requiring four usable gaps left 4,057 reference and 601 later
  openings. Holding out each unit **and all its dates**, each of
  nine EC1 units averaged positive and both EC2 units negative.
  Equal-unit means were +2.90 and −3.72.
- In 2019–20, the eligible unit labels A, J, N averaged +2.72 and
  K averaged −3.91. These are historical label comparisons. Clan
  groupings themselves use repertoires. A single call cannot
  establish membership.

## Predicting the tag wearer's movement

At the fifth arrival attributed to another voice, forecast the magnitude
of the depth difference ten seconds ahead. Returning to the original
depth scores zero even after a large excursion. Both forecasts know
the wearer's prior depth changes, pitch, marked calling activity and
the incoming opening's duration and regularity. One adds the score.
Repeat uses the magnitude of the preceding ten-second change.

Fit ridge regressions on the other development dates, scaling only
on training rows. Fit on all seven for 12 April 2016. Each test date
has equal weight. All these observations have been studied before.
The six [spent dates](../../experiments/README.md#which-recordings-count)
are excluded. Errors in metres, smaller is better.

| Date | Tag | Forecasts | Repeat | History | Add dialect |
| --- | --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 8 | 1.24837 | 1.09857 | 1.10279 |
| 2014-04-24 | 114b | 10 | .54090 | .54791 | .54794 |
| 2014-04-29 | 119b | 13 | .51230 | .35171 | .35407 |
| 2015-03-02 | 061b | 204 | .92057 | .80355 | .82281 |
| 2015-03-19 | 078a | 34 | .50072 | .39441 | .39264 |
| 2015-03-26 | 085a | 86 | .47639 | .43679 | .43668 |
| 2015-03-31 | 090b | 79 | .85996 | .82705 | .82786 |
| **Development** | | **434** | **.72274** | **.63714** | **.64068** |
| **2016-04-12** | **103a** | **27** | **.94871** | **.70638** | **.74165** |

The fitted direction was as expected (−.0223 m per training SD).
The cue improved 199 development predictions, hurt 229 and tied six.
It helped on two of seven dates. Both samples passed the planned
minimum counts. A loss in either retires this forecast. A candidate
needed to save at least .02 m against each rival in both samples.

**A development miss.** On 2 March, [S01](../../SOURCES.md#s01-dominica-dialogues)
row 160 had the lowest score among the seven dates. History predicted
17.072 m for 16.999 m observed. The update pushed it to 17.534 m.
There were no interleaved marks and no prior slowing by the rule below.

**Two examples from one recording.** On [S19A](../../SOURCES.md#s19a-retagged-deployment)
row 3121, the prediction rose from 12.795 to 12.986 m and
[measured displacement](../../SOURCES.md#s06-depth-and-posture)
was 13.218 m. On row 3127 it rose from 14.046 to 14.246 m for
13.180 m observed. The two similar openings pushed the estimate
in the same direction even though history already overshot the second.

## Why the eighth day is a hard test

Only four of 434 development scores were negative, all on 2 March.
**23 of 27 transfer scores fell below the entire training range.**
Twenty-five were negative and two numerically zero. The model was
mostly extrapolating to a different repertoire on a single day.

After scoring I checked the [archive and Figure 1](../../SOURCES.md#s28v-caribbean-repertoires).
For sw103a on 12 April, the catalogue maps SGUnit ZZZ to FVUnit EE,
group 84. EE falls in the EC2 cluster. The catalogue has 135 sw103a
rows against 134 in S19A. Despite different numbering each of the
27 cues has exactly one match by recording, count and first four gaps
within 1 µs each. All 42 eligible openings marked as the wearer's
also scored negative. The tables describe the same encounter. The group label does not
identify the individual making each call.

Truncating the scores to the training range still gave .72481 m.
Making EC2 the local reference by reversing the transfer signs gave
.70587 m, a saving of just .00051 m. Both checks used hindsight.
The reversal would need a new test with a prior clan assignment.

## Could the cue still help?

- Refitting without each development day left losses of .00182–.01199 m
  in development and .00450–.46783 m on transfer. Removing 2 March
  caused the largest loss in each. Removing just the largest recording
  in each sample left losses of .00562 and .04170 m.
- Circular shifts of cue scores within recordings matched or beat the
  actual saving in 728/999 and 365/999 draws (420 and 24 movable cases).
  Scores for 24/54 and 36/54 alternative pairs of units in place of
  K and P did at least as well. These comparisons preserve the inventories
  but can break associations with dive phase. The partitions are correlated.
- With interleaved marks excluded, mean error still rose across the
  282 and 20 remaining forecasts. Removing cases where the last five seconds'
  displacement was already smaller than the preceding five left 227
  and 13 cases with losses of .00146 and .28094 m. Predicting the ten
  seconds **before** onset as a timing check saved −.00061 and +.00027 m.
- After development, holding out all dates with the same recorded
  social unit cost .00246 m. Removing A, J and U from the historical
  reference cost .00407 m in development. Restricting to positive
  scores cost .00296 m. Even choosing a common nonnegative multiplier
  on the forecast adjustment in hindsight, the best was zero in
  each sample. Absolute loss along this line is piecewise linear.
  The scorer checks zero and every positive residual crossing.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired two small losses
turn into small gains. The first check here saves .0011 m on 228 cases
(with the joined codas cut apart too .0019 m on 227). Holding out all
dates of the same social unit, below, saves .0014 m (.0019 m). Without
the 77 changed rows that one costs .0055 m. The page's answer stays.

## Who and what counted

Use [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) local
role >1 with a unique nonfocal [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
match within 1 ms on start and four gaps. Use S19A alone for 103a.
One view per date, ordered by fifth arrival, at least ten seconds
between decisions. [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture)
supplies 10 Hz pressure and pitch. Count file time from sample zero,
using the last sample through arrival and trailing five-sample depth
medians. Apply the [T-37](../current/entry-motion.md) release buffers
where known. These clocks have no independent calibration here.

| Sequential accounting | Seven dates | 103a |
| --- | ---: | ---: |
| Recording excerpts / calls / recoverable clicks | 101 / 2,453 / 13,891 | 14 / 134 / 659 |
| Wearer / other short of five | 860 / 271 | 47 / 38 |
| Candidate prefixes | 1,322 | 49 |
| Credit mismatch / competing click / possible copy | 30 / 133 / 2 | 0 / 1 / 0 |
| History or release limit / missing follow-up | 25 / 0 | 0 / 0 |
| Inside prior decision window / disputed history | 695 / 3 | 21 / 0 |
| Scored / contributing excerpts | 434 / 69 | 27 / 10 |

Reject other arrivals within 2 ms through decision and possible copies
with starts within a second and each gap within 2 ms. The
[two-tag check](../../experiments/clan-depth-plan.md#implementation-decisions-before-movement-scoring)
found 25 possible focal counterparts against zero with a 30 s
clock displacement. On 31 March, 22 of those 25 occurred and error
rose from .86645 to .87123 m. Other voices can pool whales.
Neither annotation agreement nor timing verifies direct paths, echoes,
sound travel to the ear or hearing. Counts measure marked activity.
Unmarked time need not be silent.

**Correction after scoring.** Originally I checked the incoming
source but kept disputed prior wearer counts. The [#19 screen](../current/return-clock.md#two-tag-correction)
found 47 possible double credits involving 90 rows. Exclude S01 rows
2383, 2550 and 2554 because their prior 30 seconds included such a
credit. Keep all other forecast positions fixed and refit. The check
of movement before onset excludes one more disputed history, leaving
433 development cases for that comparison alone. Originally 437 cases
gave .63521 → .63830 m and the same 27 transfer cases gave .70433 →
.73173 m. The table above supersedes both. No decision threshold changed.

Codex wrote a [separate check](../../experiments/clan_depth_check.py) that
reads the spreadsheet XML, rebuilds row selection with decimal times
and estimates the regressions by augmented least squares.
All 461 retained row keys matched. The observations and forecasts
agreed within 10⁻⁸ m. This checks the calculation on reused recordings.

**Next test.** Use new encounters with synchronized tags and independent
source localization across several days per clan. Assign groups before
hearing the target calls. Test whether resemblance to
the wearer's own repertoire predicts a change within the same dive
phase. One transfer day cannot distinguish a dialect effect from
a particular group, tag or dive.

[Log](../../LOG.md#contributions) · [Sources](../../SOURCES.md#use-log)
