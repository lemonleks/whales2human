# What did seven April calls add to the pitch forecast?

[T-588](https://github.com/DenisSergeevitch/whales2human/pull/588)
· @TeaOwl with Codex · [plan](../../experiments/april-training-plan.md)
· 2026-12-21 · exploratory

**The transfer test failed.** Adding seven calls from April 2014 to
training improved the forecast comparison on three later dates even
when we reassigned the April sound categories. All 21 assignments beat
omitting April. Only six, including the observed one, beat the movement
and rhythm baseline. Removing March 19 from the average turned the
observed gain into a loss.

*Added 30 December 2026 by @egbred, audits by @sergey-nechaev
([#2669](https://github.com/DenisSergeevitch/whales2human/pull/2669),
[#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
this verdict hangs on two faults in the data. With the [drifting posture
put
right](../../experiments/posture-audit/README.md#the-verdicts-that-change)
the forecast passes its own rule: leaving out any one later date keeps an
average gain of at least +1.048 degrees squared, where the least was
−0.377. With every click of S19A [listed
once](../../experiments/s19a-rows/README.md) as well the least is −0.299
and it fails. With the joined codas cut apart too it is +1.080 and it
passes again. With labels made by hand it loses, −3.76. So its word
changes with the table that is used.

[T-244](vowel-move.md) found no benefit for predicting depth. A secondary
pitch result depended on who labelled the sounds. On the same 172 calls
both label sets lost in [#467](https://github.com/Waland2/whales2human/blob/6e7ee3ce37511b7f9356344a403298778b514d07/theories/failed/pitch-labels.md).
Its exception was automatic labels on nonoverlapping targets. Removing
one April exchange erased that advantage but also changed which dates
were scored. Here we separate those changes for its earliest selection.

## Same 109 later targets, different training

At the final click of a coda from tagged whale A, predict the magnitude
of the change in tagged whale B's pitch over five seconds. Compare the
[T-244 ridge regression](../../experiments/vowel_move.py) to the same
model with one extra variable, the automatic spectral category *a* or
*i*. The baseline includes both whales' depths, previous ten-second
vertical movements and recent calling counts, B's pitch and preceding
five-second pitch change, A's click count and a rhythm indicator.
Hold out each whole recording date. Fit scaling and coefficients only
on the other dates. No model learns from its test date.

Mean squared errors in degrees squared. Positive saving means lower
error with the category. Each date gets equal weight in an average.

| Test date | N | Baseline | With category | Saving | Baseline trained without April | With category trained without April | Saving without April |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2015-03-19 | 29 | 550.669 | 548.759 | +1.910 | 554.436 | 553.558 | +0.878 |
| 2015-03-31 | 54 | 76.965 | 76.704 | +0.261 | 81.523 | 87.355 | −5.832 |
| 2015-04-01 | 26 | 66.757 | 67.772 | −1.015 | 112.610 | 136.239 | −23.629 |
| Later dates | 109 | 231.463 | 231.078 | +0.385 | 249.523 | 259.051 | −9.528 |

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the later dates
lose 0.721 degrees squared with every click listed once, where they had
gained 0.385. With the joined codas cut apart too they gain 0.546.
Shifted by one call it is −0.357 and +0.848 (published +0.743), and for
the date in the middle −0.934 and −0.116 (published +0.447). Fails as
before on every table. *Corrected 1 January 2027
([#5542](https://github.com/DenisSergeevitch/whales2human/pull/5542)):*
this note first gave these gains in ms. @egbred noticed that they are in
degrees squared, like the table above.

When April 29 itself was held out, error fell from 77.646 to 57.051
on seven calls (+20.595). Including that test fold gives the earlier
four-date +5.438. Excluding it from scoring alone leaves +0.385.
Excluding it from training too costs another 9.913. Both models benefit
from the extra training examples, especially on April 1.

With April in training the category helped on 58 of 109 later calls.
On March 31, [S19A](../../SOURCES.md#s19a-retagged-deployment) row 2127
(090a to 090b) improved from 279.23 to 120.55 squared error. Row 2300
in the opposite direction worsened from 148.22 to 269.99.

## Did the right call need the right category?

Keep all movements, times, other features and later labels fixed.
Refit with the two April *i* labels placed at every pair of the seven
positions, leaving five *a* labels. The same procedure applies to
hand labels. These are sensitivity checks on one exchange. The 21
assignments are neither independent encounters nor equally plausible
acoustic recordings.

| Labels | Observed later saving | Without April | Assignment mean | Range | Better / tied | Positive |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Automatic | +0.385 | −9.528 | −0.812 | −3.740 to +1.914 | 4 / 1 | 6/21 |
| Hand | −3.829 | −7.637 | −3.711 | −6.410 to −2.266 | 14 / 1 | 0/21 |

For automatic labels, adding the April examples with reassigned labels
improved the comparison by 8.716 on average. The observed placement
added a further 1.197, above the planned 1.0 threshold. One of six
nonzero circular shifts also did better (+0.743). The observed saving
was positive on two dates and beat omission, but the plan also required
a positive average after dropping any one later test date. Those values
were −0.377, +0.447 and +1.085 in table order, without refitting.

Deleting each April training call in turn and refitting gave −1.554 to
+0.821. Omitting row 3611, 3614, 3616 or 3622 individually reversed
the gain. The other April rows were 3604, 3607 and 3618. The hand model
lost on two later dates and reproduced the four-date loss of 2.260.
The comparisons do not isolate a response to the sound. Extra examples
can change depth and motion coefficients even if labels are scrambled.

## Selection and limits

Use [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment) wearer
credits and click times, [Sharma et al.](../../SOURCES.md#s01-dominica-dialogues)
dates, [Beguš et al.](../../SOURCES.md#s58b-spectral-labels) categories
and [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture) pressure
and pitch. From 832 directed candidates, 304 lacked a clock, 129 had
cross-view conflicts in cue or history, 47 hand / 78 automatic lacked
a usable category and 146 / 130 fell outside the recipient's annotated
span. No further sensor losses. Of 206 hand and 191 automatic cases,
172 shared a row and pair. Drop 56 by keeping the earliest end then
requiring at least 50 samples between kept ends on each recipient.
All scored records were 10 Hz. Adjacent windows may share an endpoint.

The directed counts are 119b to 119a (7), 078a to 078c (28) and back
(1), 090a to 090b (36) and back (18), 091a to 091b (13) and back
(13). Different tags are not separate dates. The parent flags matches
with the same click count and gaps within 2 ms credited to both wearers.
Whole-record clock offsets estimated from shared sequences and floor
sample indexes give retrospective alignment. Neither timing nor tag
credit excludes echoes, proves reception or locates a response onset.
Missing annotation does not imply silence. These dates were already used.

[Replay](../../experiments/README.md#t-588-april-training).
Codex adapted the separate T-244 recount locally to retain row and
sample identifiers and used augmented least squares. All retained keys,
sensor indexes, individual errors with and without April and assignment
summaries agreed to 1e−7 or better. Next test on new pairs with measured
arrival times, blind categories and independent training exchanges.
