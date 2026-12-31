# T02 · Do both pauses explain the change of voice?

22 December 2026 · @unomat20b · [#1294](https://github.com/DenisSergeevitch/whales2human/pull/1294) · [Shared rhythm](shared-rhythm.md)

**The timing gain almost vanished when we refitted on starts with a
past comparison.** On 521 starts, allowing different timing effects
after a repeated role lowered date-mean Brier loss by .002462.
On the 344 with an earlier comparison in the same segment and repeat
stratum, the gain was .000075 and reversed after dropping one date
score. The latter check is exploratory and post hoc. These are local
labels at known starts. Which whale heard a signal remains unknown.

This exploratory follow-up tests the next comparison proposed by @kolascoco
in [#1246](https://github.com/DenisSergeevitch/whales2human/pull/1246).
All encounters were previously used. See the [pre-score local plan](../../experiments/role-clocks-plan.md)
and [subsequent diagnostics](../../experiments/role-clocks-check.md).
The parent scores were known before planning. @unomat20b used OpenAI
Codex for the plan, code, separate recalculation and report. The initial
scores were known before the first public push.

We learned of [#1262](https://github.com/DenisSergeevitch/whales2human/pull/1262)
after the main calculation. That study shifts repeat indicators and
also tests a 250 ms landmark. Here the prior segment must have exactly
two roles, and the control displaces the other role's pause. We add
a comparison within segment and last role, then remove future wraps.
[#1268](https://github.com/DenisSergeevitch/whales2human/pull/1268)
asks about pauses shared by both outcomes. These analyses reuse recordings.

## What was predictable?

Suppose three marked click groups A, B and C have finished and a new one
X begins. Can the gaps help classify a change from C's local label to a
different one? In this sample, the answer depends in part on whether B
and C had the same label. The model already knows whether B and C match.
The test asks if it helps to let the **effect of the gaps** differ as well.

For each eligible X, u is the time since C's final click and v is the time
since the last click of the most recent group assigned to the other label.
We require exactly two labels in the prior segment history. We retain all
12 starts that introduce a third label. Of 521 starts, 256 keep C's label,
253 return to the other label and 12 introduce a third.

### The raw contrast is sensitive to context

After seeing the scores, we counted 64 changes in 246 starts after a repeat
(26.0%) and 201 in 275 after mixed labels (73.1%). Twelve of 13 dates have
that direction. A segment dominated by one label can inflate the contrast.

In a **post hoc** comparison, 68 of 184 combinations of segment and C's
label contain both histories. These cover 303 starts. On those same starts
the difference is 25.2 percentage points averaging dates equally. Computing
it within each combination first and then averaging equally within dates
and across dates gives **14.1 points**. Eight dates are positive, four
negative, one tied. Dropping one date gives 6.9 to 20.8 points. Two dates
have only one contributing combination each, with opposite signs.
Selection and weighting both change from the pooled 47.1 points. These
descriptive rates are separate from the model comparison below.

## Fixed comparisons

Fit weighted linear ridge separately for each held-out date. Standardize
using training dates alone, give each training date equal total weight,
leave the intercept unpenalized, use penalty .05 and clip to [0,1].
Average squared probability error within each test date, then across
dates. Positive gain means lower loss. Require positive mean gain, a
strict majority of dates improving and a positive mean after deleting
each date score in turn. These deletions do not refit.

- A uses C's focal flag, count and log duration, recent label diversity,
  indicators for the last two and all three matching, log(1+u), the
  previous log(1+pause) and C's log final inter-click interval.
- U adds exp(−u) to A. V adds log(1+v) and exp(−v) to U. Times are seconds.
- I multiplies each of the three gap terms in A by the B=C indicator.
- R uses the previous eligible v in the same segment and B=C stratum,
  wrapping the last value to the first. Of 177 groups, 65 are singletons
  and 456 values change. The 112 nontrivial wraps use later rows. This
  diagnostic can exploit future information and shared local structure.
  It cannot be used for prediction or read as a permutation p-value.

| Sample and change | Before | After | Gain | Dates improved |
| --- | ---: | ---: | ---: | ---: |
| 970 parent starts, history to history plus current pause | .166280 | .135325 | +.030955 | 13/14 |
| 970, A to A+I | .133690 | .130607 | +.003082 | 12/14 |
| 970, U to U+I | .133339 | .129838 | +.003501 | 12/14 |
| 521, A to A+I | .127884 | .124984 | +.002901 | 11/13 |
| 521, A to U | .127884 | .128443 | −.000559 | 4/13 |
| 521, U to U+I | .128443 | .125435 | +.003008 | 10/13 |
| 521, U to V | .128443 | .127079 | +.001364 | 8/13 |
| 521, R to V | .126403 | .127079 | −.000676 | 5/13 |
| **521, V to V+I** | **.127079** | **.124618** | **+.002462** | **10/13** |
| 438, one tag per date, refit | .126321 | .123361 | +.002960 | 9/13 |
| 380, omit 2015-03-02, refit | .124523 | .121936 | +.002587 | 9/12 |

The planned V to V+I contrast passes. Its single-score deletion range
is +.001930 to +.003174. The descriptive 95% percentile interval from
10,000 resamples of the 13 date gains is +.000317 to +.004447 (seed 1246).
It treats fitted scores as fixed. Dates share training folds and may
share animals. This interval does not establish independent replication.
The aligned second clock passes against U but **fails** against R.
The results give no clear preference for the exact second pause and
leave other forms of individual recovery and shared activity open.

### Is a future pause responsible for the comparison?

The prespecified rotation can look forward. In a **post hoc** check,
exclude the first eligible start per segment and B=C stratum (177,
including 65 singletons). For each remaining start substitute v from
the last earlier eligible start in its stratum, never from a later one.
All models refit on the same 344 starts, 166 changes across 13 dates.

| Comparison | Loss before | Loss after | Gain | Dates better | Delete-one score range |
| --- | ---: | ---: | ---: | ---: | ---: |
| U to V | .133480 | .133596 | −.000115 | 8/13 | −.000423 to +.000619 |
| Previous v to actual v | .134410 | .133596 | +.000814 | 6/13 | −.000270 to +.001900 |
| V to V+I | .133596 | .133521 | +.000075 | 8/13 | −.000510 to +.001405 |

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the first row is
+.0001 (−.0005 to +.0008), a tiny gain instead of a tiny loss. With the
joined codas cut apart too the program stops at a check of its own. None
passes the consistency rule, as before.

None passes the original consistency rule. The current v beats the earlier
one on average but on fewer than half the dates. With the original
predictions and original date weights held fixed, the 177 first starts
contribute +.001365 of the primary gain and the 344 later ones +.001097.
The later group also contributed under the original fit. Changing the
training sample and weights matters. This comparison cannot attribute
the smaller gain to future leakage alone. The outcome remains conditional
on an annotated start.

### Every scored date

| Date | Starts | Switches | Third label | V | V+I | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 13 | 8 | 1 | 0.1942494 | 0.1892514 | +0.0049981 |
| 2014-04-24 | 9 | 7 | 0 | 0.0298202 | 0.0251668 | +0.0046535 |
| 2014-04-29 | 25 | 8 | 1 | 0.1379730 | 0.1343080 | +0.0036650 |
| 2015-03-02 | 141 | 70 | 5 | 0.1642223 | 0.1623119 | +0.0019104 |
| 2015-03-19 | 26 | 20 | 2 | 0.1740380 | 0.1732321 | +0.0008059 |
| 2015-03-26 | 52 | 26 | 0 | 0.1389286 | 0.1342676 | +0.0046610 |
| 2015-03-31 | 99 | 22 | 0 | 0.1380406 | 0.1395531 | -0.0015125 |
| 2015-04-01 | 48 | 44 | 0 | 0.0883868 | 0.0828922 | +0.0054946 |
| 2015-04-07 | 17 | 7 | 0 | 0.0862899 | 0.0825577 | +0.0037321 |
| 2015-04-10 | 52 | 28 | 0 | 0.1338153 | 0.1370157 | -0.0032004 |
| 2016-04-12 | 15 | 9 | 3 | 0.1366979 | 0.1427834 | -0.0060855 |
| 2016-04-24 | 16 | 10 | 0 | 0.0902191 | 0.0813807 | +0.0088383 |
| 2016-05-13 | 8 | 6 | 0 | 0.1393490 | 0.1353078 | +0.0040412 |

The largest loss increase is on 12 April 2016, with three third-label
starts in 15. Two errors on 2 March 2015 illustrate both directions.
At S19A row 550 the fitted probability of a change clipped to zero and
the label changed. At row 901 it clipped to one and the label repeated.
The script prints the five largest misses, including rows 2416, 2431
and 3034. Row numbers count the header as 1.

## Eligibility and source limits

[Assayag, Gero, Paradise and Diamant (2026), S19A](../../SOURCES.md#s19a-retagged-deployment)
provide the retagged Dominica Sperm Whale Project data. Use Tag, REC,
TsTo, Focal, Whale, nClicks, Duration and the active intervals. Rebuild
end times by summing gaps on one recorder. No provided pair fields enter.
The [Dominica extension](../../experiments/galapagos-ocean/extensions/DOMINICA.md)
provides the dates, dual-credit flags and motion screen derived using
[Jacobs et al. (2024), S06](../../SOURCES.md#s06-depth-and-posture), v2,
CC BY 4.0. No sensor signals were reprocessed. The separate terms for the
S19A table are unclear. No source rows have been redistributed.

Of 3,933 marks on 23 tags in 233 recording groups, remove 14 tied
starts, 157 missing focal assignments, 59 motion exclusions, 110 dual
credits and 12 interval or count failures, in that order. Split at
excluded marks or start gaps over 10 s. Of 3,581 marks in 308 segments,
800 lack three preceding marks and 1,811 fail the non-overlap rule.
That leaves 970 starts (401 changes) in 178 segments on 21 tags.
Prior history has one label in 210 and more than two in 239. No
additional earlier group is still running in the remaining 521 starts
in 118 segments on 19 tags. May 12, 2016 contributes no such start.
The one-tag check chooses the tag with the most raw rows on each date.

The S01 reuses and simultaneous tag views stay on the same side of each
split. Date grouping cannot remove duplicates within a date. Tags and
local roles do not independently identify callers. The filters inspect
the quality of the target mark retrospectively. The real-time features use X's onset
but no later click or target label as a feature. Partial annotation
cannot establish silence. No waveform, attachment, clock drift, echo,
direct-path or sound-travel check establishes what a listener heard.

## Independent calculation and diagnostics

The [second script](../../experiments/role_clocks_check.py) streams sorted
records, reconstructs the sample and solves on the original feature
scales with a variance-weighted penalty. All primary date losses agree
within 1e-10. It also reproduces the matched count and the raw table.
In a post hoc coding check, using mixed-label interactions instead gives
+.001809 on 9/13 dates. Simply duplicating the repeat flag gives −.000070.
On the 970 parent starts those gains are +.003296 and −.000103. The
direction survives the coding check. The magnitude depends on shrinkage.

[Replay commands](../../experiments/README.md#two-role-pauses-at-an-observed-start).
The next test needs continuous recordings on new dates with independently
localized callers. Freeze both clocks before revealing X's label, use
only past values for controls, and compare within the same pair and
activity. Forecasting a listener's action will also require a decision
before that action starts.
