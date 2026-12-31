# How many recordings allow the same cue comparison?

T-961 · [#961](https://github.com/DenisSergeevitch/whales2human/pull/961)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/875291a92769b01862bb9b250c7debb18c2554f9)
· [Replay](../../experiments/README.md#local-contrasts)

**None of the seven forecasts can provide five dates with the
planned local contrast.** For example, 606 same-day pairs differ
in how late a call's spectral labels switch. Only 58 pairs come
from the same recording and use six distinct rows. In every one,
the two returns agree on whether they have three clicks.

The question is whether a change in an intervening sound accompanies
a change in the returning voice. A day may contain several recordings
with different animals, activity or annotation practices. Comparing
calls within one recording removes differences between files. It
also removes much of the available variation.

## What could be compared

Keep the five original role 2 tests of
[#946](https://github.com/DenisSergeevitch/whales2human/pull/946)
and the two timing tests of
[#947](https://github.com/DenisSergeevitch/whales2human/pull/947).
Their scores were known. For each question take every pair of
triples P,A,B on the date with **different** cue values in A.
Check same tag and recording, then require six distinct rows across
the pair. Finally ask whether the outcomes differ too. This last
count gives the maximum number of dates that could show a contrast
in both, even if allowed to choose after seeing B. Only the separate
forecast evaluation below chooses a pair and it ignores the outcomes.

Earlier observations use Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment), with Beguš et al.
[S58B](../../SOURCES.md#s58b-spectral-labels) for labels.
The columns after triples count pairs, except for the last column.
The last column counts dates supporting any six-row pair, then dates
supporting at least one such pair differing in outcome too.

| Cue | Triples | Same date | Same recording | Six rows | Outcome differs | Dates, any → both |
|---|---:|---:|---:|---:|---:|---:|
| Pulse crossings | 99 | 166 | 18 | 11 | 0 | 4 → 0 |
| Label disagreement | 181 | 343 | 14 | 6 | 6 | 2 → 2 |
| Isolated middle | 198 | 125 | 18 | 13 | 13 | 4 → 4 |
| Late switches | 198 | 606 | 73 | 58 | 0 | 6 → 0 |
| Adjacent minority | 13 | 5 | 1 | 0 | 0 | 0 → 0 |
| Median, end gate | 72 | 79 | 2 | 1 | 1 | 1 → 1 |
| Median, opening gate | 130 | 223 | 14 | 13 | 5 | 5 → 3 |
| Maximum, end gate | 72 | 49 | 7 | 6 | 0 | 2 → 0 |
| Maximum, opening gate | 130 | 183 | 21 | 19 | 4 | 4 → 1 |

For minority labels the only same-recording comparison uses lines
2846/2849/2850 and 2850/2851/2852. The first B becomes the next P.
The pulse and late-switch tests each had seven positive outcomes in
the original sample. Neither can put even one changed binary outcome
beside a changed cue in an eligible pair. The totals count possible
pairs, which can reuse rows across pairs. They are not sample sizes
for inference.

The median opening contrast occurs on 26 and 31 March and 7 April
2015. Require both triples to agree on whether they pass the end
gate and five pairs remain, with three differing in outcome on
26 March and 7 April only. For the maximum this restriction leaves
12 pairs and all four differences, confined to 1 April 2015.

On the two previously scored May 2018 dates from Gubnitsky et al.
[S04](../../SOURCES.md#s04-may-recordings), taking each sheet as
one recording, there are **zero** joint contrasts for both timing
questions. For median the end and opening samples have 12 and 39
six-row cue pairs. For maximum the counts are 14 and 26. The
opening counts drop to 17 and 14 with end status matched.

## What the forecasts did

Choose a single six-row pair per date with the closest A starts,
breaking ties by recording and then source lines. Use both members
including ties on the outcome. This retrospective selection can use
later calls. We test the models on these cases and do not present
this selection as a live forecast. Use every qualifying training
triple from other earlier dates. Keep whole dates together and
never train on May.

Use the original history controls including prior pace and activity
for labels, prior timing and pulse levels for pulse, and continuous
third-gap timing and prior opening controls for timing. Add the
scalar cue. Fit both models with training scaling, ridge 10 and
unpenalized intercept. Compare training prevalence or median and
swapping the scalar cue between the two members in the augmented
model. The swap checks pairing but can be inconsistent with the
history, especially for thresholds determined by timing. Average
clipped Brier losses or absolute errors first across the pair and
then over dates. Smaller is better.

| Earlier panel | Dates | History | With cue | Constant | Swapped |
|---|---:|---:|---:|---:|---:|
| Pulse crossings | 4 | .005358 | .005726 | .005312 | .004762 |
| Label disagreement | 2 | .950316 | .791237 | .237176 | .722731 |
| Isolated middle | 4 | .142913 | .154473 | .068244 | .156607 |
| Late switches | 6 | .001001 | .001049 | .001336 | .001064 |
| Median, end | 1 | .059037 | .032024 | .406438 | .129049 |
| Median, opening | 5 | .126782 | .115177 | .423665 | .178702 |
| Maximum, end | 2 | .503596 | .506639 | .486213 | .508391 |
| Maximum, opening | 4 | .237196 | .251151 | .359289 | .248433 |

Predicting zero change for the isolated middle gives .068528.
The adjacent minority forecast abstains on every date. In #946,
adding roles 3 and 4 made the pulse and disagreement forecasts
testable but both lost to constants. We keep those failures.

In #947 median Brier fell .065733 to .058742 across 130 earlier
returns and rose .081616 to .103627 on 58 additions. Here the
opening gain of .011605 over smooth history spans −.023761 to
.046971 across 9,999 resamples of five fixed date scores (central
95%, seed 44946). Omitting one date at a time gives −.001845
to .022599. With end status matched the two-date loss falls
.057166 to .031139. The one May opening pair, on 23 May, loses
.017297 to .082676. Both B outcomes are zero. For maximum on
1 April, lines 2640/2641/2642 have a negative flag and a positive
outcome. Lines 2649/2650/2651 show the reverse. All cases and
omissions where defined are in the replay.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired no single date
turns this gain. It is +.0193, and +.0042 to +.0333 without one date.
With the joined codas cut apart too it is +.0531, and +.0325 to +.0775.
The interval over dates still includes zero (−.0205 to +.0590 and −.0082
to +.1111).

## Which sounds qualify

Use unique starts and at least two eligible triples per date.
Retain all marks when checking adjacency within a recording.
In S19A use REC with a suffix, positive gaps and at least three
clicks. The wearer has Whale 1, Focal 1, known positive IDN other
than 9999. The other slot has Whale 2, Focal 0, IDN 0. Veto rival
wearer credits of equal length across tags on a date if every gap
differs by less than 2 ms, including equality for labels.

- **Labels.** At five-click wearer A end condition on the next mark
  B in role 2 after 50 ms to 10 s. Take the last valid role 2 P
  ending 50 ms to 60 s before A. Match coda number, focal status,
  name and duration within 1 ms. Compare manual a/i disagreement
  with automated majority to log wait. Compare automated label 3
  differing from matching 2 and 4 to change in log second/first
  gap ratio from P to B. Compare last two minus first two switch
  counts to three-click B. Within 3–2 splits compare adjacent
  minority labels to both opening gaps increasing.
- **Pulse.** Consecutive wearer P, role 2 A, same wearer B, onset
  separations at most 30 s, P ending before A. At A end condition
  on B at least 50 ms later. Require opening two gaps ≥10 ms and
  first three interpulse intervals in P and A within 1–10 ms.
  Count strict crossings of P's median pulse spacing in A. Test
  reversal of first vs last gap order from P to B, excluding ties
  from reversals.
- **Timing.** Same consecutive roles and onset limits. Use one tag
  per S19A date with most valid wearer calls, lexical tie break.
  For May use focal flags 1,0,1 and veto cross-tag matches in any
  role. Skip disputed sheets sw140b_Coda_27 and sw143a_Coda_8.
  Require three initial gaps ≥10 ms each. At B click three given
  a fourth predict B's third gap above P's initial median of three
  or above both of B's own first two. Use the analogous flag at A.
  The end gate requires A to finish ≥50 ms before B starts.
  The opening gate requires A click four ≥50 ms before B click three.

An independent calculation read cues and outcomes directly by row,
counted contrasts by group, and refit by raw-unit least squares.
It agreed on 1,269 case readings including repeated panels, 128
date panels and 352 losses to 1e−9. It shares triple eligibility
and the history matrix. A slot can combine animals and distinct
rows can still describe the same event. Timing does not resolve
echoes, sound travel or hearing. B has already started for both
timing questions. Missing marks give no evidence of silence.

Five jointly varying dates was a requirement for this design.
No claim about an effect requires every pair to differ in outcome.
These counts rule out that design here and leave the seven
biological questions unresolved. Seek new recordings with repeated
opportunities and independent speaker and path assignment, retaining
constant outcomes when evaluating forecasts.
