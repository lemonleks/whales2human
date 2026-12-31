# The wearer's previous pulse changes beat the intervening cue

T-897 · [#897](https://github.com/DenisSergeevitch/whales2human/pull/897)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

**Retire this forecast.** The largest previous change on the
wearer's own series defined the threshold for a new record. Using
only that threshold to find 15 comparable examples in training gave
Brier loss .175761, against .197007 for the model with the intervening
cue. Lower loss wins. This tests measurements in a catalogue. It
does not establish what a whale heard or did in response.

[Plan before challenge](https://github.com/weals-theater/whales2human/commit/fa7cf3ea0b1d098d88af586c95ef53d86a269dd4)
· [Replay](../../experiments/README.md#fourth-pulse-step)
· [Independent calculation](../../experiments/pulse_slip_check.py).

## What would reach a new maximum?

Use Assayag et al.'s retagged [S19A](../../SOURCES.md#s19a-retagged-deployment)
from the Dominica Sperm Whale Project. Three consecutive starts on
one recorder comprise a credited wearer P, another local role A and
the same wearer B. A measurement is the annotated interval between
pulses *inside* a click, in ms. At B's third mark forecast whether the
absolute change from B3 to B4 will exceed both earlier changes of B.
Require four recorded estimates in [1,10] for each series. Thus we
condition on availability including B4. No B4 value enters a predictor.
A's score is its largest absolute change divided by the sum of
its three absolute changes. If all are zero, use zero.

The [first 13 tests](https://github.com/weals-theater/whales2human/tree/b95639ee199f75376baf665175afb695ee261b8f/experiments/next-signals/texture)
selected this cue on already examined dates. Adding it cut loss
from .170030 to .165690. A half-date shift gave .169696. The plan's
selection link points to the question-only revision. The
[screen implementation](https://github.com/weals-theater/whales2human/blob/85b66c173d22f80e3f580ea12a6ff747d4638bca/experiments/next-signals/both/handoff.py)
uses the earlier [handoff selection](https://github.com/weals-theater/whales2human/blob/97639483678c911d4da0b50276bd02feb87e31c3/experiments/cue-tests/handoff.py).
This link correction leaves the rule unchanged. #887 asked about
spacing between clicks. #853 tested a fifth pulse estimate within
one series. No adjustment for selection has been made.

Choose the tag with most valid known wearer calls per date, first
alphabetically on ties. Keep consecutive rows in one recording with
unique starts and positive gaps, requiring four or more clicks with
each of the first three gaps at least 10 ms. Exclude unknown wearers
and competing wearer claims with equal count and every gap within
the original strict 2 ms limit. P ends before A, A ends at least
50 ms before B, and starts are at most 30 s apart in succession.
Keep dates with ≥2 triples. Of 14 dates, 11 supplied 72 triples
covering 190 distinct rows. There were 14 events. Sixteen final
changes tied the previous maximum and counted as non-events.

## Why a lower error in the screen was insufficient

The original 18 inputs are the first three gaps in P and first
two in B, P and A counts and spans, start lag P to A, wait A end to B,
all on log scales, plus four pulse estimates in P and three in B.
Add both absolute B steps, their maximum, P's largest step, A's
median and total absolute change and the distance between A and P
medians. This strengthened history can capture stable differences
between sources. The final model adds A's ratio alone. Fit ridge
with slope penalty 10 on training-standardized inputs, free intercept
and clipped probabilities. Hold out whole dates. Average squared
error within date, then weight dates equally.

| Panel | Triples / dates / events | With ratio | History | Training rate | 15 nearest | Substitute A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Main | 72 / 11 / 14 | .197007 | .203457 | .177333 | .175761 | .196949 |
| No row reuse | 54 / 11 / 12 | .214632 | .210466 | .182027 | .192236 | .206217 |
| Earlier steps ≤0.5 ms | 55 / 11 / 11 | .199808 | .223694 | .174358 | .186421 | .199366 |
| Other tags | 16 / 3 / 5 | .313749 | .309493 | .297742 | .291111 | .256298 |
| Earlier training only | 42 / 6 / 10 | .218203 | .223602 | .201284 | .220154 | .220307 |

Training rate predicts the training event fraction. Nearest predicts
that fraction among 15 training cases closest on B's previous maximum
step, breaking ties by B row number. For substitution use every other
eligible A on the same tag and date. Recompute all A pulse features,
hold timing and both wearer histories fixed and average losses over
donors. This is a retrospective control. It can use later calls.

The added ratio beat history on 7/11 dates with mean standardized
slope +.05345. Under each omission of one scored date its advantage
over history remained between +.001450 and +.009538. Its disadvantage
to the 15 nearest remained between .003890 and .027987. Its margin
against substitutes ranged from −.002130 to +.003311. Any one main
loss meets the planned retirement rule. The stronger baseline also
scored worse than the original. No model was selected after comparing
these errors.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired this range is
+.0005 to +.0061 (with the joined codas cut apart too +.0004 to +.0060),
so it is a gain against every substitute, a tiny one. The page's answer
stays.

Dropping shared calls in B time order reversed the gain over history.
The 0.5 ms restriction applies only to values already observed in
P, A and B1–3. Neither sensitivity beat training prevalence. Separate
calculation with integer steps and raw-scale least squares reproduced
all 25 planned losses to nine decimal places.

## A constant series and the limits of transfer

The biggest increase against history came on 31 March 2015, CSV
rows 1968–1970 counting the header. A had four identical estimates.
B's fourth change set a new maximum. The added model gave zero
probability, loss 1.000000 versus .816486 for history. A **post hoc**
refit excluding the single zero-denominator case gave .175720
versus .190933 for history, .171661 for prevalence and .172512
for nearest. The original verdict stands.

No other-tag row was used for fitting. Three alternate tags on
31 March, 1 April and 10 April 2015 provided 2, 12 and 2 test
triples. Two more tags had singletons and four had none. Training
excluded the corresponding date across all tags. These views may
share encounters and fell short of the required 30 cases, five dates
and eight of each class. Training only on earlier dates after at
least 30 cases and five training days again lost to prevalence.

As in [the two-tag comparison](../../discoveries/pulse-views.md),
source assignment, detector choices and echoes could change the
estimates. A local role label cannot identify A. New concurrent audio
with separately measured pulse intervals and independent source
assignments would be needed to test whether any physical effect remains.
