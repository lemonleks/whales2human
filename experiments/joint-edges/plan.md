# Preregistered joint edge recovery on new synthetic groups

2026-12-31. Freeze before simulation. One primary contrast. No real recordings,
reserved inputs, field inference, biological inference or hidden annotations.

## Question and rival

Do interior clicks identify which weaker end clicks belong to a complete
five-click rhythm? Compare J2 to H400. A rival explanation is that lowering
the floor alone buys calls on incomplete signals. Test that explanation with L.
Earlier [H400](https://github.com/DenisSergeevitch/whales2human/pull/5263)
got 299/296 weak and 176/171 weak plus burst pairs out of 400 per family.
Its test is retired. Keep its [implementation](https://github.com/eugeneasib/whales2human/tree/c126a0c5a745e02204899a5908014d4268f3bb64/experiments/robust-peaks)
and synthetic S4955M family definitions. Method prompts in the upstream
repository include #4955 (interior), #5190 (candidate cap), #5264
(comparable cost) and #5171 (paired deletion). No results imported as cases.

## Design and information boundary

At 16 kHz, 4096 samples on four channels, one source, duration 202 ms.
PCG64([key+j,i]) per stream j=0..9 and independent group i starting at 0.
Check 26371101 x4, development 26371201 x80, test 26371301 x400. Even and
odd groups retain the two synthetic frequency strata. Preserve shared noise
and parameters within the entire group. Conditions in order

* solo, weak (both ends at 0.60), burst (1.5 times noise with six signed
  spikes of magnitude 12 per channel), both weak and burst
* drift and mixed repeat weak and both with independent signed linear
  excursions over five clicks from -300 to +300 Hz and from -0.25 to
  +0.25 sample per adjacent channel, no clipping, signs from stream 9.

Thirty windows per condition. Background, ends alone, four complete
forms (two directions per W2 and P5), twenty single deletions and four
middle swaps. Shuffle all 180 windows with stream 8. The reader receives
one array only, with no ties across rows, truth, group or condition inputs.
Include every group before refusals. No tuning or selection on these panels.

## Frozen readers

Keep the H400 spike veto, whitening at 0.28 and nine signed normalized
responses, frequency 3000/3400/3800 then adjacent slope 0.70/1/1.30.
Use strict maxima above 2.5 within 20 samples either side, round strengths
to ten decimals. Keep the same rival removal and ambiguity veto.
H400 uses up to three strongest peaks at either end. J1, J2, J3 and L
use all such maxima in 600..750 and 3692..4050. Preserve spans
3120..3280, one-anchor projections at 3200, all eight orders including
swap rivals and unique strongest interior peaks within 20 samples.
Projected anchors cannot yield a full label.

J2 and J3 use the bin maximizing the sum of the three interior responses
(first bin wins ties, each response in integer units of 1e-8). Only when
all three are present, replace each raw edge strength by its average with
that edge's signed response on this common bin. Round to nearest even
in units of 1e-8 from (raw10 + 100 * response8) / 200. Other readers
keep raw strengths. Relative floor always 0.40 times the raw median of
five, including zeros. Use the higher of this and the absolute floor.
Interiors require 4.00. For ends H400 and J1 require 4.00, J2 and L
3.50, J3 clips 0.55 times the mean of the two strongest raw interiors to
[3.25,4.00]. Keep the H400 scoring, sum capped at 10 per passing click,
-3 per missing click, at least four, subtract absolute span deviation
from 3200 divided by 100. Require a margin of 0.75 over the next distinct
assignment. Reject swaps. Partial reports count as abstentions. Quality
is the weaker effective end strength on full reports, zero otherwise.

## Decisions fixed before looking

Check independent reconstruction of waveforms, maxima and reader outputs
(all 720 check windows, first four shuffled per development and test group).
On development measure whether the cap costs pairs. Freeze code before
test, save all calls once, score H400 first. Recount counts and contrasts
independently. Use paired percentage-point differences, gains and losses,
percentile 95% intervals with 10000 whole-group draws, PCG64(26371401),
even then odd strata with replacement, same draws across cells and readers.

A pair needs both correct labels and all six interval signs in both
directions. Primary effect is the minimum J2 minus H400 pair-rate gain
over W2 and P5 under weak and both. Require the lower interval endpoint
of that minimum above zero. No growth requires no observed increase
in full calls per deletion slot (each /800), swaps (/800), ends alone
and noise (each /400) in each primary cell. Report paired uncertainty.
An unchanged count cannot establish population equivalence.
No substitution of J1, J3 or L after a failure.

Keep engineering gates separately for every family and condition including
drift. At least 90% pairs, 99% of issued labels correct with signs, 95%
of issued spans within eight samples, no empty denominator, at most 5%
one-sided groups, two points direction gap, 1% groups with wrong labels,
1% noise or ends alone, 2% each missing position or swaps. All twelve
cells must pass for technical acceptance.

Secondary diagnostics only

* Compare H400 to each alternative and J2 to L. Report the two frequency
  strata and sensitivity to drift. No inferential selection across contrasts.
* Match total full calls on ten omissions per group within family and mode.
  Rank by quality rounded to eight decimals. Choose largest common attainable
  count up to the smaller total, including zero, never split ties. Exclude
  scores at or below the highest rejected level. Apply the same cutoff to
  complete forms. Intervals conditional on these retrospective cutoffs.
* For newly recovered pairs check all four endpoint assignments within
  four samples and count any persistent full call on the four paired
  endpoint deletions. Separate gains surviving both checks and losses.
  A matched background deletion is a diagnostic, never a reader input.

Reproduction order from this folder with Python, NumPy and SciPy
is python run.py check, dev, test (one argument per invocation),
then python score.py control, primary, cost, edges, drift in order.
Local arrays stay out of version control. Report negative results.
