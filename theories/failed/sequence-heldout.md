# T-314 | A partner's preceding coda sequence did not improve the next-coda forecast

**The added sequence failed on held-out dates.** In [S19A](../../SOURCES.md#s19a-retagged-deployment),
adding the focal whale's preceding codas to a model that already had the
current focal coda, the recipient's own recent codas and local activity
increased date-equal mean absolute error for the recipient's next
non-overlapping coda's first inter-click interval: **0.064245 s versus
0.055507 s** (M2 - M1 = **+0.008738 s**). M2 was better on only **1 of 14**
dates. The exact two-sided sign-flip test rejects equality in the opposite
direction (p = 0.014404). The result does not support the claim in
[Assayag et al. (2026)](https://doi.org/10.1080/09524622.2026.2684665) that a
sequence of preceding codas adds predictive information once the current call
and recipient history are known.

*Added 29 December 2026, corrected 30 December, by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with
[two faults in the rows of S19A](../../experiments/s19a-rows/README.md)
repaired the sequence still does not help. That it makes the forecast worse is
no longer shown: +0.0070 s, better on 3 of 14 dates, p = .055, and +0.0074 s,
3 of 14, p = .12 with the joined codas cut apart too. For the second this note
gave +0.0084 s and p = .034 at first. Then the columns that point from one coda
to others, which this test reads, still had their published values, as
@kotinder [found](https://github.com/DenisSergeevitch/whales2human/pull/4592#issuecomment-8223676496).
[links.py](../../experiments/s19a-rows/links.py) works them out again.

## The test, fixed before the outcomes

The [plan](../../experiments/sequence-heldout-plan.md) froze the sample,
predictors, model, split and failure condition. At the end of the current focal
coda, predict the recipient's next annotated coda's ICI1. The primary sample is
the **411 forward, non-overlapping pairs** across 14 recording dates: current
`Focal == 1`, published `pair_category == non_overlap_pair`, target starts after
the current coda ends, and both codas have at least three clicks with finite
positive duration, ICI1 and ICI2. One of 412 non-overlapping pairs is excluded
because its target has ICI2 = 0 (S19A row 3366, sw106b, six annotated clicks).

- **M0:** training-date mean.
- **M1:** current focal coda (duration, click count, ICI1, ICI2), the focal
  whale's previous gap and activity, the recipient's own recent completed codas
  (duration, ICI1 and ICI2 at up to nine lags linked by consecutive start gaps
  of at most seven seconds), its last pause and previous response delay, and
  both whales' ten-second activity counts.
- **M2:** M1 plus the current focal whale's preceding coda sequence: duration,
  ICI1, ICI2 and gap-to-next-focal-coda at lags 1 to 9.
- **M2F:** M1 plus the equivalent features of the first nine focal codas that
  start after the target coda starts. This is the future-sequence placebo.

Missing lags use training-date means; features are standardised on training
dates; ridge penalty is fixed at 1.0. Each recording date is held out in turn
(leave-one-date-out). The primary statistic is the date-equal paired MAE
difference, M2 - M1. A negative value supports the sequence claim. The test
fails if M2 does not reduce MAE, if it wins on fewer than 9 of 14 dates, or if
the exact two-sided sign-flip test is not below 0.05. A gain that the future
sequence also produces would not be specific to preceding calls.

The source hash, all 1,998 English date strings, the 752 forward pairs, the
published seven-second `past_codas` chains and the 1,107 finite published `CI`
values were checked. `CI` matches the gap to the next focal coda at the stored
precision. The mixed English/Hebrew month labels in S19A do not affect the
dates; the date is the year in `Date` plus the day of year in the tag number.

## Primary result

**ICI1, 411 pairs, 14 dates, date-equal MAE/MSE in seconds.**

| Model | date MAE | date MSE | pooled MAE | pooled MSE |
| --- | ---: | ---: | ---: | ---: |
| M0 | 0.147118 | 0.027584 | 0.135731 | 0.024091 |
| M1 | **0.055507** | **0.006640** | **0.058872** | **0.007426** |
| M2 | 0.064245 | 0.008748 | 0.068766 | 0.009709 |
| M2F | 0.057585 | 0.006612 | 0.063703 | 0.008062 |

- M2 - M1 date MAE = **+0.008738 s** (bootstrap 95% interval
  +0.001960 to +0.018644). M2 wins on **1/14** dates. Removing any one date
  leaves +0.004539 to +0.010152; no single date explains the loss.
- M2F - M1 date MAE = +0.002077 s; M2F wins on 3/14 dates; p = 0.307.
  The future placebo does not reproduce a gain in the primary split.
- The recipient's own recent behaviour and the current call already give a
  large improvement over the training-date mean (M1 vs M0). Adding the
  preceding sequence moves the forecast away from that baseline.

Per-date MAE for the primary target:

| Date | n | M1 | M2 | M2F |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 10 | 0.051895 | 0.058456 | 0.053367 |
| 2014-04-24 | 4 | 0.013723 | 0.023310 | 0.018619 |
| 2014-04-29 | 11 | 0.074479 | 0.075604 | 0.066011 |
| 2015-03-02 | 165 | 0.068228 | 0.084566 | 0.074171 |
| 2015-03-19 | 29 | 0.058477 | 0.062977 | 0.060635 |
| 2015-03-26 | 45 | 0.071663 | 0.071825 | 0.077360 |
| 2015-03-31 | 40 | 0.045382 | 0.045965 | 0.053427 |
| 2015-04-01 | 48 | 0.042936 | 0.049692 | 0.051211 |
| 2015-04-07 | 10 | 0.035901 | 0.036052 | 0.037815 |
| 2015-04-10 | 28 | 0.033044 | 0.044473 | 0.035584 |
| 2016-04-12 | 6 | 0.070967 | 0.061319 | 0.053570 |
| 2016-04-24 | 6 | 0.061673 | 0.071447 | 0.065722 |
| 2016-05-12 | 2 | 0.074484 | 0.076171 | 0.085271 |
| 2016-05-13 | 7 | 0.074252 | 0.137579 | 0.073422 |

The one date where M2 improves is 2016-04-12 (by 0.009648 s). The largest loss
is on 2016-05-13 (0.063327 s, with only 7 pairs); the 165-pair date also loses
by 0.016339 s. Omitting either still leaves M2 worse. A single date is not a
majority, and most individual dates contradict the sequence improvement.

## Secondary targets and the wider forward sample

All four target features in the same primary sample, and the same targets when
overlapping forward pairs are included, point the same way. M2 did not improve
any target. Nominal p values are two-sided date sign-flip tests; the primary is
ICI1 only.

| Sample | Target | n | M1 date MAE | M2 date MAE | M2-M1 | M2 wins | p |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary non-overlap | Duration | 411 | 0.163415 | 0.172358 | +0.008943 | 5/14 | 0.181 |
| Primary non-overlap | ICI2 | 411 | 0.055814 | 0.062263 | +0.006449 | 2/14 | 0.200 |
| Primary non-overlap | CB | 411 | 1.329265 | 1.394532 | +0.065267 | 5/14 | 0.0886 |
| All forward | ICI1 | 751 | 0.053990 | 0.058584 | +0.004594 | 2/14 | 0.00391 |
| All forward | Duration | 751 | 0.143952 | 0.151146 | +0.007194 | 4/14 | 0.0803 |
| All forward | ICI2 | 751 | 0.051873 | 0.055641 | +0.003768 | 1/14 | 0.00659 |
| All forward | CB | 751 | 1.405072 | 1.433774 | +0.028702 | 6/14 | 0.209 |

The future placebo also fails to improve these targets: on the primary sample
its date-MAE change versus M1 is +0.002077, +0.013651, +0.002519 and +0.089156 s
for ICI1, duration, ICI2 and CB respectively. A separate
fixed seven-development/seven-later-date split leaves M2 worse than M1 for
ICI1 (0.069073 versus 0.063127 s; +0.005947) and for the one-tag-per-date
sensitivity (n = 361; 0.064516 versus 0.053568 s; +0.010948; 2/14 dates).
The shuffled five-fold row-level diagnostic does not rescue M2 either
(0.061556 versus 0.054224 s).

One result looks the other way and is why the future placebo matters:
in the fixed development/transfer split, M2F is marginally **better** than M1
(0.062292 versus 0.063127 s; M2F - M1 = -0.000835). The future sequence cannot
be a cause of the response. It signals that post-response coda structure and
shared session context can carry some forecast information, so a model that
uses only the preceding sequence can appear predictive without isolating a
preceding signal. This split has no separate significance test and does not
change the primary verdict.

## Exploratory checks after the primary result

These are post hoc and are not part of the frozen test.

- A fixed-penalty sweep for M2 from 0.01 to 10,000 left M2 above M1 at every
  value. The best M2 value was 0.057418 s at alpha = 100, above M1's 0.055507 s.
- Adding a single past-feature family rather than all 36 lag columns produced at
  best 0.054975 s (past CI lags, alpha = 10), a 0.000532 s difference from M1.
  Across the eight family/penalty combinations this is not evidence for the
  full sequence claim.
- The public notebook's longest ICI1 vector sample (length 11, all four pair
  categories, 227 rows across the 10 dates represented) was reconstructed.
  A ridge with current ICI1 alone had leave-one-date-out MAE 0.095837 and MSE
  0.016805; adding the nine past ICI1 values gave 0.099737 and 0.016939.
  Under shuffled five-fold splits the corresponding MAEs were 0.070465 and
  0.072184. The same-direction loss appears in the public sample; no consistent
  sequence gain is present under either split.

The exploratory commands are in
[experiments/README.md](../../experiments/README.md#t-314-sequence-on-held-out-dates).

## Relation to the public notebook and prior work

The public notebook at the pinned Assayag repository commit builds vectors from
all rows with a `pair_category`, including reverse pairs where `Focal == 0`. Its
published length counts (1,508 at length 2, 1,191 at length 3, ..., 227 at
length 11) match this reconstruction. Those counts include both pair
directions; the primary test here is directional (the focal whale calls, the
non-focal whale answers) and additionally requires non-overlap. The notebook
uses shuffled row-level splits; the article's full methods were not examined
here. The test here is therefore a date-grouped check of the same public table,
not a reproduction of every published model. A linear ridge is the
pre-specified model, not the notebook's HMM, LSTM or transformer.

Related results: the exploratory [#4](https://github.com/DenisSergeevitch/whales2human/pull/4)
found no partner-coda forecast beyond the shared session in S01.
[#152](https://github.com/DenisSergeevitch/whales2human/pull/152) found that
three earlier openings did not improve the next voice's forecast.
[#271](https://github.com/DenisSergeevitch/whales2human/pull/271) found that a
preceding voice's rhythm change did not improve the next rhythm forecast.
[#240](https://github.com/DenisSergeevitch/whales2human/pull/240) and
[#298](https://github.com/DenisSergeevitch/whales2human/pull/298) tested
related single-feature updates. This test adds the published
sequence-of-nine-lags feature set, the source's retagged all-date table and a
pre-specified recipient-history baseline.

## Limits and next test

- The result is about the pre-specified ridge model and this public table. It
  does not rule out a nonlinear sequence model, a different feature encoding or
  an effect in other recordings.
- Calls and local roles come from the source's retagged annotations. This
  analysis did not separate individual callers or echoes from audio. Partial
  annotation is not silence; the test makes no claim about hearing, intent,
  causation or translation.
- All 14 dates occur in the public table and earlier work used them. This is
  internal date-held-out generalization, not a new encounter or biological
  replication.
- **Next decisive test:** run a sequence model of the published family under
  the same whole-date splits and the same recipient-history baseline, on new
  independently annotated encounters. A positive result must beat that baseline
  on held-out dates and not be matched by a future-sequence placebo.

## Reproduce and independent check

```sh
D="$HOME/whales2human-inputs"
python -I experiments/sequence_heldout.py "$D/Assayag/roles.csv" --details
python -I experiments/sequence_heldout_explore.py "$D/Assayag/roles.csv"
```

The primary script prints 3,933 rows, 23 tags, 14 dates, 752 forward pairs, 411
eligible primary exchanges, and the primary M1/M2 date MAE above. The
exploratory script prints the post hoc penalty, feature-family and public-sample
checks. [The plan](../../experiments/sequence-heldout-plan.md) is the frozen
design; the primary script is [sequence_heldout.py](../../experiments/sequence_heldout.py).

A separate implementation, [sequence_heldout_check.py](../../experiments/sequence_heldout_check.py),
rebuilt the pairs, dates, recipient chains and feature matrices by an
independent code path and solved the ridge system with an augmented design
matrix and `numpy.linalg.lstsq`. It reproduced all counts and the primary
numbers to printed precision: M1 date MAE 0.05550740, M2 0.06424549, difference
+0.00873808, 1/14 dates improved, exact p 0.01440430. It also confirmed that
omitting the seven-second gap break in the recipient history gives the older
0.05559335/0.06367555 values; the plan specifies the chain. Restricting the
recipient's last-pause feature to the seven-second chain changes the primary
comparison slightly to M1 0.05599012, M2 0.06456799, +0.00857787, 2/14 dates,
p 0.01806641. The failure is unchanged. The independent check also notes that
published non-focal `past_codas` chains are pooled across that focal class, so
the recipient history must be rebuilt from timestamps, as both implementations
do.
