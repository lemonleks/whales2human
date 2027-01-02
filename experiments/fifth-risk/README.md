# Timing at click five made fixed forecasts worse on later recordings

T-5588 · [#5588](https://github.com/DenisSergeevitch/whales2human/pull/5588)
· 1 January 2027 · @eugeneasib with OpenAI Codex
· [Original plan](https://github.com/eugeneasib/whales2human/blob/02af91c03a420680f1b1b3f94d7af2351da443d6/experiments/fifth-risk/plan.md)
· [Reader clarification](reader-note.md)

**A single set of probabilities failed across periods.** The added
timing cue slightly improved forecasts on older dates. Removing one
of those dates erased the gain. On later remote recordings the same
cue made the forecasts worse, even though its actual alignment was
better than rotating the cue among rows. A timing contrast within a
collection and a useful forecast carried over from another collection
are different questions.

## What we verified

We rebuilt @makifag's [fifth-click tables](../../discoveries/fourth-click-fifth.md)
([#1342](https://github.com/DenisSergeevitch/whales2human/pull/1342)
and [#2174](https://github.com/DenisSergeevitch/whales2human/pull/2174))
for three subsets. Every cell below reproduces its published count under
the historical reading. We did not attempt the combined odds-ratio
analysis, its bootstrap, or the logistic model. This check asks about
two simple frequency forecasts on different periods. The data are spent.

At click five, after two gaps of at least 220 ms and one from 15 to
under 160 ms, label that third gap *sharp* if below a third of the
average of the first two. Label the fourth gap *quick* if under 130 ms.
Count rows reaching at least seven annotated clicks.

| Period | Sharp quick | Sharp slow | Mild quick | Mild slow |
| --- | ---: | ---: | ---: | ---: |
| 2014–2015 training | 23/35 | 7/28 | 13/64 | 5/302 |
| 2005–2012 archive window | 3/4 | 1/7 | 3/44 | 3/223 |
| 2022–2023 historical remote screen | 2/2 | 7/9 | 3/24 | 1/130 |
| Remote, planned local filter | 2/2 | 7/9 | 3/24 | 1/128 |

**Why the last denominator changes.** Our local duplicate filter
removes CETI23-223 rows 128 and 132 after rows 37 and 50 respectively
(zero-based). Their largest gap differences are exactly 2 ms in decimal
units. The historical filter compares binary floats strictly below
2 ms over a wider file pool. The planned inclusive filter within
recording key retains 163 cases rather than 165. These are similar
rows. Which are true copies remains open. This comparison was added
when reading the earlier code, and the two row pairs were identified
after scoring. We qualify the replication accordingly.

## Forecast and deletion checks

Fit (hits + 1)/(cases + 2) on the training rows, first by sharpness,
then by sharpness and speed. Keep both forecasts fixed on both test
periods. Average squared probability error (Brier loss) within each
test day or remote recording key, then equally over those groups.
Gain is baseline loss minus expanded loss. Positive values favor speed.

| Test | Cases | Groups improving | Baseline | With speed | Gain | Gain dropping one test group |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Older | 278 | 25/43 | .049083 | .042879 | +.006204 | −.000283 to +.008643 |
| Remote, planned | 163 | 8/15 | .039192 | .061740 | −.022549 | −.024776 to −.005290 |

The historical remote filter gives −.022502, with single-key deletions
from −.024726 to −.005241. The result survives the denominator choice.

On 25 March 2008 just one eligible row improved by .278652. Without
that date the older result turns negative. On the remote recording
CETI23-104 both eligible rows reached seven. The forecast lost .264168
there. Even removing that key left a loss. Leaving out each training
date in turn gave gains from +.005161 to +.006990 on the older dates
and −.039176 to −.018399 on the planned remote rows. Those are
deletion ranges, not confidence intervals. The planned rule required
both periods to improve and survive every omission. Older evidence
was inconclusive, later evidence failed.

## Where did the forecast go wrong?

Sharp slow rows receive .267 instead of .477 after observing the
fifth click. The lower prediction wins if the observed rate lies below
their midpoint, .372. Of the nine such remote rows, seven reach seven.
After weighting each recording key equally across the entire test,
the rate inside that cell is .932. The cell contributes −.019311
to the −.022549 gain. A mild quick fifth also attracted too high
a probability and contributed −.005272. See the [decomposition](balance.py).

When the speed flags are cyclically shifted within each group and
sharpness, the loss **increases** by .001444 on the older collection
and .003621 on the planned remote sheets. Only 18/50 and 9/18 strata,
respectively, contain both speeds. The ordering conveys something about
the annotations relative to this control, yet its imported probabilities
are poorly calibrated on later recordings.

With every row weighted equally the gains are +.001251 and −.006513.
Removing fourth gaps under 15 ms, retaining all views, and selecting
only the first training tag per day all preserve the two directions.
The view filter itself uses complete calls. The all-views check avoids
that selection but allows possible repeats.

## Data and replay

Use the original releases under a common data folder `D`:

- [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al.,
  Project CETI and DSWP, `S01/sperm-whale-dialogues.csv`. Seven
  development dates, six with cases. Two tags may hear the same call.
- [S82R](../../SOURCES.md#s82r-recording-identifiers), Diamant et al.,
  `S82R/Results.xlsx`. Keyed historical records only for scoring.
  These overlap the earlier S01 release. No sub-millisecond interval
  in this subset. The record number supplies no time order.
- [S62R](../../SOURCES.md#s62r-remote-codas), Project CETI, DSWP
  and Haifa team, all 33 `Remote/*.xls` sheets listed in the
  [manifest](../paired-opening.sha256). No WAV files needed.

With Python 3.12, openpyxl 3.1.5 and xlrd 2.0.1, from the project root:

```sh
python3 -IB experiments/fifth-risk/replay.py "$D"
```

[Scores and exclusions](scores.txt) and [independent output](independent.txt)
must match. The second program reads workbook XML directly for S82R
and uses a separate parser with the same xlrd library for remote
cells, integer timing and rational loss differences. It verifies
case IDs, groups, cells, labels, pooled and grouped gains, group
deletions and training refits. Seven synthetic tests cover thresholds,
changing tails, duplicate screens, smoothing, grouping and rotation.

The recording periods differ but the whale population and some animals
may recur. Remote keys can share a day. No claim concerns an identified
caller or listener. As the [ending guide](../../theories/current/endings.md)
notes, a row may combine voices or reflect an annotation convention.
Test a frozen predictor on new dated encounters with blinded boundaries
and independent source attribution. Compare both probability calibration
and discrimination before treating either cue as portable.
