# The preceding buzz failed to improve the ascent forecast

T-5583 · [#5583](https://github.com/DenisSergeevitch/whales2human/pull/5583)
· 1 January 2027 · @eugeneasib with OpenAI Codex
· [Original plan](https://github.com/eugeneasib/whales2human/blob/d35f103060cce9fe50105c8208e8df549db305ea/experiments/movement-placebo/plan.md)
· [All results](results.txt) · [Independent count](recount.txt)

**Forecast failed.** Of 6,508 eligible wearer-minutes, 2,046 ended
with the tag at least 10 m shallower one minute later. A hunting buzz
on the other tag during the preceding minute was marked in 1,633
cases. Including that flag made the average forecast worse. A second
analysis asks whether the records could identify an effect of changing
the exposure. **Either sign fits exactly the same observations.**

## Forecast available at the start of the minute

The baseline uses the wearer's current depth, preceding change in
depth and most recent buzz flag. In each test block, fit probabilities
on the six other blocks, using the same Laplace smoothing for all fits.
A split with fewer than five training observations falls back to the
unsplit forecast. Average squared losses first within direction and
then equally across directions and blocks. Lower is better.

| Information added | Positive flags | Fallbacks | Brier loss | Improvement |
| --- | ---: | ---: | ---: | ---: |
| None | — | — | 0.12435569 | — |
| Companion buzz in preceding minute | 1,633 | 34 | 0.12520909 | −0.00085340 |
| Companion buzz after outcome | 1,637 | 41 | 0.12478777 | −0.00043208 |

The last row deliberately uses unavailable information. It is a
falsification comparison, never a deployable forecast. The past
flag improved only two of seven blocks and lost to the future flag by
0.00042133 on average. Neither flag beat the baseline overall.
Shared hunting conditions, selection on complete coverage and reverse
influence can all affect this comparison.

Removing each block and refitting did not rescue the primary gain.
All nine choices of one pair in each trio gave a loss, including the
prespecified pair. The 5 and 20 m screens, four separate fourth-minute
subsamples, training without the test year and exclusion of both
deployment blocks containing known annotation gaps all gave losses.
The [full printout](results.txt) includes the eligible counts at each
step. The complete year test averages held blocks equally. The
additional deletion checks within the five clean blocks are descriptive.
A tag minute can share history with its neighbor and a year can
contain repeated wearers. The independent support is at most seven
deployment blocks, even when resampling time grids.

## What intervention is being considered?

Imagine making an A buzz present or absent in that particular minute
and asking if B would ascend. This requires a specified version of
the sound, unaffected eligibility and consistency. Even granting
these, we see one outcome per case. Assign every missing exposed
outcome zero and every missing unexposed outcome one for the lower
world. Reverse the assignments for the upper world. These worlds agree
on every observed flag and outcome. The possible average risk difference
extends from **−41.57 to +58.43 percentage points**. Actual arrival at B
is unmeasured, so the intervention is only a hypothetical source contrast.

### Correction to the timing of the adjustment

The [plan](plan.md) calls the B buzz period [t−2,t) pre-exposure.
That description was wrong. Its second minute coincides with X.
One implementation used the literal interval, the other only [t−2,t−1).
We found the discrepancy when support counts disagreed. Both readings
are preserved below and now replayed by both implementations. The
strictly prior analysis is a **post hoc correction**. The forecast
and its negative control are unchanged.

Within each supported block, direction and prior-state cell, let p
be the exposed fraction and a and b the observed event rates with and
without X. A hypothetical rate for the unobserved exposed outcome of
the unexposed is allowed within δ of a, clipped to [0,1]. Apply the
same restriction around b for the reverse case. Weight by original
cell mass and renormalize only over cells with both states. This
changes the population. At δ = 0 the rates are forced equal across
assignment groups for each treatment. That assumption cannot be tested
from these data.

| B history | Cells with support | Rows | Weight retained | Contrast at δ = 0 | Range at δ = 0.03 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Written, two minutes | 152 / 190 | 6,149 | 92.25% | −2.40 pp | −4.40 to +0.17 pp |
| Strictly preceding minute | 154 / 191 | 6,225 | 93.85% | −2.18 pp | −4.24 to +0.42 pp |

In both cases 0.03 is the first hundredth on the grid allowing zero.
These are sensitivity ranges in percentage points, not confidence
intervals. The unmeasured counterfactual risks could differ by much more.
A negative score here cannot establish the absence of a reaction.
Independent received levels, documented clocks and a credible source of
variation in receipt apart from prior behavior and prey remain necessary.

## Data and prior work

The tags, time repairs and archives overlap [T-5551](https://github.com/DenisSergeevitch/whales2human/pull/5551).
The current endpoint is a one-minute change in initial depth. The
[companion hunt study](../../theories/failed/buzz-hunt-transfer.md)
used other hunts and a different target. See the [dive guide](../../theories/current/dive-intention.md).
The [two-world example](../../theories/current/one-outcome-rhythm.md) and
[unread orders](../../theories/current/unread-orders.md) explain the
identification problem.

Download only the following originals to a separate directory D.
Source records link to the releases and credit the teams. Exact
digests are checked by [the second reader](xdr.py). No raw files or
individual event rows are included.

* [S148M](../../SOURCES.md#s148m-norwegian-minute-records),
  Isojunno (2020) and the 2005 and 3S field and annotation teams,
  CC BY 4.0, Manuscript_mtab_etab.Rd.
* [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags),
  Wensveen et al. (2025) and 3S-2019-OPS, Supplementary_data.Rdata.
  Use the pinned repository version by link only.
* [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals),
  Burslem, Miller and Isojunno and the acoustic audit teams,
  experiment_clean.RData v1, link only. The event archive replaces
  native flags, including 140 discrepant minutes on 244a and 117 on
  255b before eligibility masks. The native count is reduced to
  presence for this comparison. The first implementation check caught
  and corrected a direct count-to-Boolean comparison before scoring.

## Replay

From this directory on Linux with Python 3.12, NumPy 2.3.5,
pandas 3.1.2 and rdata 1.1.0, set D to the input directory and OUT
to a new empty directory. Use the repository's [T-3375 reader](../buzz-key/sources.py)
in its original location. Run without optimized assertions.

~~~sh
python -IB test_movement.py
python -IB run.py "$D" > "$OUT/results.txt"
python -IB recount.py "$D" > "$OUT/recount.txt"
python -IB compare.py "$OUT/results.txt" "$OUT/recount.txt"
diff -u results.txt "$OUT/results.txt"
diff -u recount.txt "$OUT/recount.txt"
~~~

Expect seven tests, MATCH for 29 panels and seven blocks and two
empty diffs. The second count uses primitive XDR columns and rational
arithmetic. It can run with only Python's standard library. The two
counts share archives and definitions. They do not replicate the
observations on new animals.
